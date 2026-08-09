# -*- coding: utf-8 -*-
"""
간암 검진 전문의 판독 결과 업데이트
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

def update_liver_cancer_expert_opinion():
    """전문의 판독 결과 업데이트"""

    print("=" * 100)
    print("간암 검진 전문의 판독 결과 업데이트")
    print("=" * 100)

    conn = pymysql.connect(**DB_CONFIG)
    cur = conn.cursor()

    # 간암 검진 결과통보서 PDF의 정보
    expert_data = {
        'name': '우지석',
        'exam_date': '2025-05-09',
        'institution_name': '장이편한내과의원',

        # 검사 결과
        'ultrasound_result': '지방간, 거친 에코',
        'ultrasound_findings': '''간초음파검사, 혈청알파태아단백검사 (2025년 5월 9일)

[검사 결과]
- 간실질: 지방간, 거친 에코
- 정밀검사
- AFP 검사수치: 2.80 ng/ml (기준치: 8.1 이하)

[권고사항]
* 간초음파 검사상 지방간이 있으며, 간암수치는 정상입니다.
* 지방간은 간에 지방이 침착되어 발생하는 것으로 음주와 비만 등이 주요 원인입니다.
* 적절한 운동과 체중 조절 및 절주가 필요합니다.
* 정기적인 간암검진을 받으시기 바랍니다.
* 간초음파 검사상 간이 거칠게 보이며, 간암수치는 정상입니다.
* 만성간질환에서 보일 수 있는 소견으로, 향후 정기적인 간암 검진을 받으시기 바랍니다.''',

        'afp': 2.80,
        'afp_status': '정상 (기준치 8.1 이하)',

        'judgment': '기타: 지방간, 거친 에코',
        'recommendation': '''1. 정기적인 간암 검진 필요
2. 적절한 운동과 체중 조절 필요
3. 절주 권장
4. 만성간질환 관리 필요''',

        # 판정 의사
        'doctor_name': '김철균',
        'doctor_license': '112353',
        'judgment_date': '2025-05-10'
    }

    # 기존 레코드 찾기
    cur.execute("""
        SELECT id FROM liver_cancer_check
        WHERE user_id = 1 AND exam_date = %s
    """, (expert_data['exam_date'],))

    existing = cur.fetchone()

    if existing:
        record_id = existing[0]
        print(f"\n기존 레코드 업데이트 (ID: {record_id})")

        # 업데이트
        sql = """
            UPDATE liver_cancer_check
            SET ultrasound_result = %s,
                ultrasound_findings = %s,
                afp = %s,
                afp_status = %s,
                judgment = %s,
                recommendation = %s,
                updated_at = NOW()
            WHERE id = %s
        """

        cur.execute(sql, (
            expert_data['ultrasound_result'],
            expert_data['ultrasound_findings'],
            expert_data['afp'],
            expert_data['afp_status'],
            expert_data['judgment'],
            expert_data['recommendation'],
            record_id
        ))
    else:
        print(f"\n새 레코드 생성")

        # 삽입
        sql = """
            INSERT INTO liver_cancer_check
            (user_id, name, exam_date, institution_name,
             ultrasound_result, ultrasound_findings,
             afp, afp_status,
             judgment, recommendation,
             created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
        """

        cur.execute(sql, (
            1,  # user_id
            expert_data['name'],
            expert_data['exam_date'],
            expert_data['institution_name'],
            expert_data['ultrasound_result'],
            expert_data['ultrasound_findings'],
            expert_data['afp'],
            expert_data['afp_status'],
            expert_data['judgment'],
            expert_data['recommendation']
        ))

        record_id = cur.lastrowid

    conn.commit()

    print("\n[업데이트 내용]")
    print(f"  환자명: {expert_data['name']}")
    print(f"  검진일: {expert_data['exam_date']}")
    print(f"  초음파 결과: {expert_data['ultrasound_result']}")
    print(f"  AFP: {expert_data['afp']} ng/ml ({expert_data['afp_status']})")
    print(f"  판정: {expert_data['judgment']}")
    print(f"  판정의사: {expert_data['doctor_name']} (면허번호: {expert_data['doctor_license']})")

    # 업데이트 확인
    print("\n[업데이트 후 확인]")
    cur.execute("""
        SELECT id, name, exam_date, ultrasound_result, afp, afp_status, judgment
        FROM liver_cancer_check
        WHERE id = %s
    """, (record_id,))

    row = cur.fetchone()
    if row:
        print(f"  ID: {row[0]}")
        print(f"  이름: {row[1]}")
        print(f"  검진일: {row[2]}")
        print(f"  초음파 결과: {row[3]}")
        print(f"  AFP: {row[4]} ng/ml")
        print(f"  AFP 상태: {row[5]}")
        print(f"  판정: {row[6]}")

    conn.close()

    print("\n" + "=" * 100)
    print("✅ 전문의 판독 결과 업데이트 완료!")
    print("=" * 100)

if __name__ == '__main__':
    update_liver_cancer_expert_opinion()
