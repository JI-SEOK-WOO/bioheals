-- 의료영상 데이터 테이블 생성
-- 실행: mysql -u bioheals -p bioheals < create_medical_image_data_table.sql

-- 먼저 기존 테이블이 있으면 삭제 (주의: 데이터 손실)
DROP TABLE IF EXISTS medical_image_data;

CREATE TABLE medical_image_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    consultation_id BIGINT NULL,  -- 문진과 연결 (선택)

    -- 파일 정보
    filename VARCHAR(255),
    file_type VARCHAR(20),
    file_size BIGINT,

    -- AI 분석 결과
    ai_analysis TEXT,
    image_type VARCHAR(100),
    findings TEXT,
    recommendations TEXT,

    -- HIRA 의료영상 정보
    hira_imaging_info TEXT,

    -- base64 인코딩된 이미지 데이터 (선택사항, 큰 데이터이므로 필요시만 저장)
    image_data LONGTEXT NULL,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    -- 인덱스
    INDEX idx_user_medical_image (user_id, created_at),
    INDEX idx_consultation_medical_image (consultation_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
