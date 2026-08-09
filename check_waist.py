# -*- coding: utf-8 -*-
"""
허리둘레 값 확인
"""

import sys
import re

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

try:
    from pdf2image import convert_from_bytes
    import pytesseract
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

def extract_text_from_pdf(pdf_path):
    """PDF에서 OCR로 텍스트 추출"""
    if not OCR_AVAILABLE:
        return None

    try:
        with open(pdf_path, 'rb') as f:
            file_bytes = f.read()

        images = convert_from_bytes(file_bytes)
        text = ""
        for i, image in enumerate(images):
            page_text = pytesseract.image_to_string(image, lang='kor+eng')
            text += f"\n===== 페이지 {i+1} =====\n{page_text}"

        return text
    except Exception as e:
        print(f"❌ 오류: {str(e)}")
        return None

# PDF 파싱
pdf_path = 'CheckUp/일반건강검진_결과통보서.PDF'
text = extract_text_from_pdf(pdf_path)

if text:
    print("=" * 100)
    print("허리둘레 관련 텍스트 검색")
    print("=" * 100)

    # 허리 관련 패턴 검색
    lines = text.split('\n')
    for i, line in enumerate(lines):
        if '허리' in line or '둘레' in line or '복부비만' in line:
            print(f"\n라인 {i}: {line}")
            # 주변 라인도 출력
            if i > 0:
                print(f"이전: {lines[i-1]}")
            if i < len(lines) - 1:
                print(f"다음: {lines[i+1]}")

    # 숫자 패턴 검색 (80~120 범위)
    print("\n" + "=" * 100)
    print("80~120 범위의 숫자 검색 (허리둘레 추정)")
    print("=" * 100)

    # 페이지 2에서 BMI 다음 줄 찾기
    page2_idx = text.find("===== 페이지 2 =====")
    if page2_idx > 0:
        page2_text = text[page2_idx:page2_idx+2000]

        # BMI 다음에 나오는 숫자 찾기
        bmi_idx = page2_text.find("6973")  # BMI가 6973으로 OCR됨
        if bmi_idx > 0:
            search_area = page2_text[bmi_idx:bmi_idx+500]
            print("\nBMI 다음 영역:")
            print(search_area[:300])

            # 80~120 범위 숫자 찾기
            numbers = re.findall(r'\b(\d{2,3})\b', search_area)
            print(f"\n발견된 숫자들: {numbers}")

            # 90 이상인 숫자 (복부비만 기준)
            over_90 = [n for n in numbers if int(n) >= 90 and int(n) <= 120]
            print(f"90~120 범위 숫자: {over_90}")
