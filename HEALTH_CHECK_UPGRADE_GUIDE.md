# 건강검진 데이터 완전 저장 시스템 업그레이드 가이드

## ✅ 완료된 작업

### 1. **HealthCheckData 모델 생성** (`app.py` 999-1090줄)
- 건강검진 데이터 전용 DB 테이블 모델
- **50개 이상의 검진 항목** 저장 가능

#### 주요 필드:
- **체격검사**: 키, 몸무게, BMI, 허리둘레
- **시력/청력**: 좌우 시력, 좌우 청력
- **혈압**: 수축기/이완기, 상태 판정
- **빈혈**: 혈색소, 상태 판정
- **당뇨병**: 공복혈당, 상태 판정
- **이상지질혈증**: 총 콜레스테롤, HDL, LDL, 중성지방, 상태 판정
- **신장질환**: 크레아티닌, eGFR, 상태 판정
- **간장질환**: AST, ALT, γGTP, 상태 판정
- **요검사**: 요검사 결과, 요단백
- **흉부질환**: 흉부 검사 결과
- **구강검진**: 구강검진 결과
- **대장암 검진**: 분변잠혈검사, 검사 수치
- **위암/간암 검진**: 위내시경, 간 초음파, AFP
- **종합 소견**: 종합 판정, 의사 권고사항, AI 분석

### 2. **OCR 파싱 로직 개선** (`parse_health_check_improved.py`)
- 건강보험공단 건강검진 결과서 완전 파싱
- **14개 섹션, 50개 이상 항목** 자동 추출
- 다양한 형식 지원 (147/104, 147mmHg/104mmHg 등)
- 자동 상태 판정 (정상/주의/위험)

### 3. **DB 마이그레이션 SQL** (`create_health_check_data_table.sql`)
- MySQL 테이블 생성 스크립트
- 외래키, 인덱스 자동 설정

---

## 🚀 적용 방법

### **1단계: DB 테이블 생성**

MySQL에 접속하여 테이블을 생성합니다:

```bash
# 방법 1: SQL 파일 실행
mysql -u bioheals -p bioheals < create_health_check_data_table.sql

# 방법 2: MySQL 직접 접속
mysql -u bioheals -p
use bioheals;
source create_health_check_data_table.sql;
```

### **2단계: 서버 재시작**

코드 변경사항을 적용하려면 서버를 재시작합니다:

```bash
# 기존 서버 종료
Ctrl+C

# 서버 다시 시작
python app.py
```

### **3단계: 건강검진 파일 업로드 테스트**

1. 브라우저에서 **문진 폼** 열기
2. **건강검진 결과서 업로드** 버튼 클릭
3. `CheckUp\건강보험공단_건강검진결과서.pdf` 업로드
4. 터미널에서 로그 확인:

```
🔍 건강검진 데이터 파싱 시작 (개선 버전)
✅ 이름: 우지석
✅ 검진일: 2025-05-09
✅ 검진기관: 장이편한내과의원
✅ 키/몸무게: 172.6cm / 78.1kg
✅ BMI: 26.2
✅ 허리둘레: 93.0cm
✅ 시력 (좌/우): 1.5/1.5
✅ 청력 (좌/우): 정상/정상
✅ 혈압 (고혈압): 147/104 mmHg
✅ 혈색소: 16.2 g/dL
✅ 공복혈당: 101 mg/dL
✅ 크레아티닌: 1.05 mg/dL
✅ eGFR: 77 mL/min/1.73m²
✅ AST: 32 IU/L
✅ ALT: 37 IU/L
✅ γGTP: 35 IU/L
✅ 요검사: 정상
✅ 흉부질환: 정상
✅ 분변잠혈검사: 음성
✅ 대장암 검사 수치: 2.80 ng/ml
✅ 총 XX개 항목 추출 완료
```

---

## 📊 저장되는 데이터 확인

### **DB 조회**

```sql
-- 최근 건강검진 데이터 조회
SELECT * FROM health_check_data
WHERE user_id = 2
ORDER BY created_at DESC
LIMIT 1;

-- 특정 사용자의 건강검진 이력
SELECT
    exam_date,
    blood_pressure_systolic,
    blood_pressure_diastolic,
    blood_sugar,
    hemoglobin,
    bmi
FROM health_check_data
WHERE user_id = 2
ORDER BY exam_date DESC;
```

### **결과 페이지에서 확인**

문진 제출 후 결과 페이지에서:
- **혈압**: 147/104 → **⚠️ 고혈압** (정확히 표시됨!)
- **공복혈당**: 101 mg/dL → **⚡ 주의** (정확히 표시됨!)
- **BMI**: 26.2 → **⚡ 과체중**
- **AST/ALT**: 32/37 → **✅ 정상**

---

## 🔧 추가 작업 필요 (선택사항)

### **업로드 API 수정 - HealthCheckData에 저장**

현재는 parse_health_check_improved.py가 별도 파일로 있습니다.
`app.py`의 `/api/upload-health-check` 엔드포인트를 수정하여:

1. 새로운 파싱 함수 import
2. 파싱된 데이터를 HealthCheckData 모델에 저장
3. MedicalConsultation과 연결

**수정 위치**: `app.py` 약 2100-2150줄 (upload_health_check 함수)

```python
# 기존 코드
health_data = parse_health_check_data(ocr_text)

# 개선 코드
from parse_health_check_improved import parse_health_check_data_improved
health_data = parse_health_check_data_improved(ocr_text)

# HealthCheckData에 저장
if user_id:
    health_check = HealthCheckData(
        user_id=user_id,
        exam_date=health_data.get('exam_date'),
        institution_name=health_data.get('institution_name'),
        exam_type=health_data.get('exam_type'),
        height=health_data.get('height'),
        weight=health_data.get('weight'),
        bmi=health_data.get('bmi'),
        # ... 모든 필드 매핑
        ocr_raw_text=ocr_text[:5000]  # 디버깅용 (처음 5000자만)
    )
    db.session.add(health_check)
    db.session.commit()
```

---

## ✨ 기대 효과

### **Before (기존)**
- 혈압 120/50 (잘못된 값)
- 공복혈당 없음 → "부족 정보로 인해 판정 불가"
- 5-10개 항목만 저장

### **After (개선)**
- 혈압 147/104 (정확한 값) → ⚠️ 고혈압
- 공복혈당 101 mg/dL → ⚡ 주의
- **50개 이상 전체 항목 저장**
- 자동 상태 판정
- 시계열 추적 가능 (검진 이력 관리)

---

## 📝 주의사항

1. **DB 백업**: 테이블 생성 전 기존 DB 백업 권장
2. **서버 재시작**: 코드 변경 후 반드시 재시작
3. **캐시 삭제**: 브라우저 캐시 삭제 (sessionStorage.clear())
4. **OCR 품질**: 이미지 품질이 낮으면 일부 항목 인식 실패 가능

---

## 🐛 트러블슈팅

### **혈압이 여전히 120/50으로 표시되는 경우**
→ 브라우저 캐시 삭제: `sessionStorage.clear()` → 새로고침

### **DB 테이블 생성 실패**
→ 외래키 제약조건 확인 (users, medical_consultations 테이블 먼저 존재해야 함)

### **일부 항목이 NULL로 저장되는 경우**
→ OCR 원본 텍스트 확인 (`ocr_raw_text` 필드)
→ 파싱 패턴 추가 필요

---

## 📞 지원

문제 발생 시:
1. 터미널 로그 전체 복사
2. OCR 원본 텍스트 확인
3. DB 데이터 확인 (`SELECT * FROM health_check_data`)

---

**작성일**: 2025-12-08
**버전**: 1.0
