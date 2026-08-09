# -*- coding: utf-8 -*-
"""
모든 _status 컬럼 크기 확장 (안전성 확보)
"""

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
print("✅ 데이터베이스 연결 성공\n")

with connection.cursor() as cursor:
    print("=" * 100)
    print("상태 컬럼 크기 확장")
    print("=" * 100)

    status_columns = [
        'blood_pressure_status',
        'hemoglobin_status',
        'blood_sugar_status',
        'cholesterol_status',
        'liver_status',
        'kidney_status'
    ]

    for column in status_columns:
        try:
            cursor.execute(f"""
                ALTER TABLE general_health_check
                MODIFY COLUMN {column} VARCHAR(100)
            """)
            connection.commit()
            print(f"✅ {column}: VARCHAR(100)")
        except Exception as e:
            if '1060' in str(e) or 'Duplicate' in str(e):
                print(f"⚠️ {column}: 이미 수정됨")
            else:
                print(f"❌ {column}: {str(e)}")

    print("\n" + "=" * 100)
    print("✅ 모든 상태 컬럼 확장 완료!")
    print("=" * 100)

connection.close()
