-- Harrison 기반 필드 추가 (컬럼이 없으면 추가)
USE bioheals;

-- 증상 기술 필드
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS onset_type VARCHAR(20) COMMENT '증상 시작 방식';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS aggravating_factors TEXT COMMENT '악화 요인';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS relieving_factors TEXT COMMENT '완화 요인';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS pain_intensity VARCHAR(10) COMMENT '통증 강도';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS pain_nature TEXT COMMENT '통증 성질';

-- 과거력
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS chronic_diseases TEXT COMMENT '만성질환';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS heart_disease BOOLEAN DEFAULT FALSE COMMENT '심장질환';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS respiratory_disease BOOLEAN DEFAULT FALSE COMMENT '호흡기질환';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS cancer_history TEXT COMMENT '암 병력';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS surgery_history TEXT COMMENT '수술 이력';

-- 약물/알레르기
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS current_medications TEXT COMMENT '현재 복용약';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS anticoagulant BOOLEAN DEFAULT FALSE COMMENT '항응고제';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS steroid BOOLEAN DEFAULT FALSE COMMENT '스테로이드';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS allergies TEXT COMMENT '알레르기';

-- 생활습관
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS smoking VARCHAR(20) COMMENT '흡연';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS smoking_amount VARCHAR(20) COMMENT '흡연량';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS alcohol VARCHAR(20) COMMENT '음주';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS alcohol_amount VARCHAR(20) COMMENT '음주량';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS sleep_hours VARCHAR(20) COMMENT '수면시간';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS stress_level VARCHAR(20) COMMENT '스트레스';

-- 위험요소
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS family_history TEXT COMMENT '가족력';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS recent_travel TEXT COMMENT '최근여행';
ALTER TABLE medical_consultations ADD COLUMN IF NOT EXISTS trauma TEXT COMMENT '외상';

-- 테이블 구조 확인
DESCRIBE medical_consultations;
