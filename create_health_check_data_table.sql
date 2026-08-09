-- 건강검진 데이터 테이블 생성
-- 실행: mysql -u bioheals -p bioheals < create_health_check_data_table.sql

-- 먼저 기존 테이블이 있으면 삭제 (주의: 데이터 손실)
DROP TABLE IF EXISTS health_check_data;

CREATE TABLE health_check_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    consultation_id BIGINT NULL,  -- 문진과 연결 (선택)

    -- 기본 정보
    exam_date DATE NULL COMMENT '검진일',
    institution_name VARCHAR(100) COMMENT '검진기관명',
    exam_type VARCHAR(50) COMMENT '검진 종류',

    -- 체격검사
    height FLOAT COMMENT '키 (cm)',
    weight FLOAT COMMENT '몸무게 (kg)',
    bmi FLOAT COMMENT '체질량지수',
    waist_circumference FLOAT COMMENT '허리둘레 (cm)',

    -- 시력/청력
    vision_left VARCHAR(10) COMMENT '좌안 시력',
    vision_right VARCHAR(10) COMMENT '우안 시력',
    hearing_left VARCHAR(20) COMMENT '좌측 청력',
    hearing_right VARCHAR(20) COMMENT '우측 청력',

    -- 혈압
    blood_pressure_systolic INT COMMENT '수축기 혈압',
    blood_pressure_diastolic INT COMMENT '이완기 혈압',
    blood_pressure_status VARCHAR(20) COMMENT '혈압 상태',

    -- 빈혈
    hemoglobin FLOAT COMMENT '혈색소 (g/dL)',
    hemoglobin_status VARCHAR(20) COMMENT '빈혈 상태',

    -- 당뇨병
    blood_sugar INT COMMENT '공복혈당 (mg/dL)',
    blood_sugar_status VARCHAR(20) COMMENT '혈당 상태',

    -- 이상지질혈증
    total_cholesterol INT COMMENT '총 콜레스테롤 (mg/dL)',
    hdl_cholesterol INT COMMENT 'HDL 콜레스테롤 (mg/dL)',
    ldl_cholesterol INT COMMENT 'LDL 콜레스테롤 (mg/dL)',
    triglycerides INT COMMENT '중성지방 (mg/dL)',
    cholesterol_status VARCHAR(20) COMMENT '콜레스테롤 상태',

    -- 신장질환
    creatinine FLOAT COMMENT '혈청 크레아티닌 (mg/dL)',
    egfr FLOAT COMMENT '신사구체여과율 (mL/min/1.73m²)',
    kidney_status VARCHAR(50) COMMENT '신장기능 상태',

    -- 간장질환
    ast INT COMMENT 'AST (IU/L)',
    alt INT COMMENT 'ALT (IU/L)',
    gamma_gtp INT COMMENT 'γGTP (IU/L)',
    liver_status VARCHAR(50) COMMENT '간기능 상태',

    -- 요검사
    urinalysis VARCHAR(50) COMMENT '요검사 결과',
    urine_protein VARCHAR(20) COMMENT '요단백',

    -- 흉부질환
    chest_disease VARCHAR(50) COMMENT '흉부질환 결과',

    -- 구강검진
    oral_exam VARCHAR(50) COMMENT '구강검진 결과',

    -- 대장암 검진
    fecal_occult_blood VARCHAR(20) COMMENT '분변잠혈검사',
    colon_exam_value VARCHAR(50) COMMENT '대장암 검사 수치',

    -- 위암 검진
    stomach_exam VARCHAR(50) COMMENT '위내시경 결과',

    -- 간암 검진
    liver_exam VARCHAR(50) COMMENT '간 초음파 결과',
    afp FLOAT COMMENT '알파태아단백 (ng/ml)',

    -- 종합 소견
    overall_result TEXT COMMENT '종합 판정',
    doctor_recommendation TEXT COMMENT '의사 권고사항',
    ai_analysis TEXT COMMENT 'AI 분석 결과',

    -- OCR 원본 (디버깅용)
    ocr_raw_text TEXT COMMENT 'OCR 원본 텍스트',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_user_health_check (user_id, exam_date),
    INDEX idx_user_id (user_id),
    INDEX idx_consultation_id (consultation_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='건강검진 데이터';
