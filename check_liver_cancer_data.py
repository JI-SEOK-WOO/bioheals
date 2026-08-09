# -*- coding: utf-8 -*-
"""
간암검진 데이터 확인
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

conn = pymysql.connect(**DB_CONFIG)
cur = conn.cursor()

print("=" * 100)
print("간암검진 데이터 확인")
print("=" * 100)

cur.execute("""
    SELECT id, user_id, name, exam_date, institution_name,
           ultrasound_result, ultrasound_findings,
           judgment, recommendation, created_at
    FROM liver_cancer_check
    ORDER BY id DESC
    LIMIT 1
""")

row = cur.fetchone()
if row:
    print(f"\nID: {row[0]}")
    print(f"사용자 ID: {row[1]}")
    print(f"이름: {row[2]}")
    print(f"검진일: {row[3]}")
    print(f"검진기관: {row[4]}")
    print(f"\n초음파결과: {row[5]}")
    print(f"\n초음파소견:\n{row[6]}")
    print(f"\n판정: {row[7]}")
    print(f"권고사항: {row[8]}")
    print(f"\n생성일시: {row[9]}")
else:
    print("데이터 없음")

conn.close()

print("\n" + "=" * 100)
