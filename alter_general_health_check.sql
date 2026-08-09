-- general_health_check 테이블에 JSON 컬럼 추가

-- 1. lab_details JSON 컬럼 추가 (검사 항목별 상세 정보)
ALTER TABLE general_health_check
ADD COLUMN lab_details JSON DEFAULT NULL COMMENT '검사 항목별 상세 정보(값, 범위, 단위, 상태)';

-- 2. 주민번호 컬럼 추가 (사용자 매핑용)
ALTER TABLE general_health_check
ADD COLUMN resident_number VARCHAR(14) DEFAULT NULL COMMENT '주민번호 (마스킹: 670301-1******)';

-- 3. 인덱스 추가
ALTER TABLE general_health_check
ADD INDEX idx_resident_number (resident_number);
