DROP TABLE IF EXISTS medical_image_data;

CREATE TABLE medical_image_data (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    consultation_id BIGINT NULL,
    filename VARCHAR(255),
    file_type VARCHAR(20),
    file_size BIGINT,
    ai_analysis TEXT,
    image_type VARCHAR(100),
    findings TEXT,
    recommendations TEXT,
    hira_imaging_info TEXT,
    image_data LONGTEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_medical_image (user_id, created_at),
    INDEX idx_consultation_medical_image (consultation_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;




















<<<<<<< HEAD

=======
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
