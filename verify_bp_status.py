# -*- coding: utf-8 -*-
import sys
import pymysql

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

DB_CONFIG = {
    'host': 'my8003.gabiadb.com',
    'port': 3306,
    'user': 'bioheals',
    'password': 'qkektks94@g',
    'database': 'bioheals',
    'charset': 'utf8mb4'
}

connection = pymysql.connect(**DB_CONFIG)

with connection.cursor() as cursor:
    cursor.execute("SELECT blood_pressure_systolic, blood_pressure_diastolic, blood_pressure_status FROM general_health_check WHERE id = 7")
    result = cursor.fetchone()

    print("=" * 100)
    print("혈압 데이터 최종 확인")
    print("=" * 100)
    print(f"혈압: {result[0]}/{result[1]} mmHg")
    print(f"상태: {result[2]}")
    print("=" * 100)

    # 상태 길이 확인
    print(f"\n상태 텍스트 길이: {len(result[2])} 글자")
    print(f"전체 텍스트: '{result[2]}'")

connection.close()
