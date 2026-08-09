# -*- coding: utf-8 -*-
import sys
import fitz  # PyMuPDF
from PIL import Image
import pytesseract
import re

# Windows 콘솔 인코딩
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

pdf_path = r'C:\Users\Police\BioHeals\BioHeals_정상작동_심평원암센터\CheckUp\일반건강검진_결과통보서.PDF'

print("=" * 80)
print("PDF에서 BMI 값 정확히 찾기")
print("=" * 80)

# 방법 1: PyMuPDF로 텍스트 직접 추출
print("\n[방법 1] PyMuPDF 텍스트 추출")
print("-" * 80)
try:
    doc = fitz.open(pdf_path)
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()

        # "체질량지수" 또는 "BMI" 근처 텍스트 찾기
        if '체질량지수' in text or 'BMI' in text or '비만' in text:
            print(f"\n📄 페이지 {page_num + 1}:")

            # 체질량지수 근처 추출
            for line in text.split('\n'):
                if '체질량지수' in line or 'BMI' in line or ('비만' in line and any(c.isdigit() for c in line)):
                    print(f"  {line}")

            # 숫자 패턴으로 26.X 찾기
            bmi_matches = re.findall(r'26[\.，\s]*\d{1,2}', text)
            if bmi_matches:
                print(f"\n✅ 발견된 26.X 패턴: {bmi_matches}")

    doc.close()
except Exception as e:
    print(f"❌ 오류: {e}")

# 방법 2: PDF를 고해상도 이미지로 변환 후 OCR
print("\n\n[방법 2] 고해상도 이미지 변환 + OCR")
print("-" * 80)
try:
    doc = fitz.open(pdf_path)

    # 첫 번째 페이지만 (건강검진 결과가 있는 페이지)
    for page_num in [0, 1, 2]:  # 처음 3페이지 확인
        if page_num >= len(doc):
            break

        page = doc[page_num]

        # 고해상도로 이미지 변환 (300 DPI)
        mat = fitz.Matrix(3.0, 3.0)  # 3배 확대
        pix = page.get_pixmap(matrix=mat)

        # PIL Image로 변환
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

        # Tesseract OCR 설정 (한글+영어)
        custom_config = r'--oem 3 --psm 6 -l kor+eng'
        ocr_text = pytesseract.image_to_string(img, config=custom_config)

        # "체질량지수" 근처 텍스트 찾기
        if '체질량지수' in ocr_text or 'BMI' in ocr_text:
            print(f"\n📄 페이지 {page_num + 1} OCR 결과:")

            # 체질량지수 주변 3줄 추출
            lines = ocr_text.split('\n')
            for i, line in enumerate(lines):
                if '체질량지수' in line or 'BMI' in line:
                    start = max(0, i - 2)
                    end = min(len(lines), i + 3)
                    context_lines = lines[start:end]
                    print("  " + "\n  ".join(context_lines))

                    # 이 영역에서 26.X 패턴 찾기
                    context_text = '\n'.join(context_lines)
                    bmi_patterns = [
                        r'26[\.，\s]*\d{1,2}',
                        r'2\s*6\s*\.\s*\d{1,2}',
                        r'체질량지수[^\d]*(\d{2}\.\d{1,2})',
                    ]

                    for pattern in bmi_patterns:
                        matches = re.findall(pattern, context_text)
                        if matches:
                            print(f"\n✅ 패턴 '{pattern}' 발견: {matches}")

    doc.close()
except Exception as e:
    print(f"❌ 오류: {e}")

# 방법 3: PDF 특정 영역만 OCR (BMI 영역)
print("\n\n[방법 3] 특정 영역(체질량지수 셀) 집중 OCR")
print("-" * 80)
try:
    doc = fitz.open(pdf_path)
    page = doc[1]  # 2페이지 (상세 결과표)

    # 고해상도 이미지로 변환
    mat = fitz.Matrix(4.0, 4.0)  # 4배 확대
    pix = page.get_pixmap(matrix=mat)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

    # 이미지를 임시 저장
    img.save('temp_page.png')
    print("✅ PDF 페이지를 이미지로 저장: temp_page.png")
    print("   👉 이 이미지를 직접 확인하여 BMI 값이 어떻게 표시되는지 보세요!")

    # 전체 OCR
    custom_config = r'--oem 3 --psm 6 -l kor+eng'
    full_text = pytesseract.image_to_string(img, config=custom_config)

    # "비만" 섹션 찾기
    if '비만' in full_text or '체질량지수' in full_text:
        print("\n'비만/체질량지수' 섹션 발견:")
        lines = full_text.split('\n')
        for i, line in enumerate(lines):
            if '비만' in line or '체질량지수' in line:
                print(f"  [{i}] {line}")

                # 다음 5줄도 출력
                for j in range(1, 6):
                    if i + j < len(lines):
                        print(f"  [{i+j}] {lines[i+j]}")

    doc.close()

except Exception as e:
    print(f"❌ 오류: {e}")

print("\n" + "=" * 80)
print("분석 완료")
print("=" * 80)
