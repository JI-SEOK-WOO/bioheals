# -*- coding: utf-8 -*-
"""
허리둘레 값 수정: 101.0 → 93.0 cm
"""

import sys
import pymysql
import json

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
    # 현재 값 확인
    cursor.execute("SELECT waist_circumference, lab_details FROM general_health_check WHERE id = 7")
    result = cursor.fetchone()

    print(f"현재 허리둘레: {result[0]} cm → 93.0 cm로 수정")

    # lab_details 업데이트
    lab_details = json.loads(result[1]) if result[1] else {}
    lab_details['waist_circumference'] = {
        'value': 93.0,
        'unit': 'cm',
        'range': '남 <90, 여 <85',
        'status': '복부비만'
    }

    # 데이터 수정
    cursor.execute("""
        UPDATE general_health_check
        SET waist_circumference = %s,
            lab_details = %s
        WHERE id = 7
    """, (93.0, json.dumps(lab_details, ensure_ascii=False)))

    connection.commit()
    print(f"✅ 수정 완료!")

    # 최종 확인
    cursor.execute("SELECT height, weight, bmi, waist_circumference FROM general_health_check WHERE id = 7")
    result = cursor.fetchone()

    print("\n" + "=" * 100)
    print("최종 수정된 체격검사 데이터")
    print("=" * 100)
    print(f"✅ 키: {result[0]} cm (172.6)")
    print(f"✅ 몸무게: {result[1]} kg (78.1)")
    print(f"✅ BMI: {result[2]} (26.22)")
    print(f"✅ 허리둘레: {result[3]} cm (93.0)")
    print("=" * 100)

connection.close()
