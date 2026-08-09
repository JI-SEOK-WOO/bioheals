# -*- coding: utf-8 -*-
"""
사용자가 제공한 정확한 데이터를 직접 입력하는 스크립트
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

def insert_accurate_data():
    """사용자 제공 정확한 데이터 입력"""

    # 정확한 lab_details JSON
    lab_details = {
        "height": {
            "value": 178.2,
            "unit": "cm"
        },
        "weight": {
            "value": 93.0,
            "unit": "kg"
        },
        "bmi": {
            "value": 29.3,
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

    doctor_recommendation = """◆ 의심 질환: 비만 의심, 고혈압 의심
- 식사조절로 체중 감량, 전문가 지도 하에 운동 권장
- 당일 혈압이 고혈압 기준이므로 2026년 1월 31일까지 의료기관에서 고혈압 확진검사 받을 것 (1회 무료)

◆ 생활습관
- 근력운동 부족 → 규칙적인 근력운동으로 적정 근육량 유지
- 신체활동량 부족 → 운동 생활화

◆ 기타
- 간기능 수치(γ-GTP 77) 상승 → 간기능 이상 여부 추적 관찰 필요
- 공복혈당 162로 당뇨 판정 → 고위험군이므로 6개월 간격 혈당 체크 권장"""

    try:
        connection = pymysql.connect(**DB_CONFIG)
        print("✅ 데이터베이스 연결 성공\n")

        with connection.cursor() as cursor:
            sql = """
            INSERT INTO general_health_check (
                user_id, name, exam_date, institution_name,
                height, weight, bmi, waist_circumference,
                vision_left, vision_right, hearing_left, hearing_right,
                blood_pressure_systolic, blood_pressure_diastolic, blood_pressure_status,
                hemoglobin, hemoglobin_status,
                blood_sugar, blood_sugar_status,
                total_cholesterol, hdl_cholesterol, ldl_cholesterol, triglycerides, cholesterol_status,
                ast, alt, gamma_gtp, liver_status,
                creatinine, egfr, kidney_status,
                urinalysis, urine_protein,
                chest_disease, oral_exam,
                doctor_recommendation,
                lab_details, resident_number
            ) VALUES (
                %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s,
                %s, %s,
                %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s,
                %s, %s,
                %s, %s,
                %s,
                %s, %s
            )
            """

            values = (
                1,  # user_id
                '우지석',
                '2025-05-09',
                '장이편한내과의원',
                # 신체계측
                178.2, 93.0, 29.3, 101.0,
                # 시력/청력
                '1.5', '1.5', '정상', '정상',
                # 혈압
                147, 104, '고혈압',
                # 혈액검사
                16.2, '정상',
                162, '당뇨',
                # 이상지질혈증
                200, 60, 130, 150, '경계',
                # 간기능
                32, 37, 77, '이상',
                # 신장기능
                0.7, 120.0, '정상',
                # 요검사
                '음성', '음성',
                # 흉부/구강
                '정상', '정상',
                # 의사 소견
                doctor_recommendation,
                # JSON 상세 정보 + 주민번호
                json.dumps(lab_details, ensure_ascii=False),
                '670301-1******'
            )

            cursor.execute(sql, values)
            connection.commit()

            record_id = cursor.lastrowid
            print(f"✅ 일반건강검진 데이터 입력 완료 (ID: {record_id})")

            # 입력된 데이터 확인
            print("\n" + "=" * 100)
            print("입력된 데이터 확인")
            print("=" * 100)

            cursor.execute(f"SELECT * FROM general_health_check WHERE id = {record_id}")
            result = cursor.fetchone()

            print(f"\n[기본 정보]")
            print(f"  이름: {result[2]}")
            print(f"  주민번호: {result[40]}")
            print(f"  검진일: {result[3]}")
            print(f"  검진기관: {result[4]}")

            print(f"\n[체격검사]")
            print(f"  키/몸무게: {result[5]} cm / {result[6]} kg")
            print(f"  BMI: {result[7]} (비만)")
            print(f"  허리둘레: {result[8]} cm (복부비만)")

            print(f"\n[혈압]")
            print(f"  혈압: {result[13]}/{result[14]} mmHg ({result[15]})")

            print(f"\n[혈액검사]")
            print(f"  혈색소: {result[16]} g/dL ({result[17]})")
            print(f"  공복혈당: {result[18]} mg/dL ({result[19]})")
            print(f"  총 콜레스테롤: {result[20]} mg/dL")
            print(f"  HDL: {result[21]} mg/dL")
            print(f"  LDL: {result[22]} mg/dL")
            print(f"  중성지방: {result[23]} mg/dL")
            print(f"  콜레스테롤 상태: {result[24]}")

            print(f"\n[간기능]")
            print(f"  AST: {result[25]} IU/L")
            print(f"  ALT: {result[26]} IU/L")
            print(f"  γ-GTP: {result[27]} IU/L")
            print(f"  간기능 상태: {result[28]}")

            print(f"\n[신장기능]")
            print(f"  크레아티닌: {result[29]} mg/dL")
            print(f"  eGFR: {result[30]} mL/min")
            print(f"  신장 상태: {result[31]}")

            print(f"\n[의사 소견]")
            print(result[36])

            print(f"\n[lab_details JSON]")
            if result[39]:
                lab_data = json.loads(result[39]) if isinstance(result[39], str) else result[39]
                print(json.dumps(lab_data, ensure_ascii=False, indent=2))

            print("\n" + "=" * 100)
            print("✅ 모든 작업이 성공적으로 완료되었습니다!")
            print("=" * 100)

        connection.close()

    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    insert_accurate_data()
