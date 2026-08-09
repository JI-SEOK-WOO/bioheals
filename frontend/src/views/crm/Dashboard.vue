<template>
  <div class="dashboard">
    <h1>통계 대시보드</h1>

    <!-- 기간 선택 -->
    <div class="period-selector">
      <label>조회 기간:</label>
      <input type="month" v-model="selectedPeriod" @change="loadStatistics" />
      <button @click="loadStatistics">조회</button>
    </div>

    <!-- 월간 리포트 -->
    <div class="section">
      <h2>월간 리포트</h2>
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">총 예약 수</div>
          <div class="stat-value">{{ monthlyReport.total_appointments }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">완료된 예약</div>
          <div class="stat-value">{{ monthlyReport.completed_appointments }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">총 진료 기록</div>
          <div class="stat-value">{{ monthlyReport.total_records }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">총 매출</div>
          <div class="stat-value">{{ formatCurrency(monthlyReport.total_revenue) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">본인부담금 합계</div>
          <div class="stat-value">{{ formatCurrency(monthlyReport.total_patient_amount) }}</div>
        </div>
      </div>
    </div>

    <!-- 담당의별 매출 현황 -->
    <div class="section">
      <h2>담당의별 매출 현황</h2>
      <div class="chart-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>의사명</th>
              <th>진료 기록 수</th>
              <th>총 매출</th>
              <th>본인부담금</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in doctorRevenue" :key="item.doctor_id">
              <td>{{ item.doctor_name }}</td>
              <td>{{ item.record_count }}</td>
              <td>{{ formatCurrency(item.total_revenue) }}</td>
              <td>{{ formatCurrency(item.patient_amount) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- 상병코드별 현황 -->
    <div class="section">
      <h2>상병코드별 현황 (상위 20개)</h2>
      <div class="chart-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>상병코드</th>
              <th>진단명</th>
              <th>건수</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in diagnosisStats" :key="item.diagnosis_code">
              <td>{{ item.diagnosis_code }}</td>
              <td>{{ item.diagnosis }}</td>
              <td>{{ item.count }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'Dashboard',
  data() {
    const now = new Date()
    const year = now.getFullYear()
    const month = String(now.getMonth() + 1).padStart(2, '0')
    
    return {
      selectedPeriod: `${year}-${month}`,
      monthlyReport: {
        total_appointments: 0,
        completed_appointments: 0,
        total_records: 0,
        total_revenue: 0,
        total_patient_amount: 0
      },
      doctorRevenue: [],
      diagnosisStats: []
    }
  },
  mounted() {
    this.loadStatistics()
  },
  methods: {
    async loadStatistics() {
      const [year, month] = this.selectedPeriod.split('-')
      await Promise.all([
        this.loadMonthlyReport(year, month),
        this.loadDoctorRevenue(year, month),
        this.loadDiagnosisStats(year, month)
      ])
    },
    async loadMonthlyReport(year, month) {
      try {
        const token = sessionStorage.getItem('token')
        const response = await axios.get('/api/statistics/monthly-report', {
          headers: { Authorization: `Bearer ${token}` },
          params: { year: parseInt(year), month: parseInt(month) }
        })
        
        if (response.data.success) {
          this.monthlyReport = response.data.monthly_report
        }
      } catch (error) {
        console.error('월간 리포트 로드 오류:', error)
      }
    },
    async loadDoctorRevenue(year, month) {
      try {
        const token = sessionStorage.getItem('token')
        const response = await axios.get('/api/statistics/doctor-revenue', {
          headers: { Authorization: `Bearer ${token}` },
          params: { year: parseInt(year), month: parseInt(month) }
        })
        
        if (response.data.success) {
          this.doctorRevenue = response.data.doctor_revenue
        }
      } catch (error) {
        console.error('담당의별 매출 현황 로드 오류:', error)
      }
    },
    async loadDiagnosisStats(year, month) {
      try {
        const token = sessionStorage.getItem('token')
        const response = await axios.get('/api/statistics/diagnosis-stats', {
          headers: { Authorization: `Bearer ${token}` },
          params: { year: parseInt(year), month: parseInt(month) }
        })
        
        if (response.data.success) {
          this.diagnosisStats = response.data.diagnosis_stats
        }
      } catch (error) {
        console.error('상병코드별 현황 로드 오류:', error)
      }
    },
    formatCurrency(amount) {
      if (!amount) return '0원'
      return new Intl.NumberFormat('ko-KR').format(amount) + '원'
    }
  }
}
</script>

<style scoped>
.dashboard {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

h1 {
  margin-bottom: 30px;
}

.period-selector {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 30px;
}

.period-selector input {
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
}

.period-selector button {
  padding: 8px 16px;
  background: #1976d2;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.section {
  margin-bottom: 40px;
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.section h2 {
  margin-top: 0;
  margin-bottom: 20px;
  color: #333;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.stat-card {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
  text-align: center;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 10px;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #1976d2;
}

.chart-container {
  overflow-x: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table thead {
  background: #f5f5f5;
}

.data-table th,
.data-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

.data-table th {
  font-weight: 600;
  color: #333;
}
</style>








<<<<<<< HEAD

=======
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
