# -*- coding: utf-8 -*-
"""
general_health_check 테이블에 JSON 컬럼 추가
"""

import sys
import pymysql

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# 데이터베이스 연결 정보
DB_CONFIG = {
    'host': 'my8003.gabiadb.com',
    'port': 3306,
    'user': 'bioheals',
    'password': 'qkektks94@g',
    'database': 'bioheals',
    'charset': 'utf8mb4'
}

def update_schema():
    """테이블 스키마 업데이트"""
    try:
        connection = pymysql.connect(**DB_CONFIG)
        print("✅ 데이터베이스 연결 성공\n")

        with connection.cursor() as cursor:
            # 1. lab_details JSON 컬럼 추가
            print("1. lab_details JSON 컬럼 추가 중...")
            try:
                cursor.execute("""
                    ALTER TABLE general_health_check
                    ADD COLUMN lab_details JSON DEFAULT NULL COMMENT '검사 항목별 상세 정보(값, 범위, 단위, 상태)'
                """)
                connection.commit()
                print("   ✅ lab_details 컬럼 추가 완료")
            except Exception as e:
                if '1060' in str(e):  # Duplicate column name
                    print("   ⚠️ lab_details 컬럼이 이미 존재합니다")
                else:
                    raise e

            # 2. resident_number 컬럼 추가
            print("\n2. resident_number 컬럼 추가 중...")
            try:
                cursor.execute("""
                    ALTER TABLE general_health_check
                    ADD COLUMN resident_number VARCHAR(14) DEFAULT NULL COMMENT '주민번호 (마스킹: 670301-1******)'
                """)
                connection.commit()
                print("   ✅ resident_number 컬럼 추가 완료")
            except Exception as e:
                if '1060' in str(e):  # Duplicate column name
                    print("   ⚠️ resident_number 컬럼이 이미 존재합니다")
                else:
                    raise e

            # 3. 인덱스 추가
            print("\n3. resident_number 인덱스 추가 중...")
            try:
                cursor.execute("""
                    ALTER TABLE general_health_check
                    ADD INDEX idx_resident_number (resident_number)
                """)
                connection.commit()
                print("   ✅ 인덱스 추가 완료")
            except Exception as e:
                if '1061' in str(e):  # Duplicate key name
                    print("   ⚠️ 인덱스가 이미 존재합니다")
                else:
                    raise e

            print("\n" + "=" * 100)
            print("✅ 스키마 업데이트 완료!")
            print("=" * 100)

        connection.close()

    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    update_schema()
