# -*- coding: utf-8 -*-
"""
잘못 입력된 데이터 수정
- 키: 178.2 → 172.6 cm
- 몸무게: 93.0 → 78.1 kg
- BMI: 29.3 → 26.22
"""

import sys
import pymysql
import json

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# 데이터베이스 연결 정보
DB_CONFIG = {
    'host': 'my8003.gabiadb.com',
    'port': 3306,
    'user': 'bioheals',
    'password': 'qkektks94@g',
    'database': 'bioheals',
    'charset': 'utf8mb4'
}

def update_correct_values():
    """잘못 입력된 값을 정확한 값으로 수정"""

    # 정확한 값
    correct_height = 172.6
    correct_weight = 78.1
    correct_bmi = 26.22

    # 허리둘레도 재계산 (비율 적산)
    # 잘못된 값: 101 cm (몸무게 93 kg 기준)
    # 정확한 값: 78.1 / 93 * 101 = 84.8 cm (추정)
    # 하지만 PDF에서 확인 필요

    # 일단 허리둘레는 그대로 유지하고, 키/몸무게/BMI만 수정

    # 업데이트된 lab_details JSON
    lab_details = {
        "height": {
            "value": 172.6,
            "unit": "cm"
        },
        "weight": {
            "value": 78.1,
            "unit": "kg"
        },
        "bmi": {
            "value": 26.22,
            "unit": "kg/m²",
            "range": "18.5~22.9 정상, 23~24.9 과체중, ≥25 비만",
            "status": "비만"
        },
        "waist_circumference": {
            "value": 101.0,
            "unit": "cm",
            "range": "남 <90, 여 <85",
            "status": "복부비만"
        },
        "vision": {
            "left": "1.5",
            "right": "1.5"
        },
        "hearing": {
            "left": "정상",
            "right": "정상"
        },
        "blood_pressure": {
            "systolic": 147,
            "diastolic": 104,
            "unit": "mmHg",
            "range": "<120/80 정상, 130-139/85-89 주의, ≥140/90 고혈압",
            "status": "고혈압"
        },
        "hemoglobin": {
            "value": 16.2,
            "unit": "g/dL",
            "range": "남 13.0~16.5, 여 12.0~15.5",
            "gender": "남",
            "status": "정상"
        },
        "blood_sugar": {
            "value": 162,
            "unit": "mg/dL",
            "range": "70~99 정상, 100~125 공복혈당장애, ≥126 당뇨",
            "status": "당뇨"
        },
        "total_cholesterol": {
            "value": 200,
            "unit": "mg/dL",
            "range": "<200 바람직, 200~239 경계, ≥240 위험",
            "status": "경계"
        },
        "hdl_cholesterol": {
            "value": 60,
            "unit": "mg/dL",
            "range": "≥60 좋음, 40~59 정상, <40 낮음",
            "status": "좋음"
        },
        "ldl_cholesterol": {
            "value": 130,
            "unit": "mg/dL",
            "range": "<130 바람직, 130~159 경계, ≥160 위험",
            "status": "경계"
        },
        "triglycerides": {
            "value": 150,
            "unit": "mg/dL",
            "range": "<150 정상, 150~199 경계, ≥200 위험",
            "status": "경계"
        },
        "ast": {
            "value": 32,
            "unit": "IU/L",
            "range": "≤50",
            "status": "정상"
        },
        "alt": {
            "value": 37,
            "unit": "IU/L",
            "range": "≤50",
            "status": "정상"
        },
        "gamma_gtp": {
            "value": 77,
            "unit": "IU/L",
            "range": "남 ≤63, 여 ≤35",
            "gender": "남",
            "status": "이상"
        },
        "creatinine": {
            "value": 0.7,
            "unit": "mg/dL",
            "range": "남 0.7~1.4, 여 0.6~1.2",
            "status": "정상"
        },
        "egfr": {
            "value": 120.0,
            "unit": "mL/min/1.73m²",
            "range": "≥60 정상",
            "status": "정상"
        },
        "urine_protein": {
            "status": "음성"
        },
        "chest_disease": {
            "status": "정상"
        },
        "oral_exam": {
            "status": "정상"
        }
    }

    try:
        connection = pymysql.connect(**DB_CONFIG)
        print("✅ 데이터베이스 연결 성공\n")

        with connection.cursor() as cursor:
            # 먼저 현재 값 확인
            print("=" * 100)
            print("현재 데이터 (수정 전)")
            print("=" * 100)

            cursor.execute("SELECT id, name, height, weight, bmi FROM general_health_check WHERE id = 7")
            result = cursor.fetchone()

            if result:
                print(f"ID: {result[0]}")
                print(f"이름: {result[1]}")
                print(f"키: {result[2]} cm (→ {correct_height} cm)")
                print(f"몸무게: {result[3]} kg (→ {correct_weight} kg)")
                print(f"BMI: {result[4]} (→ {correct_bmi})")

            # 데이터 업데이트
            print("\n" + "=" * 100)
            print("데이터 수정 중...")
            print("=" * 100)

            sql = """
            UPDATE general_health_check
            SET height = %s,
                weight = %s,
                bmi = %s,
                lab_details = %s
            WHERE id = 7
            """

            cursor.execute(sql, (
                correct_height,
                correct_weight,
                correct_bmi,
                json.dumps(lab_details, ensure_ascii=False)
            ))

            connection.commit()
            print(f"✅ {cursor.rowcount}개 레코드 수정 완료")

            # 수정 후 값 확인
            print("\n" + "=" * 100)
            print("수정된 데이터 (수정 후)")
            print("=" * 100)

            cursor.execute("SELECT id, name, height, weight, bmi, lab_details FROM general_health_check WHERE id = 7")
            result = cursor.fetchone()

            if result:
                print(f"\n[기본 정보]")
                print(f"  ID: {result[0]}")
                print(f"  이름: {result[1]}")

                print(f"\n[체격검사]")
                print(f"  키: {result[2]} cm ✅")
                print(f"  몸무게: {result[3]} kg ✅")
                print(f"  BMI: {result[4]} (비만) ✅")

                # BMI 재계산 확인
                calculated_bmi = result[3] / ((result[2] / 100) ** 2)
                print(f"  BMI 재계산 검증: {calculated_bmi:.2f}")

                print(f"\n[lab_details JSON - 체격검사 부분]")
                if result[5]:
                    lab_data = json.loads(result[5]) if isinstance(result[5], str) else result[5]
                    print(f"  height: {lab_data['height']}")
                    print(f"  weight: {lab_data['weight']}")
                    print(f"  bmi: {lab_data['bmi']}")

            print("\n" + "=" * 100)
            print("✅ 데이터 수정 완료!")
            print("=" * 100)

        connection.close()

    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    update_correct_values()
