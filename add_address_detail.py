"""
데이터베이스에 address_detail 컬럼을 추가하는 마이그레이션 스크립트
"""
import pymysql
import os
from dotenv import load_dotenv

# 환경 변수 로드
load_dotenv()

# MySQL 연결 정보
DB_CONFIG = {
    'host': 'my8003.gabiadb.com',
    'port': 3306,
    'user': 'bioheals',
    'password': 'qkektks94@g',
    'database': 'bioheals',
    'charset': 'utf8mb4'
}

def add_address_detail_column():
    """users 테이블에 address_detail 컬럼 추가"""
    try:
        # MySQL 연결
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()

        print("✅ MySQL 연결 성공")

        # address_detail 컬럼이 이미 존재하는지 확인
        check_query = """
        SELECT COUNT(*)
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = 'bioheals'
        AND TABLE_NAME = 'users'
        AND COLUMN_NAME = 'address_detail'
        """

        cursor.execute(check_query)
        result = cursor.fetchone()

        if result[0] > 0:
            print("ℹ️ address_detail 컬럼이 이미 존재합니다.")
            return

        # address_detail 컬럼 추가 (address 컬럼 다음에 추가)
        alter_query = """
        ALTER TABLE users
        ADD COLUMN address_detail VARCHAR(255)
        AFTER address
        """

        cursor.execute(alter_query)
        connection.commit()

        print("✅ address_detail 컬럼이 성공적으로 추가되었습니다!")

        # 결과 확인
        cursor.execute("DESCRIBE users")
        columns = cursor.fetchall()

        print("\n📋 users 테이블 구조:")
        for col in columns:
            print(f"  - {col[0]}: {col[1]}")

    except pymysql.Error as e:
        print(f"❌ MySQL 오류: {e}")
    finally:
        if connection:
            cursor.close()
            connection.close()
            print("\n✅ MySQL 연결 종료")

if __name__ == "__main__":
    print("🔧 데이터베이스 마이그레이션 시작...\n")
    add_address_detail_column()
    print("\n✅ 마이그레이션 완료!")
