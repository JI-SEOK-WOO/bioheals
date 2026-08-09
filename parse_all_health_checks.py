# -*- coding: utf-8 -*-
"""
5가지 건강검진 결과통보서 파싱 스크립트
- 일반건강검진_결과통보서.PDF
- 위암_검진_결과통보서.pdf
- 간암_검진_결과통보서.PDF
- 대장암_검진_결과통보서.pdf
- 심뇌혈관질환_위험평가.pdf
"""

import sys
import os
import re
from datetime import datetime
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
    PDF_PROCESSING_AVAILABLE = True
except ImportError:
    PDF_PROCESSING_AVAILABLE = False
    print("⚠️ pdf2image 또는 pytesseract가 설치되지 않았습니다.")

def extract_text_from_pdf(pdf_path):
    """PDF에서 OCR로 텍스트 추출"""
    if not PDF_PROCESSING_AVAILABLE:
        print(f"❌ PDF 처리를 위한 라이브러리가 설치되지 않았습니다.")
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
        return text
    except Exception as e:
        print(f"❌ PDF 처리 오류: {str(e)}")
        return None

def parse_general_health_check(ocr_text):
    """일반건강검진 데이터 파싱"""
    data = {'exam_type': '일반건강검진'}

    # 이름
    name_match = re.search(r'성명[:\s]*([가-힣]{2,4})', ocr_text)
    if name_match:
        data['name'] = name_match.group(1).strip()

    # 검진일
    date_match = re.search(r'검진\s*일[:\s]*(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일', ocr_text)
    if date_match:
        year, month, day = date_match.groups()
        data['exam_date'] = f"{year}-{month.zfill(2)}-{day.zfill(2)}"

    # 검진기관
    inst_match = re.search(r'요양기관명[:\s]*([가-힣\s]+(?:병원|의원|보건소|센터|클리닉))', ocr_text)
    if inst_match:
        data['institution_name'] = inst_match.group(1).strip()

    # 키
    height_match = re.search(r'키.*?(\d{2,3}\.?\d{0,2})\s*cm', ocr_text, re.IGNORECASE)
    if height_match:
        data['height'] = float(height_match.group(1))

    # 몸무게
    weight_match = re.search(r'몸무게.*?(\d{2,3}\.?\d{0,2})\s*kg', ocr_text, re.IGNORECASE)
    if weight_match:
        data['weight'] = float(weight_match.group(1))

    # BMI
    bmi_match = re.search(r'체질량지수.*?(\d{1,2}\.?\d{0,2})', ocr_text, re.IGNORECASE)
    if bmi_match:
        data['bmi'] = float(bmi_match.group(1))

    # 허리둘레
    waist_match = re.search(r'허리\s*둘레.*?(\d{2,3}\.?\d{0,2})\s*cm', ocr_text, re.IGNORECASE)
    if waist_match:
        data['waist_circumference'] = float(waist_match.group(1))

    # 혈압
    bp_match = re.search(r'고혈압.*?(\d{2,3})\s*/\s*(\d{2,3})\s*mmHg', ocr_text, re.IGNORECASE)
    if bp_match:
        data['blood_pressure_systolic'] = int(bp_match.group(1))
        data['blood_pressure_diastolic'] = int(bp_match.group(2))

    # 혈색소
    hb_match = re.search(r'혈색소.*?(\d{1,2}\.?\d{0,2})\s*g/dL', ocr_text, re.IGNORECASE)
    if hb_match:
        data['hemoglobin'] = float(hb_match.group(1))

    # 공복혈당
    sugar_match = re.search(r'공복혈당.*?(\d{2,3})\s*mg/dL', ocr_text, re.IGNORECASE)
    if sugar_match:
        data['blood_sugar'] = int(sugar_match.group(1))

    # 총 콜레스테롤
    chol_match = re.search(r'총\s*콜레스테롤.*?(\d{2,3})', ocr_text, re.IGNORECASE)
    if chol_match:
        data['total_cholesterol'] = int(chol_match.group(1))

    # HDL
    hdl_match = re.search(r'HDL.*?(\d{2,3})', ocr_text, re.IGNORECASE)
    if hdl_match:
        data['hdl_cholesterol'] = int(hdl_match.group(1))

    # LDL
    ldl_match = re.search(r'LDL.*?(\d{2,3})', ocr_text, re.IGNORECASE)
    if ldl_match:
        data['ldl_cholesterol'] = int(ldl_match.group(1))

    # 중성지방
    tg_match = re.search(r'중성지방.*?(\d{2,3})', ocr_text, re.IGNORECASE)
    if tg_match:
        data['triglycerides'] = int(tg_match.group(1))

    # AST
    ast_match = re.search(r'AST.*?(\d{2,3})', ocr_text, re.IGNORECASE)
    if ast_match:
        data['ast'] = int(ast_match.group(1))

    # ALT
    alt_match = re.search(r'ALT.*?(\d{2,3})', ocr_text, re.IGNORECASE)
    if alt_match:
        data['alt'] = int(alt_match.group(1))

    # γGTP
    gtp_match = re.search(r'γ?GTP.*?(\d{2,3})', ocr_text, re.IGNORECASE)
    if gtp_match:
        data['gamma_gtp'] = int(gtp_match.group(1))

    # 크레아티닌
    cr_match = re.search(r'크레아티닌.*?(\d{1,2}\.?\d{0,2})', ocr_text, re.IGNORECASE)
    if cr_match:
        data['creatinine'] = float(cr_match.group(1))

    # eGFR
    egfr_match = re.search(r'e-GFR.*?(\d{2,3})', ocr_text, re.IGNORECASE)
    if egfr_match:
        data['egfr'] = float(egfr_match.group(1))

    # 요단백
    protein_match = re.search(r'요단백[:\s]*(음성|양성)', ocr_text, re.IGNORECASE)
    if protein_match:
        data['urine_protein'] = protein_match.group(1)

    # 흉부질환
    chest_match = re.search(r'흉부.*?질환[:\s]*(정상|이상)', ocr_text, re.IGNORECASE)
    if chest_match:
        data['chest_disease'] = chest_match.group(1)

    return data

def parse_stomach_cancer_check(ocr_text):
    """위암 검진 데이터 파싱"""
    data = {'exam_type': '위암검진'}

    # 이름
    name_match = re.search(r'성명[:\s]*([가-힣]{2,4})', ocr_text)
    if name_match:
        data['name'] = name_match.group(1).strip()

    # 검진일
    date_match = re.search(r'검진\s*일[:\s]*(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일', ocr_text)
    if date_match:
        year, month, day = date_match.groups()
        data['exam_date'] = f"{year}-{month.zfill(2)}-{day.zfill(2)}"

    # 검진기관
    inst_match = re.search(r'요양기관명[:\s]*([가-힣\s]+(?:병원|의원|보건소|센터|클리닉))', ocr_text)
    if inst_match:
        data['institution_name'] = inst_match.group(1).strip()

    # 위내시경 검사 결과
    endoscopy_match = re.search(r'위내시경.*?(정상|이상|의심)', ocr_text, re.IGNORECASE)
    if endoscopy_match:
        data['endoscopy_result'] = endoscopy_match.group(1)

    # 조직검사 여부
    biopsy_match = re.search(r'조직검사[:\s]*(시행|미시행|필요)', ocr_text, re.IGNORECASE)
    if biopsy_match:
        data['biopsy'] = biopsy_match.group(1)

    # 판정
    judgment_match = re.search(r'판정[:\s]*([^\n]{5,100})', ocr_text, re.IGNORECASE)
    if judgment_match:
        data['judgment'] = judgment_match.group(1).strip()[:200]

    return data

def parse_liver_cancer_check(ocr_text):
    """간암 검진 데이터 파싱"""
    data = {'exam_type': '간암검진'}

    # 이름
    name_match = re.search(r'성명[:\s]*([가-힣]{2,4})', ocr_text)
    if name_match:
        data['name'] = name_match.group(1).strip()

    # 검진일
    date_match = re.search(r'검진\s*일[:\s]*(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일', ocr_text)
    if date_match:
        year, month, day = date_match.groups()
        data['exam_date'] = f"{year}-{month.zfill(2)}-{day.zfill(2)}"

    # 검진기관
    inst_match = re.search(r'요양기관명[:\s]*([가-힣\s]+(?:병원|의원|보건소|센터|클리닉))', ocr_text)
    if inst_match:
        data['institution_name'] = inst_match.group(1).strip()

    # 간초음파 검사
    ultrasound_match = re.search(r'간.*?초음파.*?(정상|이상|의심)', ocr_text, re.IGNORECASE)
    if ultrasound_match:
        data['ultrasound_result'] = ultrasound_match.group(1)

    # AFP (알파태아단백)
    afp_match = re.search(r'AFP.*?(\d+\.?\d*)\s*ng/ml', ocr_text, re.IGNORECASE)
    if afp_match:
        data['afp'] = float(afp_match.group(1))

    # 판정
    judgment_match = re.search(r'판정[:\s]*([^\n]{5,100})', ocr_text, re.IGNORECASE)
    if judgment_match:
        data['judgment'] = judgment_match.group(1).strip()[:200]

    return data

def parse_colon_cancer_check(ocr_text):
    """대장암 검진 데이터 파싱"""
    data = {'exam_type': '대장암검진'}

    # 이름
    name_match = re.search(r'성명[:\s]*([가-힣]{2,4})', ocr_text)
    if name_match:
        data['name'] = name_match.group(1).strip()

    # 검진일
    date_match = re.search(r'검진\s*일[:\s]*(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일', ocr_text)
    if date_match:
        year, month, day = date_match.groups()
        data['exam_date'] = f"{year}-{month.zfill(2)}-{day.zfill(2)}"

    # 검진기관
    inst_match = re.search(r'요양기관명[:\s]*([가-힣\s]+(?:병원|의원|보건소|센터|클리닉))', ocr_text)
    if inst_match:
        data['institution_name'] = inst_match.group(1).strip()

    # 분변잠혈검사
    fecal_match = re.search(r'분변잠혈.*?(음성|양성)', ocr_text, re.IGNORECASE)
    if fecal_match:
        data['fecal_occult_blood'] = fecal_match.group(1)

    # 검사 수치
    value_match = re.search(r'(\d+\.?\d*)\s*ng/ml', ocr_text, re.IGNORECASE)
    if value_match:
        data['test_value'] = float(value_match.group(1))

    # 판정
    judgment_match = re.search(r'판정[:\s]*([^\n]{5,100})', ocr_text, re.IGNORECASE)
    if judgment_match:
        data['judgment'] = judgment_match.group(1).strip()[:200]

    return data

def parse_cardiovascular_risk(ocr_text):
    """심뇌혈관질환 위험평가 데이터 파싱"""
    data = {'exam_type': '심뇌혈관질환위험평가'}

    # 이름
    name_match = re.search(r'성명[:\s]*([가-힣]{2,4})', ocr_text)
    if name_match:
        data['name'] = name_match.group(1).strip()

    # 평가일
    date_match = re.search(r'(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일', ocr_text)
    if date_match:
        year, month, day = date_match.groups()
        data['assessment_date'] = f"{year}-{month.zfill(2)}-{day.zfill(2)}"

    # 위험도 점수
    risk_score_match = re.search(r'위험도.*?(\d+\.?\d*)\s*%', ocr_text, re.IGNORECASE)
    if risk_score_match:
        data['risk_score'] = float(risk_score_match.group(1))

    # 위험도 등급
    risk_grade_match = re.search(r'위험도.*?(저위험|중등도위험|고위험)', ocr_text, re.IGNORECASE)
    if risk_grade_match:
        data['risk_grade'] = risk_grade_match.group(1)

    # 혈압
    bp_match = re.search(r'(\d{2,3})mmHg\s*/\s*(\d{2,3})mmHg', ocr_text, re.IGNORECASE)
    if bp_match:
        data['blood_pressure_systolic'] = int(bp_match.group(1))
        data['blood_pressure_diastolic'] = int(bp_match.group(2))

    # 공복혈당
    sugar_match = re.search(r'공복혈당.*?(\d{2,3})\s*mg/dL', ocr_text, re.IGNORECASE)
    if sugar_match:
        data['blood_sugar'] = int(sugar_match.group(1))

    # 총 콜레스테롤
    chol_match = re.search(r'총.*?콜레스테롤.*?(\d{2,3})', ocr_text, re.IGNORECASE)
    if chol_match:
        data['total_cholesterol'] = int(chol_match.group(1))

    # 흡연 여부
    smoking_match = re.search(r'흡연[:\s]*(예|아니오|흡연|비흡연)', ocr_text, re.IGNORECASE)
    if smoking_match:
        data['smoking'] = smoking_match.group(1)

    # 권고사항
    recommendation_match = re.search(r'권고사항[:\s]*([^\n]{10,300})', ocr_text, re.IGNORECASE)
    if recommendation_match:
        data['recommendation'] = recommendation_match.group(1).strip()[:300]

    return data

def main():
    print("=" * 100)
    print("5가지 건강검진 결과통보서 파싱 시작")
    print("=" * 100)

    # PDF 파일 경로
    pdf_files = {
        'general': 'CheckUp/일반건강검진_결과통보서.PDF',
        'stomach': 'CheckUp/위암_검진_결과통보서.pdf',
        'liver': 'CheckUp/간암_검진_결과통보서.PDF',
        'colon': 'CheckUp/대장암_검진_결과통보서.pdf',
        'cardiovascular': 'CheckUp/심뇌혈관질환_위험평가.pdf'
    }

    results = {}

    # 1. 일반건강검진
    print("\n\n" + "=" * 100)
    print("1. 일반건강검진 파싱")
    print("=" * 100)
    ocr_text = extract_text_from_pdf(pdf_files['general'])
    if ocr_text:
        results['general'] = parse_general_health_check(ocr_text)
        print("\n파싱 결과:")
        for key, value in results['general'].items():
            print(f"  {key}: {value}")

    # 2. 위암 검진
    print("\n\n" + "=" * 100)
    print("2. 위암 검진 파싱")
    print("=" * 100)
    ocr_text = extract_text_from_pdf(pdf_files['stomach'])
    if ocr_text:
        results['stomach'] = parse_stomach_cancer_check(ocr_text)
        print("\n파싱 결과:")
        for key, value in results['stomach'].items():
            print(f"  {key}: {value}")

    # 3. 간암 검진
    print("\n\n" + "=" * 100)
    print("3. 간암 검진 파싱")
    print("=" * 100)
    ocr_text = extract_text_from_pdf(pdf_files['liver'])
    if ocr_text:
        results['liver'] = parse_liver_cancer_check(ocr_text)
        print("\n파싱 결과:")
        for key, value in results['liver'].items():
            print(f"  {key}: {value}")

    # 4. 대장암 검진
    print("\n\n" + "=" * 100)
    print("4. 대장암 검진 파싱")
    print("=" * 100)
    ocr_text = extract_text_from_pdf(pdf_files['colon'])
    if ocr_text:
        results['colon'] = parse_colon_cancer_check(ocr_text)
        print("\n파싱 결과:")
        for key, value in results['colon'].items():
            print(f"  {key}: {value}")

    # 5. 심뇌혈관질환 위험평가
    print("\n\n" + "=" * 100)
    print("5. 심뇌혈관질환 위험평가 파싱")
    print("=" * 100)
    ocr_text = extract_text_from_pdf(pdf_files['cardiovascular'])
    if ocr_text:
        results['cardiovascular'] = parse_cardiovascular_risk(ocr_text)
        print("\n파싱 결과:")
        for key, value in results['cardiovascular'].items():
            print(f"  {key}: {value}")

    # 결과를 JSON 파일로 저장
    print("\n\n" + "=" * 100)
    print("결과를 JSON 파일로 저장 중...")
    print("=" * 100)

    with open('health_check_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("✅ 파싱 완료! health_check_results.json 파일에 저장되었습니다.")

    return results

if __name__ == '__main__':
    main()
