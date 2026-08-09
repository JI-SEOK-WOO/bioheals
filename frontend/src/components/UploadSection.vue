<template>
  <div class="upload-section" :class="{ 'has-result': result }">
    <div class="section-header">
      <h3 class="section-title">
        <span class="icon">{{ icon }}</span>
        {{ title }}
      </h3>
      <span v-if="result" class="status-badge">✓ 완료</span>
    </div>

    <div class="upload-area">
      <div v-if="!result" class="upload-zone" @click="triggerFileInput">
        <input
          ref="fileInput"
          type="file"
          multiple
          accept=".pdf,image/*,.png,.jpg,.jpeg,.webp"
          @change="handleFileSelect"
          style="display: none"
        />
        <div class="upload-icon">📤</div>
        <p class="upload-text">이름 파일 선택하기 (PDF / PNG / JPG)</p>
        <p class="upload-hint">PNG, JPG는 여러 개 선택 가능 · 또는 파일을 여기에 드래그 & 드롭</p>
        <p v-if="selectedFile" class="selected-file">
          선택된 파일: {{ selectedFile.name }}
          <span v-if="selectedFilesCount > 1">외 {{ selectedFilesCount - 1 }}개</span>
        </p>
      </div>

      <div v-else class="result-preview">
        <h4>✅ 분석 결과</h4>

        <!-- 위암검진 상세 결과 -->
        <div v-if="examType === 'stomach' && displayResult" class="gastric-detail">
          <!-- 기본 정보 -->
          <div class="result-section">
            <h5 class="section-title">📋 기본 정보</h5>
            <div class="result-grid">
              <div v-if="displayResult.name" class="result-item">
                <span class="result-label">이름:</span>
                <span class="result-value">{{ displayResult.name }}</span>
              </div>
              <div v-if="displayResult.gastric_exam_date" class="result-item">
                <span class="result-label">검사일:</span>
                <span class="result-value">{{ displayResult.gastric_exam_date }}</span>
              </div>
              <div v-if="displayResult.gastric_judgment_date" class="result-item">
                <span class="result-label">판정일:</span>
                <span class="result-value">{{ displayResult.gastric_judgment_date }}</span>
              </div>
              <div v-if="displayResult.institution_name" class="result-item">
                <span class="result-label">검진기관:</span>
                <span class="result-value">{{ displayResult.institution_name }}</span>
              </div>
              <div v-if="displayResult.gastric_exam_method" class="result-item">
                <span class="result-label">검사방법:</span>
                <span class="result-value">{{ displayResult.gastric_exam_method }}</span>
              </div>
              <div v-if="displayResult.gastric_doctor" class="result-item">
                <span class="result-label">판정의사:</span>
                <span class="result-value">{{ displayResult.gastric_doctor }}</span>
              </div>
              <div v-if="displayResult.gastric_doctor_license" class="result-item">
                <span class="result-label">면허번호:</span>
                <span class="result-value">{{ displayResult.gastric_doctor_license }}</span>
              </div>
            </div>
          </div>

          <!-- 부위별 소견 -->
          <div v-if="displayResult.gastric_findings" class="result-section">
            <h5 class="section-title">🔍 부위별 소견</h5>
            <div class="result-text">{{ displayResult.gastric_findings }}</div>
          </div>

          <!-- 진단 및 검사 -->
          <div class="result-section">
            <h5 class="section-title">🏥 진단 및 검사</h5>
            <div class="result-grid">
              <div v-if="displayResult.gastric_diagnoses" class="result-item full-width">
                <span class="result-label">진단명:</span>
                <span class="result-value highlight">{{ displayResult.gastric_diagnoses }}</span>
              </div>
              <div v-if="displayResult.gastric_symptoms" class="result-item full-width">
                <span class="result-label">임상 증상:</span>
                <span class="result-value">{{ displayResult.gastric_symptoms }}</span>
              </div>
              <div v-if="displayResult.gastric_biopsy" class="result-item">
                <span class="result-label">조직검사:</span>
                <span class="result-value">{{ displayResult.gastric_biopsy }}</span>
              </div>
              <div v-if="displayResult.gastric_pathology" class="result-item full-width">
                <span class="result-label">조직검사 결과:</span>
                <span class="result-value highlight">{{ displayResult.gastric_pathology }}</span>
              </div>
              <div v-if="displayResult.gastric_clo_test" class="result-item">
                <span class="result-label">CLO 검사:</span>
                <span class="result-value">{{ displayResult.gastric_clo_test }}</span>
              </div>
            </div>
          </div>

          <!-- 종합 소견 -->
          <div v-if="displayResult.gastric_endoscopy_summary" class="result-section">
            <h5 class="section-title">📝 내시경 소견</h5>
            <div class="result-text">{{ displayResult.gastric_endoscopy_summary }}</div>
          </div>

          <!-- 판정 및 권고사항 -->
          <div class="result-section">
            <h5 class="section-title">⚕️ 판정 및 권고사항</h5>
            <div class="result-grid">
              <div v-if="displayResult.gastric_cancer_judgment" class="result-item">
                <span class="result-label">판정:</span>
                <span class="result-value highlight">{{ displayResult.gastric_cancer_judgment }}</span>
              </div>
              <div v-if="displayResult.gastric_recommendation" class="result-item full-width">
                <span class="result-label">권고사항:</span>
                <span class="result-value">{{ displayResult.gastric_recommendation }}</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 일반 결과 표시 (위암검진이 아닌 경우) -->
        <div v-else class="result-grid">
          <div class="result-item" v-for="(value, key) in displayResult" :key="key">
            <span class="result-label">{{ formatLabel(key) }}:</span>
            <span class="result-value">{{ value }}</span>
          </div>
        </div>

        <button @click="resetUpload" class="btn-reset">다시 업로드</button>
      </div>
    </div>

    <!-- 업로드 버튼 -->
    <div v-if="selectedFile && !result && !isUploading" class="upload-button-wrapper">
      <button @click="uploadFile" class="btn-upload">
        {{ icon }} 업로드 및 분석하기
      </button>
    </div>

    <!-- 로딩 상태 -->
    <div v-if="isUploading" class="uploading-status">
      <div class="spinner"></div>
      <p>분석 중... 잠시만 기다려주세요</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  title: String,
  icon: String,
  examType: String,
  result: Object
})

const emit = defineEmits(['upload'])

const fileInput = ref(null)
const selectedFile = ref(null)
const selectedFiles = ref([])
const isUploading = ref(false)

const selectedFilesCount = computed(() => selectedFiles.value.length)

const displayResult = computed(() => {
  if (!props.result) return null

  // 결과 데이터를 표시 가능한 형태로 변환
  const display = {}
  for (const [key, value] of Object.entries(props.result)) {
    if (value !== null && value !== undefined && key !== 'id') {
      // 중첩된 객체 처리 (예: gastric_findings)
      if (typeof value === 'object' && !Array.isArray(value)) {
        // 객체를 문자열로 변환
        const subItems = []
        for (const [subKey, subValue] of Object.entries(value)) {
          const subLabel = formatSubLabel(subKey)
          subItems.push(`${subLabel}: ${subValue}`)
        }
        display[key] = subItems.join(', ')
      } else {
        display[key] = value
      }
    }
  }
  return display
})

const formatSubLabel = (key) => {
  const labels = {
    esophagus: '식도',
    fundus: '위저부',
    body: '위체부',
    angle: '위각부',
    antrum: '위전정부',
    duodenum: '십이지장'
  }
  return labels[key] || key
}

const triggerFileInput = () => {
  fileInput.value?.click()
}

const handleFileSelect = (event) => {
  const files = Array.from(event.target.files || [])
  if (!files.length) return

  const validFiles = []

  for (const f of files) {
    const mime = f.type || ''
    const name = f.name ? f.name.toLowerCase() : ''

    const isPdf = mime === 'application/pdf' || name.endsWith('.pdf')
    const isImage =
      mime.startsWith('image/') ||
      name.endsWith('.png') ||
      name.endsWith('.jpg') ||
      name.endsWith('.jpeg') ||
      name.endsWith('.webp')

    if (isPdf || isImage) {
      validFiles.push(f)
    }
  }

  if (!validFiles.length) {
    alert('PDF, PNG, JPG 형식의 건강검진 결과 파일만 업로드 가능합니다.')
    selectedFile.value = null
    selectedFiles.value = []
    return
  }

  selectedFiles.value = validFiles
  selectedFile.value = validFiles[0]
}

const uploadFile = async () => {
  const filesToUpload = selectedFiles.value.length ? selectedFiles.value : (selectedFile.value ? [selectedFile.value] : [])
  if (!filesToUpload.length) return

  isUploading.value = true

  try {
    for (const file of filesToUpload) {
      await emit('upload', {
        examType: props.examType,
        file
      })
    }
  } finally {
    setTimeout(() => {
      isUploading.value = false
    }, 1000)
  }
}

const resetUpload = () => {
  selectedFile.value = null
  selectedFiles.value = []
  if (fileInput.value) {
    fileInput.value.value = ''
  }
  emit('upload', {
    examType: props.examType,
    file: null
  })
}

const formatLabel = (key) => {
  const labels = {
    // 기본 정보
    name: '이름',
    exam_date: '검진일',
    institution_name: '검진기관',
    status: '상태',

    // 체격검사
    height: '키',
    weight: '몸무게',
    bmi: 'BMI',
    waist_circumference: '허리둘레',

    // 혈압
    blood_pressure_systolic: '수축기혈압',
    blood_pressure_diastolic: '이완기혈압',
    blood_pressure_status: '혈압상태',

    // 혈액검사
    blood_sugar: '공복혈당',
    blood_sugar_status: '혈당상태',
    hemoglobin: '혈색소',
    total_cholesterol: '총콜레스테롤',
    hdl_cholesterol: 'HDL 콜레스테롤',
    ldl_cholesterol: 'LDL 콜레스테롤',
    triglycerides: '중성지방',

    // 신장/간 기능
    creatinine: '크레아티닌',
    egfr: 'eGFR',
    ast: 'AST',
    alt: 'ALT',
    gamma_gtp: 'γGTP',

    // 위암검진 (위내시경)
    gastric_exam_date: '위내시경 검사일',
    gastric_judgment_date: '판정일',
    gastric_exam_method: '검사방법',
    gastric_diagnoses: '진단명',
    gastric_endoscopy_summary: '내시경 소견',
    gastric_biopsy: '조직검사',
    gastric_clo_test: 'CLO 검사',
    gastric_pathology: '조직검사 결과',
    gastric_symptoms: '임상 증상',
    gastric_cancer_judgment: '위암검진 판정',
    gastric_recommendation: '권고사항',
    gastric_findings: '부위별 소견',
    gastric_doctor: '판정의사',
    gastric_doctor_license: '의사 면허번호',

    // 간암검진
    liver_ultrasound_date: '간 초음파 검사일',
    ultrasound_result: '초음파 결과',
    afp: 'AFP',
    liver_cancer_judgment: '간암검진 판정',

    // 대장암검진
    fecal_occult_blood: '분변잠혈검사',
    colon_cancer_judgment: '대장암검진 판정',

    // 심뇌혈관
    cardiovascular_risk_score: '위험도점수',
    cardiovascular_risk_grade: '위험도등급',
    risk_grade: '위험도등급',

    // 기타
    judgment: '판정'
  }
  return labels[key] || key
}
</script>

<style scoped>
.upload-section {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
  transition: all 0.3s ease;
}

.upload-section:hover {
  box-shadow: 0 8px 12px rgba(0, 0, 0, 0.1);
}

.upload-section.has-result {
  border: 2px solid #48bb78;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-title {
  font-size: 1.4rem;
  font-weight: 600;
  color: #2d3748;
  display: flex;
  align-items: center;
  gap: 8px;
}

.icon {
  font-size: 1.6rem;
}

.status-badge {
  background: #48bb78;
  color: white;
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
}

.upload-area {
  min-height: 200px;
}

.upload-zone {
  border: 3px dashed #cbd5e0;
  border-radius: 12px;
  padding: 40px 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
}

.upload-zone:hover {
  border-color: #667eea;
  background: #f7fafc;
}

.upload-icon {
  font-size: 3rem;
  margin-bottom: 12px;
}

.upload-text {
  font-size: 1.1rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 8px;
}

.upload-hint {
  font-size: 0.9rem;
  color: #718096;
}

.selected-file {
  margin-top: 16px;
  padding: 12px;
  background: #edf2f7;
  border-radius: 8px;
  color: #2d3748;
  font-weight: 500;
}

.upload-button-wrapper {
  margin-top: 20px;
  text-align: center;
}

.btn-upload {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 14px 32px;
  border-radius: 8px;
  font-size: 1.05rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-upload:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 12px rgba(102, 126, 234, 0.4);
}

.uploading-status {
  text-align: center;
  padding: 32px;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #e2e8f0;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.result-preview {
  background: #f7fafc;
  border-radius: 12px;
  padding: 24px;
}

.result-preview h4 {
  font-size: 1.2rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 16px;
}

.result-grid {
  display: grid;
  gap: 12px;
  margin-bottom: 20px;
}

.result-item {
  display: flex;
  justify-content: space-between;
  padding: 10px;
  background: white;
  border-radius: 6px;
}

.result-label {
  font-weight: 600;
  color: #4a5568;
}

.result-value {
  color: #2d3748;
}

.btn-reset {
  background: #e2e8f0;
  color: #2d3748;
  border: none;
  padding: 10px 20px;
  border-radius: 6px;
  font-size: 0.95rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-reset:hover {
  background: #cbd5e0;
}

/* 위암검진 상세 결과 스타일 */
.gastric-detail {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.result-section {
  background: white;
  border-radius: 8px;
  padding: 16px;
  border-left: 4px solid #667eea;
}

.section-title {
  font-size: 1.05rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.result-text {
  background: #f7fafc;
  padding: 12px;
  border-radius: 6px;
  color: #2d3748;
  line-height: 1.6;
}

.result-value.highlight {
  color: #667eea;
  font-weight: 600;
}

.result-item.full-width {
  grid-column: 1 / -1;
}
</style>
