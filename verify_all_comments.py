# -*- coding: utf-8 -*-
"""
5개 테이블의 Comment 현황 확인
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

tables = [
    'general_health_check',
    'stomach_cancer_check',
    'liver_cancer_check',
    'colon_cancer_check',
    'cardiovascular_risk_assessment'
]

conn = pymysql.connect(**DB_CONFIG)

for table in tables:
    print("=" * 100)
    print(f"{table} 테이블")
    print("=" * 100)

    cur = conn.cursor()
    cur.execute(f"SHOW FULL COLUMNS FROM {table}")
    columns = cur.fetchall()

    missing_count = 0
    for col in columns:
        field = col[0]
        col_type = col[1]
        comment = col[8] if len(col) > 8 else ''

        if comment:
            print(f"✅ {field:35s} {comment}")
        else:
            print(f"⚠️ {field:35s} (Comment 없음)")
            missing_count += 1

    print(f"\n총 {len(columns)}개 컬럼, Comment 없음: {missing_count}개\n")

conn.close()
