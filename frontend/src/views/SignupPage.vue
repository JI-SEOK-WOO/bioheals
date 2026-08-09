<template>
  <div class="form-wrapper">
    <div class="form-box">
      <h2 class="form-title">👤 회원가입</h2>
      <form @submit.prevent="handleSignup" class="form-body">
        <input v-model="name" type="text" placeholder="이름" required class="form-input" />
        <select v-model="gender" required class="form-input">
          <option disabled value="">성별 선택</option>
          <option value="남성">남성</option>
          <option value="여성">여성</option>
        </select>

        <div class="birthdate-input-wrapper">
          <input
            ref="yearInput"
            v-model="birthYear"
            @input="handleYearInput"
            type="text"
            placeholder="YYYY"
            maxlength="4"
            required
            class="birth-input birth-year"
          />
          <span class="birth-separator">-</span>
          <input
            ref="monthInput"
            v-model="birthMonth"
            @input="handleMonthInput"
            type="text"
            placeholder="MM"
            maxlength="2"
            required
            class="birth-input birth-month"
          />
          <span class="birth-separator">-</span>
          <input
            ref="dayInput"
            v-model="birthDay"
            @input="handleDayInput"
            type="text"
            placeholder="DD"
            maxlength="2"
            required
            class="birth-input birth-day"
          />
        </div>

        <input v-model="email" type="email" placeholder="이메일" required class="form-input" />
        <input v-model="password" type="password" placeholder="비밀번호" required class="form-input" />
        <input
          v-model="phone"
          @input="formatPhoneNumber"
          type="tel"
          placeholder="010-0000-0000"
          required
          class="form-input"
          maxlength="13"
        />

        <div class="address-input-wrapper">
          <input
            v-model="address"
            type="text"
            placeholder="돋보기 버튼을 클릭하여 주소를 검색하세요"
            required
            class="form-input"
            readonly
          />
          <button type="button" class="address-search-btn" @click="openAddressSearch" title="주소 검색">
            🔍
          </button>
        </div>

        <input
          v-if="address"
          v-model="addressDetail"
          type="text"
          placeholder="상세주소를 입력하세요 (예: 101동 202호)"
          class="form-input"
        />

        <p class="text-sm text-gray-600 mb-2">가입 유형을 선택하세요</p>
        <div class="radio-group">
          <label><input type="radio" value="general" v-model="userType" /> 일반인 (환자)</label>
          <label><input type="radio" value="doctor" v-model="userType" /> 의사</label>
          <label><input type="radio" value="staff" v-model="userType" /> 병원 내부직원</label>
        </div>

        <!-- 의사/병원 내부직원 추가 정보 -->
        <div v-if="userType === 'doctor' || userType === 'staff'" class="medical-info-box">
          <input
            v-model="hospitalName"
            type="text"
            placeholder="병원 이름 (예: 서울아산병원)"
            required
            class="form-input"
          />
          <input
            v-model="department"
            type="text"
            placeholder="부서 (예: 내과, 외과, 응급의학과)"
            required
            class="form-input"
          />
          <input
            v-model="specialty"
            type="text"
            placeholder="전문분야 (예: 심장내과, 정형외과)"
            required
            class="form-input"
          />
        </div>

        <div v-if="userType === 'staff'" class="role-select-box">
          <p class="text-sm text-gray-600 mt-3">소속 직군을 선택하세요</p>
          <select v-model="roleCode" class="form-input" required>
            <option disabled value="">-- 직군 선택 --</option>
            <option :value="2">간호사</option>
            <option :value="3">방사선사</option>
            <option :value="4">임상병리사</option>
            <option :value="5">약사</option>
            <option :value="6">물리치료사</option>
            <option :value="7">행정직</option>
            <option :value="8">병원 관리자</option>
          </select>
        </div>

        <button type="submit" class="form-button">가입하기</button>
      </form>

      <p class="form-link">
        이미 계정이 있으신가요?
        <router-link to="/login">로그인 하러 가기</router-link>
      </p>

      <p v-if="error" class="form-error">{{ error }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'

const name = ref('')
const gender = ref('')
const email = ref('')
const password = ref('')
const userType = ref('')
const roleCode = ref('')
const error = ref('')
const router = useRouter()
const birthdate = ref('')
const phone = ref('')
const address = ref('')
const addressDetail = ref('')

// 의사/병원 내부직원 추가 정보
const hospitalName = ref('')
const department = ref('')
const specialty = ref('')

// 생년월일 분리 입력
const birthYear = ref('')
const birthMonth = ref('')
const birthDay = ref('')
const yearInput = ref(null)
const monthInput = ref(null)
const dayInput = ref(null)

// 생년월일 조합 watch
watch([birthYear, birthMonth, birthDay], () => {
  if (birthYear.value && birthMonth.value && birthDay.value) {
    const month = birthMonth.value.padStart(2, '0')
    const day = birthDay.value.padStart(2, '0')
    birthdate.value = `${birthYear.value}-${month}-${day}`
  } else {
    birthdate.value = ''
  }
})

// 생년월일 자동 포커스 이동
const handleYearInput = (event) => {
  let value = event.target.value.replace(/[^0-9]/g, '') // 숫자만 추출
  birthYear.value = value

  // 4자리 입력 완료 시 월로 이동
  if (value.length === 4) {
    monthInput.value?.focus()
  }
}

const handleMonthInput = (event) => {
  let value = event.target.value.replace(/[^0-9]/g, '') // 숫자만 추출

  // 월 유효성 검사 (01-12)
  if (value.length === 2) {
    const monthNum = parseInt(value)
    if (monthNum < 1) {
      value = '01'
    } else if (monthNum > 12) {
      value = '12'
    }
  }

  birthMonth.value = value

  // 2자리 입력 완료 시 일로 이동
  if (value.length === 2) {
    dayInput.value?.focus()
  }
}

const handleDayInput = (event) => {
  let value = event.target.value.replace(/[^0-9]/g, '') // 숫자만 추출

  // 일 유효성 검사 (01-31)
  if (value.length === 2) {
    const dayNum = parseInt(value)
    if (dayNum < 1) {
      value = '01'
    } else if (dayNum > 31) {
      value = '31'
    }
  }

  birthDay.value = value
}

// 전화번호 자동 하이픈 추가
const formatPhoneNumber = (event) => {
  let value = event.target.value.replace(/[^0-9]/g, '') // 숫자만 추출

  if (value.length <= 3) {
    phone.value = value
  } else if (value.length <= 7) {
    phone.value = value.slice(0, 3) + '-' + value.slice(3)
  } else if (value.length <= 11) {
    phone.value = value.slice(0, 3) + '-' + value.slice(3, 7) + '-' + value.slice(7)
  } else {
    phone.value = value.slice(0, 3) + '-' + value.slice(3, 7) + '-' + value.slice(7, 11)
  }
}

// 주소 검색 팝업 열기
const openAddressSearch = () => {
  // Daum 우편번호 서비스 API 사용
  if (window.daum && window.daum.Postcode) {
    new window.daum.Postcode({
      oncomplete: function(data) {
        // 도로명 주소 또는 지번 주소 선택
        let fullAddress = data.roadAddress || data.jibunAddress

        // 건물명이 있으면 추가
        if (data.buildingName) {
          fullAddress += ` (${data.buildingName})`
        }

        // 우편번호 추가
        const addressWithZipcode = `[${data.zonecode}] ${fullAddress}`

        // 폼에 주소 입력
        address.value = addressWithZipcode

        // 상세주소 필드에 포커스
        setTimeout(() => {
          const detailInput = document.querySelector('input[placeholder*="상세주소"]')
          if (detailInput) {
            detailInput.focus()
          }
        }, 100)
      },
      theme: {
        bgColor: '#FFFEF0', // 골드 테마 배경
        searchBgColor: '#FFFFFF',
        contentBgColor: '#FFFFFF',
        pageBgColor: '#FFFFFF',
        textColor: '#1a1a1a',
        queryTextColor: '#1a1a1a',
        postcodeTextColor: '#D4AF37',
        emphTextColor: '#B8860B',
        outlineColor: '#D4AF37'
      },
      width: '100%',
      height: '100%'
    }).open()
  } else {
    alert('❌ 주소 검색 서비스를 불러올 수 없습니다. 페이지를 새로고침해주세요.')
  }
}

const handleSignup = async () => {
  if (userType.value === 'staff' && !roleCode.value) {
    error.value = '직군을 선택해주세요.'
    return
  }

  // user_type 및 role_code 설정
  let finalUserType = userType.value
  let finalRoleCode = 0

  if (userType.value === 'doctor') {
    finalUserType = 'staff'  // 의사는 staff로 저장
    finalRoleCode = 1        // 의사 role_code는 1
  } else if (userType.value === 'staff') {
    finalUserType = 'staff'
    finalRoleCode = Number(roleCode.value)
  } else {
    finalUserType = 'general'
    finalRoleCode = 0
  }

  const payload = {
    name: name.value,
    gender: gender.value,
    email: email.value,
    password: password.value,
    user_type: finalUserType,
    role_code: finalRoleCode,
    birthdate: birthdate.value,
    phone: phone.value,
    address: address.value,  // 주소와 상세주소 분리
    address_detail: addressDetail.value || null,  // 상세주소 분리
    hospital_name: hospitalName.value || null,
    department: department.value || null,
    specialty: specialty.value || null
  }

  try {
    const res = await fetch('/api/signup', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })

    const data = await res.json()

    if (!res.ok) throw new Error(data.error || '회원가입 실패')

    alert('회원가입이 완료되었습니다!')
    router.push('/login')
  } catch (err) {
    error.value = err.message
  }
}
</script>

<style scoped>
/* 골드 테마 CSS 변수 */
:root {
  --gold-primary: #D4AF37;
  --gold-dark: #B8860B;
  --gold-light: #F5DEB3;
  --gold-accent: #FFD700;
  --bronze: #CD7F32;
  --cream: #FFFEF0;
  --text-dark: #1a1a1a;
}

.form-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: linear-gradient(to bottom, #FFFEF0, #FFF8E7);
  padding: 30px 20px;
}

.form-box {
  background: linear-gradient(135deg, #FFFFFF 0%, #FFFEF0 100%);
  padding: 50px 40px;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(212, 175, 55, 0.3);
  border: 3px solid rgba(212, 175, 55, 0.4);
  width: 100%;
  max-width: 550px;
  position: relative;
  overflow: hidden;
}

/* 골드 데코레이션 라인 */
.form-box::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 5px;
  background: linear-gradient(90deg, #D4AF37 0%, #FFD700 50%, #D4AF37 100%);
}

.form-title {
  font-size: 2rem;
  font-weight: 800;
  margin-bottom: 30px;
  text-align: center;
  background: linear-gradient(135deg, #B8860B 0%, #FFD700 50%, #B8860B 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  text-shadow: 0 2px 4px rgba(212, 175, 55, 0.1);
}

.form-body {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.form-input {
  padding: 16px 20px;
  font-size: 1rem;
  border: 2px solid rgba(212, 175, 55, 0.3);
  border-radius: 12px;
  outline: none;
  transition: all 0.3s ease;
  background: #FFFFFF;
  color: #1a1a1a;
  font-weight: 500;
}

.form-input:focus {
  border-color: #D4AF37;
  box-shadow: 0 0 0 3px rgba(212, 175, 55, 0.15);
  background: #FFFEF0;
}

.form-input::placeholder {
  color: #999;
}

select.form-input {
  cursor: pointer;
}

/* 생년월일 입력 래퍼 */
.birthdate-input-wrapper {
  display: flex;
  gap: 8px;
  align-items: center;
  width: 100%;
}

.birth-input {
  padding: 16px 20px;
  font-size: 1rem;
  border: 2px solid rgba(212, 175, 55, 0.3);
  border-radius: 12px;
  background: #FFFFFF;
  transition: all 0.3s ease;
  color: #1a1a1a;
  text-align: center;
  font-weight: 500;
}

.birth-input:focus {
  outline: none;
  border-color: #D4AF37;
  box-shadow: 0 0 0 3px rgba(212, 175, 55, 0.15);
  background: #FFFEF0;
}

.birth-input::placeholder {
  color: #999;
  font-size: 14px;
}

.birth-year {
  flex: 2;
  max-width: 110px;
}

.birth-month,
.birth-day {
  flex: 1;
  max-width: 70px;
}

.birth-separator {
  color: #5C4033;
  font-weight: 600;
  font-size: 18px;
}

/* 주소 입력 래퍼 */
.address-input-wrapper {
  display: flex;
  gap: 10px;
  align-items: center;
  width: 100%;
}

.address-input-wrapper input {
  flex: 1;
}

/* 주소 검색 버튼 */
.address-search-btn {
  flex-shrink: 0;
  width: 50px;
  height: 50px;
  background: linear-gradient(135deg, #FFD700 0%, #D4AF37 100%);
  border: 2px solid #B8860B;
  border-radius: 12px;
  font-size: 1.3rem;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow:
    0 3px 10px rgba(212, 175, 55, 0.4),
    inset 0 1px 2px rgba(255, 255, 255, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
}

.address-search-btn:hover {
  background: linear-gradient(135deg, #FFE55C 0%, #FFD700 100%);
  transform: translateY(-2px);
  box-shadow:
    0 5px 15px rgba(212, 175, 55, 0.6),
    inset 0 1px 3px rgba(255, 255, 255, 0.5);
  border-color: #8B6914;
}

.address-search-btn:active {
  transform: translateY(0);
  box-shadow:
    0 2px 5px rgba(212, 175, 55, 0.4),
    inset 0 1px 2px rgba(255, 255, 255, 0.3);
}

.form-button {
  margin-top: 10px;
  padding: 18px;
  font-size: 1.1rem;
  background: linear-gradient(135deg, #FFD700 0%, #D4AF37 100%);
  color: #1a1a1a;
  font-weight: 800;
  border: 3px solid #B8860B;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow:
    0 6px 20px rgba(212, 175, 55, 0.4),
    inset 0 2px 4px rgba(255, 255, 255, 0.4);
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
}

.form-button:hover {
  background: linear-gradient(135deg, #FFE55C 0%, #FFD700 100%);
  transform: translateY(-2px);
  box-shadow:
    0 10px 30px rgba(212, 175, 55, 0.6),
    inset 0 2px 6px rgba(255, 255, 255, 0.5);
  border-color: #8B6914;
}

.form-button:active {
  transform: translateY(0);
  box-shadow:
    0 4px 15px rgba(212, 175, 55, 0.4),
    inset 0 1px 3px rgba(255, 255, 255, 0.3);
}

.form-link {
  margin-top: 24px;
  font-size: 0.95rem;
  text-align: center;
  color: #5C4033;
  font-weight: 500;
}

.form-link a {
  color: #B8860B;
  text-decoration: none;
  font-weight: 700;
  border-bottom: 2px solid transparent;
  transition: all 0.3s ease;
}

.form-link a:hover {
  color: #FFD700;
  border-bottom-color: #FFD700;
}

.form-error {
  margin-top: 16px;
  color: #B8860B;
  background: linear-gradient(135deg, #FFD700 0%, #F5DEB3 100%);
  padding: 12px 16px;
  border-radius: 8px;
  text-align: center;
  font-size: 0.95rem;
  font-weight: 700;
  border: 2px solid #B8860B;
  box-shadow: 0 4px 15px rgba(184, 134, 11, 0.3);
}

/* 라디오 버튼 그룹 */
.radio-group {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 8px;
  font-size: 0.95rem;
  padding: 12px 16px;
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8E7 100%);
  border-radius: 10px;
  border: 2px solid rgba(212, 175, 55, 0.2);
}

.radio-group label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: #2C1810;
  font-weight: 600;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.radio-group label:hover {
  color: #B8860B;
}

.radio-group input[type="radio"] {
  cursor: pointer;
  width: 18px;
  height: 18px;
  accent-color: #D4AF37;
  flex-shrink: 0;
}

/* 의사/병원 내부직원 정보 영역 */
.medical-info-box {
  display: flex;
  flex-direction: column;
  gap: 18px;
  padding: 20px;
  background: linear-gradient(135deg, #FFF8E7 0%, #FFFEF0 100%);
  border-radius: 12px;
  border: 2px solid rgba(212, 175, 55, 0.3);
  box-shadow: 0 3px 10px rgba(212, 175, 55, 0.15);
}

.medical-info-box input {
  margin: 0;
}

/* 직군 선택 영역 */
.role-select-box {
  margin-top: 8px;
}

.role-select-box p {
  margin-bottom: 10px;
  color: #5C4033;
  font-weight: 600;
  font-size: 0.9rem;
}

/* 텍스트 유틸리티 */
.text-sm {
  font-size: 0.9rem;
}

.text-gray-600 {
  color: #5C4033;
  font-weight: 600;
}

.mb-2 {
  margin-bottom: 8px;
}

.mt-3 {
  margin-top: 12px;
}

/* 태블릿 반응형 */
@media (min-width: 768px) and (max-width: 1023px) {
  .radio-group {
    grid-template-columns: repeat(2, 1fr);
  }

  .radio-group label:last-child {
    grid-column: 1 / -1;
  }
}

/* 모바일 반응형 */
@media (max-width: 767px) {
  .form-wrapper {
    padding: 20px 15px;
  }

  .form-box {
    padding: 35px 25px;
  }

  .form-title {
    font-size: 1.6rem;
  }

  .form-input {
    padding: 14px 16px;
    font-size: 0.95rem;
  }

  .form-button {
    padding: 16px;
    font-size: 1rem;
  }

  .radio-group {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .radio-group label {
    font-size: 0.9rem;
  }

  .medical-info-box {
    padding: 16px;
    gap: 16px;
  }

  .address-search-btn {
    width: 48px;
    height: 48px;
    font-size: 1.2rem;
  }

  .birth-input {
    padding: 14px 16px;
    font-size: 0.95rem;
  }

  .birth-year {
    max-width: 90px;
  }

  .birth-month,
  .birth-day {
    max-width: 60px;
  }

  .birth-separator {
    font-size: 16px;
  }
}
</style>
