#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Harrison 기반 문진 필드 데이터베이스 마이그레이션 스크립트
"""

import os
from dotenv import load_dotenv
import pymysql

# .env 파일 로드
load_dotenv()

# MySQL 연결 설정 (app.py와 동일한 설정 사용)
db_config = {
    'host': 'my8003.gabiadb.com',
    'port': 3306,
    'user': 'bioheals',
    'password': 'qkektks94@g',
    'database': 'bioheals',
    'charset': 'utf8mb4'
}

# ALTER TABLE 명령들
migrations = [
    # Harrison 기반 - 증상 기술
    "ALTER TABLE medical_consultations ADD COLUMN onset_type VARCHAR(20) DEFAULT NULL COMMENT '증상 시작 방식'",
    "ALTER TABLE medical_consultations ADD COLUMN aggravating_factors TEXT DEFAULT NULL COMMENT '악화 요인'",
    "ALTER TABLE medical_consultations ADD COLUMN relieving_factors TEXT DEFAULT NULL COMMENT '완화 요인'",
    "ALTER TABLE medical_consultations ADD COLUMN pain_intensity VARCHAR(10) DEFAULT NULL COMMENT '통증 강도 1-10'",
    "ALTER TABLE medical_consultations ADD COLUMN pain_nature TEXT DEFAULT NULL COMMENT '통증 성질'",

    # Harrison 기반 - 과거력
    "ALTER TABLE medical_consultations ADD COLUMN chronic_diseases TEXT DEFAULT NULL COMMENT '만성 질환 (JSON 배열)'",
    "ALTER TABLE medical_consultations ADD COLUMN heart_disease BOOLEAN DEFAULT FALSE COMMENT '심장 질환'",
    "ALTER TABLE medical_consultations ADD COLUMN respiratory_disease BOOLEAN DEFAULT FALSE COMMENT '호흡기 질환'",
    "ALTER TABLE medical_consultations ADD COLUMN cancer_history TEXT DEFAULT NULL COMMENT '암 병력'",
    "ALTER TABLE medical_consultations ADD COLUMN surgery_history TEXT DEFAULT NULL COMMENT '수술 이력'",

    # Harrison 기반 - 약물/알레르기
    "ALTER TABLE medical_consultations ADD COLUMN current_medications TEXT DEFAULT NULL COMMENT '현재 복용 약물'",
    "ALTER TABLE medical_consultations ADD COLUMN anticoagulant BOOLEAN DEFAULT FALSE COMMENT '항응고제 복용'",
    "ALTER TABLE medical_consultations ADD COLUMN steroid BOOLEAN DEFAULT FALSE COMMENT '스테로이드 복용'",
    "ALTER TABLE medical_consultations ADD COLUMN allergies TEXT DEFAULT NULL COMMENT '알레르기'",

    # Harrison 기반 - 생활습관
    "ALTER TABLE medical_consultations ADD COLUMN smoking VARCHAR(20) DEFAULT NULL COMMENT '흡연 여부'",
    "ALTER TABLE medical_consultations ADD COLUMN smoking_amount VARCHAR(20) DEFAULT NULL COMMENT '흡연량'",
    "ALTER TABLE medical_consultations ADD COLUMN alcohol VARCHAR(20) DEFAULT NULL COMMENT '음주 여부'",
    "ALTER TABLE medical_consultations ADD COLUMN alcohol_amount VARCHAR(20) DEFAULT NULL COMMENT '음주량'",
    "ALTER TABLE medical_consultations ADD COLUMN sleep_hours VARCHAR(20) DEFAULT NULL COMMENT '수면 시간'",
    "ALTER TABLE medical_consultations ADD COLUMN stress_level VARCHAR(20) DEFAULT NULL COMMENT '스트레스 수준'",

    # Harrison 기반 - 위험요소
    "ALTER TABLE medical_consultations ADD COLUMN family_history TEXT DEFAULT NULL COMMENT '가족력'",
    "ALTER TABLE medical_consultations ADD COLUMN recent_travel TEXT DEFAULT NULL COMMENT '최근 여행'",
    "ALTER TABLE medical_consultations ADD COLUMN trauma TEXT DEFAULT NULL COMMENT '외상 이력'",
]

def check_column_exists(cursor, column_name):
    """컬럼이 이미 존재하는지 확인"""
    cursor.execute(f"""
        SELECT COUNT(*)
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = '{db_config['database']}'
        AND TABLE_NAME = 'medical_consultations'
        AND COLUMN_NAME = '{column_name}'
    """)
    result = cursor.fetchone()
    return result[0] > 0

def run_migration():
    """마이그레이션 실행"""
    try:
        # MySQL 연결
        connection = pymysql.connect(**db_config)
        cursor = connection.cursor()

        print("=" * 60)
        print("Harrison 필드 데이터베이스 마이그레이션 시작")
        print("=" * 60)

        added_count = 0
        skipped_count = 0

        for migration in migrations:
            # 컬럼 이름 추출 (ADD COLUMN 다음의 단어)
            column_name = migration.split('ADD COLUMN ')[1].split(' ')[0]

            # 이미 존재하는 컬럼인지 확인
            if check_column_exists(cursor, column_name):
                print(f"⏭️  SKIP: {column_name} (이미 존재함)")
                skipped_count += 1
                continue

            try:
                cursor.execute(migration)
                connection.commit()
                print(f"✅ ADD: {column_name}")
                added_count += 1
            except pymysql.Error as e:
                print(f"⚠️  ERROR adding {column_name}: {e}")
                connection.rollback()

        print("=" * 60)
        print(f"마이그레이션 완료: {added_count}개 추가, {skipped_count}개 스킵")
        print("=" * 60)

        # 연결 종료
        cursor.close()
        connection.close()

        return True

    except pymysql.Error as e:
        print(f"❌ 데이터베이스 연결 오류: {e}")
        return False

if __name__ == '__main__':
    success = run_migration()
    if success:
        print("\n✅ 마이그레이션이 성공적으로 완료되었습니다.")
        print("이제 Flask 서버를 재시작하세요.")
    else:
        print("\n❌ 마이그레이션 실패")
