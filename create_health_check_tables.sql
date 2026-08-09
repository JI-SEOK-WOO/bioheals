-- 5가지 건강검진 결과통보서 테이블 생성 스크립트

-- 1. 일반건강검진 테이블
CREATE TABLE IF NOT EXISTS general_health_check (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT,
    name VARCHAR(50),
    exam_date DATE,
    institution_name VARCHAR(200),

    -- 체격검사
    height DECIMAL(5,2),
    weight DECIMAL(5,2),
    bmi DECIMAL(4,2),
    waist_circumference DECIMAL(5,2),

    -- 시력/청력
    vision_left VARCHAR(10),
    vision_right VARCHAR(10),
    hearing_left VARCHAR(20),
    hearing_right VARCHAR(20),

    -- 혈압
    blood_pressure_systolic INT,
    blood_pressure_diastolic INT,
    blood_pressure_status VARCHAR(20),

    -- 혈액검사
    hemoglobin DECIMAL(4,2),
    hemoglobin_status VARCHAR(20),
    blood_sugar INT,
    blood_sugar_status VARCHAR(20),

    -- 이상지질혈증
    total_cholesterol INT,
    hdl_cholesterol INT,
    ldl_cholesterol INT,
    triglycerides INT,
    cholesterol_status VARCHAR(20),

    -- 간기능
    ast INT,
    alt INT,
    gamma_gtp INT,
    liver_status VARCHAR(30),

    -- 신장기능
    creatinine DECIMAL(4,2),
    egfr DECIMAL(5,2),
    kidney_status VARCHAR(30),

    -- 요검사
    urinalysis VARCHAR(20),
    urine_protein VARCHAR(20),

    -- 흉부질환
    chest_disease VARCHAR(20),

    -- 구강검진
    oral_exam VARCHAR(100),

    -- 권고사항
    doctor_recommendation TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_exam_date (exam_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. 위암 검진 테이블
CREATE TABLE IF NOT EXISTS stomach_cancer_check (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT,
    name VARCHAR(50),
    exam_date DATE,
    institution_name VARCHAR(200),

    -- 위내시경 검사
    endoscopy_result VARCHAR(20),  -- 정상, 이상, 의심
    endoscopy_findings TEXT,       -- 검사 소견

    -- 조직검사
    biopsy VARCHAR(20),            -- 시행, 미시행, 필요
    biopsy_result TEXT,

    -- 헬리코박터 파일로리
    helicobacter_pylori VARCHAR(20),

    -- 판정 및 권고사항
    judgment TEXT,
    recommendation TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_exam_date (exam_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. 간암 검진 테이블
CREATE TABLE IF NOT EXISTS liver_cancer_check (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT,
    name VARCHAR(50),
    exam_date DATE,
    institution_name VARCHAR(200),

    -- 간초음파 검사
    ultrasound_result VARCHAR(20),  -- 정상, 이상, 의심
    ultrasound_findings TEXT,

    -- AFP (알파태아단백)
    afp DECIMAL(8,2),               -- ng/ml
    afp_status VARCHAR(20),

    -- 판정 및 권고사항
    judgment TEXT,
    recommendation TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_exam_date (exam_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. 대장암 검진 테이블
CREATE TABLE IF NOT EXISTS colon_cancer_check (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT,
    name VARCHAR(50),
    exam_date DATE,
    institution_name VARCHAR(200),

    -- 분변잠혈검사
    fecal_occult_blood VARCHAR(20), -- 음성, 양성
    test_value DECIMAL(6,2),        -- ng/ml
    test_value_status VARCHAR(20),

    -- 대장내시경 (2차 검사)
    colonoscopy_performed BOOLEAN DEFAULT FALSE,
    colonoscopy_result VARCHAR(20),
    colonoscopy_findings TEXT,

    -- 판정 및 권고사항
    judgment TEXT,
    recommendation TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_exam_date (exam_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. 심뇌혈관질환 위험평가 테이블
CREATE TABLE IF NOT EXISTS cardiovascular_risk_assessment (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT,
    name VARCHAR(50),
    assessment_date DATE,

    -- 위험도 평가
    risk_score DECIMAL(5,2),        -- 위험도 점수 (%)
    risk_grade VARCHAR(20),         -- 저위험, 중등도위험, 고위험

    -- 측정값
    blood_pressure_systolic INT,
    blood_pressure_diastolic INT,
    blood_sugar INT,
    total_cholesterol INT,
    hdl_cholesterol INT,
    ldl_cholesterol INT,
    triglycerides INT,

    -- 생활습관
    smoking VARCHAR(20),            -- 예, 아니오
    drinking VARCHAR(20),           -- 예, 아니오
    exercise VARCHAR(20),           -- 예, 아니오

    -- BMI
    bmi DECIMAL(4,2),
    waist_circumference DECIMAL(5,2),

    -- 권고사항
    recommendation TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_assessment_date (assessment_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
