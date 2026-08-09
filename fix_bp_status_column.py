# -*- coding: utf-8 -*-
"""
blood_pressure_status 컬럼 크기 확장 및 데이터 재입력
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
    # 1. 컬럼 크기 확장
    print("1. blood_pressure_status 컬럼 크기 확장 중...")
    cursor.execute("""
        ALTER TABLE general_health_check
        MODIFY COLUMN blood_pressure_status VARCHAR(100)
    """)
    connection.commit()
    print("   ✅ VARCHAR(20) → VARCHAR(100) 변경 완료")

    # 2. 데이터 재입력
    print("\n2. 혈압 상태 재입력 중...")
    new_status = "고혈압의심(수축기 140이상 또는 이완기 90 이상)"

    # lab_details도 업데이트
    cursor.execute("SELECT lab_details FROM general_health_check WHERE id = 7")
    result = cursor.fetchone()
    lab_details = json.loads(result[0]) if result[0] else {}

    lab_details['blood_pressure'] = {
        'systolic': 147,
        'diastolic': 104,
        'unit': 'mmHg',
        'range': '<120/80 정상, 120-139/80-89 고혈압 전단계, ≥140/90 고혈압의심',
        'status': new_status
    }

    cursor.execute("""
        UPDATE general_health_check
        SET blood_pressure_status = %s,
            lab_details = %s
        WHERE id = 7
    """, (new_status, json.dumps(lab_details, ensure_ascii=False)))

    connection.commit()
    print(f"   ✅ 상태 업데이트 완료: {new_status}")

    # 3. 최종 확인
    print("\n" + "=" * 100)
    print("최종 확인")
    print("=" * 100)

    cursor.execute("SELECT blood_pressure_systolic, blood_pressure_diastolic, blood_pressure_status FROM general_health_check WHERE id = 7")
    result = cursor.fetchone()

    print(f"혈압: {result[0]}/{result[1]} mmHg")
    print(f"상태: {result[2]}")
    print(f"상태 길이: {len(result[2])} 글자")
    print("=" * 100)
    print("✅ 모든 작업 완료!")
    print("=" * 100)

connection.close()
