-- Dr.palette CRM 테이블 생성 스크립트
-- 실행: mysql -u bioheals -p bioheals < create_crm_tables.sql

-- 1. users 테이블에 department_id 컬럼 추가 (이미 있으면 건너뛰기)
SET @dbname = DATABASE();
SET @tablename = 'users';
SET @columnname = 'department_id';
SET @preparedStatement = (SELECT IF(
  (
    SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
    WHERE
      (TABLE_SCHEMA = @dbname)
      AND (TABLE_NAME = @tablename)
      AND (COLUMN_NAME = @columnname)
  ) > 0,
  'SELECT 1',
  CONCAT('ALTER TABLE ', @tablename, ' ADD COLUMN ', @columnname, ' BIGINT NULL, ADD FOREIGN KEY (', @columnname, ') REFERENCES departments(id)')
));
PREPARE alterIfNotExists FROM @preparedStatement;
EXECUTE alterIfNotExists;
DEALLOCATE PREPARE alterIfNotExists;

-- 2. departments 테이블 생성 (없으면 생성)
CREATE TABLE IF NOT EXISTS departments (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE COMMENT '진료과명',
    description TEXT COMMENT '진료과 설명',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. appointments 테이블 생성 (없으면 생성)
CREATE TABLE IF NOT EXISTS appointments (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    patient_id BIGINT NOT NULL COMMENT '환자 ID',
    doctor_id BIGINT NULL COMMENT '담당의사 ID',
    department_id BIGINT NULL COMMENT '진료과 ID',
    appointment_date DATETIME NOT NULL COMMENT '예약 일시',
    appointment_time TIME NOT NULL COMMENT '예약 시간',
    status VARCHAR(20) DEFAULT 'scheduled' COMMENT '상태: scheduled, confirmed, completed, cancelled, no_show',
    reason TEXT COMMENT '내원 사유/증상',
    notes TEXT COMMENT '비고',
    reception_type VARCHAR(20) DEFAULT 'desk' COMMENT '접수 타입: desk, tablet, phone, online',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (department_id) REFERENCES departments(id) ON DELETE SET NULL,
    INDEX idx_appointment_date (appointment_date),
    INDEX idx_patient_appointments (patient_id, appointment_date),
    INDEX idx_doctor_appointments (doctor_id, appointment_date),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. medical_records 테이블 생성 (없으면 생성)
CREATE TABLE IF NOT EXISTS medical_records (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    patient_id BIGINT NOT NULL COMMENT '환자 ID',
    doctor_id BIGINT NOT NULL COMMENT '담당의사 ID',
    appointment_id BIGINT NULL COMMENT '예약 ID',
    visit_date DATETIME NOT NULL COMMENT '내원일시',
    chief_complaint TEXT COMMENT '주소 (Chief Complaint)',
    present_illness TEXT COMMENT '현병력',
    past_history TEXT COMMENT '과거력',
    physical_examination TEXT COMMENT '신체검진',
    diagnosis TEXT COMMENT '진단명',
    diagnosis_code VARCHAR(20) COMMENT '상병코드 (ICD-10)',
    treatment TEXT COMMENT '처방/치료 내용',
    prescription TEXT COMMENT '처방약물',
    instructions TEXT COMMENT '퇴원지시/안내사항',
    notes TEXT COMMENT '비고',
    total_amount INT DEFAULT 0 COMMENT '총 진료비',
    insurance_amount INT DEFAULT 0 COMMENT '보험 적용 금액',
    patient_amount INT DEFAULT 0 COMMENT '본인부담금',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (appointment_id) REFERENCES appointments(id) ON DELETE SET NULL,
    INDEX idx_patient_records (patient_id, visit_date),
    INDEX idx_doctor_records (doctor_id, visit_date),
    INDEX idx_diagnosis_code (diagnosis_code),
    INDEX idx_visit_date (visit_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. medical_images 테이블 생성 (없으면 생성)
-- 주의: 기존 medical_image_data 테이블과는 별개입니다.
CREATE TABLE IF NOT EXISTS medical_images (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    patient_id BIGINT NOT NULL COMMENT '환자 ID',
    doctor_id BIGINT NULL COMMENT '업로드한 의사 ID',
    medical_record_id BIGINT NULL COMMENT '진료기록 ID',
    image_type VARCHAR(50) COMMENT '이미지 종류: wound, xray, ultrasound, ct, mri, photo 등',
    file_path VARCHAR(500) NOT NULL COMMENT '파일 저장 경로',
    file_name VARCHAR(255) NOT NULL COMMENT '원본 파일명',
    file_size INT COMMENT '파일 크기 (bytes)',
    description TEXT COMMENT '이미지 설명',
    uploaded_via VARCHAR(20) DEFAULT 'web' COMMENT '업로드 경로: web, mobile, tablet',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (medical_record_id) REFERENCES medical_records(id) ON DELETE SET NULL,
    INDEX idx_patient_images (patient_id, created_at),
    INDEX idx_record_images (medical_record_id),
    INDEX idx_image_type (image_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. medical_certificates 테이블 생성 (없으면 생성)
CREATE TABLE IF NOT EXISTS medical_certificates (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    patient_id BIGINT NOT NULL COMMENT '환자 ID',
    doctor_id BIGINT NOT NULL COMMENT '발급 의사 ID',
    medical_record_id BIGINT NULL COMMENT '관련 진료기록 ID',
    certificate_type VARCHAR(50) NOT NULL COMMENT '증명서 타입: diagnosis, treatment, prescription, insurance 등',
    purpose VARCHAR(200) COMMENT '발급 목적',
    content TEXT COMMENT '증명서 내용',
    issue_date DATE NOT NULL COMMENT '발급일',
    expiry_date DATE COMMENT '유효기간',
    file_path VARCHAR(500) COMMENT 'PDF 파일 경로',
    certificate_number VARCHAR(100) UNIQUE COMMENT '증명서 번호',
    status VARCHAR(20) DEFAULT 'issued' COMMENT '상태: issued, revoked',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (medical_record_id) REFERENCES medical_records(id) ON DELETE SET NULL,
    INDEX idx_patient_certificates (patient_id, issue_date),
    INDEX idx_certificate_number (certificate_number),
    INDEX idx_certificate_type (certificate_type),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 기본 진료과 데이터 삽입 (없으면)
INSERT IGNORE INTO departments (name, description) VALUES
('내과', '내과 진료'),
('외과', '외과 진료'),
('소아과', '소아과 진료'),
('산부인과', '산부인과 진료'),
('정형외과', '정형외과 진료'),
('신경과', '신경과 진료'),
('정신건강의학과', '정신건강의학과 진료'),
('피부과', '피부과 진료'),
('안과', '안과 진료'),
('이비인후과', '이비인후과 진료'),
('치과', '치과 진료');

SELECT 'CRM 테이블 생성 완료!' AS result;








<<<<<<< HEAD

=======
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
