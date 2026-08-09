# medical_consultations 테이블 컬럼 매핑

## 📋 기본 증상 정보
| 컬럼명 | 설명 | 타입 |
|--------|------|------|
| main_symptom | 주요 증상 | TEXT |
| body_area | 대략적인 부위 | VARCHAR(50) |
| body_part | 구체적인 부위 | VARCHAR(50) |
| started_when | 증상 시작 시기 | TEXT |
| progression | 증상 경과 | TEXT |
| additional_symptoms | 동반 증상 | TEXT |
| history | 과거 병력/복용약 | TEXT |
| exposure | 감염 노출/여행 | TEXT |
| etc | 기타 | TEXT |

## 🩺 Harrison 기반 - 증상 기술
| 컬럼명 | 설명 | 타입 | 프론트엔드 필드명 |
|--------|------|------|------------------|
| **onset_type** | **증상 시작 방식** (갑자기/서서히) | VARCHAR(20) | onset_type |
| **aggravating_factors** | **악화 요인** | TEXT | aggravating_factors |
| **relieving_factors** | **완화 요인** | TEXT | relieving_factors |
| **pain_intensity** | **통증 강도** (1-10) | VARCHAR(10) | pain_intensity |
| **pain_nature** | **통증 성질** (찌르는 듯한, 쑤시는 등) | TEXT | pain_nature |

## 💊 Harrison 기반 - 과거력
| 컬럼명 | 설명 | 타입 |
|--------|------|------|
| chronic_diseases | 만성질환 (JSON 배열) | TEXT |
| heart_disease | 심장질환 유무 | BOOLEAN |
| respiratory_disease | 호흡기질환 유무 | BOOLEAN |
| cancer_history | 암 병력 | TEXT |
| surgery_history | 수술 이력 | TEXT |

## 💉 Harrison 기반 - 약물/알레르기
| 컬럼명 | 설명 | 타입 |
|--------|------|------|
| current_medications | 현재 복용 중인 약물 | TEXT |
| anticoagulant | 항응고제 복용 여부 | BOOLEAN |
| steroid | 스테로이드 복용 여부 | BOOLEAN |
| allergies | 알레르기 | TEXT |

## 🏃 Harrison 기반 - 생활습관
| 컬럼명 | 설명 | 타입 |
|--------|------|------|
| smoking | 흡연 (비흡연/과거흡연/현재흡연) | VARCHAR(20) |
| smoking_amount | 흡연량 | VARCHAR(20) |
| alcohol | 음주 | VARCHAR(20) |
| alcohol_amount | 음주량 | VARCHAR(20) |
| sleep_hours | 수면 시간 | VARCHAR(20) |
| stress_level | 스트레스 수준 (낮음/보통/높음) | VARCHAR(20) |

## ⚠️ Harrison 기반 - 위험요소
| 컬럼명 | 설명 | 타입 |
|--------|------|------|
| family_history | 가족력 | TEXT |
| recent_travel | 최근 여행 | TEXT |
| trauma | 외상/사고 이력 | TEXT |

## 📊 기타
| 컬럼명 | 설명 | 타입 |
|--------|------|------|
| ai_response | AI 응답 결과 | TEXT |
| cancer_type | 암 종류 | VARCHAR(50) |
| created_at | 생성 시각 | TIMESTAMP |

---

## ✅ 문제점 및 해결

### 🔴 문제: Harrison 필드가 medical_consultations 테이블에 저장되지 않음

**원인:**
프론트엔드 FormPage.vue의 `submitForm` 함수에서 Harrison 필드들이 다른 필드에 병합되어 전송되고 있었습니다:

```javascript
// ❌ 문제가 있던 코드
const formattedData = {
  ...form.value,
  // onset_type이 started_when에 병합됨
  started_when: `${form.value.started_when} (${form.value.onset_type})`,
  
  // aggravating_factors, relieving_factors, pain_intensity, pain_nature가 
  // progression에 병합됨
  progression: [
    form.value.progression,
    form.value.aggravating_factors ? `악화요인: ${form.value.aggravating_factors}` : '',
    // ...
  ].filter(Boolean).join(', ')
}
```

**결과:**
- `onset_type`, `aggravating_factors`, `relieving_factors`, `pain_intensity`, `pain_nature` 등의 개별 필드가 DB에 NULL로 저장됨
- 통합된 문자열만 `started_when`, `progression` 등에 저장되어 개별 필드 조회 불가

### ✅ 해결: 개별 필드 유지 + 통합 정보 병행 전송

**수정된 코드 (FormPage.vue lines 1268-1291):**
```javascript
const formattedData = {
  ...form.value,
  
  // ✅ Harrison 기반 필드들을 개별적으로 유지 (DB 저장용)
  onset_type: form.value.onset_type,
  aggravating_factors: form.value.aggravating_factors,
  relieving_factors: form.value.relieving_factors,
  pain_intensity: form.value.pain_intensity,
  pain_nature: form.value.pain_nature,
  chronic_diseases: form.value.chronic_diseases,
  heart_disease: form.value.heart_disease,
  // ... 모든 Harrison 필드 개별 전송
  
  // ✅ AI 프롬프트용 통합 정보도 함께 전송
  started_when: form.value.started_when + (form.value.onset_type ? ` (${form.value.onset_type})` : ''),
  progression: [
    form.value.progression,
    form.value.aggravating_factors ? `악화요인: ${form.value.aggravating_factors}` : '',
    // ...
  ].filter(Boolean).join(', ')
}
```

**효과:**
1. **개별 필드 저장**: `onset_type`, `aggravating_factors` 등이 각각의 컬럼에 저장됨
2. **AI 프롬프트 최적화**: 통합된 정보는 AI 진단 프롬프트에 활용
3. **데이터 조회 용이**: 최근 문진 불러오기 시 개별 필드로 정확하게 복원 가능

---

## 📊 데이터 흐름

```
문진 입력
  ↓
FormPage.vue (form 객체)
  ├─ 개별 Harrison 필드 (onset_type, aggravating_factors, etc.)
  └─ 기본 증상 정보
  ↓
submitForm()
  ├─ 개별 필드 유지 → DB 저장용
  └─ 통합 정보 생성 → AI 프롬프트용
  ↓
Backend /chat 엔드포인트
  ├─ AI 프롬프트 생성 (통합 정보 활용)
  └─ MedicalConsultation 저장 (개별 필드 저장)
  ↓
medical_consultations 테이블
  ├─ onset_type: "갑자기"
  ├─ aggravating_factors: "움직일 때"
  ├─ relieving_factors: "휴식 시"
  ├─ pain_intensity: "8"
  └─ pain_nature: "찌르는 듯한 통증"
  ↓
최근 문진 불러오기 (/api/recent-consultation)
  ↓
개별 필드로 정확하게 복원
```

---

## 🎯 결론

이제 **증상 시작 방식(onset_type), 악화 요인(aggravating_factors), 완화 요인(relieving_factors), 통증 강도(pain_intensity), 통증 성질(pain_nature)** 등 모든 Harrison 기반 필드가 `medical_consultations` 테이블의 해당 컬럼에 정확하게 저장됩니다.

**배포 파일:**
- `index-D2-MVYMC.js` (412KB)
- `index-PKi9l9o5.css` (77KB)
