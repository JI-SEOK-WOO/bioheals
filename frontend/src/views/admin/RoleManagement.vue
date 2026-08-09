<template>
  <div class="admin-panel">
    <div class="page-header">
      <h1 class="title">권한 관리</h1>
      <p class="description">사용자 유형별 권한을 설정하고 관리합니다.</p>
    </div>

    <div class="roles-container">
      <!-- 권한 역할 목록 -->
      <div class="panel roles-list">
        <h2 class="panel-title">역할 목록</h2>
        <div class="role-items">
          <div v-for="role in roles" :key="role.id" 
               class="role-item" 
               :class="{ 'active': selectedRole && selectedRole.id === role.id }"
               @click="selectRole(role)">
            <div class="role-name">{{ role.name }}</div>
            <div class="role-type">{{ getRoleTypeLabel(role.type) }}</div>
          </div>
          <div v-if="roles.length === 0" class="empty-state">
            등록된 역할이 없습니다.
          </div>
        </div>
        <button class="btn-add" @click="createNewRole">+ 새 역할 추가</button>
      </div>

      <!-- 선택한 역할 권한 설정 -->
      <div class="panel permissions-settings" v-if="selectedRole">
        <h2 class="panel-title">{{ selectedRole.name }} 권한 설정</h2>
        
        <div class="form-group">
          <label>역할 이름</label>
          <input v-model="selectedRole.name" type="text" class="form-input" />
        </div>
        
        <div class="form-group">
          <label>역할 유형</label>
          <select v-model="selectedRole.type" class="form-input">
            <option value="general">일반 사용자</option>
            <option value="staff">병원 내부직원</option>
            <option value="admin">관리자</option>
          </select>
        </div>
        
        <div class="form-group">
          <label>설명</label>
          <textarea v-model="selectedRole.description" class="form-input" rows="3"></textarea>
        </div>
        
        <div class="permissions-grid">
          <h3 class="section-title">접근 권한</h3>
          
          <div class="permission-row" v-for="(permission, index) in permissions" :key="index">
            <div class="permission-name">{{ permission.name }}</div>
            <div class="permission-options">
              <label class="permission-option">
                <input type="checkbox" 
                       :checked="hasPermission(selectedRole, permission.key, 'read')"
                       @change="togglePermission(selectedRole, permission.key, 'read')" />
                읽기
              </label>
              <label class="permission-option">
                <input type="checkbox"
                       :checked="hasPermission(selectedRole, permission.key, 'write')"
                       @change="togglePermission(selectedRole, permission.key, 'write')" />
                쓰기
              </label>
              <label class="permission-option">
                <input type="checkbox"
                       :checked="hasPermission(selectedRole, permission.key, 'delete')"
                       @change="togglePermission(selectedRole, permission.key, 'delete')" />
                삭제
              </label>
            </div>
          </div>
        </div>
        
        <div class="action-buttons">
          <button class="btn-cancel" @click="cancelEditing">취소</button>
          <button class="btn-save" @click="saveRoleChanges">저장</button>
          <button class="btn-delete" @click="confirmDeleteRole" v-if="!isNewRole">삭제</button>
        </div>
      </div>
      
      <div class="panel permissions-settings" v-else>
        <div class="empty-state centered">
          왼쪽에서 역할을 선택하거나 새 역할을 추가하세요.
        </div>
      </div>
    </div>
    
    <!-- 삭제 확인 모달 -->
    <div v-if="showDeleteModal" class="modal-overlay">
      <div class="modal-content">
        <h2 class="mb-4">역할 삭제</h2>
        <p>정말로 <strong>{{ selectedRole?.name }}</strong> 역할을 삭제하시겠습니까?</p>
        <p class="text-red-600 text-sm mb-4">이 작업은 되돌릴 수 없습니다. 이 역할을 사용중인 사용자들의 권한이 변경됩니다.</p>
        <div class="modal-actions">
          <button type="button" class="btn-cancel" @click="showDeleteModal = false">취소</button>
          <button type="button" class="btn-delete" @click="deleteRole">삭제</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'

// 상태 관리
const roles = ref([])
const selectedRole = ref(null)
const originalRole = ref(null)
const isNewRole = ref(false)
const showDeleteModal = ref(false)

// 권한 목록 정의
const permissions = [
  { key: 'dashboard', name: '대시보드' },
  { key: 'patients', name: '환자 정보' },
  { key: 'medical_records', name: '진료 기록' },
  { key: 'prescriptions', name: '처방전' },
  { key: 'user_management', name: '사용자 관리' },
  { key: 'role_management', name: '권한 관리' },
  { key: 'reports', name: '보고서' },
  { key: 'settings', name: '시스템 설정' }
]

// 임시 데이터 (API 연동 전 테스트용)
const mockRoles = [
  {
    id: 1,
    name: '일반 사용자',
    type: 'general',
    description: '일반 사용자는 기본적인 조회 기능만 사용할 수 있습니다.',
    permissions: [
      { key: 'dashboard', actions: ['read'] },
      { key: 'patients', actions: ['read'] }
    ]
  },
  {
    id: 2,
    name: '의사',
    type: 'staff',
    description: '의사는 모든 환자 정보와 진료 기록에 접근할 수 있습니다.',
    permissions: [
      { key: 'dashboard', actions: ['read'] },
      { key: 'patients', actions: ['read', 'write'] },
      { key: 'medical_records', actions: ['read', 'write'] },
      { key: 'prescriptions', actions: ['read', 'write', 'delete'] }
    ]
  },
  {
    id: 3,
    name: '간호사',
    type: 'staff',
    description: '간호사는 환자 정보를 조회하고 일부 정보를 수정할 수 있습니다.',
    permissions: [
      { key: 'dashboard', actions: ['read'] },
      { key: 'patients', actions: ['read', 'write'] },
      { key: 'medical_records', actions: ['read'] },
      { key: 'prescriptions', actions: ['read'] }
    ]
  },
  {
    id: 4,
    name: '관리자',
    type: 'admin',
    description: '관리자는 모든 기능에 접근할 수 있습니다.',
    permissions: [
      { key: 'dashboard', actions: ['read', 'write'] },
      { key: 'patients', actions: ['read', 'write', 'delete'] },
      { key: 'medical_records', actions: ['read', 'write', 'delete'] },
      { key: 'prescriptions', actions: ['read', 'write', 'delete'] },
      { key: 'user_management', actions: ['read', 'write', 'delete'] },
      { key: 'role_management', actions: ['read', 'write', 'delete'] },
      { key: 'reports', actions: ['read', 'write', 'delete'] },
      { key: 'settings', actions: ['read', 'write', 'delete'] }
    ]
  }
]

// 역할 목록 가져오기
const fetchRoles = async () => {
  try {
    // 실제 API 연동 코드 (현재는 주석 처리)
    const token = sessionStorage.getItem('token')
    const res = await fetch('/api/admin/roles', {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.error)
    roles.value = data.roles
    
    // 임시 데이터 사용
    setTimeout(() => {
      roles.value = mockRoles
    }, 500)
  } catch (err) {
    alert(err.message || '역할 목록을 가져오는데 실패했습니다')
  }
}

// 역할 유형 레이블 반환
const getRoleTypeLabel = (type) => {
  const types = {
    'general': '일반 사용자',
    'staff': '병원 내부직원',
    'admin': '관리자'
  }
  return types[type] || type
}

// 권한 확인
const hasPermission = (role, permKey, action) => {
  if (!role || !role.permissions) return false
  return role.permissions.some(p => p.key === permKey && p.actions.includes(action))
}

// 권한 토글
const togglePermission = (role, permKey, action) => {
  if (!role.permissions) role.permissions = []
  
  const permIndex = role.permissions.findIndex(p => p.key === permKey)
  
  if (permIndex === -1) {
    // 권한이 없으면 추가
    role.permissions.push({
      key: permKey,
      actions: [action]
    })
  } else {
    const actionIndex = role.permissions[permIndex].actions.indexOf(action)
    
    if (actionIndex === -1) {
      // 액션이 없으면 추가
      role.permissions[permIndex].actions.push(action)
    } else {
      // 액션이 있으면 제거
      role.permissions[permIndex].actions.splice(actionIndex, 1)
      
      // 액션이 없으면 권한 항목 자체를 제거
      if (role.permissions[permIndex].actions.length === 0) {
        role.permissions.splice(permIndex, 1)
      }
    }
  }
}

// 역할 선택
const selectRole = (role) => {
  // 현재 편집 중인 내용이 있으면 저장 여부 확인
  if (selectedRole.value && isRoleChanged.value) {
    if (!confirm('변경사항이 있습니다. 저장하지 않고 이동하시겠습니까?')) {
      return
    }
  }
  
  selectedRole.value = JSON.parse(JSON.stringify(role)) // 깊은 복사
  originalRole.value = JSON.parse(JSON.stringify(role))
  isNewRole.value = false
}

// 새 역할 생성
const createNewRole = () => {
  // 현재 편집 중인 내용이 있으면 저장 여부 확인
  if (selectedRole.value && isRoleChanged.value) {
    if (!confirm('변경사항이 있습니다. 저장하지 않고 새 역할을 만드시겠습니까?')) {
      return
    }
  }
  
  selectedRole.value = {
    id: 'new_' + Date.now(),
    name: '새 역할',
    type: 'general',
    description: '',
    permissions: []
  }
  originalRole.value = null
  isNewRole.value = true
}

// 역할 변경 여부 확인
const isRoleChanged = computed(() => {
  if (isNewRole.value) return true
  if (!selectedRole.value || !originalRole.value) return false
  return JSON.stringify(selectedRole.value) !== JSON.stringify(originalRole.value)
})

// 편집 취소
const cancelEditing = () => {
  if (isNewRole.value) {
    selectedRole.value = null
  } else {
    selectedRole.value = JSON.parse(JSON.stringify(originalRole.value))
  }
}

// 역할 변경사항 저장
const saveRoleChanges = async () => {
  try {
    // 실제 API 연동 코드 (현재는 주석 처리)
    const token = sessionStorage.getItem('token')
    const method = isNewRole.value ? 'POST' : 'PUT'
    const url = isNewRole.value 
      ? '/api/admin/roles' 
      : `/api/admin/roles/${selectedRole.value.id}`
    
    const res = await fetch(url, {
      method,
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(selectedRole.value)
    })
    
    const data = await res.json()
    if (!res.ok) throw new Error(data.error)
    
    // 임시 처리: 역할 목록 업데이트
    if (isNewRole.value) {
      // 새 역할인 경우 목록에 추가
      const newRole = { ...selectedRole.value }
      newRole.id = roles.value.length + 1 // 간단한 ID 부여
      roles.value.push(newRole)
      isNewRole.value = false
      selectedRole.value = newRole
      originalRole.value = JSON.parse(JSON.stringify(newRole))
    } else {
      // 기존 역할 수정
      const index = roles.value.findIndex(r => r.id === selectedRole.value.id)
      if (index !== -1) {
        roles.value[index] = { ...selectedRole.value }
        originalRole.value = JSON.parse(JSON.stringify(selectedRole.value))
      }
    }
    
    alert('역할 정보가 저장되었습니다.')
  } catch (err) {
    alert(err.message || '역할 저장 중 오류가 발생했습니다.')
  }
}

// 역할 삭제 확인
const confirmDeleteRole = () => {
  showDeleteModal.value = true
}

// 역할 삭제
const deleteRole = async () => {
  try {
    // 실제 API 연동 코드 (현재는 주석 처리)
    const token = sessionStorage.getItem('token')
    const res = await fetch(`/api/admin/roles/${selectedRole.value.id}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    const data = await res.json()
    if (!res.ok) throw new Error(data.error)
    
    // 임시 처리: 목록에서 해당 역할 제거
    roles.value = roles.value.filter(r => r.id !== selectedRole.value.id)
    selectedRole.value = null
    
    showDeleteModal.value = false
    alert('역할이 삭제되었습니다.')
  } catch (err) {
    alert(err.message || '역할 삭제 중 오류가 발생했습니다.')
  }
}

// 컴포넌트 마운트 시 역할 목록 가져오기
onMounted(() => {
  fetchRoles()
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

.roles-container {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 1.5rem;
}

.panel {
  background-color: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
  padding: 1.5rem;
}

.panel-title {
  font-size: 1.3rem;
  font-weight: 600;
  margin-bottom: 1.5rem;
  color: #444;
}

.roles-list {
  display: flex;
  flex-direction: column;
}

.role-items {
  flex: 1;
  overflow-y: auto;
  margin-bottom: 1rem;
}

.role-item {
  padding: 1rem;
  border-radius: 6px;
  margin-bottom: 0.5rem;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid #eee;
}

.role-item:hover {
  background-color: #f5f9ff;
}

.role-item.active {
  background-color: #e8f4fc;
  border-color: #2196f3;
}

.role-name {
  font-weight: 600;
  margin-bottom: 0.25rem;
}

.role-type {
  font-size: 0.85rem;
  color: #666;
}

.btn-add {
  width: 100%;
  padding: 0.75rem;
  background-color: #4caf50;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 500;
  transition: background-color 0.2s;
}

.btn-add:hover {
  background-color: #43a047;
}

.permissions-settings {
  min-height: 500px;
}

.section-title {
  font-size: 1.1rem;
  font-weight: 600;
  margin: 1.5rem 0 1rem;
  color: #444;
  border-bottom: 1px solid #eee;
  padding-bottom: 0.5rem;
}

.permission-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.75rem 0.5rem;
  border-bottom: 1px solid #f0f0f0;
}

.permission-name {
  font-weight: 500;
}

.permission-options {
  display: flex;
  gap: 1rem;
}

.permission-option {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
}

.form-group {
  margin-bottom: 1.25rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}

.form-input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.action-buttons {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 2rem;
}

.btn-save,
.btn-cancel,
.btn-delete {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

.btn-save {
  background-color: #2196f3;
  color: white;
}

.btn-cancel {
  background-color: #e0e0e0;
  color: #333;
}

.btn-delete {
  background-color: #f44336;
  color: white;
  margin-left: auto;
}

.empty-state {
  color: #777;
  padding: 1rem;
  text-align: center;
}

.empty-state.centered {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100%;
  min-height: 200px;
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

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 1.5rem;
}

.text-red-600 {
  color: #e53935;
}

.text-sm {
  font-size: 0.875rem;
}

.mb-4 {
  margin-bottom: 1rem;
}

@media (max-width: 768px) {
  .roles-container {
    grid-template-columns: 1fr;
  }
}
</style> 