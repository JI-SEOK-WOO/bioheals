# -*- coding: utf-8 -*-
"""
개선된 건강검진 파싱 및 데이터베이스 입력
- DOCX/PDF 파일 지원
- JSON lab_details 포함
"""

import sys
import os
import pymysql
import json

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

try:
    from pdf2image import convert_from_bytes
    import pytesseract
    # Tesseract 경로 설정 (Windows)
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

try:
    from docx import Document
    import zipfile
    from PIL import Image
    import io
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

from parse_health_check_enhanced import parse_health_check_enhanced

# 데이터베이스 연결 정보
DB_CONFIG = {
    'host': 'my8003.gabiadb.com',
    'port': 3306,
    'user': 'bioheals',
    'password': 'qkektks94@g',
    'database': 'bioheals',
    'charset': 'utf8mb4'
}

def extract_text_from_pdf(pdf_path):
    """PDF에서 OCR로 텍스트 추출"""
    if not OCR_AVAILABLE:
        print("❌ OCR을 사용할 수 없습니다.")
        return None

    try:
        print(f"\n📄 PDF 처리 중: {pdf_path}")
        with open(pdf_path, 'rb') as f:
            file_bytes = f.read()

        images = convert_from_bytes(file_bytes)
        text = ""
        for i, image in enumerate(images):
            print(f"  - 페이지 {i+1}/{len(images)} OCR 처리 중...")
            text += pytesseract.image_to_string(image, lang='kor+eng') + "\n"

        print(f"✅ 텍스트 추출 완료 (총 {len(text)} 글자)")
        return text
    except Exception as e:
        print(f"❌ PDF 처리 오류: {str(e)}")
        return None

def extract_images_from_docx(docx_path):
    """DOCX 파일에서 이미지 추출"""
    images = []
    try:
        with zipfile.ZipFile(docx_path, 'r') as zip_ref:
            for file in zip_ref.namelist():
                if file.startswith('word/media/'):
                    print(f"  이미지 발견: {file}")
                    image_data = zip_ref.read(file)
                    image = Image.open(io.BytesIO(image_data))
                    images.append(image)
    except Exception as e:
        print(f"이미지 추출 오류: {str(e)}")
    return images

def extract_text_from_docx(docx_path):
    """DOCX에서 텍스트 추출 (텍스트 + OCR)"""
    if not DOCX_AVAILABLE or not OCR_AVAILABLE:
        print("❌ DOCX/OCR 처리를 사용할 수 없습니다.")
        return None

    try:
        print(f"\n📄 DOCX 처리 중: {docx_path}")

        # 1. 일반 텍스트 추출
        doc = Document(docx_path)
        text = ""

        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"

        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += cell.text + " "
                text += "\n"

        print(f"  텍스트 추출: {len(text)} 글자")

        # 2. 이미지에서 OCR
        images = extract_images_from_docx(docx_path)

        if images:
            print(f"\n  {len(images)}개의 이미지 발견. OCR 처리 중...")
            for i, image in enumerate(images):
                print(f"    - 이미지 {i+1}/{len(images)} OCR 처리 중...")
                ocr_text = pytesseract.image_to_string(image, lang='kor+eng')
                text += "\n" + ocr_text

        print(f"✅ 최종 텍스트: {len(text)} 글자")
        return text

    except Exception as e:
        print(f"❌ DOCX 처리 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def insert_general_health_check_enhanced(connection, data, user_id=1):
    """개선된 일반건강검진 데이터 입력 (JSON 포함)"""
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO general_health_check (
                user_id, name, exam_date, institution_name, resident_number,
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
                doctor_recommendation,
                lab_details
            ) VALUES (
                %s, %s, %s, %s, %s,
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
                %s
            )
            """

            values = (
                user_id,
                data.get('name'),
                data.get('exam_date'),
                data.get('institution_name'),
                data.get('resident_number'),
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
                data.get('doctor_recommendation'),
                data.get('lab_details_json')
            )

            cursor.execute(sql, values)
            connection.commit()
            print(f"✅ 일반건강검진 데이터 입력 완료 (ID: {cursor.lastrowid})")
            return cursor.lastrowid

    except Exception as e:
        print(f"❌ 일반건강검진 데이터 입력 실패: {str(e)}")
        import traceback
        traceback.print_exc()
        connection.rollback()
        return None

def main():
    print("=" * 100)
    print("개선된 건강검진 파싱 및 데이터베이스 입력")
    print("=" * 100)

    # 파일 선택
    files = [
        ('DOCX', 'CheckUp/일반건강검진_결과통보서.docx'),
        ('PDF', 'CheckUp/일반건강검진_결과통보서.PDF')
    ]

    for file_type, file_path in files:
        if not os.path.exists(file_path):
            print(f"\n⚠️ {file_path} 파일이 존재하지 않습니다.")
            continue

        print(f"\n{'=' * 100}")
        print(f"{file_type} 파일 처리: {file_path}")
        print("=" * 100)

        # 1. 텍스트 추출
        if file_type == 'DOCX':
            text = extract_text_from_docx(file_path)
        else:
            text = extract_text_from_pdf(file_path)

        if not text or len(text) < 100:
            print(f"❌ 텍스트 추출 실패 또는 내용이 너무 적습니다 ({len(text) if text else 0} 글자)")
            continue

        # 2. 텍스트 파싱
        print("\n" + "=" * 100)
        print("건강검진 데이터 파싱 중...")
        print("=" * 100)

        parsed_data = parse_health_check_enhanced(text)

        print("\n" + "=" * 100)
        print("파싱된 주요 데이터")
        print("=" * 100)
        important_keys = ['name', 'exam_date', 'resident_number', 'bmi', 'blood_pressure_systolic',
                          'blood_pressure_diastolic', 'blood_sugar', 'total_cholesterol']
        for key in important_keys:
            if key in parsed_data:
                print(f"  {key}: {parsed_data[key]}")

        # 3. 데이터베이스에 입력
        print("\n" + "=" * 100)
        print("데이터베이스에 입력 중...")
        print("=" * 100)

        try:
            connection = pymysql.connect(**DB_CONFIG)
            print("✅ 데이터베이스 연결 성공")

            user_id = 1  # 테스트용 user_id
            result_id = insert_general_health_check_enhanced(connection, parsed_data, user_id)

            if result_id:
                print("\n" + "=" * 100)
                print(f"✅ {file_type} 파일 처리 완료! (레코드 ID: {result_id})")
                print("=" * 100)

            connection.close()

        except Exception as e:
            print(f"❌ 데이터베이스 오류: {str(e)}")

        print("\n")

if __name__ == '__main__':
    main()
