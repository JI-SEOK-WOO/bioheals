# -*- coding: utf-8 -*-
"""
DOCX 일반건강검진 결과통보서 파싱 및 데이터베이스 입력 스크립트
"""

import sys
import pymysql
from datetime import datetime

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    print("⚠️ python-docx가 설치되지 않았습니다. pip install python-docx를 실행하세요.")

# 기존 파싱 함수 임포트
from parse_health_check_improved_v3 import parse_health_check_data_improved

# 데이터베이스 연결 정보
DB_CONFIG = {
    'host': 'my8003.gabiadb.com',
    'port': 3306,
    'user': 'bioheals',
    'password': 'qkektks94@g',
    'database': 'bioheals',
    'charset': 'utf8mb4'
}

def extract_text_from_docx(docx_path):
    """DOCX 파일에서 텍스트 추출"""
    if not DOCX_AVAILABLE:
        return None

    try:
        print(f"\n📄 DOCX 파일 처리 중: {docx_path}")
        doc = Document(docx_path)

        # 모든 단락 텍스트 추출
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"

        # 표(테이블) 텍스트도 추출
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + " "
                text += "\n"

        print(f"✅ 텍스트 추출 완료 (총 {len(text)} 글자)")
        return text

    except Exception as e:
        print(f"❌ DOCX 파일 처리 오류: {str(e)}")
        return None

def insert_general_health_check(connection, data, user_id=1):
    """일반건강검진 데이터 입력"""
    try:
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
                urine_protein, urinalysis,
                chest_disease, oral_exam,
                doctor_recommendation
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
                %s
            )
            """

            values = (
                user_id,
                data.get('name'),
                data.get('exam_date'),
                data.get('institution_name'),
                data.get('height'),
                data.get('weight'),
                data.get('bmi'),
                data.get('waist_circumference'),
                data.get('vision_left'),
                data.get('vision_right'),
                data.get('hearing_left'),
                data.get('hearing_right'),
                data.get('blood_pressure_systolic'),
                data.get('blood_pressure_diastolic'),
                data.get('blood_pressure_status'),
                data.get('hemoglobin'),
                data.get('hemoglobin_status'),
                data.get('blood_sugar'),
                data.get('blood_sugar_status'),
                data.get('total_cholesterol'),
                data.get('hdl_cholesterol'),
                data.get('ldl_cholesterol'),
                data.get('triglycerides'),
                data.get('cholesterol_status'),
                data.get('ast'),
                data.get('alt'),
                data.get('gamma_gtp'),
                data.get('liver_status'),
                data.get('creatinine'),
                data.get('egfr'),
                data.get('kidney_status'),
                data.get('urine_protein'),
                data.get('urinalysis'),
                data.get('chest_disease'),
                data.get('oral_exam'),
                data.get('doctor_recommendation')
            )

            cursor.execute(sql, values)
            connection.commit()
            print(f"✅ 일반건강검진 데이터 입력 완료 (ID: {cursor.lastrowid})")
            return cursor.lastrowid

    except Exception as e:
        print(f"❌ 일반건강검진 데이터 입력 실패: {str(e)}")
        connection.rollback()
        return None

def main():
    print("=" * 100)
    print("DOCX 일반건강검진 결과통보서 파싱 및 데이터베이스 입력")
    print("=" * 100)

    # 1. DOCX 파일에서 텍스트 추출
    docx_path = 'CheckUp/일반건강검진_결과통보서.docx'
    text = extract_text_from_docx(docx_path)

    if not text:
        print("❌ 텍스트 추출 실패")
        return

    # 추출된 텍스트 일부 출력 (디버깅용)
    print("\n" + "=" * 100)
    print("추출된 텍스트 (처음 500자)")
    print("=" * 100)
    print(text[:500])
    print("...")

    # 2. 텍스트 파싱
    print("\n" + "=" * 100)
    print("건강검진 데이터 파싱 중...")
    print("=" * 100)

    parsed_data = parse_health_check_data_improved(text)

    print("\n" + "=" * 100)
    print("파싱된 데이터")
    print("=" * 100)
    for key, value in parsed_data.items():
        print(f"  {key}: {value}")

    # 3. 데이터베이스에 입력
    print("\n" + "=" * 100)
    print("데이터베이스에 입력 중...")
    print("=" * 100)

    try:
        connection = pymysql.connect(**DB_CONFIG)
        print("✅ 데이터베이스 연결 성공")

        user_id = 1  # 테스트용 user_id
        result_id = insert_general_health_check(connection, parsed_data, user_id)

        if result_id:
            print("\n" + "=" * 100)
            print(f"✅ 모든 작업이 성공적으로 완료되었습니다! (레코드 ID: {result_id})")
            print("=" * 100)

        connection.close()

    except Exception as e:
        print(f"❌ 데이터베이스 오류: {str(e)}")

if __name__ == '__main__':
    main()
