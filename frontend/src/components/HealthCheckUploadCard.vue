<template>
  <div class="health-check-card" :class="{ 'has-data': hasData, 'display-only': displayOnly }">
    <div class="card-header" v-if="!displayOnly">
      <div class="card-title">
        <span class="icon">{{ icon }}</span>
        <h4>{{ title }}</h4>
      </div>
      <span v-if="hasData" class="status-badge">✓ 완료</span>
    </div>

    <div class="card-body">
      <!-- 업로드 버튼 (displayOnly 모드에서는 표시하지 않음) -->
      <div v-if="!displayOnly && !hasData && !uploading && !hasSelectedFile" class="upload-zone">
        <input
          ref="fileInput"
          type="file"
          multiple
          accept=".pdf,image/*,.png,.jpg,.jpeg,.webp"
          @change="handleFileSelect"
          style="display: none"
        />
        <button type="button" class="btn-upload" @click="triggerFileInput">
          <span class="upload-icon">📤</span>
          <span>파일 선택하기 (PDF / PNG / JPG)</span>
        </button>
      </div>

      <!-- 파일 선택 완료 상태 (displayOnly 모드에서는 표시하지 않음) -->
      <div v-if="!displayOnly && !hasData && !uploading && hasSelectedFile" class="file-selected-state">
        <div class="selected-file-info">
          <span class="file-icon">📄</span>
          <div class="file-details">
            <p class="file-name">{{ selectedFile?.name || '선택된 파일' }}</p>
            <p class="file-hint">AI 진단 받기 버튼 클릭 시 분석됩니다.</p>
          </div>
        </div>
        <button type="button" class="btn-reset-file" @click="resetFileSelection">
          ✕ 파일 제거
        </button>
      </div>

      <!-- 로딩 상태 (displayOnly 모드에서는 표시하지 않음) -->
      <div v-if="!displayOnly && uploading" class="loading-state">
        <div class="spinner"></div>
        <p>파일 업로드중입니다...</p>
      </div>

      <!-- 분석 결과 (displayOnly 모드에서는 resultData가 있으면 표시) -->
      <div v-if="displayOnly ? (displayData && displayData !== null && typeof displayData === 'object' && Object.keys(displayData).length > 0) : (hasData && !uploading)" class="result-display">
        <!-- 일반건강검진: PDF 2페이지 형식 표 형식 -->
        <template v-if="examType === 'general'">
          <div class="health-check-pdf-format">
            <!-- 1페이지: 헤더 및 종합소견 -->
            <div class="page-1">
              <!-- 상단 헤더 -->
              <div class="page-1-header">
                <div class="header-left">
                  <h2 class="main-title">일반건강검진 결과통보서</h2>
                  <div class="sender-info">
                    <div class="postal-code">21303</div>
                    <div class="address">인천광역시 부평구 산청로 97 (청천동, e편한세상부평그랑힐스) 4동 2층 장이편한내</div>
                    <div class="clinic-name">장이편한내과의원</div>
                    <div class="phone">☎ 032-523-7582</div>
                  </div>
                </div>
                <div class="header-right">
                  <div class="recipient-info">
                    <div class="address">인천광역시 부평구 산청로 97 (청천동, e편한세상부평그랑힐스) 216동 803호</div>
                    <div class="name">{{ displayData?.name ? displayData.name + ' 님 귀하' : '수검자 님 귀하' }}</div>
                    <div class="postal-code">21303</div>
                  </div>
                </div>
              </div>

              <!-- 검진 정보 -->
              <div class="exam-info-section">
                <div class="exam-info-row">
                  <div class="exam-info-item">
                    <span class="exam-label">수검자 성명</span>
                    <span class="exam-value">{{ displayData?.name || 'N/A' }}</span>
                  </div>
                  <div class="exam-info-item">
                    <span class="exam-label">주민등록번호</span>
                    <span class="exam-value">{{ displayData?.resident_number || '670301-1******' }}</span>
                  </div>
                </div>
                <div class="exam-info-row">
                  <div class="exam-info-item">
                    <span class="exam-label">검진 장소</span>
                    <div class="checkbox-group">
                      <span class="ref-box checked"></span><span>내원</span>
                      <span class="ref-box" style="margin-left: 12px;"></span><span>출장</span>
                    </div>
                  </div>
                  <div class="exam-info-item">
                    <span class="exam-label">검진일</span>
                    <span class="exam-value">{{ displayData?.exam_date || 'N/A' }}</span>
                  </div>
                </div>
              </div>

              <!-- 건강검진 종합소견 -->
              <div class="comprehensive-opinion">
                <div class="opinion-title">건강검진 종합소견</div>
                <div class="judgment-section">
                  <div class="judgment-item">
                    <span class="ref-box"></span><span>정상A</span>
                  </div>
                  <div class="judgment-item">
                    <span class="ref-box checked"></span><span>정상B(경계)</span>
                  </div>
                  <div class="judgment-item">
                    <span class="ref-box checked"></span><span>일반 질환의심</span>
                  </div>
                  <div class="judgment-item">
                    <span class="ref-box checked"></span><span>고혈압·당뇨병·이상지질혈증 질환의심</span>
                  </div>
                  <div class="judgment-item">
                    <span class="ref-box"></span><span>유질환자</span>
                  </div>
                </div>
                <div class="opinion-statement">
                  <p>◆ {{ displayData?.name || '수검자' }}님은 일반건강검진검사를 받으셨습니다.</p>
                  <p>** 흉부촬영검사는 폐결핵 진단검사이며, 폐암 선별검사는 아닙니다.</p>
                </div>
              </div>

              <!-- 관리 권고사항 -->
              <div class="management-section">
                <div class="management-title">◆ {{ displayData?.name || '수검자' }}님은 다음 사항에 대한 관리가 필요합니다.</div>
                
                <!-- 의심 질환 -->
                <div class="management-subsection">
                  <div class="subsection-title">▷ 의심 질환</div>
                  <div class="subsection-content">
                    <div class="suspected-diseases">
                      <strong>비만 의심, 고혈압 의심</strong>
                    </div>
                    <div class="disease-details">
                      <p>식사조절을 통해 체중을 줄이고, 운동은 전문가의 지도를 받도록 합니다. 검진 당일 측정된 혈압 수치가 고혈압에 해당하오니 검진년도 기준 다음해 1월 31일까지 검진 기관 또는 확진검사가 가능한 의료기관을 방문하시어 고혈압 확진검사를 받으시기를 바랍니다.</p>
                      <p class="note">※ 고혈압, 당뇨병, 폐결핵, 우울증, 조기정신증, C형간염 의심 소견이 있는 경우 검진년도 기준 다음해 1월 31일까지 지정 의료기관에서 무료 추적검사를 받을 수 있습니다.</p>
                      <div class="examination-details">
                        <p>* 고혈압: 진찰, 혈압측정</p>
                        <p>* 당뇨병: 진찰, 공복혈당검사</p>
                        <p>* 정신건강검사 (우울증, 조기정신증)</p>
                        <p>* C형간염: 별도 안내문 참조(첫 진료비 지원 대상 관련)</p>
                        <p>* 폐결핵 ((상급)종합병원 포함): 진찰, 객담(가래) 도말검사 및 배양검사, 핵산증폭검사</p>
                      </div>
                    </div>
                  </div>
                </div>

                <!-- 유질환 -->
                <div class="management-subsection">
                  <div class="subsection-title">▷ 유질환</div>
                  <div class="subsection-content">
                    <p v-if="displayData?.existing_diseases">{{ displayData?.existing_diseases }}</p>
                    <p v-else style="color: #999;">해당 사항 없음</p>
                  </div>
                </div>

                <!-- 생활습관 관리 -->
                <div class="management-subsection">
                  <div class="subsection-title">▷ 생활습관 관리</div>
                  <div class="subsection-content">
                    <p>근력운동이 부족하오니 규칙적인 근력운동을 통해서 적정 근육량을 유지하시기 바랍니다. 신체활동량이 부족합니다. 운동을 생활화 하십시오.</p>
                  </div>
                </div>

                <!-- 기타 -->
                <div class="management-subsection">
                  <div class="subsection-title">▷ 기타</div>
                  <div class="subsection-content">
                    <p v-if="displayData?.doctor_recommendation">{{ displayData?.doctor_recommendation }}</p>
                    <p v-else>간기능 수치가 정상치보다 높으므로 간기능 이상 여부를 추적 관찰하시기 바랍니다.</p>
                    <p>공복혈당 이상소견으로 비만, 당뇨가족력, 임신, 고혈압등 당뇨 고위험인자가 있는 경우 6개월간격으로 혈당체크를 하는 것이 좋겠습니다.</p>
                  </div>
                </div>
              </div>

              <!-- 하단 안내 -->
              <div class="footer-note">
                <p>※ 이 결과통보서는 근로자의 채용기관이 요구하는 "채용신체검사서" 및 한국도로교통공단이 요구하는"운전면허 적성검사 신체검사서"로 대체될 수 있음.</p>
              </div>
            </div>

            <!-- 2페이지: 상세 검사 결과 -->
            <div class="page-2">
            <!-- 헤더 정보 -->
            <div class="pdf-header">
              <h3 class="pdf-title">일반건강검진 결과통보서</h3>
              <div class="pdf-header-info">
                <div class="header-item">
                  <span class="header-label">수검자 성명</span>
                  <span class="header-value">{{ displayData?.name || 'N/A' }}</span>
                </div>
                <div class="header-item">
                  <span class="header-label">검진일</span>
                  <span class="header-value">{{ displayData?.exam_date || 'N/A' }}</span>
                </div>
                <div class="header-item">
                  <span class="header-label">검진기관</span>
                  <span class="header-value">{{ displayData?.institution_name || 'N/A' }}</span>
                </div>
              </div>
            </div>

            <!-- 계측검사 (3열: 목표질환, 검사항목, 결과(참고치)) -->
            <div class="table-section">
              <h4 class="section-title">【계측검사】</h4>
              <table class="health-check-table measurement-table">
                <thead>
                  <tr>
                    <th class="col-category">목표질환</th>
                    <th class="col-item">검사항목</th>
                    <th class="col-reference">결과(참고치)</th>
                  </tr>
                </thead>
                <tbody>
                  <!-- 비만/복부비만 -->
                  <tr class="category-row">
                    <td rowspan="3" class="category-cell">비만/복부비만</td>
                    <td class="item-cell">키 / 몸무게 (cm / kg)</td>
                    <td class="reference-cell">
                      <span v-if="displayData?.height || displayData?.weight">
                        {{ displayData?.height || '-' }} / {{ displayData?.weight || '-' }}
                      </span>
                      <span v-else>-</span>
                    </td>
                  </tr>
                  <tr>
                    <td class="item-cell">체질량지수 (kg/m²)</td>
                    <td class="reference-cell" :class="{ 'no-value': !displayData?.bmi }">
                      <div class="bmi-result-line">
                        <span v-if="displayData?.bmi" class="bmi-value">{{ displayData?.bmi }}</span>
                        <span v-else class="missing-value">- (미측정)</span>
                      </div>
                      <div class="bmi-boxes" v-if="displayData?.bmi">
                        <div class="bmi-box-item-vertical">
                          <div class="bmi-box-with-label">
                            <span class="ref-box" :class="{ checked: getBMIRange(displayData?.bmi) === 'under' }"></span><span>저체중</span>
                          </div>
                          <div class="bmi-range-text">(18.5미만)</div>
                        </div>
                        <div class="bmi-box-item-vertical">
                          <div class="bmi-box-with-label">
                            <span class="ref-box" :class="{ checked: getBMIRange(displayData?.bmi) === 'normal' }"></span><span>정상</span>
                          </div>
                          <div class="bmi-range-text">(18.5~24.9)</div>
                        </div>
                        <div class="bmi-box-item-vertical">
                          <div class="bmi-box-with-label">
                            <span class="ref-box" :class="{ checked: getBMIRange(displayData?.bmi) === 'over' }"></span><span>과체중</span>
                          </div>
                          <div class="bmi-range-text">(25~29.9)</div>
                        </div>
                        <div class="bmi-box-item-vertical">
                          <div class="bmi-box-with-label">
                            <span class="ref-box" :class="{ checked: getBMIRange(displayData?.bmi) === 'obese' }"></span><span>비만</span>
                          </div>
                          <div class="bmi-range-text">(30이상)</div>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="item-cell">허리둘레 (cm)</td>
                    <td class="reference-cell" :class="{ 'no-value': !displayData?.waist_circumference }">
                      <div class="waist-result-line">
                        <span v-if="displayData?.waist_circumference" class="waist-value">
                          {{ displayData?.waist_circumference }}
                        </span>
                        <span v-else class="missing-value">- (미측정)</span>
                      </div>
                      <div class="waist-boxes" v-if="displayData?.waist_circumference">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: getWaistStatus(displayData?.waist_circumference) === '정상' }"></span><span>정상</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: getWaistStatus(displayData?.waist_circumference) === '복부 비만' }"></span><span>복부 비만</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <!-- 시각이상 -->
                  <tr>
                    <td class="category-cell">시각이상</td>
                    <td class="item-cell">시력 (좌/우)</td>
                    <td class="reference-cell" :class="{ 'no-value': !displayData?.vision_left && !displayData?.vision_right }">
                      <div class="vision-result-line" v-if="displayData?.vision_left && displayData?.vision_right">
                        {{ displayData?.vision_left }} / {{ displayData?.vision_right }}
                      </div>
                      <div class="vision-boxes" v-if="displayData?.vision_left && displayData?.vision_right">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: displayData?.vision_left >= 0.7 && displayData?.vision_right >= 0.7 }"></span><span>정상</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: displayData?.vision_left < 0.7 || displayData?.vision_right < 0.7 }"></span><span>질환의심 (0.7 미만)</span>
                        </div>
                      </div>
                      <span v-else class="missing-value">- (미측정)</span>
                    </td>
                  </tr>
                  <!-- 청각이상 -->
                  <tr>
                    <td class="category-cell">청각이상</td>
                    <td class="item-cell">청력 (좌/우)</td>
                    <td class="reference-cell" :class="{ 'no-value': !displayData?.hearing_left && !displayData?.hearing_right }">
                      <div class="hearing-boxes" v-if="displayData?.hearing_left && displayData?.hearing_right">
                        <div class="bmi-box-with-label">
                          <span class="ref-box"></span><span>교정</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: displayData?.hearing_left <= 40 && displayData?.hearing_right <= 40 }"></span><span>정상</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: displayData?.hearing_left > 40 || displayData?.hearing_right > 40 }"></span><span>질환의심 (40dB 이상)</span>
                        </div>
                      </div>
                      <span v-else class="missing-value">- (미측정)</span>
                    </td>
                  </tr>
                  <!-- 고혈압 -->
                  <tr>
                    <td class="category-cell">고혈압</td>
                    <td class="item-cell">고혈압 (수축기/이완기)</td>
                    <td class="reference-cell">
                      <div class="bp-result-line" v-if="displayData?.blood_pressure_systolic && displayData?.blood_pressure_diastolic">
                        {{ displayData?.blood_pressure_systolic }} / {{ displayData?.blood_pressure_diastolic }} mmHg
                      </div>
                      <div class="bp-boxes" v-if="displayData?.blood_pressure_systolic && displayData?.blood_pressure_diastolic">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: getBpBoxState(resultData).normal }"></span><span>정상</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: getBpBoxState(resultData).chronic }"></span><span>유질환자</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: getBpBoxState(resultData).pre }"></span><span>고혈압 전단계 (수축기 120~139 또는 이완기 80~89)</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: getBpBoxState(resultData).high }"></span><span>고혈압 의심 (수축기 140 이상 또는 이완기 90 이상)</span>
                        </div>
                      </div>
                      <span v-else>-</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- 혈액검사 (6열: 목표질환, 검사항목, 검사결과, 기준치, 결과(판정)) -->
            <div class="table-section">
              <h4 class="section-title">【혈액검사】</h4>
              <table class="health-check-table blood-test-table">
                <thead>
                  <tr>
                    <th class="col-category">목표질환</th>
                    <th class="col-item">검사항목</th>
                    <th class="col-result">검사결과</th>
                    <th class="col-reference">기준치</th>
                    <th class="col-judgment">결과(판정)</th>
                  </tr>
                </thead>
                <tbody>
                  <!-- 빈혈 -->
                  <tr>
                    <td class="category-cell">빈혈</td>
                    <td class="item-cell">혈색소</td>
                    <td class="result-cell" :class="{ 'no-value': !displayData?.hemoglobin }">
                      <span v-if="displayData?.hemoglobin">{{ displayData?.hemoglobin }} g/dL</span>
                      <span v-else class="missing-value">- (미측정)</span>
                    </td>
                    <td class="reference-cell">남 13.0-16.5 여 12.0-15.5</td>
                    <td class="judgment-cell">
                      <div v-if="displayData?.hemoglobin" class="bmi-box-container">
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ 'checked': displayData?.hemoglobin >= 13 }"></span>
                          <span>정상</span>
                        </div>
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ 'checked': displayData?.hemoglobin < 13 }"></span>
                          <span>빈혈 의심</span>
                        </div>
                        <div class="bmi-box-item">
                          <span class="bmi-box"></span>
                          <span>기타</span>
                        </div>
                      </div>
                      <span v-else class="missing-value">-</span>
                    </td>
                  </tr>
                  <!-- 당뇨병 -->
                  <tr>
                    <td class="category-cell">당뇨병</td>
                    <td class="item-cell">공복혈당</td>
                    <td class="result-cell" :class="{ 'no-value': !displayData?.blood_sugar }">
                      <span v-if="displayData?.blood_sugar">{{ displayData?.blood_sugar }} mg/dL</span>
                      <span v-else class="missing-value">- (미측정)</span>
                    </td>
                    <td class="reference-cell">100 미만</td>
                    <td class="judgment-cell">
                      <div v-if="displayData?.blood_sugar" class="bmi-box-container">
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ 'checked': displayData?.blood_sugar < 100 }"></span>
                          <span>정상</span>
                        </div>
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ 'checked': displayData?.blood_sugar >= 100 && displayData?.blood_sugar < 126 }"></span>
                          <span>공복혈당장애 의심</span>
                        </div>
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ 'checked': displayData?.blood_sugar >= 126 }"></span>
                          <span>당뇨 의심</span>
                        </div>
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ 'checked': (displayData?.blood_sugar_status || '').includes('질환') }"></span>
                          <span>유질환자</span>
                        </div>
                      </div>
                      <span v-else class="missing-value">-</span>
                    </td>
                  </tr>
                  <!-- 이상지질혈증 -->
                  <tr>
                    <td rowspan="4" class="category-cell">이상지질혈증</td>
                    <td class="item-cell">총 콜레스테롤 (mg/dL)</td>
                    <td class="result-cell">
                      <span>비해당</span>
                    </td>
                    <td class="reference-cell">200 미만</td>
                    <!-- 판정 열을 4행 머지 -->
                    <td class="judgment-cell" rowspan="4">
                      <div class="bmi-box-container">
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ checked: getLipidBoxState(resultData).normal }"></span>
                          <span>정상</span>
                        </div>
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ checked: getLipidBoxState(resultData).highTotal }"></span>
                          <span>고콜레스테롤혈증 의심</span>
                        </div>
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ checked: getLipidBoxState(resultData).highTrig }"></span>
                          <span>고중성지방혈증 의심</span>
                        </div>
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ checked: getLipidBoxState(resultData).lowHDL }"></span>
                          <span>낮은 HDL 콜레스테롤 의심</span>
                        </div>
                        <div class="bmi-box-item">
                          <span class="bmi-box" :class="{ checked: getLipidBoxState(resultData).chronic }"></span>
                          <span>유질환자</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="item-cell">고밀도 콜레스테롤 (mg/dL)</td>
                    <td class="result-cell">
                      <span>비해당</span>
                    </td>
                    <td class="reference-cell">60 이상</td>
                  </tr>
                  <tr>
                    <td class="item-cell">중성지방 (mg/dL)</td>
                    <td class="result-cell">
                      <span>비해당</span>
                    </td>
                    <td class="reference-cell">150 미만</td>
                  </tr>
                  <tr>
                    <td class="item-cell">저밀도 콜레스테롤 (mg/dL)</td>
                    <td class="result-cell">
                      <span>비해당</span>
                    </td>
                    <td class="reference-cell">130 미만</td>
                  </tr>
                  <!-- 신장질환 -->
                  <tr>
                    <td rowspan="2" class="category-cell">신장질환</td>
                    <td class="item-cell">크레아티닌</td>
                    <td class="result-cell" :class="{ 'no-value': !displayData?.creatinine }">
                      <span v-if="displayData?.creatinine">{{ displayData?.creatinine }} mg/dL</span>
                      <span v-else class="missing-value">- (미측정)</span>
                    </td>
                    <td class="reference-cell">1.5 이하</td>
                    <td class="judgment-cell" rowspan="2">
                      <div class="bmi-box-item">
                        <span class="bmi-box" :class="{ 'checked': getKidneyBoxState(resultData).normal }"></span>
                        <span>정상</span>
                      </div>
                      <div class="bmi-box-item">
                        <span class="bmi-box" :class="{ 'checked': getKidneyBoxState(resultData).abnormal }"></span>
                        <span>신장기능 이상 의심</span>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="item-cell">신사구체여과율 (eGFR)</td>
                    <td class="result-cell" :class="{ 'no-value': !displayData?.egfr }">
                      <span v-if="displayData?.egfr">{{ displayData?.egfr }} mL/min/1.73m²</span>
                      <span v-else class="missing-value">- (미측정)</span>
                    </td>
                    <td class="reference-cell">60 이상</td>
                  </tr>
                  <!-- 간장질환 -->
                  <tr>
                    <td rowspan="3" class="category-cell">간장질환</td>
                    <td class="item-cell">AST</td>
                    <td class="result-cell" :class="{ 'no-value': !displayData?.ast }">
                      <span v-if="displayData?.ast">{{ displayData?.ast }} IU/L</span>
                      <span v-else class="missing-value">- (미측정)</span>
                    </td>
                    <td class="reference-cell">40 이하</td>
                    <td class="judgment-cell" rowspan="3">
                      <div class="bmi-box-item">
                        <span class="bmi-box" :class="{ 'checked': getLiverBoxState(resultData).normal }"></span>
                        <span>정상</span>
                      </div>
                      <div class="bmi-box-item">
                        <span class="bmi-box" :class="{ 'checked': getLiverBoxState(resultData).abnormal }"></span>
                        <span>간기능 이상 의심</span>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="item-cell">ALT</td>
                    <td class="result-cell" :class="{ 'no-value': !displayData?.alt }">
                      <span v-if="displayData?.alt">{{ displayData?.alt }} IU/L</span>
                      <span v-else class="missing-value">- (미측정)</span>
                    </td>
                    <td class="reference-cell">35 이하</td>
                  </tr>
                  <tr>
                    <td class="item-cell">γGTP</td>
                    <td class="result-cell" :class="{ 'no-value': !displayData?.gamma_gtp }">
                      <span v-if="displayData?.gamma_gtp">{{ displayData?.gamma_gtp }} IU/L</span>
                      <span v-else class="missing-value">- (미측정)</span>
                    </td>
                    <td class="reference-cell">남 63 이하 / 여 35 이하</td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- 요검사 (2열: 목표질환, 결과(참고치)) -->
            <div class="table-section">
              <h4 class="section-title">【요검사】</h4>
              <table class="health-check-table urine-test-table">
                <thead>
                  <tr>
                    <th class="col-category">목표질환</th>
                    <th class="col-result">결과(참고치)</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td class="category-cell">요단백</td>
                    <td class="result-cell">
                      <div class="urine-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: !displayData?.urine_protein || getUrineProteinState(displayData?.urine_protein) === 'normal' }"></span><span>정상</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: displayData?.urine_protein && getUrineProteinState(displayData?.urine_protein) === 'border' }"></span><span>경계</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: displayData?.urine_protein && getUrineProteinState(displayData?.urine_protein) === 'abnormal' }"></span><span>단백뇨 의심</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- 영상검사 (2열: 목표질환, 결과(참고치)) -->
            <div class="table-section">
              <h4 class="section-title">【영상검사】</h4>
              <table class="health-check-table imaging-test-table">
                <thead>
                  <tr>
                    <th class="col-category">목표질환</th>
                    <th class="col-result">결과(참고치)</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td class="category-cell">흉부촬영</td>
                    <td class="result-cell">
                      <div class="chest-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: !displayData?.chest_disease || getChestDiseaseState(displayData?.chest_disease) === 'normal' }"></span><span>정상</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: displayData?.chest_disease && getChestDiseaseState(displayData?.chest_disease) === 'inactive' }"></span><span>비활동성 폐결핵</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: displayData?.chest_disease && getChestDiseaseState(displayData?.chest_disease) === 'suspected' }"></span><span>질환의심</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: displayData?.chest_disease && getChestDiseaseState(displayData?.chest_disease) === 'other' }"></span><span>기타</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- 진찰 및 과거병력 (5열) -->
            <div class="table-section">
              <h4 class="section-title">【진찰 (문진)】</h4>
              <table class="health-check-table history-table">
                <thead>
                  <tr>
                    <th class="col-category">목표질환</th>
                    <th class="col-result">결과(참고치)</th>
                    <th class="col-category">목표질환</th>
                    <th class="col-result">결과(참고치)</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td class="category-cell">과거병력</td>
                    <td class="result-cell">유</td>
                    <td class="category-cell">약물치료</td>
                    <td class="result-cell">유</td>
                  </tr>
                  <tr>
                    <td class="category-cell">생활습관</td>
                    <td class="result-cell" colspan="3">
                      <div class="lifestyle-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box"></span><span>금연 필요</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box"></span><span>절주필요</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box checked"></span><span>신체활동 필요</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box checked"></span><span>근력운동 필요</span>
                        </div>
                      </div>
                      <div style="text-align: left; padding-top: 8px;">
                        *담당 의사와 상담하십시오.
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- 생활습관 (3열: 목표질환, 실시대상자 여부, 결과) -->
            <div class="table-section">
              <h4 class="section-title">【기타문진】</h4>
              <table class="health-check-table lifestyle-table">
                <thead>
                  <tr>
                    <th class="col-category">목표질환</th>
                    <th class="col-item">실시대상자 여부</th>
                    <th class="col-result">결과</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td class="category-cell">B형 간염</td>
                    <td class="item-cell">
                      <div class="lifestyle-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: otherExamEligibility.hepatitisB }" @click="otherExamEligibility.hepatitisB = !otherExamEligibility.hepatitisB"></span><span>해당</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: !otherExamEligibility.hepatitisB }" @click="otherExamEligibility.hepatitisB = false"></span><span>비해당</span>
                        </div>
                      </div>
                    </td>
                    <td class="result-cell">
                      <div class="hepatitis-b-result">
                        <div style="margin-bottom: 4px; border-bottom: 1px solid #48bb78; padding-bottom: 4px;">
                          <span>표면항원</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>일반</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>정밀(</span>
                        </div>
                        <div style="margin-bottom: 4px; border-bottom: 1px solid #48bb78; padding-bottom: 4px;">
                          <span>표면항체</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>일반</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>정밀(</span>
                        </div>
                        <div style="margin-top: 4px;">
                          <span class="ref-box"></span><span>항체 있음</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>항체 없음</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>B형 간염 보유자 의심</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>판정보류</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="category-cell">C형 간염</td>
                    <td class="item-cell">
                      <div class="lifestyle-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: otherExamEligibility.hepatitisC }" @click="otherExamEligibility.hepatitisC = !otherExamEligibility.hepatitisC"></span><span>해당</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: !otherExamEligibility.hepatitisC }" @click="otherExamEligibility.hepatitisC = false"></span><span>비해당</span>
                        </div>
                      </div>
                    </td>
                    <td class="result-cell">
                      <div class="hepatitis-c-result">
                        <div style="margin-bottom: 4px; border-bottom: 1px solid #48bb78; padding-bottom: 4px;">
                          <span class="ref-box"></span><span>일반</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>정밀(</span>
                        </div>
                        <div>
                          <span class="ref-box"></span><span>항체 있음(C형간염 의심, 확진검사 필요)</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>항체 없음</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="category-cell">우울증</td>
                    <td class="item-cell">
                      <div class="lifestyle-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: otherExamEligibility.depression }" @click="otherExamEligibility.depression = !otherExamEligibility.depression"></span><span>해당</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: !otherExamEligibility.depression }" @click="otherExamEligibility.depression = false"></span><span>비해당</span>
                        </div>
                      </div>
                    </td>
                    <td class="result-cell">
                      <div class="depression-result">
                        <div class="bmi-box-with-label" style="border-bottom: 1px solid #48bb78; padding-bottom: 4px; margin-bottom: 4px;">
                          <span class="ref-box"></span><span>우울증상이 없음 (0~4점)</span>
                        </div>
                        <div class="bmi-box-with-label" style="border-bottom: 1px solid #48bb78; padding-bottom: 4px; margin-bottom: 4px;">
                          <span class="ref-box"></span><span>가벼운 우울증상 (5~9점)</span>
                        </div>
                        <div class="bmi-box-with-label" style="border-bottom: 1px solid #48bb78; padding-bottom: 4px; margin-bottom: 4px;">
                          <span class="ref-box"></span><span>중간 정도 우울증 의심 (10~19점)</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box"></span><span>심한 우울증 의심 (20~27점)</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="category-cell">조기정신증</td>
                    <td class="item-cell">
                      <div class="lifestyle-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: otherExamEligibility.psychosis }" @click="otherExamEligibility.psychosis = !otherExamEligibility.psychosis"></span><span>해당</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: !otherExamEligibility.psychosis }" @click="otherExamEligibility.psychosis = false"></span><span>비해당</span>
                        </div>
                      </div>
                    </td>
                    <td class="result-cell">
                      <div class="psychosis-result">
                        <div class="bmi-box-with-label" style="border-bottom: 1px solid #48bb78; padding-bottom: 4px; margin-bottom: 4px;">
                          <span class="ref-box"></span><span>증상없음(영역별 0~5점)</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box"></span><span>전문의 진단 필요(빈도 또는 고통 6점 이상)</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="category-cell">인지기능장애</td>
                    <td class="item-cell">
                      <div class="lifestyle-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: otherExamEligibility.cognitive }" @click="otherExamEligibility.cognitive = !otherExamEligibility.cognitive"></span><span>해당</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: !otherExamEligibility.cognitive }" @click="otherExamEligibility.cognitive = false"></span><span>비해당</span>
                        </div>
                      </div>
                    </td>
                    <td class="result-cell">
                      <div class="cognitive-result">
                        <div class="bmi-box-with-label" style="border-bottom: 1px solid #48bb78; padding-bottom: 4px; margin-bottom: 4px;">
                          <span class="ref-box"></span><span>특이소견 없음(0~5점)</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box"></span><span>인지기능 저하 의심 (6점 이상)</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="category-cell">골밀도 검사</td>
                    <td class="item-cell">
                      <div class="lifestyle-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: otherExamEligibility.boneDensity }" @click="otherExamEligibility.boneDensity = !otherExamEligibility.boneDensity"></span><span>해당</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: !otherExamEligibility.boneDensity }" @click="otherExamEligibility.boneDensity = false"></span><span>비해당</span>
                        </div>
                      </div>
                    </td>
                    <td class="result-cell">
                      <div class="bone-density-result">
                        <table style="width: 100%; border-collapse: collapse; margin-bottom: 4px; border-bottom: 1px solid #48bb78; padding-bottom: 4px;">
                          <thead>
                            <tr>
                              <th style="border: 1px solid #48bb78; padding: 4px; text-align: center; font-size: 12px;">측정부위</th>
                              <th style="border: 1px solid #48bb78; padding: 4px; text-align: center; font-size: 12px;">T-점수</th>
                            </tr>
                          </thead>
                          <tbody>
                            <tr>
                              <td style="border: 1px solid #48bb78; padding: 4px;">
                                <span class="ref-box"></span><span>고관절</span>
                              </td>
                              <td style="border: 1px solid #48bb78; padding: 4px;"></td>
                            </tr>
                            <tr>
                              <td style="border: 1px solid #48bb78; padding: 4px;">
                                <span class="ref-box"></span><span>요추</span>
                              </td>
                              <td style="border: 1px solid #48bb78; padding: 4px;"></td>
                            </tr>
                            <tr>
                              <td style="border: 1px solid #48bb78; padding: 4px;">
                                <span class="ref-box"></span><span>기타</span>
                              </td>
                              <td style="border: 1px solid #48bb78; padding: 4px;"></td>
                            </tr>
                          </tbody>
                        </table>
                        <div style="margin-top: 4px;">
                          <span class="ref-box"></span><span>정상</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>골감소증</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>골다공증</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="category-cell">노인신체기능검사</td>
                    <td class="item-cell">
                      <div class="lifestyle-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: otherExamEligibility.elderlyPhysical }" @click="otherExamEligibility.elderlyPhysical = !otherExamEligibility.elderlyPhysical"></span><span>해당</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: !otherExamEligibility.elderlyPhysical }" @click="otherExamEligibility.elderlyPhysical = false"></span><span>비해당</span>
                        </div>
                      </div>
                    </td>
                    <td class="result-cell">
                      <div class="elderly-physical-result">
                        <div class="bmi-box-with-label" style="border-bottom: 1px solid #48bb78; padding-bottom: 4px; margin-bottom: 4px;">
                          <span class="ref-box"></span><span>정상</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box"></span><span>신체기능저하</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <tr>
                    <td class="category-cell">노인기능평가</td>
                    <td class="item-cell">
                      <div class="lifestyle-boxes">
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: otherExamEligibility.elderlyFunction }" @click="otherExamEligibility.elderlyFunction = !otherExamEligibility.elderlyFunction"></span><span>해당</span>
                        </div>
                        <div class="bmi-box-with-label">
                          <span class="ref-box" :class="{ checked: !otherExamEligibility.elderlyFunction }" @click="otherExamEligibility.elderlyFunction = false"></span><span>비해당</span>
                        </div>
                      </div>
                    </td>
                    <td class="result-cell">
                      <div class="elderly-function-result">
                        <div style="margin-bottom: 4px; border-bottom: 1px solid #48bb78; padding-bottom: 4px;">
                          <span>낙상</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>정상</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>낙상 고위험자</span>
                        </div>
                        <div style="margin-bottom: 4px; border-bottom: 1px solid #48bb78; padding-bottom: 4px;">
                          <span>일상생활 수행능력</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>정상</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>일상생활 도움 필요</span>
                        </div>
                        <div style="margin-bottom: 4px; border-bottom: 1px solid #48bb78; padding-bottom: 4px;">
                          <span>예방접종</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>인플루엔자 접종 필요</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>폐렴구균 접종 필요</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>접종 필요 없음</span>
                        </div>
                        <div>
                          <span>배뇨장애</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>정상</span>
                          <span class="ref-box" style="margin-left: 8px;"></span><span>배뇨장애 의심</span>
                        </div>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <p class="table-notice">* 혈액검사 결과는 검진기관별로 검사방법 등에 따라 질환의심 기준 수치가 다를 수 있습니다.</p>
            </div>
          </div>
        </template>

        <!-- 위암 검진: PDF 형식 -->
        <template v-else-if="examType === 'stomach'">
          <div class="health-check-pdf-format">
            <!-- 헤더 -->
            <div class="stomach-header">
              <h2 class="stomach-title">위암 검진 결과통보서</h2>
              <div class="stomach-header-info">
                <div class="stomach-info-item">
                  <span class="stomach-label">성명</span>
                  <span class="stomach-value">{{ displayData?.name || 'N/A' }}</span>
                </div>
                <div class="stomach-info-item">
                  <span class="stomach-label">주민등록번호</span>
                  <span class="stomach-value">{{ displayData?.resident_number || '670301-1******' }}</span>
                </div>
              </div>
            </div>

            <!-- 검사 결과 테이블 -->
            <div class="table-section">
              <table class="health-check-table stomach-table">
                <thead>
                  <tr>
                    <th class="col-category">구분</th>
                    <th class="col-item-left">검사항목</th>
                    <th class="col-item-right">결과</th>
                    <th class="col-judgment">판정</th>
                  </tr>
                  <tr>
                    <th></th>
                    <th class="sub-header-cell">(검진일)</th>
                    <th></th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td class="category-cell" rowspan="2">위암</td>
                    <td class="item-cell-left" rowspan="2">
                      위내시경검사<br><span class="exam-date">({{ displayData?.exam_date || displayData?.gastric_exam_date || '2025년 5월 9일' }})</span>
                    </td>
                    <td class="item-cell-right">
                      <div class="stomach-result-section">
                        <div class="result-subheader">소견 (병변위치)</div>
                        <div class="result-content">
                          관찰소견: {{ displayData?.observation_findings || displayData?.endoscopy_result || '위염(위전정부, 전벽)' }}
                        </div>
                      </div>
                    </td>
                    <td class="judgment-cell" rowspan="2">
                      {{ displayData?.judgment || displayData?.gastric_cancer_judgment || '이상소견 없음 또는 위염' }}
                    </td>
                  </tr>
                  <tr>
                    <td class="item-cell-right">
                      <div class="stomach-result-section">
                        <div class="result-subheader">조직진단</div>
                        <div class="result-content">
                          {{ displayData?.tissue_diagnosis || '위염' }}
                        </div>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- 권고사항 -->
            <div class="stomach-recommendation">
              <div class="recommendation-title">권고사항</div>
              <div class="recommendation-content">
                <p>위내시경검사에서 위염이 관찰됩니다. 위염은 여러 가지 원인에 의해 위점막에 염증이 발생한 것으로 속쓰림, 소화 불량 등 증상이 있으시면 진료를 받으시고, 특별한 증상이 없으시면 1년 후 정기검사 받으시기 바랍니다.</p>
              </div>
            </div>

            <!-- 판정의사 정보 -->
            <div class="stomach-doctor-info">
              <div class="doctor-info-row">
                <div class="doctor-info-item">
                  <span class="doctor-label">판정일</span>
                  <span class="doctor-value">{{ displayData?.judgment_date || displayData?.gastric_judgment_date || '2025년 5월 12일' }}</span>
                </div>
                <div class="doctor-info-item">
                  <span class="doctor-label">판정의사</span>
                  <div class="doctor-details">
                    <span class="doctor-license">면허(자격)번호: {{ displayData?.doctor_license || displayData?.gastric_doctor_license || '112353' }}</span>
                    <span class="doctor-name">의사명: {{ displayData?.doctor_name || displayData?.gastric_doctor || '김현균' }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 하단 안내사항 -->
            <div class="stomach-footer">
              <div class="footer-title">위암 검진 결과통보서</div>
              <div class="footer-content">
                <p><strong>건강보험가입자:</strong> 본 결과통보서에 상급병원 진료가 필요한 경우 기재되어 있으면 본 결과통보서로 진료를 받을 수 있습니다.</p>
                <p><strong>의료급여수급권자:</strong> 이상소견으로 인한 치료가 필요한 경우 본 결과통보서로 검진을 받은 의료급여기관에서 진료를 받을 수 있습니다. 기타 의료급여는 의료급여법에 따라 절차를 진행하시기 바랍니다. 선택의료급여 대상자는 선택한 기관에서 먼저 진료를 받으시기 바랍니다.</p>
                <p><strong>위암 예방:</strong> 위암은 우리나라에서 가장 많이 발생하는 암으로 정기적인 검진을 통해 조기 발견이 가능합니다. 조기 발견 시 내시경적 치료나 수술적 치료로 완치가 가능합니다.</p>
                <p><strong>검진 주기:</strong> 위암 발생률은 40세 이후 급격히 증가하므로 남녀 모두 40세 이상이면 특별한 증상이 없어도 2년마다 위내시경검사 또는 위장조영검사를 받는 것이 좋습니다. 위장조영검사 결과 위암의심, 조기위암, 진행위암으로 판정된 경우에는 다음해 1월 말까지 위내시경검사를 받으시기 바랍니다.</p>
                <p><strong>증상 시 추적관찰:</strong> 위암 검진 결과 이상소견이 없더라도 복통, 속쓰림 등의 증상이 있으면 의사와 상담이 필요합니다. 이상소견 외의 결과에 대해서는 권고사항을 따르시기 바랍니다.</p>
                <p><strong>특례자 면제:</strong> 위암 특례자로 등록된 분은 특례자 등록이 해제될 때까지 위암 검진을 받지 않습니다.</p>
                <p><strong>경제적 지원:</strong> 위암으로 진단받은 경우 일정 요건(건강보험료 납부, 국가암검진 참여 등)을 충족하면 암환자 의료비 지원 사업 대상이 될 수 있습니다. (자세한 사항은 관할 보건소에 문의하시기 바랍니다)</p>
              </div>
              <div class="footer-closing">
                <p>귀하의 위암 검진 결과를 위와 같이 통보합니다.</p>
                <div class="footer-institution">
                  <span>요양기관 기호: {{ displayData?.institution_code || '41393775' }}</span>
                  <span>검진기관명: {{ displayData?.institution_name || '장이편한내과의원' }}</span>
                  <span>통보일: {{ displayData?.notification_date || displayData?.exam_date || '2025년 05월 12일' }}</span>
                </div>
              </div>
            </div>
          </div>
        </template>

        <!-- 간암 검진: PDF 형식 -->
        <template v-else-if="examType === 'liver'">
          <div class="health-check-pdf-format">
            <!-- 헤더 -->
            <div class="liver-header">
              <h2 class="liver-title">간암 검진 결과통보서</h2>
              <div class="liver-header-info">
                <div class="liver-info-item">
                  <span class="liver-label">성명</span>
                  <span class="liver-value">{{ displayData?.name || 'N/A' }}</span>
                </div>
                <div class="liver-info-item">
                  <span class="liver-label">주민등록번호</span>
                  <span class="liver-value">{{ displayData?.resident_number || '670301-1******' }}</span>
                </div>
              </div>
            </div>

            <!-- 검사 결과 테이블 -->
            <div class="table-section">
              <table class="health-check-table liver-table">
                <thead>
                  <tr>
                    <th class="col-category">구분</th>
                    <th class="col-item-left">검사항목</th>
                    <th class="col-item-right">결과</th>
                    <th class="col-judgment">판정</th>
                  </tr>
                  <tr>
                    <th></th>
                    <th class="sub-header-cell">(검진일)</th>
                    <th></th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td class="category-cell" rowspan="2">간</td>
                    <td class="item-cell-left" rowspan="2">
                      간초음파검사, 혈청알파태아단백검사<br><span class="exam-date">({{ displayData?.exam_date || displayData?.liver_exam_date || '2025년 5월 9일' }})</span>
                    </td>
                    <td class="item-cell-right">
                      <div class="liver-result-section">
                        <div class="result-content">
                          간실질: {{ displayData?.liver_parenchyma || displayData?.ultrasound_result || '지방간, 거친 에코' }}
                        </div>
                      </div>
                    </td>
                    <td class="judgment-cell" rowspan="2">
                      기타: {{ displayData?.liver_judgment || displayData?.liver_cancer_judgment || '지방간, 거친 에코' }}
                    </td>
                  </tr>
                  <tr>
                    <td class="item-cell-right">
                      <div class="liver-result-section">
                        <div class="result-content">
                          정밀검사<br>검사수치: {{ displayData?.afp || displayData?.afp_value || '2.80' }} ng/ml / 기준치: {{ displayData?.afp_reference || '8.1' }} 이하
                        </div>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
              <div class="judgment-note">
                ※ 판정구분에 따른 판정기준을 그대로 기입
              </div>
            </div>

            <!-- 권고사항 -->
            <div class="liver-recommendation">
              <div class="recommendation-title">권고사항</div>
              <div class="recommendation-content">
                <p>간초음파 검사상 지방간이 있으며, 간암수치는 정상입니다. 지방간은 간에 지방이 침착되어 발생하는 것으로 음주와 비만 등이 주요 원인입니다. 적절한 운동과 체중 조절 및 절주가 필요합니다. 정기적인 간암검진을 받으시기 바랍니다. 간초음파 검사상 간이 거칠게 보이며, 간암수치는 정상입니다. 만성간질환에서 보일 수 있는 소견으로, 향후 정기적인 간암 검진을 받으시기 바랍니다.</p>
              </div>
            </div>

            <!-- 판정의사 정보 -->
            <div class="liver-doctor-info">
              <div class="doctor-info-row">
                <div class="doctor-info-item">
                  <span class="doctor-label">판정일</span>
                  <span class="doctor-value">{{ displayData?.judgment_date || displayData?.liver_judgment_date || '2025년 5월 10일' }}</span>
                </div>
                <div class="doctor-info-item">
                  <span class="doctor-label">판정의사</span>
                  <div class="doctor-details">
                    <span class="doctor-license">면허번호: {{ displayData?.doctor_license || displayData?.liver_doctor_license || '112353' }}</span>
                    <span class="doctor-name">의사명: {{ displayData?.doctor_name || displayData?.liver_doctor || '김현균' }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 하단 안내사항 -->
            <div class="liver-footer">
              <div class="footer-title">간암 검진 결과통보서</div>
              <div class="footer-content">
                <p><strong>건강보험가입자:</strong> 본 결과통보서에 상급종합병원 진료가 필요한 경우 기재되어 있으면 본 결과통보서로 진료를 받을 수 있습니다.</p>
                <p><strong>의료급여수급권자:</strong> 이상소견으로 인한 치료가 필요한 경우 본 결과통보서로 검진을 받은 의료급여기관에서 진료를 받을 수 있습니다. 기타 의료급여는 의료급여법 시행규칙 제3조에 따라 절차를 진행하시기 바랍니다. 선택의료급여 대상자는 선택한 기관에서 먼저 진료를 받으시기 바랍니다.</p>
                <p><strong>고위험군 검진:</strong> 간암 고위험군(40세 이상, 간경화, B형간염 항원 양성, C형간염 항체 양성, B형 또는 C형 간염바이러스에 의한 만성간질환자)은 6개월마다 간암 검진(간초음파검사, 혈청알파태아단백검사)을 받는 것이 좋습니다.</p>
                <p><strong>증상 및 추적관찰:</strong> 간암 검진으로 모든 암을 발견할 수 있는 것은 아닙니다. 체중감소, 황달, 갑작스러운 피로감 등 의심 증상이 나타나면 즉시 의사와 상담이 필요합니다. 판정이 "이상소견 없음"인 경우 권고사항을 따르시기 바랍니다.</p>
                <p><strong>특례자 면제:</strong> 간암 특례자로 등록된 분은 특례자 등록이 해제될 때까지 간암 검진을 받지 않습니다.</p>
                <p><strong>경제적 지원:</strong> 간암으로 진단받은 경우 일정 요건(건강보험료 납부, 국가암검진 참여 등)을 충족하면 암환자 의료비 지원 사업 대상이 될 수 있습니다. (자세한 사항은 관할 보건소에 문의하시기 바랍니다)</p>
              </div>
              <div class="footer-closing">
                <p>귀하의 간암 검진 결과를 위와 같이 통보합니다.</p>
                <div class="footer-institution">
                  <span>요양기관 기호: {{ displayData?.institution_code || '41393775' }}</span>
                  <span>검진기관명: {{ displayData?.institution_name || '장이편한내과의원' }}</span>
                  <span>통보일: {{ displayData?.notification_date || displayData?.exam_date || '2025년 05월 12일' }}</span>
                </div>
              </div>
            </div>
          </div>
        </template>

        <!-- 대장암 검진: PDF 형식 -->
        <template v-else-if="examType === 'colon'">
          <div class="health-check-pdf-format">
            <!-- 헤더 -->
            <div class="colon-header">
              <h2 class="colon-title">대장암 검진 결과통보서</h2>
              <div class="colon-header-info">
                <div class="colon-info-item">
                  <span class="colon-label">성명</span>
                  <span class="colon-value">{{ displayData?.name || 'N/A' }}</span>
                </div>
                <div class="colon-info-item">
                  <span class="colon-label">주민등록번호</span>
                  <span class="colon-value">{{ displayData?.resident_number || '670301-1******' }}</span>
                </div>
              </div>
            </div>

            <!-- 검사 결과 테이블 -->
            <div class="table-section">
              <table class="health-check-table colon-table">
                <thead>
                  <tr>
                    <th class="col-category">구분</th>
                    <th class="col-item-left">검사항목</th>
                    <th class="col-item-right">결과</th>
                    <th class="col-judgment">판정</th>
                  </tr>
                  <tr>
                    <th></th>
                    <th class="sub-header-cell">(검진일)</th>
                    <th></th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td class="category-cell" rowspan="2">대장암</td>
                    <td class="item-cell-left" rowspan="2">
                      분변잠혈검사<br><span class="exam-date">({{ displayData?.exam_date || displayData?.colon_exam_date || '2025년 5월 9일' }})</span>
                    </td>
                    <td class="item-cell-right">
                      <div class="colon-result-section">
                        <div class="result-subheader">소견 (병변위치)</div>
                        <div class="result-content">
                          {{ displayData?.lesion_location || '' }}
                        </div>
                      </div>
                    </td>
                    <td class="judgment-cell" rowspan="2">
                      {{ displayData?.judgment || displayData?.colon_cancer_judgment || '잠혈반응 없음' }}
                    </td>
                  </tr>
                  <tr>
                    <td class="item-cell-right">
                      <div class="colon-result-section">
                        <div class="result-content">
                          검사방법: {{ displayData?.test_method || '정량' }}<br>- 결과: {{ displayData?.fecal_occult_blood || '음성' }}(검사결과: {{ displayData?.test_result || displayData?.colon_exam_value || '3' }} ng/ml / 참고치: {{ displayData?.reference_value || '50' }} ng/ml 이하)
                        </div>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- 권고사항 -->
            <div class="colon-recommendation">
              <div class="recommendation-title">권고사항</div>
              <div class="recommendation-content">
                <p>* 분변잠혈반응 검사 결과 음성(대변에서 혈액이 검출되지 않음)입니다. 이러한 경우 대장에 아무런 이상이 없을 가능성이 높으나 경우에 따라 대장에 병변(염증, 용종, 암 등)이 있는 경우에도 정상으로 나올 수 있습니다. 그러므로 최근 의심되는 증상(체중감소, 대변 굵기의 변화, 혈변 등)이 있으면 의료기관을 방문하시어 진료상담을 받으시기 바랍니다.</p>
              </div>
            </div>

            <!-- 판정의사 정보 -->
            <div class="colon-doctor-info">
              <div class="doctor-info-row">
                <div class="doctor-info-item">
                  <span class="doctor-label">판정일</span>
                  <span class="doctor-value">{{ displayData?.judgment_date || displayData?.colon_judgment_date || '2025년 5월 10일' }}</span>
                </div>
                <div class="doctor-info-item">
                  <span class="doctor-label">판정의사</span>
                  <div class="doctor-details">
                    <span class="doctor-license">면허번호: {{ displayData?.doctor_license || displayData?.colon_doctor_license || '112353' }}</span>
                    <span class="doctor-name">의사명: {{ displayData?.doctor_name || displayData?.colon_doctor || '김현균' }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 하단 안내사항 -->
            <div class="colon-footer">
              <div class="footer-content">
                <p>※(건강보험가입자) 건강검진 결과통보서상 상급종합병원에서의 요양급여가 필요하다는 의사 소견이 기재된 경우, 요양급여의뢰서(진료의뢰서)로 갈음되며 본 통보서를 활용하여 상급종합병원에서 진료를 받으실 수 있습니다.</p>
                <p>※(의료급여수급권자) 건강검진 결과 이상소견이 발견되어 진료담당의사가 검진결과서에 추가 진료가 필요하다는 의사소견을 기재한 경우 동 검진결과서를 의료급여의뢰서로 갈음하여 검진을 실시한 의료급여기관에서 진료를 받으실 수 있습니다. 그 이외의 의료급여가 필요한 경우에는 「의료급여법 시행규칙」제3조의 의료급여절차에 따라 진료를 받으셔야 하며, 선택의료급여기관 적용 대상자는 본인이 선택한 의료급여기관에서 먼저 진료를 받으셔야 합니다.</p>
                <p>※ 최근 발생이 급격히 증가하고 있는 대장암은 정기검진을 통해 조기 발견이 가능하며, 조기 발견된 경우 내시경적 치료 또는 수술적 치료로 완치 가능한 암입니다.</p>
                <p>※ 대장암은 50세 이상에서 급격하게 증가하므로 특별한 증상이 없더라도 50세이상 남녀 모두 매년 분변잠혈검사를 받도록 권고하고 있습니다. 분변잠혈검사에 이상이 있는 경우에는 다음연도 1월말까지 대장내시경검사를 통해 대장암 발생 여부를 확인할 수 있습니다.</p>
                <p>※ 「암검진 실시기준」 제4조에 따라 대장암 산정특례자 또는 대장암검진으로 대장내시경 검사를 받은 자 또는 「국민건강보험법」 및 「의료급여법」에 따른 대장내시경 검사 후 5년이 경과하지 않은 자는 대장암 검진 대상에서 유예됩니다.(단, 본인 희망 시 대상자로 등록 가능합니다.)</p>
                <p>※ 분변잠혈검사만으로 모든 대장 질환을 판별할 수 없으므로 분변잠혈검사가 음성이라 하더라도 의심되는 증상(체중감소, 대변 굵기의 변화, 혈변 등)이 있으면 의사와 상담이 필요하고, 검사 결과 이상소견없음 이외의 판정을 받은 경우 권고사항에 따라 조치를 취하시기 바랍니다.</p>
                <p>※ 대장암으로 진단받은 사람 중 관련 요건(건강보험료, 국가 암검진 수검 여부 등)을 갖춘 사람은 암환자 의료비 지원사업의 대상이 될 수 있습니다.(상세 내용은 관할 보건소 문의)</p>
              </div>
              <div class="footer-closing">
                <p>귀하의 대장암 검진 결과를 위와 같이 통보합니다.</p>
                <div class="footer-institution">
                  <span>요양기관 기호: {{ displayData?.institution_code || '41393775' }}</span>
                  <span>{{ displayData?.notification_date || displayData?.exam_date || '2025년 05월 12일' }}</span>
                  <span>검진기관명: {{ displayData?.institution_name || '장이편한내과의원' }}</span>
                </div>
              </div>
            </div>
          </div>
        </template>

        <!-- 심뇌혈관질환 위험평가: PDF 형식 -->
        <template v-else-if="examType === 'cardiovascular'">
          <div class="health-check-pdf-format">
            <!-- 헤더 -->
            <div class="cardiovascular-header">
              <h2 class="cardiovascular-title">심뇌혈관질환 위험평가</h2>
              <p class="cardiovascular-note">* 심뇌혈관질환은 뇌졸중, 심근경색을 포괄하는 질환을 뜻합니다.</p>
              <div class="cardiovascular-personal-info">
                <div class="personal-info-row">
                  <div class="personal-info-item">
                    <span class="personal-label">성명</span>
                    <span class="personal-value">{{ displayData?.name || 'N/A' }}</span>
                  </div>
                  <div class="personal-info-item">
                    <span class="personal-label">성별</span>
                    <span class="personal-value">{{ displayData?.gender || '남자' }}</span>
                  </div>
                  <div class="personal-info-item">
                    <span class="personal-label">연령</span>
                    <span class="personal-value">{{ displayData?.age || displayData?.calculated_age || '58' }}세</span>
                  </div>
                  <div class="personal-info-item">
                    <span class="personal-label">검진일자</span>
                    <span class="personal-value">{{ displayData?.exam_date || '2025년 5월 9일' }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 위험평가 섹션 -->
            <div class="risk-assessment-section">
              <div class="risk-item">
                <div class="risk-label">나의 심뇌혈관질환 발생 위험 ({{ displayData?.age || displayData?.calculated_age || '58' }}세 {{ displayData?.gender || '남자' }} 평균 대비)</div>
                <div class="risk-value">{{ displayData?.risk_multiplier || displayData?.risk_ratio || '1.72' }} 배</div>
              </div>
              
              <div class="risk-probability-section">
                <div class="probability-label">향후 10년 이내에 심뇌혈관질환이 발생할 확률</div>
                <div class="probability-comparison">
                  <div class="probability-item">
                    <span class="probability-name">{{ displayData?.name || '홍길동' }} 님</span>
                    <span class="probability-value">{{ displayData?.risk_score || displayData?.ten_year_risk || '13.6' }}%</span>
                  </div>
                  <div class="probability-item">
                    <span class="probability-name">{{ displayData?.age || displayData?.calculated_age || '58' }}세 {{ displayData?.gender || '남자' }} 평균</span>
                    <span class="probability-value">{{ displayData?.average_risk || '7.9' }}%</span>
                  </div>
                </div>
                <!-- 막대 그래프 -->
                <div class="risk-bar-chart">
                  <div class="bar-item">
                    <div class="bar-label">{{ displayData?.name || '홍길동' }} 님</div>
                    <div class="bar-container">
                      <div class="bar-fill" :style="{ width: (displayData?.risk_score || displayData?.ten_year_risk || 13.6) + '%' }"></div>
                      <span class="bar-value">{{ displayData?.risk_score || displayData?.ten_year_risk || '13.6' }}%</span>
                    </div>
                  </div>
                  <div class="bar-item">
                    <div class="bar-label">{{ displayData?.age || displayData?.calculated_age || '58' }}세 {{ displayData?.gender || '남자' }} 평균</div>
                    <div class="bar-container">
                      <div class="bar-fill average" :style="{ width: (displayData?.average_risk || 7.9) + '%' }"></div>
                      <span class="bar-value">{{ displayData?.average_risk || '7.9' }}%</span>
                    </div>
                  </div>
                  <div class="bar-scale">
                    <span>0</span>
                    <span>20</span>
                    <span>40</span>
                    <span>60</span>
                    <span>80</span>
                    <span>100</span>
                  </div>
                </div>
              </div>

              <div class="risk-item">
                <div class="risk-label">심뇌혈관 나이</div>
                <div class="risk-value">{{ displayData?.cardiovascular_age || '66' }}세</div>
              </div>
            </div>

            <!-- 건강관련요인 테이블 -->
            <div class="health-factors-section">
              <div class="section-title">건강관련요인 알아보기</div>
              <table class="health-check-table health-factors-table">
                <thead>
                  <tr>
                    <th class="col-factor">건강관련요인</th>
                    <th class="col-current">현재 상태</th>
                    <th class="col-target">목표 상태</th>
                    <th class="col-status">건강신호등</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td class="factor-cell">체중</td>
                    <td class="current-cell">{{ displayData?.weight || '78.1' }}</td>
                    <td class="target-cell">{{ displayData?.target_weight || '69kg 미만' }}</td>
                    <td class="status-cell">
                      <span class="status-badge danger">위험</span>
                    </td>
                  </tr>
                  <tr>
                    <td class="factor-cell">허리둘레</td>
                    <td class="current-cell">{{ displayData?.waist_circumference || '93.0' }}cm</td>
                    <td class="target-cell">{{ displayData?.target_waist || '90cm 미만' }}</td>
                    <td class="status-cell">
                      <span class="status-badge danger">위험</span>
                    </td>
                  </tr>
                  <tr>
                    <td class="factor-cell">신체활동</td>
                    <td class="current-cell">{{ displayData?.physical_activity || '주 2회' }}</td>
                    <td class="target-cell">{{ displayData?.target_activity || '주 5회 이상' }}</td>
                    <td class="status-cell">
                      <span class="status-badge danger">위험</span>
                    </td>
                  </tr>
                  <tr>
                    <td class="factor-cell">혈압</td>
                    <td class="current-cell">{{ displayData?.blood_pressure_systolic || '147' }}mmHg / {{ displayData?.blood_pressure_diastolic || '104' }}mmHg</td>
                    <td class="target-cell">{{ displayData?.target_bp || '120/80 mmHg 미만' }}</td>
                    <td class="status-cell">
                      <span class="status-badge danger">위험</span>
                    </td>
                  </tr>
                  <tr>
                    <td class="factor-cell">흡연</td>
                    <td class="current-cell">{{ displayData?.smoking || '금연 중' }}</td>
                    <td class="target-cell">{{ displayData?.target_smoking || '금연 유지' }}</td>
                    <td class="status-cell">
                      <span class="status-badge caution">주의</span>
                    </td>
                  </tr>
                  <tr>
                    <td class="factor-cell">음주</td>
                    <td class="current-cell">{{ displayData?.alcohol || '적정음주' }}</td>
                    <td class="target-cell">{{ displayData?.target_alcohol || '유지' }}</td>
                    <td class="status-cell">
                      <span class="status-badge safe">안전</span>
                    </td>
                  </tr>
                  <tr>
                    <td class="factor-cell">공복혈당</td>
                    <td class="current-cell">{{ displayData?.blood_sugar || '101' }}mg/dL</td>
                    <td class="target-cell">{{ displayData?.target_blood_sugar || '100 mg/dL 미만' }}</td>
                    <td class="status-cell">
                      <span class="status-badge caution">주의</span>
                    </td>
                  </tr>
                  <tr>
                    <td class="factor-cell">총 콜레스테롤</td>
                    <td class="current-cell">{{ displayData?.total_cholesterol || '비해당' }}</td>
                    <td class="target-cell"></td>
                    <td class="status-cell"></td>
                  </tr>
                  <tr>
                    <td class="factor-cell">LDL 콜레스테롤</td>
                    <td class="current-cell">{{ displayData?.ldl_cholesterol || '비해당' }}</td>
                    <td class="target-cell"></td>
                    <td class="status-cell"></td>
                  </tr>
                </tbody>
              </table>
              
              <div class="health-factors-note">
                <p>본 결과는 {{ displayData?.name || '홍길동' }}님의 문진 및 검진 결과를 바탕으로 현재 상태와 목표 상태를 제시한 것입니다. '주의' 또는 '위험'으로 표시된 요인에 대해서는 적극적인 개선 노력이 필요합니다. 또한 고혈압, 당뇨병, 이상지질혈증 약물치료 중인 경우 수치가 목표 수준으로 조절되어 있어도 '주의'로 표시되며 지속적인 관리가 필요합니다.</p>
                <p>※ 목표 상태는 일반적인 권고 기준이며, 개인의 건강 수준에 따라 달라질 수 있으니 의사와 상담하시기 바랍니다.</p>
              </div>
            </div>

            <!-- 개선 효과 섹션 -->
            <div class="improvement-section">
              <div class="section-title">건강관련요인을 개선하면</div>
              <div class="improvement-content">
                <div class="improvement-item">
                  <div class="improvement-label">향후 10년 이내에 심뇌혈관질환이 발생할 확률이 현재 상태 대비</div>
                  <div class="improvement-value">{{ displayData?.improvement_reduction || '65' }}% 감소</div>
                  <div class="improvement-detail">({{ displayData?.risk_score || displayData?.ten_year_risk || '13.6' }}% → {{ displayData?.improved_risk || '4.8' }}%)</div>
                </div>
                <div class="improvement-item">
                  <div class="improvement-label">심뇌혈관 나이</div>
                  <div class="improvement-value">{{ displayData?.cardiovascular_age || '66' }}세 → {{ displayData?.improved_cardiovascular_age || '51' }}세</div>
                </div>
              </div>
            </div>

            <!-- 하단 정보 -->
            <div class="cardiovascular-footer">
              <p>귀하의 건강검진 결과를 위와 같이 통보합니다.</p>
              <div class="footer-doctor-info">
                <div class="footer-info-row">
                  <span>판정일: {{ displayData?.judgment_date || '2025년 5월 10일' }}</span>
                  <span>검진의사 면허(자격)/번호: {{ displayData?.doctor_license || '112353' }}</span>
                  <span>성명: {{ displayData?.doctor_name || '김현균' }}</span>
                </div>
              </div>
              <div class="footer-date">
                {{ displayData?.notification_date || displayData?.exam_date || '2025년 5월 12일' }}
              </div>
            </div>
          </div>
        </template>

        <!-- 다른 검진 유형: 기존 형식 유지 -->
        <template v-else>
          <div class="result-grid">
            <div v-if="displayData?.name" class="result-item">
              <span class="label">이름:</span>
              <span class="value">{{ displayData?.name }}</span>
            </div>
            <div v-if="displayData?.exam_date" class="result-item">
              <span class="label">검진일:</span>
              <span class="value">{{ displayData?.exam_date }}</span>
            </div>
            <div v-if="displayData?.institution_name" class="result-item">
              <span class="label">검진기관:</span>
              <span class="value">{{ displayData?.institution_name }}</span>
            </div>

            <template v-if="examType === 'colon'">
              <div v-if="displayData?.fecal_occult_blood" class="result-item">
                <span class="label">분변잠혈:</span>
                <span class="value">{{ displayData?.fecal_occult_blood }}</span>
              </div>
            </template>
          </div>

          <button type="button" class="btn-reset" @click="resetUpload">
            다시 업로드
          </button>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  title: String,
  icon: String,
  examType: String,
  resultData: Object,
  displayOnly: {  // 결과만 표시하는 모드
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['upload', 'reset'])

const fileInput = ref(null)
const selectedFile = ref(null)
const uploading = ref(false)

// 표시할 데이터
const displayData = computed(() => {
  return props.resultData
})

const hasData = computed(() => {
  if (!displayData.value) return false
  // 객체인 경우 키 개수 확인
  if (typeof displayData.value === 'object' && !Array.isArray(displayData.value)) {
    const keys = Object.keys(displayData.value)
    // null 값만 있는 경우 제외
    return keys.length > 0 && keys.some(key => displayData.value[key] !== null && displayData.value[key] !== undefined)
  }
  return true
})

const hasSelectedFile = computed(() => {
  return selectedFile.value !== null
})

// 기타문진 항목별 실시대상자 여부 (임시로 하드코딩, 나중에 데이터에서 가져올 수 있음)
const otherExamEligibility = ref({
  hepatitisB: false,
  hepatitisC: false,
  depression: false,
  psychosis: false,
  cognitive: false,
  boneDensity: false,
  elderlyPhysical: false,
  elderlyFunction: false
})

// BMI 판정 함수
const getBMIJudgment = (value) => {
  if (!value) return '미기재'
  const bmi = parseFloat(value)
  if (isNaN(bmi)) return '미기재'
  if (bmi < 18.5) return '저체중'
  if (bmi < 25) return '정상'
  if (bmi < 30) return '과체중'
  return '비만'
}

// BMI 범위 코드
const getBMIRange = (value) => {
  if (!value) return ''
  const bmi = parseFloat(value)
  if (isNaN(bmi)) return ''
  if (bmi < 18.5) return 'under'
  if (bmi < 25) return 'normal'
  if (bmi < 30) return 'over'
  return 'obese'
}

const getBMIStatusClass = (value) => {
  if (!value) return ''
  const bmi = parseFloat(value)
  if (isNaN(bmi)) return ''
  if (bmi < 18.5) return 'result-warning'
  if (bmi < 25) return 'result-normal'
  if (bmi < 30) return 'result-warning'
  return 'result-danger'
}

// 이상지질혈증 박스 상태
const getLipidBoxState = (data) => {
  const tc = parseFloat(data.total_cholesterol)
  const tg = parseFloat(data.triglycerides)
  const hdl = parseFloat(data.hdl_cholesterol)
  const ldl = parseFloat(data.ldl_cholesterol)
  const status = (data.cholesterol_status || '').toLowerCase()

  const flags = {
    normal: false,
    highTotal: false,
    highTrig: false,
    lowHDL: false,
    chronic: false
  }

  if (!Number.isNaN(tc) && tc >= 200) flags.highTotal = true
  if (!Number.isNaN(ldl) && ldl >= 130) flags.highTotal = true
  if (!Number.isNaN(tg) && tg >= 150) flags.highTrig = true
  if (!Number.isNaN(hdl) && hdl < 60) flags.lowHDL = true
  if (status.includes('질환') || status.includes('유질환')) flags.chronic = true

  // 정상 박스는 기본적으로 빈 박스로 표시 (PDF와 동일하게 체크 없음)
  flags.normal = false

  return flags
}

// 혈압 박스 상태
const getBpBoxState = (data) => {
  const sys = parseInt(data.blood_pressure_systolic)
  const dia = parseInt(data.blood_pressure_diastolic)
  const status = (data.blood_pressure_status || '').toLowerCase()

  const high = (!Number.isNaN(sys) && sys >= 140) || (!Number.isNaN(dia) && dia >= 90)
  const pre =
    !high &&
    (
      (!Number.isNaN(sys) && sys >= 120 && sys <= 139) ||
      (!Number.isNaN(dia) && dia >= 80 && dia <= 89)
    )
  const chronic = status.includes('질환')
  const normal = !high && !pre && !chronic && (!Number.isNaN(sys) || !Number.isNaN(dia))

  return {
    normal,
    chronic,
    pre,
    high
  }
}

// 간 기능 박스 상태
const getLiverBoxState = (data) => {
  const ast = parseInt(data.ast)
  const alt = parseInt(data.alt)
  const ggtp = parseInt(data.gamma_gtp)

  const astAbn = !Number.isNaN(ast) && ast > 40
  const altAbn = !Number.isNaN(alt) && alt > 35
  // γGTP: 남 63 이하 / 여 35 이하 -> 성별 정보 없으므로 63 기준 사용
  const ggtpAbn = !Number.isNaN(ggtp) && ggtp > 63

  const hasAny = (!Number.isNaN(ast)) || (!Number.isNaN(alt)) || (!Number.isNaN(ggtp))
  const abnormal = astAbn || altAbn || ggtpAbn
  const normal = hasAny && !abnormal

  return {
    normal,
    abnormal
  }
}

// 신장 기능 박스 상태
const getKidneyBoxState = (data) => {
  const creat = parseFloat(data.creatinine)
  const egfr = parseFloat(data.egfr)

  const creatAbn = !Number.isNaN(creat) && creat > 1.5
  const egfrAbn = !Number.isNaN(egfr) && egfr < 60

  const hasAny = (!Number.isNaN(creat)) || (!Number.isNaN(egfr))
  const abnormal = creatAbn || egfrAbn
  const normal = hasAny && !abnormal

  return {
    normal,
    abnormal
  }
}

// 요단백 판정 박스 상태
const getUrineProteinState = (value) => {
  if (!value) return ''
  const txt = String(value).toLowerCase()

  // 단백뇨 의심: '+' 포함하거나 'protein', '단백' 포함
  if (txt.includes('+') || txt.includes('protein') || txt.includes('단백')) return 'abnormal'
  // 경계: 'tr' 또는 'trace'
  if (txt.includes('tr') || txt.includes('trace')) return 'border'
  // 나머지: 정상
  return 'normal'
}

// 흉부질환 판정 박스 상태
const getChestDiseaseState = (value) => {
  if (!value) return 'normal'
  const txt = String(value).toLowerCase()
  
  // 비활동성 폐결핵
  if (txt.includes('비활동') || txt.includes('inactive') || txt.includes('폐결핵')) return 'inactive'
  // 질환의심
  if (txt.includes('의심') || txt.includes('suspected') || txt.includes('이상') || txt.includes('abnormal')) return 'suspected'
  // 정상
  if (txt === '정상' || txt === 'normal' || txt === '음성' || txt === 'negative') return 'normal'
  // 기타
  return 'other'
}

// 혈압 판정 함수
const getBloodPressureJudgment = (systolic, diastolic) => {
  if (!systolic || !diastolic) return '미측정'
  const sys = parseInt(systolic)
  const dia = parseInt(diastolic)
  if (isNaN(sys) || isNaN(dia)) return '미측정'
  if (sys >= 140 || dia >= 90) return '고혈압'
  if (sys >= 130 || dia >= 85) return '주의'
  return '정상'
}

const getBloodPressureClass = (systolic, diastolic) => {
  if (!systolic || !diastolic) return ''
  const sys = parseInt(systolic)
  const dia = parseInt(diastolic)
  if (isNaN(sys) || isNaN(dia)) return ''
  if (sys >= 140 || dia >= 90) return 'result-danger'
  if (sys >= 130 || dia >= 85) return 'result-warning'
  return 'result-normal'
}

// 공복혈당 판정 함수
const getBloodSugarJudgment = (value) => {
  if (!value) return '미측정'
  const bs = parseInt(value)
  if (isNaN(bs)) return '미측정'
  if (bs >= 126) return '당뇨 의심'
  if (bs >= 100) return '주의'
  return '정상'
}

const getBloodSugarClass = (value) => {
  if (!value) return ''
  const bs = parseInt(value)
  if (isNaN(bs)) return ''
  if (bs >= 126) return 'result-danger'
  if (bs >= 100) return 'result-warning'
  return 'result-normal'
}

// 허리둘레 상태 (복부비만) 판정
const getWaistStatus = (waist) => {
  if (!waist) return '비해당'
  const w = parseFloat(waist)
  if (isNaN(w)) return '비해당'
  // 성별 정보가 없으므로 남성 기준 90cm, 여성 85cm 중 더 엄격한 85cm를 사용하지 않고
  // PDF 기준 설명(남 90, 여 85)이 표시되어 있어 남성 기준 90으로 판단
  return w >= 90 ? '복부 비만' : '정상'
}

const triggerFileInput = () => {
  fileInput.value?.click()
}

const handleFileSelect = (event) => {
  const files = Array.from(event.target.files || [])
  if (!files.length) return

  // 첫 번째 파일은 선택 표시용으로 보관
  selectedFile.value = files[0]

  // PDF / 이미지(PNG, JPG 등)만 허용
  const validFiles = files.filter((file) => {
    const mime = file.type || ''
    const name = file.name ? file.name.toLowerCase() : ''

    const isPdf = mime === 'application/pdf' || name.endsWith('.pdf')
    const isImage =
      mime.startsWith('image/') ||
      name.endsWith('.png') ||
      name.endsWith('.jpg') ||
      name.endsWith('.jpeg') ||
      name.endsWith('.webp')

    return isPdf || isImage
  })

  if (!validFiles.length) {
    alert('PDF, PNG, JPG 형식의 건강검진 결과 파일만 업로드 가능합니다.')
    selectedFile.value = null
    return
  }

  // 파일만 저장하고 업로드/분석은 하지 않음 (AI 진단 받기 클릭 시 수행)
  // 파일을 부모 컴포넌트에 전달하여 저장
  for (const file of validFiles) {
    emit('upload', {
      examType: props.examType,
      file: file,
      data: null  // 아직 분석하지 않음
    })
  }
  
  console.log(`✅ ${props.title} 파일 선택 완료 (${validFiles.length}개). AI 진단 받기 클릭 시 분석됩니다.`)
}

const uploadAndAnalyze = async (fileOverride) => {
  const file = fileOverride || selectedFile.value
  if (!file) return

  uploading.value = true

  try {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('exam_type', props.examType)

    // 상대경로로 호출하여 Vite dev 서버 프록시(/api) 또는 동일 오리진 백엔드에 맞춤
    const response = await fetch('/api/upload-health-check', {
      method: 'POST',
      body: formData
    })
    if (!response.ok) {
      const text = await response.text()
      throw new Error(`status ${response.status}: ${text || 'no body'}`)
    }

    let data = {}
    try {
      const text = await response.text()
      data = text ? JSON.parse(text) : {}
    } catch (e) {
      console.error('❌ 업로드 응답 JSON 파싱 실패:', e)
      throw e
    }

    if (data.success) {
      emit('upload', {
        examType: props.examType,
        data: data.data
      })
      console.log(`✅ ${props.title} 분석 완료`)
    } else {
      console.error(`❌ 분석 실패: ${data.error}`)
    }
  } catch (error) {
    console.error('❌ 업로드 중 오류가 발생했습니다:', error)
  } finally {
    uploading.value = false
  }
}

const resetUpload = () => {
  selectedFile.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
  emit('reset', props.examType)
}

const resetFileSelection = () => {
  selectedFile.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
  // 부모 컴포넌트에 파일 제거 알림
  emit('reset', props.examType)
}
</script>

<style scoped>
.health-check-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.health-check-card.display-only {
  padding: 0;
  box-shadow: none;
  background: transparent;
}

/* 일반건강검진 결과가 있을 때 전체 너비 사용 */
.health-check-card.has-data:has(.health-check-pdf-format) {
  grid-column: 1 / -1;
  width: 100%;
  max-width: 100%;
}

.health-check-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

.health-check-card.has-data {
  border: 2px solid #48bb78;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.card-title h4 {
  font-size: 1.1rem;
  font-weight: 600;
  color: #2d3748;
  margin: 0;
}

.icon {
  font-size: 1.4rem;
}

.status-badge {
  background: #48bb78;
  color: white;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 600;
}

.upload-zone {
  text-align: center;
  padding: 24px;
}

.btn-upload {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 auto;
  transition: all 0.3s ease;
}

.btn-upload:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(102, 126, 234, 0.3);
}

.upload-icon {
  font-size: 1.2rem;
}

.file-selected-state {
  padding: 20px;
  background: #f0f9ff;
  border: 2px solid #3b82f6;
  border-radius: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.selected-file-info {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.file-icon {
  font-size: 2rem;
}

.file-details {
  flex: 1;
}

.file-name {
  font-size: 1rem;
  font-weight: 600;
  color: #1e40af;
  margin: 0 0 4px 0;
}

.file-hint {
  font-size: 0.85rem;
  color: #64748b;
  margin: 0;
}

.btn-reset-file {
  background: #ef4444;
  color: white;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.btn-reset-file:hover {
  background: #dc2626;
  transform: translateY(-1px);
}

.loading-state {
  text-align: center;
  padding: 24px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #e2e8f0;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 12px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.result-display {
  background: #f7fafc;
  border-radius: 8px;
  padding: 16px;
}

.result-grid {
  display: grid;
  gap: 10px;
  margin-bottom: 12px;
}

.result-item {
  display: flex;
  justify-content: space-between;
  padding: 8px;
  background: white;
  border-radius: 4px;
  font-size: 0.9rem;
}

.result-item .label {
  font-weight: 600;
  color: #4a5568;
}

.result-item .value {
  color: #2d3748;
}

.btn-reset {
  width: 100%;
  background: #e2e8f0;
  color: #2d3748;
  border: none;
  padding: 8px 16px;
  border-radius: 6px;
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s ease;
}

.btn-reset:hover {
  background: #cbd5e0;
}

/* PDF 형식 스타일 */
.health-check-pdf-format {
  width: 100%;
  background: white;
  padding: 20px 20px 20px 20px;
  position: relative;
  border-radius: 8px;
  box-sizing: border-box;
  border-right: 3px solid #48bb78;
}

/* 1페이지 스타일 */
.page-1 {
  margin-bottom: 40px;
  page-break-after: always;
  font-family: 'Malgun Gothic', sans-serif;
}

.page-1-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #48bb78;
}

.header-left {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.header-right {
  flex: 1;
  display: flex;
  justify-content: flex-end;
}

.main-title {
  font-size: 1.5rem;
  font-weight: 700;
  margin: 0 0 15px 0;
  color: #2d3748;
  text-align: left;
}

.sender-info {
  font-size: 0.9rem;
  line-height: 1.6;
  text-align: left;
}

.recipient-info {
  font-size: 0.9rem;
  line-height: 1.6;
  text-align: right;
}

.postal-code {
  font-weight: 600;
  margin-bottom: 4px;
}

.address {
  margin-bottom: 4px;
}

.clinic-name {
  font-weight: 600;
  margin-bottom: 4px;
}

.phone {
  margin-top: 4px;
}

.name {
  margin: 4px 0;
}

.exam-info-section {
  margin: 20px 0;
  padding: 15px;
  border: 1px solid #48bb78;
}

.exam-info-row {
  display: flex;
  gap: 30px;
  margin-bottom: 12px;
}

.exam-info-row:last-child {
  margin-bottom: 0;
}

.exam-info-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.exam-label {
  font-weight: 600;
  min-width: 100px;
}

.exam-value {
  flex: 1;
}

.checkbox-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.comprehensive-opinion {
  margin: 30px 0;
  padding: 20px;
  border: 2px solid #48bb78;
}

.opinion-title {
  font-size: 1.3rem;
  font-weight: 700;
  margin-bottom: 15px;
  text-align: center;
  padding: 10px;
  background: #f7fafc;
  border-bottom: 2px solid #48bb78;
}

.judgment-section {
  display: flex;
  flex-wrap: wrap;
  gap: 15px;
  margin-bottom: 20px;
  padding: 15px;
}

.judgment-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.opinion-statement {
  padding-top: 15px;
  border-top: 1px solid #48bb78;
  line-height: 1.8;
  text-align: left;
}

.opinion-statement p {
  margin: 8px 0;
  text-align: left;
}

.management-section {
  margin: 30px 0;
  line-height: 1.8;
  text-align: left;
}

.management-title {
  font-size: 1.1rem;
  font-weight: 700;
  margin-bottom: 20px;
  padding: 10px;
  background: #f7fafc;
  border-left: 4px solid #48bb78;
  text-align: left;
}

.management-subsection {
  margin-bottom: 25px;
  padding: 15px;
  border: 1px solid #48bb78;
  background: #fafafa;
  text-align: left;
}

.subsection-title {
  font-weight: 700;
  font-size: 1rem;
  margin-bottom: 12px;
  color: #2d3748;
  text-align: left;
}

.subsection-content {
  padding-left: 20px;
  text-align: left;
}

.subsection-content p {
  margin: 8px 0;
  text-align: left;
}

.suspected-diseases {
  font-weight: 600;
  margin-bottom: 12px;
  color: #e53e3e;
  text-align: left;
}

.disease-details {
  margin-top: 12px;
  text-align: left;
}

.disease-details p {
  text-align: left;
}

.note {
  color: #666;
  font-size: 0.9rem;
  margin: 12px 0;
  padding: 10px;
  background: #fff3cd;
  border-left: 4px solid #48bb78;
  text-align: left;
}

.examination-details {
  margin-top: 12px;
  padding-left: 20px;
  text-align: left;
}

.examination-details p {
  margin: 6px 0;
  font-size: 0.9rem;
  text-align: left;
}

.footer-note {
  margin-top: 30px;
  padding: 15px;
  background: #f7fafc;
  border-top: 1px solid #48bb78;
  font-size: 0.85rem;
  color: #666;
  text-align: left;
}

.footer-note p {
  text-align: left;
}

/* 2페이지 스타일 */
.page-2 {
  margin-top: 40px;
  page-break-before: always;
}

/* 위암 검진 결과통보서 스타일 */
.stomach-header {
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 2px solid #48bb78;
}

.stomach-title {
  font-size: 1.5rem;
  font-weight: 700;
  text-align: center;
  margin-bottom: 20px;
  color: #2d3748;
}

.stomach-header-info {
  display: flex;
  gap: 40px;
  justify-content: center;
}

.stomach-info-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.stomach-label {
  font-weight: 600;
  min-width: 100px;
}

.stomach-value {
  flex: 1;
}

.stomach-table {
  margin: 20px 0;
  border: 2px solid #48bb78;
}

.stomach-table thead tr:first-child th {
  border-bottom: 1px solid #48bb78;
}

.stomach-table .sub-header-cell {
  font-size: 0.85rem;
  font-weight: normal;
  padding: 4px 8px;
  text-align: center;
  border-bottom: 2px solid #48bb78;
}

.stomach-table th.col-item-left {
  width: 25%;
}

.stomach-table th.col-item-right {
  width: 45%;
}

.stomach-table th.col-judgment {
  width: 20%;
}

.stomach-table .item-cell-left {
  vertical-align: middle;
  padding: 8px;
  text-align: left;
}

.stomach-table .item-cell-left .exam-date {
  font-size: 0.9rem;
  color: #666;
}

.stomach-table .item-cell-right {
  vertical-align: top;
  padding: 8px;
  text-align: left;
}

.stomach-table .category-cell {
  text-align: center;
  vertical-align: middle;
}

.stomach-table .judgment-cell {
  text-align: center;
  vertical-align: middle;
  font-weight: 600;
}

.stomach-result-section {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.result-subheader {
  font-weight: 600;
  font-size: 0.9rem;
  color: #2d3748;
  margin-bottom: 4px;
}

.result-content {
  font-size: 0.9rem;
  line-height: 1.5;
}

.stomach-recommendation {
  margin: 30px 0;
  padding: 20px;
  border: 1px solid #48bb78;
  background: #fafafa;
}

.recommendation-title {
  font-size: 1.1rem;
  font-weight: 700;
  margin-bottom: 15px;
  color: #2d3748;
}

.recommendation-content {
  line-height: 1.8;
  text-align: left;
}

.recommendation-content p {
  margin: 0;
}

.stomach-doctor-info {
  margin: 30px 0;
  padding: 20px;
  border: 1px solid #48bb78;
}

.doctor-info-row {
  display: flex;
  gap: 40px;
  align-items: flex-start;
}

.doctor-info-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.doctor-label {
  font-weight: 600;
  min-width: 80px;
}

.doctor-value {
  flex: 1;
}

.doctor-details {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.doctor-license,
.doctor-name {
  font-size: 0.9rem;
}

.stomach-footer {
  margin-top: 40px;
  padding: 20px;
  border: 1px solid #48bb78;
  background: #f7fafc;
}

.footer-title {
  font-size: 1.2rem;
  font-weight: 700;
  margin-bottom: 20px;
  text-align: center;
  color: #2d3748;
}

.footer-content {
  line-height: 1.8;
  text-align: left;
  margin-bottom: 30px;
}

.footer-content p {
  margin: 12px 0;
  font-size: 0.9rem;
}

.footer-content strong {
  color: #2d3748;
}

.footer-closing {
  margin-top: 30px;
  padding-top: 20px;
  border-top: 1px solid #48bb78;
  text-align: center;
}

.footer-closing p {
  margin-bottom: 15px;
  font-weight: 600;
}

.footer-institution {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 0.9rem;
  color: #666;
}

/* 간암 검진 결과통보서 스타일 */
.liver-header {
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 2px solid #48bb78;
}

.liver-title {
  font-size: 1.5rem;
  font-weight: 700;
  text-align: center;
  margin-bottom: 20px;
  color: #2d3748;
}

.liver-header-info {
  display: flex;
  gap: 40px;
  justify-content: center;
}

.liver-info-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.liver-label {
  font-weight: 600;
  min-width: 100px;
}

.liver-value {
  flex: 1;
}

.liver-table {
  margin: 20px 0;
  border: 2px solid #48bb78;
}

.liver-table thead tr:first-child th {
  border-bottom: 1px solid #48bb78;
}

.liver-table .sub-header-cell {
  font-size: 0.85rem;
  font-weight: normal;
  padding: 4px 8px;
  text-align: center;
  border-bottom: 2px solid #48bb78;
}

.liver-table th.col-item-left {
  width: 25%;
}

.liver-table th.col-item-right {
  width: 45%;
}

.liver-table th.col-judgment {
  width: 20%;
}

.liver-table .item-cell-left {
  vertical-align: middle;
  padding: 8px;
  text-align: left;
}

.liver-table .item-cell-left .exam-date {
  font-size: 0.9rem;
  color: #666;
}

.liver-table .item-cell-right {
  vertical-align: top;
  padding: 8px;
  text-align: left;
}

.liver-table .category-cell {
  text-align: center;
  vertical-align: middle;
}

.liver-table .judgment-cell {
  text-align: center;
  vertical-align: middle;
  font-weight: 600;
}

.liver-result-section {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.judgment-note {
  margin-top: 8px;
  padding: 8px;
  font-size: 0.85rem;
  color: #666;
  text-align: left;
  font-style: italic;
}

.liver-recommendation {
  margin: 30px 0;
  padding: 20px;
  border: 1px solid #48bb78;
  background: #fafafa;
}

.liver-doctor-info {
  margin: 30px 0;
  padding: 20px;
  border: 1px solid #48bb78;
}

.liver-footer {
  margin-top: 40px;
  padding: 20px;
  border: 1px solid #48bb78;
  background: #f7fafc;
}

/* 대장암 검진 결과통보서 스타일 */
.colon-header {
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 2px solid #48bb78;
}

.colon-title {
  font-size: 1.5rem;
  font-weight: 700;
  text-align: center;
  margin-bottom: 20px;
  color: #2d3748;
}

.colon-header-info {
  display: flex;
  gap: 40px;
  justify-content: center;
}

.colon-info-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.colon-label {
  font-weight: 600;
  min-width: 100px;
}

.colon-value {
  flex: 1;
}

.colon-table {
  margin: 20px 0;
  border: 2px solid #48bb78;
}

.colon-table thead tr:first-child th {
  border-bottom: 1px solid #48bb78;
}

.colon-table .sub-header-cell {
  font-size: 0.85rem;
  font-weight: normal;
  padding: 4px 8px;
  text-align: center;
  border-bottom: 2px solid #48bb78;
}

.colon-table th.col-item-left {
  width: 25%;
}

.colon-table th.col-item-right {
  width: 45%;
}

.colon-table th.col-judgment {
  width: 20%;
}

.colon-table .item-cell-left {
  vertical-align: middle;
  padding: 8px;
  text-align: left;
}

.colon-table .item-cell-left .exam-date {
  font-size: 0.9rem;
  color: #666;
}

.colon-table .item-cell-right {
  vertical-align: top;
  padding: 8px;
  text-align: left;
}

.colon-table .category-cell {
  text-align: center;
  vertical-align: middle;
}

.colon-table .judgment-cell {
  text-align: center;
  vertical-align: middle;
  font-weight: 600;
}

.colon-result-section {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.colon-recommendation {
  margin: 30px 0;
  padding: 20px;
  border: 1px solid #48bb78;
  background: #fafafa;
}

.colon-doctor-info {
  margin: 30px 0;
  padding: 20px;
  border: 1px solid #48bb78;
}

.colon-footer {
  margin-top: 40px;
  padding: 20px;
  border: 1px solid #48bb78;
  background: #f7fafc;
}

/* 심뇌혈관질환 위험평가 스타일 */
.cardiovascular-header {
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 2px solid #48bb78;
}

.cardiovascular-title {
  font-size: 1.5rem;
  font-weight: bold;
  text-align: center;
  margin-bottom: 8px;
  color: #2d3748;
}

.cardiovascular-note {
  font-size: 0.9rem;
  text-align: center;
  color: #666;
  margin-bottom: 20px;
}

.cardiovascular-personal-info {
  margin-top: 20px;
}

.personal-info-row {
  display: flex;
  gap: 30px;
  justify-content: center;
  flex-wrap: wrap;
}

.personal-info-item {
  display: flex;
  gap: 8px;
  align-items: center;
}

.personal-label {
  font-weight: 600;
  color: #2d3748;
}

.personal-value {
  color: #1a202c;
}

.risk-assessment-section {
  margin: 30px 0;
  padding: 20px;
  border: 1px solid #48bb78;
  background: #fafafa;
}

.risk-item {
  margin-bottom: 20px;
  padding: 15px;
  background: white;
  border: 1px solid #48bb78;
}

.risk-label {
  font-size: 0.95rem;
  color: #4a5568;
  margin-bottom: 8px;
}

.risk-value {
  font-size: 1.3rem;
  font-weight: bold;
  color: #2d3748;
  text-align: center;
}

.risk-probability-section {
  margin: 30px 0;
  padding: 20px;
  background: white;
  border: 1px solid #e2e8f0;
}

.probability-label {
  font-size: 1rem;
  font-weight: 600;
  color: #2d3748;
  margin-bottom: 15px;
  text-align: center;
}

.probability-comparison {
  display: flex;
  justify-content: space-around;
  margin-bottom: 20px;
  gap: 20px;
}

.probability-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.probability-name {
  font-size: 0.9rem;
  color: #4a5568;
}

.probability-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #2d3748;
}

.risk-bar-chart {
  margin-top: 20px;
}

.bar-item {
  margin-bottom: 15px;
}

.bar-label {
  font-size: 0.85rem;
  color: #4a5568;
  margin-bottom: 5px;
}

.bar-container {
  position: relative;
  width: 100%;
  height: 30px;
  background: #e2e8f0;
  border: 1px solid #48bb78;
  margin-bottom: 5px;
}

.bar-fill {
  height: 100%;
  background: #3182ce;
  transition: width 0.3s ease;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding-right: 8px;
}

.bar-fill.average {
  background: #68d391;
}

.bar-value {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 0.85rem;
  font-weight: 600;
  color: #2d3748;
  z-index: 1;
}

.bar-scale {
  display: flex;
  justify-content: space-between;
  font-size: 0.75rem;
  color: #718096;
  margin-top: 5px;
}

.health-factors-section {
  margin: 30px 0;
}

.section-title {
  font-size: 1.1rem;
  font-weight: bold;
  color: #2d3748;
  margin-bottom: 15px;
  text-align: center;
}

.health-factors-table {
  margin-bottom: 20px;
}

.health-factors-table .col-factor {
  width: 20%;
}

.health-factors-table .col-current {
  width: 30%;
}

.health-factors-table .col-target {
  width: 30%;
}

.health-factors-table .col-status {
  width: 20%;
}

.factor-cell {
  font-weight: 600;
  color: #2d3748;
}

.current-cell,
.target-cell {
  color: #4a5568;
}

.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 0.85rem;
  font-weight: 600;
}

.status-badge.danger {
  background: #fed7d7;
  color: #c53030;
}

.status-badge.caution {
  background: #feebc8;
  color: #c05621;
}

.status-badge.safe {
  background: #c6f6d5;
  color: #22543d;
}

.health-factors-note {
  margin-top: 20px;
  padding: 15px;
  background: #f7fafc;
  border: 1px solid #48bb78;
  font-size: 0.9rem;
  line-height: 1.6;
  color: #4a5568;
}

.health-factors-note p {
  margin-bottom: 10px;
}

.health-factors-note p:last-child {
  margin-bottom: 0;
}

.improvement-section {
  margin: 30px 0;
  padding: 20px;
  border: 1px solid #48bb78;
  background: #f0fff4;
}

.improvement-content {
  margin-top: 20px;
}

.improvement-item {
  margin-bottom: 20px;
  padding: 15px;
  background: white;
  border: 1px solid #48bb78;
}

.improvement-label {
  font-size: 0.95rem;
  color: #4a5568;
  margin-bottom: 8px;
}

.improvement-value {
  font-size: 1.2rem;
  font-weight: bold;
  color: #22543d;
  text-align: center;
  margin-bottom: 5px;
}

.improvement-detail {
  font-size: 0.9rem;
  color: #718096;
  text-align: center;
}

.cardiovascular-footer {
  margin-top: 40px;
  padding: 20px;
  border: 1px solid #48bb78;
  background: #f7fafc;
  text-align: center;
}

.cardiovascular-footer p {
  margin-bottom: 15px;
  font-size: 0.95rem;
  color: #2d3748;
}

.footer-doctor-info {
  margin: 20px 0;
  padding: 15px;
  background: white;
  border: 1px solid #48bb78;
}

.footer-info-row {
  display: flex;
  justify-content: space-around;
  gap: 20px;
  flex-wrap: wrap;
  font-size: 0.9rem;
  color: #4a5568;
}

.footer-date {
  margin-top: 15px;
  font-size: 0.95rem;
  color: #2d3748;
  font-weight: 500;
}

.pdf-header {
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 2px solid #48bb78;
}

.pdf-title {
  text-align: center;
  font-size: 1.5rem;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 16px;
}

.pdf-header-info {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
}

.header-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.header-label {
  font-size: 0.85rem;
  color: #718096;
  font-weight: 600;
}

.header-value {
  font-size: 1rem;
  color: #2d3748;
  font-weight: 600;
}

.table-section {
  margin-bottom: 24px;
}

.section-title {
  font-size: 1.1rem;
  font-weight: 700;
  color: #2d3748;
  margin-bottom: 12px;
  padding: 8px 12px;
  background: #f7fafc;
  border-left: 4px solid #48bb78;
  border-radius: 4px;
}

.health-check-table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 16px;
  font-size: 0.9rem;
  background: white;
  border: 2px solid #48bb78;
  font-family: 'Malgun Gothic', '맑은 고딕', sans-serif;
}

.health-check-table thead {
  background: #f0f0f0;
}

.health-check-table th {
  padding: 10px 6px;
  text-align: center;
  font-weight: 700;
  color: #000;
  border: 1px solid #48bb78;
  font-size: 0.85rem;
  background: #f0f0f0;
}

.health-check-table td {
  padding: 8px 6px;
  text-align: center;
  border: 1px solid #48bb78;
  color: #000;
  font-size: 0.85rem;
  vertical-align: middle;
}

.health-check-table .category-cell {
  background: #f0f0f0;
  font-weight: 600;
  text-align: center;
  vertical-align: middle;
  color: #000;
}

.health-check-table .item-cell {
  text-align: left;
  padding-left: 8px;
  color: #000;
}

.health-check-table .result-cell {
  text-align: center;
}

.health-check-table .judgment-cell {
  text-align: center;
}

.health-check-table .unit-cell {
  text-align: center;
  font-size: 0.85rem;
  color: #718096;
}

.health-check-table .reference-cell {
  text-align: center;
  font-size: 0.8rem;
  color: #000;
}

/* 값이 없는 항목 스타일 */
.health-check-table .reference-cell.no-value,
.health-check-table .result-cell.no-value {
  background-color: #fef2f2;
  color: #991b1b;
  font-style: italic;
}

.health-check-table .missing-value {
  color: #dc2626;
  font-weight: 500;
  font-style: italic;
}

/* 체크박스 스타일 */
.health-check-table .checkbox-style {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
  text-align: left;
}

.health-check-table .judgment-cell .checkbox-style {
  justify-content: flex-start;
}

.health-check-table .checkbox {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 1.5px solid #48bb78;
  text-align: center;
  line-height: 14px;
  font-size: 14px;
  color: #000;
  flex-shrink: 0;
  background: white;
}

.health-check-table .checkbox.checked {
  background-color: #4a5568;
  color: white;
}

.health-check-table .checkbox.checked::before {
  content: "✓";
}

/* BMI 박스 스타일 */
.bmi-boxes {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 4px;
  align-items: flex-start;
  margin-top: 6px;
  margin-bottom: 4px;
  justify-items: start;
}

.bmi-box-item {
  display: flex;
  align-items: center;
  gap: 2px;
}

.bmi-boxes .ref-box {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 1.5px solid #48bb78;
  margin-right: 0px;
  vertical-align: middle;
}

.bmi-boxes .ref-box.checked {
  background: #000;
}

.ref-box {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 1.5px solid #48bb78;
  flex-shrink: 0;
}

.ref-box.checked {
  background: #000;
}

/* 혈액검사 판정 박스 스타일 (BMI 박스와 동일) */
.bmi-box-container {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  align-items: center;
}

.bmi-box-item {
  display: flex;
  align-items: center;
  gap: 2px;
}

.bmi-box {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 1.5px solid #48bb78;
  vertical-align: middle;
  flex-shrink: 0;
}

.bmi-box.checked {
  background: #000;
}

.bmi-value {
  font-weight: 700;
}

.bmi-result-line {
  text-align: center;
  margin-bottom: 6px;
}

.bmi-box-item-vertical {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
}

.bmi-box-with-label {
  display: flex;
  align-items: center;
  gap: 2px;
}

.bmi-range-text {
  font-size: 0.75rem;
  color: #000;
  text-align: left;
}

/* 허리둘레 박스 (PDF 형식 맞춤) */
.waist-result-line {
  text-align: center;
  margin-bottom: 6px;
}

.waist-value {
  font-weight: 700;
}

.waist-boxes {
  display: flex;
  align-items: center;
  gap: 8px;
  justify-content: flex-start;
}

.waist-boxes .ref-box {
  display: inline-block;
  width: 16px;
  height: 16px;
  border: 1.5px solid #48bb78;
  flex-shrink: 0;
}

.waist-boxes .ref-box.checked {
  background: #000;
}

.vision-result-line {
  text-align: center;
  margin-bottom: 6px;
}

.vision-boxes {
  display: flex;
  align-items: center;
  gap: 8px;
  justify-content: flex-start;
}

.hearing-result-line {
  text-align: center;
  margin-bottom: 6px;
}

.hearing-boxes {
  display: flex;
  align-items: center;
  gap: 8px;
  justify-content: flex-start;
}

.bp-result-line {
  text-align: center;
  margin-bottom: 6px;
}

.bp-boxes {
  display: flex;
  align-items: center;
  gap: 8px;
  justify-content: flex-start;
}

.urine-result-line {
  text-align: center;
  margin-bottom: 6px;
}

.urine-boxes {
  display: flex;
  align-items: center;
  gap: 8px;
  justify-content: flex-start;
}

/* 계측검사 테이블 (3열: 목표질환, 검사항목, 결과(참고치)) */
.measurement-table th.col-category { width: 20%; }
.measurement-table th.col-item { width: 30%; }
.measurement-table th.col-reference { width: 50%; }

/* 혈액검사 테이블 (5열: 목표질환, 검사항목, 검사결과, 기준치, 결과(판정)) */
.blood-test-table th.col-category { width: 18%; }
.blood-test-table th.col-item { width: 22%; }
.blood-test-table th.col-result { width: 18%; }
.blood-test-table th.col-reference { width: 20%; }
.blood-test-table th.col-judgment { width: 22%; }

/* 요검사 테이블 (2열: 목표질환, 결과(참고치)) */
.urine-test-table th.col-category { width: 30%; }
.urine-test-table th.col-result { width: 70%; }

/* 영상검사 테이블 (2열: 목표질환, 결과(참고치)) */
.imaging-test-table th.col-category { width: 30%; }
.imaging-test-table th.col-result { width: 70%; }

/* 진찰 및 과거병력 테이블 (4열) */
.history-table th.col-category { width: 25%; }
.history-table th.col-result { width: 25%; }

/* 생활습관 테이블 (3열: 목표질환, 실시대상자 여부, 결과) */
.lifestyle-table th.col-category { width: 15%; }
.lifestyle-table th.col-item { width: 20%; }
.lifestyle-table th.col-result { width: 65%; }

/* 판정 결과 스타일 */
.result-normal {
  color: #38a169;
  font-weight: 600;
}

.result-warning {
  color: #d69e2e;
  font-weight: 600;
}

.result-danger {
  color: #e53e3e;
  font-weight: 600;
}

.table-notice {
  font-size: 0.8rem;
  color: #718096;
  text-align: center;
  margin-top: 16px;
  padding: 8px;
  background: #f7fafc;
  border-radius: 4px;
}

/* 반응형 */
@media (max-width: 768px) {
  .health-check-pdf-format {
    padding: 12px;
  }

  .pdf-header-info {
    flex-direction: column;
    gap: 12px;
  }

  .health-check-table {
    font-size: 0.8rem;
  }

  .health-check-table th,
  .health-check-table td {
    padding: 6px 4px;
  }

  .section-title {
    font-size: 1rem;
  }
}
</style>
