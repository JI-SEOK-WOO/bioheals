<template>
  <section class="result-section">
    <h2 class="page-title">✨ AI 분석 결과 ✨</h2>

    <!-- Fallback 응답 알림 -->
    <div v-if="isFallback" class="block fallback-notice">
      <div class="fallback-alert">
        <p class="fallback-title">⚠️ 참고 안내</p>
        <p class="fallback-message">
          현재 AI 서비스에 일시적인 문제가 있어, 동의보감 자료를 기반으로 한 기본 참고 정보를 제공합니다.
          정확한 진단은 반드시 병원에서 직접 받아야 합니다.
        </p>
      </div>
    </div>

    <!-- 결제 완료 후 문진 제출 중 로딩 -->
    <div v-if="processingPayment" class="block text-center">
      <div class="loading-analysis">
        <div class="loading-spinner"></div>
        <p class="loading-text">💳 결제가 완료되었습니다. 문진을 제출하고 AI 분석을 생성하고 있습니다...</p>
        <p class="loading-subtext">잠시만 기다려주세요.</p>
      </div>
    </div>

    <!-- 데이터가 없을 때 메시지 (결제 처리 중이 아닐 때만 표시) -->
    <div v-else-if="!processingPayment && !aiReply && !hasConsultationData && !hasHealthCheckData && !hasMedicalImageData" class="block text-center text-gray-500">
      <p>AI 분석 결과가 없습니다. 먼저 문진을 완료해주세요.</p>
    </div>

    <!-- 문진/검진 데이터는 있지만 AI 분석이 없을 때 자동 생성 (결제 처리 중이 아닐 때만) -->
    <div v-else-if="!processingPayment && !aiReply && (hasConsultationData || hasHealthCheckData || hasMedicalImageData)" class="block text-center">
      <div v-if="generatingAnalysis" class="loading-analysis">
        <div class="loading-spinner"></div>
        <p class="loading-text">🩺 문진 내용과 검진 결과서를 기반으로 AI 닥터가 종합 분석을 생성하고 있습니다...</p>
        <p class="loading-subtext">잠시만 기다려주세요.</p>
      </div>
      <div v-else class="auto-analysis-prompt">
        <p class="prompt-title">📋 문진 내용과 검진 결과서가 확인되었습니다.</p>
        <p class="prompt-message">AI 닥터의 종합 분석을 생성하시겠습니까?</p>
        <button @click="generateComprehensiveAnalysis" class="generate-analysis-btn">
          🩺 AI 종합 분석 생성하기
        </button>
      </div>
    </div>

    <!-- ✅ 건강검진결과 분석 (건강검진 결과 포함) -->
    <div class="block diagnosis-report" v-if="aiReply">
      <h3>📊 건강검진결과 분석</h3>

      <!-- 🏥 5대 암검진 결과서 (업로드된 경우) -->
      <!-- 일반건강검진 -->
      <div class="health-check-section" v-if="(healthCheckResults.general && healthCheckResults.general !== null && Object.keys(healthCheckResults.general).length > 0) || (healthCheckData && healthCheckData !== null && Object.keys(healthCheckData).length > 0)">
        <h4 class="health-check-subtitle">📋 일반건강검진 결과</h4>
        <HealthCheckUploadCard 
          :resultData="healthCheckResults.general || healthCheckData" 
          examType="general"
          title="일반건강검진"
          icon="📋"
          :displayOnly="true"
        />
      </div>

      <!-- 위암검진 -->
      <div class="health-check-section" v-if="healthCheckResults.stomach && healthCheckResults.stomach !== null && typeof healthCheckResults.stomach === 'object' && Object.keys(healthCheckResults.stomach).length > 0">
        <h4 class="health-check-subtitle">🔍 위암검진 결과</h4>
        <HealthCheckUploadCard 
          :resultData="healthCheckResults.stomach" 
          examType="stomach"
          title="위암검진"
          icon="🔍"
          :displayOnly="true"
        />
      </div>

      <!-- 간암검진 -->
      <div class="health-check-section" v-if="healthCheckResults.liver && healthCheckResults.liver !== null && typeof healthCheckResults.liver === 'object' && Object.keys(healthCheckResults.liver).length > 0">
        <h4 class="health-check-subtitle">🫀 간암검진 결과</h4>
        <HealthCheckUploadCard 
          :resultData="healthCheckResults.liver" 
          examType="liver"
          title="간암검진"
          icon="🫀"
          :displayOnly="true"
        />
      </div>

      <!-- 대장암검진 -->
      <div class="health-check-section" v-if="healthCheckResults.colon && healthCheckResults.colon !== null && typeof healthCheckResults.colon === 'object' && Object.keys(healthCheckResults.colon).length > 0">
        <h4 class="health-check-subtitle">🩺 대장암검진 결과</h4>
        <HealthCheckUploadCard 
          :resultData="healthCheckResults.colon" 
          examType="colon"
          title="대장암검진"
          icon="🩺"
          :displayOnly="true"
        />
      </div>

      <!-- 심뇌혈관질환 위험평가 -->
      <div class="health-check-section" v-if="healthCheckResults.cardiovascular && healthCheckResults.cardiovascular !== null && typeof healthCheckResults.cardiovascular === 'object' && Object.keys(healthCheckResults.cardiovascular).length > 0">
        <h4 class="health-check-subtitle">❤️ 심뇌혈관질환 위험평가 결과</h4>
        <HealthCheckUploadCard 
          :resultData="healthCheckResults.cardiovascular" 
          examType="cardiovascular"
          title="심뇌혈관질환 위험평가"
          icon="❤️"
          :displayOnly="true"
        />
      </div>

      <!-- 🏥 건강검진 결과 (기존 - 하위 호환성 유지) -->
      <div class="health-check-section" v-if="healthCheckData && !healthCheckResults.general">
        <h4 class="health-check-subtitle">🏥 건강검진 결과 분석</h4>

        <!-- 디버깅: 원본 데이터 표시 -->
        <div class="debug-info" style="background: #f0f0f0; padding: 15px; margin: 10px 0; border-radius: 5px; font-size: 12px; font-family: monospace; max-height: 400px; overflow-y: auto;">
          <strong style="font-size: 14px;">🔍 디버깅 정보:</strong><br><br>

          <div v-if="!healthCheckData || Object.keys(healthCheckData).length === 0">
            <strong style="color: red;">❌ 건강검진 데이터가 없습니다!</strong><br><br>
            <strong>가능한 원인:</strong><br>
            1. 건강검진 결과서 PDF를 업로드하지 않았습니다<br>
            2. PDF 업로드는 했지만 OCR 파싱에 실패했습니다<br>
            3. 브라우저 캐시 문제일 수 있습니다 (Ctrl+F5로 새로고침)<br><br>

            <strong>브라우저 콘솔을 확인하세요 (F12):</strong><br>
            - sessionStorage 내용이 출력됩니다<br>
            - 오류 메시지가 표시될 수 있습니다<br><br>

            <button @click="checkSessionStorage" style="padding: 8px 15px; background: #D4AF37; color: white; border: none; border-radius: 5px; cursor: pointer;">
              sessionStorage 확인
            </button>
          </div>

          <div v-else>
            <strong style="font-size: 14px;">✅ 파싱 원본 데이터 (전체 JSON):</strong><br><br>
            <pre style="white-space: pre-wrap; word-wrap: break-word; margin: 0;">{{ JSON.stringify(healthCheckData, null, 2) }}</pre>
            <hr style="margin: 15px 0;">
            <strong>주요 필드 확인:</strong><br>
            혈압: {{ healthCheckData?.blood_pressure }}<br>
            수축기: {{ healthCheckData?.blood_pressure_systolic }}<br>
            이완기: {{ healthCheckData?.blood_pressure_diastolic }}<br>
            공복혈당: {{ healthCheckData?.blood_sugar }}<br>
            BMI: {{ healthCheckData?.bmi }}<br>
            총 콜레스테롤: {{ healthCheckData?.total_cholesterol }}<br>
            검진일: {{ healthCheckData?.exam_date }}
          </div>
        </div>

        <div class="health-check-summary" v-if="healthCheckData">
          <!-- 수검자 정보 헤더 (PDF 스타일) -->
          <div class="exam-header">
            <div class="exam-header-row">
              <div class="header-item">
                <span class="header-label">수검자 성명</span>
                <span class="header-value">{{ healthCheckData?.name || '홍길동' }}</span>
              </div>
              <div class="header-item">
                <span class="header-label">검진일</span>
                <span class="header-value">{{ healthCheckData?.exam_date || '2025년 5월 9일' }}</span>
              </div>
            </div>
          </div>

          <!-- 건강검진 결과표 (PDF 테이블 형식) -->
          <div class="health-check-table-container">
            <p class="table-notice">* 혈액검사 결과는 검진기관별로 검사방법 등에 따라 질환의심 기준 수치가 다를 수 있습니다.</p>

            <table class="health-check-table">
              <thead>
                <tr>
                  <th class="col-category">목표질환</th>
                  <th class="col-item">검사항목</th>
                  <th class="col-result">검사결과</th>
                  <th class="col-judgment">결과 (판정과)</th>
                </tr>
              </thead>
              <tbody>
                <!-- 1. 비만/복부비만 -->
                <tr class="category-row">
                  <td rowspan="3" class="category-cell">비만/복부비만</td>
                  <td class="item-cell">체질량지수 (kg/m²)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.bmi || '미기재' }}</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-status" :class="getBMIStatusClass(healthCheckData.bmi)">
                      {{ getBMIJudgment(healthCheckData.bmi) }}
                    </span>
                  </td>
                </tr>
                <tr>
                  <td class="item-cell">허리둘레 (cm)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.waist_circumference || '비해당' }}</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">{{ healthCheckData.waist_circumference ? '정상' : '' }}</span>
                  </td>
                </tr>
                <tr>
                  <td class="item-cell">체중 (kg) 및 키 (cm)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.weight }} / {{ healthCheckData.height }}</span>
                  </td>
                  <td class="judgment-cell"></td>
                </tr>

                <!-- 2. 시각이상 -->
                <tr v-if="healthCheckData.vision_left || healthCheckData.vision_right">
                  <td class="category-cell">시각이상</td>
                  <td class="item-cell">시력 (좌/우)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.vision_left || '-' }} / {{ healthCheckData.vision_right || '-' }}</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">정상</span>
                  </td>
                </tr>

                <!-- 3. 청각이상 -->
                <tr v-if="healthCheckData.hearing_left || healthCheckData.hearing_right">
                  <td class="category-cell">청각이상</td>
                  <td class="item-cell">청력 (좌/우)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.hearing_left || '정상' }} / {{ healthCheckData.hearing_right || '정상' }}</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">정상</span>
                  </td>
                </tr>

                <!-- 4. 고혈압 -->
                <tr v-if="healthCheckData.blood_pressure_systolic">
                  <td class="category-cell">고혈압</td>
                  <td class="item-cell">혈압 (mmHg)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.blood_pressure_systolic }} / {{ healthCheckData.blood_pressure_diastolic }}</span>
                    <span class="result-reference">(120-139/80-89)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-status" :class="getBloodPressureClass(healthCheckData.blood_pressure_systolic, healthCheckData.blood_pressure_diastolic)">
                      {{ getBloodPressureJudgment(healthCheckData.blood_pressure_systolic, healthCheckData.blood_pressure_diastolic) }}
                    </span>
                  </td>
                </tr>

                <!-- 5. 빈혈 등 -->
                <tr v-if="healthCheckData.hemoglobin">
                  <td class="category-cell">빈혈 등</td>
                  <td class="item-cell">혈색소 (g/dL)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.hemoglobin }}</span>
                    <span class="result-reference">(남 13-16.5, 여 12-15.5)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">정상</span>
                  </td>
                </tr>

                <!-- 6. 당뇨병 -->
                <tr v-if="healthCheckData.blood_sugar">
                  <td class="category-cell">당뇨병</td>
                  <td class="item-cell">공복혈당 (mg/dL)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.blood_sugar }}</span>
                    <span class="result-reference">(100미만)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-status" :class="getBloodSugarClass(healthCheckData.blood_sugar)">
                      {{ getBloodSugarJudgment(healthCheckData.blood_sugar) }}
                    </span>
                  </td>
                </tr>

                <!-- 7. 이상지질혈증 -->
                <tr v-if="healthCheckData.total_cholesterol">
                  <td rowspan="4" class="category-cell">이상지질혈증</td>
                  <td class="item-cell">총콜레스테롤 (mg/dL)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.total_cholesterol || '비해당' }}</span>
                    <span class="result-reference">(200미만)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">{{ healthCheckData.total_cholesterol && healthCheckData.total_cholesterol < 200 ? '정상' : '' }}</span>
                  </td>
                </tr>
                <tr v-if="healthCheckData.hdl_cholesterol">
                  <td class="item-cell">고밀도 콜레스테롤 (mg/dL)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.hdl_cholesterol || '비해당' }}</span>
                    <span class="result-reference">(60이상)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">{{ healthCheckData.hdl_cholesterol && healthCheckData.hdl_cholesterol >= 60 ? '정상' : '' }}</span>
                  </td>
                </tr>
                <tr v-if="healthCheckData.triglycerides">
                  <td class="item-cell">트리글리세라이드 (mg/dL)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.triglycerides || '비해당' }}</span>
                    <span class="result-reference">(150미만)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">{{ healthCheckData.triglycerides && healthCheckData.triglycerides < 150 ? '정상' : '' }}</span>
                  </td>
                </tr>
                <tr v-if="healthCheckData.ldl_cholesterol">
                  <td class="item-cell">저밀도 콜레스테롤 (mg/dL)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.ldl_cholesterol || '비해당' }}</span>
                    <span class="result-reference">(130미만)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">{{ healthCheckData.ldl_cholesterol && healthCheckData.ldl_cholesterol < 130 ? '정상' : '' }}</span>
                  </td>
                </tr>

                <!-- 8. 신장질환 -->
                <tr v-if="healthCheckData.creatinine">
                  <td rowspan="3" class="category-cell">신장질환</td>
                  <td class="item-cell">요단백</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.urine_protein || '비해당' }}</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">{{ healthCheckData.urine_protein === '음성' ? '정상' : '' }}</span>
                  </td>
                </tr>
                <tr v-if="healthCheckData.creatinine">
                  <td class="item-cell">혈청 크레아티닌 (mg/dL)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.creatinine }}</span>
                    <span class="result-reference">(1.50이하)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">정상</span>
                  </td>
                </tr>
                <tr v-if="healthCheckData.egfr">
                  <td class="item-cell">신사구체여과율 (e-GFR) (mL/min/1.73m²)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.egfr }}</span>
                    <span class="result-reference">(60이상)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">{{ healthCheckData.egfr >= 60 ? '정상' : '신기능 이상 의심' }}</span>
                  </td>
                </tr>

                <!-- 9. 간장질환 -->
                <tr v-if="healthCheckData.ast">
                  <td rowspan="3" class="category-cell">간장질환</td>
                  <td class="item-cell">AST (IU/L)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.ast }}</span>
                    <span class="result-reference">(40이하)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">정상</span>
                  </td>
                </tr>
                <tr v-if="healthCheckData.alt">
                  <td class="item-cell">ALT (IU/L)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.alt }}</span>
                    <span class="result-reference">(35이하)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">정상</span>
                  </td>
                </tr>
                <tr v-if="healthCheckData.gamma_gtp">
                  <td class="item-cell">감마지티피 (γ-GTP) (IU/L)</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.gamma_gtp }}</span>
                    <span class="result-reference">(남 63이하, 여 35이하)</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">{{ healthCheckData.gamma_gtp <= 35 ? '정상' : '간기능 이상 의심' }}</span>
                  </td>
                </tr>

                <!-- 10. 흉부질환 -->
                <tr v-if="healthCheckData.chest_disease">
                  <td class="category-cell">흉부질환</td>
                  <td class="item-cell">흉부방사선검사</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.chest_disease }}</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">{{ healthCheckData.chest_disease === '정상' || healthCheckData.chest_disease === '이상무' ? '정상' : '' }}</span>
                  </td>
                </tr>

                <!-- 11. 구강검진 -->
                <tr v-if="healthCheckData.oral_exam">
                  <td class="category-cell">구강검진</td>
                  <td class="item-cell">치아우식증/결손치 등</td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.oral_exam || '비해당' }}</span>
                  </td>
                  <td class="judgment-cell">
                    <span class="result-normal">{{ healthCheckData.oral_exam }}</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
          <!-- 암검진 결과 섹션 -->
          <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->

          <!-- 위암검진 -->
          <div v-if="healthCheckData.gastric_exam_date || healthCheckData.endoscopy_result || healthCheckData.gastric_cancer_judgment" class="cancer-screening-section">
            <h4 class="cancer-screening-title">🔬 위암검진 결과</h4>
            <table class="health-check-table">
              <thead>
                <tr>
                  <th class="col-category">검사명</th>
                  <th class="col-item">검사일</th>
                  <th class="col-result">결과</th>
                  <th class="col-judgment">판정</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td class="category-cell">위내시경</td>
                  <td class="item-cell">
                    <span class="result-value">{{ healthCheckData.gastric_exam_date || '검사일 미기재' }}</span>
                  </td>
                  <td class="result-cell">
                    <span class="result-value">{{ healthCheckData.endoscopy_result || '결과 미기재' }}</span>
                  </td>
                  <td class="result-cell">
                    <span class="result-status" :class="getCancerJudgmentClass(healthCheckData.gastric_cancer_judgment)">
                      {{ healthCheckData.gastric_cancer_judgment || '판정 미기재' }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- 간암검진 -->
          <div v-if="healthCheckData.liver_ultrasound_date || healthCheckData.ultrasound_result || healthCheckData.afp || healthCheckData.liver_cancer_judgment" class="cancer-screening-section">
            <h4 class="cancer-screening-title">🔬 간암검진 결과</h4>
            <table class="health-check-table">
              <thead>
                <tr>
                  <th class="col-category">검사명</th>
                  <th class="col-item">검사일</th>
                  <th class="col-result">결과</th>
                  <th class="col-judgment">판정</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td rowspan="2" class="category-cell">간 초음파 / AFP</td>
                  <td class="item-cell">
                    <span class="result-value">{{ healthCheckData.liver_ultrasound_date || '검사일 미기재' }}</span>
                  </td>
                  <td class="result-cell">
                    <div><strong>초음파:</strong> {{ healthCheckData.ultrasound_result || '결과 미기재' }}</div>
                    <div v-if="healthCheckData.afp"><strong>AFP:</strong> {{ healthCheckData.afp }} ng/ml <span class="result-reference">(20이하 정상)</span></div>
                  </td>
                  <td class="result-cell">
                    <span class="result-status" :class="getCancerJudgmentClass(healthCheckData.liver_cancer_judgment)">
                      {{ healthCheckData.liver_cancer_judgment || '판정 미기재' }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- 대장암검진 -->
          <div v-if="healthCheckData.colon_exam_date || healthCheckData.fecal_occult_blood || healthCheckData.colon_cancer_judgment" class="cancer-screening-section">
            <h4 class="cancer-screening-title">🔬 대장암검진 결과</h4>
            <table class="health-check-table">
              <thead>
                <tr>
                  <th class="col-category">검사명</th>
                  <th class="col-item">검사일</th>
                  <th class="col-result">결과</th>
                  <th class="col-judgment">판정</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td class="category-cell">분변잠혈검사</td>
                  <td class="item-cell">
                    <span class="result-value">{{ healthCheckData.colon_exam_date || '검사일 미기재' }}</span>
                  </td>
                  <td class="result-cell">
                    <span class="result-status" :class="getFecalBloodClass(healthCheckData.fecal_occult_blood)">
                      {{ healthCheckData.fecal_occult_blood || '결과 미기재' }}
                    </span>
                  </td>
                  <td class="result-cell">
                    <span class="result-status" :class="getCancerJudgmentClass(healthCheckData.colon_cancer_judgment)">
                      {{ healthCheckData.colon_cancer_judgment || '판정 미기재' }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- 심뇌혈관질환 위험평가 -->
          <div v-if="healthCheckData.cardiovascular_risk_score || healthCheckData.cardiovascular_risk_grade" class="cancer-screening-section">
            <h4 class="cancer-screening-title">❤️ 심뇌혈관질환 위험평가</h4>
            <table class="health-check-table">
              <thead>
                <tr>
                  <th class="col-category">평가항목</th>
                  <th class="col-result">결과</th>
                  <th class="col-judgment">등급</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td class="category-cell">10년 내 발생위험</td>
                  <td class="result-cell">
                    <span class="result-value" v-if="healthCheckData.cardiovascular_risk_score">
                      {{ healthCheckData.cardiovascular_risk_score }}%
                    </span>
                    <span v-else>평가 미기재</span>
                  </td>
                  <td class="result-cell">
                    <span class="result-status" :class="getRiskGradeClass(healthCheckData.cardiovascular_risk_grade)">
                      {{ healthCheckData.cardiovascular_risk_grade || '등급 미기재' }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <!-- 권고사항 -->
          <div v-if="healthCheckData.doctor_recommendation || healthCheckData.recommendation" class="other-findings">
            <span class="label">💊 권고사항:</span>
            <p class="value">{{ healthCheckData.doctor_recommendation || healthCheckData.recommendation }}</p>
          </div>
          <div v-if="healthCheckData.other_findings" class="other-findings">
            <span class="label">종합소견:</span>
            <p class="value">{{ healthCheckData.other_findings }}</p>
          </div>

          <!-- AI 닥터의 전문적인 분석 -->
          <div v-if="healthCheckAiAnalysis" class="ai-doctor-analysis">
            <h5 class="ai-analysis-title">🩺 AI 닥터 전문 분석</h5>
            <div class="ai-analysis-content" v-html="healthCheckAiAnalysis.replace(/\n/g, '<br>')"></div>
          </div>

          <p class="health-check-notice">
            💡 건강검진 데이터는 AI 진단의 정확도를 높이는 데 활용되었습니다.
          </p>
        </div>
      </div>

      <div class="report-content">
        <!-- AI 응답을 포맷팅하여 표시 -->
        <div v-html="formatAIResponse(aiReply)"></div>

        <!-- 🖼️ 의료영상 분석 결과 (AI 진단 받기 후) -->
        <div class="medical-image-section" v-if="medicalImageAnalyses && Array.isArray(medicalImageAnalyses) && medicalImageAnalyses.length > 0">
          <h4 class="subsection-header">🖼️ 의료영상 AI 분석 결과</h4>
          <div class="medical-image-summary">
            <p class="info-text">업로드하신 의료영상을 AI가 상세히 분석한 결과입니다:</p>

            <!-- 각 의료영상별 분석 결과 -->
            <div v-for="(imageAnalysis, index) in medicalImageAnalyses" :key="index" class="medical-image-item">
              <h5 class="image-filename">{{ imageAnalysis.filename }}</h5>
              
              <!-- 업로드된 이미지 미리보기 -->
              <div v-if="getImageUrl(imageAnalysis.filename)" class="image-preview-container">
                <img :src="getImageUrl(imageAnalysis.filename)" alt="의료영상" class="medical-image-preview" />
              </div>

              <div v-if="imageAnalysis.analysis">
                <!-- 구조화된 분석 결과 -->
                <div v-if="!imageAnalysis.analysis.raw_analysis" class="medical-analysis-grid">
                  <div v-if="imageAnalysis.analysis.image_type" class="analysis-item">
                    <span class="label">영상 종류</span>
                    <span class="value">{{ imageAnalysis.analysis.image_type }}</span>
                  </div>
                  <div v-if="imageAnalysis.analysis.imaging_angle" class="analysis-item">
                    <span class="label">촬영 각도</span>
                    <span class="value">{{ imageAnalysis.analysis.imaging_angle }}</span>
                  </div>
                  <div v-if="imageAnalysis.analysis.anatomical_structures" class="analysis-item full-width">
                    <span class="label">관찰 구조물</span>
                    <span class="value">{{ imageAnalysis.analysis.anatomical_structures }}</span>
                  </div>

                  <!-- 장기 상태 -->
                  <div v-if="imageAnalysis.analysis.organ_status" class="organ-status-section full-width">
                    <h5 class="subsection-title">📋 장기 상태</h5>
                    <div class="organ-status-grid">
                      <div v-if="imageAnalysis.analysis.organ_status.size" class="status-item">
                        <span class="label">크기</span>
                        <span class="value">{{ imageAnalysis.analysis.organ_status.size }}</span>
                      </div>
                      <div v-if="imageAnalysis.analysis.organ_status.shape" class="status-item">
                        <span class="label">형태</span>
                        <span class="value">{{ imageAnalysis.analysis.organ_status.shape }}</span>
                      </div>
                      <div v-if="imageAnalysis.analysis.organ_status.density" class="status-item">
                        <span class="label">밀도</span>
                        <span class="value">{{ imageAnalysis.analysis.organ_status.density }}</span>
                      </div>
                      <div v-if="imageAnalysis.analysis.organ_status.position" class="status-item">
                        <span class="label">위치</span>
                        <span class="value">{{ imageAnalysis.analysis.organ_status.position }}</span>
                      </div>
                      <div v-if="imageAnalysis.analysis.organ_status.abnormalities" class="status-item full-width abnormalities">
                        <span class="label">이상 소견</span>
                        <span class="value">{{ imageAnalysis.analysis.organ_status.abnormalities }}</span>
                      </div>
                    </div>
                  </div>

                  <!-- 특이 소견 -->
                  <div v-if="imageAnalysis.analysis.special_findings" class="special-findings-section full-width">
                    <h5 class="subsection-title">🔍 특이 소견</h5>
                    <p class="findings-text">{{ imageAnalysis.analysis.special_findings }}</p>
                  </div>

                  <!-- 주변 구조물 -->
                  <div v-if="imageAnalysis.analysis.surrounding_structures" class="surrounding-section full-width">
                    <h5 class="subsection-title">🏥 주변 구조물</h5>
                    <p class="findings-text">{{ imageAnalysis.analysis.surrounding_structures }}</p>
                  </div>

                  <!-- 임상 권고사항 -->
                  <div v-if="imageAnalysis.analysis.clinical_recommendations" class="recommendations-section full-width">
                    <h5 class="subsection-title">⚕️ 임상 권고사항</h5>
                    <p class="recommendations-text">{{ imageAnalysis.analysis.clinical_recommendations }}</p>
                  </div>

                  <!-- 건강보험심사평가원 의료영상 정보 -->
                  <div v-if="imageAnalysis.hira_imaging_info" class="hira-imaging-section full-width">
                    <h5 class="subsection-title">🏥 건강보험심사평가원 의료영상 진료정보</h5>
                    <div v-if="imageAnalysis.hira_imaging_info.procedures && imageAnalysis.hira_imaging_info.procedures.length > 0" class="hira-imaging-grid">
                      <div v-for="(item, idx) in imageAnalysis.hira_imaging_info.procedures" :key="idx" class="hira-imaging-card">
                        <div class="hira-card-header">
                          <span class="procedure-name">{{ item.procedure_name || item.name }}</span>
                          <span class="procedure-code" v-if="item.procedure_code || item.code">코드: {{ item.procedure_code || item.code }}</span>
                        </div>
                        <div class="hira-card-body">
                          <div class="hira-info-row" v-if="item.description">
                            <span class="hira-label">설명</span>
                            <span class="hira-value">{{ item.description }}</span>
                          </div>
                          <div class="hira-info-row" v-if="item.cost">
                            <span class="hira-label">비용</span>
                            <span class="hira-value cost-value">{{ formatCost(item.cost) }}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                    <p v-if="imageAnalysis.hira_imaging_info.avg_cost" class="hira-imaging-notice">
                      📊 평균 비용: {{ formatCost(imageAnalysis.hira_imaging_info.avg_cost) }}원
                    </p>
                  </div>
                </div>

                <!-- Raw 분석 결과 (JSON 파싱 실패 시) -->
                <div v-else-if="imageAnalysis.analysis.raw_analysis" class="raw-analysis-section">
                  <h5 class="subsection-title">📄 AI 분석 전체 내용</h5>
                  <div class="raw-analysis-content" v-html="imageAnalysis.analysis.raw_analysis.replace(/\n/g, '<br>')"></div>
                </div>
              </div>
            </div>

            <p class="medical-image-notice">
              💡 의료영상 분석 결과는 AI 진단의 정확도를 높이는 데 활용되었습니다. 최종 판단은 반드시 전문의와 상담하세요.
            </p>
          </div>
        </div>

        <!-- 📊 날짜별 질병 변화 그래프 -->
        <div v-if="hasMedicalImageChartData" class="medical-image-chart-section">
          <h4 class="subsection-header">📊 날짜별 질병 변화 추이</h4>
          <div class="chart-wrapper">
            <canvas ref="medicalImageChartCanvas"></canvas>
          </div>
          <p class="chart-notice">
            💡 촬영날짜가 입력된 의료영상들을 기준으로 질병 변화 추이를 시각화한 그래프입니다.
          </p>
        </div>

        <!-- 📋 해리슨 내과학 기반 1~5차 진단 -->
        <div v-if="hasHarrisonContent" class="harrison-section">
          <h3>📊 AI 진단 결과 보고서(해리슨 내과학 기반 진단 프로세스)</h3>
          <!-- 1차: RED FLAGS 체크 -->
          <div v-if="parsedHarrison.step1 && parsedHarrison.step1.trim().length > 0" class="harrison-step">
            <h5 class="harrison-step-title">1차: RED FLAGS 체크 (응급 신호)</h5>
            <div class="harrison-step-content" v-html="parsedHarrison.step1.replace(/\n/g, '<br>')"></div>
          </div>

          <!-- 2차: 증상 기반 계통 분류 -->
          <div v-if="parsedHarrison.step2 && parsedHarrison.step2.trim().length > 0" class="harrison-step">
            <h5 class="harrison-step-title">2차: 증상 기반 계통 분류</h5>
            <div class="harrison-step-content" v-html="parsedHarrison.step2.replace(/\n/g, '<br>')"></div>
          </div>

          <!-- 3차: 질환 확률 스코어링 -->
          <div v-if="parsedHarrison.step3 && parsedHarrison.step3.trim().length > 0" class="harrison-step">
            <h5 class="harrison-step-title">3차: 질환 확률 분석</h5>
            <div class="harrison-step-content" v-html="parsedHarrison.step3.replace(/\n/g, '<br>')"></div>
          </div>

          <!-- 4차: 검사 추천 알고리즘 -->
          <div v-if="parsedHarrison.step4 && parsedHarrison.step4.trim().length > 0" class="harrison-step">
            <h5 class="harrison-step-title">4차: 검사 추천</h5>
            <div class="harrison-step-content" v-html="parsedHarrison.step4.replace(/\n/g, '<br>')"></div>
          </div>

          <!-- 5차: 초기 치료 가이드 -->
          <div v-if="parsedHarrison.step5 && parsedHarrison.step5.trim().length > 0" class="harrison-step">
            <h5 class="harrison-step-title">5차: 초기 치료 가이드</h5>
            <div class="harrison-step-content" v-html="parsedHarrison.step5.replace(/\n/g, '<br>')"></div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- ✅ 치료 방법 테이블 & 우수 병원 TOP 10 -->
    <div class="block treatment-section" v-if="aiReply">
      <h3>🩺 5차: 질병별 치료 방법 비교 & 우수 병원 추천</h3>
      <p class="section-subtitle" v-if="diagnosedDisease">
        📋 <strong>{{ diagnosedDisease }}</strong>에 대한 치료 방법과 건강보험심사평가원 인증 우수 병원 정보입니다
      </p>

      <!-- 치료 방법 비교 테이블 -->
      <h4 class="subsection-header">💊 치료 방법 비교</h4>
      <div v-if="filteredTreatmentList.length > 0" class="overflow-x-auto">
        <table class="treatment-table w-full border text-sm text-gray-800">
          <thead class="bg-green-100 text-center">
            <tr>
              <th>치료 방법명</th>
              <th>치료 효과</th>
              <th>주요 부작용</th>
              <th>치유율(%)</th>
              <th>사망률(%)</th>
              <th>평균 비용(만원)</th>
              <th>병원명</th>
              <th>진료과</th>
              <th>예약</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(item, index) in filteredTreatmentList" :key="index" class="text-center hover:bg-gray-50">
              <td class="p-2 border">{{ item.method }}</td>
              <td class="p-2 border">{{ item.effect }}</td>
              <td class="p-2 border">{{ item.side_effects }}</td>
              <td class="p-2 border">{{ item.cure_rate }}</td>
              <td class="p-2 border">{{ item.mortality_rate }}</td>
              <td class="p-2 border">{{ item.average_cost }}</td>
              <td class="p-2 border">
                <button
                  v-if="item.hospital && item.hospital.trim()"
                  @click="searchAndShowHospital(item.hospital, item.hospital)"
                  class="hospital-link"
                  :title="`${item.hospital} 위치 보기`"
                >
                  🏥 {{ item.hospital }}
                </button>
                <span v-else>-</span>
              </td>
              <td class="p-2 border">
                <span v-if="item.department && item.department.trim()" class="department-badge">
                  {{ item.department }}
                </span>
                <span v-else>-</span>
              </td>
              <td class="p-2 border">
                <button
                  v-if="item.hospital && item.hospital.trim()"
                  @click="openHospitalReservation(item.hospital, item.department)"
                  class="reservation-btn"
                  :title="`${item.hospital} 진료 예약`"
                >
                  📅 예약하기
                </button>
                <span v-else-if="item.reserve">{{ item.reserve }}</span>
                <span v-else>-</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      
      <div v-else class="text-center text-gray-500 py-8">
        <p>⚠️ 치료 방법 비교 테이블 데이터를 찾을 수 없습니다.</p>
        <p class="text-sm mt-2">AI 응답에서 치료 방법 정보를 추출하지 못했습니다.</p>
      </div>

      <p class="text-xs text-gray-600 mt-3" v-if="filteredTreatmentList.length > 0">
        ※ 위 정보는 AI 응답에 기반한 의료 참고 자료이며, 실제 진단 및 치료는 전문의와 상담 후 진행해야 합니다.
      </p>

      <!-- 🏥 우수 병원 TOP 10 (건강보험심사평가원 인증) -->
      <div v-if="hospitalList.length > 0" class="top-hospitals-section">
        <div class="top-hospitals-header">
          <h4 class="top-hospitals-title">
            <span class="header-icon">🏥</span>
            건강보험심사평가원 인증 우수 병원 TOP 10
            <span class="header-badge">HIRA 공식</span>
          </h4>
        </div>
        <div class="top-hospitals-intro">
          <p class="intro-text">
            <span class="badge-excellent">⭐ 우수기관</span>
            건강보험심사평가원에서 우수 등급을 받은 병원을 우선 추천합니다
          </p>
        </div>

      <div class="hospital-cards">
        <div v-for="(hospital, index) in hospitalList" :key="index" class="hospital-card" :class="{ 'excellent-hospital': hospital?.is_excellent }">
          <div class="hospital-rank">
            <span class="rank-badge" :class="{ 'rank-top3': index < 3 }">
              TOP {{ index + 1 }}
            </span>
          </div>
          <div class="hospital-header">
            <div class="hospital-title-row">
              <h4 class="hospital-name">🏥 {{ hospital?.name || '병원명 정보 없음' }}</h4>
              <span v-if="hospital?.is_excellent" class="excellent-badge" :title="hospital?.excellent_grade">
                ⭐ 우수기관
              </span>
            </div>
            <span class="hospital-specialty">{{ hospital?.specialty || '' }}</span>
          </div>
          <div class="hospital-info">
            <p><strong>📍 주소:</strong> {{ hospital?.address || '주소 정보 없음' }}</p>
            <p><strong>📞 전화:</strong> {{ hospital?.phone || '전화번호 정보 없음' }}</p>
            <p v-if="hospital?.is_excellent && hospital?.excellent_grade" class="excellent-grade">
              <strong>🏆 평가 등급:</strong> {{ hospital?.excellent_grade }}
            </p>
          </div>
          <div class="hospital-actions">
            <button @click="searchAndShowHospital(hospital?.name || '', hospital?.name || '')" class="btn-map">
              🗺️ 지도에서 보기
            </button>
            <a :href="`tel:${hospital?.phone || ''}`" class="btn-call">
              📞 전화 걸기
            </a>
          </div>
        </div>
      </div>

        <p class="text-xs text-gray-600 mt-4">
          ※ 병원 정보는 건강보험심사평가원 Open API를 통해 제공되며, ⭐ 우수기관은 병원평가에서 우수 등급을 받은 기관입니다.
          <br>※ 방문 전 전화로 진료 가능 여부를 확인하세요.
        </p>
      </div>
    </div>

    <!-- 🏥 국립암센터 간 관련 치료 정보 -->
    <div class="block liver-treatment-block" v-if="liverTreatmentInfo && ((liverTreatmentInfo.disease_treatments && liverTreatmentInfo.disease_treatments.length > 0) || (liverTreatmentInfo.procedures && liverTreatmentInfo.procedures.length > 0) || (liverTreatmentInfo.cancer_drugs && liverTreatmentInfo.cancer_drugs.length > 0))">
      <h3>🏥 국립암센터 간 관련 상세 치료 정보</h3>
      <p class="text-sm text-gray-600 mb-4">
        📋 국립암센터에서 제공하는 간 관련 질환의 전문 치료 정보입니다
      </p>

      <!-- 간질환 치료 약물 -->
      <div v-if="liverTreatmentInfo.disease_treatments && liverTreatmentInfo.disease_treatments.length > 0" class="liver-section">
        <h4 class="liver-section-title">💊 간질환 치료 약물 성분</h4>
        <div class="liver-cards">
          <div v-for="(drug, index) in liverTreatmentInfo.disease_treatments" :key="`drug-${index}`" class="liver-card">
            <div class="liver-card-header">
              <h5>{{ drug.drug_name || '약물명 정보 없음' }}</h5>
              <span class="liver-badge">💊 치료약물</span>
            </div>
            <div class="liver-card-content">
              <p v-if="drug.ingredient"><strong>🔬 주요 성분:</strong> {{ drug.ingredient }}</p>
              <p v-if="drug.effect"><strong>✅ 효과:</strong> {{ drug.effect }}</p>
              <p v-if="drug.usage"><strong>💉 용법:</strong> {{ drug.usage }}</p>
              <p v-if="drug.side_effects" class="text-red-600"><strong>⚠️ 부작용:</strong> {{ drug.side_effects }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 간암 시술 및 검사 -->
      <div v-if="liverTreatmentInfo.procedures && liverTreatmentInfo.procedures.length > 0" class="liver-section">
        <h4 class="liver-section-title">🩺 간암 관련 시술 및 검사</h4>
        <div class="liver-cards">
          <div v-for="(procedure, index) in liverTreatmentInfo.procedures" :key="`proc-${index}`" class="liver-card">
            <div class="liver-card-header">
              <h5>{{ procedure.name || '시술명 정보 없음' }}</h5>
              <span class="liver-badge" :class="{ 'badge-exam': procedure.category === '검사', 'badge-procedure': procedure.category !== '검사' }">
                {{ procedure.category || '🩺 시술/검사' }}
              </span>
            </div>
            <div class="liver-card-content">
              <p v-if="procedure.description"><strong>📝 설명:</strong> {{ procedure.description }}</p>
              <p v-if="procedure.purpose"><strong>🎯 목적:</strong> {{ procedure.purpose }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 간암 치료 항암제 -->
      <div v-if="liverTreatmentInfo.cancer_drugs && liverTreatmentInfo.cancer_drugs.length > 0" class="liver-section">
        <h4 class="liver-section-title">💉 간암 치료 항암제</h4>
        <div class="liver-cards">
          <div v-for="(cancerDrug, index) in liverTreatmentInfo.cancer_drugs" :key="`cancer-${index}`" class="liver-card cancer-drug-card">
            <div class="liver-card-header">
              <h5>{{ cancerDrug.drug_name || '항암제명 정보 없음' }}</h5>
              <span class="liver-badge badge-cancer">💉 항암제</span>
            </div>
            <div class="liver-card-content">
              <p v-if="cancerDrug.type"><strong>🧬 종류:</strong> {{ cancerDrug.type }}</p>
              <p v-if="cancerDrug.effect"><strong>✅ 효과:</strong> {{ cancerDrug.effect }}</p>
              <p v-if="cancerDrug.dosage"><strong>💉 용량:</strong> {{ cancerDrug.dosage }}</p>
              <p v-if="cancerDrug.caution" class="text-orange-600"><strong>⚠️ 주의사항:</strong> {{ cancerDrug.caution }}</p>
              <p v-if="cancerDrug.side_effects" class="text-red-600"><strong>🚨 부작용:</strong> {{ cancerDrug.side_effects }}</p>
            </div>
          </div>
        </div>
      </div>

      <p class="text-xs text-gray-600 mt-4">
        ※ 본 정보는 국립암센터 간암 라이브러리에서 제공하는 전문 의료 정보입니다.
        <br>※ 실제 치료는 반드시 전문의와 상담 후 결정하시기 바랍니다.
      </p>
    </div>

    <!-- 🌿 한방 치료 및 동의보감 관점 -->
    <div class="block donguibogam-block" v-if="parsedDonguibogam">
      <h3>🌿 한방 치료 및 동의보감 관점</h3>
      <div class="donguibogam-content" v-html="parsedDonguibogam.replace(/\n/g, '<br>')"></div>
    </div>

    <!-- 🆕 오진 사례 및 주의사항 -->
    <div class="block misdiagnosis-block" v-if="parsedMisdiagnosis">
      <h3>⚠️ 오진 사례 및 주의사항</h3>
      <div class="misdiagnosis-content-block" v-html="parsedMisdiagnosis.replace(/\n/g, '<br>')"></div>
    </div>

    <!-- 🤖 AI 추가 상담 버튼 -->
    <div class="block consultation-block">
      <h3>🤖 AI 추가 상담</h3>
      <p class="mb-4 text-gray-600">문진 결과에 대해 더 자세한 상담을 받고 싶으시다면 AI와 대화해보세요.</p>
      <button @click="openConsultation" class="consultation-btn">
        💬 AI와 추가 상담하기
      </button>
    </div>

    <!-- 📄 PDF 다운로드 버튼 (주석 처리: 화면에서 숨김) -->
    <!--
    <div class="block pdf-download-block" v-if="aiReply">
      <h3>📄 진단 결과 PDF 다운로드</h3>
      <p class="mb-4 text-gray-600">AI 진단 결과를 PDF 파일로 다운로드할 수 있습니다.</p>
      <button @click="downloadPDF" class="pdf-download-btn" :disabled="pdfLoading">
        <span v-if="pdfLoading">⏳ PDF 생성 중...</span>
        <span v-else>📥 PDF 다운로드</span>
      </button>
      <p v-if="pdfError" class="text-red-600 mt-2 text-sm">{{ pdfError }}</p>
    </div>
    -->

    <!-- ✅ 암 정보가 있을 때만 표시 -->
    <div class="block cancer-block" v-if="cancerType">
      <h3>암 주의: {{ cancerType }}</h3>

      <!-- cancerInfo가 문자열이면 -->
      <p v-if="typeof cancerInfo === 'string'">
        {{ cancerInfo }}
      </p>

      <!-- cancerInfo가 배열이면 (여러 통계 데이터) -->
      <!-- <div v-else-if="Array.isArray(cancerInfo)">
        <ul class="space-y-3">
          <li v-for="(item, index) in cancerInfo" :key="index" class="p-4 bg-gray-50 rounded shadow-sm">
            <p><strong>질환명:</strong> {{ item.statsTrgtNm }}</p>
            <p><strong>연령:</strong> {{ item.ptAge }}세</p>
            <p><strong>성별:</strong> {{ item.ptSexCd === 'M' ? '남성' : '여성' }}</p>
            <p><strong>환자 수:</strong> {{ item.ptCntNmvl }}명 / 전체: {{ item.wholPtCntDnmvl }}명</p>
            <p><strong>기준연도:</strong> {{ item.critYr }}년</p>
          </li>
        </ul>
      </div> -->

      <!-- cancerInfo가 객체 하나일 때 -->
      <!-- <div v-else-if="typeof cancerInfo === 'object'">
        <ul>
          <li><strong>질환명:</strong> {{ cancerInfo.statsTrgtNm }}</li>
          <li><strong>연령:</strong> {{ cancerInfo.ptAge }}세</li>
          <li><strong>성별:</strong> {{ cancerInfo.ptSexCd === 'M' ? '남성' : '여성' }}</li>
          <li><strong>환자 수:</strong> {{ cancerInfo.ptCntNmvl }}명 / 전체: {{ cancerInfo.wholPtCntDnmvl }}명</li>
          <li><strong>기준연도:</strong> {{ cancerInfo.critYr }}년</li>
        </ul>
      </div> -->

      <div class="block cancer-map-block" v-if="cancerType">
        <h3>📍 {{ cancerType }} 관련 병원 찾기</h3>
        <div id="map" class="w-full h-96 rounded shadow"></div>

        <div v-if="hospitals.length === 0" class="text-center text-gray-500 py-8">
          <p>주변 병원을 검색 중입니다...</p>
        </div>

        <ul class="mt-4 space-y-2" v-else>
          <li v-for="(place, index) in hospitals" :key="place.id || index" class="hospital-list-item">
            <button
              class="hospital-item w-full text-left"
              :class="{ 'active': selectedHospital && selectedHospital.id === place.id }"
              @click="toggleDetail(place)"
            >
              <div class="flex items-start">
                <span class="hospital-number">{{ index + 1 }}</span>
                <div class="flex-1">
                  <div class="hospital-name">
                    🏥 <strong>{{ place.place_name }}</strong>
                  </div>
                  <div class="hospital-address">
                    📍 {{ place.road_address_name || place.address_name }}
                  </div>
                  <div v-if="place.phone" class="hospital-phone">
                    📞 {{ place.phone }}
                  </div>
                  <div v-if="place.distance" class="hospital-distance">
                    📏 약 {{ (place.distance / 1000).toFixed(1) }}km
                  </div>
                </div>
              </div>
            </button>

            <div
              v-if="selectedHospital && selectedHospital.id === place.id"
              class="hospital-detail"
            >
              <h4 class="detail-heading">📋 상세정보</h4>
              <div class="space-y-2">
                <p class="detail-item">
                  <span class="detail-label">병원명:</span>
                  <span class="detail-value">{{ place.place_name }}</span>
                </p>
                <p class="detail-item">
                  <span class="detail-label">도로명 주소:</span>
                  <span class="detail-value">{{ place.road_address_name || '정보 없음' }}</span>
                </p>
                <p class="detail-item">
                  <span class="detail-label">지번 주소:</span>
                  <span class="detail-value">{{ place.address_name || '정보 없음' }}</span>
                </p>
                <p class="detail-item">
                  <span class="detail-label">전화번호:</span>
                  <span class="detail-value">{{ place.phone || '정보 없음' }}</span>
                </p>
                <p class="detail-item" v-if="place.category_name">
                  <span class="detail-label">카테고리:</span>
                  <span class="detail-value">{{ place.category_name }}</span>
                </p>
              </div>
              <div class="mt-4 flex gap-2">
                <a
                  :href="place.place_url"
                  target="_blank"
                  class="detail-link"
                >
                  🔗 카카오맵에서 보기
                </a>
                <a
                  :href="`https://map.kakao.com/link/to/${place.place_name},${place.y},${place.x}`"
                  target="_blank"
                  class="detail-link detail-link-route"
                >
                  🚗 길찾기
                </a>
              </div>
            </div>
          </li>
        </ul>
      </div>

    </div>
  </section>

  <!-- AI 추가 상담 모달 -->
  <AdditionalConsultation 
    :isOpen="showConsultation" 
    @close="closeConsultation" 
  />
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AdditionalConsultation from '../components/AdditionalConsultation.vue'
import HealthCheckUploadCard from '../components/HealthCheckUploadCard.vue'
import axios from 'axios'
import { nextTick } from 'vue'
import { Chart, registerables } from 'chart.js'

// Chart.js 등록
Chart.register(...registerables)

const aiReply = ref('')
const cancerType = ref('')
const cancerInfo = ref(null)
const treatmentList = ref([])
const isFallback = ref(false)

const parsedSymptom = ref('')
const parsedCase = ref('')
const parsedAdvice = ref('')
const parsedMisdiagnosis = ref('')
const parsedDonguibogam = ref('')
const parsedHarrison = ref({
  step1: '', // RED FLAGS
  step2: '', // 증상 기반 계통 분류
  step3: '', // 질환 확률 스코어링
  step4: '', // 검사 추천 알고리즘
  step5: ''  // 초기 치료 가이드
})

// 해리슨 내용이 있는지 확인하는 computed
const hasHarrisonContent = computed(() => {
  return parsedHarrison.value.step1 || parsedHarrison.value.step2 || 
         parsedHarrison.value.step3 || parsedHarrison.value.step4 || 
         parsedHarrison.value.step5
})

// 건강검진 데이터
const healthCheckData = ref(null)
const healthCheckAiAnalysis = ref(null)  // AI 닥터의 건강검진 분석

// 5대 암검진 결과서 데이터
const healthCheckResults = ref({
  general: null,
  stomach: null,
  liver: null,
  colon: null,
  cardiovascular: null
})

// 🖼️ 의료영상 분석 데이터
const medicalImageData = ref(null)
const medicalImageAnalyses = ref([])  // AI 진단 받기 후 분석 결과
const medicalImageChartCanvas = ref(null)  // 차트 캔버스 참조
let medicalImageChart = null  // Chart.js 인스턴스

// 🏥 건강보험심사평가원 병원 정보
const hospitalList = ref([])
const diagnosedDisease = ref('')

// AI 분석 자동 생성 관련
const generatingAnalysis = ref(false)
const hasConsultationData = ref(false)
const hasHealthCheckData = ref(false)
const hasMedicalImageData = ref(false)

// 결제 완료 후 문진 제출 중 상태
const processingPayment = ref(false)

// 🏥 국립암센터 간 관련 치료 정보
const liverTreatmentInfo = ref(null)

// PDF 다운로드 관련
const pdfLoading = ref(false)
const pdfError = ref('')

const cancerLink = 'https://www.cancer.go.kr'

// 챗봇 모달 상태
const showConsultation = ref(false)

const openConsultation = () => {
  showConsultation.value = true
}

// PDF 다운로드 함수 - AI 분석 결과 화면을 그대로 PDF로 변환
const downloadPDF = async () => {
  pdfLoading.value = true
  pdfError.value = ''

  try {
    // DOM 업데이트 대기
    await nextTick()
    
    // html2pdf.js는 CDN으로 로드되므로 window.html2pdf 사용
    if (!window.html2pdf) {
      throw new Error('html2pdf.js가 로드되지 않았습니다. 페이지를 새로고침해주세요.')
    }
    const html2pdf = window.html2pdf
    
    // AI 분석 결과 섹션 찾기
    const resultSection = document.querySelector('.result-section')
    if (!resultSection) {
      throw new Error('AI 분석 결과 섹션을 찾을 수 없습니다.')
    }

    // ✨ AI 분석 결과 ✨ 화면의 모든 내용을 PDF에 포함하기 위해 강제 표시
    console.log('📄 PDF 생성 시작: ✨ AI 분석 결과 ✨ 화면 전체 캡처')
    
    // 모든 숨겨진 요소 강제 표시
    const allHiddenElements = resultSection.querySelectorAll('[style*="display: none"], [style*="display:none"], [style*="visibility: hidden"]')
    allHiddenElements.forEach(el => {
      if (!el.id || el.id !== 'map') {
        if (!el.classList.contains('map-container') && !el.closest('#map')) {
          el.style.display = ''
          el.style.visibility = 'visible'
          el.style.opacity = '1'
        }
      }
    })
    
    // 모든 블록 요소 강제 표시
    const allBlocks = resultSection.querySelectorAll('.block, .health-check-section, .harrison-section, .treatment-section, .hospital-section, .cancer-block, .cancer-map-block, .consultation-block, .donguibogam-block, .misdiagnosis-block, .report-content, .diagnosis-report')
    allBlocks.forEach(block => {
      block.style.display = ''
      block.style.visibility = 'visible'
      block.style.opacity = '1'
      block.style.height = 'auto'
      block.style.maxHeight = 'none'
      block.style.overflow = 'visible'
    })

    // 스크롤을 맨 위로 이동하여 전체 내용 캡처
    const originalScrollY = window.scrollY
    window.scrollTo(0, 0)
    await new Promise(resolve => setTimeout(resolve, 500)) // 스크롤 완료 대기

    // PDF 생성 전 필수 섹션들이 DOM에 존재하는지 확인하고 강제 표시
    // v-if 조건 때문에 DOM에 없는 경우를 대비하여 데이터 확인
    console.log('🔍 PDF 생성 전 필수 데이터 확인:', {
      hasHarrisonContent: hasHarrisonContent.value,
      parsedDonguibogam: parsedDonguibogam.value ? parsedDonguibogam.value.length + '자' : '없음',
      parsedMisdiagnosis: parsedMisdiagnosis.value ? parsedMisdiagnosis.value.length + '자' : '없음',
      cancerType: cancerType.value || '없음',
      aiReply: aiReply.value ? aiReply.value.length + '자' : '없음',
      treatmentList: treatmentList.value.length + '개'
    })
    
    // 필수 섹션들이 DOM에 존재하는지 확인하는 함수
    const checkRequiredSections = () => {
      const sections = {
        harrison: resultSection.querySelectorAll('.harrison-section').length,
        donguibogam: resultSection.querySelectorAll('.donguibogam-block').length,
        misdiagnosis: resultSection.querySelectorAll('.misdiagnosis-block').length,
        cancer: resultSection.querySelectorAll('.cancer-block').length,
        cancerMap: resultSection.querySelectorAll('.cancer-map-block').length,
        treatment: resultSection.querySelectorAll('.treatment-section').length,
        reportContent: resultSection.querySelectorAll('.report-content').length,
        diagnosisReport: resultSection.querySelectorAll('.diagnosis-report').length
      }
      console.log('📋 DOM에 존재하는 섹션:', sections)
      return sections
    }
    
    // Vue의 반응성을 강제로 트리거하여 모든 섹션이 DOM에 렌더링되도록 함
    // ref 값을 임시로 변경했다가 원래대로 돌려서 Vue가 재렌더링하도록 함
    const forceVueReactivity = async () => {
      // 해리슨 섹션 강제 렌더링
      if (hasHarrisonContent.value) {
        const originalStep1 = parsedHarrison.value.step1
        parsedHarrison.value.step1 = parsedHarrison.value.step1 || ' '
        await nextTick()
        await new Promise(resolve => setTimeout(resolve, 100))
        parsedHarrison.value.step1 = originalStep1
        await nextTick()
      }
      
      // 동의보감 섹션 강제 렌더링
      if (parsedDonguibogam.value) {
        const original = parsedDonguibogam.value
        parsedDonguibogam.value = parsedDonguibogam.value + ' '
        await nextTick()
        await new Promise(resolve => setTimeout(resolve, 100))
        parsedDonguibogam.value = original
        await nextTick()
      }
      
      // 오진사례 섹션 강제 렌더링
      if (parsedMisdiagnosis.value) {
        const original = parsedMisdiagnosis.value
        parsedMisdiagnosis.value = parsedMisdiagnosis.value + ' '
        await nextTick()
        await new Promise(resolve => setTimeout(resolve, 100))
        parsedMisdiagnosis.value = original
        await nextTick()
      }
      
      // 암 의심 섹션 강제 렌더링
      if (cancerType.value) {
        const original = cancerType.value
        cancerType.value = cancerType.value + ' '
        await nextTick()
        await new Promise(resolve => setTimeout(resolve, 100))
        cancerType.value = original
        await nextTick()
      }
      
      // 치료 방법 비교 섹션 강제 렌더링
      if (aiReply.value) {
        const original = aiReply.value
        aiReply.value = aiReply.value + ' '
        await nextTick()
        await new Promise(resolve => setTimeout(resolve, 100))
        aiReply.value = original
        await nextTick()
      }
    }
    
    // 모든 v-if로 조건부 렌더링되는 요소들이 표시되도록 강제
    // Vue의 반응성을 고려하여 여러 번 nextTick 호출
    await nextTick()
    await new Promise(resolve => setTimeout(resolve, 300))
    await nextTick()
    
    // 첫 번째 확인
    let sectionCounts = checkRequiredSections()
    
    // 필수 섹션이 없으면 Vue 반응성을 강제로 트리거
    if ((sectionCounts.harrison === 0 && hasHarrisonContent.value) ||
        (sectionCounts.donguibogam === 0 && parsedDonguibogam.value) ||
        (sectionCounts.misdiagnosis === 0 && parsedMisdiagnosis.value) ||
        (sectionCounts.cancer === 0 && cancerType.value) ||
        (sectionCounts.treatment === 0 && aiReply.value)) {
      console.log('⚠️ 필수 섹션이 DOM에 없음 - Vue 반응성 강제 트리거')
      await forceVueReactivity()
      await new Promise(resolve => setTimeout(resolve, 500)) // 렌더링 대기
      await nextTick()
      await nextTick()
    }
    
    // 다시 확인
    sectionCounts = checkRequiredSections()
    
    // 필수 섹션이 여전히 DOM에 없으면 직접 생성하여 추가
    const reportContent = resultSection.querySelector('.report-content') || resultSection.querySelector('.diagnosis-report')
    if (reportContent || resultSection) {
      const targetContainer = reportContent || resultSection
      
      // 해리슨 섹션이 없으면 생성
      if (sectionCounts.harrison === 0 && hasHarrisonContent.value) {
        console.log('🔧 해리슨 섹션을 DOM에 직접 생성')
        const harrisonDiv = document.createElement('div')
        harrisonDiv.className = 'harrison-section'
        harrisonDiv.style.display = 'block'
        harrisonDiv.style.visibility = 'visible'
        harrisonDiv.innerHTML = `
          <h4 class="subsection-header">📋 해리슨 내과학 기반 진단 프로세스</h4>
          ${parsedHarrison.value.step1 ? `<div class="harrison-step"><h5 class="harrison-step-title">1차: RED FLAGS 체크 (응급 신호)</h5><div class="harrison-step-content">${parsedHarrison.value.step1.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step2 ? `<div class="harrison-step"><h5 class="harrison-step-title">2차: 증상 기반 계통 분류</h5><div class="harrison-step-content">${parsedHarrison.value.step2.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step3 ? `<div class="harrison-step"><h5 class="harrison-step-title">3차: 질환 확률 분석</h5><div class="harrison-step-content">${parsedHarrison.value.step3.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step4 ? `<div class="harrison-step"><h5 class="harrison-step-title">4차: 검사 추천</h5><div class="harrison-step-content">${parsedHarrison.value.step4.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step5 ? `<div class="harrison-step"><h5 class="harrison-step-title">5차: 초기 치료 가이드</h5><div class="harrison-step-content">${parsedHarrison.value.step5.replace(/\n/g, '<br>')}</div></div>` : ''}
        `
        targetContainer.appendChild(harrisonDiv)
        await nextTick()
      }
      
      // 동의보감 섹션이 없으면 생성
      if (sectionCounts.donguibogam === 0 && parsedDonguibogam.value) {
        console.log('🔧 동의보감 섹션을 DOM에 직접 생성')
        const donguibogamDiv = document.createElement('div')
        donguibogamDiv.className = 'block donguibogam-block'
        donguibogamDiv.style.display = 'block'
        donguibogamDiv.style.visibility = 'visible'
        donguibogamDiv.innerHTML = `
          <h3>🌿 한방 치료 및 동의보감 관점</h3>
          <div class="donguibogam-content">${parsedDonguibogam.value.replace(/\n/g, '<br>')}</div>
        `
        resultSection.appendChild(donguibogamDiv)
        await nextTick()
      }
      
      // 오진사례 섹션이 없으면 생성
      if (sectionCounts.misdiagnosis === 0 && parsedMisdiagnosis.value) {
        console.log('🔧 오진사례 섹션을 DOM에 직접 생성')
        const misdiagnosisDiv = document.createElement('div')
        misdiagnosisDiv.className = 'block misdiagnosis-block'
        misdiagnosisDiv.style.display = 'block'
        misdiagnosisDiv.style.visibility = 'visible'
        misdiagnosisDiv.innerHTML = `
          <h3>⚠️ 오진 사례 및 주의사항</h3>
          <div class="misdiagnosis-content-block">${parsedMisdiagnosis.value.replace(/\n/g, '<br>')}</div>
        `
        resultSection.appendChild(misdiagnosisDiv)
        await nextTick()
      }
      
      // 암 의심 섹션이 없으면 생성
      if (sectionCounts.cancer === 0 && cancerType.value) {
        console.log('🔧 암 의심 섹션을 DOM에 직접 생성')
        const cancerDiv = document.createElement('div')
        cancerDiv.className = 'block cancer-block'
        cancerDiv.style.display = 'block'
        cancerDiv.style.visibility = 'visible'
        cancerDiv.innerHTML = `
          <h3>암 주의: ${cancerType.value}</h3>
          ${cancerInfo.value && typeof cancerInfo.value === 'string' ? `<p>${cancerInfo.value}</p>` : ''}
        `
        resultSection.appendChild(cancerDiv)
        await nextTick()
      }
      
      // 암 관련 병원 찾기 섹션이 없으면 생성
      if (sectionCounts.cancerMap === 0 && cancerType.value) {
        console.log('🔧 암 관련 병원 찾기 섹션을 DOM에 직접 생성')
        const cancerMapDiv = document.createElement('div')
        cancerMapDiv.className = 'block cancer-map-block'
        cancerMapDiv.style.display = 'block'
        cancerMapDiv.style.visibility = 'visible'
        cancerMapDiv.innerHTML = `
          <h3>📍 ${cancerType.value} 관련 병원 찾기</h3>
          <div style="height: 200px; background: #f0f0f0; display: flex; align-items: center; justify-content: center; border-radius: 8px;">
            <p style="color: #666;">지도는 PDF에서 제외됩니다. 병원 정보는 위의 치료 방법 비교 섹션을 참고하세요.</p>
          </div>
        `
        resultSection.appendChild(cancerMapDiv)
        await nextTick()
      }
    }
    
    // 최종 확인
    sectionCounts = checkRequiredSections()
    console.log('📋 DOM에 직접 생성 후 섹션 확인:', sectionCounts)
    
    // 여전히 없으면 추가 대기
    if ((sectionCounts.harrison === 0 && hasHarrisonContent.value) ||
        (sectionCounts.donguibogam === 0 && parsedDonguibogam.value) ||
        (sectionCounts.misdiagnosis === 0 && parsedMisdiagnosis.value) ||
        (sectionCounts.cancer === 0 && cancerType.value)) {
      console.log('⚠️ 여전히 섹션이 없음 - 추가 대기')
      await new Promise(resolve => setTimeout(resolve, 1000))
      await nextTick()
      await nextTick()
      sectionCounts = checkRequiredSections()
    }
    
    // PDF 생성 전 버튼들 숨기기 (PDF에는 버튼이 필요 없음)
    const buttons = resultSection.querySelectorAll('button')
    const buttonStyles = []
    buttons.forEach((btn, index) => {
      buttonStyles[index] = btn.style.display
      btn.style.display = 'none'
    })

    // 모든 이미지 로딩 대기
    const images = resultSection.querySelectorAll('img')
    console.log('🖼️ 이미지 개수:', images.length)
    const imagePromises = Array.from(images).map((img, index) => {
      if (img.complete && img.naturalHeight !== 0) {
        return Promise.resolve()
      }
      return new Promise((resolve) => {
        const timeout = setTimeout(() => {
          console.log(`⏱️ 이미지 ${index} 타임아웃`)
          resolve() // 타임아웃되어도 계속 진행
        }, 8000) // 최대 8초 대기
        
        img.onload = () => {
          clearTimeout(timeout)
          resolve()
        }
        img.onerror = () => {
          clearTimeout(timeout)
          resolve() // 에러가 나도 계속 진행
        }
      })
    })
    await Promise.all(imagePromises)
    console.log('✅ 모든 이미지 로딩 완료')
    
    // 지도 로딩 대기 (카카오맵이 있다면)
    const mapContainers = resultSection.querySelectorAll('.map-container, #map, .cancer-map-block')
    if (mapContainers.length > 0) {
      console.log('🗺️ 지도 컨테이너 발견:', mapContainers.length)
      await new Promise(resolve => setTimeout(resolve, 4000)) // 지도 렌더링 대기 (더 길게)
    }
    
    // 모든 동적 콘텐츠가 렌더링될 때까지 대기 (더 길게)
    await new Promise(resolve => setTimeout(resolve, 1500)) // 추가 렌더링 대기
    await nextTick()
    await nextTick()
    
    // v-if로 숨겨진 요소들이 표시되었는지 확인 및 강제 표시
    const allConditionalElements = resultSection.querySelectorAll('[v-if], [v-show]')
    const hiddenElements = resultSection.querySelectorAll('[style*="display: none"], [style*="display:none"]')
    
    // 특정 섹션들을 명시적으로 강제 표시 (PDF에 반드시 포함되어야 함)
    const requiredSections = [
      '.harrison-section',           // 해리슨 내과학 기반 진단 프로세스
      '.donguibogam-block',          // 한방 치료 및 동의보감 관점
      '.misdiagnosis-block',         // 오진 사례 및 주의사항
      '.cancer-block',               // 암 의심: 간암
      '.cancer-map-block',           // 간암 관련 병원 찾기
      '.treatment-section',          // 질병별 치료 방법 비교
      '.block'                       // 모든 블록 (치료 방법 비교 포함)
    ]
    
    requiredSections.forEach(selector => {
      const elements = resultSection.querySelectorAll(selector)
      elements.forEach(el => {
        el.style.display = ''
        el.style.visibility = 'visible'
        el.style.opacity = '1'
        el.style.height = 'auto'
        el.style.overflow = 'visible'
      })
    })
    
    // 숨겨진 모든 블록 요소 강제 표시
    hiddenElements.forEach(el => {
      const classes = el.classList
      if (classes.contains('block') || 
          classes.contains('harrison-section') || 
          classes.contains('treatment-section') || 
          classes.contains('cancer-block') ||
          classes.contains('health-check-section') ||
          classes.contains('donguibogam-block') ||
          classes.contains('misdiagnosis-block') ||
          classes.contains('consultation-block') ||
          classes.contains('pdf-download-block') ||
          classes.contains('cancer-map-block')) {
        el.style.display = '' // 숨겨진 블록 표시
        el.style.visibility = 'visible'
        el.style.opacity = '1'
        el.style.height = 'auto'
      }
    })
    
    // 모든 하위 요소도 확인
    const allVisibleBlocks = resultSection.querySelectorAll('.block, .harrison-section, .treatment-section, .cancer-block, .health-check-section, .donguibogam-block, .misdiagnosis-block, .cancer-map-block')
    allVisibleBlocks.forEach(block => {
      block.style.display = ''
      block.style.visibility = 'visible'
      block.style.opacity = '1'
      block.style.height = 'auto'
      block.style.overflow = 'visible'
    })
    
    // 해리슨 단계들도 강제 표시
    const harrisonSteps = resultSection.querySelectorAll('.harrison-step')
    harrisonSteps.forEach(step => {
      step.style.display = ''
      step.style.visibility = 'visible'
      step.style.opacity = '1'
    })
    
    // 최종 섹션 확인 및 경고
    const finalSectionCounts = {
      harrison: resultSection.querySelectorAll('.harrison-section').length,
      donguibogam: resultSection.querySelectorAll('.donguibogam-block').length,
      misdiagnosis: resultSection.querySelectorAll('.misdiagnosis-block').length,
      cancer: resultSection.querySelectorAll('.cancer-block').length,
      cancerMap: resultSection.querySelectorAll('.cancer-map-block').length,
      treatment: resultSection.querySelectorAll('.block').length,
      harrisonSteps: harrisonSteps.length
    }
    
    console.log('📋 PDF 필수 섹션 최종 확인:', finalSectionCounts)
    
    // 필수 섹션이 여전히 없으면 경고
    if (hasHarrisonContent.value && finalSectionCounts.harrison === 0) {
      console.warn('⚠️ 경고: 해리슨 섹션이 DOM에 없습니다. PDF에 포함되지 않을 수 있습니다.')
    }
    if (parsedDonguibogam.value && finalSectionCounts.donguibogam === 0) {
      console.warn('⚠️ 경고: 동의보감 섹션이 DOM에 없습니다. PDF에 포함되지 않을 수 있습니다.')
    }
    if (parsedMisdiagnosis.value && finalSectionCounts.misdiagnosis === 0) {
      console.warn('⚠️ 경고: 오진사례 섹션이 DOM에 없습니다. PDF에 포함되지 않을 수 있습니다.')
    }
    if (cancerType.value && finalSectionCounts.cancer === 0) {
      console.warn('⚠️ 경고: 암 의심 섹션이 DOM에 없습니다. PDF에 포함되지 않을 수 있습니다.')
    }
    if (aiReply.value && finalSectionCounts.treatment === 0) {
      console.warn('⚠️ 경고: 치료 방법 비교 섹션이 DOM에 없습니다. PDF에 포함되지 않을 수 있습니다.')
    }
    
    // 최종 렌더링 대기 (모든 섹션이 DOM에 완전히 렌더링되도록)
    await new Promise(resolve => setTimeout(resolve, 1500)) // 표시된 요소 렌더링 대기 (더 길게)
    await nextTick() // Vue 반응성 업데이트 대기
    await nextTick() // 추가 반응성 업데이트
    await nextTick() // 한 번 더 반응성 업데이트
    
    // 최종 섹션 확인 및 누락된 섹션 재생성
    let finalCheck = checkRequiredSections()
    console.log('📋 최종 DOM 섹션 확인:', finalCheck)
    
    // 여전히 누락된 섹션이 있으면 재생성
    if ((finalCheck.harrison === 0 && hasHarrisonContent.value) ||
        (finalCheck.donguibogam === 0 && parsedDonguibogam.value) ||
        (finalCheck.misdiagnosis === 0 && parsedMisdiagnosis.value) ||
        (finalCheck.cancer === 0 && cancerType.value)) {
      console.log('⚠️ 최종 확인에서도 섹션이 누락됨 - 재생성 시도')
      const reportContent = resultSection.querySelector('.report-content') || resultSection.querySelector('.diagnosis-report') || resultSection
      
      if (finalCheck.harrison === 0 && hasHarrisonContent.value) {
        const harrisonDiv = document.createElement('div')
        harrisonDiv.className = 'harrison-section'
        harrisonDiv.style.display = 'block'
        harrisonDiv.style.visibility = 'visible'
        harrisonDiv.style.opacity = '1'
        harrisonDiv.innerHTML = `
          <h4 class="subsection-header">📋 해리슨 내과학 기반 진단 프로세스</h4>
          ${parsedHarrison.value.step1 ? `<div class="harrison-step"><h5 class="harrison-step-title">1차: RED FLAGS 체크 (응급 신호)</h5><div class="harrison-step-content">${parsedHarrison.value.step1.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step2 ? `<div class="harrison-step"><h5 class="harrison-step-title">2차: 증상 기반 계통 분류</h5><div class="harrison-step-content">${parsedHarrison.value.step2.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step3 ? `<div class="harrison-step"><h5 class="harrison-step-title">3차: 질환 확률 분석</h5><div class="harrison-step-content">${parsedHarrison.value.step3.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step4 ? `<div class="harrison-step"><h5 class="harrison-step-title">4차: 검사 추천</h5><div class="harrison-step-content">${parsedHarrison.value.step4.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step5 ? `<div class="harrison-step"><h5 class="harrison-step-title">5차: 초기 치료 가이드</h5><div class="harrison-step-content">${parsedHarrison.value.step5.replace(/\n/g, '<br>')}</div></div>` : ''}
        `
        reportContent.appendChild(harrisonDiv)
      }
      
      if (finalCheck.donguibogam === 0 && parsedDonguibogam.value) {
        const donguibogamDiv = document.createElement('div')
        donguibogamDiv.className = 'block donguibogam-block'
        donguibogamDiv.style.display = 'block'
        donguibogamDiv.style.visibility = 'visible'
        donguibogamDiv.style.opacity = '1'
        donguibogamDiv.innerHTML = `
          <h3>🌿 한방 치료 및 동의보감 관점</h3>
          <div class="donguibogam-content">${parsedDonguibogam.value.replace(/\n/g, '<br>')}</div>
        `
        resultSection.appendChild(donguibogamDiv)
      }
      
      if (finalCheck.misdiagnosis === 0 && parsedMisdiagnosis.value) {
        const misdiagnosisDiv = document.createElement('div')
        misdiagnosisDiv.className = 'block misdiagnosis-block'
        misdiagnosisDiv.style.display = 'block'
        misdiagnosisDiv.style.visibility = 'visible'
        misdiagnosisDiv.style.opacity = '1'
        misdiagnosisDiv.innerHTML = `
          <h3>⚠️ 오진 사례 및 주의사항</h3>
          <div class="misdiagnosis-content-block">${parsedMisdiagnosis.value.replace(/\n/g, '<br>')}</div>
        `
        resultSection.appendChild(misdiagnosisDiv)
      }
      
      if (finalCheck.cancer === 0 && cancerType.value) {
        const cancerDiv = document.createElement('div')
        cancerDiv.className = 'block cancer-block'
        cancerDiv.style.display = 'block'
        cancerDiv.style.visibility = 'visible'
        cancerDiv.style.opacity = '1'
        cancerDiv.innerHTML = `
          <h3>암 주의: ${cancerType.value}</h3>
          ${cancerInfo.value && typeof cancerInfo.value === 'string' ? `<p>${cancerInfo.value}</p>` : ''}
        `
        resultSection.appendChild(cancerDiv)
      }
      
      await new Promise(resolve => setTimeout(resolve, 500))
      await nextTick()
      finalCheck = checkRequiredSections()
      console.log('📋 재생성 후 최종 확인:', finalCheck)
    }

    // PDF 생성 직전 최종 확인 및 강제 생성
    // 모든 필수 섹션이 확실히 DOM에 존재하도록 보장
    const ensureAllSectionsExist = () => {
      const reportContent = resultSection.querySelector('.report-content') || resultSection.querySelector('.diagnosis-report') || resultSection
      let created = false
      
      // 해리슨 섹션 확인 및 생성
      if (hasHarrisonContent.value && resultSection.querySelectorAll('.harrison-section').length === 0) {
        console.log('🔧 PDF 생성 직전: 해리슨 섹션 강제 생성')
        const harrisonDiv = document.createElement('div')
        harrisonDiv.className = 'harrison-section'
        harrisonDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important;'
        harrisonDiv.innerHTML = `
          <h4 class="subsection-header">📋 해리슨 내과학 기반 진단 프로세스</h4>
          ${parsedHarrison.value.step1 ? `<div class="harrison-step" style="display: block !important;"><h5 class="harrison-step-title">1차: RED FLAGS 체크 (응급 신호)</h5><div class="harrison-step-content">${parsedHarrison.value.step1.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step2 ? `<div class="harrison-step" style="display: block !important;"><h5 class="harrison-step-title">2차: 증상 기반 계통 분류</h5><div class="harrison-step-content">${parsedHarrison.value.step2.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step3 ? `<div class="harrison-step" style="display: block !important;"><h5 class="harrison-step-title">3차: 질환 확률 분석</h5><div class="harrison-step-content">${parsedHarrison.value.step3.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step4 ? `<div class="harrison-step" style="display: block !important;"><h5 class="harrison-step-title">4차: 검사 추천</h5><div class="harrison-step-content">${parsedHarrison.value.step4.replace(/\n/g, '<br>')}</div></div>` : ''}
          ${parsedHarrison.value.step5 ? `<div class="harrison-step" style="display: block !important;"><h5 class="harrison-step-title">5차: 초기 치료 가이드</h5><div class="harrison-step-content">${parsedHarrison.value.step5.replace(/\n/g, '<br>')}</div></div>` : ''}
        `
        reportContent.appendChild(harrisonDiv)
        created = true
      }
      
      // 동의보감 섹션 확인 및 생성
      if (parsedDonguibogam.value && resultSection.querySelectorAll('.donguibogam-block').length === 0) {
        console.log('🔧 PDF 생성 직전: 동의보감 섹션 강제 생성')
        const donguibogamDiv = document.createElement('div')
        donguibogamDiv.className = 'block donguibogam-block'
        donguibogamDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important;'
        donguibogamDiv.innerHTML = `
          <h3>🌿 한방 치료 및 동의보감 관점</h3>
          <div class="donguibogam-content">${parsedDonguibogam.value.replace(/\n/g, '<br>')}</div>
        `
        resultSection.appendChild(donguibogamDiv)
        created = true
      }
      
      // 오진사례 섹션 확인 및 생성
      if (parsedMisdiagnosis.value && resultSection.querySelectorAll('.misdiagnosis-block').length === 0) {
        console.log('🔧 PDF 생성 직전: 오진사례 섹션 강제 생성')
        const misdiagnosisDiv = document.createElement('div')
        misdiagnosisDiv.className = 'block misdiagnosis-block'
        misdiagnosisDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important;'
        misdiagnosisDiv.innerHTML = `
          <h3>⚠️ 오진 사례 및 주의사항</h3>
          <div class="misdiagnosis-content-block">${parsedMisdiagnosis.value.replace(/\n/g, '<br>')}</div>
        `
        resultSection.appendChild(misdiagnosisDiv)
        created = true
      }
      
      // 암 의심 섹션 확인 및 생성
      if (cancerType.value && resultSection.querySelectorAll('.cancer-block').length === 0) {
        console.log('🔧 PDF 생성 직전: 암 의심 섹션 강제 생성')
        const cancerDiv = document.createElement('div')
        cancerDiv.className = 'block cancer-block'
        cancerDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important;'
        cancerDiv.innerHTML = `
          <h3>암 주의: ${cancerType.value}</h3>
          ${cancerInfo.value && typeof cancerInfo.value === 'string' ? `<p>${cancerInfo.value}</p>` : ''}
        `
        resultSection.appendChild(cancerDiv)
        created = true
      }
      
      // 치료 방법 비교 섹션 확인 및 생성
      if (aiReply.value && filteredTreatmentList.value.length > 0 && resultSection.querySelectorAll('.treatment-section').length === 0) {
        console.log('🔧 PDF 생성 직전: 질병별 치료 방법 비교 섹션 강제 생성')
        const treatmentDiv = document.createElement('div')
        treatmentDiv.className = 'block treatment-section'
        treatmentDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important;'
        
        // 치료 방법 테이블 HTML 생성
        let treatmentTableHTML = `
          <h3>🩺 5차: 질병별 치료 방법 비교 & 우수 병원 추천</h3>
          ${diagnosedDisease.value ? `<p class="section-subtitle">📋 <strong>${diagnosedDisease.value}</strong>에 대한 치료 방법과 건강보험심사평가원 인증 우수 병원 정보입니다</p>` : ''}
          <h4 class="subsection-header">💊 치료 방법 비교</h4>
          <table class="treatment-table w-full border text-sm text-gray-800">
            <thead class="bg-green-100 text-center">
              <tr>
                <th>치료 방법명</th>
                <th>치료 효과</th>
                <th>주요 부작용</th>
                <th>치유율(%)</th>
                <th>사망률(%)</th>
                <th>평균 비용(만원)</th>
                <th>병원명</th>
                <th>진료과</th>
                <th>예약</th>
              </tr>
            </thead>
            <tbody>
        `
        
        filteredTreatmentList.value.forEach(item => {
          treatmentTableHTML += `
            <tr>
              <td class="p-2 border">${item.method || '-'}</td>
              <td class="p-2 border">${item.effect || '-'}</td>
              <td class="p-2 border">${item.side_effects || '-'}</td>
              <td class="p-2 border">${item.cure_rate || '-'}</td>
              <td class="p-2 border">${item.mortality_rate || '-'}</td>
              <td class="p-2 border">${item.average_cost || '-'}</td>
              <td class="p-2 border">${item.hospital || '-'}</td>
              <td class="p-2 border">${item.department || '-'}</td>
              <td class="p-2 border">${item.reservation || '-'}</td>
            </tr>
          `
        })
        
        treatmentTableHTML += `
            </tbody>
          </table>
          <p class="text-xs text-gray-600 mt-3">※ 위 정보는 AI 응답에 기반한 의료 참고 자료이며, 실제 진단 및 치료는 전문의와 상담 후 진행해야 합니다.</p>
        `
        
        // 병원 리스트 추가
        if (hospitalList.value && hospitalList.value.length > 0) {
          treatmentTableHTML += `
            <div class="top-hospitals-section">
              <h4 class="top-hospitals-title">🏥 건강보험심사평가원 인증 우수 병원 TOP 10</h4>
              <div class="hospital-cards">
          `
          
          hospitalList.value.slice(0, 10).forEach((hospital, index) => {
            treatmentTableHTML += `
              <div class="hospital-card">
                <div class="hospital-rank">
                  <span class="rank-badge">TOP ${index + 1}</span>
                </div>
                <div class="hospital-header">
                  <h4 class="hospital-name">🏥 ${hospital.name || '병원명 정보 없음'}</h4>
                  <span class="hospital-specialty">${hospital.specialty || ''}</span>
                </div>
                <div class="hospital-info">
                  <p><strong>📍 주소:</strong> ${hospital.address || '주소 정보 없음'}</p>
                  <p><strong>📞 전화:</strong> ${hospital.phone || '전화번호 정보 없음'}</p>
                </div>
              </div>
            `
          })
          
          treatmentTableHTML += `
              </div>
            </div>
          `
        }
        
        treatmentDiv.innerHTML = treatmentTableHTML
        resultSection.appendChild(treatmentDiv)
        created = true
      }
      
      return created
    }
    
    // 최종 확인 및 강제 생성
    const sectionsCreated = ensureAllSectionsExist()
    if (sectionsCreated) {
      await new Promise(resolve => setTimeout(resolve, 500))
      await nextTick()
      await nextTick()
    }
    
    // 🔥 PDF 생성 직전 최종 강제 생성 및 표시 (모든 섹션 확실하게 포함)
    console.log('🔥 PDF 생성 직전 최종 강제 생성 시작')
    
    // 모든 필수 섹션을 resultSection에 직접 추가 (중복 방지)
    const ensureAllSectionsFinal = () => {
      let anyCreated = false
      
      // 치료 방법 비교 섹션
      if (aiReply.value && filteredTreatmentList.value.length > 0 && !resultSection.querySelector('.treatment-section')) {
        console.log('🔥 최종: 치료 방법 비교 섹션 강제 생성')
        const treatmentDiv = document.createElement('div')
        treatmentDiv.className = 'block treatment-section'
        treatmentDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important;'
        
        let treatmentTableHTML = `
          <h3>🩺 5차: 질병별 치료 방법 비교 & 우수 병원 추천</h3>
          ${diagnosedDisease.value ? `<p class="section-subtitle">📋 <strong>${diagnosedDisease.value}</strong>에 대한 치료 방법과 건강보험심사평가원 인증 우수 병원 정보입니다</p>` : ''}
          <h4 class="subsection-header">💊 치료 방법 비교</h4>
          <table class="treatment-table w-full border text-sm text-gray-800" style="width: 100%; border-collapse: collapse;">
            <thead class="bg-green-100 text-center">
              <tr>
                <th style="border: 1px solid #ddd; padding: 8px;">치료 방법명</th>
                <th style="border: 1px solid #ddd; padding: 8px;">치료 효과</th>
                <th style="border: 1px solid #ddd; padding: 8px;">주요 부작용</th>
                <th style="border: 1px solid #ddd; padding: 8px;">치유율(%)</th>
                <th style="border: 1px solid #ddd; padding: 8px;">사망률(%)</th>
                <th style="border: 1px solid #ddd; padding: 8px;">평균 비용(만원)</th>
                <th style="border: 1px solid #ddd; padding: 8px;">병원명</th>
                <th style="border: 1px solid #ddd; padding: 8px;">진료과</th>
                <th style="border: 1px solid #ddd; padding: 8px;">예약</th>
              </tr>
            </thead>
            <tbody>
        `
        
        filteredTreatmentList.value.forEach(item => {
          treatmentTableHTML += `
            <tr>
              <td style="border: 1px solid #ddd; padding: 8px;">${(item.method || '-').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</td>
              <td style="border: 1px solid #ddd; padding: 8px;">${(item.effect || '-').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</td>
              <td style="border: 1px solid #ddd; padding: 8px;">${(item.side_effects || '-').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</td>
              <td style="border: 1px solid #ddd; padding: 8px;">${(item.cure_rate || '-').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</td>
              <td style="border: 1px solid #ddd; padding: 8px;">${(item.mortality_rate || '-').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</td>
              <td style="border: 1px solid #ddd; padding: 8px;">${(item.average_cost || '-').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</td>
              <td style="border: 1px solid #ddd; padding: 8px;">${(item.hospital || '-').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</td>
              <td style="border: 1px solid #ddd; padding: 8px;">${(item.department || '-').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</td>
              <td style="border: 1px solid #ddd; padding: 8px;">${(item.reservation || '-').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</td>
            </tr>
          `
        })
        
        treatmentTableHTML += `
            </tbody>
          </table>
          <p class="text-xs text-gray-600 mt-3">※ 위 정보는 AI 응답에 기반한 의료 참고 자료이며, 실제 진단 및 치료는 전문의와 상담 후 진행해야 합니다.</p>
        `
        
        if (hospitalList.value && hospitalList.value.length > 0) {
          treatmentTableHTML += `
            <div class="top-hospitals-section">
              <h4 class="top-hospitals-title">🏥 건강보험심사평가원 인증 우수 병원 TOP 10</h4>
              <div class="hospital-cards">
          `
          hospitalList.value.slice(0, 10).forEach((hospital, index) => {
            treatmentTableHTML += `
              <div class="hospital-card">
                <div class="hospital-rank"><span class="rank-badge">TOP ${index + 1}</span></div>
                <div class="hospital-header">
                  <h4 class="hospital-name">🏥 ${(hospital.name || '병원명 정보 없음').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</h4>
                  <span class="hospital-specialty">${(hospital.specialty || '').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</span>
                </div>
                <div class="hospital-info">
                  <p><strong>📍 주소:</strong> ${(hospital.address || '주소 정보 없음').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</p>
                  <p><strong>📞 전화:</strong> ${(hospital.phone || '전화번호 정보 없음').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</p>
                </div>
              </div>
            `
          })
          treatmentTableHTML += `</div></div>`
        }
        
        treatmentDiv.innerHTML = treatmentTableHTML
        resultSection.appendChild(treatmentDiv)
        anyCreated = true
      }
      
      // 동의보감 섹션
      if (parsedDonguibogam.value && !resultSection.querySelector('.donguibogam-block')) {
        console.log('🔥 최종: 동의보감 섹션 강제 생성')
        const donguibogamDiv = document.createElement('div')
        donguibogamDiv.className = 'block donguibogam-block'
        donguibogamDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important;'
        donguibogamDiv.innerHTML = `
          <h3>🌿 한방 치료 및 동의보감 관점</h3>
          <div class="donguibogam-content">${parsedDonguibogam.value.replace(/\n/g, '<br>').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</div>
        `
        resultSection.appendChild(donguibogamDiv)
        anyCreated = true
      }
      
      // 오진사례 섹션
      if (parsedMisdiagnosis.value && !resultSection.querySelector('.misdiagnosis-block')) {
        console.log('🔥 최종: 오진사례 섹션 강제 생성')
        const misdiagnosisDiv = document.createElement('div')
        misdiagnosisDiv.className = 'block misdiagnosis-block'
        misdiagnosisDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important;'
        misdiagnosisDiv.innerHTML = `
          <h3>⚠️ 오진 사례 및 주의사항</h3>
          <div class="misdiagnosis-content-block">${parsedMisdiagnosis.value.replace(/\n/g, '<br>').replace(/</g, '&lt;').replace(/>/g, '&gt;')}</div>
        `
        resultSection.appendChild(misdiagnosisDiv)
        anyCreated = true
      }
      
      // 암 의심 섹션
      if (cancerType.value && !resultSection.querySelector('.cancer-block')) {
        console.log('🔥 최종: 암 의심 섹션 강제 생성')
        const cancerDiv = document.createElement('div')
        cancerDiv.className = 'block cancer-block'
        cancerDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important;'
        cancerDiv.innerHTML = `
          <h3>암 주의: ${cancerType.value.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</h3>
          ${cancerInfo.value && typeof cancerInfo.value === 'string' ? `<p>${cancerInfo.value.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</p>` : ''}
        `
        resultSection.appendChild(cancerDiv)
        anyCreated = true
      }
      
      return anyCreated
    }
    
    const finalSectionsCreated = ensureAllSectionsFinal()
    if (finalSectionsCreated) {
      await new Promise(resolve => setTimeout(resolve, 1000))
      await nextTick()
      await nextTick()
    }
    
    // 최종 섹션 확인
    const finalSectionCheck = checkRequiredSections()
    console.log('📋 PDF 생성 직전 최종 섹션 확인:', finalSectionCheck)
    
    // 사용자 이름 가져오기
    const userName = sessionStorage.getItem('userName') || '환자'
    const dateStr = new Date().toISOString().split('T')[0]
    const filename = `AI진단결과_${userName}_${dateStr}.pdf`
    
    // 섹션의 실제 크기 계산 (모든 하위 요소 포함)
    // 모든 가능한 요소 선택자
    const allSelectors = `
      .block, 
      .health-check-section, 
      .harrison-section, 
      .treatment-section, 
      .hospital-section,
      .cancer-block,
      .cancer-map-block,
      .consultation-block,
      .pdf-download-block,
      .donguibogam-block,
      .misdiagnosis-block,
      .harrison-step,
      .section-block,
      .subsection-block,
      .diagnosis-report,
      .report-content,
      .medical-image-section,
      .treatment-table,
      .top-hospitals-section,
      .health-check-summary,
      .fallback-notice,
      .loading-analysis,
      .auto-analysis-prompt
    `
    
    const allBlocksForSize = resultSection.querySelectorAll(allSelectors)
    let maxHeight = 0
    let maxWidth = 0
    const sectionTop = resultSection.getBoundingClientRect().top
    
    // 모든 블록의 높이 계산
    allBlocksForSize.forEach(block => {
      const rect = block.getBoundingClientRect()
      const blockTop = rect.top
      const blockHeight = rect.height
      const blockBottom = blockTop + blockHeight
      const relativeBottom = blockBottom - sectionTop
      
      if (relativeBottom > maxHeight) {
        maxHeight = relativeBottom
      }
      if (rect.width > maxWidth) {
        maxWidth = rect.width
      }
    })
    
    // 추가로 모든 하위 요소 확인
    const allChildren = resultSection.querySelectorAll('*')
    allChildren.forEach(child => {
      const rect = child.getBoundingClientRect()
      if (rect.height > 0 && rect.width > 0) {
        const childBottom = rect.bottom - sectionTop
        if (childBottom > maxHeight) {
          maxHeight = childBottom
        }
      }
    })
    
    // 제목과 기타 중요한 요소들 확인
    const importantElements = resultSection.querySelectorAll('h2, h3, h4, h5, .page-title, .subsection-header')
    importantElements.forEach(el => {
      const rect = el.getBoundingClientRect()
      const elementBottom = rect.bottom - sectionTop
      if (elementBottom > maxHeight) {
        maxHeight = elementBottom
      }
    })
    
    // 최종 높이 계산 (여러 방법으로 계산한 값 중 최대값)
    const calculatedHeights = [
      resultSection.scrollHeight,
      resultSection.offsetHeight,
      resultSection.clientHeight,
      maxHeight,
      resultSection.getBoundingClientRect().height,
      document.body.scrollHeight - resultSection.getBoundingClientRect().top
    ]
    
    const scrollHeight = Math.max(...calculatedHeights, 2000) // 최소 2000px 보장
    const scrollWidth = Math.max(
      resultSection.scrollWidth || resultSection.offsetWidth,
      resultSection.clientWidth,
      maxWidth,
      1400
    )
    
    console.log('📏 PDF 크기 계산:', {
      scrollHeight,
      scrollWidth,
      maxHeight,
      maxWidth,
      blocks: allBlocksForSize.length,
      images: images.length,
      sections: {
        harrison: resultSection.querySelectorAll('.harrison-section').length,
        treatment: resultSection.querySelectorAll('.treatment-section').length,
        cancer: resultSection.querySelectorAll('.cancer-block').length,
        donguibogam: resultSection.querySelectorAll('.donguibogam-block').length,
        misdiagnosis: resultSection.querySelectorAll('.misdiagnosis-block').length
      }
    })

    // PDF 옵션 설정 - 모든 내용이 보이도록 개선
    const opt = {
      margin: [5, 5, 5, 5], // 여백 최소화
      filename: filename,
      image: { 
        type: 'jpeg', 
        quality: 0.95 // 품질 약간 낮춰서 파일 크기 최적화
      },
      html2canvas: { 
        scale: 2, // 고해상도
        useCORS: true, // 외부 이미지 허용
        allowTaint: false, // 보안을 위해 false로 설정
        logging: false, // CORS 오류 로그 줄이기 위해 false로 설정
        letterRendering: true, // 텍스트 렌더링 개선
        backgroundColor: '#ffffff', // 배경색 설정
        scrollX: 0,
        scrollY: 0,
        width: scrollWidth,
        height: scrollHeight,
        x: 0,
        y: 0,
        removeContainer: false, // 컨테이너 유지
        ignoreElements: (element) => {
          // 지도 관련 요소는 무시 (CORS 오류 방지)
          if (element.id === 'map' || 
              element.classList.contains('map-container') ||
              (element.tagName === 'IFRAME' && (element.src?.includes('kakao') || element.src?.includes('daum'))) ||
              (element.tagName === 'IMG' && (element.src?.includes('mts.daumcdn.net') || element.src?.includes('kakao')))) {
            return true
          }
          return false
        },
        onclone: (clonedDoc) => {
          // 복제된 문서에서 모든 요소가 표시되도록 보장
          const clonedSection = clonedDoc.querySelector('.result-section')
          if (clonedSection) {
            // PDF에 반드시 포함되어야 하는 섹션들 강제 표시
            const requiredSelectors = [
              '.harrison-section',
              '.harrison-step',
              '.donguibogam-block',
              '.misdiagnosis-block',
              '.cancer-block',
              '.cancer-map-block',
              '.block',
              '.treatment-section',
              '.hospital-section',
              '.report-content',
              '.diagnosis-report'
            ]
            
            requiredSelectors.forEach(selector => {
              const elements = clonedSection.querySelectorAll(selector)
              elements.forEach(el => {
                el.style.display = ''
                el.style.visibility = 'visible'
                el.style.opacity = '1'
                el.style.height = 'auto'
                el.style.overflow = 'visible'
                el.style.maxHeight = 'none'
                el.style.maxWidth = 'none'
              })
            })
            
            // 지도 컨테이너 숨기기 (CORS 문제 방지)
            const mapContainers = clonedSection.querySelectorAll('#map, .map-container, iframe[src*="kakao"], iframe[src*="daum"]')
            mapContainers.forEach(map => {
              map.style.display = 'none'
              map.style.visibility = 'hidden'
              map.style.height = '0'
              map.style.overflow = 'hidden'
            })
            
            // 카카오맵 타일 이미지 숨기기 (CORS 오류 방지)
            const mapImages = clonedSection.querySelectorAll('img[src*="mts.daumcdn.net"], img[src*="kakao"]')
            mapImages.forEach(img => {
              img.style.display = 'none'
              img.style.visibility = 'hidden'
            })
            
            // 모든 숨겨진 요소 표시 (지도 제외)
            const hiddenElements = clonedSection.querySelectorAll('[style*="display: none"], [style*="display:none"]')
            hiddenElements.forEach(el => {
              // 지도 관련 요소는 제외
              if (!el.id || el.id !== 'map') {
                if (!el.classList.contains('map-container') && !el.closest('#map')) {
                  el.style.display = ''
                  el.style.visibility = 'visible'
                  el.style.opacity = '1'
                }
              }
            })
            
            // 모든 블록 요소 표시
            const allBlocks = clonedSection.querySelectorAll('.block, .harrison-section, .treatment-section, .cancer-block, .donguibogam-block, .misdiagnosis-block, .cancer-map-block, .report-content, .diagnosis-report')
            allBlocks.forEach(block => {
              block.style.display = ''
              block.style.visibility = 'visible'
              block.style.opacity = '1'
              block.style.height = 'auto'
              block.style.maxHeight = 'none'
            })
            
            // 해리슨 단계들도 표시
            const harrisonSteps = clonedSection.querySelectorAll('.harrison-step')
            harrisonSteps.forEach(step => {
              step.style.display = ''
              step.style.visibility = 'visible'
              step.style.opacity = '1'
              step.style.height = 'auto'
            })
            
            // 모든 텍스트 요소도 표시
            const textElements = clonedSection.querySelectorAll('p, div, span, h1, h2, h3, h4, h5, h6, li, td, th')
            textElements.forEach(el => {
              if (el.style.display === 'none') {
                el.style.display = ''
              }
              if (el.style.visibility === 'hidden') {
                el.style.visibility = 'visible'
              }
            })
            
            // 모든 텍스트 콘텐츠도 강제 표시
            const textContainers = clonedSection.querySelectorAll('.harrison-step-content, .donguibogam-content, .misdiagnosis-content-block, .report-content, .diagnosis-report')
            textContainers.forEach(container => {
              container.style.display = ''
              container.style.visibility = 'visible'
              container.style.opacity = '1'
              container.style.height = 'auto'
              container.style.overflow = 'visible'
            })
            
            // 테이블도 강제 표시
            const tables = clonedSection.querySelectorAll('table, .treatment-table, .ai-table')
            tables.forEach(table => {
              table.style.display = ''
              table.style.visibility = 'visible'
              table.style.opacity = '1'
              table.style.width = '100%'
            })
            
            // 🔥 최종 확인 및 누락된 섹션 생성 (항상 생성)
            const clonedReportContent = clonedSection.querySelector('.report-content') || clonedSection.querySelector('.diagnosis-report') || clonedSection
            
            // 모든 필수 섹션을 항상 생성 (기존 섹션 제거 후 재생성)
            console.log('🔥 onclone: 모든 필수 섹션 강제 생성 시작')
            
            // 1. 치료 방법 비교 섹션 (항상 생성)
            if (aiReply.value && filteredTreatmentList.value.length > 0) {
              const existingTreatment = clonedSection.querySelector('.treatment-section')
              if (existingTreatment) existingTreatment.remove()
              
              console.log('🔥 onclone: 치료 방법 비교 섹션 생성')
              const treatmentDiv = clonedDoc.createElement('div')
              treatmentDiv.className = 'block treatment-section'
              treatmentDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important; margin: 20px 0 !important; padding: 20px !important; background: white !important;'
              
              let treatmentTableHTML = `
                <h3 style="font-size: 20px; font-weight: bold; margin-bottom: 15px;">🩺 5차: 질병별 치료 방법 비교 & 우수 병원 추천</h3>
                ${diagnosedDisease.value ? `<p style="margin-bottom: 15px;">📋 <strong>${diagnosedDisease.value}</strong>에 대한 치료 방법과 건강보험심사평가원 인증 우수 병원 정보입니다</p>` : ''}
                <h4 style="font-size: 18px; font-weight: bold; margin: 15px 0;">💊 치료 방법 비교</h4>
                <table style="width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 12px;">
                  <thead style="background: #d1fae5; text-align: center;">
                    <tr>
                      <th style="border: 1px solid #000; padding: 8px;">치료 방법명</th>
                      <th style="border: 1px solid #000; padding: 8px;">치료 효과</th>
                      <th style="border: 1px solid #000; padding: 8px;">주요 부작용</th>
                      <th style="border: 1px solid #000; padding: 8px;">치유율(%)</th>
                      <th style="border: 1px solid #000; padding: 8px;">사망률(%)</th>
                      <th style="border: 1px solid #000; padding: 8px;">평균 비용(만원)</th>
                      <th style="border: 1px solid #000; padding: 8px;">병원명</th>
                      <th style="border: 1px solid #000; padding: 8px;">진료과</th>
                      <th style="border: 1px solid #000; padding: 8px;">예약</th>
                    </tr>
                  </thead>
                  <tbody>
              `
              
              filteredTreatmentList.value.forEach(item => {
                const escapeHtml = (text) => String(text || '-').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
                treatmentTableHTML += `
                  <tr>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.method)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.effect)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.side_effects)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.cure_rate)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.mortality_rate)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.average_cost)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.hospital)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.department)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.reservation)}</td>
                  </tr>
                `
              })
              
              treatmentTableHTML += `
                  </tbody>
                </table>
                <p style="font-size: 11px; color: #666; margin-top: 10px;">※ 위 정보는 AI 응답에 기반한 의료 참고 자료이며, 실제 진단 및 치료는 전문의와 상담 후 진행해야 합니다.</p>
              `
              
              if (hospitalList.value && hospitalList.value.length > 0) {
                treatmentTableHTML += `
                  <div style="margin-top: 30px;">
                    <h4 style="font-size: 18px; font-weight: bold; margin: 15px 0;">🏥 건강보험심사평가원 인증 우수 병원 TOP 10</h4>
                    <div>
                `
                hospitalList.value.slice(0, 10).forEach((hospital, index) => {
                  treatmentTableHTML += `
                    <div style="border: 1px solid #ddd; padding: 15px; margin: 10px 0; background: #f9f9f9;">
                      <div style="font-weight: bold; color: #dc2626; margin-bottom: 5px;">TOP ${index + 1} 🏥 ${escapeHtml(hospital.name || '병원명 정보 없음')}</div>
                      <div style="color: #666; margin: 5px 0;">📍 ${escapeHtml(hospital.address || '주소 정보 없음')}</div>
                      <div style="color: #666; margin: 5px 0;">📞 ${escapeHtml(hospital.phone || '전화번호 정보 없음')}</div>
                    </div>
                  `
                })
                treatmentTableHTML += `</div></div>`
              }
              
              treatmentDiv.innerHTML = treatmentTableHTML
              clonedSection.appendChild(treatmentDiv)
            }
            
            // 2. 동의보감 섹션 (항상 생성)
            if (parsedDonguibogam.value) {
              const existingDonguibogam = clonedSection.querySelector('.donguibogam-block')
              if (existingDonguibogam) existingDonguibogam.remove()
              
              console.log('🔥 onclone: 동의보감 섹션 생성')
              const donguibogamDiv = clonedDoc.createElement('div')
              donguibogamDiv.className = 'block donguibogam-block'
              donguibogamDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important; margin: 20px 0 !important; padding: 20px !important; background: white !important;'
              const escapeHtmlDonguibogam = (text) => String(text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
              donguibogamDiv.innerHTML = `
                <h3 style="font-size: 20px; font-weight: bold; margin-bottom: 15px;">🌿 한방 치료 및 동의보감 관점</h3>
                <div style="line-height: 1.6; margin: 15px 0;">${escapeHtmlDonguibogam(parsedDonguibogam.value).replace(/\n/g, '<br>')}</div>
              `
              clonedSection.appendChild(donguibogamDiv)
            }
            
            // 3. 오진사례 섹션 (항상 생성)
            if (parsedMisdiagnosis.value) {
              const existingMisdiagnosis = clonedSection.querySelector('.misdiagnosis-block')
              if (existingMisdiagnosis) existingMisdiagnosis.remove()
              
              console.log('🔥 onclone: 오진사례 섹션 생성')
              const misdiagnosisDiv = clonedDoc.createElement('div')
              misdiagnosisDiv.className = 'block misdiagnosis-block'
              misdiagnosisDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important; margin: 20px 0 !important; padding: 20px !important; background: white !important;'
              const escapeHtmlMisdiagnosis = (text) => String(text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
              misdiagnosisDiv.innerHTML = `
                <h3 style="font-size: 20px; font-weight: bold; margin-bottom: 15px;">⚠️ 오진 사례 및 주의사항</h3>
                <div style="line-height: 1.6; margin: 15px 0;">${escapeHtmlMisdiagnosis(parsedMisdiagnosis.value).replace(/\n/g, '<br>')}</div>
              `
              clonedSection.appendChild(misdiagnosisDiv)
            }
            
            // 4. 암 의심 섹션 (항상 생성)
            if (cancerType.value) {
              const existingCancer = clonedSection.querySelector('.cancer-block')
              if (existingCancer) existingCancer.remove()
              
              console.log('🔥 onclone: 암 의심 섹션 생성')
              const cancerDiv = clonedDoc.createElement('div')
              cancerDiv.className = 'block cancer-block'
              cancerDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important; margin: 20px 0 !important; padding: 20px !important; background: white !important;'
              const escapeHtmlCancer = (text) => String(text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
              cancerDiv.innerHTML = `
                <h3 style="font-size: 20px; font-weight: bold; margin-bottom: 15px;">암 주의: ${escapeHtmlCancer(cancerType.value)}</h3>
                ${cancerInfo.value && typeof cancerInfo.value === 'string' ? `<p style="line-height: 1.6; margin: 15px 0;">${escapeHtmlCancer(cancerInfo.value)}</p>` : ''}
              `
              clonedSection.appendChild(cancerDiv)
            }
            
            let finalCheck = {
              harrison: clonedSection.querySelectorAll('.harrison-section').length,
              donguibogam: clonedSection.querySelectorAll('.donguibogam-block').length,
              misdiagnosis: clonedSection.querySelectorAll('.misdiagnosis-block').length,
              cancer: clonedSection.querySelectorAll('.cancer-block').length,
              cancerMap: clonedSection.querySelectorAll('.cancer-map-block').length,
              treatment: clonedSection.querySelectorAll('.treatment-section').length,
              harrisonSteps: harrisonSteps.length,
              reportContent: clonedSection.querySelectorAll('.report-content').length,
              diagnosisReport: clonedSection.querySelectorAll('.diagnosis-report').length
            }
            
            console.log('📋 복제된 문서 최종 섹션 확인:', finalCheck)
            
            // 해리슨 섹션 생성 (누락된 경우만)
            if (finalCheck.harrison === 0 && hasHarrisonContent.value) {
              console.log('🔧 onclone: 해리슨 섹션 생성')
              const harrisonDiv = clonedDoc.createElement('div')
              harrisonDiv.className = 'harrison-section'
              harrisonDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important; margin: 20px 0 !important; padding: 20px !important; background: white !important;'
              harrisonDiv.innerHTML = `
                <h4 style="font-size: 18px; font-weight: bold; margin-bottom: 15px;">📋 해리슨 내과학 기반 진단 프로세스</h4>
                ${parsedHarrison.value.step1 ? `<div style="margin: 15px 0;"><h5 style="font-size: 16px; font-weight: bold; margin-bottom: 10px;">1차: RED FLAGS 체크 (응급 신호)</h5><div style="line-height: 1.6;">${String(parsedHarrison.value.step1 || '').replace(/\n/g, '<br>')}</div></div>` : ''}
                ${parsedHarrison.value.step2 ? `<div style="margin: 15px 0;"><h5 style="font-size: 16px; font-weight: bold; margin-bottom: 10px;">2차: 증상 기반 계통 분류</h5><div style="line-height: 1.6;">${String(parsedHarrison.value.step2 || '').replace(/\n/g, '<br>')}</div></div>` : ''}
                ${parsedHarrison.value.step3 ? `<div style="margin: 15px 0;"><h5 style="font-size: 16px; font-weight: bold; margin-bottom: 10px;">3차: 질환 확률 분석</h5><div style="line-height: 1.6;">${String(parsedHarrison.value.step3 || '').replace(/\n/g, '<br>')}</div></div>` : ''}
                ${parsedHarrison.value.step4 ? `<div style="margin: 15px 0;"><h5 style="font-size: 16px; font-weight: bold; margin-bottom: 10px;">4차: 검사 추천</h5><div style="line-height: 1.6;">${String(parsedHarrison.value.step4 || '').replace(/\n/g, '<br>')}</div></div>` : ''}
                ${parsedHarrison.value.step5 ? `<div style="margin: 15px 0;"><h5 style="font-size: 16px; font-weight: bold; margin-bottom: 10px;">5차: 초기 치료 가이드</h5><div style="line-height: 1.6;">${String(parsedHarrison.value.step5 || '').replace(/\n/g, '<br>')}</div></div>` : ''}
              `
              clonedReportContent.appendChild(harrisonDiv)
            }
            
            // 암 의심 섹션 생성 (누락된 경우만)
            if (finalCheck.cancer === 0 && cancerType.value) {
              console.log('🔧 onclone: 암 의심 섹션 생성')
              const cancerDiv = clonedDoc.createElement('div')
              cancerDiv.className = 'block cancer-block'
              cancerDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important; margin: 20px 0 !important; padding: 20px !important; background: white !important;'
              const escapeHtmlCancer = (text) => String(text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
              cancerDiv.innerHTML = `
                <h3 style="font-size: 20px; font-weight: bold; margin-bottom: 15px;">암 주의: ${escapeHtmlCancer(cancerType.value)}</h3>
                ${cancerInfo.value && typeof cancerInfo.value === 'string' ? `<p style="line-height: 1.6; margin: 15px 0;">${escapeHtmlCancer(cancerInfo.value)}</p>` : ''}
              `
              clonedSection.appendChild(cancerDiv)
            }
            
            // 질병별 치료 방법 비교 섹션 생성 (항상 생성 시도)
            if (aiReply.value && filteredTreatmentList.value.length > 0) {
              // 기존 섹션 제거 후 재생성 (확실하게 포함되도록)
              const existingTreatment = clonedSection.querySelector('.treatment-section')
              if (existingTreatment) {
                existingTreatment.remove()
              }
              
              console.log('🔥 onclone: 질병별 치료 방법 비교 섹션 강제 생성')
              const treatmentDiv = clonedDoc.createElement('div')
              treatmentDiv.className = 'block treatment-section'
              treatmentDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important;'
              
              // 치료 방법 테이블 HTML 생성
              let treatmentTableHTML = `
                <h3>🩺 5차: 질병별 치료 방법 비교 & 우수 병원 추천</h3>
                ${diagnosedDisease.value ? `<p class="section-subtitle">📋 <strong>${diagnosedDisease.value}</strong>에 대한 치료 방법과 건강보험심사평가원 인증 우수 병원 정보입니다</p>` : ''}
                <h4 class="subsection-header">💊 치료 방법 비교</h4>
                <table class="treatment-table w-full border text-sm text-gray-800">
                  <thead class="bg-green-100 text-center">
                    <tr>
                      <th>치료 방법명</th>
                      <th>치료 효과</th>
                      <th>주요 부작용</th>
                      <th>치유율(%)</th>
                      <th>사망률(%)</th>
                      <th>평균 비용(만원)</th>
                      <th>병원명</th>
                      <th>진료과</th>
                      <th>예약</th>
                    </tr>
                  </thead>
                  <tbody>
              `
              
              filteredTreatmentList.value.forEach(item => {
                const escapeHtml = (text) => String(text || '-').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
                treatmentTableHTML += `
                  <tr>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.method)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.effect)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.side_effects)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.cure_rate)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.mortality_rate)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.average_cost)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.hospital)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.department)}</td>
                    <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.reservation)}</td>
                  </tr>
                `
              })
              
              treatmentTableHTML += `
                  </tbody>
                </table>
                <p style="font-size: 11px; color: #666; margin-top: 10px;">※ 위 정보는 AI 응답에 기반한 의료 참고 자료이며, 실제 진단 및 치료는 전문의와 상담 후 진행해야 합니다.</p>
              `
              
              // 병원 리스트 추가
              if (hospitalList.value && hospitalList.value.length > 0) {
                treatmentTableHTML += `
                  <div style="margin-top: 30px;">
                    <h4 style="font-size: 18px; font-weight: bold; margin: 15px 0;">🏥 건강보험심사평가원 인증 우수 병원 TOP 10</h4>
                    <div>
                `
                
                hospitalList.value.slice(0, 10).forEach((hospital, index) => {
                  const escapeHtml = (text) => String(text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
                  treatmentTableHTML += `
                    <div style="border: 1px solid #ddd; padding: 15px; margin: 10px 0; background: #f9f9f9;">
                      <div style="font-weight: bold; color: #dc2626; margin-bottom: 5px;">TOP ${index + 1} 🏥 ${escapeHtml(hospital.name || '병원명 정보 없음')}</div>
                      <div style="color: #666; margin: 5px 0;">📍 ${escapeHtml(hospital.address || '주소 정보 없음')}</div>
                      <div style="color: #666; margin: 5px 0;">📞 ${escapeHtml(hospital.phone || '전화번호 정보 없음')}</div>
                    </div>
                  `
                })
                
                treatmentTableHTML += `
                    </div>
                  </div>
                `
              }
              
              treatmentDiv.innerHTML = treatmentTableHTML
              clonedSection.appendChild(treatmentDiv)
            }
            
            // 최종 확인 (이미 위에서 finalSectionsCheck로 확인했으므로 중복 제거)
            console.log('✅ onclone: 모든 필수 섹션 생성 및 표시 완료')
            
            // 🔥 최종 확인: 모든 섹션이 확실히 표시되도록 강제 스타일 적용
            const allRequiredSections = clonedSection.querySelectorAll('.treatment-section, .donguibogam-block, .misdiagnosis-block, .cancer-block, .harrison-section')
            allRequiredSections.forEach(section => {
              section.style.setProperty('display', 'block', 'important')
              section.style.setProperty('visibility', 'visible', 'important')
              section.style.setProperty('opacity', '1', 'important')
              section.style.setProperty('height', 'auto', 'important')
              section.style.setProperty('position', 'relative', 'important')
              section.style.setProperty('width', '100%', 'important')
              section.style.setProperty('margin', '20px 0', 'important')
              section.style.setProperty('padding', '20px', 'important')
              section.style.setProperty('background', 'white', 'important')
              section.style.setProperty('overflow', 'visible', 'important')
              section.style.setProperty('max-height', 'none', 'important')
              section.style.setProperty('max-width', 'none', 'important')
            })
            
            // 테이블도 강제 표시
            const allTables = clonedSection.querySelectorAll('table, .treatment-table')
            allTables.forEach(table => {
              table.style.setProperty('display', 'table', 'important')
              table.style.setProperty('visibility', 'visible', 'important')
              table.style.setProperty('width', '100%', 'important')
              table.style.setProperty('border-collapse', 'collapse', 'important')
            })
            
            // 🔥 필수 섹션 최종 확인 및 누락된 섹션 재생성 (조건 완화)
            console.log('🔥 onclone: 필수 섹션 최종 확인 및 재생성')
            
            // 1. 치료 방법 비교 섹션 (조건 완화: aiReply만 있으면 생성)
            if (aiReply.value) {
              const existingTreatment = clonedSection.querySelector('.treatment-section')
              if (!existingTreatment || (filteredTreatmentList.value && filteredTreatmentList.value.length > 0)) {
                if (existingTreatment) existingTreatment.remove()
                
                console.log('🔥 onclone: 치료 방법 비교 섹션 재생성 (조건 완화)')
                const treatmentDiv = clonedDoc.createElement('div')
                treatmentDiv.className = 'block treatment-section'
                treatmentDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important; margin: 20px 0 !important; padding: 20px !important; background: white !important;'
                
                let treatmentTableHTML = `<h3 style="font-size: 20px; font-weight: bold; margin-bottom: 15px;">🩺 5차: 질병별 치료 방법 비교 & 우수 병원 추천</h3>`
                
                if (filteredTreatmentList.value && filteredTreatmentList.value.length > 0) {
                  treatmentTableHTML += `${diagnosedDisease.value ? `<p style="margin-bottom: 15px;">📋 <strong>${diagnosedDisease.value}</strong>에 대한 치료 방법과 건강보험심사평가원 인증 우수 병원 정보입니다</p>` : ''}
                    <h4 style="font-size: 18px; font-weight: bold; margin: 15px 0;">💊 치료 방법 비교</h4>
                    <table style="width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 12px;">
                      <thead style="background: #d1fae5; text-align: center;">
                        <tr>
                          <th style="border: 1px solid #000; padding: 8px;">치료 방법명</th>
                          <th style="border: 1px solid #000; padding: 8px;">치료 효과</th>
                          <th style="border: 1px solid #000; padding: 8px;">주요 부작용</th>
                          <th style="border: 1px solid #000; padding: 8px;">치유율(%)</th>
                          <th style="border: 1px solid #000; padding: 8px;">사망률(%)</th>
                          <th style="border: 1px solid #000; padding: 8px;">평균 비용(만원)</th>
                          <th style="border: 1px solid #000; padding: 8px;">병원명</th>
                          <th style="border: 1px solid #000; padding: 8px;">진료과</th>
                          <th style="border: 1px solid #000; padding: 8px;">예약</th>
                        </tr>
                      </thead>
                      <tbody>`
                  
                  filteredTreatmentList.value.forEach(item => {
                    const escapeHtml = (text) => String(text || '-').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
                    treatmentTableHTML += `
                      <tr>
                        <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.method)}</td>
                        <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.effect)}</td>
                        <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.side_effects)}</td>
                        <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.cure_rate)}</td>
                        <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.mortality_rate)}</td>
                        <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.average_cost)}</td>
                        <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.hospital)}</td>
                        <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.department)}</td>
                        <td style="border: 1px solid #000; padding: 8px;">${escapeHtml(item.reservation)}</td>
                      </tr>`
                  })
                  
                  treatmentTableHTML += `</tbody></table>
                    <p style="font-size: 11px; color: #666; margin-top: 10px;">※ 위 정보는 AI 응답에 기반한 의료 참고 자료이며, 실제 진단 및 치료는 전문의와 상담 후 진행해야 합니다.</p>`
                  
                  if (hospitalList.value && hospitalList.value.length > 0) {
                    treatmentTableHTML += `<div style="margin-top: 30px;">
                      <h4 style="font-size: 18px; font-weight: bold; margin: 15px 0;">🏥 건강보험심사평가원 인증 우수 병원 TOP 10</h4>
                      <div>`
                    hospitalList.value.slice(0, 10).forEach((hospital, index) => {
                      const escapeHtml = (text) => String(text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
                      treatmentTableHTML += `
                        <div style="border: 1px solid #ddd; padding: 15px; margin: 10px 0; background: #f9f9f9;">
                          <div style="font-weight: bold; color: #dc2626; margin-bottom: 5px;">TOP ${index + 1} 🏥 ${escapeHtml(hospital.name || '병원명 정보 없음')}</div>
                          <div style="color: #666; margin: 5px 0;">📍 ${escapeHtml(hospital.address || '주소 정보 없음')}</div>
                          <div style="color: #666; margin: 5px 0;">📞 ${escapeHtml(hospital.phone || '전화번호 정보 없음')}</div>
                        </div>`
                    })
                    treatmentTableHTML += `</div></div>`
                  }
                } else {
                  treatmentTableHTML += `<p style="margin: 15px 0;">치료 방법 정보를 준비 중입니다.</p>`
                }
                
                treatmentDiv.innerHTML = treatmentTableHTML
                clonedSection.appendChild(treatmentDiv)
              }
            }
            
            // 2. 동의보감 섹션 (조건 완화: 항상 생성 시도)
            if (!clonedSection.querySelector('.donguibogam-block') && parsedDonguibogam.value) {
              console.log('🔥 onclone: 동의보감 섹션 재생성')
              const donguibogamDiv = clonedDoc.createElement('div')
              donguibogamDiv.className = 'block donguibogam-block'
              donguibogamDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important; margin: 20px 0 !important; padding: 20px !important; background: white !important;'
              const escapeHtmlDonguibogam = (text) => String(text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
              donguibogamDiv.innerHTML = `
                <h3 style="font-size: 20px; font-weight: bold; margin-bottom: 15px;">🌿 한방 치료 및 동의보감 관점</h3>
                <div style="line-height: 1.6; margin: 15px 0;">${escapeHtmlDonguibogam(parsedDonguibogam.value).replace(/\n/g, '<br>')}</div>
              `
              clonedSection.appendChild(donguibogamDiv)
            }
            
            // 3. 오진사례 섹션 (조건 완화: 항상 생성 시도)
            if (!clonedSection.querySelector('.misdiagnosis-block') && parsedMisdiagnosis.value) {
              console.log('🔥 onclone: 오진사례 섹션 재생성')
              const misdiagnosisDiv = clonedDoc.createElement('div')
              misdiagnosisDiv.className = 'block misdiagnosis-block'
              misdiagnosisDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important; margin: 20px 0 !important; padding: 20px !important; background: white !important;'
              const escapeHtmlMisdiagnosis = (text) => String(text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
              misdiagnosisDiv.innerHTML = `
                <h3 style="font-size: 20px; font-weight: bold; margin-bottom: 15px;">⚠️ 오진 사례 및 주의사항</h3>
                <div style="line-height: 1.6; margin: 15px 0;">${escapeHtmlMisdiagnosis(parsedMisdiagnosis.value).replace(/\n/g, '<br>')}</div>
              `
              clonedSection.appendChild(misdiagnosisDiv)
            }
            
            // 4. 암 의심 섹션 (조건 완화: 항상 생성 시도)
            if (!clonedSection.querySelector('.cancer-block') && cancerType.value) {
              console.log('🔥 onclone: 암 의심 섹션 재생성')
              const cancerDiv = clonedDoc.createElement('div')
              cancerDiv.className = 'block cancer-block'
              cancerDiv.style.cssText = 'display: block !important; visibility: visible !important; opacity: 1 !important; height: auto !important; position: relative !important; width: 100% !important; margin: 20px 0 !important; padding: 20px !important; background: white !important;'
              const escapeHtmlCancer = (text) => String(text || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;')
              cancerDiv.innerHTML = `
                <h3 style="font-size: 20px; font-weight: bold; margin-bottom: 15px;">암 주의: ${escapeHtmlCancer(cancerType.value)}</h3>
                ${cancerInfo.value && typeof cancerInfo.value === 'string' ? `<p style="line-height: 1.6; margin: 15px 0;">${escapeHtmlCancer(cancerInfo.value)}</p>` : ''}
              `
              clonedSection.appendChild(cancerDiv)
            }
            
            // 최종 확인 로그
            const finalSectionsCheck = {
              treatment: clonedSection.querySelectorAll('.treatment-section').length,
              donguibogam: clonedSection.querySelectorAll('.donguibogam-block').length,
              misdiagnosis: clonedSection.querySelectorAll('.misdiagnosis-block').length,
              cancer: clonedSection.querySelectorAll('.cancer-block').length
            }
            console.log('✅ onclone 최종 섹션 확인:', finalSectionsCheck)
            
            // 여전히 누락된 섹션이 있으면 경고
            if (finalCheck.harrison === 0 && hasHarrisonContent.value) {
              console.warn('⚠️ 경고: 해리슨 섹션이 복제된 문서에 없습니다.')
            }
            if (finalCheck.donguibogam === 0 && parsedDonguibogam.value) {
              console.warn('⚠️ 경고: 동의보감 섹션이 복제된 문서에 없습니다.')
            }
            if (finalCheck.misdiagnosis === 0 && parsedMisdiagnosis.value) {
              console.warn('⚠️ 경고: 오진사례 섹션이 복제된 문서에 없습니다.')
            }
            if (finalCheck.cancer === 0 && cancerType.value) {
              console.warn('⚠️ 경고: 암 의심 섹션이 복제된 문서에 없습니다.')
            }
            if (finalCheck.treatment === 0 && aiReply.value && filteredTreatmentList.value.length > 0) {
              console.warn('⚠️ 경고: 질병별 치료 방법 비교 섹션이 복제된 문서에 없습니다.')
            }
          }
        }
      },
      jsPDF: { 
        unit: 'mm', 
        format: 'a4', 
        orientation: 'portrait',
        compress: true
      },
      pagebreak: { 
        mode: ['avoid-all', 'css', 'legacy'],
        before: '.page-break-before',
        after: '.page-break-after',
        avoid: [
          '.no-break', 
          'table', 
          'tr', 
          '.block', 
          '.health-check-section',
          '.harrison-section',
          '.harrison-step',
          '.treatment-section',
          '.hospital-section',
          '.donguibogam-block',
          '.misdiagnosis-block',
          '.cancer-block',
          '.cancer-map-block',
          '.consultation-block',
          '.pdf-download-block',
          '.section-block',
          '.subsection-block',
          '.diagnosis-report',
          '.report-content'
        ]
      }
    }

    console.log('📄 PDF 생성 시작:', {
      width: scrollWidth,
      height: scrollHeight,
      filename
    })

    // ✨ AI 분석 결과 ✨ 화면의 모든 내용이 PDF에 포함되도록 최종 확인 및 강제 표시
    console.log('🔍 PDF 생성 직전 최종 확인: ✨ AI 분석 결과 ✨ 화면 전체 내용 포함 확인')
    
    // 모든 필수 섹션 강제 표시
    const finalSections = [
      '.page-title',                    // ✨ AI 분석 결과 ✨ 제목
      '.fallback-notice',               // Fallback 응답 알림
      '.health-check-section',          // 건강검진 섹션
      '.harrison-section',              // 해리슨 내과학 기반 진단 프로세스
      '.treatment-section',             // 질병별 치료 방법 비교
      '.hospital-section',              // 병원 정보
      '.cancer-block',                  // 암 의심
      '.cancer-map-block',              // 암 관련 병원 찾기
      '.donguibogam-block',            // 한방 치료 및 동의보감 관점
      '.misdiagnosis-block',            // 오진 사례 및 주의사항
      '.consultation-block',            // AI 추가 상담
      '.diagnosis-report',              // AI 진단 결과 보고서
      '.report-content',                // 보고서 내용
      '.medical-image-section',         // 의료영상 분석
      '.block'                          // 모든 블록
    ]
    
    finalSections.forEach(selector => {
      const elements = resultSection.querySelectorAll(selector)
      elements.forEach(el => {
        el.style.setProperty('display', '', 'important')
        el.style.setProperty('visibility', 'visible', 'important')
        el.style.setProperty('opacity', '1', 'important')
        el.style.setProperty('height', 'auto', 'important')
        el.style.setProperty('max-height', 'none', 'important')
        el.style.setProperty('overflow', 'visible', 'important')
      })
    })
    
    // 모든 텍스트 요소도 표시
    const allTextElements = resultSection.querySelectorAll('p, div, span, h1, h2, h3, h4, h5, h6, li, td, th, .content, .text')
    allTextElements.forEach(el => {
      if (el.style.display === 'none') {
        el.style.display = ''
      }
      if (el.style.visibility === 'hidden') {
        el.style.visibility = 'visible'
      }
    })
    
    // 최종 렌더링 대기
    await nextTick()
    await new Promise(resolve => setTimeout(resolve, 1000))

    // PDF 생성 및 다운로드
    await html2pdf().set(opt).from(resultSection).save()
    
    // 버튼들 원래 상태로 복원
    buttons.forEach((btn, index) => {
      if (buttonStyles[index] !== undefined) {
        btn.style.display = buttonStyles[index]
      } else {
        btn.style.display = ''
      }
    })
    
    // 원래 스크롤 위치로 복원
    window.scrollTo(0, originalScrollY)
    
    console.log('✅ PDF 다운로드 성공:', filename)
  } catch (error) {
    console.error('❌ PDF 다운로드 오류:', error)
    pdfError.value = `PDF 다운로드 실패: ${error.message || '알 수 없는 오류가 발생했습니다.'}`
  } finally {
    pdfLoading.value = false
  }
}

const closeConsultation = () => {
  showConsultation.value = false
}

// 문진 내용과 검진 결과서를 기반으로 종합 AI 분석 생성
const generateComprehensiveAnalysis = async () => {
  generatingAnalysis.value = true
  
  try {
    // sessionStorage에서 모든 데이터 수집
    const consultationData = {
      name: sessionStorage.getItem('userName') || '',
      birthdate: sessionStorage.getItem('userBirthdate') || '',
      age: sessionStorage.getItem('userAge') || '',
      gender: sessionStorage.getItem('userGender') || '',
      phone: sessionStorage.getItem('userPhone') || '',
      address: sessionStorage.getItem('userAddress') || '',
      main_symptom: sessionStorage.getItem('mainSymptom') || '',
      body_area: sessionStorage.getItem('bodyArea') || '',
      body_part: sessionStorage.getItem('bodyPart') || '',
      started_when: sessionStorage.getItem('startedWhen') || '',
      progression: sessionStorage.getItem('progression') || '',
      additional_symptoms: sessionStorage.getItem('additionalSymptoms') || '',
      history: sessionStorage.getItem('history') || '',
      exposure: sessionStorage.getItem('exposure') || '',
      etc: sessionStorage.getItem('etc') || ''
    }

    // 건강검진 데이터
    let healthCheckResults = {}
    const healthCheckDataStr = sessionStorage.getItem('healthCheckData')
    if (healthCheckDataStr) {
      try {
        healthCheckResults = { general: JSON.parse(healthCheckDataStr) }
      } catch (e) {
        console.error("건강검진 데이터 파싱 실패:", e)
      }
    }

    // 의료영상 데이터
    let medicalImageResults = null
    const medicalImageDataStr = sessionStorage.getItem('medicalImageData')
    if (medicalImageDataStr) {
      try {
        medicalImageResults = JSON.parse(medicalImageDataStr)
      } catch (e) {
        console.error("의료영상 데이터 파싱 실패:", e)
      }
    }

    // AI 분석 요청
    const token = sessionStorage.getItem('token')
    const headers = {
      'Content-Type': 'application/json'
    }
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }

    const requestData = {
      ...consultationData,
      health_check_results: healthCheckResults,
      medical_image_data: medicalImageResults
    }

    console.log("🩺 종합 AI 분석 요청:", requestData)

    const response = await axios.post('/chat', requestData, { headers })

    if (response.data && response.data.reply) {
      aiReply.value = response.data.reply
      sessionStorage.setItem('aiReply', response.data.reply)
      
      // 추가 데이터 저장
      if (response.data.cancer) {
        cancerType.value = response.data.cancer
        sessionStorage.setItem('cancerType', response.data.cancer)
      }
      if (response.data.cancer_info) {
        cancerInfo.value = response.data.cancer_info
        sessionStorage.setItem('cancerInfo', JSON.stringify(response.data.cancer_info))
      }
      if (response.data.treatment_list) {
        treatmentList.value = response.data.treatment_list
        sessionStorage.setItem('treatmentList', JSON.stringify(response.data.treatment_list))
      }
      if (response.data.hospital_list) {
        hospitalList.value = response.data.hospital_list
        sessionStorage.setItem('hospitalList', JSON.stringify(response.data.hospital_list))
      }
      if (response.data.diagnosed_disease) {
        diagnosedDisease.value = response.data.diagnosed_disease
        sessionStorage.setItem('diagnosedDisease', response.data.diagnosed_disease)
      }

      // 의료영상 분석 결과 저장
      if (response.data.medical_image_analyses && Array.isArray(response.data.medical_image_analyses) && response.data.medical_image_analyses.length > 0) {
        medicalImageAnalyses.value = response.data.medical_image_analyses
        sessionStorage.setItem('medicalImageAnalyses', JSON.stringify(response.data.medical_image_analyses))
        console.log('✅ 의료영상 AI 분석 결과 저장:', response.data.medical_image_analyses)
        console.log('✅ 의료영상 분석 결과 개수:', response.data.medical_image_analyses.length)
      } else {
        console.log('⚠️ 의료영상 분석 결과 없음 또는 빈 배열:', response.data.medical_image_analyses)
      }

      // AI 응답 파싱
      parseSections(aiReply.value)
      
      console.log("✅ 종합 AI 분석 생성 완료")
    } else {
      throw new Error('AI 분석 결과를 받지 못했습니다.')
    }
  } catch (error) {
    console.error('❌ 종합 AI 분석 생성 실패:', error)
    alert('AI 분석 생성에 실패했습니다. 다시 시도해주세요.')
  } finally {
    generatingAnalysis.value = false
  }
}

// ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
// 건강검진 데이터 상태 판별 함수들
// ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

// 혈압 상태 판별
const getBloodPressureStatus = (bp) => {
  const match = bp.match(/(\d+)\/(\d+)/)
  if (!match) return 'status-normal'

  const systolic = parseInt(match[1])
  const diastolic = parseInt(match[2])

  if (systolic >= 140 || diastolic >= 90) return 'status-warning'
  if (systolic >= 130 || diastolic >= 85) return 'status-caution'
  return 'status-normal'
}

const getBloodPressureStatusText = (bp) => {
  const match = bp.match(/(\d+)\/(\d+)/)
  if (!match) return '확인 필요'

  const systolic = parseInt(match[1])
  const diastolic = parseInt(match[2])

  if (systolic >= 140 || diastolic >= 90) return '⚠️ 고혈압'
  if (systolic >= 130 || diastolic >= 85) return '⚡ 주의'
  return '✅ 정상'
}

// ✅ Direct 함수들 (숫자를 직접 받음)
const getBloodPressureStatusDirect = (systolic, diastolic) => {
  if (!systolic || !diastolic) return 'status-normal'
  if (systolic >= 140 || diastolic >= 90) return 'status-warning'
  if (systolic >= 130 || diastolic >= 85) return 'status-caution'
  return 'status-normal'
}

const getBloodPressureStatusTextDirect = (systolic, diastolic) => {
  if (!systolic || !diastolic) return '확인 필요'
  if (systolic >= 140 || diastolic >= 90) return '⚠️ 고혈압'
  if (systolic >= 130 || diastolic >= 85) return '⚡ 주의'
  return '✅ 정상'
}

// 혈당 상태 판별
const getBloodSugarStatus = (bs) => {
  const value = parseInt(bs.match(/(\d+)/)?.[1])
  if (!value) return 'status-normal'

  if (value >= 126) return 'status-warning'
  if (value >= 100) return 'status-caution'
  return 'status-normal'
}

const getBloodSugarStatusText = (bs) => {
  const value = parseInt(bs.match(/(\d+)/)?.[1])
  if (!value) return '확인 필요'

  if (value >= 126) return '⚠️ 당뇨 의심'
  if (value >= 100) return '⚡ 주의'
  return '✅ 정상'
}

const getBloodSugarStatusDirect = (value) => {
  if (!value) return 'status-normal'
  if (value >= 126) return 'status-warning'
  if (value >= 100) return 'status-caution'
  return 'status-normal'
}

const getBloodSugarStatusTextDirect = (value) => {
  if (!value) return '확인 필요'
  if (value >= 126) return '⚠️ 당뇨 의심'
  if (value >= 100) return '⚡ 주의'
  return '✅ 정상'
}

// 콜레스테롤 상태 판별
const getCholesterolStatus = (chol) => {
  const value = parseInt(chol.match(/(\d+)/)?.[1])
  if (!value) return 'status-normal'

  if (value >= 240) return 'status-warning'
  if (value >= 200) return 'status-caution'
  return 'status-normal'
}

const getCholesterolStatusText = (chol) => {
  const value = parseInt(chol.match(/(\d+)/)?.[1])
  if (!value) return '확인 필요'

  if (value >= 240) return '⚠️ 위험'
  if (value >= 200) return '⚡ 주의'
  return '✅ 정상'
}

const getCholesterolStatusDirect = (value) => {
  if (!value) return 'status-normal'
  if (value >= 240) return 'status-warning'
  if (value >= 200) return 'status-caution'
  return 'status-normal'
}

const getCholesterolStatusTextDirect = (value) => {
  if (!value) return '확인 필요'
  if (value >= 240) return '⚠️ 위험'
  if (value >= 200) return '⚡ 주의'
  return '✅ 정상'
}

// BMI 상태 판별
const getBMIStatus = (bmi) => {
  const value = parseFloat(bmi)
  if (!value) return 'status-normal'

  if (value >= 30 || value < 18.5) return 'status-warning'
  if (value >= 25 || value < 20) return 'status-caution'
  return 'status-normal'
}

const getBMIStatusText = (bmi) => {
  const value = parseFloat(bmi)
  if (!value) return '확인 필요'

  if (value >= 30) return '⚠️ 비만'
  if (value >= 25) return '⚡ 과체중'
  if (value < 18.5) return '⚠️ 저체중'
  if (value < 20) return '⚡ 주의'
  return '✅ 정상'
}

const getBMIStatusDirect = (value) => {
  if (!value) return 'status-normal'
  if (value >= 30 || value < 18.5) return 'status-warning'
  if (value >= 25 || value < 20) return 'status-caution'
  return 'status-normal'
}

const getBMIStatusTextDirect = (value) => {
  if (!value) return '확인 필요'
  if (value >= 30) return '⚠️ 비만'
  if (value >= 25) return '⚡ 과체중'
  if (value < 18.5) return '⚠️ 저체중'
  if (value < 20) return '⚡ 주의'
  return '✅ 정상'
}

// PDF 스타일 판정 메서드들
const getBMIJudgment = (value) => {
  if (!value) return ''
  if (value >= 25) return '비만'
  if (value < 18.5) return '저체중'
  return '정상'
}

const getBMIStatusClass = (value) => {
  if (!value) return ''
  if (value >= 25 || value < 18.5) return 'status-warning'
  return ''
}

const getBloodPressureJudgment = (systolic, diastolic) => {
  if (!systolic || !diastolic) return ''
  if (systolic >= 140 || diastolic >= 90) return '고혈압 의심'
  if (systolic >= 130 || diastolic >= 85) return '주의'
  return '정상'
}

const getBloodPressureClass = (systolic, diastolic) => {
  if (!systolic || !diastolic) return ''
  if (systolic >= 140 || diastolic >= 90) return 'status-danger'
  if (systolic >= 130 || diastolic >= 85) return 'status-warning'
  return ''
}

const getBloodSugarJudgment = (value) => {
  if (!value) return ''
  if (value >= 126) return '당뇨병 의심'
  if (value >= 100) return '주의'
  return '정상'
}

const getBloodSugarClass = (value) => {
  if (!value) return ''
  if (value >= 126) return 'status-danger'
  if (value >= 100) return 'status-attention'
  return ''
}

// 암검진 판정 클래스
const getCancerJudgmentClass = (judgment) => {
  if (!judgment) return ''
  const j = judgment.toLowerCase()
  if (j.includes('정상') || j.includes('이상무') || j.includes('소견무')) return ''
  if (j.includes('의심') || j.includes('양성') || j.includes('추가검사') || j.includes('재검')) return 'status-danger'
  if (j.includes('주의') || j.includes('경과관찰')) return 'status-warning'
  return 'status-attention'
}

// 분변잠혈검사 클래스
const getFecalBloodClass = (result) => {
  if (!result) return ''
  if (result.includes('음성')) return ''
  if (result.includes('양성')) return 'status-danger'
  return ''
}

// 심뇌혈관질환 위험등급 클래스
const getRiskGradeClass = (grade) => {
  if (!grade) return ''
  const g = grade.toLowerCase()
  if (g.includes('저위험') || g.includes('낮음')) return ''
  if (g.includes('고위험') || g.includes('높음')) return 'status-danger'
  if (g.includes('중등도') || g.includes('보통')) return 'status-warning'
  return ''
}

const filteredTreatmentList = computed(() => {
  const filtered = treatmentList.value.filter(item => {
    return item.method && !item.method.includes('---') && item.method.trim() !== '';
  });
  console.log("🔍 [filteredTreatmentList] computed 실행됨:");
  console.log("   - 원본 treatmentList 개수:", treatmentList.value.length);
  console.log("   - 필터링 후 개수:", filtered.length);
  console.log("   - 필터링된 데이터:", filtered);
  return filtered;
});

// ✅ 지도 + 치료 방법 비교 1행 준비되면 자동으로 해당 병원을 지도에 표시
const tryAutoCenterToFirstTreatmentHospital = () => {
  try {
    if (
      autoCenterToFirstTreatmentHospitalDone.value ||
      !mapInstance.value ||
      !window.kakao ||
      !cancerType.value ||
      filteredTreatmentList.value.length === 0
    ) {
      return
    }

    const firstTreatment = filteredTreatmentList.value[0]
    const hospitalName = firstTreatment?.hospital
    if (hospitalName && hospitalName.trim()) {
      console.log("🗺️ [AUTO] 치료 방법 비교 1행 병원을 지도에 기본 표시:", hospitalName)
      autoCenterToFirstTreatmentHospitalDone.value = true
      searchAndShowHospital(hospitalName, hospitalName)
    } else {
      console.log("ℹ️ [AUTO] 치료 방법 비교 1행에 병원명이 없어 자동 지도 표시를 건너뜁니다.")
    }
  } catch (e) {
    console.error("⚠️ [AUTO] 기본 병원 지도 표시 중 오류:", e)
  }
}


// 의료영상 이미지 URL 가져오기
// base64 이미지는 sessionStorage 용량 제한으로 저장하지 않으므로,
// 이미지 미리보기는 서버에서 제공하는 URL을 사용하거나 표시하지 않음
const getImageUrl = (filename) => {
  try {
    const medicalImageFilesStr = sessionStorage.getItem('medicalImageFiles')
    if (medicalImageFilesStr) {
      const files = JSON.parse(medicalImageFilesStr)
      const file = files.find(f => f.filename === filename)
      // base64 이미지는 저장하지 않으므로 null 반환
      // 필요시 서버 API에서 이미지를 가져올 수 있음
      // if (file && file.base64_image) {
      //   return `data:${file.mime_type || 'image/jpeg'};base64,${file.base64_image}`
      // }
      return null
    }
  } catch (e) {
    console.error('의료영상 파일 데이터 파싱 실패:', e)
  }
  return null
}

// 차트 데이터가 있는지 확인
const hasMedicalImageChartData = computed(() => {
  if (!medicalImageAnalyses.value || !Array.isArray(medicalImageAnalyses.value)) {
    return false
  }
  // 촬영날짜가 있는 의료영상이 2개 이상 있어야 차트 표시
  const imagesWithDate = medicalImageAnalyses.value.filter(img => img.shooting_date && img.shooting_date.trim() !== '')
  return imagesWithDate.length >= 2
})

// 차트 생성 함수
const createMedicalImageChart = () => {
  if (!medicalImageChartCanvas.value || !hasMedicalImageChartData.value) {
    return
  }

  // 기존 차트가 있으면 제거
  if (medicalImageChart) {
    medicalImageChart.destroy()
    medicalImageChart = null
  }

  // 촬영날짜가 있는 의료영상만 필터링
  const imagesWithDate = medicalImageAnalyses.value
    .filter(img => img.shooting_date && img.shooting_date.trim() !== '')
    .map(img => ({
      ...img,
      date: new Date(img.shooting_date)
    }))
    .sort((a, b) => a.date - b.date)  // 날짜순 정렬

  if (imagesWithDate.length < 2) {
    return
  }

  // 날짜 라벨 생성
  const labels = imagesWithDate.map(img => {
    const date = new Date(img.shooting_date)
    return date.toLocaleDateString('ko-KR', { year: 'numeric', month: 'short', day: 'numeric' })
  })

  // 이상 소견 점수 계산 (간단한 휴리스틱)
  // 실제로는 AI 분석 결과의 이상 소견을 기반으로 점수를 계산해야 함
  const abnormalityScores = imagesWithDate.map(img => {
    let score = 0
    const analysis = img.analysis || {}
    
    // 이상 소견이 있으면 점수 증가
    if (analysis.organ_status?.abnormalities && 
        analysis.organ_status.abnormalities !== '특이사항 없음' &&
        analysis.organ_status.abnormalities !== '해당없음') {
      score += 30
    }
    
    // 특이 소견이 있으면 점수 증가
    if (analysis.special_findings && 
        analysis.special_findings !== '특이사항 없음' &&
        analysis.special_findings !== '해당없음') {
      score += 20
    }
    
    // 권고사항이 있으면 점수 증가
    if (analysis.clinical_recommendations && 
        analysis.clinical_recommendations !== '특이사항 없음' &&
        analysis.clinical_recommendations !== '해당없음') {
      score += 10
    }
    
    return score
  })

  // 차트 생성
  const ctx = medicalImageChartCanvas.value.getContext('2d')
  medicalImageChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [{
        label: '이상 소견 점수',
        data: abnormalityScores,
        borderColor: 'rgb(126, 34, 206)',
        backgroundColor: 'rgba(126, 34, 206, 0.1)',
        borderWidth: 3,
        fill: true,
        tension: 0.4,
        pointRadius: 6,
        pointHoverRadius: 8,
        pointBackgroundColor: 'rgb(126, 34, 206)',
        pointBorderColor: '#fff',
        pointBorderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          display: true,
          position: 'top',
          labels: {
            font: {
              size: 14,
              weight: 'bold'
            },
            color: '#2C1810'
          }
        },
        tooltip: {
          backgroundColor: 'rgba(0, 0, 0, 0.8)',
          titleFont: {
            size: 14,
            weight: 'bold'
          },
          bodyFont: {
            size: 13
          },
          padding: 12,
          callbacks: {
            label: function(context) {
              const index = context.dataIndex
              const img = imagesWithDate[index]
              return [
                `점수: ${context.parsed.y}`,
                `파일: ${img.filename}`,
                img.analysis?.organ_status?.abnormalities ? `이상 소견: ${img.analysis.organ_status.abnormalities.substring(0, 50)}...` : ''
              ].filter(Boolean)
            }
          }
        }
      },
      scales: {
        y: {
          beginAtZero: true,
          max: 100,
          ticks: {
            font: {
              size: 12
            },
            color: '#2C1810'
          },
          grid: {
            color: 'rgba(212, 175, 55, 0.2)'
          },
          title: {
            display: true,
            text: '이상 소견 점수',
            font: {
              size: 14,
              weight: 'bold'
            },
            color: '#2C1810'
          }
        },
        x: {
          ticks: {
            font: {
              size: 12
            },
            color: '#2C1810',
            maxRotation: 45,
            minRotation: 45
          },
          grid: {
            color: 'rgba(212, 175, 55, 0.2)'
          },
          title: {
            display: true,
            text: '촬영 날짜',
            font: {
              size: 14,
              weight: 'bold'
            },
            color: '#2C1810'
          }
        }
      }
    }
  })
}

// ✅ submitForm 리팩토링에 따라 각각 꺼내기
const route = useRoute()
const router = useRouter()

onMounted(async () => {
  console.log("🚀 ResultPage onMounted 시작");
  
  // 결제 완료 후 문진 제출 처리
  if (route.query.payment_success === 'true') {
    const paymentId = route.query.payment_id
    const orderId = route.query.order_id
    const pgProvider = route.query.pg_provider || 'inicis'
    const resultCode = route.query.resultCode || '0000'
    
    // 환경 구분 로그
    const isLocalhost = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' || window.location.port === '5173'
    console.log('✅ 결제 완료 확인, 문진 제출 시작...', { 
      paymentId, 
      orderId, 
      pgProvider, 
      resultCode,
      environment: isLocalhost ? 'localhost' : 'production',
      hostname: window.location.hostname,
      port: window.location.port
    })
    
    // 로딩 상태 시작
    processingPayment.value = true
    
    // URL 파라미터 제거 (히스토리 정리)
    window.history.replaceState({}, '', '/result')
    
    try {
      // 결제 승인 요청 (타임아웃 및 재시도 로직 추가)
      let approveResponse = null
      const MAX_RETRIES = 3
      let retryCount = 0
      let lastError = null
      
      while (retryCount < MAX_RETRIES) {
        try {
          approveResponse = await axios.post('/api/payment/approve', {
            payment_id: paymentId,
            order_id: orderId,
            pg_provider: pgProvider,
            pg_tid: orderId,
            payment_data: {
              resultCode: resultCode,
              resultMsg: '성공'
            }
          }, {
            timeout: 30000 // 30초 타임아웃
          })
          break // 성공 시 루프 종료
        } catch (error) {
          lastError = error
          const status = error.response?.status
          const isRetryable = status === 502 || status === 503 || status === 504 || 
                             error.code === 'ECONNABORTED' || error.code === 'ERR_NETWORK'
          
          if (isRetryable && retryCount < MAX_RETRIES - 1) {
            retryCount++
            const delay = retryCount * 1000 // 1초, 2초, 3초 대기
            console.warn(`⚠️ 결제 승인 실패 (${status || error.code}). ${delay/1000}초 후 재시도... (${retryCount}/${MAX_RETRIES})`)
            await new Promise(resolve => setTimeout(resolve, delay))
            continue
          } else {
            throw error // 재시도 불가능하거나 최대 횟수 초과 시 에러 throw
          }
        }
      }
      
      if (!approveResponse || !approveResponse.data) {
        throw lastError || new Error('결제 승인 응답이 없습니다.')
      }
      
      console.log('✅ 결제 승인 응답:', approveResponse.data)
      
      console.log('✅ 결제 승인 응답:', approveResponse.data)
      
      if (approveResponse.data.success) {
        console.log('✅ 결제 승인 완료, 문진 제출 시작...', {
          payment_id: approveResponse.data.payment?.id,
          payment_type: approveResponse.data.payment?.payment_type,
          updated_at: approveResponse.data.payment?.updated_at,
          environment: approveResponse.data.payment?.environment
        })
        
        // 결제 완료 후 문진 제출 (sessionStorage에 저장된 문진 데이터 사용)
        const pendingFormData = sessionStorage.getItem('pendingFormData')
        const pendingBodyArea = sessionStorage.getItem('pendingBodyArea')
        const pendingBodyPart = sessionStorage.getItem('pendingBodyPart')
        const pendingHealthCheckData = sessionStorage.getItem('pendingHealthCheckData')
        const pendingHealthCheckFiles = sessionStorage.getItem('pendingHealthCheckFiles')
        const pendingMedicalImageFiles = sessionStorage.getItem('pendingMedicalImageFiles')
        const pendingMedicalImageData = sessionStorage.getItem('pendingMedicalImageData')
        
        console.log('📋 sessionStorage 확인:', {
          pendingFormData: !!pendingFormData,
          pendingBodyArea: !!pendingBodyArea,
          pendingBodyPart: !!pendingBodyPart,
          pendingHealthCheckData: !!pendingHealthCheckData,
          pendingHealthCheckFiles: !!pendingHealthCheckFiles,
          pendingMedicalImageFiles: !!pendingMedicalImageFiles,
          pendingMedicalImageData: !!pendingMedicalImageData
        })
        
        if (pendingFormData) {
          try {
            // 문진 데이터 복원
            const formData = JSON.parse(pendingFormData)
            formData.body_area = pendingBodyArea || ''
            formData.body_part = pendingBodyPart || ''
            
            // 건강검진 데이터 추가
            if (pendingHealthCheckData) {
              formData.health_check_data = JSON.parse(pendingHealthCheckData)
            }
            
            // 의료영상 데이터 추가
            if (pendingMedicalImageData) {
              formData.medical_image_data = JSON.parse(pendingMedicalImageData)
            }
            
            // 건강검진 파일이 있으면 FormData로 전송, 없으면 JSON으로 전송
            const token = sessionStorage.getItem('token')
            const headers = token ? { Authorization: `Bearer ${token}` } : {}
            
            let chatResponse
            const healthCheckFiles = pendingHealthCheckFiles ? JSON.parse(pendingHealthCheckFiles) : {}
            const hasHealthCheckFiles = Object.keys(healthCheckFiles).some(key => healthCheckFiles[key] && healthCheckFiles[key].length > 0)
            
            if (hasHealthCheckFiles) {
              // FormData로 전송 (건강검진 파일 포함)
              const healthCheckFormData = new FormData()
              
              // 건강검진 파일 추가
              for (const [examType, files] of Object.entries(healthCheckFiles)) {
                if (files && files.length > 0) {
                  for (const fileMeta of files) {
                    // 파일 객체가 있으면 추가 (없으면 메타데이터만)
                    if (fileMeta.file) {
                      healthCheckFormData.append('health_check_files', fileMeta.file)
                      healthCheckFormData.append('health_check_exam_types', examType)
                    } else {
                      // 파일이 이미 서버에 업로드되어 있으면 메타데이터만 전달
                      healthCheckFormData.append('health_check_files_meta', JSON.stringify(fileMeta))
                      healthCheckFormData.append('health_check_exam_types', examType)
                    }
                  }
                }
              }
              
              // 문진 데이터 추가
              for (const [key, value] of Object.entries(formData)) {
                if (value !== null && value !== undefined) {
                  if (typeof value === 'object' && !(value instanceof File)) {
                    healthCheckFormData.append(key, JSON.stringify(value))
                  } else {
                    healthCheckFormData.append(key, value)
                  }
                }
              }
              
              console.log("📤 건강검진 파일 포함하여 FormData로 AI 진단 요청")
              console.log("📤 전송할 데이터:", {
                main_symptom: formData.main_symptom,
                body_area: formData.body_area,
                body_part: formData.body_part,
                hasHealthCheckFiles: hasHealthCheckFiles,
                hasMedicalImageData: !!formData.medical_image_data
              })
              
              chatResponse = await axios.post("/chat", healthCheckFormData, {
                headers: {
                  ...headers,
                  'Content-Type': 'multipart/form-data'
                },
<<<<<<< HEAD
                timeout: 900000 // 15분 타임아웃 (여러 파일 처리에 충분한 시간 확보)
=======
                timeout: 120000 // 2분 타임아웃 (AI 응답 생성에 시간이 걸릴 수 있음)
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
              })
              
              console.log("📥 AI 진단 응답 수신 (FormData):", {
                hasData: !!chatResponse.data,
                hasReply: !!chatResponse.data?.reply,
                replyLength: chatResponse.data?.reply?.length || 0,
                status: chatResponse.status
              })
            } else {
              // JSON으로 전송
              console.log("📤 JSON 데이터로 AI 진단 요청")
              console.log("📤 전송할 데이터:", {
                main_symptom: formData.main_symptom,
                body_area: formData.body_area,
                body_part: formData.body_part,
                hasHealthCheckData: !!formData.health_check_data,
                hasMedicalImageData: !!formData.medical_image_data
              })
              
              chatResponse = await axios.post("/chat", formData, { 
                headers,
<<<<<<< HEAD
                timeout: 900000 // 15분 타임아웃 (여러 파일 처리에 충분한 시간 확보)
=======
                timeout: 120000 // 2분 타임아웃 (AI 응답 생성에 시간이 걸릴 수 있음)
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
              })
              
              console.log("📥 AI 진단 응답 수신:", {
                hasData: !!chatResponse.data,
                hasReply: !!chatResponse.data?.reply,
                replyLength: chatResponse.data?.reply?.length || 0,
                status: chatResponse.status
              })
            }
            
            // AI 응답 결과 저장
            sessionStorage.setItem('aiReply', chatResponse.data.reply)
            sessionStorage.setItem('cancerType', chatResponse.data.cancer || '')
            sessionStorage.setItem('cancerInfo', JSON.stringify(chatResponse.data.cancer_info || []))
            sessionStorage.setItem('isFallback', (chatResponse.data.fallback || false).toString())
            sessionStorage.setItem('treatmentList', JSON.stringify(chatResponse.data.treatment_list || []))
            sessionStorage.setItem('hospitalList', JSON.stringify(chatResponse.data.hospital_list || []))
            sessionStorage.setItem('diagnosedDisease', chatResponse.data.diagnosed_disease || '')
            
            if (chatResponse.data.liver_treatment_info) {
              sessionStorage.setItem('liverTreatmentInfo', JSON.stringify(chatResponse.data.liver_treatment_info))
            }
            
            // 건강검진 데이터 저장
            if (pendingHealthCheckData) {
              sessionStorage.setItem('healthCheckData', pendingHealthCheckData)
            }
            if (chatResponse.data.health_check_ai_analysis) {
              sessionStorage.setItem('healthCheckAiAnalysis', JSON.stringify(chatResponse.data.health_check_ai_analysis))
            }
            if (chatResponse.data.health_check_results) {
              sessionStorage.setItem('healthCheckResults', JSON.stringify(chatResponse.data.health_check_results))
            }
            
            // 의료영상 데이터 저장
            if (pendingMedicalImageData) {
              sessionStorage.setItem('medicalImageData', pendingMedicalImageData)
            }
            if (pendingMedicalImageFiles) {
              sessionStorage.setItem('medicalImageFiles', pendingMedicalImageFiles)
            }
            
            // 문진 데이터 저장
            sessionStorage.setItem('mainSymptom', formData.main_symptom)
            sessionStorage.setItem('bodyArea', pendingBodyArea || '')
            sessionStorage.setItem('bodyPart', pendingBodyPart || '')
            sessionStorage.setItem('userName', formData.name)
            sessionStorage.setItem('userBirthdate', formData.birthdate)
            sessionStorage.setItem('userAge', formData.age?.toString() || '')
            sessionStorage.setItem('userGender', formData.gender)
            sessionStorage.setItem('userPhone', formData.phone || '')
            sessionStorage.setItem('userAddress', formData.address || '')
            sessionStorage.setItem('startedWhen', formData.started_when || '')
            sessionStorage.setItem('progression', formData.progression || '')
            sessionStorage.setItem('additionalSymptoms', formData.additional_symptoms || '')
            sessionStorage.setItem('history', formData.history || '')
            sessionStorage.setItem('exposure', formData.exposure || '')
            sessionStorage.setItem('etc', formData.etc || '')
            
            // 저장된 문진 데이터 정리
            sessionStorage.removeItem('pendingFormData')
            sessionStorage.removeItem('pendingBodyArea')
            sessionStorage.removeItem('pendingBodyPart')
            sessionStorage.removeItem('pendingHealthCheckData')
            sessionStorage.removeItem('pendingHealthCheckFiles')
            sessionStorage.removeItem('pendingMedicalImageFiles')
            sessionStorage.removeItem('pendingMedicalImageData')
            
            // AI 응답이 있는지 확인
            if (!chatResponse || !chatResponse.data) {
              console.error('❌ chatResponse가 없습니다:', chatResponse)
              throw new Error('서버 응답을 받지 못했습니다.')
            }
            
            if (!chatResponse.data.reply || chatResponse.data.reply.trim() === '') {
              console.error('❌ AI 응답이 없거나 비어있습니다:', {
                hasReply: !!chatResponse.data.reply,
                replyType: typeof chatResponse.data.reply,
                replyLength: chatResponse.data.reply?.length || 0,
                chatResponseData: chatResponse.data
              })
              throw new Error('AI 분석 결과를 받지 못했습니다. 서버 응답이 비어있습니다.')
            }
            
            console.log('✅ AI 응답 수신 완료:', {
              replyLength: chatResponse.data.reply.length,
              replyPreview: chatResponse.data.reply.substring(0, 200),
              hasCancer: !!chatResponse.data.cancer,
              hasTreatmentList: !!chatResponse.data.treatment_list,
              hasHospitalList: !!chatResponse.data.hospital_list,
              isFallback: chatResponse.data.fallback || false
            })
            
            console.log('✅ 문진 제출 완료, 결과 표시')
            
            // 데이터 직접 업데이트하여 결과 표시 (페이지 새로고침 없이)
            // AI 응답이 반드시 있어야 함
            aiReply.value = chatResponse.data.reply || ''
            
            if (!aiReply.value) {
              console.error('❌ aiReply.value가 비어있습니다!')
              throw new Error('AI 응답이 비어있습니다.')
            }
            
            cancerType.value = chatResponse.data.cancer || ''
            isFallback.value = chatResponse.data.fallback || false
            
            const info = chatResponse.data.cancer_info || []
            cancerInfo.value = info
            
            treatmentList.value = chatResponse.data.treatment_list || []
            hospitalList.value = chatResponse.data.hospital_list || []
            diagnosedDisease.value = chatResponse.data.diagnosed_disease || ''
            
            if (chatResponse.data.liver_treatment_info) {
              sessionStorage.setItem('liverTreatmentInfo', JSON.stringify(chatResponse.data.liver_treatment_info))
            }
            
            // 건강검진 데이터 업데이트
            if (pendingHealthCheckData) {
              try {
                healthCheckData.value = JSON.parse(pendingHealthCheckData)
              } catch (e) {
                console.error('건강검진 데이터 파싱 실패:', e)
              }
            }
            if (chatResponse.data.health_check_ai_analysis) {
              healthCheckAiAnalysis.value = chatResponse.data.health_check_ai_analysis
            }
            if (chatResponse.data.health_check_results) {
              healthCheckResults.value = chatResponse.data.health_check_results
            }
            
            // 의료영상 데이터 업데이트
            if (pendingMedicalImageData) {
              try {
                medicalImageData.value = JSON.parse(pendingMedicalImageData)
              } catch (e) {
                console.error('의료영상 데이터 파싱 실패:', e)
              }
            }
            if (pendingMedicalImageFiles) {
              try {
                const files = JSON.parse(pendingMedicalImageFiles)
                medicalImageFiles.value = files
              } catch (e) {
                console.error('의료영상 파일 파싱 실패:', e)
              }
            }
            
            // AI 응답 파싱 (기존 로직)
            parseSections(chatResponse.data.reply)
            
            // 데이터 확인 플래그 업데이트
            hasConsultationData.value = !!(formData.main_symptom || pendingBodyArea || pendingBodyPart)
            hasHealthCheckData.value = !!(pendingHealthCheckData || chatResponse.data.health_check_data || chatResponse.data.health_check_results)
            hasMedicalImageData.value = !!(pendingMedicalImageData || pendingMedicalImageFiles)
            
            // AI 응답이 있는지 최종 확인
            console.log('✅ AI 응답 최종 확인:', {
              aiReply: !!aiReply.value,
              aiReplyLength: aiReply.value?.length || 0,
              aiReplyPreview: aiReply.value?.substring(0, 100) || '없음'
            })
            
            // AI 응답이 없으면 오류 처리
            if (!aiReply.value || !chatResponse.data.reply) {
              console.error('❌ AI 응답이 없습니다:', {
                aiReplyValue: !!aiReply.value,
                chatResponseReply: !!chatResponse.data.reply,
                chatResponseData: chatResponse.data
              })
              alert('AI 분석 결과를 받지 못했습니다. 다시 시도해주세요.')
              processingPayment.value = false
              return
            }
            
            console.log('✅ 결제 완료 후 문진 제출 완료, 데이터 확인 플래그 업데이트:', {
              hasConsultationData: hasConsultationData.value,
              hasHealthCheckData: hasHealthCheckData.value,
              hasMedicalImageData: hasMedicalImageData.value,
              aiReply: !!aiReply.value,
              aiReplyLength: aiReply.value.length
            })
            
            // 모든 데이터가 제대로 설정되었는지 최종 확인
            // AI 응답이 반드시 있어야 함
            if (!aiReply.value || aiReply.value.trim() === '') {
              console.error('❌ 최종 확인: AI 응답이 없거나 비어있습니다!')
              alert('AI 분석 결과를 받지 못했습니다. 다시 시도해주세요.')
              processingPayment.value = false
              return
            }
            
            // AI 응답이 있으면 반드시 결과 표시
            console.log('✅ 모든 데이터 준비 완료, 로딩 상태 종료 후 결과 표시')
            console.log('✅ AI 응답 최종 확인:', {
              aiReplyLength: aiReply.value.length,
              aiReplyPreview: aiReply.value.substring(0, 300),
              hasConsultationData: hasConsultationData.value,
              hasHealthCheckData: hasHealthCheckData.value,
              hasMedicalImageData: hasMedicalImageData.value
            })
            
            // 로딩 상태 종료 (결과 표시)
            // nextTick을 사용하여 DOM 업데이트 보장
            await nextTick()
            processingPayment.value = false
            
            // 추가 확인: aiReply.value가 여전히 있는지 확인
            await nextTick()
            if (!aiReply.value || aiReply.value.trim() === '') {
              console.error('❌ nextTick 후 AI 응답이 사라졌습니다!')
              // sessionStorage에서 다시 로드
              const savedReply = sessionStorage.getItem('aiReply')
              if (savedReply) {
                aiReply.value = savedReply
                console.log('✅ sessionStorage에서 AI 응답 복구 완료')
              } else {
                console.error('❌ sessionStorage에도 AI 응답이 없습니다!')
              }
            }
            
            // 결제 완료 후 문진 제출이 완료되었으므로, 나머지 데이터 로드 로직은 건너뛰고 return
            console.log('✅ 결제 완료 후 문진 제출 완료, 결과 표시 완료')
            return
          } catch (submitError) {
            console.error('❌ 문진 제출 실패:', submitError)
            console.error('❌ 오류 상세:', {
              message: submitError.message,
              response: submitError.response?.data,
              status: submitError.response?.status
            })
            
<<<<<<< HEAD
            // 오류 메시지 생성 (boolean 값 처리)
            let errorMessage = '문진 제출 중 오류가 발생했습니다.'
            
            if (submitError.response?.data?.error) {
              const errorData = submitError.response.data.error
              if (typeof errorData === 'string') {
                errorMessage = errorData
              } else if (typeof errorData === 'object') {
                errorMessage = JSON.stringify(errorData)
              }
            } else if (submitError.response?.data?.message) {
              const messageData = submitError.response.data.message
              if (typeof messageData === 'string') {
                errorMessage = messageData
              } else if (typeof messageData === 'object') {
                errorMessage = JSON.stringify(messageData)
              }
            } else if (submitError.message) {
              errorMessage = submitError.message
            }
            
            console.error('❌ 문진 제출 오류 메시지:', errorMessage)
=======
            // 오류 메시지 생성
            const errorMessage = submitError.response?.data?.error || 
                                submitError.response?.data?.message || 
                                submitError.message || 
                                '문진 제출 중 오류가 발생했습니다.'
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
            
            alert(`문진 제출 중 오류가 발생했습니다:\n${errorMessage}\n\n다시 시도해주세요.`)
            
            // 로딩 상태 종료
            processingPayment.value = false
            
            // 오류 발생 시 문진 페이지로 리다이렉트
            router.push('/form')
            return
          }
        } else {
          console.warn('⚠️ 결제 완료했지만 문진 데이터가 없습니다.')
          console.warn('⚠️ sessionStorage에 pendingFormData가 없습니다. FormPage에서 결제 전에 데이터를 저장했는지 확인하세요.')
          alert('문진 데이터가 없습니다. 다시 문진을 작성해주세요.')
          // 로딩 상태 종료
          processingPayment.value = false
          // 문진 페이지로 리다이렉트
          router.push('/form')
          return
        }
      } else {
        console.error('❌ 결제 승인 실패:', approveResponse.data.error)
        alert('결제 승인 중 오류가 발생했습니다.')
        // 로딩 상태 종료
        processingPayment.value = false
      }
    } catch (error) {
      console.error('❌ 결제 처리 오류:', error)
      alert('결제 처리 중 오류가 발생했습니다.')
      // 로딩 상태 종료
      processingPayment.value = false
    }
    
    // 결제 완료 후 문진 제출이 완료되면 return되어 여기 도달하지 않음
    // 따라서 결제 완료 처리 중이 아닐 때만 아래 로직 실행
  }
  
  // URL 쿼리 파라미터로 상담 모달 열기
  if (route.query.openConsultation === 'true') {
    showConsultation.value = true
    // 쿼리 파라미터 제거 (히스토리 정리)
    window.history.replaceState({}, '', '/result')
  }
  
<<<<<<< HEAD
  // 문진 제출 오류 처리 (PaymentCallback에서 전달)
  if (route.query.submit_error) {
    const errorMsg = decodeURIComponent(route.query.submit_error)
    console.error('❌ 문진 제출 오류 (PaymentCallback에서 전달):', errorMsg)
    alert(`문진 제출 중 오류가 발생했습니다:\n${errorMsg}\n\n다시 시도해주세요.`)
    // 쿼리 파라미터 제거 (히스토리 정리)
    window.history.replaceState({}, '', '/result')
    // 문진 페이지로 리다이렉트
    router.push('/form')
  }
  
=======
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
  // 결제 완료 처리 중이 아닐 때만 sessionStorage에서 데이터 로드
  // (결제 완료 후 문진 제출이 완료되면 이미 aiReply.value가 설정되어 있음)
  if (!processingPayment.value && !aiReply.value) {
    aiReply.value = sessionStorage.getItem('aiReply') || ''
  } else if (processingPayment.value) {
    // 결제 처리 중이면 sessionStorage에서 로드하지 않음 (문진 제출 완료 후 설정됨)
    console.log('⏳ 결제 처리 중, sessionStorage에서 데이터 로드 건너뜀')
  } else {
    // 이미 aiReply.value가 설정되어 있으면 sessionStorage에서 로드하지 않음
    console.log('✅ 이미 AI 응답이 설정되어 있음:', aiReply.value?.substring(0, 100))
  }
  cancerType.value = sessionStorage.getItem('cancerType') || ''
  isFallback.value = sessionStorage.getItem('isFallback') === 'true'
  
  console.log("📊 sessionStorage에서 가져온 데이터:");
  console.log("- aiReply:", aiReply.value ? `있음 (${aiReply.value.length}자)` : "없음");
  console.log("- aiReply 내용 (처음 200자):", aiReply.value ? aiReply.value.substring(0, 200) : "없음");
  console.log("- cancerType:", cancerType.value);
  console.log("- isFallback:", isFallback.value);
  
  // 의료영상 분석 결과 로드
  const medicalImageAnalysesStr = sessionStorage.getItem('medicalImageAnalyses')
  if (medicalImageAnalysesStr) {
    try {
      medicalImageAnalyses.value = JSON.parse(medicalImageAnalysesStr)
      console.log('✅ 의료영상 분석 결과 로드:', medicalImageAnalyses.value)
      console.log('✅ 의료영상 분석 결과 개수:', medicalImageAnalyses.value?.length || 0)
    } catch (e) {
      console.error('의료영상 분석 결과 파싱 실패:', e)
    }
  } else {
    console.log('⚠️ sessionStorage에 medicalImageAnalyses 없음')
  }
  
  const info = sessionStorage.getItem('cancerInfo')
  try {
    cancerInfo.value = info ? JSON.parse(info) : null
  } catch (e) {
    cancerInfo.value = null
  }

  // ✅ 건강검진 데이터 불러오기
  const healthCheckDataStr = sessionStorage.getItem('healthCheckData')
  console.log("🔍 sessionStorage 'healthCheckData' 원본:", healthCheckDataStr)
  console.log("🔍 sessionStorage 모든 키:", Object.keys(sessionStorage))

  if (healthCheckDataStr) {
    try {
      healthCheckData.value = JSON.parse(healthCheckDataStr)
      console.log("🏥 건강검진 데이터 로드됨:", healthCheckData.value)
    } catch (e) {
      console.error("❌ 건강검진 데이터 파싱 실패:", e)
      healthCheckData.value = null
    }
  } else {
    console.warn("⚠️ sessionStorage에 'healthCheckData'가 없습니다!")
    console.log("📋 현재 sessionStorage 전체 내용:")
    for (let i = 0; i < sessionStorage.length; i++) {
      const key = sessionStorage.key(i)
      console.log(`  - ${key}: ${sessionStorage.getItem(key)?.substring(0, 100)}...`)
    }
  }

  // ✅ 건강검진 AI 분석 불러오기
  const healthCheckAiAnalysisStr = sessionStorage.getItem('healthCheckAiAnalysis')
  if (healthCheckAiAnalysisStr) {
    try {
      healthCheckAiAnalysis.value = JSON.parse(healthCheckAiAnalysisStr)
      console.log("🏥 AI 닥터 분석 로드됨:", healthCheckAiAnalysis.value)
    } catch (e) {
      console.error("❌ AI 분석 파싱 실패:", e)
      healthCheckAiAnalysis.value = null
    }
  }

  // ✅ 5대 암검진 결과서 데이터 불러오기
  const healthCheckResultsStr = sessionStorage.getItem('healthCheckResults')
  console.log("🔍 sessionStorage 'healthCheckResults' 원본:", healthCheckResultsStr)
  if (healthCheckResultsStr) {
    try {
      const results = JSON.parse(healthCheckResultsStr)
      healthCheckResults.value = {
        general: results.general || null,
        stomach: results.stomach || null,
        liver: results.liver || null,
        colon: results.colon || null,
        cardiovascular: results.cardiovascular || null
      }
      console.log("📋 5대 암검진 결과서 로드됨:", healthCheckResults.value)
      console.log("📋 일반건강검진:", healthCheckResults.value.general ? `있음 (${Object.keys(healthCheckResults.value.general).length}개 필드)` : "없음")
      console.log("📋 위암검진:", healthCheckResults.value.stomach ? `있음 (${Object.keys(healthCheckResults.value.stomach).length}개 필드)` : "없음")
      console.log("📋 간암검진:", healthCheckResults.value.liver ? `있음 (${Object.keys(healthCheckResults.value.liver).length}개 필드)` : "없음")
      console.log("📋 대장암검진:", healthCheckResults.value.colon ? `있음 (${Object.keys(healthCheckResults.value.colon).length}개 필드)` : "없음")
      console.log("📋 심뇌혈관질환:", healthCheckResults.value.cardiovascular ? `있음 (${Object.keys(healthCheckResults.value.cardiovascular).length}개 필드)` : "없음")
      
      // 각 검진 유형별 상세 데이터 로그
      if (healthCheckResults.value.general) {
        console.log("📋 일반건강검진 상세:", JSON.stringify(healthCheckResults.value.general, null, 2))
      }
      if (healthCheckResults.value.stomach) {
        console.log("📋 위암검진 상세:", JSON.stringify(healthCheckResults.value.stomach, null, 2))
      }
      if (healthCheckResults.value.liver) {
        console.log("📋 간암검진 상세:", JSON.stringify(healthCheckResults.value.liver, null, 2))
      }
      if (healthCheckResults.value.colon) {
        console.log("📋 대장암검진 상세:", JSON.stringify(healthCheckResults.value.colon, null, 2))
      }
      if (healthCheckResults.value.cardiovascular) {
        console.log("📋 심뇌혈관질환 상세:", JSON.stringify(healthCheckResults.value.cardiovascular, null, 2))
      }
    } catch (e) {
      console.error("❌ 5대 암검진 결과서 파싱 실패:", e)
    }
  } else {
    console.log("ℹ️ sessionStorage에 'healthCheckResults' 없음")
  }

  // ✅ 의료영상 분석 데이터 불러오기
  const medicalImageDataStr = sessionStorage.getItem('medicalImageData')
  if (medicalImageDataStr) {
    try {
      medicalImageData.value = JSON.parse(medicalImageDataStr)
      console.log("🖼️ 의료영상 분석 데이터 로드됨:", medicalImageData.value)
    } catch (e) {
      console.error("❌ 의료영상 데이터 파싱 실패:", e)
      medicalImageData.value = null
    }
  }

  // ✅ 🏥 건강보험심사평가원 병원 정보 불러오기
  const hospitalListStr = sessionStorage.getItem('hospitalList')
  if (hospitalListStr) {
    try {
      const parsedHospitals = JSON.parse(hospitalListStr)
      if (Array.isArray(parsedHospitals) && parsedHospitals.length > 0) {
        hospitalList.value = parsedHospitals
        console.log(`🏥 ${parsedHospitals.length}개 병원 정보 로드됨`)
      }
    } catch (e) {
      console.error("❌ 병원 정보 파싱 실패:", e)
    }
  }

  const diagnosedDiseaseStr = sessionStorage.getItem('diagnosedDisease')
  if (diagnosedDiseaseStr) {
    diagnosedDisease.value = diagnosedDiseaseStr
    console.log(`🩺 진단된 질병: ${diagnosedDiseaseStr}`)
  }

  // ✅ 🏥 국립암센터 간 관련 치료 정보 불러오기
  const liverTreatmentInfoStr = sessionStorage.getItem('liverTreatmentInfo')
  if (liverTreatmentInfoStr) {
    try {
      liverTreatmentInfo.value = JSON.parse(liverTreatmentInfoStr)
      console.log(`🏥 국립암센터 간 치료 정보 로드됨:`, liverTreatmentInfo.value)
    } catch (e) {
      console.error("❌ 간 치료 정보 파싱 실패:", e)
    }
  }

  // ✅ 백엔드에서 파싱된 treatment_list 우선 사용
  const treatmentListStr = sessionStorage.getItem('treatmentList')
  console.log("📦 [treatmentList] sessionStorage에서 가져온 원본 문자열:", treatmentListStr);

  if (treatmentListStr) {
    try {
      const parsedList = JSON.parse(treatmentListStr)
      console.log("📦 [treatmentList] JSON 파싱 결과:", parsedList);
      console.log("📦 [treatmentList] Array 여부:", Array.isArray(parsedList));
      console.log("📦 [treatmentList] 개수:", parsedList ? parsedList.length : 0);

      if (Array.isArray(parsedList) && parsedList.length > 0) {
        treatmentList.value = parsedList
        console.log("✅ [treatmentList] 백엔드에서 받은 치료 방법 테이블:", parsedList.length, "개 항목")
        console.log("✅ [treatmentList] 상세 데이터:", parsedList)
      } else {
        console.warn("⚠️ [treatmentList] 배열이 아니거나 비어있음");
      }
    } catch (e) {
      console.error("❌ [treatmentList] 파싱 실패:", e)
    }
  } else {
    console.warn("⚠️ [treatmentList] sessionStorage에 treatmentList가 없음");
  }

  // ✅ 문진 데이터 확인
  const mainSymptom = sessionStorage.getItem('mainSymptom')
  const bodyArea = sessionStorage.getItem('bodyArea')
  const bodyPart = sessionStorage.getItem('bodyPart')
  hasConsultationData.value = !!(mainSymptom || bodyArea || bodyPart)

  // ✅ 건강검진 데이터 확인
  hasHealthCheckData.value = !!healthCheckData.value

  // ✅ 의료영상 데이터 확인
  hasMedicalImageData.value = !!medicalImageData.value

  console.log("📊 데이터 확인:")
  console.log("  - 문진 데이터:", hasConsultationData.value ? "있음" : "없음")
  console.log("  - 건강검진 데이터:", hasHealthCheckData.value ? "있음" : "없음")
  console.log("  - 의료영상 데이터:", hasMedicalImageData.value ? "있음" : "없음")

  if (aiReply.value) {
    // 이미 파싱되지 않았을 때만 파싱 (결제 완료 후 문진 제출 시 이미 parseSections 호출됨)
    if (!parsedSymptom.value && !parsedCase.value && !parsedAdvice.value) {
      console.log("🔍 AI 응답 파싱 시작");
      parseSections(aiReply.value)
    } else {
      console.log("✅ AI 응답 이미 파싱됨 (결제 완료 후 문진 제출 시 파싱 완료)");
    }
    // 백엔드 데이터가 없으면 프론트엔드 파싱 결과 사용
    if (treatmentList.value.length === 0) {
      console.log("⚠️ 백엔드 데이터 없음, 프론트엔드 파싱 결과 사용")
    }
  } else {
    console.log("❌ AI 응답이 없습니다");
    // 문진이나 검진 데이터가 있으면 자동으로 분석 생성 시도
    if (hasConsultationData.value || hasHealthCheckData.value || hasMedicalImageData.value) {
      console.log("🩺 문진/검진 데이터가 있으므로 자동으로 AI 분석 생성 시도");
      generateComprehensiveAnalysis()
    }
  }

  // ✅ 최종 확인 로그
  console.log("=".repeat(50));
  console.log("🏁 [최종 확인] onMounted 완료");
  console.log("   - aiReply.value:", aiReply.value ? `있음 (${aiReply.value.length}자)` : "없음");
  console.log("   - treatmentList.value 개수:", treatmentList.value.length);
  console.log("   - treatmentList.value 데이터:", treatmentList.value);
  console.log("   - filteredTreatmentList 개수:", filteredTreatmentList.value.length);
  console.log("   - filteredTreatmentList 데이터:", filteredTreatmentList.value);
  console.log("   - diagnosedDisease:", diagnosedDisease.value);
  console.log("   - cancerType:", cancerType.value);
  console.log("   - hospitalList 개수:", hospitalList.value.length);
  console.log("=".repeat(50));
  
  // 차트 생성 (의료영상 데이터가 로드된 후)
  nextTick(() => {
    createMedicalImageChart()
  })
})

// 의료영상 분석 결과가 변경될 때 차트 업데이트
watch(medicalImageAnalyses, () => {
  nextTick(() => {
    createMedicalImageChart()
  })
}, { deep: true })

// sessionStorage 확인 함수
const checkSessionStorage = () => {
  console.log("🔍 sessionStorage 수동 확인:")
  console.log("전체 키 목록:", Object.keys(sessionStorage))

  const healthCheckDataStr = sessionStorage.getItem('healthCheckData')
  console.log("healthCheckData:", healthCheckDataStr)

  alert(`sessionStorage 상태:\n\n` +
    `총 ${sessionStorage.length}개 항목\n` +
    `healthCheckData: ${healthCheckDataStr ? '있음 (' + healthCheckDataStr.length + ' bytes)' : '없음'}\n\n` +
    `브라우저 콘솔(F12)에서 자세한 내용을 확인하세요.`)
}

const parseTreatmentTable = (text) => {
  console.log("🔍 테이블 파싱할 텍스트:", text);
  const result = []
  const lines = text.split('\n').filter(line => line.trim() && line.includes('|'))
  
  console.log("📋 테이블 라인들:", lines);

  // 헤더 찾기
  let headerIndex = -1;
  for (let i = 0; i < lines.length; i++) {
    if (lines[i].includes('|') && (lines[i].includes('치료 방법명') || lines[i].includes('치료방법명'))) {
      headerIndex = i;
      break;
    }
  }
  
  console.log("📌 헤더 인덱스:", headerIndex);

  // 헤더 다음부터 데이터 파싱
  const dataLines = headerIndex >= 0 ? lines.slice(headerIndex + 1) : lines.slice(1);
  
  for (const line of dataLines) {
    // 구분선 스킵 (--- 같은 것)
    if (/^[\s|:\-=\s]+$/.test(line)) {
      continue;
    }
    
    const columns = line.split('|').map(c => c.trim()).filter(c => c && !/^[\-:\s]+$/.test(c))
    console.log("🔍 파싱할 컬럼들:", columns);
    
    // 8개 컬럼인 경우
    if (columns.length >= 8) {
      result.push({
        method: columns[0] || '',
        effect: columns[1] || '',
        side_effects: columns[2] || '',
        cure_rate: columns[3] || '',
        mortality_rate: columns[4] || '',
        average_cost: columns[5] || '',
        hospital: columns[6] || '',        
        reserve: columns[7] || ''
      })
    }
    // 7개 컬럼인 경우 (예시 형식과 호환)
    else if (columns.length === 7) {
      result.push({
        method: columns[0] || '',
        effect: columns[1] || '',
        side_effects: columns[2] || '',
        cure_rate: columns[3] || '',
        mortality_rate: columns[4] || '',
        average_cost: columns[5] || '',
        hospital: columns[6] || '',        
        reserve: ''
      })
    }
  }
  
  console.log("✅ 파싱된 테이블 데이터:", result);
  return result
}

// 비용 포맷팅 함수
const formatCost = (cost) => {
  if (!cost) return '-'
  // 숫자로 변환
  const numericCost = typeof cost === 'string' ? parseFloat(cost.replace(/[^0-9.]/g, '')) : cost
  if (isNaN(numericCost)) return cost
  // 천 단위 구분자 추가
  return numericCost.toLocaleString('ko-KR') + '원'
}

// AI 응답을 HTML로 포맷팅
const formatAIResponse = (text) => {
  if (!text) return ''

  let formatted = text

  // 중복 섹션 제거 (1차~4차 부분과 중복되므로 제거)
  // # RED FLAGS 체크 섹션 제거 (제목부터 다음 섹션 또는 끝까지)
  formatted = formatted.replace(
    /#\s*RED FLAGS 체크[\s\S]*?(?=#|\[|##|$)/gi,
    ''
  )
  
  // # 증상 계통 분류 섹션 제거
  formatted = formatted.replace(
    /#\s*증상 계통 분류[\s\S]*?(?=#|\[|##|$)/gi,
    ''
  )
  
  // # 질환 확률 분석 섹션 제거
  formatted = formatted.replace(
    /#\s*질환 확률 분석[\s\S]*?(?=#|\[|##|$)/gi,
    ''
  )
  
  // # 권장 검사 섹션 제거
  formatted = formatted.replace(
    /#\s*권장 검사[\s\S]*?(?=#|\[|##|$)/gi,
    ''
  )
  
  // # 동의보감 관련 참고 자료 섹션 제거 (한방 치료 및 동의보감 관점 섹션과 중복)
  formatted = formatted.replace(
    /#\s*동의보감 관련 참고 자료[\s\S]*?(?=#|\[|##|정확한 진단|$)/gi,
    ''
  )
  
  // [암 가능성 판단] 섹션 제거 (암 진단은 전문의만 가능, AI는 판단 불가)
  formatted = formatted.replace(
    /\[암 가능성 판단\][\s\S]*?(?=\[|##|###|\*\*|$)/gi,
    ''
  )
  formatted = formatted.replace(
    /##\s*암 가능성 판단[\s\S]*?(?=##|###|\*\*|\[|$)/gi,
    ''
  )
  formatted = formatted.replace(
    /\*\*암 가능성 판단\*\*[\s\S]*?(?=\*\*|##|###|\[|$)/gi,
    ''
  )
  
  // "정확한 진단은 병원에서 직접 받아야 합니다. 한방 치료도 반드시 한의사와 상담 후 진행하세요." 문구 제거
  formatted = formatted.replace(
    /정확한 진단은 병원에서 직접 받아야 합니다\.?\s*한방 치료도 반드시 한의사와 상담 후 진행하세요\.?/gi,
    ''
  )
  formatted = formatted.replace(
    /정확한 진단은 반드시 병원에서 직접 받아야 합니다\.?\s*한방 치료도 반드시 한의사와 상담 후 진행하세요\.?/gi,
    ''
  )
  
  // 한자를 한글로 변환 (의료 관련 자주 사용되는 한자)
  const hanjaToHangul = {
    '好': '좋은',
    '的': '',
    '管': '관',
    '胆': '담',
    '石': '석',
    '炎': '염',
    '症': '증',
    '病': '병',
    '痛': '통',
    '熱': '열',
    '冷': '냉',
    '血': '혈',
    '氣': '기',
    '水': '수',
    '火': '화',
    '風': '풍',
    '寒': '한',
    '虛': '허',
    '實': '실',
    '陰': '음',
    '陽': '양',
    '燥': '조',
    '濕': '습',
    '脈': '맥',
    '經': '경',
    '絡': '락',
    '臟': '장',
    '腑': '부',
    '心': '심',
    '肝': '간',
    '脾': '비',
    '肺': '폐',
    '腎': '신',
    '胃': '위',
    '腸': '장',
    '膽': '담',
    '腦': '뇌',
    '骨': '골',
    '肉': '육',
    '皮': '피',
    '筋': '근',
    '脈': '맥',
    '藥': '약',
    '湯': '탕',
    '散': '산',
    '丸': '환',
    '膏': '고',
    '丹': '단',
    '黃': '황',
    '乱': '란'
  }
  
  // 한자 → 한글 변환
  for (const [hanja, hangul] of Object.entries(hanjaToHangul)) {
    const regex = new RegExp(hanja, 'g')
    formatted = formatted.replace(regex, hangul)
  }
  
  // "AI 진단 결과 보고서" 위의 마크다운 헤더 기호 제거
  formatted = formatted.replace(/#{1,6}\s*\n\s*(AI 진단 결과 보고서|해리슨 내과학 기반 진단 프로세스)/g, '$1')
  formatted = formatted.replace(/#{1,6}\s*$/gm, '')
  
  // 마지막에 남아있는 마크다운 헤더 기호들 제거 (#, ##, ###, ####, #####, ######)
  formatted = formatted.replace(/\n{0,2}#{1,6}\s*$/gm, '')
  
  // 연속된 빈 줄 정리 (마지막 정리)
  formatted = formatted.replace(/\n{3,}/g, '\n\n')
  formatted = formatted.replace(/\s+$/, '')

  // RED FLAGS 체크 섹션을 EMD 라벨로 처리 (대괄호 형식은 유지)
  formatted = formatted.replace(
    /\[RED FLAGS 체크\]([\s\S]*?)(?=\n\[|$)/gm,
    (match, content) => {
      const cleanContent = content.trim()
      const hasEmergency = cleanContent.toLowerCase().includes('응급') ||
                          cleanContent.toLowerCase().includes('위험') ||
                          cleanContent.toLowerCase().includes('즉시')
      const labelClass = hasEmergency ? 'emd-label emergency' : 'emd-label safe'
      const labelText = hasEmergency ? '🚨 응급 신호 감지' : '✅ 응급 신호 없음'

      return `<div class="section-block red-flags">
        <div class="section-block-title">
          <span class="${labelClass}">${labelText}</span>
          <span>RED FLAGS 체크</span>
        </div>
        <div class="section-block-content">${cleanContent.replace(/\n/g, '<br>')}</div>
      </div>`
    }
  )

  // 증상 계통 분류 섹션을 EMD 라벨로 처리
  formatted = formatted.replace(
    /\[증상 계통 분류\]([\s\S]*?)(?=\n\[|$)/gm,
    (match, content) => {
      const cleanContent = content.trim()
      // 계통 분류 추출 (호흡기계, 심혈관계, 소화기계, 신경계, 내분비계 등)
      const systemMatch = cleanContent.match(/(호흡기계|심혈관계|소화기계|신경계|내분비계|근골격계|피부계|비뇨기계|생식기계)/i)
      const systemType = systemMatch ? systemMatch[1] : '기타'

      const systemColors = {
        '호흡기계': 'system-respiratory',
        '심혈관계': 'system-cardio',
        '소화기계': 'system-digestive',
        '신경계': 'system-neuro',
        '내분비계': 'system-endocrine',
        '근골격계': 'system-musculo',
        '피부계': 'system-skin',
        '비뇨기계': 'system-urinary',
        '생식기계': 'system-reproductive',
        '기타': 'system-other'
      }

      const systemClass = systemColors[systemType] || 'system-other'

      return `<div class="section-block symptom-system">
        <div class="section-block-title">
          <span class="emd-label ${systemClass}">📋 ${systemType}</span>
          <span>증상 계통 분류</span>
        </div>
        <div class="section-block-content">${cleanContent.replace(/\n/g, '<br>')}</div>
      </div>`
    }
  )

  // 1차 검사 섹션: 제목 다음 한줄 띄지 않음
  formatted = formatted.replace(
    /(1차\s*(?:필수\s*)?검사[:\s]*)((?:[\n\r]?\s*[-•]\s*.+)+)/gm,
    (match, title, content) => {
      const items = content.trim().split(/[\n\r]+/).filter(line => line.trim())
      const rows = items.map(item => {
        const cleanItem = item.replace(/^[-•]\s*/, '').trim()
        return `<tr><td class="test-item">${cleanItem}</td></tr>`
      }).join('')
      return `<div class="test-section primary">
        <div class="test-title">${title.trim()}</div>
        <table class="test-table">${rows}</table>
      </div>`
    }
  )

  // 2차 검사 섹션: 시작은 한줄 띄고, 내용은 한줄 띄지 않음
  formatted = formatted.replace(
    /(2차\s*(?:정밀\s*)?검사[:\s]*(?:\([^)]*\))?[:\s]*)((?:[\n\r]?\s*[-•]\s*.+)+)/gm,
    (match, title, content) => {
      const items = content.trim().split(/[\n\r]+/).filter(line => line.trim())
      const rows = items.map(item => {
        const cleanItem = item.replace(/^[-•]\s*/, '').trim()
        return `<tr><td class="test-item">${cleanItem}</td></tr>`
      }).join('')
      return `<br><div class="test-section secondary">
        <div class="test-title">${title.trim()}</div>
        <table class="test-table">${rows}</table>
      </div>`
    }
  )

  // 질환 확률 분석 섹션을 서브테이블로 변환
  formatted = formatted.replace(
    /\[질환 확률 분석\]((?:[\n\r]+\d+\.\s+.+(?:\(\d+%\))?)+)/gm,
    (match, content) => {
      const items = content.trim().split(/[\n\r]+/).filter(line => line.trim())
      const rows = items.map(item => {
        const cleanItem = item.replace(/^\d+\.\s*/, '').trim()
        return `<tr><td class="probability-item">${cleanItem}</td></tr>`
      }).join('')
      return `<div class="subsection-block">
        <div class="subsection-title">질환 확률 분석</div>
        <table class="subsection-table">${rows}</table>
      </div>`
    }
  )

  // 약물/생활관리/경과관찰 등 하위 섹션을 서브테이블로 변환
  formatted = formatted.replace(
    /(약물|생활관리|경과관찰|주요 처방|생활 지침|유사 증상에서의 오진 사례|주의해야 할 질환)[:\s]*((?:[\n\r]?\s*[-•]\s*.+)+)/gm,
    (match, title, content) => {
      const items = content.trim().split(/[\n\r]+/).filter(line => line.trim())
      const rows = items.map(item => {
        const cleanItem = item.replace(/^[-•]\s*/, '').trim()
        return `<tr><td class="guide-item">${cleanItem}</td></tr>`
      }).join('')
      return `<div class="subsection-block small">
        <div class="subsection-title small">${title.trim()}</div>
        <table class="subsection-table">${rows}</table>
      </div>`
    }
  )

  // "치료 및 병원 안내" 섹션에서 테이블 제거 (질병별 치료 방법 비교 섹션과 중복 방지)
  // 마크다운 헤더 형식 (### 치료 및 병원 안내)과 대괄호 형식 ([치료 및 병원 안내]) 모두 처리
  formatted = formatted.replace(
    /(?:###?\s*)?\[?치료\s*및\s*병원\s*안내\]?([\s\S]*?)(?=\n(?:###?|##|\[|$))/gi,
    (match, content) => {
      // 테이블 행 제거 (|로 시작하는 행들)
      const lines = content.split('\n')
      const filteredLines = lines.filter(line => {
        const trimmed = line.trim()
        // 테이블 헤더나 데이터 행 제거 (|가 포함된 행)
        if (trimmed.includes('|') && (
          trimmed.includes('치료 방법명') || 
          trimmed.includes('치료방법명') ||
          trimmed.includes('치료 효과') ||
          trimmed.includes('주요 부작용') ||
          trimmed.includes('평균 치유율') ||
          trimmed.includes('치유율') ||
          trimmed.includes('사망률') ||
          trimmed.includes('평균 비용') ||
          trimmed.includes('비용') ||
          trimmed.includes('병원명') ||
          trimmed.includes('진료과') ||
          trimmed.includes('예약') ||
          /^\|[\s\|\-:]+\|$/.test(trimmed) || // 구분선 (| --- | --- |)
          /^\|.+\|$/.test(trimmed) // 테이블 데이터 행
        )) {
          return false
        }
        return true
      })
      
      const cleanedContent = filteredLines.join('\n').trim()
      
      // 내용이 거의 없거나 테이블만 있으면 섹션을 간단한 안내로 대체
      if (!cleanedContent || cleanedContent.length < 10) {
        return ''
      }
      
      // 테이블을 제거한 나머지 내용만 반환 (설명 텍스트가 있는 경우)
      return `<div class="section-block treatment-info">
        <div class="section-block-title">치료 및 병원 안내</div>
        <div class="section-block-content">${cleanedContent.replace(/\n/g, '<br>')}</div>
        <div class="section-note" style="color: #666; font-style: italic; margin-top: 10px;">💡 상세한 치료 방법 비교는 아래 "질병별 치료 방법 비교" 섹션을 참고하세요.</div>
      </div>`
    }
  )
  
  // 마크다운 헤더 형식도 별도 처리 (### 치료 및 병원 안내)
  formatted = formatted.replace(
    /###\s*치료\s*및\s*병원\s*안내([\s\S]*?)(?=\n###|$)/gi,
    (match, content) => {
      // 테이블 행 제거
      const lines = content.split('\n')
      const filteredLines = lines.filter(line => {
        const trimmed = line.trim()
        if (trimmed.includes('|') && (
          trimmed.includes('치료 방법명') || 
          trimmed.includes('치료 효과') ||
          trimmed.includes('주요 부작용') ||
          /^\|[\s\|\-:]+\|$/.test(trimmed) ||
          /^\|.+\|$/.test(trimmed)
        )) {
          return false
        }
        return true
      })
      
      const cleanedContent = filteredLines.join('\n').trim()
      if (!cleanedContent || cleanedContent.length < 10) {
        return ''
      }
      
      return `<div class="section-block treatment-info">
        <div class="section-block-title">치료 및 병원 안내</div>
        <div class="section-block-content">${cleanedContent.replace(/\n/g, '<br>')}</div>
        <div class="section-note" style="color: #666; font-style: italic; margin-top: 10px;">💡 상세한 치료 방법 비교는 아래 "질병별 치료 방법 비교" 섹션을 참고하세요.</div>
      </div>`
    }
  )

  // 나머지 포맷팅
  formatted = formatted
    // 섹션 헤더 강조 (##로 시작하는 줄)
    .replace(/^##\s*\[?(.*?)\]?\s*$/gm, '<div class="section-header">$1</div>')
    .replace(/^##\s*(.+)$/gm, '<div class="section-header">$1</div>')

    // 테이블 변환 (단, "치료 및 병원 안내" 섹션의 테이블은 제외 - 질병별 치료 방법 비교 섹션과 중복 방지)
    .replace(/\|(.+)\|/g, (match, content) => {
      // 헤더와 구분선 체크
      if (match.includes('---')) return '' // 구분선 제거
      
      // "치료 및 병원 안내" 섹션의 치료 방법 테이블인지 확인
      // 치료 방법명, 치료 효과, 주요 부작용 등이 포함된 테이블은 제거
      if (content.includes('치료 방법명') || 
          content.includes('치료방법명') ||
          (content.includes('치료 효과') && content.includes('주요 부작용') && content.includes('치유율'))) {
        return '' // 치료 방법 테이블 제거
      }

      const cells = match.split('|').filter(c => c.trim())
      const cellsHtml = cells.map(c => `<td>${c.trim()}</td>`).join('')
      return `<tr>${cellsHtml}</tr>`
    })

    // 목록 (숫자 또는 -)
    .replace(/^(\d+\.)\s+(.+)$/gm, '<div class="list-item numbered">$1 $2</div>')
    .replace(/^[-•]\s+(.+)$/gm, '<div class="list-item">• $1</div>')

    // 강조 텍스트 (**: 볼드, *: 이탤릭)
    .replace(/\*\*(.+?)\*\*/g, '<strong class="highlight">$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')

    // 줄바꿈
    .replace(/\n/g, '<br>')

  // 테이블이 있으면 table 태그로 감싸기
  if (formatted.includes('<tr>') && !formatted.includes('class="test-table"')) {
    // 연속된 모든 <tr> 태그를 찾아서 하나의 테이블로 묶기
    formatted = formatted.replace(/(<tr>[\s\S]*?<\/tr>(?:\s*<tr>[\s\S]*?<\/tr>)*)/g, (match) => {
      // 이미 table 태그로 감싸져 있으면 스킵
      if (match.includes('<table') || match.includes('</table>')) {
        return match
      }
      
      // 환자 정보 또는 증상 정보 테이블인지 확인
      const isInfoTable = match.includes('이름') || 
                          match.includes('생년월일') || 
                          match.includes('나이') ||
                          match.includes('성별') ||
                          match.includes('주요 증상') || 
                          match.includes('통증 부위') ||
                          match.includes('증상 시작') ||
                          match.includes('증상 경과') ||
                          match.includes('동반 증상') ||
                          match.includes('과거 병력')
      
      if (isInfoTable) {
        return `<div class="info-table-container"><table class="ai-table info-table">${match}</table></div>`
      }
      return `<table class="ai-table">${match}</table>`
    })
  }

  return formatted
}

const parseSections = (text) => {
  console.log("🔍 파싱할 텍스트:", text);
  console.log("🔍 텍스트 길이:", text?.length || 0);

  // 더 유연한 정규식 패턴 사용 - 여러 패턴 시도
  const symptomMatch = text.match(/\*\*증상 요약\*\*([\s\S]*?)(?=\*\*|$)/);
  const caseMatch = text.match(/\*\*유사 사례\*\*([\s\S]*?)(?=\*\*|$)/);
  const adviceMatch = text.match(/\*\*치료 및 병원 안내\*\*([\s\S]*?)(?=\*\*|$)/);
  // [암 가능성 판단] 섹션은 위험하므로 제거 - 암 진단은 전문의만 가능
  // const cancerMatch = text.match(/\*\*암 가능성 판단\*\*([\s\S]*?)(?=\*\*|$)/);
  
  // 오진 사례 - 여러 패턴 시도
  const misdiagnosisMatch = text.match(/\*\*오진 사례 및 주의사항\*\*([\s\S]*?)(?=\*\*|$)/);
  const misdiagnosisMatch2 = text.match(/\[오진 사례 및 주의사항\]([\s\S]*?)(?=\[|$)/);
  const misdiagnosisMatch3 = text.match(/##\s*오진 사례 및 주의사항([\s\S]*?)(?=##|$)/);
  const misdiagnosisMatch4 = text.match(/###\s*오진 사례 및 주의사항([\s\S]*?)(?=###|$)/);
  
  // 동의보감 - 여러 패턴 시도
  const donguibogamMatch = text.match(/\*\*한방 치료 및 동의보감 관점\*\*([\s\S]*?)(?=\*\*|$)/);
  const donguibogamMatch2 = text.match(/\[한방 치료 및 동의보감 관점\]([\s\S]*?)(?=\[|$)/);
  const donguibogamMatch3 = text.match(/##\s*한방 치료 및 동의보감 관점([\s\S]*?)(?=##|$)/);
  const donguibogamMatch4 = text.match(/###\s*한방 치료 및 동의보감 관점([\s\S]*?)(?=###|$)/);
  const donguibogamMatch5 = text.match(/동의보감[\s\S]*?관점([\s\S]*?)(?=\*\*|\[|##|###|$)/);
  
  // 동의보감 관련 참고 자료 섹션 파싱 (# 동의보감 관련 참고 자료)
  const donguibogamReferenceMatch = text.match(/#\s*동의보감 관련 참고 자료([\s\S]*?)(?=#|\[|##|###|\*\*|정확한 진단|$)/i);

  // 대괄호 패턴도 시도
  if (!symptomMatch) {
    const symptomMatch2 = text.match(/\[증상 요약\]([\s\S]*?)(?=\[|$)/);
    if (symptomMatch2) {
      parsedSymptom.value = symptomMatch2[1]?.trim() || '';
    }
  } else {
    parsedSymptom.value = symptomMatch[1]?.trim() || '';
  }

  if (!caseMatch) {
    const caseMatch2 = text.match(/\[유사 사례\]([\s\S]*?)(?=\[|$)/);
    if (caseMatch2) {
      parsedCase.value = caseMatch2[1]?.trim() || '';
    }
  } else {
    parsedCase.value = caseMatch[1]?.trim() || '';
  }

  if (!adviceMatch) {
    const adviceMatch2 = text.match(/\[치료 및 병원 안내\]([\s\S]*?)(?=\[|$)/);
    if (adviceMatch2) {
      parsedAdvice.value = adviceMatch2[1]?.trim() || '';
      // 백엔드 데이터가 없을 때만 프론트엔드 파싱 결과 사용
      if (treatmentList.value.length === 0) {
        treatmentList.value = parseTreatmentTable(parsedAdvice.value);
        console.log("🐾 프론트엔드 파싱 결과 사용:", treatmentList.value.length, "개 항목");
      }
      console.log("🐾 치료 및 병원 안내 raw content:", parsedAdvice.value);
    }
  } else {
    parsedAdvice.value = adviceMatch[1]?.trim() || '';
    // 백엔드 데이터가 없을 때만 프론트엔드 파싱 결과 사용
    if (treatmentList.value.length === 0) {
      treatmentList.value = parseTreatmentTable(parsedAdvice.value);
      console.log("🐾 프론트엔드 파싱 결과 사용:", treatmentList.value.length, "개 항목");
    }
    console.log("🐾 치료 및 병원 안내 raw content:", parsedAdvice.value);
  }

  // 오진 사례 파싱 - 여러 패턴 시도 (AI 응답에서 파싱, 문진 데이터 기반 검색이 우선)
  // 문진 데이터 기반 검색이 이미 실행되었으므로, 여기서는 AI 응답에 있는 경우에만 파싱
  // 문진 데이터 기반 검색 결과가 있으면 절대 덮어쓰지 않음
  const hasMisdiagnosisFromSearch = parsedMisdiagnosis.value && parsedMisdiagnosis.value.trim().length > 0
  
  if (!hasMisdiagnosisFromSearch) {
    if (misdiagnosisMatch) {
      parsedMisdiagnosis.value = misdiagnosisMatch[1]?.trim() || '';
      console.log("✅ 오진 사례 파싱 성공 (AI 응답, 패턴 1)");
    } else if (misdiagnosisMatch2) {
      parsedMisdiagnosis.value = misdiagnosisMatch2[1]?.trim() || '';
      console.log("✅ 오진 사례 파싱 성공 (AI 응답, 패턴 2)");
    } else if (misdiagnosisMatch3) {
      parsedMisdiagnosis.value = misdiagnosisMatch3[1]?.trim() || '';
      console.log("✅ 오진 사례 파싱 성공 (AI 응답, 패턴 3)");
    } else if (misdiagnosisMatch4) {
      parsedMisdiagnosis.value = misdiagnosisMatch4[1]?.trim() || '';
      console.log("✅ 오진 사례 파싱 성공 (AI 응답, 패턴 4)");
    }
  } else {
    console.log("ℹ️ 오진 사례는 문진 데이터 기반 검색 결과 사용 (AI 응답 파싱 스킵)");
  }

  // 동의보감 섹션 파싱 - 여러 패턴 시도 (AI 응답에서 파싱, 문진 데이터 기반 검색이 우선)
  // 문진 데이터 기반 검색이 이미 실행되었으므로, 여기서는 AI 응답에 있는 경우에만 파싱
  // 문진 데이터 기반 검색 결과가 있으면 절대 덮어쓰지 않음
  const hasDonguibogamFromSearch = parsedDonguibogam.value && parsedDonguibogam.value.trim().length > 0
  
  // 동의보감 내용 파싱 및 병합
  let donguibogamContent = ''
  
  if (!hasDonguibogamFromSearch) {
    if (donguibogamMatch) {
      donguibogamContent = donguibogamMatch[1]?.trim() || '';
      console.log("✅ 동의보감 파싱 성공 (AI 응답, 패턴 1)");
    } else if (donguibogamMatch2) {
      donguibogamContent = donguibogamMatch2[1]?.trim() || '';
      console.log("✅ 동의보감 파싱 성공 (AI 응답, 패턴 2)");
    } else if (donguibogamMatch3) {
      donguibogamContent = donguibogamMatch3[1]?.trim() || '';
      console.log("✅ 동의보감 파싱 성공 (AI 응답, 패턴 3)");
    } else if (donguibogamMatch4) {
      donguibogamContent = donguibogamMatch4[1]?.trim() || '';
      console.log("✅ 동의보감 파싱 성공 (AI 응답, 패턴 4)");
    } else if (donguibogamMatch5) {
      donguibogamContent = donguibogamMatch5[1]?.trim() || '';
      console.log("✅ 동의보감 파싱 성공 (AI 응답, 패턴 5)");
    }
    
    // 동의보감 관련 참고 자료 추가
    if (donguibogamReferenceMatch && donguibogamReferenceMatch[1]?.trim()) {
      const referenceContent = donguibogamReferenceMatch[1].trim()
      // 기존 내용이 있으면 추가, 없으면 새로 생성
      if (donguibogamContent) {
        donguibogamContent += '\n**동의보감 관련 참고 자료**\n' + referenceContent
      } else {
        donguibogamContent = '**동의보감 관련 참고 자료**\n' + referenceContent
      }
      console.log("✅ 동의보감 관련 참고 자료 파싱 및 추가 성공");
    }
    
    parsedDonguibogam.value = donguibogamContent
  } else {
    // 문진 데이터 기반 검색 결과가 있더라도, "동의보감 관련 참고 자료"는 추가
    if (donguibogamReferenceMatch && donguibogamReferenceMatch[1]?.trim()) {
      const referenceContent = donguibogamReferenceMatch[1].trim()
      parsedDonguibogam.value += '\n**동의보감 관련 참고 자료**\n' + referenceContent
      console.log("✅ 동의보감 관련 참고 자료 추가 성공 (문진 데이터 기반 검색 결과에 추가)");
    } else {
      console.log("ℹ️ 동의보감은 문진 데이터 기반 검색 결과 사용 (AI 응답 파싱 스킵)");
    }
  }

  // 해리슨 1~5차 진단 내용 파싱
  // STEP 1: RED FLAGS 체크 - 여러 패턴 시도
  const redFlagsPatterns = [
    /\[RED FLAGS 체크\]([\s\S]*?)(?=\[|##|###|\*\*|증상 계통|질환 확률|$)/i,
    /RED FLAGS[\s\S]*?체크([\s\S]*?)(?=\[|##|###|\*\*|증상 계통|질환 확률|$)/i,
    /응급 신호([\s\S]*?)(?=\[|##|###|\*\*|증상 계통|질환 확률|$)/i,
    /즉시 응급([\s\S]*?)(?=\[|##|###|\*\*|증상 계통|질환 확률|$)/i
  ];
  for (const pattern of redFlagsPatterns) {
    const match = text.match(pattern);
    if (match && match[1]?.trim()) {
      parsedHarrison.value.step1 = match[1].trim();
      console.log("✅ 해리슨 1차 (RED FLAGS) 파싱 성공");
      break;
    }
  }
  
  // STEP 2: 증상 기반 계통 분류 - 여러 패턴 시도
  const systemPatterns = [
    /\[증상 계통 분류\]([\s\S]*?)(?=\[|##|###|\*\*|질환 확률|권장 검사|$)/i,
    /증상 기반 계통 분류([\s\S]*?)(?=\[|##|###|\*\*|질환 확률|권장 검사|$)/i,
    /계통 분류([\s\S]*?)(?=\[|##|###|\*\*|질환 확률|권장 검사|$)/i,
    /\[증상 계통\]([\s\S]*?)(?=\[|##|###|\*\*|질환 확률|권장 검사|$)/i
  ];
  for (const pattern of systemPatterns) {
    const match = text.match(pattern);
    if (match && match[1]?.trim()) {
      parsedHarrison.value.step2 = match[1].trim();
      console.log("✅ 해리슨 2차 (계통 분류) 파싱 성공");
      break;
    }
  }
  
  // STEP 3: 질환 확률 스코어링 - 여러 패턴 시도
  const probabilityPatterns = [
    /\[질환 확률 분석\]([\s\S]*?)(?=\[|##|###|\*\*|권장 검사|검사 추천|1차 치료|$)/i,
    /질환 확률 분석([\s\S]*?)(?=\[|##|###|\*\*|권장 검사|검사 추천|1차 치료|$)/i,
    /질환 확률([\s\S]*?)(?=\[|##|###|\*\*|권장 검사|검사 추천|1차 치료|$)/i,
    /확률 스코어링([\s\S]*?)(?=\[|##|###|\*\*|권장 검사|검사 추천|1차 치료|$)/i
  ];
  for (const pattern of probabilityPatterns) {
    const match = text.match(pattern);
    if (match && match[1]?.trim()) {
      parsedHarrison.value.step3 = match[1].trim();
      console.log("✅ 해리슨 3차 (질환 확률) 파싱 성공");
      break;
    }
  }
  
  // STEP 4: 검사 추천 알고리즘 - 여러 패턴 시도
  const examPatterns = [
    /\[권장 검사\]([\s\S]*?)(?=\[|##|###|\*\*|1차 치료|치료 가이드|치료 및 병원|$)/i,
    /권장 검사([\s\S]*?)(?=\[|##|###|\*\*|1차 치료|치료 가이드|치료 및 병원|$)/i,
    /검사 추천([\s\S]*?)(?=\[|##|###|\*\*|1차 치료|치료 가이드|치료 및 병원|$)/i,
    /검사 알고리즘([\s\S]*?)(?=\[|##|###|\*\*|1차 치료|치료 가이드|치료 및 병원|$)/i
  ];
  for (const pattern of examPatterns) {
    const match = text.match(pattern);
    if (match && match[1]?.trim()) {
      parsedHarrison.value.step4 = match[1].trim();
      console.log("✅ 해리슨 4차 (검사 추천) 파싱 성공");
      break;
    }
  }
  
  // STEP 5: 초기 치료 가이드 - 여러 패턴 시도
  const treatmentPatterns = [
    /\[1차 치료 방향\]([\s\S]*?)(?=\[|##|###|\*\*|치료 및 병원|암 가능성|정확한 진단|$)/i,
    /\[STEP 5\]([\s\S]*?)(?=\[|##|###|\*\*|치료 및 병원|암 가능성|정확한 진단|$)/i,
    /\[5\]\s*초기 치료([\s\S]*?)(?=\[|##|###|\*\*|치료 및 병원|암 가능성|정확한 진단|$)/i,
    /1차 치료 방향([\s\S]*?)(?=\[|##|###|\*\*|치료 및 병원|암 가능성|정확한 진단|$)/i,
    /초기 치료 가이드([\s\S]*?)(?=\[|##|###|\*\*|치료 및 병원|암 가능성|정확한 진단|$)/i,
    /초기 치료([\s\S]*?)(?=\[|##|###|\*\*|치료 및 병원|암 가능성|정확한 진단|$)/i,
    /치료 가이드([\s\S]*?)(?=\[|##|###|\*\*|치료 및 병원|암 가능성|정확한 진단|$)/i,
    /STEP 5([\s\S]*?)(?=\[|##|###|\*\*|치료 및 병원|암 가능성|정확한 진단|$)/i
  ];
  for (const pattern of treatmentPatterns) {
    const match = text.match(pattern);
    if (match && match[1]?.trim()) {
      parsedHarrison.value.step5 = match[1].trim();
      console.log("✅ 해리슨 5차 (치료 가이드) 파싱 성공");
      break;
    }
  }

  // 디버깅을 위한 로그
  console.log("📊 파싱 결과:");
  console.log("- 증상 요약:", parsedSymptom.value ? "있음 (" + parsedSymptom.value.length + "자)" : "없음");
  console.log("- 유사 사례:", parsedCase.value ? "있음 (" + parsedCase.value.length + "자)" : "없음");
  console.log("- 치료 안내:", parsedAdvice.value ? "있음 (" + parsedAdvice.value.length + "자)" : "없음");
  console.log("- 오진 사례:", parsedMisdiagnosis.value ? "있음 (" + parsedMisdiagnosis.value.length + "자)" : "없음");
  console.log("- 동의보감:", parsedDonguibogam.value ? "있음 (" + parsedDonguibogam.value.length + "자)" : "없음");
  console.log("- 치료 테이블:", treatmentList.value.length, "개 항목");
  console.log("- 해리슨 1차 (RED FLAGS):", parsedHarrison.value.step1 ? "있음 (" + parsedHarrison.value.step1.length + "자)" : "없음");
  console.log("- 해리슨 2차 (계통 분류):", parsedHarrison.value.step2 ? "있음 (" + parsedHarrison.value.step2.length + "자)" : "없음");
  console.log("- 해리슨 3차 (질환 확률):", parsedHarrison.value.step3 ? "있음 (" + parsedHarrison.value.step3.length + "자)" : "없음");
  console.log("- 해리슨 4차 (검사 추천):", parsedHarrison.value.step4 ? "있음 (" + parsedHarrison.value.step4.length + "자)" : "없음");
  console.log("- 해리슨 5차 (치료 가이드):", parsedHarrison.value.step5 ? "있음 (" + parsedHarrison.value.step5.length + "자)" : "없음");
}


// 문진 데이터 기반 동의보감 검색
const fetchDonguibogamFromConsultation = async () => {
  try {
    const mainSymptom = sessionStorage.getItem('mainSymptom') || ''
    const bodyArea = sessionStorage.getItem('bodyArea') || ''
    const bodyPart = sessionStorage.getItem('bodyPart') || ''
    
    if (!mainSymptom) {
      console.log("⚠️ 문진 데이터 없음 - 동의보감 검색 스킵");
      // 문진 데이터가 없어도 기본값 설정하지 않음
      return
    }
    
    console.log("🔍 문진 데이터 기반 동의보감 검색 시작:", { mainSymptom, bodyArea, bodyPart });
    
    const response = await axios.get('/api/donguibogam/search', {
      params: {
        symptom: mainSymptom,
        body_area: bodyArea,
        main_symptom: mainSymptom
      }
    })
    
    if (response.data.success && response.data.results && response.data.results.length > 0) {
      // 동의보감 결과를 포맷팅
      let donguibogamText = "**한방 치료 및 동의보감 관점**\n\n"
      
      response.data.results.forEach((result, index) => {
        donguibogamText += `${index + 1}. **${result.category}**\n`
        donguibogamText += `${result.content}\n\n`
      })
      
      
      parsedDonguibogam.value = donguibogamText
      console.log("✅ 동의보감 검색 완료:", response.data.results.length, "개 결과, 총", parsedDonguibogam.value.length, "자");
      // 반응성 보장을 위해 nextTick 사용
      await nextTick()
    } else {
      console.log("⚠️ 동의보감 검색 결과 없음");
      // 검색 결과가 없어도 기존 값 유지 (AI 응답에서 파싱한 값이 있을 수 있음)
    }
  } catch (error) {
    console.error("❌ 동의보감 검색 오류:", error);
    // 오류 발생 시에도 기존 값 유지
  }
}

// 문진 데이터 기반 오진사례 웹 검색
const fetchMisdiagnosisFromConsultation = async () => {
  try {
    const mainSymptom = sessionStorage.getItem('mainSymptom') || ''
    const bodyArea = sessionStorage.getItem('bodyArea') || ''
    const bodyPart = sessionStorage.getItem('bodyPart') || ''
    const additionalSymptoms = sessionStorage.getItem('additionalSymptoms') || ''
    
    if (!mainSymptom) {
      console.log("⚠️ 문진 데이터 없음 - 오진사례 검색 스킵");
      // 문진 데이터가 없어도 기본값 설정하지 않음
      return
    }
    
    console.log("🔍 문진 데이터 기반 오진사례 웹 검색 시작:", { mainSymptom, bodyArea, bodyPart });
    
    const response = await axios.post('/api/misdiagnosis/search', {
      main_symptom: mainSymptom,
      body_area: bodyArea,
      body_part: bodyPart,
      additional_symptoms: additionalSymptoms
    })
    
    if (response.data.success && response.data.misdiagnosis) {
      parsedMisdiagnosis.value = response.data.misdiagnosis
      console.log("✅ 오진사례 검색 완료, 총", parsedMisdiagnosis.value.length, "자");
      // 반응성 보장을 위해 nextTick 사용
      await nextTick()
    } else {
      console.log("⚠️ 오진사례 검색 결과 없음");
      // 검색 결과가 없어도 기존 값 유지 (AI 응답에서 파싱한 값이 있을 수 있음)
    }
  } catch (error) {
    console.error("❌ 오진사례 검색 오류:", error);
    // 오류 발생 시에도 기존 값 유지
  }
}

onMounted(async () => {
  // URL 쿼리 파라미터로 상담 모달 열기
  const route = useRoute()
  if (route.query.openConsultation === 'true') {
    showConsultation.value = true
    // 쿼리 파라미터 제거 (히스토리 정리)
    window.history.replaceState({}, '', '/result')
  }
  
  console.log('treatmentList:', treatmentList.value);
  console.log('parsedMisdiagnosis:', parsedMisdiagnosis.value);
  console.log('cancerType:', cancerType.value);
  aiReply.value = sessionStorage.getItem('aiReply') || ''
  cancerType.value = sessionStorage.getItem('cancerType') || ''
  isFallback.value = sessionStorage.getItem('isFallback') === 'true'

  const info = sessionStorage.getItem('cancerInfo')
  try {
    cancerInfo.value = info ? JSON.parse(info) : null
  } catch (e) {
    cancerInfo.value = null
  }

  // 문진 데이터 기반 동의보감 검색 (반드시 실행 - 우선순위 1)
  await fetchDonguibogamFromConsultation()
  
  // 문진 데이터 기반 오진사례 웹 검색 (반드시 실행 - 우선순위 1)
  await fetchMisdiagnosisFromConsultation()

  // 검색 완료 후 반응성 보장을 위해 nextTick 사용
  await nextTick()

  // 의료영상 분석 결과 확인 로그
  console.log("🔍 의료영상 분석 결과 상태:", {
    hasData: !!medicalImageAnalyses.value,
    isArray: Array.isArray(medicalImageAnalyses.value),
    length: medicalImageAnalyses.value?.length || 0,
    data: medicalImageAnalyses.value
  })

  // AI 응답 파싱 (문진 데이터 기반 검색 결과가 없을 때만 보조로 사용)
  if (aiReply.value) {
    console.log("🔍 onMounted에서 AI 응답 파싱 시작 (보조)");
    console.log("🔍 파싱 전 상태 - 동의보감:", parsedDonguibogam.value ? "있음 (" + parsedDonguibogam.value.length + "자)" : "없음", "오진사례:", parsedMisdiagnosis.value ? "있음 (" + parsedMisdiagnosis.value.length + "자)" : "없음");
    parseSections(aiReply.value)
    console.log("✅ 최종 결과 - 동의보감:", parsedDonguibogam.value ? "있음 (" + parsedDonguibogam.value.length + "자)" : "없음", "오진사례:", parsedMisdiagnosis.value ? "있음 (" + parsedMisdiagnosis.value.length + "자)" : "없음");
  }
})

// 테이블 파싱 함수
/* ❌ 원래 있던 코드 (지금 submitForm 구조에서는 불필요) */
// const result = ref('')
// const parsed = ref({
//   symptom: '', case: '', advice: '',
//   cancer: '', cancerInfo: '',
//   cancerStats: []
// })
// const cancerKeywords = ['간암', '위암', '폐암', '유방암', '대장암']

// const parseSections = (text) => { ... }   // ❌ GPT 응답 parsing 불필요

// const fetchCancerInfo = async (site) => { ... }   // ❌ NCC API 다시 호출 불필요 (백엔드가 이미 줌)

const hospitals = ref([])
const selectedHospital = ref(null)
const mapInstance = ref(null)
const markersMap = ref({})
const autoCenterToFirstTreatmentHospitalDone = ref(false)

// 지도 인스턴스가 준비되거나 치료 방법 리스트가 준비될 때마다 자동 시도
watch([mapInstance, filteredTreatmentList], () => {
  tryAutoCenterToFirstTreatmentHospital()
})

const toggleDetail = (place) => {
  if (selectedHospital.value && selectedHospital.value.id === place.id) {
    selectedHospital.value = null
  } else {
    selectedHospital.value = place

    // 지도 중심을 해당 병원으로 이동
    if (mapInstance.value && window.kakao) {
      const position = new window.kakao.maps.LatLng(place.y, place.x)
      mapInstance.value.setCenter(position)
      mapInstance.value.setLevel(3) // 줌 레벨 조정

      // 해당 병원의 마커에 인포윈도우 표시
      const marker = markersMap.value[place.id]
      if (marker && marker.infowindow) {
        marker.infowindow.open(mapInstance.value, marker.marker)
      }
    }
  }
}
const showDetail = (place) => {
  selectedHospital.value = place
}

// 병원 이름에서 부서/센터 이름 제거 (표시용)
const getShortHospitalName = (fullName) => {
  if (!fullName) return ''

  // 병원명과 부서명을 구분하는 패턴
  const patterns = [
    / 이식센터$/,
    / 소화기내과$/,
    / 간담췌외과$/,
    / 간센터$/,
    / 암센터$/,
    / 종양내과$/,
    / 혈액종양내과$/,
    / 외과$/,
    / 내과$/,
    / 정형외과$/,
    / 신경외과$/,
    / 비뇨기과$/,
    / 산부인과$/,
    / 안과$/,
    / 이비인후과$/,
    / 피부과$/,
    / 성형외과$/,
    / 재활의학과$/,
    / 마취통증의학과$/,
    / 영상의학과$/,
    / 방사선종양학과$/,
    / 진단검사의학과$/,
    / 병리과$/,
    / 응급의학과$/,
    / 가정의학과$/,
    / 예방의학과$/,
    / 직업환경의학과$/,
    / 핵의학과$/,
    / 정신건강의학과$/
  ]

  let shortName = fullName.trim()

  // 패턴 매칭으로 부서명 제거
  for (const pattern of patterns) {
    shortName = shortName.replace(pattern, '')
  }

  return shortName.trim()
}

// 병원명으로 검색하여 지도에 표시
// 병원 예약 기능
const openHospitalReservation = (hospitalName, department = '') => {
  if (!hospitalName || !hospitalName.trim()) {
    alert('병원명 정보가 없습니다.')
    return
  }
  
  // 병원명 정리
  const cleanHospitalName = hospitalName.trim()
  
  // 주요 병원 예약 시스템 링크 매핑 (메인 페이지로 이동하여 예약 메뉴 이용)
  const hospitalReservationLinks = {
    '서울대학교병원': 'https://www.snuh.org/main.do',
    '서울대학교': 'https://www.snuh.org/main.do',
    '서울대': 'https://www.snuh.org/main.do',
    'SNUH': 'https://www.snuh.org/main.do',
    '삼성서울병원': 'https://www.samsunghospital.com/',
    '삼성서울': 'https://www.samsunghospital.com/',
    '아산병원': 'https://www.amc.seoul.kr/asan/main.do',
    '아산': 'https://www.amc.seoul.kr/asan/main.do',
    '세브란스병원': 'https://sev.severance.healthcare/online/online.do?insttCode=2',
    '세브란스': 'https://sev.severance.healthcare/online/online.do?insttCode=2',
    '연세대학교병원': 'https://sev.severance.healthcare/online/online.do?insttCode=2',
    '연세대학교': 'https://sev.severance.healthcare/online/online.do?insttCode=2',
    '연세대': 'https://sev.severance.healthcare/online/online.do?insttCode=2',
    '가톨릭의대': 'https://www.cmcseoul.or.kr/cmc/main.do',
    '가톨릭': 'https://www.cmcseoul.or.kr/cmc/main.do',
    '한양대학교병원': 'https://www.hyumc.com/hyumc/main.do',
    '한양대': 'https://www.hyumc.com/hyumc/main.do',
    '고려대학교병원': 'https://www.kumc.or.kr/kumc/main.do',
    '고려대': 'https://www.kumc.or.kr/kumc/main.do',
    '분당서울대병원': 'https://www.snubh.org/',
    '분당서울대': 'https://www.snubh.org/',
    '국립암센터': 'https://www.ncc.re.kr/main.ncc?uri=main',
    '국립암': 'https://www.ncc.re.kr/main.ncc?uri=main',
    '국립중앙의료원': 'https://www.nhimc.or.kr/main.do',
    '국립중앙': 'https://www.nhimc.or.kr/main.do'
  }
  
  // 병원명 매칭 시도 (부분 일치 포함)
  let reservationUrl = null
  for (const [key, url] of Object.entries(hospitalReservationLinks)) {
    if (cleanHospitalName.includes(key) || key.includes(cleanHospitalName)) {
      reservationUrl = url
      break
    }
  }
  
  if (reservationUrl) {
    // 예약 페이지로 이동 (새 탭에서 열기)
    const newWindow = window.open(reservationUrl, '_blank')
    
    // 페이지 로드 실패 감지 (5초 후 체크)
    setTimeout(() => {
      try {
        // 새 창이 닫혔거나 에러가 발생한 경우
        if (newWindow && (newWindow.closed || !newWindow.location)) {
          console.warn(`⚠️ ${cleanHospitalName} 예약 페이지 접근 실패, 검색으로 대체`)
          // 검색으로 대체
          const searchQuery = encodeURIComponent(`${cleanHospitalName} ${department || ''} 예약`.trim())
          const searchUrl = `https://www.google.com/search?q=${searchQuery}`
          window.open(searchUrl, '_blank')
        }
      } catch (e) {
        // cross-origin 오류는 무시 (정상적인 경우)
        console.log(`✅ ${cleanHospitalName} 예약 페이지 열기: ${reservationUrl}`)
      }
    }, 5000)
    
    console.log(`✅ ${cleanHospitalName} 예약 페이지 열기: ${reservationUrl}`)
  } else {
    // 예약 링크가 없으면 병원명으로 검색
    const searchQuery = encodeURIComponent(`${cleanHospitalName} ${department || ''} 예약`.trim())
    const searchUrl = `https://www.google.com/search?q=${searchQuery}`
    window.open(searchUrl, '_blank')
    console.log(`🔍 ${cleanHospitalName} 예약 정보 검색: ${searchUrl}`)
  }
}

const searchAndShowHospital = (fullHospitalName, shortHospitalName = null) => {
  if (!window.kakao || !mapInstance.value) {
    alert('지도 기능을 먼저 활성화해주세요. (암 관련 진단 결과가 있어야 합니다)')
    return
  }

  // 짧은 이름이 제공되지 않으면 전체 이름에서 추출
  const shortName = shortHospitalName || getShortHospitalName(fullHospitalName)

  console.log(`🔍 병원 검색 시작:`)
  console.log(`   - 원본: ${fullHospitalName}`)
  console.log(`   - 짧은 이름: ${shortName}`)

  const ps = new window.kakao.maps.services.Places()

  // 검색 성공 시 처리 함수
  const handleSearchSuccess = (place, searchedName) => {
    console.log(`✅ "${searchedName}"로 검색 성공:`, place)

    // 지도 중심 이동
    const position = new window.kakao.maps.LatLng(place.y, place.x)
    mapInstance.value.setCenter(position)
    mapInstance.value.setLevel(3)

    // 기존 마커가 있으면 사용, 없으면 새로 생성
    let markerData = markersMap.value[place.id]

    if (!markerData) {
      // 새 마커 생성
      const marker = new window.kakao.maps.Marker({
        map: mapInstance.value,
        position: position
      })

      const content = `
        <div style="padding:12px 15px; font-size:14px; font-weight:600; background: white; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.15); min-width: 200px;">
          <div style="color: #dc2626; margin-bottom: 5px;">🏥 ${place.place_name}</div>
          <div style="font-weight:normal; font-size:12px; color:#666; line-height: 1.4;">
            📍 ${place.road_address_name || place.address_name}
          </div>
          ${place.phone ? `<div style="font-weight:normal; font-size:12px; color:#666; margin-top: 4px;">📞 ${place.phone}</div>` : ''}
          <div style="margin-top: 8px; font-size: 11px; color: #dc2626; font-weight: 600;">
            ⭐ 추천 전문 병원
          </div>
        </div>`

      const infowindow = new window.kakao.maps.InfoWindow({
        content: content,
        removable: true
      })

      // 마커 저장
      markersMap.value[place.id] = {
        marker: marker,
        infowindow: infowindow,
        place: place
      }

      // 마커 클릭 이벤트
      window.kakao.maps.event.addListener(marker, 'click', () => {
        Object.values(markersMap.value).forEach(item => {
          item.infowindow.close()
        })
        infowindow.open(mapInstance.value, marker)
        selectedHospital.value = place
      })

      markerData = markersMap.value[place.id]
    }

    // 인포윈도우 열기
    Object.values(markersMap.value).forEach(item => {
      item.infowindow.close()
    })
    markerData.infowindow.open(mapInstance.value, markerData.marker)

    // 병원 리스트에 추가 (중복 방지)
    if (!hospitals.value.find(h => h.id === place.id)) {
      hospitals.value.unshift(place) // 맨 앞에 추가
    }

    // 선택된 병원으로 설정
    selectedHospital.value = place

    // 지도 영역으로 스크롤 (알림 제거, 바로 표시)
    const mapElement = document.getElementById('map')
    if (mapElement) {
      mapElement.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  }

  // 1차 검색: 짧은 이름으로 검색 (예: "서울아산병원")
  ps.keywordSearch(shortName, (data, status) => {
    if (status === window.kakao.maps.services.Status.OK && data.length > 0) {
      // 짧은 이름으로 검색 성공
      handleSearchSuccess(data[0], shortName)
    } else {
      console.log(`⚠️ "${shortName}" 검색 실패, 전체 이름으로 재시도...`)

      // 2차 검색: 전체 이름으로 재시도 (예: "서울아산병원 이식센터")
      ps.keywordSearch(fullHospitalName, (data2, status2) => {
        if (status2 === window.kakao.maps.services.Status.OK && data2.length > 0) {
          // 전체 이름으로 검색 성공
          handleSearchSuccess(data2[0], fullHospitalName)
        } else {
          console.log(`⚠️ "${fullHospitalName}" 검색도 실패, 병원명만으로 재시도...`)

          // 3차 검색: 병원명에서 추가 단어 제거 (예: "서울아산병원")
          const basicName = shortName.replace(/병원.*$/, '병원')

          if (basicName !== shortName) {
            ps.keywordSearch(basicName, (data3, status3) => {
              if (status3 === window.kakao.maps.services.Status.OK && data3.length > 0) {
                // 기본 병원명으로 검색 성공
                handleSearchSuccess(data3[0], basicName)
              } else {
                // 모든 검색 실패
                alert(`❌ "${shortName}" 또는 "${fullHospitalName}" 검색 결과가 없습니다.\n다른 병원을 선택하거나 직접 검색해주세요.`)
              }
            })
          } else {
            // 모든 검색 실패
            alert(`❌ "${shortName}" 또는 "${fullHospitalName}" 검색 결과가 없습니다.\n다른 병원을 선택하거나 직접 검색해주세요.`)
          }
        }
      })
    }
  })
}

onMounted(() => {
  nextTick(() => {
    const kakao = window.kakao
    if (!kakao || !cancerType.value) {
      console.warn("⚠️ kakao 객체 또는 암 종류 없음");
      return;
    }

    window.kakao.maps.load(() => {
      const mapContainer = document.getElementById('map');
      if (!mapContainer) {
        console.error("❌ #map 요소가 아직 존재하지 않음");
        return;
      }

      const mapOption = {
        center: new kakao.maps.LatLng(37.5665, 126.9780),
        level: 4
      };
      const map = new kakao.maps.Map(mapContainer, mapOption);
      mapInstance.value = map; // 지도 인스턴스 저장
      const ps = new kakao.maps.services.Places();

      if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
          (position) => {
            const lat = position.coords.latitude;
            const lng = position.coords.longitude;
            const loc = new kakao.maps.LatLng(lat, lng);

            console.log("📍 현재 위치:", lat, lng);

            const searchKeyword = `${cancerType.value} 병원`;
            console.log("🔍 검색 키워드:", searchKeyword);

            ps.keywordSearch(
              searchKeyword,
              (data, status, pagination) => {
                console.log("📡 검색 응답 상태:", status);
                if (status === kakao.maps.services.Status.OK) {
                  console.log("✅ 검색 성공:", data);
                  hospitals.value = data;

                  const first = data[0]
                  if (first) {
                    const firstLoc = new kakao.maps.LatLng(first.y, first.x)
                    map.setLevel(3)
                    map.setCenter(firstLoc)
                  }

                  data.forEach((place, index) => {
                    const position = new kakao.maps.LatLng(place.y, place.x);
                    const marker = new kakao.maps.Marker({
                      map,
                      position
                    });

                    const content = `
                      <div style="padding:12px 15px; font-size:14px; font-weight:600; background: white; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.15); min-width: 200px;">
                        <div style="color: #16a34a; margin-bottom: 5px;">🏥 ${place.place_name}</div>
                        <div style="font-weight:normal; font-size:12px; color:#666; line-height: 1.4;">
                          📍 ${place.road_address_name || place.address_name}
                        </div>
                        ${place.phone ? `<div style="font-weight:normal; font-size:12px; color:#666; margin-top: 4px;">📞 ${place.phone}</div>` : ''}
                      </div>`;

                    const infowindow = new kakao.maps.InfoWindow({
                      content: content,
                      removable: true
                    });

                    // 마커와 인포윈도우를 맵에 저장
                    markersMap.value[place.id] = {
                      marker: marker,
                      infowindow: infowindow,
                      place: place
                    };

                    // 마커 클릭 시 인포윈도우 열기
                    kakao.maps.event.addListener(marker, 'click', () => {
                      // 다른 인포윈도우 모두 닫기
                      Object.values(markersMap.value).forEach(item => {
                        item.infowindow.close();
                      });

                      infowindow.open(map, marker);
                      selectedHospital.value = place;
                    });
                  });
                } else if (status === kakao.maps.services.Status.ZERO_RESULT) {
                  console.warn("⚠️ 검색 결과 없음");
                } else if (status === kakao.maps.services.Status.ERROR) {
                  console.error("❌ 서버 오류로 장소 검색 실패");
                } else {
                  console.warn("❗ 기타 검색 실패 사유:", status);
                }
              },
              {
                location: loc,
                radius: 20000,
              }
            );
          },
          (error) => {
            console.error("❌ 위치 정보 가져오기 실패:", error.message);
          }
        );
      } else {
        console.warn("⚠️ 이 브라우저는 geolocation을 지원하지 않습니다.");
      }
    });
  });
});
</script>

<style scoped>
/* ==========================================
   AI Doctor Gold Theme - 전문가 스타일
   ========================================== */

:root {
  --gold-primary: #D4AF37;
  --gold-dark: #B8860B;
  --gold-light: #F5DEB3;
  --gold-accent: #FFD700;
  --bronze: #CD7F32;
  --cream: #FFFEF0;
  --ivory: #FAFAF0;
  --text-dark: #2C1810;
  --text-light: #5C4033;
}

.result-section {
  max-width: 1400px; /* PC 화면 넓게 */
  margin: 40px auto;
  background: linear-gradient(135deg, #FFFEF0 0%, #FAFAF0 100%);
  padding: 40px;
  border-radius: 20px;
  box-shadow:
    0 10px 40px rgba(212, 175, 55, 0.15),
    0 0 0 1px rgba(212, 175, 55, 0.1);
  position: relative;
}

/* 골드 장식 보더 */
.result-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg,
    transparent 0%,
    var(--gold-accent) 20%,
    var(--gold-primary) 50%,
    var(--gold-accent) 80%,
    transparent 100%);
}

/* 반응형: 모바일 */
@media (max-width: 767px) {
  .result-section {
    max-width: 100%;
    margin: 20px 10px;
    padding: 20px;
    border-radius: 15px;
  }
}

/* 반응형: 태블릿 */
@media (min-width: 768px) and (max-width: 1024px) {
  .result-section {
    max-width: 95%;
    padding: 30px;
  }
}

/* 치료 방법 테이블 - 골드 테마 */
.treatment-table {
  border-collapse: collapse;
  margin-top: 15px;
  width: 100%;
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 15px rgba(212, 175, 55, 0.1);
}

.treatment-table th,
.treatment-table td {
  border: 1px solid rgba(212, 175, 55, 0.2);
  padding: 12px 15px;
}

.treatment-table th {
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 100%);
  color: #2C1810;
  font-weight: 700;
  font-size: 14px;
  letter-spacing: 0.5px;
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.3);
}

.treatment-table tbody tr:hover {
  background-color: #FFFEF0;
  transform: scale(1.01);
  transition: all 0.2s ease;
}

/* 모바일 테이블 스크롤 */
@media (max-width: 767px) {
  .treatment-table {
    font-size: 12px;
  }

  .treatment-table th,
  .treatment-table td {
    padding: 8px 6px;
  }
}

/* 병원 링크 - 골드 스타일 */
.reservation-btn {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  color: white;
  border: none;
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3);
}

.reservation-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(16, 185, 129, 0.4);
  background: linear-gradient(135deg, #059669 0%, #047857 100%);
}

.reservation-btn:active {
  transform: translateY(0);
}

.hospital-link {
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 100%);
  border: none;
  color: #2C1810;
  cursor: pointer;
  font-weight: 700;
  text-decoration: none;
  transition: all 0.3s ease;
  padding: 6px 12px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(212, 175, 55, 0.3);
  display: inline-block;
}

.hospital-link:hover {
  background: linear-gradient(135deg, #FFD700 0%, #D4AF37 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(212, 175, 55, 0.5);
}

.hospital-link:active {
  transform: translateY(0);
}

/* 진료과 배지 스타일 */
.department-badge {
  display: inline-block;
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  color: white;
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 700;
  box-shadow: 0 2px 6px rgba(59, 130, 246, 0.3);
  white-space: nowrap;
}

/* 섹션 부제목 */
.section-subtitle {
  color: #64748b;
  font-size: 15px;
  margin-bottom: 25px;
  padding: 12px;
  background: #f8fafc;
  border-left: 3px solid var(--gold-primary);
  border-radius: 6px;
}

.section-subtitle strong {
  color: var(--gold-primary);
  font-weight: 700;
}

/* 서브섹션 헤더 */
.subsection-header {
  color: #1e293b;
  font-size: 18px;
  font-weight: 700;
  margin: 30px 0 15px 0;
  padding-bottom: 10px;
  border-bottom: 3px solid var(--gold-primary);
  display: flex;
  align-items: center;
  gap: 8px;
}

.subsection-header:first-of-type {
  margin-top: 15px;
}

/* 우수 병원 섹션 */
.top-hospitals-section {
  margin-top: 40px;
  padding-top: 30px;
  border-top: 2px dashed var(--gold-primary);
}

.top-hospitals-header {
  margin-bottom: 20px;
  background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%);
  padding: 20px 25px;
  border-radius: 12px;
  box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);
  position: relative;
  overflow: hidden;
}

.top-hospitals-header::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -10%;
  width: 200px;
  height: 200px;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.1) 0%, transparent 70%);
  pointer-events: none;
}

.top-hospitals-title {
  color: white;
  font-size: 20px;
  font-weight: 700;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.header-icon {
  font-size: 24px;
  animation: bounce 2s ease-in-out infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-5px);
  }
}

.header-badge {
  background: rgba(255, 255, 255, 0.25);
  color: white;
  padding: 4px 12px;
  border-radius: 15px;
  font-size: 12px;
  font-weight: 600;
  border: 1px solid rgba(255, 255, 255, 0.3);
  backdrop-filter: blur(10px);
}

.top-hospitals-intro {
  background: linear-gradient(135deg, #FFF8DC 0%, #FFE4B5 100%);
  padding: 15px 20px;
  border-radius: 10px;
  border: 2px solid #FFD700;
  margin-bottom: 20px;
}

.intro-text {
  color: #7c2d12;
  font-size: 15px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.badge-excellent {
  display: inline-block;
  background: linear-gradient(135deg, #FFD700 0%, #FFA500 100%);
  color: #7c2d12;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 700;
  box-shadow: 0 2px 8px rgba(255, 215, 0, 0.4);
}

/* 블록 스타일 - 골드 테마 */
.block {
  margin-bottom: 30px;
  background: linear-gradient(135deg, #FFFFFF 0%, #FFFEF0 100%);
  padding: 25px;
  border-left: 6px solid var(--gold-primary);
  border-radius: 15px;
  box-shadow: 0 4px 15px rgba(212, 175, 55, 0.08);
  position: relative;
  overflow: hidden;
}

.block::after {
  content: '';
  position: absolute;
  top: 0;
  right: 0;
  width: 100px;
  height: 100px;
  background: radial-gradient(circle, rgba(212, 175, 55, 0.05) 0%, transparent 70%);
  pointer-events: none;
}

.block h3 {
  margin-bottom: 20px;
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 50%, #D4AF37 100%);
  color: #1a1a1a;
  font-size: 20px;
  font-weight: 700;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px 24px;
  border-radius: 12px;
  box-shadow:
    0 3px 12px rgba(212, 175, 55, 0.3),
    inset 0 1px 2px rgba(255, 255, 255, 0.4);
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
  margin-left: -25px;
  margin-right: -25px;
  margin-top: -25px;
}

/* 모바일 블록 */
@media (max-width: 767px) {
  .block {
    padding: 18px;
    margin-bottom: 20px;
  }

  .block h3 {
    font-size: 18px;
    padding: 12px 18px;
    margin-left: -18px;
    margin-right: -18px;
    margin-top: -18px;
  }
}

/* 암 정보 블록 */
.cancer-block {
  border-left-color: #B8860B;
  background: linear-gradient(135deg, #FFF8E7 0%, #FFFACD 100%);
  box-shadow: 0 4px 20px rgba(184, 134, 11, 0.15);
}

/* 동의보감 블록 */
.donguibogam-block {
  border-left-color: #CD7F32;
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8DC 100%);
  box-shadow: 0 4px 20px rgba(205, 127, 50, 0.12);
}

.donguibogam-content {
  line-height: 1.9;
  color: #5C4033;
  font-size: 15px;
}

/* 오진 사례 블록 */
.misdiagnosis-block {
  border-left-color: #DAA520;
  background: linear-gradient(135deg, #FFF9E6 0%, #FFFAED 100%);
  box-shadow: 0 4px 20px rgba(218, 165, 32, 0.12);
  text-align: left;
}

.misdiagnosis-block h3 {
  text-align: left;
}

.misdiagnosis-content-block {
  text-align: left;
  line-height: 1.9;
  color: #5C4033;
  font-size: 15px;
}

.misdiagnosis-content-block * {
  text-align: left !important;
}

.misdiagnosis-content-block p,
.misdiagnosis-content-block div,
.misdiagnosis-content-block ul,
.misdiagnosis-content-block ol,
.misdiagnosis-content-block li {
  text-align: left !important;
}

/* 노트 및 링크 - 골드 테마 */
.note {
  margin-top: 15px;
  font-size: 14px;
  color: var(--text-light);
  padding: 12px;
  background: rgba(212, 175, 55, 0.05);
  border-radius: 8px;
  border-left: 3px solid var(--gold-primary);
}

.link {
  color: var(--gold-dark);
  text-decoration: none;
  font-weight: 600;
  border-bottom: 2px solid var(--gold-accent);
  transition: all 0.3s ease;
}

.link:hover {
  color: var(--gold-accent);
  border-bottom-color: var(--gold-dark);
}

pre {
  white-space: pre-wrap;
  word-break: break-word;
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8E7 100%);
  padding: 20px;
  border-radius: 12px;
  border: 1px solid rgba(212, 175, 55, 0.2);
  color: var(--text-dark);
}

/* 지도 - 골드 프레임 */
#map {
  width: 100%;
  height: 500px; /* PC에서 더 크게 */
  border: 3px solid var(--gold-primary);
  border-radius: 15px;
  margin-bottom: 20px;
  box-shadow: 0 8px 25px rgba(212, 175, 55, 0.2);
  overflow: hidden;
}

@media (max-width: 767px) {
  #map {
    height: 350px;
    border-width: 2px;
  }
}

/* 병원 리스트 - 골드 스타일 */
.hospital-list-item {
  margin-bottom: 16px;
}

.hospital-item {
  background: linear-gradient(135deg, #FFFFFF 0%, #FFFEF0 100%);
  border: 2px solid rgba(212, 175, 55, 0.3);
  padding: 18px;
  border-radius: 15px;
  transition: all 0.3s ease;
  cursor: pointer;
  position: relative;
  box-shadow: 0 3px 10px rgba(212, 175, 55, 0.1);
}

.hospital-item::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
  background: linear-gradient(180deg, var(--gold-accent) 0%, var(--gold-primary) 100%);
  border-radius: 15px 0 0 15px;
}

.hospital-item:hover {
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8E7 100%);
  border-color: var(--gold-primary);
  transform: translateY(-3px);
  box-shadow: 0 6px 20px rgba(212, 175, 55, 0.25);
}

.hospital-item.active {
  background: linear-gradient(135deg, #FFF8E7 0%, #FFFACD 100%);
  border-color: var(--gold-accent);
  border-width: 3px;
  box-shadow: 0 8px 25px rgba(212, 175, 55, 0.35);
}

.hospital-number {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  background: linear-gradient(135deg, var(--gold-primary) 0%, var(--gold-accent) 100%);
  color: var(--text-dark);
  border-radius: 50%;
  font-weight: 800;
  font-size: 15px;
  margin-right: 14px;
  flex-shrink: 0;
  box-shadow: 0 3px 10px rgba(212, 175, 55, 0.4);
}

@media (max-width: 767px) {
  .hospital-item {
    padding: 14px;
  }

  .hospital-number {
    width: 30px;
    height: 30px;
    font-size: 13px;
  }
}

/* 병원 정보 텍스트 - 골드 테마 */
.hospital-name {
  font-size: 17px;
  font-weight: 700;
  color: var(--text-dark);
  margin-bottom: 8px;
}

.hospital-address {
  font-size: 14px;
  color: var(--text-light);
  margin-bottom: 6px;
  line-height: 1.5;
}

.hospital-phone {
  font-size: 14px;
  color: var(--gold-dark);
  font-weight: 600;
  margin-bottom: 6px;
}

.hospital-distance {
  font-size: 13px;
  color: #8B7355;
  font-style: italic;
}

/* 🏥 건강보험심사평가원 병원 카드 스타일 */
.excellent-badge-info {
  display: inline-block;
  margin-left: 10px;
  padding: 4px 10px;
  background: linear-gradient(135deg, #FFD700, #FFA500);
  color: white;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
}

.hospital-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
  margin-top: 16px;
}

.hospital-card {
  background: linear-gradient(135deg, #FFFFFF 0%, #FFFEF0 100%);
  border: 2px solid var(--gold-primary);
  border-radius: 12px;
  padding: 20px;
  transition: all 0.3s ease;
  box-shadow: 0 3px 10px rgba(212, 175, 55, 0.2);
  position: relative;
}

.hospital-card.excellent-hospital {
  background: linear-gradient(135deg, #FFF8DC 0%, #FFE4B5 100%);
  border: 3px solid #FFD700;
  box-shadow: 0 4px 15px rgba(255, 215, 0, 0.4);
}

.hospital-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 6px 20px rgba(212, 175, 55, 0.3);
}

.hospital-card.excellent-hospital:hover {
  box-shadow: 0 8px 25px rgba(255, 215, 0, 0.5);
}

/* 병원 랭킹 배지 */
.hospital-rank {
  position: absolute;
  top: 10px;
  right: 10px;
}

.rank-badge {
  display: inline-block;
  padding: 6px 12px;
  background: linear-gradient(135deg, var(--gold-primary), var(--gold-accent));
  color: white;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 700;
  box-shadow: 0 2px 8px rgba(212, 175, 55, 0.3);
}

.rank-badge.rank-top3 {
  background: linear-gradient(135deg, #FFD700, #FFA500);
  font-size: 14px;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.05);
  }
}

.hospital-header {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
  margin-top: 30px;
  border-bottom: 2px solid var(--gold-light);
  padding-bottom: 12px;
}

.hospital-title-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.hospital-header .hospital-name {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-dark);
  margin: 0;
  flex: 1;
}

/* 우수기관 배지 */
.excellent-badge {
  display: inline-block;
  padding: 5px 12px;
  background: linear-gradient(135deg, #FFD700, #FFA500);
  color: white;
  border-radius: 15px;
  font-size: 12px;
  font-weight: 700;
  box-shadow: 0 2px 8px rgba(255, 215, 0, 0.4);
  animation: shine 2s ease-in-out infinite;
}

@keyframes shine {
  0%, 100% {
    box-shadow: 0 2px 8px rgba(255, 215, 0, 0.4);
  }
  50% {
    box-shadow: 0 2px 12px rgba(255, 215, 0, 0.6), 0 0 15px rgba(255, 215, 0, 0.3);
  }
}

.excellent-grade {
  color: #FF8C00;
  font-weight: 600;
  margin-top: 8px;
  padding: 8px 12px;
  background: linear-gradient(135deg, #FFF8DC, #FFE4B5);
  border-radius: 8px;
  border-left: 4px solid #FFD700;
}

.hospital-specialty {
  background: linear-gradient(135deg, var(--gold-primary), var(--gold-accent));
  color: white;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}

.hospital-info {
  margin-bottom: 16px;
}

.hospital-info p {
  margin: 8px 0;
  font-size: 14px;
  color: var(--text-light);
  line-height: 1.6;
}

.hospital-actions {
  display: flex;
  gap: 10px;
  margin-top: 16px;
}

.btn-map, .btn-call {
  flex: 1;
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  text-align: center;
  text-decoration: none;
  cursor: pointer;
  transition: all 0.3s ease;
  border: none;
}

.btn-map {
  background: linear-gradient(135deg, var(--gold-primary), var(--gold-accent));
  color: white;
}

.btn-map:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(212, 175, 55, 0.4);
}

.btn-call {
  background: linear-gradient(135deg, #34D399, #10B981);
  color: white;
  display: block;
}

.btn-call:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);
}

@media (max-width: 767px) {
  .hospital-cards {
    grid-template-columns: 1fr;
  }

  .hospital-actions {
    flex-direction: column;
  }
}

/* 🏥 국립암센터 간 관련 치료 정보 스타일 */
.liver-treatment-block {
  background: linear-gradient(135deg, #F0FFF4 0%, #E6FFFA 100%);
  border: 3px solid #10B981;
  box-shadow: 0 6px 20px rgba(16, 185, 129, 0.2);
}

.liver-section {
  margin-bottom: 30px;
}

.liver-section:last-of-type {
  margin-bottom: 0;
}

.liver-section-title {
  font-size: 20px;
  font-weight: 700;
  color: #047857;
  margin-bottom: 16px;
  padding-bottom: 10px;
  border-bottom: 3px solid #10B981;
}

.liver-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.liver-card {
  background: white;
  border: 2px solid #10B981;
  border-radius: 12px;
  padding: 20px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.15);
}

.liver-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(16, 185, 129, 0.25);
  border-color: #059669;
}

.liver-card.cancer-drug-card {
  border-color: #DC2626;
  background: linear-gradient(135deg, #FFF5F5 0%, #FEF2F2 100%);
}

.liver-card.cancer-drug-card:hover {
  border-color: #B91C1C;
  box-shadow: 0 8px 20px rgba(220, 38, 38, 0.25);
}

.liver-card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 2px solid #D1FAE5;
}

.liver-card.cancer-drug-card .liver-card-header {
  border-bottom-color: #FEE2E2;
}

.liver-card-header h5 {
  font-size: 18px;
  font-weight: 700;
  color: #065F46;
  margin: 0;
  flex: 1;
}

.liver-card.cancer-drug-card .liver-card-header h5 {
  color: #991B1B;
}

.liver-badge {
  display: inline-block;
  padding: 6px 12px;
  background: linear-gradient(135deg, #10B981, #059669);
  color: white;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 700;
  box-shadow: 0 2px 8px rgba(16, 185, 129, 0.3);
}

.liver-badge.badge-exam {
  background: linear-gradient(135deg, #3B82F6, #2563EB);
}

.liver-badge.badge-procedure {
  background: linear-gradient(135deg, #8B5CF6, #7C3AED);
}

.liver-badge.badge-cancer {
  background: linear-gradient(135deg, #DC2626, #B91C1C);
}

.liver-card-content p {
  margin: 10px 0;
  line-height: 1.6;
  color: #374151;
}

.liver-card-content p:first-child {
  margin-top: 0;
}

.liver-card-content p:last-child {
  margin-bottom: 0;
}

.liver-card-content .text-red-600 {
  color: #DC2626;
  background: #FEF2F2;
  padding: 8px;
  border-radius: 6px;
  border-left: 4px solid #DC2626;
}

.liver-card-content .text-orange-600 {
  color: #EA580C;
  background: #FFF7ED;
  padding: 8px;
  border-radius: 6px;
  border-left: 4px solid #EA580C;
}

@media (max-width: 767px) {
  .liver-cards {
    grid-template-columns: 1fr;
  }

  .liver-section-title {
    font-size: 18px;
  }

  .liver-card-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
}

/* 병원 상세 정보 - 골드 박스 */
.hospital-detail {
  animation: fadeIn 0.4s ease-in-out;
  margin-top: 12px;
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8E7 100%);
  border: 2px solid var(--gold-primary);
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 6px 20px rgba(212, 175, 55, 0.2);
}

.hospital-detail h4 {
  color: var(--gold-dark);
  margin-bottom: 15px;
  font-size: 18px;
  font-weight: 700;
}

.detail-item {
  display: flex;
  gap: 12px;
  padding: 8px 0;
  border-bottom: 1px solid rgba(212, 175, 55, 0.2);
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-label {
  font-weight: 700;
  color: var(--gold-dark);
  min-width: 110px;
}

.detail-value {
  color: var(--text-dark);
  flex: 1;
}

/* 상세 링크 버튼 - 골드 스타일 */
.detail-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 10px 20px;
  background: linear-gradient(135deg, var(--gold-primary) 0%, var(--gold-accent) 100%);
  color: var(--text-dark);
  border-radius: 10px;
  text-decoration: none;
  font-size: 14px;
  font-weight: 700;
  transition: all 0.3s ease;
  box-shadow: 0 3px 10px rgba(212, 175, 55, 0.3);
}

.detail-link:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 15px rgba(212, 175, 55, 0.5);
  background: linear-gradient(135deg, var(--gold-accent) 0%, var(--gold-primary) 100%);
}

.detail-link-route {
  background: linear-gradient(135deg, var(--bronze) 0%, #DAA520 100%);
  color: white;
}

.detail-link-route:hover {
  box-shadow: 0 6px 15px rgba(205, 127, 50, 0.5);
  background: linear-gradient(135deg, #DAA520 0%, var(--bronze) 100%);
}

@media (max-width: 767px) {
  .detail-link {
    padding: 8px 16px;
    font-size: 13px;
  }

  .detail-label {
    min-width: 90px;
    font-size: 13px;
  }
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* Fallback 알림 스타일 */
.fallback-notice {
  margin-bottom: 20px;
}

.fallback-alert {
  background: linear-gradient(135deg, #FFF8DC 0%, #FFE4B5 100%);
  border: 2px solid #B8860B;
  border-radius: 12px;
  padding: 16px 20px;
  box-shadow: 0 4px 15px rgba(184, 134, 11, 0.2);
}

.fallback-title {
  font-size: 18px;
  font-weight: 700;
  color: #B8860B;
  margin-bottom: 8px;
}

.fallback-message {
  font-size: 14px;
  color: #5C4033;
  line-height: 1.6;
  margin: 0;
}

/* 페이지 타이틀 - 골드 프로페셔널 스타일 */
.page-title {
  font-size: 32px;
  font-weight: 800;
  margin-bottom: 30px;
  text-align: center;
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 50%, #D4AF37 100%);
  color: #1a1a1a;
  padding: 20px 40px;
  border-radius: 15px;
  letter-spacing: 1px;
  box-shadow:
    0 4px 15px rgba(212, 175, 55, 0.3),
    inset 0 1px 3px rgba(255, 255, 255, 0.4);
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
}

@media (max-width: 767px) {
  .page-title {
    font-size: 24px;
    margin-bottom: 20px;
    padding: 16px 20px;
  }
}

/* 상세정보 헤딩 */
.detail-heading {
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 50%, #D4AF37 100%);
  color: #1a1a1a;
  padding: 12px 20px;
  border-radius: 10px;
  margin-bottom: 15px;
  font-size: 18px;
  font-weight: 700;
  box-shadow:
    0 3px 10px rgba(212, 175, 55, 0.3),
    inset 0 1px 2px rgba(255, 255, 255, 0.4);
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
}

/* 상담 블록 - 골드 테마 */
.consultation-block {
  border-left-color: var(--bronze);
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8DC 100%);
  box-shadow: 0 4px 20px rgba(205, 127, 50, 0.12);
}

.consultation-btn {
  background: linear-gradient(135deg, var(--gold-primary) 0%, var(--gold-accent) 100%);
  color: var(--text-dark);
  border: none;
  padding: 14px 32px;
  border-radius: 25px;
  font-size: 16px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(212, 175, 55, 0.3);
}

.consultation-btn:hover {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(212, 175, 55, 0.5);
  background: linear-gradient(135deg, var(--gold-accent) 0%, var(--gold-primary) 100%);
}

.consultation-btn:active {
  transform: translateY(-1px);
}

/* 검사 섹션 서브테이블 스타일 */
.test-section {
  margin: 12px 0;
  background: linear-gradient(135deg, #FFFEF9 0%, #FFF9F0 100%);
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(212, 175, 55, 0.1);
}

.test-section.secondary {
  margin-top: 20px;
}

.test-title {
  background: linear-gradient(135deg, #F5EFE6 0%, #E8DCC8 100%);
  color: #5C4033;
  padding: 10px 16px;
  font-weight: 700;
  font-size: 15px;
  border-bottom: 2px solid #D4AF37;
}

.test-table {
  width: 100%;
  border-collapse: collapse;
  background: white;
}

.test-table tr {
  border-bottom: 1px solid #F0E9DC;
}

.test-table tr:last-child {
  border-bottom: none;
}

.test-item {
  padding: 10px 16px;
  color: #444;
  font-size: 14px;
  line-height: 1.6;
}

.test-table tr:hover {
  background: linear-gradient(135deg, #FFFEF9 0%, #FFF9F0 100%);
}

/* 서브섹션 블록 스타일 (질환 확률, 약물, 생활관리 등) */
.subsection-block {
  margin: 16px 0;
  background: linear-gradient(135deg, #FFFEF9 0%, #FFF9F0 100%);
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(212, 175, 55, 0.1);
  border-left: 4px solid #D4AF37;
}

.subsection-block.small {
  margin: 12px 0;
  border-left-width: 3px;
}

.subsection-title {
  background: linear-gradient(135deg, #D4AF37 0%, #F0E68C 100%);
  color: #1a1a1a;
  padding: 12px 18px;
  font-weight: 700;
  font-size: 16px;
  border-bottom: 2px solid #B8860B;
  text-shadow: 0 1px 1px rgba(255, 255, 255, 0.3);
}

.subsection-title.small {
  padding: 10px 16px;
  font-size: 15px;
  background: linear-gradient(135deg, #E8DCC8 0%, #D4C5A0 100%);
  color: #5C4033;
  border-bottom: 2px solid #C4A777;
}

.subsection-table {
  width: 100%;
  border-collapse: collapse;
  background: white;
}

.subsection-table tr {
  border-bottom: 1px solid #F0E9DC;
}

.subsection-table tr:last-child {
  border-bottom: none;
}

.probability-item,
.guide-item {
  padding: 12px 18px;
  color: #444;
  font-size: 14px;
  line-height: 1.7;
}

.probability-item {
  font-weight: 500;
}

.subsection-table tr:hover {
  background: linear-gradient(135deg, #FFFEF9 0%, #FFF9F0 100%);
}

/* PDF 다운로드 버튼 스타일 */
.pdf-download-btn {
  background: linear-gradient(135deg, #8B7355 0%, #A0826D 100%);
  color: white;
  border: none;
  padding: 14px 32px;
  border-radius: 25px;
  font-size: 16px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(139, 115, 85, 0.3);
}

.pdf-download-btn:hover:not(:disabled) {
  transform: translateY(-3px);
  box-shadow: 0 8px 25px rgba(139, 115, 85, 0.5);
  background: linear-gradient(135deg, #A0826D 0%, #8B7355 100%);
}

.pdf-download-btn:active:not(:disabled) {
  transform: translateY(-1px);
}

.pdf-download-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.pdf-download-block {
  background: linear-gradient(135deg, #FFF8DC 0%, #FFFEF0 100%);
  border-left: 4px solid #8B7355;
  padding: 24px;
  margin-bottom: 24px;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(139, 115, 85, 0.12);
}

@media (max-width: 767px) {
  .consultation-btn {
    padding: 12px 24px;
    font-size: 15px;
  }

  .pdf-download-btn {
    padding: 12px 24px;
    font-size: 15px;
  }
}

/* AI 진단 결과 보고서 스타일 - 다른 block과 동일하게 */
.diagnosis-report {
  /* .block 스타일과 동일하므로 추가 스타일 없음 */
}

.report-content {
  /* 다른 block 섹션들과 동일한 스타일 - 추가 패딩/배경 없음 */
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
}

/* AI 진단 결과 보고서 내부 섹션 스타일 */
.donguibogam-section {
  margin-top: 30px;
  padding-top: 25px;
  border-top: 2px solid rgba(212, 175, 55, 0.3);
  text-align: left;
}

.donguibogam-section .subsection-header {
  text-align: left;
}

.donguibogam-content {
  line-height: 1.9;
  color: #5C4033;
  font-size: 15px;
  margin: 15px 0;
  text-align: left;
}

.donguibogam-notice {
  margin-top: 15px;
  padding: 12px;
  background: rgba(255, 215, 0, 0.1);
  border-left: 3px solid #D4AF37;
  border-radius: 6px;
  font-size: 13px;
  color: #856404;
  font-weight: 600;
}

.misdiagnosis-section {
  margin-top: 30px;
  padding-top: 25px;
  border-top: 2px solid rgba(212, 175, 55, 0.3);
  text-align: left;
}

.misdiagnosis-content {
  text-align: left;
  line-height: 1.9;
  color: #5C4033;
  font-size: 15px;
  margin: 15px 0;
}

.misdiagnosis-section .subsection-header {
  color: #DAA520;
  text-align: left;
}

/* 해리슨 진단 섹션 스타일 */
.harrison-section {
  margin-top: 30px;
  padding-top: 25px;
  border-top: 2px solid rgba(212, 175, 55, 0.3);
  text-align: left;
}

.harrison-section .subsection-header {
  color: #2C5F2D;
  text-align: left;
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 20px;
}

.harrison-step {
  margin: 20px 0;
  padding: 15px;
  background: rgba(44, 95, 45, 0.05);
  border-left: 4px solid #2C5F2D;
  border-radius: 8px;
}

.harrison-step-title {
  color: #2C5F2D;
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 10px;
  text-align: left;
}

.harrison-step-content {
  text-align: left;
  line-height: 1.9;
  color: #5C4033;
  font-size: 15px;
  text-align: left;
}

/* 섹션 헤더 스타일 */
.section-header {
  background: linear-gradient(135deg, #F5DEB3 0%, #FFD700 50%, #F5DEB3 100%);
  color: #2C1810;
  padding: 14px 20px;
  margin: 20px 0 15px 0;
  border-radius: 10px;
  font-size: 18px;
  font-weight: 700;
  box-shadow: 0 3px 10px rgba(212, 175, 55, 0.2);
  border-left: 5px solid var(--gold-dark);
}

/* 리스트 아이템 스타일 */
.list-item {
  padding: 10px 15px;
  margin: 8px 0;
  background: rgba(212, 175, 55, 0.05);
  border-left: 3px solid var(--gold-accent);
  border-radius: 6px;
  line-height: 1.7;
}

.list-item.numbered {
  background: rgba(255, 215, 0, 0.08);
}

/* 강조 텍스트 */
.highlight {
  color: var(--gold-dark);
  font-weight: 700;
  background: linear-gradient(180deg, transparent 50%, rgba(255, 215, 0, 0.2) 50%);
}

/* AI 테이블 스타일 */
.ai-table {
  width: 100%;
  max-width: 100%;
  border-collapse: collapse;
  margin: 15px 0;
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 15px rgba(212, 175, 55, 0.15);
  table-layout: auto;
}

.ai-table tr {
  border-bottom: 1px solid rgba(212, 175, 55, 0.2);
}

.ai-table tr:first-child {
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 100%);
  color: #2C1810;
  font-weight: 700;
}

.ai-table tr:hover {
  background: rgba(212, 175, 55, 0.05);
}

.ai-table td {
  padding: 12px 16px;
  text-align: left;
  vertical-align: top;
  word-wrap: break-word;
  word-break: break-word;
  overflow-wrap: break-word;
  white-space: normal;
  max-width: 0;
  min-width: 120px;
}

/* 환자 정보 및 증상 정보 테이블의 첫 번째 열 (라벨)은 고정 너비 */
.ai-table td:first-child {
  width: 25%;
  min-width: 150px;
  max-width: 200px;
  font-weight: 600;
  background: rgba(212, 175, 55, 0.05);
  color: #2C1810;
}

/* 환자 정보 및 증상 정보 테이블의 두 번째 열 (값)은 나머지 공간 사용 */
.ai-table td:not(:first-child) {
  width: auto;
  max-width: none;
}

.ai-table tr:first-child td {
  text-align: center;
  font-weight: 700;
  border-bottom: 3px solid var(--gold-dark);
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 100%);
  word-wrap: normal;
  word-break: normal;
  white-space: nowrap;
  max-width: none;
  min-width: auto;
}

/* 환자 정보 및 증상 정보 테이블 컨테이너 */
.info-table-container {
  width: 100%;
  max-width: 100%;
  margin: 20px 0;
  overflow-x: auto;
}

.info-table-container .info-table {
  width: 100%;
  min-width: 100%;
}

/* 환자 정보 및 증상 정보 테이블의 첫 번째 열 (라벨) 스타일 강화 */
.info-table td:first-child {
  width: 25%;
  min-width: 150px;
  max-width: 200px;
  font-weight: 600;
  background: rgba(212, 175, 55, 0.08);
  color: #2C1810;
  border-right: 2px solid rgba(212, 175, 55, 0.3);
  padding: 14px 18px;
}

/* 환자 정보 및 증상 정보 테이블의 두 번째 열 (값) 스타일 - 긴 텍스트 개행 */
.info-table td:not(:first-child) {
  width: auto;
  max-width: none;
  padding: 14px 18px;
  line-height: 1.8;
}

/* ==========================================
   EMD 라벨 스타일 (RED FLAGS, 증상 계통 분류)
   ========================================== */

.section-block {
  margin: 20px 0;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 3px 15px rgba(212, 175, 55, 0.15);
  border-left: 6px solid var(--gold-primary);
}

.section-block-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 15px;
  font-size: 18px;
  font-weight: 700;
  color: var(--text-dark);
}

.section-block-content {
  text-align: left;
  text-align: left;
  line-height: 1.8;
  color: var(--text-light);
  padding: 12px 0;
}

/* EMD 라벨 기본 스타일 */
.emd-label {
  display: inline-block;
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
}

/* RED FLAGS 라벨 */
.emd-label.emergency {
  background: linear-gradient(135deg, #ff4444 0%, #cc0000 100%);
  color: white;
  border: 2px solid #990000;
  animation: pulse-emergency 2s infinite;
}

.emd-label.safe {
  background: linear-gradient(135deg, #00c851 0%, #007e33 100%);
  color: white;
  border: 2px solid #006025;
}

/* 응급 신호 애니메이션 */
@keyframes pulse-emergency {
  0%, 100% {
    box-shadow: 0 2px 8px rgba(255, 68, 68, 0.4);
    transform: scale(1);
  }
  50% {
    box-shadow: 0 4px 20px rgba(255, 68, 68, 0.8);
    transform: scale(1.05);
  }
}

/* 증상 계통 분류 라벨 */
.emd-label.system-respiratory {
  background: linear-gradient(135deg, #90CAF9 0%, #42A5F5 100%);
  color: white;
  border: 2px solid #1976D2;
}

.emd-label.system-cardio {
  background: linear-gradient(135deg, #EF5350 0%, #E53935 100%);
  color: white;
  border: 2px solid #C62828;
}

.emd-label.system-digestive {
  background: linear-gradient(135deg, #FFF59D 0%, #FBC02D 100%);
  color: #5C4033;
  border: 2px solid #F57F17;
}

.emd-label.system-neuro {
  background: linear-gradient(135deg, #CE93D8 0%, #AB47BC 100%);
  color: white;
  border: 2px solid #7B1FA2;
}

.emd-label.system-endocrine {
  background: linear-gradient(135deg, #A5D6A7 0%, #66BB6A 100%);
  color: white;
  border: 2px solid #2E7D32;
}

.emd-label.system-musculo {
  background: linear-gradient(135deg, #FFAB91 0%, #FF7043 100%);
  color: white;
  border: 2px solid #D84315;
}

.emd-label.system-skin {
  background: linear-gradient(135deg, #FFCC80 0%, #FFA726 100%);
  color: white;
  border: 2px solid #EF6C00;
}

.emd-label.system-urinary {
  background: linear-gradient(135deg, #81C784 0%, #4CAF50 100%);
  color: white;
  border: 2px solid #2E7D32;
}

.emd-label.system-reproductive {
  background: linear-gradient(135deg, #F48FB1 0%, #EC407A 100%);
  color: white;
  border: 2px solid #C2185B;
}

.emd-label.system-other {
  background: linear-gradient(135deg, #B0BEC5 0%, #78909C 100%);
  color: white;
  border: 2px solid #455A64;
}

/* 좌측 정렬 강제 적용 */
.report-content,
.section-block-content,
.diagnosis-report,
.test-section,
.subsection-block,
.list-item,
.ai-table {
  text-align: left !important;
}

@media (max-width: 767px) {
  .section-header {
    font-size: 16px;
    padding: 12px 16px;
  }

  .list-item {
    padding: 8px 12px;
    font-size: 14px;
  }

  .ai-table {
    font-size: 13px;
  }

  .ai-table td {
    padding: 8px 10px;
  }
}
/* 건강검진 결과 섹션 스타일 (AI 진단 보고서 내부) */
.health-check-section {
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  border-left: 4px solid #0284c7;
  border-radius: 10px;
  padding: 20px;
  margin-bottom: 20px;
}

.health-check-subtitle {
  color: #0284c7;
  font-weight: 700;
  font-size: 18px;
  margin-bottom: 15px;
}

.health-check-summary {
  padding: 15px;
}

.info-text {
  color: #334155;
  font-size: 15px;
  line-height: 1.6;
  margin-bottom: 20px;
  font-weight: 600;
}

.health-data-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.health-data-item {
  background: white;
  padding: 16px;
  border-radius: 10px;
  border: 2px solid #e2e8f0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  display: flex;
  flex-direction: column;
  gap: 8px;
  transition: all 0.3s ease;
}

.health-data-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

.health-data-item .label {
  font-weight: 700;
  color: #64748b;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.health-data-item .value {
  font-weight: 700;
  color: #0f172a;
  font-size: 20px;
}

.health-data-item .status {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 700;
  align-self: flex-start;
}

.status-normal {
  background: #dcfce7;
  color: #166534;
}

.status-caution {
  background: #fef3c7;
  color: #92400e;
}

.status-warning {
  background: #fee2e2;
  color: #991b1b;
}

.other-findings {
  background: white;
  padding: 16px;
  border-radius: 10px;
  border: 2px solid #e2e8f0;
  margin-bottom: 15px;
}

.other-findings .label {
  font-weight: 700;
  color: #64748b;
  font-size: 14px;
  display: block;
  margin-bottom: 8px;
}

.other-findings .value {
  color: #334155;
  font-size: 15px;
  line-height: 1.6;
}

/* AI 닥터 전문 분석 스타일 */
.ai-doctor-analysis {
  background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
  border: 2px solid #4ade80;
  border-radius: 10px;
  padding: 20px;
  margin: 20px 0;
}

.ai-analysis-title {
  color: #15803d;
  font-weight: 700;
  font-size: 16px;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid #86efac;
}

.ai-analysis-content {
  color: #166534;
  font-size: 14px;
  line-height: 1.8;
  white-space: pre-wrap;
}

.health-check-notice {
  background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
  border: 2px solid #60a5fa;
  border-radius: 8px;
  padding: 12px 16px;
  color: #1e40af;
  font-weight: 600;
  font-size: 14px;
  text-align: center;
}

/* 의료영상 분석 섹션 스타일 */
.medical-image-section {
  margin-top: 30px;
  padding-top: 25px;
  border-top: 2px solid rgba(212, 175, 55, 0.3);
  text-align: left;
}

.medical-image-section .subsection-header {
  color: #7e22ce;
  text-align: left;
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 20px;
}

.medical-image-summary {
  margin-top: 15px;
}

.medical-image-subtitle {
  color: #7e22ce;
  font-weight: 700;
  font-size: 18px;
  margin-bottom: 15px;
}

.medical-image-summary {
  padding: 15px;
}

.image-preview-container {
  margin: 20px 0;
  text-align: center;
}

.medical-image-preview {
  max-width: 100%;
  max-height: 400px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  border: 3px solid #e9d5ff;
}

.medical-analysis-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.analysis-item {
  background: white;
  padding: 16px;
  border-radius: 10px;
  border: 2px solid #e9d5ff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  display: flex;
  flex-direction: column;
  gap: 8px;
  transition: all 0.3s ease;
}

.analysis-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

.analysis-item.full-width {
  grid-column: 1 / -1;
}

.analysis-item .label {
  font-weight: 700;
  color: #7e22ce;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.analysis-item .value {
  font-weight: 600;
  color: #0f172a;
  font-size: 15px;
  line-height: 1.6;
}

.organ-status-section,
.special-findings-section,
.surrounding-section,
.recommendations-section {
  background: white;
  padding: 18px;
  border-radius: 10px;
  border: 2px solid #e9d5ff;
  margin-bottom: 15px;
}

.subsection-title {
  color: #7e22ce;
  font-weight: 700;
  font-size: 16px;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid #e9d5ff;
}

.organ-status-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.status-item {
  background: #faf5ff;
  padding: 12px;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.status-item.full-width {
  grid-column: 1 / -1;
}

.status-item.abnormalities {
  background: #fef2f2;
  border: 2px solid #fca5a5;
}

.status-item .label {
  font-weight: 700;
  color: #7e22ce;
  font-size: 12px;
  text-transform: uppercase;
}

.status-item .value {
  color: #0f172a;
  font-size: 14px;
  line-height: 1.5;
}

.findings-text,
.recommendations-text {
  color: #334155;
  font-size: 15px;
  line-height: 1.7;
  margin: 0;
}

.recommendations-text {
  color: #dc2626;
  font-weight: 600;
}

.raw-analysis-section {
  background: #f8fafc;
  padding: 16px;
  border-radius: 10px;
  border: 2px solid #cbd5e1;
  margin-bottom: 15px;
}

.raw-analysis-content {
  color: #475569;
  font-size: 14px;
  line-height: 1.8;
  white-space: pre-wrap;
  font-family: 'Courier New', monospace;
}

.medical-image-notice {
  background: linear-gradient(135deg, #fae8ff 0%, #f3e8ff 100%);
  border: 2px solid #c084fc;
  border-radius: 8px;
  padding: 12px 16px;
  color: #7e22ce;
  font-weight: 600;
  font-size: 14px;
  text-align: center;
  margin-top: 20px;
}

/* 의료영상 차트 섹션 스타일 */
.medical-image-chart-section {
  margin-top: 40px;
  padding-top: 25px;
  border-top: 2px solid rgba(212, 175, 55, 0.3);
  text-align: left;
}

.medical-image-chart-section .subsection-header {
  color: #7e22ce;
  text-align: left;
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 20px;
}

.chart-wrapper {
  position: relative;
  width: 100%;
  height: 400px;
  margin: 20px 0;
  padding: 20px;
  background: white;
  border-radius: 12px;
  border: 2px solid rgba(212, 175, 55, 0.3);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.chart-notice {
  background: linear-gradient(135deg, #fae8ff 0%, #f3e8ff 100%);
  border: 2px solid #c084fc;
  border-radius: 8px;
  padding: 12px 16px;
  color: #7e22ce;
  font-weight: 600;
  font-size: 14px;
  text-align: center;
  margin-top: 15px;
}

/* 건강보험심사평가원 의료영상 정보 섹션 */
.hira-imaging-section {
  background: white;
  padding: 18px;
  border-radius: 10px;
  border: 2px solid #e9d5ff;
  margin-bottom: 15px;
}

.hira-imaging-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
  margin-bottom: 15px;
}

.hira-imaging-card {
  background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
  border: 2px solid #86efac;
  border-radius: 10px;
  overflow: hidden;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.hira-imaging-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.12);
}

.hira-card-header {
  background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
  padding: 14px 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.procedure-name {
  color: white;
  font-weight: 700;
  font-size: 16px;
}

.procedure-code {
  background: rgba(255, 255, 255, 0.25);
  color: white;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 600;
}

.hira-card-body {
  padding: 16px;
}

.hira-info-row {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 10px 0;
  border-bottom: 1px solid #d1fae5;
  gap: 12px;
}

.hira-info-row:last-child {
  border-bottom: none;
}

.hira-label {
  font-weight: 700;
  color: #15803d;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  flex-shrink: 0;
  min-width: 80px;
}

.hira-value {
  color: #0f172a;
  font-size: 14px;
  line-height: 1.6;
  text-align: right;
}

.hira-value.cost-value {
  color: #dc2626;
  font-weight: 700;
  font-size: 15px;
}

.hira-imaging-notice {
  background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
  border: 2px solid #86efac;
  border-radius: 8px;
  padding: 10px 14px;
  color: #15803d;
  font-weight: 600;
  font-size: 13px;
  text-align: center;
  margin-top: 10px;
}

/* 건강검진 결과표 PDF 스타일 */
.exam-header {
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  padding: 16px 20px;
  margin-bottom: 20px;
}

.exam-header-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.header-item {
  display: flex;
  gap: 12px;
  align-items: center;
}

.header-label {
  font-weight: 700;
  color: #495057;
  font-size: 14px;
  white-space: nowrap;
}

.header-value {
  font-weight: 600;
  color: #212529;
  font-size: 15px;
}

.health-check-table-container {
  margin-top: 20px;
}

.table-notice {
  font-size: 12px;
  color: #6c757d;
  margin-bottom: 10px;
  font-style: italic;
}

.health-check-table {
  width: 100%;
  border-collapse: collapse;
  border: 2px solid #dee2e6;
  background: white;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.health-check-table thead {
  background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
}

.health-check-table th {
  padding: 14px 12px;
  text-align: center;
  font-weight: 700;
  color: white;
  font-size: 14px;
  border: 1px solid #cbd5e1;
}

.col-category {
  width: 18%;
}

.col-item {
  width: 32%;
}

.col-result {
  width: 32%;
}

.col-judgment {
  width: 18%;
}

.health-check-table tbody tr {
  border-bottom: 1px solid #e5e7eb;
  transition: background-color 0.2s ease;
}

.health-check-table tbody tr:hover {
  background-color: #f9fafb;
}

.category-cell {
  padding: 12px;
  text-align: center;
  font-weight: 700;
  color: #1f2937;
  background: #f3f4f6;
  border: 1px solid #d1d5db;
  vertical-align: middle;
  font-size: 13px;
}

.item-cell {
  padding: 12px 16px;
  color: #374151;
  border: 1px solid #e5e7eb;
  font-size: 13px;
  line-height: 1.5;
}

.result-cell {
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  text-align: left;
  font-size: 14px;
}

.judgment-cell {
  padding: 12px 16px;
  border: 1px solid #e5e7eb;
  text-align: center;
  font-size: 14px;
  font-weight: 600;
  background: #fafafa;
}

.result-value {
  font-weight: 700;
  color: #111827;
  margin-right: 12px;
  font-size: 15px;
}

.result-reference {
  color: #6b7280;
  font-size: 12px;
  margin-right: 12px;
  font-style: italic;
}

.result-normal {
  display: inline-block;
  background: #d1fae5;
  color: #065f46;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 700;
  margin-left: 8px;
}

.result-status {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 11px;
  font-weight: 700;
  margin-left: 8px;
}

.result-status.status-warning {
  background: #fef3c7;
  color: #92400e;
}

.result-status.status-danger {
  background: #fee2e2;
  color: #991b1b;
}

.result-status.status-attention {
  background: #fed7aa;
  color: #9a3412;
}

/* ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */
/* 암검진 및 심뇌혈관질환 섹션 스타일 */
/* ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ */

.cancer-screening-section {
  margin-top: 30px;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  border-left: 4px solid #6366f1;
}

.cancer-screening-title {
  font-size: 1.3rem;
  font-weight: 700;
  color: #1f2937;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.cancer-screening-section .health-check-table {
  margin-bottom: 0;
}

.col-judgment {
  width: 18%;
  background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
  color: white;
  font-weight: 700;
  text-align: center;
  padding: 14px;
  font-size: 14px;
}

/* AI 분석 자동 생성 관련 스타일 */
.loading-analysis {
  padding: 40px 20px;
  text-align: center;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #f3f4f6;
  border-top: 4px solid #48bb78;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-text {
  font-size: 1.1rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 8px;
}

.loading-subtext {
  font-size: 0.9rem;
  color: #718096;
}

.auto-analysis-prompt {
  padding: 40px 20px;
  text-align: center;
  background: #f7fafc;
  border-radius: 12px;
  border: 2px solid #48bb78;
}

.prompt-title {
  font-size: 1.2rem;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 12px;
}

.prompt-message {
  font-size: 1rem;
  color: #4a5568;
  margin-bottom: 24px;
}

.generate-analysis-btn {
  padding: 14px 28px;
  background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(72, 187, 120, 0.3);
}

.generate-analysis-btn:hover {
  background: linear-gradient(135deg, #38a169 0%, #2f855a 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(72, 187, 120, 0.4);
}

.generate-analysis-btn:active {
  transform: translateY(0);
}

/* 반응형 테이블 */
@media (max-width: 768px) {
  .health-check-table {
    font-size: 12px;
  }

  .health-check-table th,
  .health-check-table td {
    padding: 8px 6px;
  }

  .result-value {
    font-size: 13px;
  }

  .result-reference {
    display: block;
    margin-top: 4px;
  }
}
</style>
