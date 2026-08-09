<template>
  <div class="admin-panel">
    <div class="page-header">
      <h1 class="title">회원 관리</h1>
      <p class="description">사용자 계정 정보를 관리하고 권한을 설정합니다.</p>
    </div>

    <div class="filters mb-4">
      <div class="search-box">
        <input v-model="searchTerm" type="text" placeholder="이름, 이메일 검색" class="form-input" @input="filterUsers" />
      </div>
      <div class="filter-select">
        <select v-model="userTypeFilter" class="form-input" @change="filterUsers">
          <option value="">모든 사용자 유형</option>
          <option value="general">일반인 (환자)</option>
          <option value="staff">병원 내부직원</option>
        </select>
      </div>
      <div class="filter-select">
        <select v-model="roleFilter" class="form-input" @change="filterUsers">
          <option value="">모든 직군</option>
          <option :value="1">의사</option>
          <option :value="2">간호사</option>
          <option :value="3">방사선사</option>
          <option :value="4">임상병리사</option>
          <option :value="5">약사</option>
          <option :value="6">물리치료사</option>
          <option :value="7">행정직</option>
          <option :value="8">병원 관리자</option>
          <option :value="9">시스템 관리자</option>
          <option :value="10">고객</option>
        </select>
      </div>
    </div>

    <div class="table-container">
      <table class="users-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>이름</th>
            <th>이메일</th>
            <th>유형</th>
            <th>직군</th>
            <th>가입일</th>
            <th>작업</th>
          </tr>
        </thead>
        <tbody v-if="!loading">
          <tr v-for="user in filteredUsers" :key="user.id">
            <td>{{ user.id }}</td>
            <td>{{ user.name }}</td>
            <td>{{ user.email }}</td>
            <td>{{ getUserTypeLabel(user.user_type) }}</td>
            <td>{{ getRoleLabel(user.role_code) }}</td>
            <td>{{ formatDate(user.created_at) }}</td>
            <td class="actions">
              <button class="btn-edit" @click="openEditModal(user)">편집</button>
              <button class="btn-delete" @click="confirmDelete(user)">삭제</button>
            </td>
          </tr>
          <tr v-if="filteredUsers.length === 0">
            <td colspan="7" class="text-center py-4">검색 결과가 없습니다.</td>
          </tr>
        </tbody>
        <tbody v-else>
          <tr>
            <td colspan="7" class="text-center py-4">로딩 중...</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 편집 모달 -->
    <div v-if="showEditModal" class="modal-overlay">
      <div class="modal-content">
        <h2 class="mb-4">사용자 정보 편집</h2>
        <form @submit.prevent="updateUser">
          <div class="form-group">
            <label>이름</label>
            <input v-model="editingUser.name" type="text" class="form-input" required />
          </div>
          <div class="form-group">
            <label>이메일</label>
            <input v-model="editingUser.email" type="email" class="form-input" required />
          </div>
          <div class="form-group">
            <label>사용자 유형</label>
            <select v-model="editingUser.user_type" class="form-input" required>
              <option value="general">일반인 (환자)</option>
              <option value="staff">병원 내부직원</option>
              <option value="admin">관리자</option>
            </select>
          </div>
          <div class="form-group" v-if="editingUser.user_type === 'staff' || editingUser.user_type === 'admin'">
            <label>직군</label>
            <select v-model="editingUser.role_code" class="form-input">
              <option :value="1">의사</option>
              <option :value="2">간호사</option>
              <option :value="3">방사선사</option>
              <option :value="4">임상병리사</option>
              <option :value="5">약사</option>
              <option :value="6">물리치료사</option>
              <option :value="7">행정직</option>
              <option :value="8">병원 관리자</option>
              <option :value="9">시스템 관리자</option>
            </select>
          </div>
          <div class="form-group">
            <label>새 비밀번호 (변경시에만 입력)</label>
            <input v-model="newPassword" type="password" class="form-input" />
          </div>
          <div class="modal-actions">
            <button type="button" class="btn-cancel" @click="showEditModal = false">취소</button>
            <button type="submit" class="btn-save">저장</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 삭제 확인 모달 -->
    <div v-if="showDeleteModal" class="modal-overlay">
      <div class="modal-content">
        <h2 class="mb-4">사용자 삭제</h2>
        <p>정말로 <strong>{{ deletingUser.name }}</strong> 사용자를 삭제하시겠습니까?</p>
        <p class="text-red-600 text-sm mb-4">이 작업은 되돌릴 수 없습니다.</p>
        <div class="modal-actions">
          <button type="button" class="btn-cancel" @click="showDeleteModal = false">취소</button>
          <button type="button" class="btn-delete" @click="deleteUser">삭제</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'

// 상태 관리
const users = ref([])
const filteredUsers = ref([])
const loading = ref(true)
const error = ref('')

// 검색 및 필터링
const searchTerm = ref('')
const userTypeFilter = ref('')
const roleFilter = ref('')

// 모달 상태
const showEditModal = ref(false)
const showDeleteModal = ref(false)
const editingUser = ref({})
const deletingUser = ref({})
const newPassword = ref('')

// 임시 데이터 (API 연동 전 테스트용)
const mockUsers = [
  {
    id: 1,
    name: '홍길동',
    email: 'hong@example.com',
    user_type: 'general',
    role_code: 0,
    created_at: '2023-01-15'
  },
  {
    id: 2,
    name: '김의사',
    email: 'doctor@hospital.com',
    user_type: 'staff',
    role_code: 1,
    created_at: '2023-02-10'
  },
  {
    id: 3,
    name: '이간호',
    email: 'nurse@hospital.com',
    user_type: 'staff',
    role_code: 2,
    created_at: '2023-03-05'
  },
  {
    id: 4,
    name: '박방사',
    email: 'xray@hospital.com',
    user_type: 'staff',
    role_code: 3,
    created_at: '2023-04-20'
  },
  {
    id: 5,
    name: '관리자',
    email: 'admin@bioheals.kr',
    user_type: 'admin',
    role_code: 9,
    created_at: '2023-01-01'
  }
]

// 사용자 목록 가져오기
const fetchUsers = async () => {
  loading.value = true
  try {
    // 실제 API 연동 코드 (현재는 주석 처리)
    const token = sessionStorage.getItem('token')
    const res = await fetch('/api/admin/users', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.error)
    users.value = data.users
    
    // 임시 데이터 사용
    setTimeout(() => {
      users.value = mockUsers
      filteredUsers.value = [...users.value]
      loading.value = false
    }, 500)
  } catch (err) {
    error.value = err.message || '사용자 목록을 가져오는데 실패했습니다'
    loading.value = false
  }
}

// 사용자 필터링
const filterUsers = () => {
  filteredUsers.value = users.value.filter(user => {
    // 검색어 필터링
    const matchesSearch = !searchTerm.value || 
      user.name.toLowerCase().includes(searchTerm.value.toLowerCase()) ||
      user.email.toLowerCase().includes(searchTerm.value.toLowerCase())
    
    // 사용자 유형 필터링
    const matchesType = !userTypeFilter.value || user.user_type === userTypeFilter.value
    
    // 직군 필터링
    const matchesRole = !roleFilter.value || user.role_code === Number(roleFilter.value)
    
    return matchesSearch && matchesType && matchesRole
  })
}

// 사용자 타입 레이블 반환
const getUserTypeLabel = (type) => {
  const types = {
    'general': '일반인(환자)',
    'staff': '병원직원',
    'admin': '관리자'
  }
  return types[type] || type
}

// 직군 레이블 반환
const getRoleLabel = (roleCode) => {
  const roles = {
    0: '일반 사용자',
    1: '의사',
    2: '간호사',
    3: '방사선사',
    4: '임상병리사',
    5: '약사',
    6: '물리치료사',
    7: '행정직',
    8: '병원 관리자',
    9: '시스템 관리자'
  }
  return roles[roleCode] || '미지정'
}

// 날짜 포맷
const formatDate = (dateString) => {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR')
}

// 편집 모달 열기
const openEditModal = (user) => {
  editingUser.value = { ...user }
  newPassword.value = ''
  showEditModal.value = true
}

// 사용자 업데이트
const updateUser = async () => {
  try {
    // 실제 API 연동 코드 (현재는 주석 처리)
    const token = sessionStorage.getItem('token')
    const userData = { ...editingUser.value }
    
    // 새 비밀번호가 있는 경우에만 포함
    if (newPassword.value) {
      userData.password = newPassword.value
    }
    
    const res = await fetch(`/api/admin/users/${userData.id}`, {
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(userData)
    })
    
    const data = await res.json()
    if (!res.ok) throw new Error(data.error)
    
    // 임시 처리: 목록에서 해당 사용자 정보 업데이트
    const index = users.value.findIndex(u => u.id === editingUser.value.id)
    if (index !== -1) {
      users.value[index] = { ...editingUser.value }
      filterUsers()
    }
    
    showEditModal.value = false
    alert('사용자 정보가 업데이트되었습니다.')
  } catch (err) {
    alert(err.message || '사용자 업데이트 중 오류가 발생했습니다.')
  }
}

// 삭제 확인 모달 열기
const confirmDelete = (user) => {
  deletingUser.value = user
  showDeleteModal.value = true
}

// 사용자 삭제
const deleteUser = async () => {
  try {
    // 실제 API 연동 코드 (현재는 주석 처리)
    const token = sessionStorage.getItem('token')
    const res = await fetch(`/api/admin/users/${deletingUser.value.id}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    const data = await res.json()
    if (!res.ok) throw new Error(data.error)
    
    // 임시 처리: 목록에서 해당 사용자 제거
    users.value = users.value.filter(u => u.id !== deletingUser.value.id)
    filterUsers()
    
    showDeleteModal.value = false
    alert('사용자가 삭제되었습니다.')
  } catch (err) {
    alert(err.message || '사용자 삭제 중 오류가 발생했습니다.')
  }
}

// 컴포넌트 마운트 시 사용자 목록 가져오기
onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
.admin-panel {
  padding: 1.5rem;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 2rem;
}

.title {
  font-size: 1.8rem;
  font-weight: bold;
  color: #333;
  margin-bottom: 0.5rem;
}

.description {
  color: #666;
  font-size: 1rem;
}

.filters {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
}

.search-box {
  flex: 1;
  min-width: 200px;
}

.filter-select {
  min-width: 180px;
}

.table-container {
  overflow-x: auto;
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.users-table {
  width: 100%;
  border-collapse: collapse;
}

.users-table th,
.users-table td {
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

.users-table th {
  background-color: #f8f9fa;
  font-weight: 600;
  color: #555;
}

.users-table tr:last-child td {
  border-bottom: none;
}

.actions {
  display: flex;
  gap: 8px;
}

.btn-edit,
.btn-delete,
.btn-save,
.btn-cancel {
  padding: 6px 12px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
}

.btn-edit {
  background-color: #4caf50;
  color: white;
}

.btn-save {
  background-color: #2196f3;
  color: white;
}

.btn-delete {
  background-color: #f44336;
  color: white;
}

.btn-cancel {
  background-color: #e0e0e0;
  color: #333;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 100;
}

.modal-content {
  background-color: white;
  width: 100%;
  max-width: 500px;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}

.form-input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 1.5rem;
}

.text-center {
  text-align: center;
}

.py-4 {
  padding-top: 1rem;
  padding-bottom: 1rem;
}

.mb-4 {
  margin-bottom: 1rem;
}
</style> 