# -*- coding: utf-8 -*-
from paddleocr import PaddleOCR
import numpy as np
from PIL import Image
from pdf2image import convert_from_path
import os
from parse_health_check_improved_v3 import parse_health_check_data_improved

# PaddleOCR 초기화
print("🔧 PaddleOCR 초기화 중... (처음 한 번만 느릴 수 있습니다)")
ocr = PaddleOCR(use_textline_orientation=True, lang='korean')
print("✅ PaddleOCR 초기화 완료")

def extract_text_from_pdf(pdf_path):
    """PDF에서 텍스트 추출"""
    try:
        # PDF를 이미지로 변환
        images = convert_from_path(pdf_path, dpi=300)

        # 각 페이지에서 OCR 수행
        full_text = ""
        for i, image in enumerate(images):
            print(f"페이지 {i+1} OCR 처리 중...")
            img_array = np.array(image)
            results = ocr.ocr(img_array, cls=True)
            text_lines = []
            if results and results[0]:
                for line in results[0]:
                    if line and len(line) >= 2:
                        text_lines.append(line[1][0])
            text = "\n".join(text_lines)
            full_text += f"\n\n[페이지 {i+1}]\n{text}"

        return full_text
    except Exception as e:
        print(f"OCR 실패: {str(e)}")
        return None

# 테스트
pdf_path = r"C:\Users\Police\BioHeals\BioHeals_정상작동_심평원암센터\CheckUp\건강보험공단_건강검진결과서.pdf"

if os.path.exists(pdf_path):
    print("=" * 80)
    print("PDF OCR 추출 시작...")
    print("=" * 80)

    ocr_text = extract_text_from_pdf(pdf_path)

    if ocr_text:
        print("\n" + "=" * 80)
        print("OCR 추출 완료 - 혈압 관련 부분 확인")
        print("=" * 80)

        # 혈압 관련 부분만 출력
        lines = ocr_text.split('\n')
        for i, line in enumerate(lines):
            if '혈압' in line or '고혈압' in line or 'mmHg' in line:
                # 전후 3줄씩 출력
                start = max(0, i-3)
                end = min(len(lines), i+4)
                print("\n".join(lines[start:end]))
                print("-" * 40)

        print("\n" + "=" * 80)
        print("파싱 시작...")
        print("=" * 80)

        # 파싱 실행
        health_data = parse_health_check_data_improved(ocr_text)

        print("\n" + "=" * 80)
        print("파싱 결과 - 혈압 데이터")
        print("=" * 80)

        if 'blood_pressure_systolic' in health_data:
            print(f"✅ 수축기 혈압: {health_data['blood_pressure_systolic']} mmHg")
            print(f"✅ 이완기 혈압: {health_data['blood_pressure_diastolic']} mmHg")
            print(f"✅ 혈압 상태: {health_data.get('blood_pressure_status', 'N/A')}")
        else:
            print("❌ 혈압 데이터를 찾을 수 없습니다.")

        print("\n전체 파싱 데이터:")
        for key, value in health_data.items():
            print(f"  {key}: {value}")
else:
    print(f"PDF 파일을 찾을 수 없습니다: {pdf_path}")
