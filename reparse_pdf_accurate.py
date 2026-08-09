# -*- coding: utf-8 -*-
"""
PDF 재파싱 및 정확한 값 확인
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
            page_text = pytesseract.image_to_string(image, lang='kor+eng')
            text += f"\n\n===== 페이지 {i+1} =====\n\n"
            text += page_text

        print(f"✅ 텍스트 추출 완료 (총 {len(text)} 글자)")
        return text
    except Exception as e:
        print(f"❌ PDF 처리 오류: {str(e)}")
        return None

def main():
    print("=" * 100)
    print("PDF 재파싱 - 정확한 값 확인")
    print("=" * 100)

    pdf_path = 'CheckUp/일반건강검진_결과통보서.PDF'
    text = extract_text_from_pdf(pdf_path)

    if not text:
        print("❌ 텍스트 추출 실패")
        return

    # 전체 텍스트 출력
    print("\n" + "=" * 100)
    print("추출된 전체 텍스트")
    print("=" * 100)
    print(text)

    # 키/몸무게 패턴 찾기
    print("\n" + "=" * 100)
    print("키/몸무게 패턴 검색")
    print("=" * 100)

    # 다양한 패턴으로 검색
    height_patterns = [
        r'키[:\s]*(\d{2,3}\.?\d{0,2})\s*cm',
        r'신장[:\s]*(\d{2,3}\.?\d{0,2})\s*cm',
        r'(\d{2,3}\.\d)\s*cm',
        r'(\d{2,3}\.?\d{0,2})\s*/\s*(\d{2,3}\.?\d{0,2})',  # 172.6 / 78.1 형태
    ]

    print("\n[키 검색 결과]")
    for pattern in height_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            print(f"  패턴 '{pattern}': {matches}")

    weight_patterns = [
        r'몸무게[:\s]*(\d{2,3}\.?\d{0,2})\s*kg',
        r'체중[:\s]*(\d{2,3}\.?\d{0,2})\s*kg',
        r'(\d{2,3}\.\d)\s*kg',
    ]

    print("\n[몸무게 검색 결과]")
    for pattern in weight_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            print(f"  패턴 '{pattern}': {matches}")

    # 172.6, 78.1 직접 검색
    print("\n[172.6, 78.1 직접 검색]")
    if '172.6' in text:
        print("✅ 172.6 발견")
        # 주변 텍스트 출력
        idx = text.find('172.6')
        context = text[max(0, idx-50):min(len(text), idx+50)]
        print(f"  컨텍스트: ...{context}...")

    if '78.1' in text:
        print("✅ 78.1 발견")
        idx = text.find('78.1')
        context = text[max(0, idx-50):min(len(text), idx+50)]
        print(f"  컨텍스트: ...{context}...")

    # BMI 계산
    print("\n" + "=" * 100)
    print("정확한 값으로 BMI 계산")
    print("=" * 100)

    height = 172.6
    weight = 78.1
    bmi = weight / ((height / 100) ** 2)

    print(f"  키: {height} cm")
    print(f"  몸무게: {weight} kg")
    print(f"  BMI: {bmi:.2f}")

    if bmi >= 25:
        status = "비만"
    elif bmi >= 23:
        status = "과체중"
    elif bmi >= 18.5:
        status = "정상"
    else:
        status = "저체중"

    print(f"  BMI 상태: {status}")

if __name__ == '__main__':
    main()
