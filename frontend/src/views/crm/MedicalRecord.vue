<template>
  <div class="medical-record">
    <div class="header">
      <h1>진료 기록 (EMR)</h1>
      <button class="btn-primary" @click="showCreateModal = true">새 진료 기록 작성</button>
    </div>

    <!-- 필터 -->
    <div class="filters">
      <input type="number" v-model.number="filters.patient_id" placeholder="환자 ID" @change="loadRecords" />
      <input type="date" v-model="filters.start_date" @change="loadRecords" />
      <input type="date" v-model="filters.end_date" @change="loadRecords" />
    </div>

    <!-- 진료 기록 목록 -->
    <div class="records-list">
      <table>
        <thead>
          <tr>
            <th>내원일시</th>
            <th>환자명</th>
            <th>의사명</th>
            <th>주소</th>
            <th>진단명</th>
            <th>진료비</th>
            <th>작업</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="record in records" :key="record.id">
            <td>{{ formatDateTime(record.visit_date) }}</td>
            <td>{{ record.patient_name }}</td>
            <td>{{ record.doctor_name }}</td>
            <td>{{ record.chief_complaint || '-' }}</td>
            <td>{{ record.diagnosis || '-' }}</td>
            <td>{{ formatCurrency(record.patient_amount) }}</td>
            <td>
              <button @click="viewRecord(record.id)">상세</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 진료 기록 생성 모달 -->
    <div v-if="showCreateModal" class="modal-overlay" @click.self="showCreateModal = false">
      <div class="modal-content large">
        <h2>새 진료 기록 작성</h2>
        <form @submit.prevent="createRecord">
          <div class="form-row">
            <div class="form-group">
              <label>환자 ID *</label>
              <input type="number" v-model.number="newRecord.patient_id" required />
            </div>
            <div class="form-group">
              <label>예약 ID (선택)</label>
              <input type="number" v-model.number="newRecord.appointment_id" />
            </div>
          </div>
          <div class="form-group">
            <label>주소 (Chief Complaint)</label>
            <textarea v-model="newRecord.chief_complaint" rows="2"></textarea>
          </div>
          <div class="form-group">
            <label>현병력 (Present Illness)</label>
            <textarea v-model="newRecord.present_illness" rows="4"></textarea>
          </div>
          <div class="form-group">
            <label>과거력 (Past History)</label>
            <textarea v-model="newRecord.past_history" rows="3"></textarea>
          </div>
          <div class="form-group">
            <label>신체검진 (Physical Examination)</label>
            <textarea v-model="newRecord.physical_examination" rows="3"></textarea>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>진단명</label>
              <input type="text" v-model="newRecord.diagnosis" />
            </div>
            <div class="form-group">
              <label>상병코드 (ICD-10)</label>
              <input type="text" v-model="newRecord.diagnosis_code" />
            </div>
          </div>
          <div class="form-group">
            <label>치료 내용</label>
            <textarea v-model="newRecord.treatment" rows="3"></textarea>
          </div>
          <div class="form-group">
            <label>처방</label>
            <textarea v-model="newRecord.prescription" rows="3"></textarea>
          </div>
          <div class="form-group">
            <label>퇴원지시/안내사항</label>
            <textarea v-model="newRecord.instructions" rows="2"></textarea>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>총 진료비</label>
              <input type="number" v-model.number="newRecord.total_amount" />
            </div>
            <div class="form-group">
              <label>보험 적용 금액</label>
              <input type="number" v-model.number="newRecord.insurance_amount" />
            </div>
            <div class="form-group">
              <label>본인부담금</label>
              <input type="number" v-model.number="newRecord.patient_amount" />
            </div>
          </div>
          <div class="form-actions">
            <button type="submit" class="btn-primary">저장</button>
            <button type="button" @click="showCreateModal = false">취소</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 진료 기록 상세 모달 -->
    <div v-if="selectedRecord" class="modal-overlay" @click.self="selectedRecord = null">
      <div class="modal-content large">
        <h2>진료 기록 상세</h2>
        <div class="record-detail">
          <div class="detail-section">
            <h3>기본 정보</h3>
            <p><strong>환자:</strong> {{ selectedRecord.patient_name }}</p>
            <p><strong>의사:</strong> {{ selectedRecord.doctor_name }}</p>
            <p><strong>내원일시:</strong> {{ formatDateTime(selectedRecord.visit_date) }}</p>
          </div>
          <div class="detail-section" v-if="selectedRecord.chief_complaint">
            <h3>주소</h3>
            <p>{{ selectedRecord.chief_complaint }}</p>
          </div>
          <div class="detail-section" v-if="selectedRecord.present_illness">
            <h3>현병력</h3>
            <p>{{ selectedRecord.present_illness }}</p>
          </div>
          <div class="detail-section" v-if="selectedRecord.diagnosis">
            <h3>진단</h3>
            <p><strong>진단명:</strong> {{ selectedRecord.diagnosis }}</p>
            <p v-if="selectedRecord.diagnosis_code"><strong>상병코드:</strong> {{ selectedRecord.diagnosis_code }}</p>
          </div>
          <div class="detail-section" v-if="selectedRecord.treatment">
            <h3>치료 내용</h3>
            <p>{{ selectedRecord.treatment }}</p>
          </div>
          <div class="detail-section" v-if="selectedRecord.images && selectedRecord.images.length > 0">
            <h3>의료 이미지</h3>
            <div class="image-gallery">
              <img v-for="img in selectedRecord.images" :key="img.id" :src="img.file_path" :alt="img.description" />
            </div>
          </div>
        </div>
        <div class="form-actions">
          <button @click="selectedRecord = null">닫기</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'MedicalRecord',
  data() {
    return {
      records: [],
      filters: {
        patient_id: null,
        start_date: '',
        end_date: ''
      },
      showCreateModal: false,
      selectedRecord: null,
      newRecord: {
        patient_id: null,
        appointment_id: null,
        chief_complaint: '',
        present_illness: '',
        past_history: '',
        physical_examination: '',
        diagnosis: '',
        diagnosis_code: '',
        treatment: '',
        prescription: '',
        instructions: '',
        total_amount: 0,
        insurance_amount: 0,
        patient_amount: 0
      }
    }
  },
  mounted() {
    this.loadRecords()
  },
  methods: {
    async loadRecords() {
      try {
        const token = sessionStorage.getItem('token')
        const params = {}
        
        if (this.filters.patient_id) params.patient_id = this.filters.patient_id
        if (this.filters.start_date) params.start_date = this.filters.start_date
        if (this.filters.end_date) params.end_date = this.filters.end_date
        
        const response = await axios.get('/api/medical-records', {
          headers: { Authorization: `Bearer ${token}` },
          params
        })
        
        if (response.data.success) {
          this.records = response.data.medical_records
        }
      } catch (error) {
        console.error('진료 기록 목록 로드 오류:', error)
        alert('진료 기록 목록을 불러오는데 실패했습니다.')
      }
    },
    async createRecord() {
      try {
        const token = sessionStorage.getItem('token')
        const visitDate = new Date().toISOString().slice(0, 19).replace('T', ' ')
        
        const response = await axios.post('/api/medical-records', {
          ...this.newRecord,
          visit_date: visitDate
        }, {
          headers: { Authorization: `Bearer ${token}` }
        })
        
        if (response.data.success) {
          alert('진료 기록이 저장되었습니다.')
          this.showCreateModal = false
          this.resetNewRecord()
          this.loadRecords()
        }
      } catch (error) {
        console.error('진료 기록 생성 오류:', error)
        alert(error.response?.data?.error || '진료 기록 저장에 실패했습니다.')
      }
    },
    async viewRecord(recordId) {
      try {
        const token = sessionStorage.getItem('token')
        const response = await axios.get(`/api/medical-records/${recordId}`, {
          headers: { Authorization: `Bearer ${token}` }
        })
        
        if (response.data.success) {
          this.selectedRecord = response.data.medical_record
        }
      } catch (error) {
        console.error('진료 기록 조회 오류:', error)
        alert('진료 기록을 불러오는데 실패했습니다.')
      }
    },
    resetNewRecord() {
      this.newRecord = {
        patient_id: null,
        appointment_id: null,
        chief_complaint: '',
        present_illness: '',
        past_history: '',
        physical_examination: '',
        diagnosis: '',
        diagnosis_code: '',
        treatment: '',
        prescription: '',
        instructions: '',
        total_amount: 0,
        insurance_amount: 0,
        patient_amount: 0
      }
    },
    formatDateTime(dateTimeStr) {
      if (!dateTimeStr) return '-'
      const dt = new Date(dateTimeStr)
      return dt.toLocaleString('ko-KR')
    },
    formatCurrency(amount) {
      if (!amount) return '0원'
      return new Intl.NumberFormat('ko-KR').format(amount) + '원'
    }
  }
}
</script>

<style scoped>
.medical-record {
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

.filters input {
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.records-list {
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
  overflow-y: auto;
  padding: 20px;
}

.modal-content {
  background: white;
  padding: 30px;
  border-radius: 8px;
  width: 90%;
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content.large {
  max-width: 900px;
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
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  box-sizing: border-box;
}

.form-group textarea {
  resize: vertical;
}

.form-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 20px;
}

.record-detail {
  max-height: 70vh;
  overflow-y: auto;
}

.detail-section {
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.detail-section:last-child {
  border-bottom: none;
}

.detail-section h3 {
  margin-top: 0;
  color: #1976d2;
}

.detail-section p {
  margin: 8px 0;
  white-space: pre-wrap;
}

.image-gallery {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 10px;
}

.image-gallery img {
  width: 100%;
  height: 200px;
  object-fit: cover;
  border-radius: 4px;
  cursor: pointer;
}
</style>








<<<<<<< HEAD

=======
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
