<template>
  <div class="webpage">
    <header class="header flex justify-between items-center p-4 shadow">
      <div class="logo text-xl font-bold cursor-pointer" @click="goHome">
        <img src="/img/logo.jpg" alt="Bioheals" class="logo-img" />
      </div>
      <nav class="nav flex gap-4 items-center">
        <router-link to="/form">AI 문진</router-link>
        <router-link to="/hospital">병원찾기</router-link>
        <router-link to="/diagnosis">증상진단</router-link>
        <router-link to="/treatment-guide">치료 가이드</router-link>
        <router-link to="/subscription">프리미엄</router-link>
      </nav>
      <div class="user-controls flex items-center gap-2 ml-auto">
        <div v-if="isStaff" class="relative crm-btn-group">
          <button @click="toggleCrmMenu" class="crm-btn">Dr.palette</button>
          <div v-if="crmMenuOpen" class="dropdown-menu" @click.stop>
            <router-link to="/crm/appointments" class="dropdown-item">예약 관리</router-link>
            <router-link to="/crm/medical-records" class="dropdown-item">진료 기록</router-link>
            <router-link to="/crm/dashboard" class="dropdown-item">통계 대시보드</router-link>
            <router-link to="/crm/tablet-reception" class="dropdown-item">태블릿 접수</router-link>
          </div>
        </div>
        <div v-if="isAdmin" class="relative admin-btn-group">
          <button @click="toggleAdminMenu" class="admin-btn">관리자</button>
          <div v-if="adminMenuOpen" class="dropdown-menu" @click.stop>
            <router-link to="/admin/users" class="dropdown-item">회원관리</router-link>
            <router-link to="/admin/roles" class="dropdown-item">권한관리</router-link>
          </div>
        </div>
        <div class="relative profile-btn-group">
          <router-link to="/login" v-if="!isLoggedIn" class="login-btn">로그인</router-link>
          <template v-else>
            <div class="user-info-container">
              <span class="user-email">{{ userEmail }}</span>
              <button @click="toggleDropdown" class="profile-icon">👤</button>
            </div>
            <div v-if="dropdownOpen" class="dropdown-menu" @click.stop>
              <router-link to="/mypage" class="dropdown-item">마이페이지</router-link>
              <button @click="logout" class="dropdown-item logout-btn">로그아웃</button>
            </div>
          </template>
        </div>
      </div>
    </header>
    <main class="main-content p-6">
      <router-view />
    </main>
    <footer class="footer text-center p-4 text-sm text-gray-600 border-t">
      © 2025 Bioheals | 사업자번호: 523-88-03245 | 주식회사 바이오힐스 | 고객센터: 010-9887-8190 | jiwon@bioheals.kr
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const isLoggedIn = ref(false)
const isAdmin = ref(false)
const isStaff = ref(false)
const dropdownOpen = ref(false)
const adminMenuOpen = ref(false)
const crmMenuOpen = ref(false)
const userEmail = ref('')

const logout = () => {
  // 세션스토리지의 모든 사용자 관련 정보 제거
  sessionStorage.removeItem('token')
  sessionStorage.removeItem('userName')
  sessionStorage.removeItem('userRoleCode')
  sessionStorage.removeItem('userType')
  // 상태 초기화
  isLoggedIn.value = false
  isAdmin.value = false
  dropdownOpen.value = false
  adminMenuOpen.value = false
  
  // 홈으로 이동
  router.push('/')
}

const toggleDropdown = (e) => {
  dropdownOpen.value = !dropdownOpen.value
  if (dropdownOpen.value) {
    adminMenuOpen.value = false  // 프로필 드롭다운이 열리면 관리자 메뉴는 닫기
    crmMenuOpen.value = false  // 프로필 드롭다운이 열리면 CRM 메뉴는 닫기
  }
}

const toggleAdminMenu = (e) => {
  if (isAdmin.value) {  // 관리자인 경우에만 토글 가능
    adminMenuOpen.value = !adminMenuOpen.value
    if (adminMenuOpen.value) {
      dropdownOpen.value = false  // 관리자 메뉴가 열리면 프로필 드롭다운은 닫기
      crmMenuOpen.value = false  // 관리자 메뉴가 열리면 CRM 메뉴는 닫기
    }
  }
}

const toggleCrmMenu = (e) => {
  if (isStaff.value) {  // 의료진인 경우에만 토글 가능
    crmMenuOpen.value = !crmMenuOpen.value
    if (crmMenuOpen.value) {
      dropdownOpen.value = false  // CRM 메뉴가 열리면 프로필 드롭다운은 닫기
      adminMenuOpen.value = false  // CRM 메뉴가 열리면 관리자 메뉴는 닫기
    }
  }
}

const goHome = () => {
  // 홈으로 이동
  router.push('/')
}

// 관리자 및 의료진 여부 확인
const checkAdminStatus = () => {
  const token = sessionStorage.getItem('token')
  const roleCode = parseInt(sessionStorage.getItem('userRoleCode'))
  const userType = sessionStorage.getItem('userType')
  const email = sessionStorage.getItem('userEmail')

  // 로그인 상태 체크
  isLoggedIn.value = !!token

  // 사용자 이메일 설정
  userEmail.value = email || ''

  // 권한 초기화
  isAdmin.value = false
  isStaff.value = false
  adminMenuOpen.value = false
  crmMenuOpen.value = false

  if (isLoggedIn.value) { // 로그인된 상태에서만 체크
    // 의료진 권한 체크 (user_type이 'staff'인 경우)
    if (userType === 'staff') {
      isStaff.value = true
    }
    
    // 관리자 권한 체크 (role_code가 9이고 user_type이 'staff'인 경우)
    if (roleCode === 9 && userType === 'staff') {
      isAdmin.value = true
    }
  }
}

onMounted(() => {
  checkAdminStatus() // 컴포넌트 마운트 시 관리자 상태 체크
  
  document.addEventListener('click', (e) => {
    // 외부 클릭 시 드롭다운 닫기
    if (!e.target.closest('.admin-btn-group') && adminMenuOpen.value) {
      adminMenuOpen.value = false
    }
    if (!e.target.closest('.crm-btn-group') && crmMenuOpen.value) {
      crmMenuOpen.value = false
    }
    if (!e.target.closest('.profile-btn-group') && dropdownOpen.value) {
      dropdownOpen.value = false
    }
  })
})
</script>

<style scoped>
.webpage {
  font-family: 'Segoe UI', sans-serif;
  color: #333;
  background: #f7f9fc;
  font-size: 17px;
}
.header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 50%, #D4AF37 100%);
  z-index: 10;
  display: flex;
  align-items: center;
  padding: 0 20px;
  box-shadow:
    0 4px 12px rgba(212, 175, 55, 0.3),
    inset 0 1px 2px rgba(255, 255, 255, 0.3);
}
.logo {
  font-size: 28px;
  font-weight: bold;
  color: #1a1a1a;
  margin-right: 40px;
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.4);
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
}
.logo:hover {
  transform: scale(1.05);
}
.logo-img {
  height: 45px;
  width: auto;
  object-fit: contain;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
  transition: all 0.3s ease;
}
.logo-img:hover {
  filter: drop-shadow(0 4px 8px rgba(212, 175, 55, 0.4));
}
.nav a {
  margin-left: 20px;
  color: #1a1a1a;
  font-weight: 600;
  text-decoration: none;
  font-size: 18px;
  padding: 8px 16px;
  border-radius: 8px;
  transition: all 0.3s ease;
  text-shadow: 0 1px 1px rgba(255, 255, 255, 0.3);
}
.nav a:hover {
  background: rgba(255, 255, 255, 0.25);
  color: #000;
  transform: translateY(-2px);
}
.user-controls {
  margin-left: auto;
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 220px;
  padding-right: 12px;
  justify-content: flex-end;
}
.admin-btn-group, .crm-btn-group, .profile-btn-group {
  position: relative;
  display: flex;
  align-items: center;
}
/* CRM 버튼 */
.crm-btn {
  color: #1a1a1a;
  font-weight: 600;
  padding: 8px 16px;
  border-radius: 8px;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: all 0.3s ease;
  text-shadow: 0 1px 1px rgba(255, 255, 255, 0.3);
  font-size: 16px;
}
.crm-btn:hover {
  background: rgba(255, 255, 255, 0.25);
  color: #000;
  transform: translateY(-2px);
}
/* 관리자 버튼 */
.admin-btn {
  color: #1a1a1a;
  font-weight: 600;
  padding: 8px 16px;
  border-radius: 8px;
  background: transparent;
  border: none;
  cursor: pointer;
  transition: all 0.3s ease;
  text-shadow: 0 1px 1px rgba(255, 255, 255, 0.3);
  font-size: 16px;
}
.admin-btn:hover {
  background: rgba(255, 255, 255, 0.25);
  color: #000;
  transform: translateY(-2px);
}
/* 로그인 버튼 */
.login-btn {
  color: #1a1a1a;
  font-weight: 600;
  padding: 8px 16px;
  border-radius: 8px;
  text-decoration: none;
  transition: all 0.3s ease;
  text-shadow: 0 1px 1px rgba(255, 255, 255, 0.3);
  font-size: 16px;
}
.login-btn:hover {
  background: rgba(255, 255, 255, 0.25);
  color: #000;
  transform: translateY(-2px);
}
/* 사용자 정보 컨테이너 */
.user-info-container {
  display: flex;
  align-items: center;
  gap: 8px;
}
/* 사용자 이메일 */
.user-email {
  color: #1a1a1a;
  font-weight: 600;
  font-size: 15px;
  text-shadow: 0 1px 1px rgba(255, 255, 255, 0.3);
  padding: 4px 8px;
  border-radius: 6px;
  transition: all 0.3s ease;
}
.user-email:hover {
  background: rgba(255, 255, 255, 0.15);
}
/* 프로필 아이콘 */
.profile-icon {
  font-size: 24px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 8px;
  background: transparent;
  border: none;
  transition: all 0.3s ease;
}
.profile-icon:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: scale(1.1);
}
/* 드롭다운 메뉴 */
.dropdown-menu {
  position: absolute;
  top: 110%;
  left: 0;
  min-width: 200px;
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8E7 100%);
  box-shadow: 0 4px 16px rgba(212, 175, 55, 0.3);
  border: 2px solid #D4AF37;
  border-radius: 12px;
  z-index: 100;
  padding: 8px 0;
  display: block;
}
.admin-btn-group .dropdown-menu,
.crm-btn-group .dropdown-menu {
  left: 0;
}
.profile-btn-group .dropdown-menu {
  right: 0;
  left: auto;
}
/* 드롭다운 아이템 */
.dropdown-item {
  display: block;
  width: 100%;
  padding: 12px 20px;
  color: #1a1a1a;
  text-decoration: none;
  background: transparent;
  border: none;
  border-left: none !important;
  text-align: left;
  font-size: 15px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}
.dropdown-item:hover {
  background: linear-gradient(135deg, #FFD700 0%, #F5DEB3 100%);
  color: #000;
  font-weight: 600;
}
/* 로그아웃 버튼 */
.logout-btn {
  color: #8B4513;
  font-weight: 600;
}
.logout-btn:hover {
  background: linear-gradient(135deg, #FFD700 0%, #F5DEB3 100%);
  color: #B8860B;
}
.main-content {
  padding-top: 70px;
  padding-bottom: 60px;
  min-height: calc(100vh - 130px);
  font-size: 18px;
}
.footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 50%, #D4AF37 100%);
  color: #1a1a1a;
  text-align: center;
  line-height: 60px;
  font-size: 16px;
  font-weight: 500;
  box-shadow:
    0 -4px 12px rgba(212, 175, 55, 0.3),
    inset 0 1px 2px rgba(255, 255, 255, 0.3);
  text-shadow: 0 1px 1px rgba(255, 255, 255, 0.3);
}
</style>
