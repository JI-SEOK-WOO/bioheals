-- 5가지 건강검진 테이블 컬럼에 한글명 Comment 추가

-- ============================================
-- 1. general_health_check (일반건강검진)
-- ============================================

ALTER TABLE general_health_check MODIFY COLUMN id INT AUTO_INCREMENT COMMENT '고유번호';
ALTER TABLE general_health_check MODIFY COLUMN user_id BIGINT COMMENT '사용자 ID';
ALTER TABLE general_health_check MODIFY COLUMN name VARCHAR(50) COMMENT '이름';
ALTER TABLE general_health_check MODIFY COLUMN exam_date DATE COMMENT '검진일';
ALTER TABLE general_health_check MODIFY COLUMN institution_name VARCHAR(200) COMMENT '검진기관명';

-- 체격검사
ALTER TABLE general_health_check MODIFY COLUMN height DECIMAL(5,2) COMMENT '키(cm)';
ALTER TABLE general_health_check MODIFY COLUMN weight DECIMAL(5,2) COMMENT '몸무게(kg)';
ALTER TABLE general_health_check MODIFY COLUMN bmi DECIMAL(4,2) COMMENT '체질량지수(BMI)';
ALTER TABLE general_health_check MODIFY COLUMN waist_circumference DECIMAL(5,2) COMMENT '허리둘레(cm)';

-- 시력/청력
ALTER TABLE general_health_check MODIFY COLUMN vision_left VARCHAR(10) COMMENT '시력(좌)';
ALTER TABLE general_health_check MODIFY COLUMN vision_right VARCHAR(10) COMMENT '시력(우)';
ALTER TABLE general_health_check MODIFY COLUMN hearing_left VARCHAR(20) COMMENT '청력(좌)';
ALTER TABLE general_health_check MODIFY COLUMN hearing_right VARCHAR(20) COMMENT '청력(우)';

-- 혈압
ALTER TABLE general_health_check MODIFY COLUMN blood_pressure_systolic INT COMMENT '수축기혈압(mmHg)';
ALTER TABLE general_health_check MODIFY COLUMN blood_pressure_diastolic INT COMMENT '이완기혈압(mmHg)';
ALTER TABLE general_health_check MODIFY COLUMN blood_pressure_status VARCHAR(100) COMMENT '혈압상태';

-- 혈액검사
ALTER TABLE general_health_check MODIFY COLUMN hemoglobin DECIMAL(4,2) COMMENT '혈색소(g/dL)';
ALTER TABLE general_health_check MODIFY COLUMN hemoglobin_status VARCHAR(100) COMMENT '혈색소상태';
ALTER TABLE general_health_check MODIFY COLUMN blood_sugar INT COMMENT '공복혈당(mg/dL)';
ALTER TABLE general_health_check MODIFY COLUMN blood_sugar_status VARCHAR(100) COMMENT '혈당상태';

-- 이상지질혈증
ALTER TABLE general_health_check MODIFY COLUMN total_cholesterol INT COMMENT '총콜레스테롤(mg/dL)';
ALTER TABLE general_health_check MODIFY COLUMN hdl_cholesterol INT COMMENT 'HDL콜레스테롤(mg/dL)';
ALTER TABLE general_health_check MODIFY COLUMN ldl_cholesterol INT COMMENT 'LDL콜레스테롤(mg/dL)';
ALTER TABLE general_health_check MODIFY COLUMN triglycerides INT COMMENT '중성지방(mg/dL)';
ALTER TABLE general_health_check MODIFY COLUMN cholesterol_status VARCHAR(100) COMMENT '콜레스테롤상태';

-- 간기능
ALTER TABLE general_health_check MODIFY COLUMN ast INT COMMENT 'AST(IU/L)';
ALTER TABLE general_health_check MODIFY COLUMN alt INT COMMENT 'ALT(IU/L)';
ALTER TABLE general_health_check MODIFY COLUMN gamma_gtp INT COMMENT 'γ-GTP(IU/L)';
ALTER TABLE general_health_check MODIFY COLUMN liver_status VARCHAR(100) COMMENT '간기능상태';

-- 신장기능
ALTER TABLE general_health_check MODIFY COLUMN creatinine DECIMAL(4,2) COMMENT '크레아티닌(mg/dL)';
ALTER TABLE general_health_check MODIFY COLUMN egfr DECIMAL(5,2) COMMENT '신사구체여과율(mL/min/1.73m²)';
ALTER TABLE general_health_check MODIFY COLUMN kidney_status VARCHAR(100) COMMENT '신장기능상태';

-- 요검사
ALTER TABLE general_health_check MODIFY COLUMN urinalysis VARCHAR(20) COMMENT '요검사';
ALTER TABLE general_health_check MODIFY COLUMN urine_protein VARCHAR(20) COMMENT '요단백';

-- 기타
ALTER TABLE general_health_check MODIFY COLUMN chest_disease VARCHAR(20) COMMENT '흉부질환';
ALTER TABLE general_health_check MODIFY COLUMN oral_exam VARCHAR(100) COMMENT '구강검진';
ALTER TABLE general_health_check MODIFY COLUMN doctor_recommendation TEXT COMMENT '의사소견';

-- 시스템
ALTER TABLE general_health_check MODIFY COLUMN created_at TIMESTAMP COMMENT '생성일시';
ALTER TABLE general_health_check MODIFY COLUMN updated_at TIMESTAMP COMMENT '수정일시';
ALTER TABLE general_health_check MODIFY COLUMN lab_details JSON COMMENT '검사상세정보(JSON)';
ALTER TABLE general_health_check MODIFY COLUMN resident_number VARCHAR(14) COMMENT '주민번호(마스킹)';


-- ============================================
-- 2. stomach_cancer_check (위암검진)
-- ============================================

ALTER TABLE stomach_cancer_check MODIFY COLUMN id INT AUTO_INCREMENT COMMENT '고유번호';
ALTER TABLE stomach_cancer_check MODIFY COLUMN user_id BIGINT COMMENT '사용자 ID';
ALTER TABLE stomach_cancer_check MODIFY COLUMN name VARCHAR(50) COMMENT '이름';
ALTER TABLE stomach_cancer_check MODIFY COLUMN exam_date DATE COMMENT '검진일';
ALTER TABLE stomach_cancer_check MODIFY COLUMN institution_name VARCHAR(200) COMMENT '검진기관명';

-- 위내시경
ALTER TABLE stomach_cancer_check MODIFY COLUMN endoscopy_result VARCHAR(20) COMMENT '위내시경결과';
ALTER TABLE stomach_cancer_check MODIFY COLUMN endoscopy_findings TEXT COMMENT '위내시경소견';
ALTER TABLE stomach_cancer_check MODIFY COLUMN biopsy VARCHAR(20) COMMENT '조직검사여부';
ALTER TABLE stomach_cancer_check MODIFY COLUMN biopsy_result TEXT COMMENT '조직검사결과';
ALTER TABLE stomach_cancer_check MODIFY COLUMN helicobacter_pylori VARCHAR(20) COMMENT '헬리코박터파일로리';

-- 판정
ALTER TABLE stomach_cancer_check MODIFY COLUMN judgment TEXT COMMENT '판정';
ALTER TABLE stomach_cancer_check MODIFY COLUMN recommendation TEXT COMMENT '권고사항';

-- 시스템
ALTER TABLE stomach_cancer_check MODIFY COLUMN created_at TIMESTAMP COMMENT '생성일시';
ALTER TABLE stomach_cancer_check MODIFY COLUMN updated_at TIMESTAMP COMMENT '수정일시';


-- ============================================
-- 3. liver_cancer_check (간암검진)
-- ============================================

ALTER TABLE liver_cancer_check MODIFY COLUMN id INT AUTO_INCREMENT COMMENT '고유번호';
ALTER TABLE liver_cancer_check MODIFY COLUMN user_id BIGINT COMMENT '사용자 ID';
ALTER TABLE liver_cancer_check MODIFY COLUMN name VARCHAR(50) COMMENT '이름';
ALTER TABLE liver_cancer_check MODIFY COLUMN exam_date DATE COMMENT '검진일';
ALTER TABLE liver_cancer_check MODIFY COLUMN institution_name VARCHAR(200) COMMENT '검진기관명';

-- 간초음파
ALTER TABLE liver_cancer_check MODIFY COLUMN ultrasound_result VARCHAR(20) COMMENT '간초음파결과';
ALTER TABLE liver_cancer_check MODIFY COLUMN ultrasound_findings TEXT COMMENT '간초음파소견';
ALTER TABLE liver_cancer_check MODIFY COLUMN afp DECIMAL(8,2) COMMENT 'AFP(ng/mL)';
ALTER TABLE liver_cancer_check MODIFY COLUMN afp_status VARCHAR(20) COMMENT 'AFP상태';

-- 판정
ALTER TABLE liver_cancer_check MODIFY COLUMN judgment TEXT COMMENT '판정';
ALTER TABLE liver_cancer_check MODIFY COLUMN recommendation TEXT COMMENT '권고사항';

-- 시스템
ALTER TABLE liver_cancer_check MODIFY COLUMN created_at TIMESTAMP COMMENT '생성일시';
ALTER TABLE liver_cancer_check MODIFY COLUMN updated_at TIMESTAMP COMMENT '수정일시';


-- ============================================
-- 4. colon_cancer_check (대장암검진)
-- ============================================

ALTER TABLE colon_cancer_check MODIFY COLUMN id INT AUTO_INCREMENT COMMENT '고유번호';
ALTER TABLE colon_cancer_check MODIFY COLUMN user_id BIGINT COMMENT '사용자 ID';
ALTER TABLE colon_cancer_check MODIFY COLUMN name VARCHAR(50) COMMENT '이름';
ALTER TABLE colon_cancer_check MODIFY COLUMN exam_date DATE COMMENT '검진일';
ALTER TABLE colon_cancer_check MODIFY COLUMN institution_name VARCHAR(200) COMMENT '검진기관명';

-- 분변잠혈검사
ALTER TABLE colon_cancer_check MODIFY COLUMN fecal_occult_blood VARCHAR(20) COMMENT '분변잠혈검사';
ALTER TABLE colon_cancer_check MODIFY COLUMN test_value DECIMAL(6,2) COMMENT '검사수치(ng/mL)';
ALTER TABLE colon_cancer_check MODIFY COLUMN test_value_status VARCHAR(20) COMMENT '검사수치상태';

-- 대장내시경
ALTER TABLE colon_cancer_check MODIFY COLUMN colonoscopy_performed BOOLEAN COMMENT '대장내시경시행여부';
ALTER TABLE colon_cancer_check MODIFY COLUMN colonoscopy_result VARCHAR(20) COMMENT '대장내시경결과';
ALTER TABLE colon_cancer_check MODIFY COLUMN colonoscopy_findings TEXT COMMENT '대장내시경소견';

-- 판정
ALTER TABLE colon_cancer_check MODIFY COLUMN judgment TEXT COMMENT '판정';
ALTER TABLE colon_cancer_check MODIFY COLUMN recommendation TEXT COMMENT '권고사항';

-- 시스템
ALTER TABLE colon_cancer_check MODIFY COLUMN created_at TIMESTAMP COMMENT '생성일시';
ALTER TABLE colon_cancer_check MODIFY COLUMN updated_at TIMESTAMP COMMENT '수정일시';


-- ============================================
-- 5. cardiovascular_risk_assessment (심뇌혈관질환 위험평가)
-- ============================================

ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN id INT AUTO_INCREMENT COMMENT '고유번호';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN user_id BIGINT COMMENT '사용자 ID';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN name VARCHAR(50) COMMENT '이름';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN assessment_date DATE COMMENT '평가일';

-- 위험도
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN risk_score DECIMAL(5,2) COMMENT '위험도점수(%)';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN risk_grade VARCHAR(20) COMMENT '위험도등급';

-- 측정값
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN blood_pressure_systolic INT COMMENT '수축기혈압(mmHg)';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN blood_pressure_diastolic INT COMMENT '이완기혈압(mmHg)';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN blood_sugar INT COMMENT '공복혈당(mg/dL)';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN total_cholesterol INT COMMENT '총콜레스테롤(mg/dL)';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN hdl_cholesterol INT COMMENT 'HDL콜레스테롤(mg/dL)';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN ldl_cholesterol INT COMMENT 'LDL콜레스테롤(mg/dL)';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN triglycerides INT COMMENT '중성지방(mg/dL)';

-- 생활습관
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN smoking VARCHAR(20) COMMENT '흡연여부';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN drinking VARCHAR(20) COMMENT '음주여부';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN exercise VARCHAR(20) COMMENT '운동여부';

-- 체격
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN bmi DECIMAL(4,2) COMMENT '체질량지수(BMI)';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN waist_circumference DECIMAL(5,2) COMMENT '허리둘레(cm)';

-- 권고사항
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN recommendation TEXT COMMENT '권고사항';

-- 시스템
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN created_at TIMESTAMP COMMENT '생성일시';
ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN updated_at TIMESTAMP COMMENT '수정일시';
