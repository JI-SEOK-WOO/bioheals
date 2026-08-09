<template>
  <div class="tablet-reception">
    <h1>태블릿 접수</h1>

    <div class="reception-form">
      <h2>환자 접수</h2>
      <form @submit.prevent="registerReception">
        <div class="form-group">
          <label>환자 이름 *</label>
          <input type="text" v-model="receptionForm.name" required />
        </div>
        <div class="form-group">
          <label>전화번호 *</label>
          <input type="tel" v-model="receptionForm.phone" required />
        </div>
        <div class="form-group">
          <label>생년월일</label>
          <input type="date" v-model="receptionForm.birthdate" />
        </div>
        <div class="form-row">
          <div class="form-group">
            <label>의사 ID (선택)</label>
            <input type="number" v-model.number="receptionForm.doctor_id" />
          </div>
          <div class="form-group">
            <label>진료과 ID (선택)</label>
            <input type="number" v-model.number="receptionForm.department_id" />
          </div>
        </div>
        <div class="form-group">
          <label>예약 일시 *</label>
          <input type="datetime-local" v-model="receptionForm.appointment_date" required />
        </div>
        <div class="form-group">
          <label>내원사유</label>
          <textarea v-model="receptionForm.reason" rows="3"></textarea>
        </div>
        <button type="submit" class="btn-primary">접수하기</button>
      </form>
    </div>

    <div class="recent-receptions" v-if="recentReceptions.length > 0">
      <h2>최근 접수 내역</h2>
      <table>
        <thead>
          <tr>
            <th>접수 시간</th>
            <th>환자명</th>
            <th>예약 일시</th>
            <th>상태</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="reception in recentReceptions" :key="reception.id">
            <td>{{ formatDateTime(reception.created_at) }}</td>
            <td>{{ reception.patient_name }}</td>
            <td>{{ formatDateTime(reception.appointment_date) }}</td>
            <td>
              <span :class="['status-badge', reception.status]">
                {{ getStatusText(reception.status) }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'TabletReception',
  data() {
    return {
      receptionForm: {
        name: '',
        phone: '',
        birthdate: '',
        doctor_id: null,
        department_id: null,
        appointment_date: '',
        reason: ''
      },
      recentReceptions: []
    }
  },
  mounted() {
    this.loadRecentReceptions()
  },
  methods: {
    async registerReception() {
      try {
        // 1. 환자 정보로 사용자 검색 또는 생성
        let patientId = null
        
        // 전화번호로 사용자 검색
        const token = sessionStorage.getItem('token')
        // TODO: 사용자 검색 API 호출 (현재는 간단히 예약만 생성)
        
        // 2. 예약 생성
        const appointmentDateTime = new Date(this.receptionForm.appointment_date)
        const appointmentDate = appointmentDateTime.toISOString().slice(0, 19).replace('T', ' ')
        const appointmentTime = appointmentDateTime.toTimeString().slice(0, 8)
        
        const response = await axios.post('/api/appointments', {
          patient_id: patientId || 1, // 임시: 실제로는 환자 검색/생성 로직 필요
          doctor_id: this.receptionForm.doctor_id || null,
          department_id: this.receptionForm.department_id || null,
          appointment_date: appointmentDate,
          appointment_time: appointmentTime,
          reason: this.receptionForm.reason,
          reception_type: 'tablet'
        }, {
          headers: { Authorization: `Bearer ${token}` }
        })
        
        if (response.data.success) {
          alert('접수가 완료되었습니다.')
          this.resetForm()
          this.loadRecentReceptions()
        }
      } catch (error) {
        console.error('접수 오류:', error)
        alert(error.response?.data?.error || '접수에 실패했습니다.')
      }
    },
    async loadRecentReceptions() {
      try {
        const token = sessionStorage.getItem('token')
        const response = await axios.get('/api/appointments', {
          headers: { Authorization: `Bearer ${token}` },
          params: {
            reception_type: 'tablet',
            status: 'scheduled'
          }
        })
        
        if (response.data.success) {
          this.recentReceptions = response.data.appointments.slice(0, 10)
        }
      } catch (error) {
        console.error('최근 접수 내역 로드 오류:', error)
      }
    },
    resetForm() {
      this.receptionForm = {
        name: '',
        phone: '',
        birthdate: '',
        doctor_id: null,
        department_id: null,
        appointment_date: '',
        reason: ''
      }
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
.tablet-reception {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

h1 {
  margin-bottom: 30px;
}

.reception-form {
  background: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  margin-bottom: 30px;
}

.reception-form h2 {
  margin-top: 0;
  margin-bottom: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
}

.form-group {
  margin-bottom: 15px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: 500;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  box-sizing: border-box;
  font-size: 16px;
}

.form-group textarea {
  resize: vertical;
}

.btn-primary {
  padding: 12px 24px;
  background: #1976d2;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  cursor: pointer;
  margin-top: 10px;
}

.btn-primary:hover {
  background: #1565c0;
}

.recent-receptions {
  background: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.recent-receptions h2 {
  margin-top: 0;
  margin-bottom: 20px;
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
</style>








<<<<<<< HEAD

=======
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
