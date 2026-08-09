# -*- coding: utf-8 -*-
"""
공복혈당 값 수정: 162 → 101 mg/dL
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

    print(f"현재 공복혈당: {result[0]} mg/dL → 101 mg/dL로 수정")
    print(f"현재 상태: {result[1]}")

    # 정확한 값
    correct_blood_sugar = 101

    # 상태 판정
    if correct_blood_sugar >= 126:
        status = '당뇨'
    elif correct_blood_sugar >= 100:
        status = '공복혈당장애'
    else:
        status = '정상'

    print(f"새 상태: {status}")

    # lab_details 업데이트
    lab_details = json.loads(result[2]) if result[2] else {}
    lab_details['blood_sugar'] = {
        'value': correct_blood_sugar,
        'unit': 'mg/dL',
        'range': '70~99 정상, 100~125 공복혈당장애, ≥126 당뇨',
        'status': status
    }

    # 데이터 수정
    cursor.execute("""
        UPDATE general_health_check
        SET blood_sugar = %s,
            blood_sugar_status = %s,
            lab_details = %s
        WHERE id = 7
    """, (correct_blood_sugar, status, json.dumps(lab_details, ensure_ascii=False)))

    connection.commit()
    print(f"\n✅ 수정 완료!")

    # 의사 소견도 업데이트 (162 당뇨 관련 내용 제거)
    print("\n의사 소견 업데이트 중...")

    new_recommendation = """◆ 의심 질환: 비만 의심, 고혈압 의심
- 식사조절로 체중 감량, 전문가 지도 하에 운동 권장
- 당일 혈압이 고혈압 기준이므로 2026년 1월 31일까지 의료기관에서 고혈압 확진검사 받을 것 (1회 무료)

◆ 생활습관
- 근력운동 부족 → 규칙적인 근력운동으로 적정 근육량 유지
- 신체활동량 부족 → 운동 생활화

◆ 기타
- 간기능 수치(γ-GTP 77) 상승 → 간기능 이상 여부 추적 관찰 필요
- 공복혈당 101로 공복혈당장애 → 생활습관 개선 및 정기적 혈당 체크 권장"""

    cursor.execute("""
        UPDATE general_health_check
        SET doctor_recommendation = %s
        WHERE id = 7
    """, (new_recommendation,))

    connection.commit()
    print("   ✅ 의사 소견 업데이트 완료")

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
