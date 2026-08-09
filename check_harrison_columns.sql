-- medical_consultations 테이블의 Harrison 필드 컬럼 존재 확인

-- 1. 테이블 구조 확인
DESCRIBE medical_consultations;

-- 2. Harrison 필드만 확인
SELECT 
    COLUMN_NAME,
    DATA_TYPE,
    IS_NULLABLE,
    COLUMN_DEFAULT
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_NAME = 'medical_consultations'
  AND COLUMN_NAME IN (
    'onset_type',
    'aggravating_factors',
    'relieving_factors',
    'pain_intensity',
    'pain_nature',
    'smoking',
    'alcohol',
    'sleep_hours',
    'stress_level',
    'family_history',
    'recent_travel',
    'trauma'
  )
ORDER BY COLUMN_NAME;

-- 3. 최근 레코드 확인 (Harrison 필드 포함)
SELECT 
    id,
    user_id,
    onset_type,
    aggravating_factors,
    relieving_factors,
    pain_intensity,
    pain_nature,
    smoking,
    alcohol,
    sleep_hours,
    stress_level,
    family_history,
    recent_travel,
    trauma,
    created_at
FROM medical_consultations
ORDER BY id DESC
LIMIT 5;
