# -*- coding: utf-8 -*-
from paddleocr import PaddleOCR
import numpy as np
from PIL import Image
from pdf2image import convert_from_path
from parse_health_check_improved_v3 import parse_health_check_data_improved
import sys

# PaddleOCR 초기화
print("🔧 PaddleOCR 초기화 중... (처음 한 번만 느릴 수 있습니다)")
ocr = PaddleOCR(use_textline_orientation=True, lang='korean')
print("✅ PaddleOCR 초기화 완료")

# PDF 파일 경로
pdf_path = r'C:\Users\Police\BioHeals\BioHeals_정상작동_심평원암센터\CheckUp\건강보험공단_건강검진결과서.pdf'

print("=" * 100)
print("🔍 건강검진 결과서 OCR 테스트")
print("=" * 100)
print(f"📄 파일: {pdf_path}\n")

try:
    # PDF를 이미지로 변환
    print("📷 PDF를 이미지로 변환 중...")
    images = convert_from_path(pdf_path, dpi=300)
    print(f"✅ {len(images)}페이지 변환 완료\n")

    # OCR 추출
    print("🔍 OCR 텍스트 추출 중...")
    ocr_text = ""
    for i, image in enumerate(images):
        print(f"   - 페이지 {i+1} 추출 중...")
        img_array = np.array(image)
        results = ocr.ocr(img_array, cls=True)
        text_lines = []
        if results and results[0]:
            for line in results[0]:
                if line and len(line) >= 2:
                    text_lines.append(line[1][0])
        page_text = "\n".join(text_lines)
        ocr_text += page_text + "\n\n"

    print(f"✅ OCR 추출 완료 (총 {len(ocr_text)} 글자)\n")

    # OCR 원본 텍스트 일부 출력
    print("=" * 100)
    print("📝 OCR 원본 텍스트 (처음 2000자)")
    print("=" * 100)
    print(ocr_text[:2000])
    print("=" * 100)
    print()

    # 파싱 테스트
    print("🔍 건강검진 데이터 파싱 중...")
    health_data = parse_health_check_data_improved(ocr_text)

    print("\n" + "=" * 100)
    print("📊 파싱 결과")
    print("=" * 100)

    # 주요 항목 출력
    print(f"\n[기본 정보]")
    print(f"  검진일: {health_data.get('exam_date', '없음')}")
    print(f"  검진기관: {health_data.get('institution_name', '없음')}")

    print(f"\n[체격검사]")
    print(f"  키: {health_data.get('height', '없음')} cm")
    print(f"  몸무게: {health_data.get('weight', '없음')} kg")
    print(f"  BMI: {health_data.get('bmi', '없음')}")
    print(f"  허리둘레: {health_data.get('waist_circumference', '없음')} cm")

    print(f"\n[혈압] ⭐ 중요!")
    print(f"  수축기: {health_data.get('blood_pressure_systolic', '없음')} mmHg")
    print(f"  이완기: {health_data.get('blood_pressure_diastolic', '없음')} mmHg")
    print(f"  상태: {health_data.get('blood_pressure_status', '없음')}")

    print(f"\n[당뇨병]")
    print(f"  공복혈당: {health_data.get('blood_sugar', '없음')} mg/dL")
    print(f"  상태: {health_data.get('blood_sugar_status', '없음')}")

    print(f"\n[빈혈]")
    print(f"  혈색소: {health_data.get('hemoglobin', '없음')} g/dL")
    print(f"  상태: {health_data.get('hemoglobin_status', '없음')}")

    print(f"\n[이상지질혈증]")
    print(f"  총 콜레스테롤: {health_data.get('total_cholesterol', '없음')} mg/dL")
    print(f"  HDL: {health_data.get('hdl_cholesterol', '없음')} mg/dL")
    print(f"  LDL: {health_data.get('ldl_cholesterol', '없음')} mg/dL")
    print(f"  중성지방: {health_data.get('triglycerides', '없음')} mg/dL")

    print(f"\n[신장질환]")
    print(f"  크레아티닌: {health_data.get('creatinine', '없음')} mg/dL")
    print(f"  eGFR: {health_data.get('egfr', '없음')} mL/min/1.73m²")

    print(f"\n[간장질환]")
    print(f"  AST: {health_data.get('ast', '없음')} IU/L")
    print(f"  ALT: {health_data.get('alt', '없음')} IU/L")
    print(f"  γGTP: {health_data.get('gamma_gtp', '없음')} IU/L")

    print("\n" + "=" * 100)

    # 혈압이 147/104가 맞는지 확인
    systolic = health_data.get('blood_pressure_systolic')
    diastolic = health_data.get('blood_pressure_diastolic')

    if systolic == 147 and diastolic == 104:
        print("✅ 혈압 파싱 성공: 147/104 (고혈압)")
    else:
        print(f"❌ 혈압 파싱 실패: {systolic}/{diastolic}")
        print("   예상: 147/104")
        print("\n🔍 OCR 텍스트에서 '혈압' 관련 부분 검색:")
        for i, line in enumerate(ocr_text.split('\n')):
            if '혈압' in line or '147' in line or '104' in line:
                print(f"   Line {i}: {line}")

except Exception as e:
    print(f"❌ 오류 발생: {str(e)}")
    import traceback
    traceback.print_exc()
