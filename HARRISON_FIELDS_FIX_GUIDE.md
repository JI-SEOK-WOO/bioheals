# Harrison 필드 저장 문제 해결 가이드

## 🎯 문제: medical_consultations.onset_type 등 컬럼에 NULL 저장됨

---

## ✅ 해결 단계

### 1단계: DB 컬럼 확인 및 추가

```bash
# MySQL 접속
mysql -u root -p bioheals
```

```sql
-- 컬럼 존재 확인
DESCRIBE medical_consultations;

-- Harrison 필드가 없으면 아래 SQL 실행:
ALTER TABLE medical_consultations ADD COLUMN onset_type VARCHAR(20);
ALTER TABLE medical_consultations ADD COLUMN aggravating_factors TEXT;
ALTER TABLE medical_consultations ADD COLUMN relieving_factors TEXT;
ALTER TABLE medical_consultations ADD COLUMN pain_intensity VARCHAR(10);
ALTER TABLE medical_consultations ADD COLUMN pain_nature TEXT;
ALTER TABLE medical_consultations ADD COLUMN smoking VARCHAR(20);
ALTER TABLE medical_consultations ADD COLUMN smoking_amount VARCHAR(20);
ALTER TABLE medical_consultations ADD COLUMN alcohol VARCHAR(20);
ALTER TABLE medical_consultations ADD COLUMN alcohol_amount VARCHAR(20);
ALTER TABLE medical_consultations ADD COLUMN sleep_hours VARCHAR(20);
ALTER TABLE medical_consultations ADD COLUMN stress_level VARCHAR(20);
ALTER TABLE medical_consultations ADD COLUMN family_history TEXT;
ALTER TABLE medical_consultations ADD COLUMN recent_travel TEXT;
ALTER TABLE medical_consultations ADD COLUMN trauma TEXT;
ALTER TABLE medical_consultations ADD COLUMN chronic_diseases TEXT;
ALTER TABLE medical_consultations ADD COLUMN heart_disease BOOLEAN DEFAULT FALSE;
ALTER TABLE medical_consultations ADD COLUMN respiratory_disease BOOLEAN DEFAULT FALSE;
ALTER TABLE medical_consultations ADD COLUMN cancer_history TEXT;
ALTER TABLE medical_consultations ADD COLUMN surgery_history TEXT;
ALTER TABLE medical_consultations ADD COLUMN current_medications TEXT;
ALTER TABLE medical_consultations ADD COLUMN anticoagulant BOOLEAN DEFAULT FALSE;
ALTER TABLE medical_consultations ADD COLUMN steroid BOOLEAN DEFAULT FALSE;
ALTER TABLE medical_consultations ADD COLUMN allergies TEXT;

-- 다시 확인
DESCRIBE medical_consultations;
```

---

### 2단계: Flask 서버 재시작

```bash
# 현재 서버 중지 (Ctrl+C)
# 서버 재시작
python app.py
```

---

### 3단계: 브라우저 강력 새로고침

- **Windows:** `Ctrl + Shift + R`
- **Mac:** `Cmd + Shift + R`
- 또는 **시크릿 모드**로 접속

---

### 4단계: 테스트

1. **로그인**
   - 우지석 계정으로 로그인

2. **문진 작성**
   ```
   증상 시작 방식: 서서히
   악화 요인: 어머니로부터 감염
   완화 요인: 비리어드 약 복용
   통증 강도: 1
   통증 성질: 압박감
   흡연: 과거흡연
   음주: 가끔
   수면 시간: 6-8시간
   스트레스 수준: 보통
   가족력: 모 - 간경화, 당뇨
   외상: 앞이 2개 교체
   ```

3. **제출 후 브라우저 콘솔 확인 (F12)**
   ```
   ✅ JWT 토큰 포함해서 전송: eyJhbGci...
   
   🔍 전송할 Harrison 필드 확인:
     onset_type: 서서히
     aggravating_factors: 어머니로부터 감염
     ...
   ```

4. **서버 콘솔 확인**
   ```
   ✅ 인증된 사용자 ID: 1
   
   🔍 Harrison 필드 수신 확인:
     onset_type: '서서히'
     aggravating_factors: '어머니로부터 감염'
     ...
   
   🔍 저장될 consultation 객체 Harrison 필드:
     onset_type: '서서히'
     ...
   
   ✅ 문진 데이터 MySQL 저장 완료 - ID: xxx
   
   🔍 저장 후 DB에서 조회한 Harrison 필드:
     onset_type: '서서히'
     aggravating_factors: '어머니로부터 감염'
     ...
   ```

5. **MySQL에서 직접 확인**
   ```sql
   SELECT 
       id, user_id,
       onset_type,
       aggravating_factors,
       relieving_factors,
       pain_intensity,
       pain_nature,
       smoking,
       alcohol,
       created_at
   FROM medical_consultations
   ORDER BY id DESC
   LIMIT 1;
   ```

---

## 🔍 문제 해결 체크리스트

### ❌ 브라우저 콘솔에 "⚠️ 토큰 없음"
- 해결: 로그아웃 → 로그인 다시 → 강력 새로고침

### ❌ 서버 로그에 "비회원 문진"
- 해결: 브라우저 캐시 완전 삭제 또는 시크릿 모드 사용

### ❌ 서버 로그 "수신 확인"에서 빈 문자열('')
- 해결: 모든 Harrison 필드에 값 입력했는지 확인

### ❌ "저장될 객체"에서 None
- 해결: get_value() 함수 문제 → app.py 수정 완료됨

### ❌ "DB 조회"에서 None
- 해결: 테이블에 컬럼이 없음 → 1단계 SQL 실행

---

## 📊 성공 기준

```
✅ 브라우저 콘솔: JWT 토큰 포함 전송
✅ 서버 로그: "인증된 사용자 ID: 1"
✅ 서버 로그: 수신 확인에서 모든 값 출력
✅ 서버 로그: 저장될 객체에서 모든 값 출력
✅ 서버 로그: DB 조회에서 모든 값 출력
✅ MySQL: SELECT 결과에서 모든 값 확인
```

---

## 🚀 빠른 실행

```bash
# 1. DB 마이그레이션
mysql -u root -p bioheals < add_harrison_columns.sql

# 2. 서버 재시작
# Ctrl+C → python app.py

# 3. 브라우저 새로고침 (Ctrl+Shift+R)

# 4. 테스트 후 DB 확인
mysql -u root -p bioheals -e "SELECT id, onset_type, aggravating_factors FROM medical_consultations ORDER BY id DESC LIMIT 1;"
```
