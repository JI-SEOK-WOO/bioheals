<template>
  <div class="form-page-wrapper">
    <!-- 왼쪽 가이드 (비움: 하단으로 이동) -->
    <aside class="left-sidebar hidden md:block"></aside>

    <!-- 중앙 + 오른쪽 영역 -->
    <div class="main-content">
      <!-- 문진 폼 -->
      <section class="form-section">
      <h2 class="form-page-title">✨ AI 증상 문진 ✨</h2>

      <!-- 최근 문진 이력 자동 입력 안내 -->
      <div v-if="recentConsultationLoaded" class="recent-consultation-notice">
        <span class="notice-icon">📋</span>
        <span class="notice-text">최근 문진 이력을 자동으로 불러왔습니다. 정보를 확인하고 수정해주세요.</span>
      </div>

      <!-- 가이드 섹션 (하단 이동) -->
      <div class="guide-block-inline">
        <div class="guide-section">
          <div class="guide-header" @click="toggleReferenceGuide">
            <h4 class="guide-title">📋 문진 작성 전 참고사항</h4>
            <span class="accordion-icon" :class="{ 'expanded': isReferenceGuideOpen }">▼</span>
          </div>
          <div class="guide-content" :class="{ 'expanded': isReferenceGuideOpen }">
            <ul class="list-disc pl-4 space-y-3">
              <li>증상은 짧고 명확하게 적어주세요 (예: 두통, 복부 통증 등).</li>
              <li>동반 증상(발열, 구토 등)도 함께 적어주세요.</li>
              <li>최근 복용 중인 약이나 수술 이력도 기록하면 정확도가 높아집니다.</li>
              <li>감염 노출이나 여행 이력이 있으면 꼭 작성해주세요.</li>
            </ul>
            <div class="info-box">
              <p class="text-sm">
                💡 간단한 문진이라도, 정확히 작성할수록 AI 예측 정확도가 올라갑니다!
              </p>
            </div>
          </div>
        </div>

        <div class="guide-section">
          <div class="guide-header" @click="toggleAIGuide">
            <h4 class="guide-title">🤖 AI 문진 활용법</h4>
            <span class="accordion-icon" :class="{ 'expanded': isAIGuideOpen }">▼</span>
          </div>
          <div class="guide-content" :class="{ 'expanded': isAIGuideOpen }">
            <ul class="list-disc pl-4 space-y-3">
              <li>AI가 제시하는 질병은 참고용입니다. 최종 진단은 의사에게 받으세요.</li>
              <li>치료 가이드와 병원 찾기 메뉴를 함께 이용해 보세요.</li>
              <li>오진 가능성 있는 경우, 별도 안내가 표시됩니다.</li>
              <li>빠른 대응이 필요한 증상이면 즉시 응급실 방문을 권장합니다.</li>
            </ul>
          </div>
        </div>
      </div>

      <!-- 기본 정보 -->
      <div class="form-item">
        <label for="name">이름</label>
        <input
          v-model="form.name"
          id="name"
          type="text"
          placeholder="이름을 입력하세요"
        />
      </div>

      <div class="form-item">
        <label for="birthdate">생년월일</label>
        <div class="birthdate-input-wrapper">
          <input
            ref="yearInput"
            v-model="birthYear"
            @input="handleYearInput"
            type="text"
            placeholder="YYYY"
            maxlength="4"
            class="birth-input birth-year"
          />
          <span class="birth-separator">-</span>
          <input
            ref="monthInput"
            v-model="birthMonth"
            @input="handleMonthInput"
            type="text"
            placeholder="MM"
            maxlength="2"
            class="birth-input birth-month"
          />
          <span class="birth-separator">-</span>
          <input
            ref="dayInput"
            v-model="birthDay"
            @input="handleDayInput"
            type="text"
            placeholder="DD"
            maxlength="2"
            class="birth-input birth-day"
          />
        </div>
      </div>

      <div class="form-item">
        <label for="gender">성별</label>
        <select v-model="form.gender" id="gender">
          <option disabled value="">선택하세요</option>
          <option value="남성">남성</option>
          <option value="여성">여성</option>
        </select>
      </div>

      <div class="form-item">
        <label for="phone">연락처</label>
        <input
          v-model="form.phone"
          @input="formatPhoneNumber"
          id="phone"
          type="tel"
          placeholder="010-0000-0000"
          maxlength="13"
        />
      </div>

      <div class="form-item">
        <label for="address">주소</label>
        <div class="address-input-wrapper">
          <input
            v-model="form.address"
            id="address"
            type="text"
            placeholder="돋보기 버튼을 클릭하여 주소를 검색하세요"
            readonly
          />
          <button type="button" class="address-search-btn" @click="openAddressSearch" title="주소 검색">
            🔍
          </button>
        </div>
      </div>

      <div class="form-item">
        <label for="addressDetail">상세주소</label>
        <input
          v-model="form.addressDetail"
          id="addressDetail"
          type="text"
          placeholder="상세주소를 입력하세요 (예: 101동 202호)"
        />
      </div>

      <!-- 2단 콤보박스: 부위 선택 -->
      <div class="form-item">
        <label>대략적인 부위</label>
        <select v-model="selectedArea">
          <option disabled value="">선택하세요</option>
          <option v-for="(subs, area) in areaMap" :key="area" :value="area">{{ area }}</option>
        </select>
      </div>

      <div class="form-item" v-if="selectedArea">
        <label>구체적인 부위</label>
        <select v-model="selectedDetail">
          <option disabled value="">선택하세요</option>
          <option v-for="part in areaMap[selectedArea]" :key="part" :value="part">{{ part }}</option>
        </select>
      </div>

      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <!-- 🏥 건강검진 결과서 업로드 섹션 (5개) -->
      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <div class="section-divider"></div>
      <div class="section-header" @click="toggleSection('healthCheck')">
        <span class="section-title">🏥 건강검진 결과서 업로드 (5가지) {{ expandedSections.healthCheck ? '▼' : '▶' }}</span>
        <span class="section-optional">선택</span>
      </div>

      <div v-if="expandedSections.healthCheck" class="section-content">
        <div class="health-check-upload-area">
          <div class="upload-description">
            <p class="info-text">💡 건강검진 결과서 PDF를 유형별로 업로드하시면, AI가 자동으로 분석하여 데이터베이스에 저장합니다.</p>
            <p class="supported-formats">지원 형식: PDF (최대 10MB)</p>
          </div>

          <!-- 5개 건강검진 카드 -->
          <div class="health-check-cards-grid">
            <HealthCheckUploadCard
              title="일반건강검진"
              icon="📋"
              examType="general"
              :resultData="healthCheckResults.general"
              @upload="handleHealthCheckCardUpload"
              @reset="handleHealthCheckCardReset"
            />

            <HealthCheckUploadCard
              title="위암검진"
              icon="🔍"
              examType="stomach"
              :resultData="healthCheckResults.stomach"
              @upload="handleHealthCheckCardUpload"
              @reset="handleHealthCheckCardReset"
            />

            <HealthCheckUploadCard
              title="간암검진"
              icon="🫀"
              examType="liver"
              :resultData="healthCheckResults.liver"
              @upload="handleHealthCheckCardUpload"
              @reset="handleHealthCheckCardReset"
            />

            <HealthCheckUploadCard
              title="대장암검진"
              icon="🩺"
              examType="colon"
              :resultData="healthCheckResults.colon"
              @upload="handleHealthCheckCardUpload"
              @reset="handleHealthCheckCardReset"
            />

            <HealthCheckUploadCard
              title="심뇌혈관질환 위험평가"
              icon="❤️"
              examType="cardiovascular"
              :resultData="healthCheckResults.cardiovascular"
              @upload="handleHealthCheckCardUpload"
              @reset="handleHealthCheckCardReset"
            />
          </div>
        </div>
      </div>

      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <!-- 🖼️ 의료영상 업로드 섹션 -->
      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <div class="section-divider"></div>
      <div class="section-header" @click="toggleSection('medicalImage')">
        <span class="section-title">🖼️ 의료영상 업로드 {{ expandedSections.medicalImage ? '▼' : '▶' }}</span>
        <span class="section-optional">선택</span>
      </div>

      <div v-if="expandedSections.medicalImage" class="section-content">
        <!-- 실패한 파일 전체 재시도 버튼 -->
        <div v-if="medicalImageFiles.some(f => f.error && f.retryable)" class="retry-all-container">
          <button type="button" class="retry-all-btn" @click="retryAllFailedMedicalImages">
            🔄 실패한 파일 모두 재시도 ({{ medicalImageFiles.filter(f => f.error && f.retryable).length }}개)
          </button>
        </div>
        
        <div class="medical-image-upload-area">
          <div class="upload-description">
            <p class="info-text">💡 X-Ray, CT, MRI 등 의료영상이 있으면 AI가 더 정확한 진단을 제공합니다.</p>
            <p class="supported-formats">지원 형식: JPG, PNG, WebP, DCM (DICOM) - 최대 20개 파일, 각 10MB 이하</p>
          </div>

          <div class="upload-button-wrapper">
            <input
              ref="medicalImageFileInput"
              type="file"
              accept="image/jpeg,image/png,image/webp,image/*,.dcm,.dicom,application/dicom"
              @change="handleMedicalImageUpload"
              multiple
              style="display: none"
            />
            <button type="button" class="upload-button" @click="triggerMedicalImageFileInput">
              📂 파일 선택 (JPG, PNG, WebP, DCM) - 최대 20개
            </button>
          </div>

          <!-- 업로드 진행 상태 -->
          <div v-if="uploadingMedicalImages > 0" class="upload-progress-summary">
            <span class="spinner">⏳</span> {{ uploadingMedicalImages }}개 파일 AI 분석 중...
          </div>

          <!-- 업로드된 파일들 정보 표시 -->
          <div v-if="medicalImageFiles.length > 0" class="uploaded-files-container">
            <div v-for="(fileData, index) in medicalImageFiles" :key="index" class="uploaded-file-item">
              <div class="file-header">
                <div class="file-name">
                  <span class="file-icon">🖼️</span>
                  <span>{{ fileData.file.name }}</span>
                  <span v-if="fileData.uploading" class="file-status uploading">⏳ 분석 중...</span>
                  <span v-else-if="fileData.data" class="file-status completed">✅ 완료</span>
                  <span v-else-if="fileData.error" class="file-status error">❌ 실패</span>
                </div>
                <button type="button" class="remove-file-btn" @click="removeMedicalImageFile(index)">✕</button>
              </div>

              <!-- 촬영날짜 입력 필드 -->
              <div class="shooting-date-input-wrapper">
                <label :for="`shooting-date-${index}`" class="shooting-date-label">📅 촬영날짜:</label>
                <input
                  :id="`shooting-date-${index}`"
                  v-model="fileData.shooting_date"
                  type="date"
                  class="shooting-date-input"
                  :max="new Date().toISOString().split('T')[0]"
                  @change="updateShootingDate(index, fileData.shooting_date)"
                />
              </div>

              <!-- 파일 업로드 완료 메시지 (AI 분석은 "AI 진단 받기" 시 수행) -->
              <div v-if="fileData.data && !fileData.data.analysis" class="medical-image-upload-info">
                <p class="upload-info-text">ℹ️ 파일 업로드 완료. AI 분석은 "AI 진단 받기" 버튼 클릭 시 수행됩니다.</p>
              </div>

              <!-- 에러 메시지 표시 -->
              <div v-if="fileData.error" class="upload-error">
                <p>❌ {{ fileData.error }}</p>
                <button 
                  v-if="fileData.retryable" 
                  type="button" 
                  class="retry-btn" 
                  @click="retryFailedMedicalImage(index)"
                  :disabled="fileData.uploading"
                >
                  {{ fileData.uploading ? '⏳ 재시도 중...' : '🔄 재시도' }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <!-- 1️⃣ 증상 기술 섹션 -->
      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <div class="section-divider"></div>
      <div class="section-header" @click="toggleSection('symptom')">
        <span class="section-title">1️⃣ 증상 기술 {{ expandedSections.symptom ? '▼' : '▶' }}</span>
        <span class="section-required">필수</span>
      </div>

      <div v-if="expandedSections.symptom" class="section-content">
        <div class="form-item">
          <label for="main_symptom">주요 증상 *</label>
          <input v-model="form.main_symptom" id="main_symptom" placeholder="예: 두통, 복부 통증, 기침 등" required />
        </div>

        <div class="form-item">
          <label for="started_when">언제부터 시작되었나요? *</label>
          <input v-model="form.started_when" id="started_when" placeholder="예: 3일 전부터, 1주일 전부터" />
        </div>

        <div class="form-item">
          <label for="onset_type">증상 시작 방식</label>
          <select v-model="form.onset_type" id="onset_type">
            <option disabled value="">선택하세요</option>
            <option value="갑자기">갑자기 시작됨</option>
            <option value="서서히">서서히 시작됨</option>
          </select>
        </div>

        <div class="form-item">
          <label for="aggravating_factors">악화 요인</label>
          <input v-model="form.aggravating_factors" id="aggravating_factors" placeholder="예: 움직일 때, 식사 후, 밤에" />
        </div>

        <div class="form-item">
          <label for="relieving_factors">완화 요인</label>
          <input v-model="form.relieving_factors" id="relieving_factors" placeholder="예: 휴식 시, 약 복용 후" />
        </div>

        <div class="form-item">
          <label for="pain_intensity">통증 강도 (1-10점)</label>
          <select v-model="form.pain_intensity" id="pain_intensity">
            <option disabled value="">선택하세요</option>
            <option v-for="n in 10" :key="n" :value="n">{{ n }}점</option>
          </select>
        </div>

        <div class="form-item">
          <label for="pain_nature">통증 성질</label>
          <select v-model="form.pain_nature" id="pain_nature">
            <option disabled value="">선택하세요</option>
            <option value="쑤시는">쑤시는 통증</option>
            <option value="찌르는">찌르는 통증</option>
            <option value="둔한">둔한 통증</option>
            <option value="타는듯한">타는듯한 통증</option>
            <option value="압박감">압박감</option>
          </select>
        </div>

        <div class="form-item">
          <label for="progression">증상 경과</label>
          <input v-model="form.progression" id="progression" placeholder="예: 점점 나빠짐, 변화 없음, 좋아짐" />
        </div>

        <div class="form-item">
          <label for="additional_symptoms">동반 증상</label>
          <input v-model="form.additional_symptoms" id="additional_symptoms" placeholder="예: 발열, 구토, 어지러움 등" />
        </div>
      </div>

      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <!-- 2️⃣ 과거력 섹션 -->
      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <div class="section-divider"></div>
      <div class="section-header" @click="toggleSection('pastHistory')">
        <span class="section-title">2️⃣ 과거 병력 {{ expandedSections.pastHistory ? '▼' : '▶' }}</span>
        <span class="section-optional">선택</span>
      </div>

      <div v-if="expandedSections.pastHistory" class="section-content">
        <div class="form-item">
          <label>만성 질환</label>
          <div class="checkbox-group">
            <label class="checkbox-label">
              <input type="checkbox" value="고혈압" v-model="form.chronic_diseases" />
              고혈압
            </label>
            <label class="checkbox-label">
              <input type="checkbox" value="당뇨" v-model="form.chronic_diseases" />
              당뇨
            </label>
            <label class="checkbox-label">
              <input type="checkbox" value="고지혈증" v-model="form.chronic_diseases" />
              고지혈증
            </label>
          </div>
        </div>

        <div class="form-item">
          <label>기타 질환</label>
          <div class="checkbox-group">
            <label class="checkbox-label">
              <input type="checkbox" v-model="form.heart_disease" />
              심장 질환
            </label>
            <label class="checkbox-label">
              <input type="checkbox" v-model="form.respiratory_disease" />
              천식/COPD
            </label>
          </div>
        </div>

        <div class="form-item">
          <label for="cancer_history">암 이력</label>
          <input v-model="form.cancer_history" id="cancer_history" placeholder="예: 위암 (2020년)" />
        </div>

        <div class="form-item">
          <label for="surgery_history">수술 이력</label>
          <input v-model="form.surgery_history" id="surgery_history" placeholder="예: 맹장 수술 (2018년)" />
        </div>
      </div>

      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <!-- 3️⃣ 약물/알레르기 섹션 -->
      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <div class="section-divider"></div>
      <div class="section-header" @click="toggleSection('medication')">
        <span class="section-title">3️⃣ 약물 및 알레르기 {{ expandedSections.medication ? '▼' : '▶' }}</span>
        <span class="section-optional">선택</span>
      </div>

      <div v-if="expandedSections.medication" class="section-content">
        <div class="form-item">
          <label for="current_medications">복용 중인 약물</label>
          <input v-model="form.current_medications" id="current_medications" placeholder="예: 아스피린, 혈압약 등" />
        </div>

        <div class="form-item">
          <label>특수 약물</label>
          <div class="checkbox-group">
            <label class="checkbox-label">
              <input type="checkbox" v-model="form.anticoagulant" />
              항응고제 복용 중
            </label>
            <label class="checkbox-label">
              <input type="checkbox" v-model="form.steroid" />
              스테로이드 복용 중
            </label>
          </div>
        </div>

        <div class="form-item">
          <label for="allergies">알레르기</label>
          <input v-model="form.allergies" id="allergies" placeholder="예: 페니실린, 특정 음식 등" />
        </div>
      </div>

      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <!-- 4️⃣ 생활습관 섹션 -->
      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <div class="section-divider"></div>
      <div class="section-header" @click="toggleSection('lifestyle')">
        <span class="section-title">4️⃣ 생활습관 {{ expandedSections.lifestyle ? '▼' : '▶' }}</span>
        <span class="section-optional">선택</span>
      </div>

      <div v-if="expandedSections.lifestyle" class="section-content">
        <div class="form-item">
          <label for="smoking">흡연</label>
          <select v-model="form.smoking" id="smoking">
            <option disabled value="">선택하세요</option>
            <option value="비흡연">비흡연</option>
            <option value="과거흡연">과거흡연</option>
            <option value="현재흡연">현재흡연</option>
          </select>
        </div>

        <div class="form-item" v-if="form.smoking === '현재흡연' || form.smoking === '과거흡연'">
          <label for="smoking_amount">흡연량</label>
          <input v-model="form.smoking_amount" id="smoking_amount" placeholder="예: 1갑/일, 0.5갑/일" />
        </div>

        <div class="form-item">
          <label for="alcohol">음주</label>
          <select v-model="form.alcohol" id="alcohol">
            <option disabled value="">선택하세요</option>
            <option value="비음주">비음주</option>
            <option value="가끔">가끔 (월 1-2회)</option>
            <option value="자주">자주 (주 3회 이상)</option>
          </select>
        </div>

        <div class="form-item" v-if="form.alcohol && form.alcohol !== '비음주'">
          <label for="alcohol_amount">음주량</label>
          <input v-model="form.alcohol_amount" id="alcohol_amount" placeholder="예: 소주 1병/회, 맥주 2잔/회" />
        </div>

        <div class="form-item">
          <label for="sleep_hours">평균 수면 시간</label>
          <select v-model="form.sleep_hours" id="sleep_hours">
            <option disabled value="">선택하세요</option>
            <option value="4시간 미만">4시간 미만</option>
            <option value="4-6시간">4-6시간</option>
            <option value="6-8시간">6-8시간</option>
            <option value="8시간 이상">8시간 이상</option>
          </select>
        </div>

        <div class="form-item">
          <label for="stress_level">스트레스 수준</label>
          <select v-model="form.stress_level" id="stress_level">
            <option disabled value="">선택하세요</option>
            <option value="낮음">낮음</option>
            <option value="보통">보통</option>
            <option value="높음">높음</option>
          </select>
        </div>
      </div>

      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <!-- 5️⃣ 위험요소 섹션 -->
      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <div class="section-divider"></div>
      <div class="section-header" @click="toggleSection('risk')">
        <span class="section-title">5️⃣ 위험 요소 {{ expandedSections.risk ? '▼' : '▶' }}</span>
        <span class="section-optional">선택</span>
      </div>

      <div v-if="expandedSections.risk" class="section-content">
        <div class="form-item">
          <label for="family_history">가족력</label>
          <input v-model="form.family_history" id="family_history" placeholder="예: 부 - 고혈압, 모 - 당뇨" />
        </div>

        <div class="form-item">
          <label for="recent_travel">최근 해외여행</label>
          <input v-model="form.recent_travel" id="recent_travel" placeholder="예: 동남아 (2주 전)" />
        </div>

        <div class="form-item">
          <label for="exposure">감염자 접촉</label>
          <input v-model="form.exposure" id="exposure" placeholder="예: 독감 환자와 접촉" />
        </div>

        <div class="form-item">
          <label for="trauma">외상 이력</label>
          <input v-model="form.trauma" id="trauma" placeholder="예: 낙상, 교통사고 등" />
        </div>
      </div>

      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <!-- 기타 메모 -->
      <!-- ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ -->
      <div class="section-divider"></div>
      <div class="form-item">
        <label for="etc">기타 메모 또는 걱정되는 점</label>
        <input v-model="form.etc" id="etc" placeholder="추가로 전달하고 싶은 내용이 있으면 작성해주세요" />
      </div>

      <!-- 제출 버튼 -->
      <button class="submit-button" @click="openPaymentModal">
        <span class="button-icon">🔍</span>
        AI 진단 받기
        <span class="button-arrow">→</span>
      </button>

      <!-- 샘플 진단 보기 버튼 -->
      <button class="sample-button" @click="showSampleDiagnosis">
        <span class="button-icon">👁️</span>
        샘플 진단 보기
      </button>

      <!-- 로딩 표시 -->
      <div v-if="loading" class="loading-container">
        <div class="loading-spinner"></div>
        <div class="loading-text">{{ loadingMessage }}</div>
        <div class="loading-progress">
          <div class="progress-bar" :style="{ width: loadingProgress + '%' }"></div>
        </div>
        <div class="loading-subtitle">{{ loadingSubtext }}</div>
      </div>

      <!-- 에러 메시지 표시 -->
      <div v-if="errorMessage" class="error-message">{{ errorMessage }}</div>
    </section>
    </div>
  </div>

  <!-- 결제 모달 -->
  <PaymentModal 
    :isOpen="showPaymentModal"
    @close="closePaymentModal"
    @payment-success="handlePaymentSuccess"
  />
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'
import HealthCheckUploadCard from '../components/HealthCheckUploadCard.vue'
import PaymentModal from '../components/PaymentModal.vue'
import exifr from 'exifr'

const token = sessionStorage.getItem('token')

const router = useRouter()

const loading = ref(false)
const loadingMessage = ref('AI가 진단을 준비하고 있습니다...')
const loadingProgress = ref(0)
const loadingSubtext = ref('잠시만 기다려주세요')
const errorMessage = ref('')
const recentConsultationLoaded = ref(false)
const recentConsultationDate = ref('')

// 아코디언 상태 관리
const isReferenceGuideOpen = ref(true) // 기본적으로 펼쳐진 상태
const isAIGuideOpen = ref(false) // 기본적으로 접힌 상태

const toggleReferenceGuide = () => {
  isReferenceGuideOpen.value = !isReferenceGuideOpen.value
}

const toggleAIGuide = () => {
  isAIGuideOpen.value = !isAIGuideOpen.value
}

// 부위 콤보박스
const selectedArea = ref('')
const selectedDetail = ref('')

// 생년월일 분리 입력
const birthYear = ref('')
const birthMonth = ref('')
const birthDay = ref('')
const yearInput = ref(null)
const monthInput = ref(null)
const dayInput = ref(null)

// 문진 폼 데이터 (Harrison 구조화)
const form = ref({
  // 기본 정보
  name: '',
  birthdate: '',
  gender: '',
  phone: '',
  address: '',
  addressDetail: '',

  // 1. 증상 기술
  main_symptom: '',
  started_when: '',
  onset_type: '', // 갑자기/서서히
  aggravating_factors: '', // 악화 요인
  relieving_factors: '', // 완화 요인
  pain_intensity: '', // 통증 강도 (1-10)
  pain_nature: '', // 통증 성질
  progression: '',
  additional_symptoms: '',

  // 2. 과거력
  chronic_diseases: [], // 고혈압, 당뇨, 고지혈증 등
  heart_disease: false,
  respiratory_disease: false, // 천식/COPD
  cancer_history: '',
  surgery_history: '',

  // 3. 약물/알레르기
  current_medications: '',
  anticoagulant: false, // 항응고제 복용 여부
  steroid: false, // 스테로이드 복용 여부
  allergies: '',

  // 4. 생활습관
  smoking: '', // 비흡연/과거흡연/현재흡연
  smoking_amount: '', // 갑/일
  alcohol: '', // 음주 여부
  alcohol_amount: '', // 잔/주
  sleep_hours: '',
  stress_level: '', // 낮음/보통/높음

  // 5. 위험요소
  family_history: '',
  recent_travel: '',
  exposure: '',
  trauma: '',

  // 기타
  etc: ''
})

// 섹션 펼침/접기 상태
const expandedSections = ref({
  healthCheck: true,
  medicalImage: true,
  symptom: true,
  pastHistory: true,
  medication: true,
  lifestyle: true,
  risk: true
})

// 건강검진 파일 업로드 관련
const healthCheckFile = ref(null)
const healthCheckFileInput = ref(null)
const uploadingHealthCheck = ref(false)
const healthCheckData = ref(null)
const healthCheckAiAnalysis = ref(null)  // AI 닥터의 건강검진 분석

// 5가지 건강검진 결과 저장
const healthCheckResults = ref({
  general: null,
  stomach: null,
  liver: null,
  colon: null,
  cardiovascular: null
})

// 건강검진 카드 업로드 핸들러 (파일만 저장, 분석은 AI 진단 받기 시 수행)
const healthCheckFiles = ref({
  general: [],
  stomach: [],
  liver: [],
  colon: [],
  cardiovascular: []
})

const handleHealthCheckCardUpload = ({ examType, file, data }) => {
  if (file) {
    // 파일만 저장 (분석은 AI 진단 받기 시 수행)
    if (!healthCheckFiles.value[examType]) {
      healthCheckFiles.value[examType] = []
    }
    // 중복 체크: 같은 파일명이 이미 있으면 추가하지 않음
    const existingFile = healthCheckFiles.value[examType].find(f => f.name === file.name)
    if (!existingFile) {
      healthCheckFiles.value[examType].push(file)
      console.log(`✅ ${examType} 파일 저장 완료: ${file.name}`)
    } else {
      console.log(`ℹ️ ${examType} 파일 이미 존재: ${file.name}`)
    }
  } else if (data) {
    // 분석된 데이터가 있으면 저장 (기존 로직 유지)
    healthCheckResults.value[examType] = data
  }
}

// 건강검진 카드 리셋 핸들러
const handleHealthCheckCardReset = (examType) => {
  healthCheckResults.value[examType] = null
  // 파일도 제거
  if (healthCheckFiles.value[examType]) {
    healthCheckFiles.value[examType] = []
  }
  console.log(`🗑️ ${examType} 검진 파일 및 데이터 제거 완료`)
}

// 의료영상 파일 업로드 관련
const medicalImageFiles = ref([]) // 여러 파일 저장: [{ file, uploading, data, error }, ...]
const medicalImageFileInput = ref(null)
const uploadingMedicalImages = ref(0) // 현재 업로드 중인 파일 개수
const medicalImageData = ref(null)

// 생년월일 조합 watch
watch([birthYear, birthMonth, birthDay], () => {
  if (birthYear.value && birthMonth.value && birthDay.value) {
    const month = birthMonth.value.padStart(2, '0')
    const day = birthDay.value.padStart(2, '0')
    form.value.birthdate = `${birthYear.value}-${month}-${day}`
  } else {
    form.value.birthdate = ''
  }
})

// 섹션 토글 함수
const toggleSection = (sectionName) => {
  expandedSections.value[sectionName] = !expandedSections.value[sectionName]
}

// RED FLAGS 체크 함수
const checkRedFlags = () => {
  const symptoms = `${form.value.main_symptom} ${form.value.additional_symptoms}`.toLowerCase()

  const redFlags = [
    { keyword: ['의식', '혼미', '정신', '깨어나지'], message: '의식 변화 또는 혼미 증상' },
    { keyword: ['호흡곤란', '숨', '호흡'], message: '호흡곤란 증상' },
    { keyword: ['40도', '고열'], message: '40도 이상 고열' },
    { keyword: ['흉통', '가슴 통증'], message: '흉통 증상' },
    { keyword: ['마비', '구음', '말이 어눌', '한쪽'], message: '신경학적 결손 (마비, 구음장애)' },
    { keyword: ['지속 구토', '탈수'], message: '지속적인 구토/탈수' },
    { keyword: ['토혈', '혈변'], message: '토혈 또는 혈변' },
    { keyword: ['심한 복통', '배 통증'], message: '심한 복통' },
    { keyword: ['체중 감소', '급격'], message: '급격한 체중 감소' }
  ]

  for (const flag of redFlags) {
    for (const keyword of flag.keyword) {
      if (symptoms.includes(keyword)) {
        return {
          detected: true,
          message: flag.message
        }
      }
    }
  }

  return { detected: false }
}

// 부위 매핑
const areaMap = {
  머리: ['이마', '관자놀이', '정수리', '뒤통수'],
  가슴: ['가슴 중앙', '왼쪽 가슴', '오른쪽 가슴', '갈비뼈 아래'],
  복부: ['명치', '우상복부', '우하복부', '좌상복부', '좌하복부'],
  팔다리: ['오른쪽 무릎', '왼쪽 무릎', '오른쪽 팔꿈치', '왼쪽 팔꿈치', '오른쪽 손목', '왼쪽 손목', '오른쪽 발목', '왼쪽 발목']
}

// 생년월일로 나이 계산
const calculateAge = (birthdate) => {
  const today = new Date()
  const birth = new Date(birthdate)
  let age = today.getFullYear() - birth.getFullYear()
  const monthDiff = today.getMonth() - birth.getMonth()
  if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birth.getDate())) {
    age--
  }
  return age
}

// 생년월일 자동 포커스 이동
const handleYearInput = (event) => {
  let value = event.target.value.replace(/[^0-9]/g, '') // 숫자만 추출
  birthYear.value = value

  // 4자리 입력 완료 시 월로 이동
  if (value.length === 4) {
    monthInput.value?.focus()
  }
}

const handleMonthInput = (event) => {
  let value = event.target.value.replace(/[^0-9]/g, '') // 숫자만 추출

  // 월 유효성 검사 (01-12)
  if (value.length === 2) {
    const monthNum = parseInt(value)
    if (monthNum < 1) {
      value = '01'
    } else if (monthNum > 12) {
      value = '12'
    }
  }

  birthMonth.value = value

  // 2자리 입력 완료 시 일로 이동
  if (value.length === 2) {
    dayInput.value?.focus()
  }
}

const handleDayInput = (event) => {
  let value = event.target.value.replace(/[^0-9]/g, '') // 숫자만 추출

  // 일 유효성 검사 (01-31)
  if (value.length === 2) {
    const dayNum = parseInt(value)
    if (dayNum < 1) {
      value = '01'
    } else if (dayNum > 31) {
      value = '31'
    }
  }

  birthDay.value = value
}

// 전화번호 자동 하이픈 추가
const formatPhoneNumber = (event) => {
  let value = event.target.value.replace(/[^0-9]/g, '') // 숫자만 추출

  if (value.length <= 3) {
    form.value.phone = value
  } else if (value.length <= 7) {
    form.value.phone = value.slice(0, 3) + '-' + value.slice(3)
  } else if (value.length <= 11) {
    form.value.phone = value.slice(0, 3) + '-' + value.slice(3, 7) + '-' + value.slice(7)
  } else {
    form.value.phone = value.slice(0, 3) + '-' + value.slice(3, 7) + '-' + value.slice(7, 11)
  }
}

// 주소 검색 팝업 열기
const openAddressSearch = () => {
  // Daum 우편번호 서비스 API 사용
  if (window.daum && window.daum.Postcode) {
    new window.daum.Postcode({
      oncomplete: function(data) {
        // 도로명 주소 또는 지번 주소 선택
        let fullAddress = data.roadAddress || data.jibunAddress

        // 건물명이 있으면 추가
        if (data.buildingName) {
          fullAddress += ` (${data.buildingName})`
        }

        // 우편번호 추가
        const addressWithZipcode = `[${data.zonecode}] ${fullAddress}`

        // 폼에 주소 입력
        form.value.address = addressWithZipcode

        // 상세주소 필드에 포커스
        setTimeout(() => {
          const detailInput = document.getElementById('addressDetail')
          if (detailInput) {
            detailInput.focus()
          }
        }, 100)
      },
      theme: {
        bgColor: '#FFFEF0', // 골드 테마 배경
        searchBgColor: '#FFFFFF',
        contentBgColor: '#FFFFFF',
        pageBgColor: '#FFFFFF',
        textColor: '#1a1a1a',
        queryTextColor: '#1a1a1a',
        postcodeTextColor: '#D4AF37',
        emphTextColor: '#B8860B',
        outlineColor: '#D4AF37'
      },
      width: '100%',
      height: '100%'
    }).open()
  } else {
    alert('❌ 주소 검색 서비스를 불러올 수 없습니다. 페이지를 새로고침해주세요.')
  }
}

onMounted(async () => {
  if (token) {
    try {
      // 1단계: 회원 정보 로드 (기본 정보)
      const userRes = await fetch('/api/me', {
        headers: {
          Authorization: `Bearer ${token}`
        }
      })

      if (!userRes.ok) {
        const text = await userRes.text()
        throw new Error(`API /api/me 실패 (status ${userRes.status}): ${text || 'no body'}`)
      }

      let userData = {}
      try {
        const text = await userRes.text()
        userData = text ? JSON.parse(text) : {}
      } catch (e) {
        console.error('❌ /api/me JSON 파싱 실패:', e)
        userData = {}
      }

      if (Object.keys(userData).length > 0) {
        // 기본 회원 정보 입력
        if (userData.name) form.value.name = userData.name

        // 생년월일 분리 입력
        if (userData.birthdate) {
          const [year, month, day] = userData.birthdate.split('-')
          birthYear.value = year
          birthMonth.value = month
          birthDay.value = day
          form.value.birthdate = userData.birthdate
        }

        if (userData.gender) form.value.gender = userData.gender
        if (userData.phone) form.value.phone = userData.phone
        if (userData.address) form.value.address = userData.address
        if (userData.address_detail) form.value.addressDetail = userData.address_detail

        console.log('✅ 회원 정보 자동 입력 완료:', userData.name)
      }

      // 2단계: 최근 문진 이력 로드 (있으면 증상 정보 자동 입력)
      try {
        console.log('🔍 최근 문진 이력 로드 시작...')
        const consultRes = await fetch('/api/recent-consultation', {
          headers: {
            Authorization: `Bearer ${token}`
          }
        })

        if (!consultRes.ok) {
          console.warn(`⚠️ 최근 문진 이력 API 응답 오류: ${consultRes.status}`)
          const errorText = await consultRes.text()
          console.warn('응답 내용:', errorText)
          throw new Error(`API 응답 오류: ${consultRes.status}`)
        }

        const consultData = await consultRes.json()
        console.log('📋 최근 문진 API 응답:', consultData)

        if (consultData.exists && consultData.data) {
          const recent = consultData.data

          console.log('🔍 받은 최근 문진 데이터:', recent)
          console.log('📋 주요 필드 값:')
          console.log('   - main_symptom:', recent.main_symptom)
          console.log('   - body_area:', recent.body_area)
          console.log('   - body_part:', recent.body_part)
          console.log('   - started_when:', recent.started_when)

          // 최근 문진 정보로 필드 자동 입력
          // ⚠️ 주소와 상세주소는 users 테이블에서 관리하므로 최근 문진에서는 불러오지 않음

          // 기본 증상 정보
          if (recent.main_symptom && recent.main_symptom.trim()) {
            form.value.main_symptom = recent.main_symptom
            console.log('✅ 주요 증상 자동 입력:', recent.main_symptom)
          } else {
            console.log('⚠️ 주요 증상 없음 또는 빈 값')
          }

          if (recent.body_area && recent.body_area.trim()) {
            selectedArea.value = recent.body_area
            console.log('✅ 대략적인 부위 자동 입력:', recent.body_area)
            console.log('   selectedArea.value =', selectedArea.value)
          } else {
            console.log('⚠️ 대략적인 부위 없음 또는 빈 값')
          }

          if (recent.body_part && recent.body_part.trim()) {
            selectedDetail.value = recent.body_part
            console.log('✅ 구체적인 부위 자동 입력:', recent.body_part)
            console.log('   selectedDetail.value =', selectedDetail.value)
          } else {
            console.log('⚠️ 구체적인 부위 없음 또는 빈 값')
          }

          if (recent.started_when && recent.started_when.trim()) {
            form.value.started_when = recent.started_when
            console.log('✅ 증상 시작 시기 자동 입력:', recent.started_when)
          } else {
            console.log('⚠️ 증상 시작 시기 없음 또는 빈 값')
          }
          if (recent.progression && recent.progression.trim()) form.value.progression = recent.progression
          if (recent.additional_symptoms && recent.additional_symptoms.trim()) form.value.additional_symptoms = recent.additional_symptoms
          if (recent.history && recent.history.trim()) form.value.history = recent.history
          if (recent.exposure && recent.exposure.trim()) form.value.exposure = recent.exposure
          if (recent.etc && recent.etc.trim()) form.value.etc = recent.etc

          // Harrison 기반 - 증상 기술
          if (recent.onset_type && recent.onset_type.trim()) form.value.onset_type = recent.onset_type
          if (recent.aggravating_factors && recent.aggravating_factors.trim()) form.value.aggravating_factors = recent.aggravating_factors
          if (recent.relieving_factors && recent.relieving_factors.trim()) form.value.relieving_factors = recent.relieving_factors
          if (recent.pain_intensity && recent.pain_intensity.toString().trim()) form.value.pain_intensity = recent.pain_intensity
          if (recent.pain_nature && recent.pain_nature.trim()) form.value.pain_nature = recent.pain_nature

          // Harrison 기반 - 과거력
          if (recent.chronic_diseases && Array.isArray(recent.chronic_diseases) && recent.chronic_diseases.length > 0) {
            form.value.chronic_diseases = recent.chronic_diseases
          }
          if (recent.heart_disease !== undefined) form.value.heart_disease = recent.heart_disease
          if (recent.respiratory_disease !== undefined) form.value.respiratory_disease = recent.respiratory_disease
          if (recent.cancer_history && recent.cancer_history.trim()) form.value.cancer_history = recent.cancer_history
          if (recent.surgery_history && recent.surgery_history.trim()) form.value.surgery_history = recent.surgery_history

          // Harrison 기반 - 약물/알레르기
          if (recent.current_medications && recent.current_medications.trim()) form.value.current_medications = recent.current_medications
          if (recent.anticoagulant !== undefined) form.value.anticoagulant = recent.anticoagulant
          if (recent.steroid !== undefined) form.value.steroid = recent.steroid
          if (recent.allergies && recent.allergies.trim()) form.value.allergies = recent.allergies

          // Harrison 기반 - 생활습관
          if (recent.smoking && recent.smoking.trim()) form.value.smoking = recent.smoking
          if (recent.smoking_amount && recent.smoking_amount.trim()) form.value.smoking_amount = recent.smoking_amount
          if (recent.alcohol && recent.alcohol.trim()) form.value.alcohol = recent.alcohol
          if (recent.alcohol_amount && recent.alcohol_amount.trim()) form.value.alcohol_amount = recent.alcohol_amount
          if (recent.sleep_hours && recent.sleep_hours.trim()) form.value.sleep_hours = recent.sleep_hours
          if (recent.stress_level && recent.stress_level.trim()) form.value.stress_level = recent.stress_level

          // Harrison 기반 - 위험요소
          if (recent.family_history && recent.family_history.trim()) form.value.family_history = recent.family_history
          if (recent.recent_travel && recent.recent_travel.trim()) form.value.recent_travel = recent.recent_travel
          if (recent.trauma && recent.trauma.trim()) form.value.trauma = recent.trauma

          // ✅ 건강검진 데이터 자동 로드
          if (recent.health_check_results && Object.keys(recent.health_check_results).length > 0) {
            console.log('📋 건강검진 데이터 자동 로드:', recent.health_check_results)
            for (const [examType, examData] of Object.entries(recent.health_check_results)) {
              if (examData) {
                healthCheckResults.value[examType] = examData
                console.log(`✅ ${examType} 검진 데이터 자동 로드 완료`)
              }
            }
          }

          // ✅ 의료영상 데이터 자동 로드
          if (recent.medical_image_data && Array.isArray(recent.medical_image_data) && recent.medical_image_data.length > 0) {
            console.log('📋 의료영상 데이터 자동 로드:', recent.medical_image_data)
            medicalImageData.value = recent.medical_image_data
            // 의료영상 파일 리스트도 업데이트
            medicalImageFiles.value = recent.medical_image_data.map((imgData, index) => ({
              file: null, // 파일 객체는 없지만 데이터는 있음
              uploading: false,
              data: imgData,
              error: null,
              shooting_date: imgData.shooting_date || '' // 촬영날짜 추가
            }))
            console.log(`✅ ${recent.medical_image_data.length}개 의료영상 데이터 자동 로드 완료`)
          }

          console.log(`✅ 최근 문진 이력 자동 입력 완료 (${recent.created_at})`)
          console.log('📋 불러온 데이터:', recent)

          // 최근 문진 이력 로드 표시
          recentConsultationLoaded.value = true
          recentConsultationDate.value = recent.created_at || new Date().toISOString()
        } else {
          console.log('ℹ️ 최근 문진 이력 없음 - 새로운 문진 작성')
        }
      } catch (consultError) {
        console.warn('⚠️ 최근 문진 이력 로딩 실패:', consultError)
        // 최근 문진 로드 실패해도 회원 정보는 유지
      }

    } catch (e) {
      console.warn('❌ 사용자 정보 로딩 실패:', e)
    }
  }
})

// 건강검진 파일 업로드 처리
const handleHealthCheckUpload = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  // 파일 크기 체크 (10MB)
  if (file.size > 10 * 1024 * 1024) {
    console.error('❌ 파일 크기는 10MB 이하로 제한됩니다.')
    return
  }

  // 파일 형식 체크
  const validTypes = ['image/jpeg', 'image/png', 'image/webp', 'application/pdf']
  if (!validTypes.includes(file.type)) {
    console.error('❌ JPG, PNG, WebP, PDF 형식만 업로드 가능합니다.')
    return
  }

  healthCheckFile.value = file
  uploadingHealthCheck.value = true
  healthCheckData.value = null

  try {
    const formData = new FormData()
    formData.append('file', file)

    // 토큰이 있으면 헤더에 추가
    const headers = {
      'Content-Type': 'multipart/form-data'
    }
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }

    const response = await axios.post('/api/upload-health-check', formData, { headers })

    if (response.data.success) {
      healthCheckData.value = response.data.data
      healthCheckAiAnalysis.value = response.data.ai_analysis  // AI 닥터의 분석 저장 (파일 업로드 시에는 null)
      console.log('✅ 건강검진 데이터 추출 성공:', healthCheckData.value)
      console.log('ℹ️ AI 분석은 "AI 진단 받기" 버튼 클릭 시 수행됩니다.')
    } else {
      console.error('❌ OCR 분석 실패: ' + (response.data.error || '알 수 없는 오류'))
      healthCheckFile.value = null
    }
  } catch (error) {
    console.error('건강검진 업로드 오류:', error)
    console.error('❌ 파일 업로드 중 오류가 발생했습니다: ' + (error.response?.data?.error || error.message))
    healthCheckFile.value = null
  } finally {
    uploadingHealthCheck.value = false
  }
}

// 건강검진 파일 제거
const removeHealthCheckFile = () => {
  healthCheckFile.value = null
  healthCheckData.value = null
  healthCheckAiAnalysis.value = null
  if (healthCheckFileInput.value) {
    healthCheckFileInput.value.value = ''
  }
}

// 의료영상 파일 입력 트리거 함수
const triggerMedicalImageFileInput = () => {
  if (medicalImageFileInput.value) {
    medicalImageFileInput.value.click()
  }
}

// 의료영상 파일 업로드 처리 (멀티 파일 지원)
const handleMedicalImageUpload = async (event) => {
  let files = Array.from(event.target.files || [])
  if (!files || files.length === 0) {
    // 파일 입력 초기화 (같은 파일을 다시 선택할 수 있도록)
    if (medicalImageFileInput.value) {
      medicalImageFileInput.value.value = ''
    }
    return
  }

  console.log(`📁 선택된 파일 개수: ${files.length}개`)

  // 최대 20개 파일 제한 (선택된 파일 개수 조정)
  const currentFileCount = medicalImageFiles.value.length
  const remainingSlots = 20 - currentFileCount
  
  if (remainingSlots <= 0) {
    // 이미 20개가 모두 선택된 경우, 콘솔에만 로그 출력 (알림창 표시 안 함)
    console.log('⚠️ 최대 20개의 파일만 업로드할 수 있습니다. 기존 파일을 먼저 제거해주세요.')
    // 파일 입력 초기화
    if (medicalImageFileInput.value) {
      medicalImageFileInput.value.value = ''
    }
    return
  }

  // 선택된 파일 중 일부만 추가 가능한 경우, 처음 N개만 처리
  if (files.length > remainingSlots) {
    console.log(`⚠️ 최대 ${remainingSlots}개만 추가 가능합니다. 처음 ${remainingSlots}개 파일만 처리합니다.`)
    files = files.slice(0, remainingSlots)
  }

  // 각 파일 검증 및 추가
  const validTypes = ['image/jpeg', 'image/png', 'image/webp', 'image/jpg', 'application/dicom', 'application/octet-stream']
  const validExtensions = ['.jpg', '.jpeg', '.png', '.webp', '.dcm', '.dicom']

  let addedCount = 0
  let skippedCount = 0

  // 서버 메모리 보호를 위해 업로드는 순차적으로 처리 (동시 19개 요청 방지)
  for (const file of files) {
    // 중복 파일 체크 (같은 이름과 크기)
    const isDuplicate = medicalImageFiles.value.some(
      existing => existing.file.name === file.name && existing.file.size === file.size
    )
    
    if (isDuplicate) {
      console.log(`⚠️ 중복 파일 건너뛰기: ${file.name}`)
      skippedCount++
      continue
    }

    // 파일 크기 체크 (15MB - 의료영상 파일은 DICOM 등으로 크기가 클 수 있으므로 제한 완화)
    if (file.size > 15 * 1024 * 1024) {
      alert(`❌ ${file.name}: 파일 크기는 15MB 이하로 제한됩니다. (현재: ${(file.size / 1024 / 1024).toFixed(2)}MB)`)
      skippedCount++
      continue
    }

    // 파일 형식 체크 (MIME 타입 또는 확장자)
    const fileExtension = '.' + file.name.split('.').pop().toLowerCase()
    const isValidType = validTypes.includes(file.type) || validExtensions.includes(fileExtension)
    
    if (!isValidType) {
      alert(`❌ ${file.name}: JPG, PNG, WebP, DCM 형식만 업로드 가능합니다.`)
      skippedCount++
      continue
    }

    // 파일 데이터 객체 생성
    const fileData = {
      file: file,
      uploading: true,
      data: null,
      error: null,
      shooting_date: '' // 촬영날짜 초기값 (빈 문자열)
    }

    medicalImageFiles.value.push(fileData)
    uploadingMedicalImages.value++
    addedCount++

    // 일반 이미지 파일의 경우 EXIF 데이터에서 촬영날짜 추출 시도 (비동기)
    extractShootingDateFromExif(fileData)

    // 업로드는 하나씩 순차적으로 처리 (동시 요청으로 인한 503 방지)
    await uploadSingleMedicalImage(fileData, medicalImageFiles.value.length - 1)
    
    // 서버 부하 완화를 위해 각 파일 업로드 사이에 딜레이
    const currentIndex = files.indexOf(file)
    if (currentIndex < files.length - 1) {
      // 2개 파일마다 배치 처리하고, 배치 사이에 15초 대기 (서버 복구 시간 확보)
      if ((currentIndex + 1) % 2 === 0) {
        console.log(`⏸️ ${currentIndex + 1}개 파일 처리 완료. 서버 복구를 위해 15초 대기...`)
        await new Promise(resolve => setTimeout(resolve, 15000))
      } else {
        await new Promise(resolve => setTimeout(resolve, 5000)) // 일반 파일 간 5초 딜레이
      }
    }
  }

  // 결과 피드백
  if (addedCount > 0) {
    const successCount = medicalImageFiles.value.filter(f => f.data && !f.error).length
    const failedCount = medicalImageFiles.value.filter(f => f.error && f.retryable).length
    
    console.log(`✅ ${addedCount}개 파일 추가됨 (성공: ${successCount}개)`)
    
    if (failedCount > 0) {
      console.warn(`⚠️ ${failedCount}개 파일 업로드 실패 (재시도 가능)`)
      // 실패한 파일이 있으면 사용자에게 안내
      setTimeout(() => {
        if (medicalImageFiles.value.some(f => f.error && f.retryable)) {
          console.log(`💡 실패한 파일은 "🔄 재시도" 버튼을 클릭하거나 "🔄 실패한 파일 모두 재시도" 버튼을 사용하세요.`)
        }
      }, 2000)
    }
    
    if (skippedCount > 0) {
      console.log(`⚠️ ${skippedCount}개 파일 건너뛰어짐 (중복 또는 유효하지 않음)`)
    }
  } else if (skippedCount > 0) {
    alert(`⚠️ 선택한 파일 중 유효한 파일이 없습니다. (${skippedCount}개 건너뛰어짐)`)
  }

  // 파일 입력 초기화 (같은 파일을 다시 선택할 수 있도록)
  if (medicalImageFileInput.value) {
    medicalImageFileInput.value.value = ''
  }
}

// 단일 파일 업로드 함수 (재시도 로직 포함)
const uploadSingleMedicalImage = async (fileData, index, retryCount = 0) => {
  const MAX_RETRIES = 3
  const RETRY_DELAYS = [3000, 6000, 10000] // 지수 백오프: 3초, 6초, 10초 (서버 복구 시간 확보)
  
  try {
    const formData = new FormData()
    formData.append('file', fileData.file)

    // 토큰이 있으면 헤더에 추가
    const headers = {
      'Content-Type': 'multipart/form-data'
    }
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }

    const response = await axios.post('/api/upload-medical-image', formData, { 
      headers,
      timeout: 60000 // 60초 타임아웃 (DICOM 파일 처리 시간 고려)
    })

    if (response.data.success) {
      fileData.data = response.data.data
      fileData.error = null // 성공 시 에러 초기화
      console.log(`✅ ${fileData.file.name} 업로드 성공`)
      console.log('ℹ️ AI 분석은 "AI 진단 받기" 버튼 클릭 시 수행됩니다.')
      
      // 백엔드에서 추출한 촬영날짜가 있으면 자동 입력 (DICOM 파일의 경우)
      if (response.data.data.shooting_date && !fileData.shooting_date) {
        fileData.shooting_date = response.data.data.shooting_date
        console.log(`📅 DICOM 촬영날짜 자동 입력 (${fileData.file.name}): ${fileData.shooting_date}`)
      }
    } else {
      fileData.error = response.data.error || '알 수 없는 오류'
      console.error(`❌ ${fileData.file.name} 분석 실패:`, fileData.error)
    }
  } catch (error) {
    const status = error.response?.status
    const is503 = status === 503 || status === 502 || status === 504
    const isRetryable = is503 || error.code === 'ECONNABORTED' || error.code === 'ERR_NETWORK'
    
    if (isRetryable && retryCount < MAX_RETRIES) {
      const delay = RETRY_DELAYS[retryCount] || 4000
      console.warn(`⚠️ ${fileData.file.name} 업로드 실패 (${status || error.code}). ${delay/1000}초 후 재시도... (${retryCount + 1}/${MAX_RETRIES})`)
      
      // 재시도 전 딜레이
      await new Promise(resolve => setTimeout(resolve, delay))
      
      // 재시도
      return uploadSingleMedicalImage(fileData, index, retryCount + 1)
    } else {
      // 재시도 횟수 초과 또는 재시도 불가능한 오류
      const errorMsg = error.response?.data?.error || error.message || '알 수 없는 오류'
      fileData.error = errorMsg
      
      // 타임아웃 오류 처리
      if (error.code === 'ECONNABORTED' || error.message?.includes('timeout')) {
        console.error(`❌ ${fileData.file.name} 업로드 타임아웃: 서버 응답이 너무 오래 걸립니다. 잠시 후 다시 시도해주세요.`)
        fileData.error = '서버 응답 시간이 초과되었습니다. 잠시 후 다시 시도해주세요.'
        fileData.retryable = true // 재시도 가능 표시
      } else if (is503 || status === 502 || status === 504) {
        console.error(`❌ ${fileData.file.name} 업로드 실패: 서버가 일시적으로 과부하 상태입니다. 잠시 후 수동으로 다시 시도해주세요.`)
        fileData.error = '서버가 일시적으로 과부하 상태입니다. 잠시 후 다시 시도해주세요.'
        fileData.retryable = true // 재시도 가능 표시
      } else {
        console.error(`❌ ${fileData.file.name} 업로드 오류:`, errorMsg)
        fileData.retryable = false
      }
    }
  } finally {
    fileData.uploading = false
    uploadingMedicalImages.value--
  }
}

// 의료영상 파일 제거 (특정 인덱스)
const removeMedicalImageFile = (index) => {
  medicalImageFiles.value.splice(index, 1)
}

// 실패한 파일 재시도
const retryFailedMedicalImage = async (index) => {
  const fileData = medicalImageFiles.value[index]
  if (!fileData || !fileData.error) {
    return
  }
  
  // 재시도 가능한 오류인지 확인
  if (!fileData.retryable) {
    alert('이 파일은 재시도할 수 없는 오류입니다.')
    return
  }
  
  // 업로드 상태 초기화
  fileData.uploading = true
  fileData.error = null
  fileData.retryable = false
  uploadingMedicalImages.value++
  
  // 재시도
  await uploadSingleMedicalImage(fileData, index, 0)
}

// 모든 실패한 파일 재시도
const retryAllFailedMedicalImages = async () => {
  const failedFiles = medicalImageFiles.value.filter(f => f.error && f.retryable)
  if (failedFiles.length === 0) {
    alert('재시도할 수 있는 실패한 파일이 없습니다.')
    return
  }
  
  if (!confirm(`${failedFiles.length}개의 실패한 파일을 재시도하시겠습니까?`)) {
    return
  }
  
  for (let i = 0; i < medicalImageFiles.value.length; i++) {
    const fileData = medicalImageFiles.value[i]
    if (fileData && fileData.error && fileData.retryable) {
      await retryFailedMedicalImage(i)
      // 각 재시도 사이에 딜레이
      await new Promise(resolve => setTimeout(resolve, 1000))
    }
  }
}

// 촬영날짜 업데이트
const updateShootingDate = (index, date) => {
  if (medicalImageFiles.value[index]) {
    medicalImageFiles.value[index].shooting_date = date
    console.log(`📅 촬영날짜 업데이트 (${medicalImageFiles.value[index].file.name}): ${date}`)
  }
}

// EXIF 데이터에서 촬영날짜 추출
const extractShootingDateFromExif = async (fileData) => {
  try {
    const file = fileData.file
    const fileExtension = '.' + file.name.split('.').pop().toLowerCase()
    
    // DICOM 파일은 백엔드에서 처리하므로 건너뜀
    if (fileExtension === '.dcm' || fileExtension === '.dicom') {
      return
    }
    
    // 일반 이미지 파일(JPG, PNG 등)의 EXIF 데이터 읽기
    if (['.jpg', '.jpeg', '.png', '.webp'].includes(fileExtension)) {
      try {
        const exifData = await exifr.parse(file, {
          pick: ['DateTimeOriginal', 'CreateDate', 'ModifyDate']
        })
        
        if (exifData) {
          // DateTimeOriginal 우선, 없으면 CreateDate, 없으면 ModifyDate
          const dateString = exifData.DateTimeOriginal || exifData.CreateDate || exifData.ModifyDate
          
          if (dateString) {
            let shootingDate = ''
            try {
              // exifr은 Date 객체 또는 문자열을 반환할 수 있음
              let date
              if (dateString instanceof Date) {
                date = dateString
              } else if (typeof dateString === 'string') {
                // 문자열 형식: "2024:01:15 12:30:45" 또는 ISO 형식
                date = new Date(dateString.replace(/:/g, '-').replace(' ', 'T'))
              } else {
                date = new Date(dateString)
              }
              
              // 유효한 날짜인지 확인
              if (!isNaN(date.getTime())) {
                // YYYY-MM-DD 형식으로 변환
                shootingDate = date.toISOString().split('T')[0]
                
                // 오늘 날짜보다 미래가 아닌지 확인
                const today = new Date()
                today.setHours(23, 59, 59, 999)
                if (date <= today) {
                  fileData.shooting_date = shootingDate
                  console.log(`📅 EXIF에서 촬영날짜 추출 (${file.name}): ${shootingDate}`)
                } else {
                  console.log(`⚠️ EXIF 날짜가 미래입니다 (${file.name}): ${shootingDate}`)
                }
              }
            } catch (dateError) {
              console.log(`⚠️ EXIF 날짜 파싱 실패 (${file.name}): ${dateError.message}`)
            }
          }
        }
      } catch (exifError) {
        // EXIF 데이터가 없거나 읽을 수 없는 경우는 정상 (모든 이미지에 EXIF가 있는 것은 아님)
        console.log(`ℹ️ EXIF 데이터 없음 또는 읽기 실패 (${file.name}): ${exifError.message}`)
      }
    }
  } catch (error) {
    console.error(`EXIF 추출 오류 (${fileData.file.name}):`, error)
  }
}

// 의료영상 분석 결과 포맷팅
const formatMedicalAnalysis = (text) => {
  if (!text) return ''

  let formattedText = text

  // **제목** 형식을 HTML strong 태그로 변환
  formattedText = formattedText.replace(/\*\*([^*]+)\*\*/g, '<strong class="analysis-label">$1</strong>')

  // 번호 목록 (1., 2., 3. 등) 앞에 개행 추가
  formattedText = formattedText.replace(/(\d+\.\s\*\*)/g, '<br><br>$1')

  // 하위 항목 (- 로 시작) 처리
  formattedText = formattedText.replace(/^-\s/gm, '<br>&nbsp;&nbsp;• ')

  // 일반 줄바꿈을 <br>로 변환
  formattedText = formattedText.replace(/\n/g, '<br>')

  // 첫 번째 <br> 제거 (시작 부분)
  formattedText = formattedText.replace(/^(<br>)+/, '')

  return `<div class="formatted-analysis">${formattedText}</div>`
}

// 결제 모달 관련
const showPaymentModal = ref(false)

const openPaymentModal = async () => {
  console.log('🔘 AI 진단 받기 버튼 클릭됨!')
  console.log('📋 현재 form 상태:', {
    name: form.value.name,
    birthdate: form.value.birthdate,
    gender: form.value.gender
  })
  
  // 필수 항목 검증
  if (!form.value.name || !form.value.birthdate || !form.value.gender) {
    console.warn('⚠️ 필수 항목이 누락됨:', {
      name: !!form.value.name,
      birthdate: !!form.value.birthdate,
      gender: !!form.value.gender
    })
    errorMessage.value = "❗ 이름, 생년월일, 성별은 필수 입력 항목입니다."
    return
  }
  
  console.log('✅ 필수 항목 검증 통과')
  
  // 최근 결제 완료 여부 확인
  // - 1회 결제: 최근 1시간 이내 완료된 결제가 있으면 유효
  // - 월간 결제: 최근 30일 이내 완료된 결제가 있고 아직 기간이 지나지 않았으면 유효
  // - 년간 결제: 최근 365일 이내 완료된 결제가 있고 아직 기간이 지나지 않았으면 유효
  
  // 환경 구분 로그
  const isLocalhost = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1' || window.location.port === '5173'
  console.log('🔍 결제 체크 시작:', {
    environment: isLocalhost ? 'localhost' : 'production',
    hostname: window.location.hostname,
    port: window.location.port
  })
  
  try {
    const token = sessionStorage.getItem('token')
    if (token) {
      console.log('📋 최근 결제 확인 API 호출 중...')
      const checkResponse = await axios.get('/api/payment/recent', {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      console.log('📋 결제 확인 응답:', checkResponse.data) // 디버깅용
      
      if (checkResponse.data.success && checkResponse.data.has_recent_payment) {
        const paymentType = checkResponse.data.payment?.payment_type
        const isValid = checkResponse.data.payment?.is_valid
        const expiryDate = checkResponse.data.payment?.expiry_date
        const environment = checkResponse.data.payment?.environment || 'unknown'
        
        if (isValid) {
          const paymentTypeName = paymentType === 'monthly' ? '월간' : paymentType === 'yearly' ? '년간' : '1회'
          console.log(`✅ 최근 ${paymentTypeName} 결제 완료됨 (유효기간 내)`, {
            payment_type: paymentType,
            expiry_date: expiryDate,
            environment: environment,
            is_valid: isValid
          })
          console.log(`✅ 결제 모달 건너뛰고 문진 제출 후 결과 페이지로 이동`)
          // 결제가 유효하면 결제 모달을 열지 않고 바로 문진 제출
          // submitForm 내부에서 스크롤 처리됨
          await submitForm(false) // 명시적으로 skipRedirect=false 전달
          return
        } else {
          const paymentTypeName = paymentType === 'monthly' ? '월간' : paymentType === 'yearly' ? '년간' : '1회'
          console.log(`⚠️ ${paymentTypeName} 결제 기간 만료됨`, {
            payment_type: paymentType,
            expiry_date: expiryDate,
            environment: environment,
            is_valid: isValid
          })
          console.log(`⚠️ 결제 모달 열기`)
          // 결제 기간이 만료되었으면 결제 모달을 열어야 함 (아래 코드 계속 실행)
        }
      } else {
        console.log('📋 결제 확인: 최근 결제 없음 또는 유효하지 않음', {
          success: checkResponse.data.success,
          has_recent_payment: checkResponse.data.has_recent_payment,
          test_mode: checkResponse.data.test_mode,
          environment: checkResponse.data.payment?.environment || 'unknown'
        })
        console.log('📋 결제 모달 진행')
      }
    } else {
      console.log('⚠️ 토큰이 없어서 결제 확인 불가, 결제 모달 진행')
    }
  } catch (error) {
    console.warn('⚠️ 최근 결제 확인 실패, 결제 모달 진행:', error)
    console.warn('⚠️ 오류 상세:', error.response?.data || error.message)
  }
  
  // 결제 전에 문진 데이터를 sessionStorage에 저장 (결제 완료 후 사용)
  // 결제 완료 후 PaymentCallback에서 문진 제출 시 사용
  try {
    form.value.body_area = selectedArea.value
    form.value.body_part = selectedDetail.value
    
    // 생년월일로 나이 계산
    const age = calculateAge(form.value.birthdate)
    form.value.age = age
    
    // 문진 데이터를 sessionStorage에 저장 (결제 완료 후 제출용)
    sessionStorage.setItem('pendingFormData', JSON.stringify(form.value))
    sessionStorage.setItem('pendingBodyArea', selectedArea.value)
    sessionStorage.setItem('pendingBodyPart', selectedDetail.value)
    sessionStorage.setItem('pendingHealthCheckData', JSON.stringify(healthCheckData.value))
    sessionStorage.setItem('pendingHealthCheckFiles', JSON.stringify(healthCheckFiles.value))
    
    // 의료영상 파일 데이터도 저장 (파일 객체는 직렬화할 수 없으므로 메타데이터만 저장)
    if (medicalImageFiles.value && medicalImageFiles.value.length > 0) {
      const fileDataList = medicalImageFiles.value.map(fileData => ({
        filename: fileData.file?.name || fileData.data?.filename || '',
        mime_type: fileData.data?.mime_type || fileData.file?.type || '',
        file_type: fileData.data?.file_type || '',
        shooting_date: fileData.shooting_date || '',
        // 파일 객체는 JSON.stringify로 직렬화할 수 없으므로 제외
        // 파일은 이미 서버에 업로드되어 있으므로 메타데이터만 저장
      }))
      sessionStorage.setItem('pendingMedicalImageFiles', JSON.stringify(fileDataList))
    }
    if (medicalImageData.value) {
      sessionStorage.setItem('pendingMedicalImageData', JSON.stringify(medicalImageData.value))
    }
    
    console.log('✅ 문진 데이터를 sessionStorage에 저장 완료 (결제 완료 후 제출용)')
  } catch (error) {
    console.warn('⚠️ 문진 데이터 저장 실패:', error)
    // 저장 실패해도 결제 모달은 열기
  }
  
  // 결제 여부 확인 후 결제 모달 열기 (문진 제출은 결제 완료 후 수행)
  console.log('💳 결제 모달 열기')
  showPaymentModal.value = true
  console.log('✅ showPaymentModal.value =', showPaymentModal.value)
}

const closePaymentModal = () => {
  showPaymentModal.value = false
}

const handlePaymentSuccess = (paymentData) => {
  console.log('결제 완료:', paymentData)
  // 결제 완료 이벤트 리스너 (PaymentCallback에서 발생)
  // 결제 완료 후 문진 제출 및 결과 페이지로 이동
  window.addEventListener('payment-success', async (event) => {
    console.log('✅ 결제 성공 이벤트 수신, 문진 제출 시작:', event.detail)
    try {
      // 결제 완료 후 문진 제출 및 결과 페이지로 이동
      await submitForm(false) // skipRedirect=false: 결과 페이지로 이동
    } catch (error) {
      console.error('❌ 결제 완료 후 문진 제출 실패:', error)
      errorMessage.value = error.message || '문진 제출 중 오류가 발생했습니다.'
    }
  }, { once: true })
}

// 샘플 진단 보기
const showSampleDiagnosis = () => {
  // 샘플 AI 응답 데이터 생성 (우지석 → 홍길동으로 변경)
  const sampleAIReply = `[RED FLAGS 체크]
- 응급 신호는 없습니다.

[증상 계통 분류]
- 해당 계통: 소화기계
- 주요 증상 분석: 환자의 주요 증상은 복부 통증, 소화불량, 피로입니다. 이러한 증상은 소화기계와 관련이 있습니다.

[질환 확률 분석]
1. 위염 (40%)
2. 소화불량 (30%)
3. 위궤양 (20%)
4. 담낭염 (5%)
5. 췌장염 (5%)

[권장 검사]
1차 필수 검사:
- 위내시경 (예상 비용: 20만 원, 소요 시간: 30분)
- 복부 초음파 (예상 비용: 15만 원, 소요 시간: 30분)

2차 정밀 검사 (필요 시):
- 위 조직검사 (예상 비용: 30만 원, 소요 시간: 1시간)

[치료 및 병원 안내]
| 치료 방법명 | 치료 효과 | 주요 부작용 | 평균 치유율(%) | 사망률(%) | 평균 비용(만원) | 병원명 | 진료과 | 예약 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 프로톤펌프억제제(PPI) | 위산 분비 억제, 위염/궤양 치료 | 두통, 설사, 어지러움 | 85 | 0.1 | 5 | 서울대학교병원 | 소화기내과 | 예약하기 |
| H2 수용체 차단제 | 위산 분비 감소 | 변비, 어지러움 | 75 | 0.05 | 3 | 삼성서울병원 | 소화기내과 | 예약하기 |
| 위보호제 | 위점막 보호 | 드물게 알레르기 반응 | 70 | 0 | 2 | 세브란스병원 | 소화기내과 | 예약하기 |

[한방 치료 및 동의보감 관점]
- 위염과 소화불량에 대한 한방 치료법:
  * 평위산: 위통, 소화불량, 구역질
  * 향사육군자탕: 위기허, 소화불량, 식욕부진
  * 보중익기탕: 만성 위염, 피로, 소화력 저하

**동의보감 관련 참고 자료**
- 평위산: 위통, 소화불량, 구역질에 효과적
- 향사육군자탕: 위기허, 소화불량, 식욕부진 개선
- 보중익기탕: 만성 위염, 피로, 소화력 저하 개선

[오진 사례 및 주의사항]
- 위염으로 오진될 수 있는 질환:
  1. 위궤양: 유사한 증상이지만 더 심한 통증
  2. 위암: 초기에는 위염과 구별이 어려움
  3. 담낭염: 우상복부 통증이 유사함
- 정확한 진단을 위해 위내시경 검사가 필요합니다.`

  // ✅ 5대암 건강검진 결과 샘플 데이터 생성 (홍길동)
  const sampleHealthCheckResults = {
    general: {
      exam_type: "일반건강검진",
      name: "홍길동",
      exam_date: "2025-05-09",
      institution_name: "장이편한내과의원",
      height: 172.6,
      weight: 78.1,
      bmi: 26.2,
      waist_circumference: 93.0,
      vision_left: "1.5",
      vision_right: "1.5",
      hearing_left: "정상",
      hearing_right: "정상",
      blood_pressure_systolic: 147,
      blood_pressure_diastolic: 104,
      blood_pressure_status: "고혈압",
      hemoglobin: 16.2,
      hemoglobin_status: "정상",
      blood_sugar: 101,
      blood_sugar_status: "공복혈당장애 의심",
      total_cholesterol: 200,
      hdl_cholesterol: 55,
      ldl_cholesterol: 120,
      triglycerides: 70,
      cholesterol_status: "정상",
      creatinine: 1.05,
      egfr: 77,
      kidney_status: "약간 감소",
      ast: 32,
      alt: 37,
      gamma_gtp: 35,
      liver_status: "정상",
      urinalysis: "정상",
      urine_protein: "음성",
      chest_disease: "정상",
      oral_exam: "정상",
      fecal_occult_blood: "음성",
      colon_exam_value: "2.80 ng/ml"
    },
    stomach: {
      exam_type: "위암검진",
      exam_date: "2025-05-09",
      name: "홍길동",
      gastric_exam_date: "2025년 5월 9일",
      observation_findings: "위염(위전정부, 전벽)",
      endoscopy_result: "위염(위전정부, 전벽)",
      judgment: "이상소견 없음 또는 위염",
      gastric_cancer_judgment: "소견이 위암의심, 조기위암, 진행위암인 경우에는 다음연도 1월말까지 위내시경검사를 받을 수 있습니다."
    },
    liver: {
      exam_type: "간암검진",
      exam_date: "2025-05-09",
      name: "홍길동",
      liver_exam_date: "2025년 5월 9일",
      liver_parenchyma: "지방간, 거친 에코",
      ultrasound_result: "지방간, 거친 에코",
      liver_judgment: "지방간, 거친 에코",
      liver_cancer_judgment: "구분에 따른 판정기",
      afp: 5.2
    },
    colon: {
      exam_type: "대장암검진",
      exam_date: "2025-05-09",
      name: "홍길동",
      fecal_occult_blood: "음성",
      colon_exam_value: "2.80 ng/ml"
    },
    cardiovascular: {
      exam_type: "심뇌혈관질환위험평가",
      name: "홍길동",
      assessment_date: "2025-05-12",
      exam_date: "2025-05-12",
      blood_pressure_systolic: 147,
      blood_pressure_diastolic: 104,
      blood_sugar: 101,
      total_cholesterol: 200,
      hdl_cholesterol: 55,
      ldl_cholesterol: 120,
      triglycerides: 70
    }
  }

  // 샘플 데이터를 sessionStorage에 저장
  sessionStorage.setItem('aiReply', sampleAIReply)
  sessionStorage.setItem('userName', '홍길동')
  sessionStorage.setItem('userAge', '45')
  sessionStorage.setItem('userGender', '남성')
  sessionStorage.setItem('mainSymptom', '복부 통증, 소화불량')
  sessionStorage.setItem('bodyArea', '복부')
  sessionStorage.setItem('bodyPart', '상복부')
  sessionStorage.setItem('isFallback', 'false')
  
  // ✅ 5대암 건강검진 결과 저장
  sessionStorage.setItem('healthCheckResults', JSON.stringify(sampleHealthCheckResults))
  console.log('✅ 샘플 5대암 건강검진 결과 저장:', sampleHealthCheckResults)
  
  // 결과 페이지로 이동
  router.push('/result')
}

const submitForm = async (skipRedirect = false) => {
  errorMessage.value = ''
  loading.value = true

  form.value.body_area = selectedArea.value
  form.value.body_part = selectedDetail.value

  // 로딩 표시로 스크롤 이동 (진행 상황을 보여주기 위해)
  await nextTick()
  const loadingContainer = document.querySelector('.loading-container')
  if (loadingContainer) {
    loadingContainer.scrollIntoView({ behavior: 'smooth', block: 'center' })
  } else {
    // 로딩 컨테이너가 아직 렌더링되지 않은 경우 약간의 딜레이 후 다시 시도
    setTimeout(() => {
      const container = document.querySelector('.loading-container')
      if (container) {
        container.scrollIntoView({ behavior: 'smooth', block: 'center' })
      }
    }, 100)
  }

  // 필수 항목 검증
  if (!form.value.name || !form.value.birthdate || !form.value.gender) {
    errorMessage.value = "❗ 이름, 생년월일, 성별은 필수 입력 항목입니다."
    loading.value = false
    return
  }

  // 🚨 RED FLAGS 체크
  const redFlagResult = checkRedFlags()
  if (redFlagResult.detected) {
    const confirmEmergency = confirm(
      `⚠️ 응급 증상 감지: ${redFlagResult.message}\n\n` +
      `이런 증상은 즉시 응급실 방문이 필요할 수 있습니다.\n` +
      `그래도 AI 진단을 계속 진행하시겠습니까?\n\n` +
      `"취소"를 누르시면 가까운 응급실 안내로 이동합니다.`
    )

    if (!confirmEmergency) {
      // 응급실 안내 페이지로 이동 (또는 경고 메시지 표시)
      alert('🚨 즉시 119에 전화하거나 가까운 응급실을 방문하세요!\n\n응급실: 119\n응급의료포털: www.e-gen.or.kr')
      loading.value = false
      return
    }
  }

  // 생년월일로 나이 계산
  const age = calculateAge(form.value.birthdate)

  if (age < 0 || age > 150) {
    errorMessage.value = "❗ 올바른 생년월일을 입력해주세요."
    loading.value = false
    return
  }

  // age 필드 추가 (서버 전송용)
  form.value.age = age

  // 건강검진 파일들을 FormData로 변환하여 전송
  const healthCheckFormData = new FormData()
  
  // 각 검진 유형별 파일들을 FormData에 추가
  let hasHealthCheckFiles = false
  for (const [examType, files] of Object.entries(healthCheckFiles.value)) {
    if (files && files.length > 0) {
      hasHealthCheckFiles = true
      for (const file of files) {
        healthCheckFormData.append('health_check_files', file)
        healthCheckFormData.append('health_check_exam_types', examType)
      }
    }
  }

  // 백엔드 전송을 위한 데이터 재구성
  const formattedData = {
    ...form.value,
    // 건강검진 데이터 추가
    health_check_data: healthCheckData.value,
    health_check_ai_analysis: healthCheckAiAnalysis.value,  // AI 닥터의 건강검진 분석
    // ✅ 각 검진 유형별 데이터 추가
    health_check_results: healthCheckResults.value,
    // 의료영상 데이터 추가 (※ base64 등 대용량 데이터는 포함하지 않음)
    // - medicalImageData.value: /api/upload-medical-image 응답의 요약 분석 데이터만 포함 (텍스트 위주, 용량 작음)
    medical_image_data: medicalImageData.value,
    // - medical_image_meta: 파일명/파일크기 등 해시 계산용 메타데이터만 별도로 전송 (용량 매우 작음)
    medical_image_meta: medicalImageFiles.value.map(fileData => ({
      filename: fileData.file?.name || fileData.data?.filename || '',
      file_size: fileData.file?.size || fileData.data?.file_size || 0,
      file_type: fileData.data?.file_type || fileData.file?.type || '',
      shooting_date: fileData.shooting_date || '' // 촬영날짜 추가
    })),

    // ✅ Harrison 기반 필드들을 개별적으로 유지 (DB 저장용)
    onset_type: form.value.onset_type,
    aggravating_factors: form.value.aggravating_factors,
    relieving_factors: form.value.relieving_factors,
    pain_intensity: form.value.pain_intensity,
    pain_nature: form.value.pain_nature,
    chronic_diseases: form.value.chronic_diseases,
    heart_disease: form.value.heart_disease,
    respiratory_disease: form.value.respiratory_disease,
    cancer_history: form.value.cancer_history,
    surgery_history: form.value.surgery_history,
    current_medications: form.value.current_medications,
    anticoagulant: form.value.anticoagulant,
    steroid: form.value.steroid,
    allergies: form.value.allergies,
    smoking: form.value.smoking,
    smoking_amount: form.value.smoking_amount,
    alcohol: form.value.alcohol,
    alcohol_amount: form.value.alcohol_amount,
    sleep_hours: form.value.sleep_hours,
    stress_level: form.value.stress_level,
    family_history: form.value.family_history,
    recent_travel: form.value.recent_travel,
    trauma: form.value.trauma,

    // 과거력을 문자열로 통합 (AI 프롬프트용)
    history: [
      form.value.chronic_diseases.join(', '),
      form.value.heart_disease ? '심장질환' : '',
      form.value.respiratory_disease ? '천식/COPD' : '',
      form.value.cancer_history ? `암 이력: ${form.value.cancer_history}` : '',
      form.value.surgery_history ? `수술 이력: ${form.value.surgery_history}` : '',
      form.value.current_medications ? `복용약: ${form.value.current_medications}` : '',
      form.value.anticoagulant ? '항응고제 복용 중' : '',
      form.value.steroid ? '스테로이드 복용 중' : '',
      form.value.allergies ? `알레르기: ${form.value.allergies}` : ''
    ].filter(Boolean).join(', '),

    // 증상 정보 (AI 프롬프트용 - started_when은 그대로 유지)
    started_when: form.value.started_when + (form.value.onset_type ? ` (${form.value.onset_type})` : ''),

    // 증상 경과 (AI 프롬프트용 - progression은 그대로 유지하고 추가 정보만 덧붙임)
    progression: [
      form.value.progression,
      form.value.aggravating_factors ? `악화요인: ${form.value.aggravating_factors}` : '',
      form.value.relieving_factors ? `완화요인: ${form.value.relieving_factors}` : '',
      form.value.pain_intensity ? `통증강도: ${form.value.pain_intensity}/10` : '',
      form.value.pain_nature ? `통증성질: ${form.value.pain_nature}` : ''
    ].filter(Boolean).join(', '),

    // 노출 및 위험요소 통합 (AI 프롬프트용)
    exposure: [
      form.value.exposure,
      form.value.recent_travel ? `여행: ${form.value.recent_travel}` : '',
      form.value.trauma ? `외상: ${form.value.trauma}` : '',
      form.value.family_history ? `가족력: ${form.value.family_history}` : ''
    ].filter(Boolean).join(', '),

    // 기타 정보에 생활습관 추가 (AI 프롬프트용)
    etc: [
      form.value.etc,
      form.value.smoking ? `흡연: ${form.value.smoking}${form.value.smoking_amount ? ' (' + form.value.smoking_amount + ')' : ''}` : '',
      form.value.alcohol ? `음주: ${form.value.alcohol}${form.value.alcohol_amount ? ' (' + form.value.alcohol_amount + ')' : ''}` : '',
      form.value.sleep_hours ? `수면: ${form.value.sleep_hours}` : '',
      form.value.stress_level ? `스트레스: ${form.value.stress_level}` : ''
    ].filter(Boolean).join(', ')
  }

  // 🔍 전송 전 Harrison 필드 디버깅 로그
  console.log("=".repeat(80))
  console.log("🔍 [1단계] form.value에서 원본 데이터 확인:")
  console.log("  form.value.onset_type:", form.value.onset_type)
  console.log("  form.value.aggravating_factors:", form.value.aggravating_factors)
  console.log("  form.value.relieving_factors:", form.value.relieving_factors)
  console.log("  form.value.pain_intensity:", form.value.pain_intensity)
  console.log("  form.value.pain_nature:", form.value.pain_nature)
  console.log("  form.value.smoking:", form.value.smoking)
  console.log("  form.value.alcohol:", form.value.alcohol)
  console.log("  form.value.sleep_hours:", form.value.sleep_hours)
  console.log("  form.value.stress_level:", form.value.stress_level)
  console.log("  form.value.family_history:", form.value.family_history)
  console.log("  form.value.recent_travel:", form.value.recent_travel)
  console.log("  form.value.trauma:", form.value.trauma)
  console.log("=".repeat(80))
  console.log("🔍 [2단계] formattedData에 포함된 Harrison 필드 확인:")
  console.log("  onset_type:", formattedData.onset_type)
  console.log("  aggravating_factors:", formattedData.aggravating_factors)
  console.log("  relieving_factors:", formattedData.relieving_factors)
  console.log("  pain_intensity:", formattedData.pain_intensity)
  console.log("  pain_nature:", formattedData.pain_nature)
  console.log("  smoking:", formattedData.smoking)
  console.log("  alcohol:", formattedData.alcohol)
  console.log("  sleep_hours:", formattedData.sleep_hours)
  console.log("  stress_level:", formattedData.stress_level)
  console.log("  family_history:", formattedData.family_history)
  console.log("  recent_travel:", formattedData.recent_travel)
  console.log("  trauma:", formattedData.trauma)
  console.log("=".repeat(80))
  console.log("🔍 [3단계] 전체 formattedData JSON:")
  console.log(JSON.stringify(formattedData, null, 2))
  console.log("=".repeat(80))

  try {
    // 진행 상황 표시 시작
    loadingMessage.value = '🔍 증상을 분석하고 있습니다...'
    loadingProgress.value = 10
    loadingSubtext.value = '동의보감 및 의학 데이터 검색 중'

    // 진행 상황 업데이트 (2초 후)
    setTimeout(() => {
      if (loading.value) {
        loadingMessage.value = '🤖 AI 진단을 수행하고 있습니다...'
        loadingProgress.value = 30
        loadingSubtext.value = 'Harrison 내과학 기반 분석 진행 중'
      }
    }, 2000)

    // 진행 상황 업데이트 (7초 후)
    setTimeout(() => {
      if (loading.value) {
        loadingMessage.value = '🏥 병원 및 치료 정보를 조회하고 있습니다...'
        loadingProgress.value = 60
        loadingSubtext.value = '건강보험심사평가원 데이터 조회 중'
      }
    }, 7000)

    // 진행 상황 업데이트 (15초 후)
    setTimeout(() => {
      if (loading.value) {
        loadingMessage.value = '📊 진단 결과를 정리하고 있습니다...'
        loadingProgress.value = 85
        loadingSubtext.value = '거의 완료되었습니다'
      }
    }, 15000)

    // ✅ JWT 토큰을 헤더에 포함해서 전송
    const headers = {}
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
      console.log("✅ JWT 토큰 포함해서 전송:", token.substring(0, 20) + "...")
    } else {
      console.log("⚠️ 토큰 없음 - 비회원 문진으로 전송")
    }

    // 건강검진 파일이 있으면 FormData로 전송, 없으면 JSON으로 전송
    let res
    if (hasHealthCheckFiles) {
      // FormData에 문진 데이터 추가
      for (const [key, value] of Object.entries(formattedData)) {
        if (value !== null && value !== undefined) {
          if (typeof value === 'object' && !(value instanceof File)) {
            healthCheckFormData.append(key, JSON.stringify(value))
          } else {
            healthCheckFormData.append(key, value)
          }
        }
      }
      
      // FormData 크기 계산 및 로깅
      let totalSize = 0
      let fileCount = 0
      let totalFileSize = 0
      for (const [key, value] of healthCheckFormData.entries()) {
        if (value instanceof File) {
          fileCount++
          totalFileSize += value.size
          totalSize += value.size
          console.log(`📁 파일 ${fileCount}: ${value.name}, 크기: ${(value.size / 1024 / 1024).toFixed(2)}MB`)
        } else if (typeof value === 'string') {
          totalSize += new Blob([value]).size
        }
      }
      console.log("📤 건강검진 파일 포함하여 FormData로 전송")
      console.log("📤 요청 URL: /chat")
      console.log("📤 FormData 키 개수:", Array.from(healthCheckFormData.keys()).length)
      console.log(`📤 총 파일 수: ${fileCount}개`)
      console.log(`📤 총 파일 크기: ${(totalFileSize / 1024 / 1024).toFixed(2)}MB`)
      console.log(`📤 예상 요청 크기: ${(totalSize / 1024 / 1024).toFixed(2)}MB (${totalSize} bytes)`)
      console.log("📤 헤더:", headers)
      res = await axios.post("/chat", healthCheckFormData, { 
        headers: {
          ...headers,
          'Content-Type': 'multipart/form-data'
        },
        timeout: 900000, // 15분 타임아웃 (여러 파일 처리에 충분한 시간 확보)
        onUploadProgress: (progressEvent) => {
          if (progressEvent.total) {
            const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total)
            console.log(`📤 업로드 진행률: ${percentCompleted}% (${(progressEvent.loaded / 1024 / 1024).toFixed(2)}MB / ${(progressEvent.total / 1024 / 1024).toFixed(2)}MB)`)
          }
        }
      })
      console.log("📥 응답 수신:", res.status, res.statusText)
    } else {
      console.log("📤 JSON 데이터로 전송")
      console.log("📤 요청 URL: /chat")
      console.log("📤 데이터 키:", Object.keys(formattedData))
      console.log("📤 헤더:", headers)
      res = await axios.post("/chat", formattedData, { 
        headers,
        timeout: 900000 // 15분 타임아웃 (여러 파일 처리에 충분한 시간 확보)
      })
      console.log("📥 응답 수신:", res.status, res.statusText)
    }

    // 완료
    loadingProgress.value = 100

    // AI 응답 결과 저장
    sessionStorage.setItem('aiReply', res.data.reply);
    sessionStorage.setItem('cancerType', res.data.cancer || '');
    sessionStorage.setItem('cancerInfo', JSON.stringify(res.data.cancer_info || []));
    sessionStorage.setItem('isFallback', (res.data.fallback || false).toString());
    // ✅ 치료 방법 테이블 데이터 저장
    sessionStorage.setItem('treatmentList', JSON.stringify(res.data.treatment_list || []));
    // ✅ 🏥 건강보험심사평가원 병원 정보 저장
    sessionStorage.setItem('hospitalList', JSON.stringify(res.data.hospital_list || []));
    sessionStorage.setItem('diagnosedDisease', res.data.diagnosed_disease || '');
    // ✅ 🏥 국립암센터 간 관련 치료 정보 저장
    if (res.data.liver_treatment_info) {
      sessionStorage.setItem('liverTreatmentInfo', JSON.stringify(res.data.liver_treatment_info));
    }
    // ✅ 건강검진 데이터 저장
    if (healthCheckData.value) {
      sessionStorage.setItem('healthCheckData', JSON.stringify(healthCheckData.value));
    }
    if (healthCheckAiAnalysis.value) {
      sessionStorage.setItem('healthCheckAiAnalysis', JSON.stringify(healthCheckAiAnalysis.value));
    }
    
    // ✅ 5대 암검진 결과서 저장 (서버 응답 또는 기존 데이터)
    if (res.data.health_check_results && Object.keys(res.data.health_check_results).length > 0) {
      // 서버에서 분석된 결과가 있으면 사용
      sessionStorage.setItem('healthCheckResults', JSON.stringify(res.data.health_check_results));
      console.log('✅ 5대 암검진 결과서 저장 (서버 응답):', res.data.health_check_results);
    } else if (healthCheckResults.value && Object.keys(healthCheckResults.value).some(key => healthCheckResults.value[key] !== null)) {
      // 기존 데이터가 있으면 사용
      sessionStorage.setItem('healthCheckResults', JSON.stringify(healthCheckResults.value));
      console.log('✅ 5대 암검진 결과서 저장 (기존 데이터):', healthCheckResults.value);
    }

    // ✅ 의료영상 데이터 저장 (AI 분석 결과 포함)
    if (res.data.medical_image_analyses && res.data.medical_image_analyses.length > 0) {
      // AI 분석 결과를 기존 의료영상 데이터와 병합
      const medicalImageResults = res.data.medical_image_analyses
      sessionStorage.setItem('medicalImageAnalyses', JSON.stringify(medicalImageResults))
      console.log('✅ 의료영상 AI 분석 결과 저장:', medicalImageResults)
    }
    
    // 의료영상 파일 메타데이터만 저장 (base64 이미지는 용량이 커서 저장하지 않음)
    // 이미지는 서버에 업로드되어 있으므로 필요시 서버에서 다시 가져올 수 있음
    if (medicalImageFiles.value && medicalImageFiles.value.length > 0) {
      const fileDataList = medicalImageFiles.value.map(fileData => ({
        filename: fileData.file?.name || fileData.data?.filename || '',
        mime_type: fileData.data?.mime_type || fileData.file?.type || '',
        file_type: fileData.data?.file_type || '',
        shooting_date: fileData.shooting_date || '', // 촬영날짜 추가
        // base64_image는 용량이 너무 커서 저장하지 않음 (sessionStorage 용량 제한 초과 방지)
        // 이미지는 서버에 업로드되어 있으므로 필요시 서버 API로 다시 가져올 수 있음
      }))
      try {
        sessionStorage.setItem('medicalImageFiles', JSON.stringify(fileDataList))
        console.log('✅ 의료영상 파일 메타데이터 저장:', fileDataList.length, '개')
      } catch (e) {
        console.warn('⚠️ 의료영상 파일 메타데이터 저장 실패 (용량 초과):', e)
        // 저장 실패해도 계속 진행 (메타데이터만 저장하지 않음)
      }
    }

    // 원본 문진 데이터도 저장 (챗봇 전달용)
    sessionStorage.setItem('userName', form.value.name);
    sessionStorage.setItem('userBirthdate', form.value.birthdate);
    sessionStorage.setItem('userAge', age.toString());
    sessionStorage.setItem('userGender', form.value.gender);
    sessionStorage.setItem('userPhone', form.value.phone);

    // 주소 + 상세주소 결합
    const fullAddress = form.value.addressDetail
      ? `${form.value.address} ${form.value.addressDetail}`
      : form.value.address;
    sessionStorage.setItem('userAddress', fullAddress);

    sessionStorage.setItem('mainSymptom', form.value.main_symptom);
    sessionStorage.setItem('bodyArea', selectedArea.value);
    sessionStorage.setItem('bodyPart', selectedDetail.value);
    sessionStorage.setItem('startedWhen', form.value.started_when);
    sessionStorage.setItem('progression', form.value.progression);
    sessionStorage.setItem('additionalSymptoms', form.value.additional_symptoms);
    sessionStorage.setItem('history', form.value.history);
    sessionStorage.setItem('exposure', form.value.exposure);
    sessionStorage.setItem('etc', form.value.etc);

    window.scrollTo(0, 0);
    
    // ✅ skipRedirect 파라미터 확인 추가
    if (!skipRedirect) {
      router.push('/result')
    }
  } catch (e) {
    console.error('AI 진단 요청 오류:', e)
    console.error('오류 상세:', {
      message: e.message,
      code: e.code,
      response: e.response?.data,
      status: e.response?.status,
      statusText: e.response?.statusText
    })
    
    // 상세한 에러 메시지 표시
    let errorMsg = '알 수 없는 오류가 발생했습니다.'
    
    if (e.code === 'ECONNABORTED' || e.message?.includes('timeout')) {
      // 타임아웃 오류
      errorMsg = '요청 시간이 초과되었습니다. 여러 파일 처리가 진행 중입니다. 잠시 후 다시 시도해주세요.'
    } else if (e.response) {
      // 서버가 응답했지만 에러 상태 코드 반환
      const status = e.response.status
      if (status === 502 || status === 503) {
        errorMsg = '서버가 일시적으로 과부하 상태입니다. 일반건강검진 파일과 의료영상 파일 20여개를 모두 처리 중입니다. 잠시 후 다시 시도해주세요. (파일 처리에는 최대 15분이 소요될 수 있습니다)'
      } else if (status === 500) {
        const serverError = e.response.data?.error || e.response.data?.reply || e.message
        if (serverError.includes('메모리') || serverError.includes('memory')) {
          errorMsg = '서버 메모리 부족으로 처리할 수 없습니다. 잠시 후 다시 시도해주세요.'
        } else if (serverError.includes('타임아웃') || serverError.includes('timeout')) {
          errorMsg = '파일 처리 시간이 초과되었습니다. 일반건강검진 파일과 의료영상 파일 20여개를 모두 처리 중입니다. 잠시 후 다시 시도해주세요.'
        } else {
          errorMsg = `서버 오류: ${serverError}`
        }
      } else {
        errorMsg = `서버 오류 (${status}): ${e.response.data?.error || e.response.data?.reply || e.message}`
      }
    } else if (e.request) {
      // 요청은 보냈지만 응답을 받지 못함
      errorMsg = '서버 응답이 없습니다. 네트워크 연결을 확인하거나 잠시 후 다시 시도해주세요. 건강검진 파일이 많은 경우 처리에 시간이 걸릴 수 있습니다.'
    } else {
      // 요청 설정 중 에러 발생
      errorMsg = `요청 오류: ${e.message}`
    }
    
    errorMessage.value = `❗ ${errorMsg}`
    loading.value = false
    loadingProgress.value = 0
    loadingMessage.value = ''
    loadingSubtext.value = ''
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* 골드 테마 CSS 변수 */
:root {
  --gold-primary: #D4AF37;
  --gold-dark: #B8860B;
  --gold-light: #F5DEB3;
  --gold-accent: #FFD700;
  --bronze: #CD7F32;
  --cream: #FFFEF0;
  --text-dark: #1a1a1a;
}

/* 전체 페이지 래퍼 */
.form-page-wrapper {
  background: linear-gradient(to bottom, #FFFEF0, #FFF8E7);
  min-height: 100vh;
  display: flex;
  gap: 16px;
  max-width: 100%;
  margin: 0;
  padding: 16px;
}

/* 왼쪽 사이드바 - 고정폭 */
.left-sidebar {
  display: none;
}

/* 일반건강검진 결과가 있을 때 좌측 사이드바 숨기기 */
.form-page-wrapper:has(.health-check-pdf-format) .left-sidebar {
  display: none;
}

.form-page-wrapper:has(.health-check-pdf-format) {
  gap: 0;
  padding: 16px;
}

/* 가이드 섹션 */
.guide-section {
  margin-bottom: 30px;
  background: linear-gradient(135deg, #FFFFFF 0%, #FFFEF0 100%);
  border-radius: 12px;
  box-shadow: 0 3px 12px rgba(212, 175, 55, 0.2);
  border: 1px solid rgba(212, 175, 55, 0.3);
  overflow: hidden;
}

/* 가이드 헤더 - 클릭 가능 */
.guide-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  user-select: none;
  transition: background-color 0.2s ease;
  padding: 0;
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 100%);
  border-radius: 10px 10px 0 0;
}

.guide-header:hover {
  background: linear-gradient(135deg, #FFD700 0%, #D4AF37 100%);
}

/* 가이드 타이틀 - 금빛 배경 */
.guide-title {
  font-size: 1.1rem;
  font-weight: 700;
  margin: 0;
  color: #1a1a1a;
  padding: 12px 16px;
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
  flex: 1;
}

/* 아코디언 아이콘 */
.accordion-icon {
  display: inline-block;
  font-size: 0.8rem;
  color: #D4AF37;
  transition: transform 0.3s ease;
  margin-left: 12px;
  font-weight: bold;
}

.accordion-icon.expanded {
  transform: rotate(180deg);
}

/* 가이드 콘텐츠 - 아코디언 */
.guide-content {
  max-height: 0;
  overflow: hidden;
  transition: max-height 0.3s ease, padding 0.3s ease;
  padding: 0 16px;
  border-radius: 0 0 12px 12px;
}

.guide-content.expanded {
  max-height: 1000px;
  padding: 16px;
  background: linear-gradient(135deg, #FFFFFF 0%, #FFFEF0 100%);
}

/* 메인 콘텐츠 영역 */
.main-content {
  flex: 1;
  min-width: 0;
  padding: 0;
}

/* 페이지 제목 - 금빛 배경 */
.form-page-title {
  font-size: 1.75rem;
  font-weight: 800;
  margin-bottom: 20px;
  text-align: center;
  background: linear-gradient(135deg, #D4AF37 0%, #FFD700 50%, #D4AF37 100%);
  color: #1a1a1a;
  padding: 16px 32px;
  border-radius: 12px;
  box-shadow:
    0 4px 15px rgba(212, 175, 55, 0.3),
    inset 0 1px 3px rgba(255, 255, 255, 0.4);
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
}

/* 정보 박스 */
.info-box {
  margin-top: 20px;
  padding: 12px 14px;
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8E7 100%);
  border-left: 3px solid #D4AF37;
  border-radius: 8px;
  box-shadow: 0 3px 10px rgba(212, 175, 55, 0.2);
}

.warning-box {
  background: linear-gradient(135deg, #FFD700 0%, #F5DEB3 100%);
  border-left-color: #B8860B;
}

.info-box p {
  color: #2C1810;
  font-weight: 600;
  line-height: 1.5;
  font-size: 13px;
}

/* 폼 섹션 - 금빛 테마 */
.form-section {
  margin-top: 30px;
  margin-bottom: 30px;
  background: linear-gradient(135deg, #FFFFFF 0%, #FFFEF0 100%);
  padding: 30px 40px;
  border-radius: 20px;
  box-shadow: 0 8px 25px rgba(212, 175, 55, 0.2);
  border: 2px solid rgba(212, 175, 55, 0.3);
  font-size: 16px;
}

.form-item {
  margin-bottom: 16px;
  display: grid;
  grid-template-columns: 200px 1fr;
  gap: 20px;
  align-items: center;
}

label {
  font-weight: 700;
  margin-bottom: 0;
  display: block;
  font-size: 16px;
  color: #2C1810;
  text-align: right;
  padding-right: 10px;
}

input,
select {
  width: 100%;
  padding: 10px 14px;
  font-size: 16px;
  border: 2px solid rgba(212, 175, 55, 0.3);
  border-radius: 8px;
  background: #FFFFFF;
  transition: all 0.3s ease;
  color: #1a1a1a;
}

input:focus,
select:focus {
  outline: none;
  border-color: #D4AF37;
  box-shadow: 0 0 0 3px rgba(212, 175, 55, 0.1);
  background: #FFFEF0;
}

input::placeholder {
  color: #999;
}

/* 생년월일 입력 래퍼 */
.birthdate-input-wrapper {
  display: flex;
  gap: 8px;
  align-items: center;
  width: 100%;
}

.birth-input {
  padding: 10px 14px;
  font-size: 16px;
  border: 2px solid rgba(212, 175, 55, 0.3);
  border-radius: 8px;
  background: #FFFFFF;
  transition: all 0.3s ease;
  color: #1a1a1a;
  text-align: center;
  font-weight: 500;
}

.birth-input:focus {
  outline: none;
  border-color: #D4AF37;
  box-shadow: 0 0 0 3px rgba(212, 175, 55, 0.1);
  background: #FFFEF0;
}

.birth-input::placeholder {
  color: #999;
  font-size: 14px;
}

.birth-year {
  flex: 2;
  max-width: 100px;
}

.birth-month,
.birth-day {
  flex: 1;
  max-width: 60px;
}

.birth-separator {
  color: #5C4033;
  font-weight: 600;
  font-size: 18px;
}

/* 주소 입력 래퍼 */
.address-input-wrapper {
  display: flex;
  gap: 10px;
  align-items: center;
  width: 100%;
}

.address-input-wrapper input {
  flex: 1;
}

/* 주소 검색 버튼 */
.address-search-btn {
  flex-shrink: 0;
  width: 50px;
  height: 46px;
  background: linear-gradient(135deg, #FFD700 0%, #D4AF37 100%);
  border: 2px solid #B8860B;
  border-radius: 8px;
  font-size: 1.3rem;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow:
    0 3px 10px rgba(212, 175, 55, 0.4),
    inset 0 1px 2px rgba(255, 255, 255, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
}

.address-search-btn:hover {
  background: linear-gradient(135deg, #FFE55C 0%, #FFD700 100%);
  transform: translateY(-2px);
  box-shadow:
    0 5px 15px rgba(212, 175, 55, 0.6),
    inset 0 1px 3px rgba(255, 255, 255, 0.5);
  border-color: #8B6914;
}

.address-search-btn:active {
  transform: translateY(0);
  box-shadow:
    0 2px 5px rgba(212, 175, 55, 0.4),
    inset 0 1px 2px rgba(255, 255, 255, 0.3);
}

/* 제출 버튼 - 금빛 그라데이션 */
.sample-button {
  width: 100%;
  padding: 14px 24px;
  background: linear-gradient(135deg, #6c757d 0%, #5a6268 100%);
  color: white;
  border: none;
  border-radius: 12px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  margin-top: 10px;
  box-shadow: 0 4px 12px rgba(108, 117, 125, 0.3);
}

.sample-button:hover {
  background: linear-gradient(135deg, #5a6268 0%, #495057 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(108, 117, 125, 0.4);
}

.sample-button:active {
  transform: translateY(0);
  box-shadow: 0 2px 8px rgba(108, 117, 125, 0.3);
}

.submit-button {
  margin-top: 30px;
  width: 100%;
  background: linear-gradient(145deg, #FFD700 0%, #D4AF37 100%);
  color: #1a1a1a;
  font-size: 1.25rem;
  padding: 18px 30px;
  border: 3px solid #B8860B;
  border-radius: 15px;
  cursor: pointer;
  font-weight: 800;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow:
    0 8px 20px rgba(212, 175, 55, 0.5),
    0 4px 10px rgba(0, 0, 0, 0.1),
    inset 0 2px 4px rgba(255, 255, 255, 0.4),
    inset 0 -2px 4px rgba(184, 134, 11, 0.3);
  text-shadow: 0 1px 3px rgba(255, 255, 255, 0.6);
  letter-spacing: 0.5px;
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

/* 버튼 빛나는 효과 */
.submit-button::before {
  content: '';
  position: absolute;
  top: -50%;
  left: -50%;
  width: 200%;
  height: 200%;
  background: linear-gradient(
    45deg,
    transparent 30%,
    rgba(255, 255, 255, 0.3) 50%,
    transparent 70%
  );
  transform: rotate(45deg);
  animation: shimmer 3s infinite;
}

@keyframes shimmer {
  0% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
  100% { transform: translateX(100%) translateY(100%) rotate(45deg); }
}

.submit-button:hover {
  background: linear-gradient(145deg, #FFE55C 0%, #FFD700 100%);
  transform: translateY(-4px) scale(1.02);
  box-shadow:
    0 12px 30px rgba(212, 175, 55, 0.7),
    0 6px 15px rgba(0, 0, 0, 0.15),
    inset 0 2px 6px rgba(255, 255, 255, 0.5),
    inset 0 -2px 6px rgba(184, 134, 11, 0.4);
  border-color: #8B6914;
}

.submit-button:active {
  transform: translateY(-1px) scale(0.98);
  box-shadow:
    0 4px 15px rgba(212, 175, 55, 0.5),
    0 2px 5px rgba(0, 0, 0, 0.1),
    inset 0 1px 3px rgba(255, 255, 255, 0.3),
    inset 0 -1px 3px rgba(184, 134, 11, 0.4);
}

/* 버튼 텍스트 및 아이콘 */
.submit-button > * {
  position: relative;
  z-index: 1;
}

/* 버튼 아이콘 */
.button-icon {
  font-size: 1.3rem;
  animation: pulse-icon 2s infinite;
  filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.2));
}

@keyframes pulse-icon {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.15); }
}

/* 버튼 화살표 */
.button-arrow {
  font-size: 1.4rem;
  font-weight: 900;
  transition: transform 0.3s ease;
  filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.2));
}

.submit-button:hover .button-arrow {
  transform: translateX(5px);
  animation: arrow-bounce 0.6s infinite;
}

@keyframes arrow-bounce {
  0%, 100% { transform: translateX(5px); }
  50% { transform: translateX(10px); }
}

/* 로딩 메시지 */
/* 로딩 컨테이너 */
.loading-container {
  text-align: center;
  padding: 40px 20px;
  margin: 30px 0;
  background: linear-gradient(135deg, #FFFEF0, #FFF8E7);
  border: 2px solid var(--gold-primary);
  border-radius: 15px;
  box-shadow: 0 4px 15px rgba(212, 175, 55, 0.2);
}

/* 로딩 스피너 */
.loading-spinner {
  width: 60px;
  height: 60px;
  margin: 0 auto 20px;
  border: 5px solid #F5DEB3;
  border-top: 5px solid var(--gold-primary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 로딩 텍스트 */
.loading-text {
  font-size: 1.3rem;
  font-weight: 700;
  color: var(--gold-dark);
  margin-bottom: 15px;
}

/* 진행 바 컨테이너 */
.loading-progress {
  width: 80%;
  max-width: 400px;
  height: 8px;
  margin: 20px auto;
  background: #F5DEB3;
  border-radius: 10px;
  overflow: hidden;
}

/* 진행 바 */
.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, var(--gold-primary), var(--gold-accent));
  border-radius: 10px;
  transition: width 0.5s ease;
  animation: shimmer 2s infinite;
}

@keyframes shimmer {
  0% { opacity: 0.8; }
  50% { opacity: 1; }
  100% { opacity: 0.8; }
}

/* 로딩 서브텍스트 */
.loading-subtitle {
  font-size: 0.95rem;
  color: #666;
  margin-top: 10px;
  font-style: italic;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.6; }
}

/* 에러 메시지 */
.error-message {
  margin-top: 16px;
  color: #B8860B;
  background: linear-gradient(135deg, #FFD700 0%, #F5DEB3 100%);
  padding: 12px;
  border-radius: 8px;
  font-weight: 700;
  text-align: center;
  font-size: 15px;
  border: 2px solid #B8860B;
  box-shadow: 0 4px 15px rgba(184, 134, 11, 0.3);
}

/* 가이드 영역 리스트 */
.left-sidebar ul {
  color: #5C4033;
  line-height: 1.7;
  font-size: 14px;
}

.left-sidebar li {
  margin-bottom: 10px;
}

/* PC 화면 - 넓게 */
@media (min-width: 1024px) {
  .form-page-wrapper {
    padding: 30px 60px;
    gap: 60px;
  }

  .left-sidebar {
    width: 350px;
  }

  .form-section {
    padding: 35px 50px;
  }

  .form-page-title {
    font-size: 2rem;
    padding: 18px 40px;
  }
}

/* 태블릿 */
@media (min-width: 768px) and (max-width: 1023px) {
  .form-page-wrapper {
    padding: 25px 30px;
    gap: 30px;
  }

  .left-sidebar {
    width: 280px;
  }

  .form-section {
    padding: 30px 35px;
  }

  .form-item {
    grid-template-columns: 160px 1fr;
    gap: 15px;
  }

  label {
    font-size: 15px;
  }
}

/* 섹션 구분선 */
.section-divider {
  height: 2px;
  background: linear-gradient(90deg, transparent 0%, #D4AF37 50%, transparent 100%);
  margin: 30px 0 20px 0;
}

/* 섹션 헤더 (클릭 가능) */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 20px;
  background: linear-gradient(135deg, #FFD700 0%, #D4AF37 100%);
  border-radius: 10px;
  cursor: pointer;
  margin-bottom: 15px;
  box-shadow: 0 3px 12px rgba(212, 175, 55, 0.3);
  transition: all 0.3s ease;
  border: 2px solid #B8860B;
}

.section-header:hover {
  background: linear-gradient(135deg, #FFE55C 0%, #FFD700 100%);
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(212, 175, 55, 0.5);
}

.section-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: #1a1a1a;
  text-shadow: 0 1px 2px rgba(255, 255, 255, 0.5);
}

.section-required {
  background: #B8860B;
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 700;
}

.section-optional {
  background: #5C4033;
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 700;
}

/* 섹션 내용 */
.section-content {
  padding: 10px 0;
  animation: slideDown 0.3s ease;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 체크박스 그룹 */
.checkbox-group {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
  align-items: center;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #2C1810;
  cursor: pointer;
  padding: 8px 14px;
  background: #FFFEF0;
  border: 2px solid rgba(212, 175, 55, 0.3);
  border-radius: 8px;
  transition: all 0.3s ease;
}

.checkbox-label:hover {
  background: #FFF8E7;
  border-color: #D4AF37;
}

.checkbox-label input[type="checkbox"] {
  width: 18px;
  height: 18px;
  cursor: pointer;
  accent-color: #D4AF37;
}

/* 모바일 */
@media (max-width: 767px) {
  .form-page-wrapper {
    flex-direction: column;
    padding: 15px;
    gap: 0;
  }

  .left-sidebar {
    display: none !important;
  }

  .main-content {
    padding: 0;
  }

  .form-section {
    padding: 25px 20px;
    margin-top: 20px;
    margin-bottom: 20px;
  }

  .form-page-title {
    font-size: 1.5rem;
    padding: 16px 24px;
    margin-bottom: 20px;
  }

  .form-item {
    grid-template-columns: 1fr;
    gap: 8px;
    margin-bottom: 20px;
  }

  label {
    font-size: 16px;
    text-align: left;
    padding-right: 0;
  }

  input,
  select {
    padding: 12px 14px;
    font-size: 16px;
  }

  .submit-button {
    font-size: 1.1rem;
    padding: 16px 24px;
    margin-top: 25px;
  }

  .button-icon {
    font-size: 1.2rem;
  }

  .button-arrow {
    font-size: 1.3rem;
  }

  .birth-input {
    padding: 12px 14px;
    font-size: 0.95rem;
  }

  .birth-year {
    max-width: 80px;
  }

  .birth-month,
  .birth-day {
    max-width: 55px;
  }

  .birth-separator {
    font-size: 16px;
  }

  .section-divider {
    margin: 20px 0 15px 0;
  }

  .section-header {
    padding: 12px 16px;
  }

  .section-title {
    font-size: 1rem;
  }

  .checkbox-group {
    flex-direction: column;
    align-items: flex-start;
  }

  .checkbox-label {
    width: 100%;
  }
}

/* 데스크톱 가로폭 확장 */
@media (min-width: 1280px) {
  .form-page-wrapper {
    max-width: 1920px;
    gap: 56px;
    padding: 32px 40px;
  }

  .left-sidebar {
    width: 380px;
  }

  .main-content {
    padding: 0 40px;
  }
}

/* 건강검진 업로드 영역 스타일 */
.health-check-upload-area {
  padding: 20px;
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8E7 100%);
  border-radius: 12px;
  border: 2px dashed rgba(212, 175, 55, 0.4);
}

/* 건강검진 카드 그리드 */
.health-check-cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

/* 일반건강검진 결과가 있을 때 전체 너비 사용 */
.health-check-cards-grid > .health-check-card:has(.health-check-pdf-format) {
  grid-column: 1 / -1;
  width: 100%;
  max-width: 100%;
}

/* 의료영상 업로드 영역 스타일 */
.medical-image-upload-area {
  padding: 20px;
  background: linear-gradient(135deg, #F0F8FF 0%, #E7F3FF 100%);
  border-radius: 12px;
  border: 2px dashed rgba(70, 130, 180, 0.4);
}

.upload-description {
  margin-bottom: 20px;
}

.info-text {
  color: #2C1810;
  font-size: 15px;
  line-height: 1.6;
  margin-bottom: 8px;
  font-weight: 600;
}

.supported-formats {
  color: #666;
  font-size: 13px;
  font-style: italic;
}

.upload-button-wrapper {
  display: flex;
  justify-content: center;
  margin: 20px 0;
}

.upload-button {
  background: linear-gradient(145deg, #FFD700 0%, #D4AF37 100%);
  color: #1a1a1a;
  font-size: 1.1rem;
  padding: 14px 28px;
  border: 2px solid #B8860B;
  border-radius: 10px;
  cursor: pointer;
  font-weight: 700;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(212, 175, 55, 0.4);
}

.upload-button:hover {
  background: linear-gradient(145deg, #FFE55C 0%, #FFD700 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(212, 175, 55, 0.6);
}

.upload-progress-summary {
  margin-top: 15px;
  padding: 12px;
  background: #FFF8E7;
  border-radius: 8px;
  border: 1px solid #D4AF37;
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 600;
  color: #B8860B;
}

.uploaded-files-container {
  margin-top: 20px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.uploaded-file-item {
  padding: 15px;
  background: white;
  border-radius: 10px;
  border: 2px solid rgba(212, 175, 55, 0.3);
  transition: all 0.3s ease;
}

.uploaded-file-item:hover {
  border-color: rgba(212, 175, 55, 0.6);
  box-shadow: 0 2px 8px rgba(212, 175, 55, 0.2);
}

.file-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}

.shooting-date-input-wrapper {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 10px;
  padding: 10px;
  background: #F8F9FA;
  border-radius: 8px;
}

.shooting-date-label {
  font-size: 14px;
  font-weight: 600;
  color: #2C1810;
  white-space: nowrap;
}

.shooting-date-input {
  flex: 1;
  padding: 8px 12px;
  border: 2px solid rgba(212, 175, 55, 0.3);
  border-radius: 6px;
  font-size: 14px;
  color: #2C1810;
  background: white;
  transition: all 0.3s ease;
}

.shooting-date-input:focus {
  outline: none;
  border-color: #D4AF37;
  box-shadow: 0 0 0 3px rgba(212, 175, 55, 0.1);
}

.file-name {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 15px;
  font-weight: 600;
  color: #2C1810;
  flex: 1;
}

.file-status {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 600;
  margin-left: 10px;
}

.file-status.uploading {
  background: #FFF8E7;
  color: #B8860B;
}

.file-status.completed {
  background: #D4EDDA;
  color: #155724;
}

.file-status.error {
  background: #F8D7DA;
  color: #721C24;
}

.file-icon {
  font-size: 1.3rem;
}

.remove-file-btn {
  margin-left: auto;
  background: #B8860B;
  color: white;
  border: none;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  cursor: pointer;
  font-size: 14px;
  font-weight: bold;
  transition: all 0.3s ease;
}

.remove-file-btn:hover {
  background: #8B6914;
  transform: scale(1.1);
}

.upload-error {
  padding: 12px;
  margin-top: 10px;
  background: #F8D7DA;
  border: 1px solid #F5C6CB;
  border-radius: 8px;
  color: #721C24;
  font-size: 14px;
}

.upload-error p {
  margin: 0 0 8px 0;
}

.retry-btn {
  margin-top: 8px;
  padding: 6px 12px;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
  transition: background 0.3s ease;
}

.retry-btn:hover:not(:disabled) {
  background: #0056b3;
}

.retry-btn:disabled {
  background: #6c757d;
  cursor: not-allowed;
}

.retry-all-container {
  margin-bottom: 15px;
  text-align: center;
}

.retry-all-btn {
  padding: 10px 20px;
  background: #28a745;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 500;
  transition: background 0.3s ease;
}

.retry-all-btn:hover {
  background: #218838;
}

.upload-progress {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px;
  background: #FFF8E7;
  border-radius: 8px;
  font-weight: 600;
  color: #B8860B;
}

.spinner {
  font-size: 1.2rem;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.health-check-results {
  margin-top: 15px;
}

.health-check-results h4 {
  font-size: 1rem;
  font-weight: 700;
  color: #2C1810;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid rgba(212, 175, 55, 0.3);
}

.health-data-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.health-data-item {
  padding: 10px 14px;
  background: linear-gradient(135deg, #FFFEF0 0%, #FFF8E7 100%);
  border-radius: 8px;
  border: 1px solid rgba(212, 175, 55, 0.2);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.health-data-item.full-width {
  grid-column: 1 / -1;
  flex-direction: column;
  align-items: flex-start;
  gap: 6px;
}

.health-data-item .label {
  font-weight: 700;
  color: #5C4033;
  font-size: 14px;
}

.health-data-item .value {
  font-weight: 600;
  color: #1a1a1a;
  font-size: 15px;
}

/* 검진 유형 스타일 */
.health-data-item.screening-type {
  background: linear-gradient(135deg, #FFD700 0%, #F5DEB3 100%);
  border: 2px solid #D4AF37;
  margin-bottom: 12px;
}

.health-data-item.screening-type .label {
  color: #2C1810;
  font-weight: 800;
  font-size: 15px;
}

.health-data-item.screening-type .value {
  color: #1a1a1a;
  font-weight: 800;
  font-size: 15px;
}

/* 대장암 검진 결과 색상 */
.result-negative {
  color: #28a745 !important;
  font-weight: 700 !important;
  padding: 4px 12px;
  background: rgba(40, 167, 69, 0.1);
  border-radius: 6px;
}

.result-positive {
  color: #dc3545 !important;
  font-weight: 700 !important;
  padding: 4px 12px;
  background: rgba(220, 53, 69, 0.1);
  border-radius: 6px;
}

/* 의료영상 분석 결과 스타일 */
.medical-image-results {
  margin-top: 15px;
}

.medical-image-results h4 {
  font-size: 1rem;
  font-weight: 700;
  color: #1a4d7a;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid rgba(70, 130, 180, 0.3);
}

.medical-image-analysis {
  padding: 12px 16px;
  background: linear-gradient(135deg, #F0F8FF 0%, #E7F3FF 100%);
  border-radius: 8px;
  border: 1px solid rgba(70, 130, 180, 0.2);
  text-align: left;
}

.medical-image-analysis p {
  color: #2C3E50;
  font-size: 15px;
  line-height: 1.7;
  font-weight: 500;
  margin: 0;
}

/* 포맷팅된 분석 결과 */
.formatted-analysis {
  color: #2C3E50;
  font-size: 15px;
  line-height: 1.9;
  font-weight: 500;
  text-align: left;
}

.formatted-analysis .analysis-label {
  color: #1a4d7a;
  font-weight: 700;
  font-size: 16px;
  display: inline-block;
  margin-top: 8px;
  margin-bottom: 4px;
}

/* 번호 매겨진 섹션 강조 */
.formatted-analysis strong.analysis-label::before {
  content: '';
  display: block;
  margin-top: 12px;
}

/* 장기/조직 상태 섹션 */
.organ-status-section {
  background: linear-gradient(135deg, #E7F3FF 0%, #D0E8FF 100%) !important;
  border: 2px solid rgba(70, 130, 180, 0.4) !important;
  padding: 16px !important;
}

.organ-status-section .section-label {
  font-size: 16px;
  font-weight: 800;
  color: #1a4d7a;
  display: block;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid rgba(70, 130, 180, 0.3);
}

.organ-status-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 10px;
  margin-top: 8px;
}

.organ-status-grid .health-data-item {
  background: white;
  border: 1px solid rgba(70, 130, 180, 0.2);
}

/* 최근 문진 이력 안내 */
.recent-consultation-notice {
  background: linear-gradient(135deg, #E8F5E9 0%, #C8E6C9 100%);
  border: 2px solid #4CAF50;
  border-radius: 10px;
  padding: 14px 20px;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 3px 10px rgba(76, 175, 80, 0.2);
  animation: slideIn 0.5s ease;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.recent-consultation-notice .notice-icon {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.recent-consultation-notice .notice-text {
  color: #2E7D32;
  font-weight: 600;
  font-size: 15px;
  line-height: 1.5;
}
</style>
