# -*- coding: utf-8 -*-
"""
건강보험공단 PDF를 직접 파싱해서 결과 확인
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

from paddleocr import PaddleOCR
import numpy as np
from pdf2image import convert_from_path
from parse_health_check_improved_v3 import parse_health_check_data_improved

# PaddleOCR 초기화
print("🔧 PaddleOCR 초기화 중... (처음 한 번만 느릴 수 있습니다)")
ocr = PaddleOCR(use_textline_orientation=True, lang='korean')
print("✅ PaddleOCR 초기화 완료")

pdf_path = r"C:\Users\Police\BioHeals\BioHeals_정상작동_심평원암센터\CheckUp\건강보험공단_건강검진결과서.pdf"

print("=" * 80)
print("PDF 파싱 테스트 시작")
print("=" * 80)

# PDF → 이미지 → OCR
images = convert_from_path(pdf_path, dpi=300)
ocr_text = ""
for i, image in enumerate(images):
    print(f"페이지 {i+1} OCR 중...")
    img_array = np.array(image)
    results = ocr.ocr(img_array, cls=True)
    text_lines = []
    if results and results[0]:
        for line in results[0]:
            if line and len(line) >= 2:
                text_lines.append(line[1][0])
    text = "\n".join(text_lines)
    ocr_text += f"\n\n[페이지 {i+1}]\n{text}"

print("\n" + "=" * 80)
print("파싱 시작")
print("=" * 80)

# 파싱
health_data = parse_health_check_data_improved(ocr_text)

print("\n" + "=" * 80)
print("✅ 파싱 완료 - 결과:")
print("=" * 80)

import json
print(json.dumps(health_data, ensure_ascii=False, indent=2))

print("\n" + "=" * 80)
print("주요 필드:")
print("=" * 80)
print(f"혈압: {health_data.get('blood_pressure_systolic')}/{health_data.get('blood_pressure_diastolic')}")
print(f"공복혈당: {health_data.get('blood_sugar')}")
print(f"BMI: {health_data.get('bmi')}")
print(f"총 콜레스테롤: {health_data.get('total_cholesterol')}")
print(f"검진일: {health_data.get('exam_date')}")
