# -*- coding: utf-8 -*-
"""
공복혈당 상태 수정: 공복혈당장애 → 공복혈당장애 의심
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
    cursor.execute("SELECT blood_sugar, blood_sugar_status, lab_details FROM general_health_check WHERE id = 7")
    result = cursor.fetchone()

    print(f"공복혈당: {result[0]} mg/dL")
    print(f"현재 상태: {result[1]}")
    print(f"→ 새 상태: 공복혈당장애 의심")

    # 새로운 상태
    new_status = "공복혈당장애 의심"

    # lab_details 업데이트
    lab_details = json.loads(result[2]) if result[2] else {}
    lab_details['blood_sugar'] = {
        'value': 101,
        'unit': 'mg/dL',
        'range': '70~99 정상, 100~125 공복혈당장애, ≥126 당뇨',
        'status': new_status
    }

    # 데이터 수정
    cursor.execute("""
        UPDATE general_health_check
        SET blood_sugar_status = %s,
            lab_details = %s
        WHERE id = 7
    """, (new_status, json.dumps(lab_details, ensure_ascii=False)))

    connection.commit()
    print(f"\n✅ 수정 완료!")

    # 최종 확인
    cursor.execute("SELECT blood_sugar, blood_sugar_status FROM general_health_check WHERE id = 7")
    result = cursor.fetchone()

    print("\n" + "=" * 100)
    print("최종 수정된 공복혈당 데이터")
    print("=" * 100)
    print(f"✅ 공복혈당: {result[0]} mg/dL")
    print(f"✅ 상태: {result[1]}")
    print("=" * 100)

connection.close()
