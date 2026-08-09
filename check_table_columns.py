# -*- coding: utf-8 -*-
"""
테이블 컬럼 순서 확인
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

try:
    connection = pymysql.connect(**DB_CONFIG)
    print("✅ 데이터베이스 연결 성공\n")

    with connection.cursor() as cursor:
        cursor.execute("DESCRIBE general_health_check")
        columns = cursor.fetchall()

        print("=" * 100)
        print("general_health_check 테이블 컬럼 목록")
        print("=" * 100)

        for i, col in enumerate(columns):
            print(f"{i+1:3d}. {col[0]:30s} {col[1]:20s} {col[2]:5s}")

    connection.close()

except Exception as e:
    print(f"❌ 오류: {str(e)}")
