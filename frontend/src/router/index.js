// src/router/index.js
import { createRouter, createWebHistory } from 'vue-router'

// 코드 스플리팅: 동적 import로 변경하여 초기 번들 크기 감소
// 자주 사용되는 페이지는 즉시 로드, 나머지는 필요시 로드
const Home = () => import('../views/Home.vue')
const FormPage = () => import('../views/FormPage.vue')
const ResultPage = () => import('../views/ResultPage.vue')
const LoginPage = () => import('../views/LoginPage.vue')
const SignupPage = () => import('../views/SignupPage.vue')
const HospitalPage = () => import('../views/HospitalPage.vue')
const HealthCheckUpload = () => import('../views/HealthCheckUpload.vue')
// 관리자 페이지는 필요시에만 로드
const UserManagement = () => import('../views/admin/UserManagement.vue')
const RoleManagement = () => import('../views/admin/RoleManagement.vue')
const PaymentCallback = () => import('../views/PaymentCallback.vue')
// CRM 페이지는 필요시에만 로드 (차트 라이브러리 포함)
const AppointmentManagement = () => import('../views/crm/AppointmentManagement.vue')
const MedicalRecord = () => import('../views/crm/MedicalRecord.vue')
const Dashboard = () => import('../views/crm/Dashboard.vue')
const TabletReception = () => import('../views/crm/TabletReception.vue')

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    meta: { title: '홈 | Bioheals' }
  },
  {
    path: '/form',
    name: 'FormPage',
    component: FormPage,
    //  beforeEnter: (to, from, next) => {
    //  const roleCode = parseInt(sessionStorage.getItem('userRoleCode'))
    //  if ([9, 10].includes(roleCode)) {
    //    next()
    //  } else {
    //    alert('고객만 문진 기능을 사용할 수 있습니다.')
    //    next('/')  // 홈으로 리디렉션
    //  }
    //},
    meta: { title: 'AI 문진 | Bioheals' }
  },
  {
    path: '/result',
    name: 'ResultPage',
    component: ResultPage,
    meta: { title: '진단 결과 | Bioheals' }
  },
  {
    path: '/login',
    name: 'LoginPage',
    component: LoginPage,
    meta: { title: '로그인 | Bioheals' }
  },
  {
    path: '/signup',
    name: 'signupPage',
    component: SignupPage,
    meta: { title: '회원가입 | Bioheals' }
  },  
  {
    path: '/Hospital',
    name: 'HospitalPage',
    component: HospitalPage,
    meta: { title: '병원찾기 | Bioheals' }
	},
  {
    path: '/hospital',
    name: 'HospitalPageLower',
    component: HospitalPage,
    meta: { title: '병원찾기 | Bioheals' }
  },
  {
    path: '/diagnosis',
    name: 'Diagnosis',
    component: Home,
    meta: { title: '증상진단 | Bioheals' }
  },
  {
    path: '/treatment-guide',
    name: 'TreatmentGuide',
    component: Home,
    meta: { title: '치료 가이드 | Bioheals' }
  },
  {
    path: '/subscription',
    name: 'Subscription',
    component: Home,
    meta: { title: '프리미엄 | Bioheals' }
  },
  {
    path: '/health-check-upload',
    name: 'HealthCheckUpload',
    component: HealthCheckUpload,
    meta: { title: '건강검진 업로드 | Bioheals' }
  },
  {
    path: '/admin/users',
    name: 'UserManagement',
    component: UserManagement,
    meta: { requiresAdmin: true, title: '사용자 관리 | Bioheals' }
  },
  {
    path: '/admin/roles',
    name: 'RoleManagement',
    component: RoleManagement,
    meta: { requiresAdmin: true, title: '역할 관리 | Bioheals' }
  },
  {
    path: '/payment/callback',
    name: 'PaymentCallback',
    component: PaymentCallback,
    meta: { title: '결제 완료 | Bioheals' }
  },
  {
    path: '/payment/close',
    name: 'PaymentClose',
    component: PaymentCallback,
    meta: { title: '결제 취소 | Bioheals' }
  },
  {
    path: '/payment/error',
    name: 'PaymentError',
    component: PaymentCallback,
    meta: { title: '결제 오류 | Bioheals' }
  },
  {
    path: '/crm/appointments',
    name: 'AppointmentManagement',
    component: AppointmentManagement,
    meta: { requiresStaff: true, title: '예약 관리 | Dr.palette' }
  },
  {
    path: '/crm/medical-records',
    name: 'MedicalRecord',
    component: MedicalRecord,
    meta: { requiresStaff: true, title: '진료 기록 | Dr.palette' }
  },
  {
    path: '/crm/dashboard',
    name: 'Dashboard',
    component: Dashboard,
    meta: { requiresStaff: true, title: '통계 대시보드 | Dr.palette' }
  },
  {
    path: '/crm/tablet-reception',
    name: 'TabletReception',
    component: TabletReception,
    meta: { requiresStaff: true, title: '태블릿 접수 | Dr.palette' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, savedPosition) {
    return { top: 0 }  // ✅ 항상 페이지 이동할 때 맨 위로
  }
})

// 탭 제목 변경
router.beforeEach((to, from, next) => {
  const defaultTitle = 'Bioheals AI 챗봇'
  document.title = to.meta.title || defaultTitle
  next()
})

// 네비게이션 가드 추가
router.beforeEach((to, from, next) => {
  const isLoggedIn = !!sessionStorage.getItem('token');
  const userRoleCode = parseInt(sessionStorage.getItem('userRoleCode'));
  const userType = sessionStorage.getItem('userType');
  
  // 관리자 권한이 필요한 페이지 체크 (role_code가 9이고 user_type이 staff인 경우)
  if (to.matched.some(record => record.meta.requiresAdmin)) {
    if (isLoggedIn && userRoleCode === 9 && userType === 'staff') {
      next();
    } else {
      alert('관리자 권한이 필요합니다.');
      next('/');
    }
  } else if (to.matched.some(record => record.meta.requiresStaff)) {
    // 의료진 권한이 필요한 페이지 체크 (user_type이 staff인 경우)
    if (isLoggedIn && userType === 'staff') {
      next();
    } else {
      alert('의료진 권한이 필요합니다.');
      next('/');
    }
  } else {
    next();
  }
});

export default router