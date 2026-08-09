# -*- coding: utf-8 -*-
"""
혈압 상태 상세 설명으로 업데이트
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
    cursor.execute("SELECT blood_pressure_systolic, blood_pressure_diastolic, blood_pressure_status, lab_details FROM general_health_check WHERE id = 7")
    result = cursor.fetchone()

    systolic = result[0]
    diastolic = result[1]
    current_status = result[2]

    print(f"혈압: {systolic}/{diastolic} mmHg")
    print(f"현재 상태: {current_status}")
    print(f"→ 새 상태: 고혈압의심(수축기 140이상 또는 이완기 90 이상)")

    # 새로운 상태
    new_status = "고혈압의심(수축기 140이상 또는 이완기 90 이상)"

    # lab_details 업데이트
    lab_details = json.loads(result[3]) if result[3] else {}
    lab_details['blood_pressure'] = {
        'systolic': systolic,
        'diastolic': diastolic,
        'unit': 'mmHg',
        'range': '<120/80 정상, 120-139/80-89 고혈압 전단계, ≥140/90 고혈압의심',
        'status': new_status
    }

    # 데이터 수정
    cursor.execute("""
        UPDATE general_health_check
        SET blood_pressure_status = %s,
            lab_details = %s
        WHERE id = 7
    """, (new_status, json.dumps(lab_details, ensure_ascii=False)))

    connection.commit()
    print(f"\n✅ 수정 완료!")

    # 최종 확인
    cursor.execute("SELECT blood_pressure_systolic, blood_pressure_diastolic, blood_pressure_status FROM general_health_check WHERE id = 7")
    result = cursor.fetchone()

    print("\n" + "=" * 100)
    print("최종 수정된 혈압 데이터")
    print("=" * 100)
    print(f"혈압: {result[0]}/{result[1]} mmHg")
    print(f"상태: {result[2]}")
    print("=" * 100)

connection.close()
