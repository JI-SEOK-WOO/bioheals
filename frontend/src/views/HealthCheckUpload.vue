<template>
  <div class="health-check-upload-page">
    <h1 class="page-title">🏥 건강검진 결과서 업로드 및 분석</h1>
    <p class="page-description">
      건강검진 결과서 PDF를 업로드하면 AI가 자동으로 분석하여 데이터베이스에 저장합니다.
    </p>

    <!-- 업로드 섹션들 -->
    <div class="upload-sections">
      <!-- 1. 일반건강검진 -->
      <UploadSection
        title="1. 일반건강검진"
        icon="📋"
        :examType="'general'"
        @upload="handleUpload"
        :result="results.general"
      />

      <!-- 2. 위암검진 -->
      <UploadSection
        title="2. 위암검진"
        icon="🔍"
        :examType="'stomach'"
        @upload="handleUpload"
        :result="results.stomach"
      />

      <!-- 3. 간암검진 -->
      <UploadSection
        title="3. 간암검진"
        icon="🫀"
        :examType="'liver'"
        @upload="handleUpload"
        :result="results.liver"
      />

      <!-- 4. 대장암검진 -->
      <UploadSection
        title="4. 대장암검진"
        icon="🩺"
        :examType="'colon'"
        @upload="handleUpload"
        :result="results.colon"
      />

      <!-- 5. 심뇌혈관질환 위험평가 -->
      <UploadSection
        title="5. 심뇌혈관질환 위험평가"
        icon="❤️"
        :examType="'cardiovascular'"
        @upload="handleUpload"
        :result="results.cardiovascular"
      />
    </div>

    <!-- 전체 분석 결과 요약 -->
    <div v-if="hasAnyResult" class="summary-section">
      <h2 class="summary-title">📊 종합 분석 결과</h2>
      <div class="summary-grid">
        <div v-for="(result, key) in results" :key="key" v-if="result" class="summary-card">
          <h3>{{ getSectionTitle(key) }}</h3>
          <div class="summary-content">
            <p><strong>이름:</strong> {{ result.name || 'N/A' }}</p>
            <p><strong>검진일:</strong> {{ result.exam_date || 'N/A' }}</p>
            <p><strong>상태:</strong> {{ result.status || '분석 완료' }}</p>
          </div>
        </div>
      </div>

      <!-- 결과 페이지로 이동 버튼 -->
      <div class="action-buttons">
        <button @click="goToResults" class="btn-primary">
          전체 분석 결과 확인하기 →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import UploadSection from '../components/UploadSection.vue'

const router = useRouter()

const results = ref({
  general: null,
  stomach: null,
  liver: null,
  colon: null,
  cardiovascular: null
})

const hasAnyResult = computed(() => {
  return Object.values(results.value).some(r => r !== null)
})

const handleUpload = async ({ examType, file }) => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('exam_type', examType)

  try {
    const response = await fetch('http://localhost:5000/api/upload-health-check', {
      method: 'POST',
      body: formData
    })

    const data = await response.json()

    if (data.success) {
      results.value[examType] = data.data || { status: '업로드 성공' }
      alert(`${getSectionTitle(examType)} 업로드 및 분석 완료!`)
    } else {
      alert(`업로드 실패: ${data.error}`)
    }
  } catch (error) {
    console.error('Upload error:', error)
    alert('업로드 중 오류가 발생했습니다.')
  }
}

const getSectionTitle = (key) => {
  const titles = {
    general: '일반건강검진',
    stomach: '위암검진',
    liver: '간암검진',
    colon: '대장암검진',
    cardiovascular: '심뇌혈관질환 위험평가'
  }
  return titles[key] || key
}

const goToResults = () => {
  router.push('/result')
}
</script>

<style scoped>
.health-check-upload-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 20px;
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  text-align: center;
  margin-bottom: 12px;
  color: #1a202c;
}

.page-description {
  text-align: center;
  color: #718096;
  margin-bottom: 40px;
  font-size: 1.1rem;
}

.upload-sections {
  display: flex;
  flex-direction: column;
  gap: 24px;
  margin-bottom: 40px;
}

.summary-section {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  padding: 32px;
  color: white;
  margin-top: 40px;
}

.summary-title {
  font-size: 1.75rem;
  font-weight: 700;
  margin-bottom: 24px;
  text-align: center;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.summary-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 12px;
  padding: 20px;
  color: #1a202c;
}

.summary-card h3 {
  font-size: 1.1rem;
  font-weight: 600;
  margin-bottom: 12px;
  color: #667eea;
}

.summary-content p {
  margin: 8px 0;
  font-size: 0.95rem;
}

.action-buttons {
  text-align: center;
}

.btn-primary {
  background: white;
  color: #667eea;
  border: none;
  padding: 14px 32px;
  border-radius: 8px;
  font-size: 1.1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.2);
}
</style>
