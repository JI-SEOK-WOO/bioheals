<template>
  <div class="form-wrapper">
    <div class="form-box">
      <h2 class="form-title">🔐 로그인</h2>
      <form @submit.prevent="handleLogin" class="form-body">
        <input v-model="email" type="email" placeholder="이메일을 입력하세요" required class="form-input" />
        <input v-model="password" type="password" placeholder="비밀번호를 입력하세요" required class="form-input" />
        <button type="submit" class="form-button">로그인</button>
      </form>
      <p class="form-link">
        아직 회원이 아니신가요?
        <router-link to="/signup">회원가입 하러 가기</router-link>
      </p>
      <p v-if="error" class="form-error">{{ error }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const email = ref('')
const password = ref('')
const error = ref('')
const router = useRouter()

const handleLogin = async () => {
  try {
    const res = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: email.value, password: password.value })
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.error || '로그인 실패')

    sessionStorage.setItem('token', data.token)
    sessionStorage.setItem('userId', data.user.id.toString())
    sessionStorage.setItem('userEmail', data.user.email)
    sessionStorage.setItem('userName', data.user.name)
    sessionStorage.setItem('userRoleCode', data.user.role_code.toString())
    sessionStorage.setItem('userType', data.user.user_type)
    sessionStorage.setItem('gender', data.user.gender)
    router.push('/').then(() => {
      window.location.reload()
    })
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
  padding: 20px;
}

.form-box {
  background: linear-gradient(135deg, #FFFFFF 0%, #FFFEF0 100%);
  padding: 50px 40px;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(212, 175, 55, 0.3);
  border: 3px solid rgba(212, 175, 55, 0.4);
  width: 100%;
  max-width: 480px;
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
  gap: 20px;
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

/* 모바일 반응형 */
@media (max-width: 767px) {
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
}
</style>
