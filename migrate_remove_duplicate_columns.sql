-- ==========================================
-- medical_consultations 테이블 중복 컬럼 제거 마이그레이션
-- 작성일: 2025-12-01
-- 목적: users 테이블과 중복되는 컬럼을 제거하고 user_id 외래키 사용
-- ==========================================

-- STEP 1: user_id 컬럼 추가 (NULL 허용)
ALTER TABLE medical_consultations
ADD COLUMN user_id INT DEFAULT NULL;

-- STEP 2: 기존 데이터에 user_id 매핑
-- name, birthdate, phone으로 users 테이블과 매칭하여 user_id 설정
UPDATE medical_consultations mc
INNER JOIN users u ON
    mc.name = u.name AND
    mc.birthdate = u.birthdate AND
    mc.phone = u.phone
SET mc.user_id = u.id;

-- STEP 3: 매핑되지 않은 레코드 확인 (선택사항 - 확인용)
SELECT id, name, birthdate, phone
FROM medical_consultations
WHERE user_id IS NULL;

-- STEP 4: NULL인 레코드 처리 방법 선택
-- 옵션 A: NULL인 레코드 삭제 (매칭되지 않는 비회원 문진 데이터)
-- DELETE FROM medical_consultations WHERE user_id IS NULL;

-- 옵션 B: NULL 유지 (비회원 문진 허용)
-- (아무 작업도 하지 않음)

-- STEP 5: user_id를 NOT NULL로 변경 (옵션 A를 선택한 경우만)
-- 비회원 문진을 허용하지 않으려면 아래 주석 해제
-- ALTER TABLE medical_consultations
-- MODIFY COLUMN user_id INT NOT NULL;

-- STEP 6: 외래키 제약조건 추가
ALTER TABLE medical_consultations
ADD CONSTRAINT fk_medical_consultations_user
FOREIGN KEY (user_id) REFERENCES users(id)
ON DELETE CASCADE;  -- 사용자 삭제 시 해당 문진 기록도 삭제

-- STEP 7: 기존 인덱스 삭제
DROP INDEX idx_patient_info ON medical_consultations;

-- STEP 8: 새로운 인덱스 추가
CREATE INDEX idx_user_consultations ON medical_consultations(user_id, created_at);

-- STEP 9: 중복 컬럼 삭제
ALTER TABLE medical_consultations
DROP COLUMN name,
DROP COLUMN birthdate,
DROP COLUMN gender,
DROP COLUMN phone,
DROP COLUMN address,
DROP COLUMN address_detail;

-- ==========================================
-- 마이그레이션 완료!
-- ==========================================
-- 실행 후 확인:
-- SELECT * FROM medical_consultations LIMIT 5;
-- SELECT COUNT(*) FROM medical_consultations;
-- SHOW CREATE TABLE medical_consultations;
