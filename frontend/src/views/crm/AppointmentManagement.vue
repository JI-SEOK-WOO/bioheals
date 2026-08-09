<template>
  <div class="appointment-management">
    <div class="header">
      <h1>예약 관리</h1>
      <button class="btn-primary" @click="showCreateModal = true">새 예약 생성</button>
    </div>

    <!-- 필터 -->
    <div class="filters">
      <select v-model="filters.status" @change="loadAppointments">
        <option value="">전체 상태</option>
        <option value="scheduled">예약됨</option>
        <option value="confirmed">확정</option>
        <option value="completed">완료</option>
        <option value="cancelled">취소</option>
        <option value="no_show">불참</option>
      </select>
      <input type="date" v-model="filters.start_date" @change="loadAppointments" />
      <input type="date" v-model="filters.end_date" @change="loadAppointments" />
    </div>

    <!-- 예약 목록 -->
    <div class="appointments-list">
      <table>
        <thead>
          <tr>
            <th>예약일시</th>
            <th>환자명</th>
            <th>의사명</th>
            <th>진료과</th>
            <th>상태</th>
            <th>내원사유</th>
            <th>작업</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="appointment in appointments" :key="appointment.id">
            <td>{{ formatDateTime(appointment.appointment_date) }}</td>
            <td>{{ appointment.patient_name }}</td>
            <td>{{ appointment.doctor_name || '-' }}</td>
            <td>{{ appointment.department_name || '-' }}</td>
            <td>
              <span :class="['status-badge', appointment.status]">
                {{ getStatusText(appointment.status) }}
              </span>
            </td>
            <td>{{ appointment.reason || '-' }}</td>
            <td>
              <button @click="viewAppointment(appointment)">상세</button>
              <button v-if="appointment.status === 'scheduled'" @click="cancelAppointment(appointment.id)">취소</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 예약 생성 모달 -->
    <div v-if="showCreateModal" class="modal-overlay" @click.self="showCreateModal = false">
      <div class="modal-content">
        <h2>새 예약 생성</h2>
        <form @submit.prevent="checkAndCreateAppointment">
          <div class="form-group">
            <label>환자 정보 *</label>
            <div class="patient-info">
              <div class="form-row">
                <div class="form-group" style="flex: 1;">
                  <label>이름</label>
                  <input 
                    type="text" 
                    v-model="newAppointment.patient_name" 
                    placeholder="환자 이름"
                    required
                  />
                </div>
                <div class="form-group" style="flex: 1;">
                  <label>생년월일</label>
                  <input 
                    type="date" 
                    v-model="newAppointment.patient_birthdate" 
                    placeholder="YYYY-MM-DD"
                    required
                  />
                </div>
              </div>
              <div v-if="foundPatient" class="patient-found-info">
                ✓ 기존 환자 확인됨: {{ foundPatient.name }} ({{ foundPatient.email || '-' }})
              </div>
              <div v-else-if="newAppointment.patient_name && newAppointment.patient_birthdate" class="patient-new-info">
                ℹ 신규 환자로 등록됩니다
              </div>
            </div>
          </div>
          <div class="form-group">
            <label>담당의사 (최대 2명 선택 가능)</label>
            <div class="doctor-selection">
              <div 
                v-for="doctor in doctors" 
                :key="doctor.id"
                class="doctor-checkbox-item"
              >
                <label class="checkbox-label">
                  <input 
                    type="checkbox" 
                    :value="doctor.id"
                    v-model="selectedDoctorIds"
                    @change="updateSelectedDoctors"
                  />
                  <span>{{ doctor.name }}{{ doctor.department ? ` (${doctor.department})` : '' }}{{ doctor.specialty ? ` - ${doctor.specialty}` : '' }}</span>
                </label>
              </div>
              <div v-if="selectedDoctorIds.length > 2" class="warning-message">
                ⚠ 최대 2명까지만 선택할 수 있습니다.
              </div>
            </div>
          </div>
          <div class="form-group">
            <label>예약 일시</label>
            <input type="datetime-local" v-model="newAppointment.appointment_date" required />
          </div>
          <div class="form-group">
            <label>내원사유</label>
            <textarea v-model="newAppointment.reason"></textarea>
          </div>
          <div class="form-actions">
            <button type="submit" class="btn-primary">생성</button>
            <button type="button" @click="showCreateModal = false">취소</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'AppointmentManagement',
  data() {
    return {
      appointments: [],
      filters: {
        status: '',
        start_date: '',
        end_date: ''
      },
      showCreateModal: false,
      newAppointment: {
        patient_name: '',
        patient_birthdate: '',
        patient_id: null,
        doctor_id: null,
        appointment_date: '',
        reason: ''
      },
      foundPatient: null,
      checkingPatient: false,
      doctors: [],
      selectedDoctorIds: []
    }
  },
  mounted() {
    this.loadAppointments()
    this.loadDoctors()
  },
  methods: {
    async loadDoctors() {
      try {
        const token = sessionStorage.getItem('token')
        const response = await axios.get('/api/crm/doctors', {
          headers: { Authorization: `Bearer ${token}` }
        })
        
        let doctorsList = []
        if (response.data.success) {
          doctorsList = response.data.doctors || []
        }
        
        // 임시 의사들 추가 (임시 ID: 추후 수정 예정)
        const tempDoctors = [
          { id: 365365, name: '조규석', department: '', specialty: '' },
          { id: 365366, name: '하정은', department: '', specialty: '' }
        ]
        
        // 기존 목록에 없는 경우에만 추가
        tempDoctors.forEach(tempDoctor => {
          if (!doctorsList.find(d => d.id === tempDoctor.id)) {
            doctorsList.push(tempDoctor)
          }
        })
        
        // 이름순으로 정렬
        this.doctors = doctorsList.sort((a, b) => a.name.localeCompare(b.name))
      } catch (error) {
        console.error('의사 목록 로드 오류:', error)
        // 에러가 나도 임시 의사들은 표시
        this.doctors = [
          { id: 365365, name: '조규석', department: '', specialty: '' },
          { id: 365366, name: '하정은', department: '', specialty: '' }
        ]
      }
    },
    updateSelectedDoctors() {
      // 최대 2명까지만 선택 가능
      if (this.selectedDoctorIds.length > 2) {
        this.selectedDoctorIds = this.selectedDoctorIds.slice(0, 2)
        alert('최대 2명까지만 선택할 수 있습니다.')
      }
      // 첫 번째 선택된 의사 ID를 doctor_id로 설정
      this.newAppointment.doctor_id = this.selectedDoctorIds.length > 0 ? this.selectedDoctorIds[0] : null
    },
    async loadAppointments() {
      try {
        const token = sessionStorage.getItem('token')
        const params = {}
        
        if (this.filters.status) params.status = this.filters.status
        if (this.filters.start_date) params.start_date = this.filters.start_date
        if (this.filters.end_date) params.end_date = this.filters.end_date
        
        const response = await axios.get('/api/appointments', {
          headers: { Authorization: `Bearer ${token}` },
          params
        })
        
        if (response.data.success) {
          this.appointments = response.data.appointments
        }
      } catch (error) {
        console.error('예약 목록 로드 오류:', error)
        alert('예약 목록을 불러오는데 실패했습니다.')
      }
    },
    async checkPatient() {
      if (!this.newAppointment.patient_name || !this.newAppointment.patient_birthdate) {
        this.foundPatient = null
        return
      }
      
      this.checkingPatient = true
      try {
        const token = sessionStorage.getItem('token')
        const response = await axios.post('/api/crm/patients/check-or-create', {
          name: this.newAppointment.patient_name,
          birthdate: this.newAppointment.patient_birthdate
        }, {
          headers: { Authorization: `Bearer ${token}` }
        })
        
        if (response.data.success) {
          this.foundPatient = response.data.patient
          this.newAppointment.patient_id = response.data.patient.id
        }
      } catch (error) {
        console.error('환자 확인 오류:', error)
        this.foundPatient = null
        this.newAppointment.patient_id = null
      } finally {
        this.checkingPatient = false
      }
    },
    async checkAndCreateAppointment() {
      // 먼저 환자 확인/생성
      if (!this.newAppointment.patient_name || !this.newAppointment.patient_birthdate) {
        alert('환자 이름과 생년월일을 입력해주세요.')
        return
      }
      
      try {
        const token = sessionStorage.getItem('token')
        
        // 환자 확인/생성
        const patientResponse = await axios.post('/api/crm/patients/check-or-create', {
          name: this.newAppointment.patient_name,
          birthdate: this.newAppointment.patient_birthdate
        }, {
          headers: { Authorization: `Bearer ${token}` }
        })
        
        if (!patientResponse.data.success) {
          alert('환자 확인/생성에 실패했습니다.')
          return
        }
        
        const patientId = patientResponse.data.patient.id
        
        // 예약 날짜/시간 검증
        if (!this.newAppointment.appointment_date) {
          alert('예약 날짜와 시간을 선택해주세요.')
          return
        }
        
        // 예약 생성
        const appointmentDateTime = new Date(this.newAppointment.appointment_date)
        
        // 유효한 날짜인지 확인
        if (isNaN(appointmentDateTime.getTime())) {
          alert('올바른 날짜와 시간을 선택해주세요.')
          return
        }
        
        const appointmentDate = appointmentDateTime.toISOString().slice(0, 19).replace('T', ' ')
        const appointmentTime = appointmentDateTime.toTimeString().slice(0, 8)
        
        console.log('📋 예약 생성 요청 데이터:', {
          patient_id: patientId,
          doctor_id: this.newAppointment.doctor_id,
          selectedDoctorIds: this.selectedDoctorIds,
          appointment_date: appointmentDate,
          appointment_time: appointmentTime,
          reason: this.newAppointment.reason,
          department_id: this.newAppointment.department_id
        })
        
        // 선택된 의사들 (최대 2명)
        const doctorIds = this.selectedDoctorIds.length > 0 ? this.selectedDoctorIds : null
        
        const response = await axios.post('/api/appointments', {
          patient_id: patientId,
          doctor_id: this.newAppointment.doctor_id || null, // 첫 번째 의사 ID
          doctor_ids: doctorIds, // 선택된 모든 의사 ID 배열
          department_id: this.newAppointment.department_id || null, // 진료과 ID
          appointment_date: appointmentDate,
          appointment_time: appointmentTime,
          reason: this.newAppointment.reason || '',
          notes: this.newAppointment.notes || '',
          reception_type: 'desk'
        }, {
          headers: { Authorization: `Bearer ${token}` }
        })
        
        console.log('📋 예약 생성 응답:', response.data)
        
        if (response.data.success) {
          alert('예약이 생성되었습니다.')
          this.showCreateModal = false
          this.resetCreateForm()
          this.loadAppointments()
        } else {
          alert(response.data.error || '예약 생성에 실패했습니다.')
        }
      } catch (error) {
        console.error('❌ 예약 생성 오류:', error)
        console.error('❌ 오류 상세:', {
          message: error.message,
          response: error.response?.data,
          status: error.response?.status,
          statusText: error.response?.statusText
        })
        const errorMsg = error.response?.data?.error || error.message || '예약 생성에 실패했습니다.'
        alert(`예약 생성 오류: ${errorMsg}`)
      }
    },
    resetCreateForm() {
      this.newAppointment = {
        patient_name: '',
        patient_birthdate: '',
        patient_id: null,
        doctor_id: null,
        appointment_date: '',
        reason: ''
      }
      this.foundPatient = null
      this.selectedDoctorIds = []
    },
    async cancelAppointment(appointmentId) {
      if (!confirm('예약을 취소하시겠습니까?')) return
      
      try {
        const token = sessionStorage.getItem('token')
        const response = await axios.post(`/api/appointments/${appointmentId}/cancel`, {}, {
          headers: { Authorization: `Bearer ${token}` }
        })
        
        if (response.data.success) {
          alert('예약이 취소되었습니다.')
          this.loadAppointments()
        }
      } catch (error) {
        console.error('예약 취소 오류:', error)
        alert(error.response?.data?.error || '예약 취소에 실패했습니다.')
      }
    },
    viewAppointment(appointment) {
      // TODO: 예약 상세 화면 구현
      console.log('예약 상세:', appointment)
    },
    formatDateTime(dateTimeStr) {
      if (!dateTimeStr) return '-'
      const dt = new Date(dateTimeStr)
      return dt.toLocaleString('ko-KR')
    },
    getStatusText(status) {
      const statusMap = {
        'scheduled': '예약됨',
        'confirmed': '확정',
        'completed': '완료',
        'cancelled': '취소',
        'no_show': '불참'
      }
      return statusMap[status] || status
    }
  }
}
</script>

<style scoped>
.appointment-management {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h1 {
  margin: 0;
}

.filters {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.filters select,
.filters input {
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.appointments-list {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: #f5f5f5;
}

th, td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge.scheduled {
  background: #e3f2fd;
  color: #1976d2;
}

.status-badge.confirmed {
  background: #fff3e0;
  color: #f57c00;
}

.status-badge.completed {
  background: #e8f5e9;
  color: #388e3c;
}

.status-badge.cancelled {
  background: #ffebee;
  color: #d32f2f;
}

.status-badge.no_show {
  background: #fafafa;
  color: #616161;
}

button {
  padding: 6px 12px;
  margin: 0 4px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  background: #f5f5f5;
}

.btn-primary {
  background: #1976d2;
  color: white;
}

.btn-primary:hover {
  background: #1565c0;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  padding: 30px;
  border-radius: 8px;
  width: 90%;
  max-width: 500px;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: 500;
}

.form-row {
  display: flex;
  gap: 10px;
}

.form-group input,
.form-group textarea,
.form-select {
  width: 100%;
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  box-sizing: border-box;
}

.form-select {
  background: white;
  cursor: pointer;
}

.form-group textarea {
  min-height: 80px;
  resize: vertical;
}

.form-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 20px;
}

.patient-info {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.patient-found-info {
  padding: 10px;
  background: #e8f5e9;
  border-radius: 4px;
  border: 1px solid #4caf50;
  font-size: 14px;
  color: #2e7d32;
}

.patient-new-info {
  padding: 10px;
  background: #e3f2fd;
  border-radius: 4px;
  border: 1px solid #2196f3;
  font-size: 14px;
  color: #1565c0;
}

.doctor-selection {
  border: 1px solid #ddd;
  border-radius: 4px;
  padding: 10px;
  max-height: 200px;
  overflow-y: auto;
  background: #f9f9f9;
}

.doctor-checkbox-item {
  margin-bottom: 8px;
}

.doctor-checkbox-item:last-child {
  margin-bottom: 0;
}

.checkbox-label {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 6px;
  border-radius: 4px;
  transition: background 0.2s;
}

.checkbox-label:hover {
  background: #f0f0f0;
}

.checkbox-label input[type="checkbox"] {
  margin-right: 8px;
  width: auto;
  cursor: pointer;
}

.warning-message {
  margin-top: 10px;
  padding: 8px;
  background: #fff3cd;
  border: 1px solid #ffc107;
  border-radius: 4px;
  color: #856404;
  font-size: 13px;
}
</style>

