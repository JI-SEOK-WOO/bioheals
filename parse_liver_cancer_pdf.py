# -*- coding: utf-8 -*-
"""
간암 검진 결과통보서 PDF 파싱 - 전문의 판독 결과 추출
"""

import sys
import pytesseract
from pdf2image import convert_from_path
import re

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

def parse_liver_cancer_pdf(pdf_path):
    """간암 검진 결과 PDF 파싱"""

    print("=" * 100)
    print("간암 검진 결과통보서 파싱")
    print("=" * 100)

    # PDF를 이미지로 변환
    print(f"\nPDF 로딩: {pdf_path}")
    images = convert_from_path(pdf_path, dpi=400)
    print(f"총 {len(images)} 페이지")

    full_text = ""

    for i, image in enumerate(images, 1):
        print(f"\n페이지 {i} OCR 처리 중...")
        text = pytesseract.image_to_string(image, lang='kor+eng')
        full_text += f"\n\n=== 페이지 {i} ===\n{text}"

    # 텍스트 파일로 저장
    with open('liver_cancer_ocr_result.txt', 'w', encoding='utf-8') as f:
        f.write(full_text)

    print("\n✅ OCR 결과 저장: liver_cancer_ocr_result.txt")

    # 주요 정보 추출
    print("\n" + "=" * 100)
    print("주요 정보 추출")
    print("=" * 100)

    data = {}

    # 이름
    name_pattern = r'성\s*명[:\s]*([가-힣]+)'
    name_match = re.search(name_pattern, full_text)
    if name_match:
        data['name'] = name_match.group(1)
        print(f"이름: {data['name']}")

    # 검진일
    date_pattern = r'검진일자?[:\s]*(\d{4})[년.-]?\s*(\d{1,2})[월.-]?\s*(\d{1,2})'
    date_match = re.search(date_pattern, full_text)
    if date_match:
        data['exam_date'] = f"{date_match.group(1)}-{date_match.group(2).zfill(2)}-{date_match.group(3).zfill(2)}"
        print(f"검진일: {data['exam_date']}")

    # 검진기관
    institution_pattern = r'검진기관[:\s]*([^\n]+)'
    institution_match = re.search(institution_pattern, full_text)
    if institution_match:
        data['institution'] = institution_match.group(1).strip()
        print(f"검진기관: {data['institution']}")

    # 간초음파 결과
    ultrasound_pattern = r'간\s*초\s*음\s*파[:\s]*([^\n]+)'
    ultrasound_match = re.search(ultrasound_pattern, full_text)
    if ultrasound_match:
        data['ultrasound_result'] = ultrasound_match.group(1).strip()
        print(f"간초음파: {data['ultrasound_result']}")

    # AFP (알파태아단백) 수치
    afp_pattern = r'AFP[:\s]*([0-9.]+)\s*(?:ng/mL)?'
    afp_match = re.search(afp_pattern, full_text, re.IGNORECASE)
    if afp_match:
        data['afp'] = float(afp_match.group(1))
        print(f"AFP: {data['afp']} ng/mL")

    # 판정
    judgment_pattern = r'판\s*정[:\s]*([^\n]+)'
    judgment_match = re.search(judgment_pattern, full_text)
    if judgment_match:
        data['judgment'] = judgment_match.group(1).strip()
        print(f"판정: {data['judgment']}")

    # 의사 소견
    doctor_pattern = r'의사\s*소견[:\s]*([^\n]+(?:\n(?!.*:)[^\n]+)*)'
    doctor_match = re.search(doctor_pattern, full_text)
    if doctor_match:
        data['doctor_opinion'] = doctor_match.group(1).strip()
        print(f"\n의사 소견:\n{data['doctor_opinion']}")

    return data, full_text

if __name__ == '__main__':
    pdf_path = r'CheckUp\간암_검진_결과통보서.PDF'
    data, full_text = parse_liver_cancer_pdf(pdf_path)

    print("\n" + "=" * 100)
    print("전체 OCR 텍스트 (처음 500자)")
    print("=" * 100)
    print(full_text[:500])
