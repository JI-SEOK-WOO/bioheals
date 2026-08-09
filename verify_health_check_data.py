# -*- coding: utf-8 -*-
"""
건강검진 데이터베이스 데이터 확인 스크립트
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

def verify_data():
    """데이터베이스에 입력된 데이터 확인"""
    try:
        connection = pymysql.connect(**DB_CONFIG)
        print("✅ 데이터베이스 연결 성공\n")

        with connection.cursor(pymysql.cursors.DictCursor) as cursor:
            # 1. 일반건강검진
            print("=" * 100)
            print("1. 일반건강검진 데이터")
            print("=" * 100)
            cursor.execute("SELECT * FROM general_health_check ORDER BY id DESC LIMIT 1")
            result = cursor.fetchone()
            if result:
                for key, value in result.items():
                    print(f"  {key}: {value}")
            else:
                print("  데이터 없음")

            # 2. 위암 검진
            print("\n" + "=" * 100)
            print("2. 위암검진 데이터")
            print("=" * 100)
            cursor.execute("SELECT * FROM stomach_cancer_check ORDER BY id DESC LIMIT 1")
            result = cursor.fetchone()
            if result:
                for key, value in result.items():
                    print(f"  {key}: {value}")
            else:
                print("  데이터 없음")

            # 3. 간암 검진
            print("\n" + "=" * 100)
            print("3. 간암검진 데이터")
            print("=" * 100)
            cursor.execute("SELECT * FROM liver_cancer_check ORDER BY id DESC LIMIT 1")
            result = cursor.fetchone()
            if result:
                for key, value in result.items():
                    print(f"  {key}: {value}")
            else:
                print("  데이터 없음")

            # 4. 대장암 검진
            print("\n" + "=" * 100)
            print("4. 대장암검진 데이터")
            print("=" * 100)
            cursor.execute("SELECT * FROM colon_cancer_check ORDER BY id DESC LIMIT 1")
            result = cursor.fetchone()
            if result:
                for key, value in result.items():
                    print(f"  {key}: {value}")
            else:
                print("  데이터 없음")

            # 5. 심뇌혈관질환 위험평가
            print("\n" + "=" * 100)
            print("5. 심뇌혈관질환 위험평가 데이터")
            print("=" * 100)
            cursor.execute("SELECT * FROM cardiovascular_risk_assessment ORDER BY id DESC LIMIT 1")
            result = cursor.fetchone()
            if result:
                for key, value in result.items():
                    print(f"  {key}: {value}")
            else:
                print("  데이터 없음")

            print("\n" + "=" * 100)
            print("✅ 데이터 확인 완료!")
            print("=" * 100)

        connection.close()

    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")

if __name__ == '__main__':
    verify_data()
