# -*- coding: utf-8 -*-
"""
PDF에서 허리둘레 값 정밀 추출
"""

import sys
import re

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

try:
    from pdf2image import convert_from_bytes
    import pytesseract
    from PIL import Image
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

pdf_path = 'CheckUp/일반건강검진_결과통보서.PDF'

with open(pdf_path, 'rb') as f:
    file_bytes = f.read()

images = convert_from_bytes(file_bytes, dpi=400)  # 더 높은 해상도

print("페이지 2 정밀 OCR (허리둘레 영역)")
print("=" * 100)

# 페이지 2만 처리
if len(images) >= 2:
    page2 = images[1]

    # 전체 텍스트
    full_text = pytesseract.image_to_string(page2, lang='kor+eng', config='--psm 6')

    # 허리둘레 관련 라인 찾기
    lines = full_text.split('\n')

    for i, line in enumerate(lines):
        # BMI 라인부터 시력 라인까지 출력
        if '체질량지수' in line or '6973' in line:
            print(f"\n[BMI 영역부터 10줄]")
            for j in range(i, min(i+10, len(lines))):
                print(f"{j}: {lines[j]}")

        if '허리' in line:
            print(f"\n[허리 관련 라인]")
            print(f"이전 3줄:")
            for j in range(max(0, i-3), i):
                print(f"  {lines[j]}")
            print(f"현재: {line}")
            print(f"다음 3줄:")
            for j in range(i+1, min(i+4, len(lines))):
                print(f"  {lines[j]}")

    # 숫자만 추출 (80~110 범위)
    print("\n" + "=" * 100)
    print("80~110 범위 숫자 검색")
    print("=" * 100)

    # BMI 다음 영역에서 검색
    bmi_idx = full_text.find('체질량지수')
    if bmi_idx < 0:
        bmi_idx = full_text.find('6973')

    if bmi_idx > 0:
        search_text = full_text[bmi_idx:bmi_idx+300]
        print(f"검색 영역:\n{search_text}\n")

        # 80~110 사이 2-3자리 숫자
        numbers = re.findall(r'\b(\d{2,3})\b', search_text)
        print(f"발견된 모든 숫자: {numbers}")

        waist_candidates = [n for n in numbers if 80 <= int(n) <= 110]
        print(f"허리둘레 후보 (80~110): {waist_candidates}")

        # 혈압 값 제외 (147, 104)
        waist_candidates = [n for n in waist_candidates if n not in ['147', '104']]
        print(f"혈압 제외 후: {waist_candidates}")
