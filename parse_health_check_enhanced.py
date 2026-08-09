# -*- coding: utf-8 -*-
"""
개선된 건강검진 파싱 스크립트
- 상세 정보 추출 (값, 참고치, 단위, 상태)
- JSON 형식으로 lab_details 생성
- 의사 소견 상세 파싱
"""

import re
import json
from datetime import datetime
import sys

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

def parse_health_check_enhanced(ocr_text):
    """
    개선된 건강검진 데이터 파싱
    - 기본 컬럼 + lab_details JSON 생성
    """
    data = {
        'exam_type': '일반건강검진',
        'lab_details': {}
    }

    print("[INFO] 개선된 건강검진 파싱 시작")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 1. 기본 정보
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 이름
    name_patterns = [
        r'성명[:\s]*([가-힣]{2,4})',
        r'명\s+([가-힣]{2,4})',
        r'([가-힣]{2,4})\s*님'
    ]
    for pattern in name_patterns:
        match = re.search(pattern, ocr_text)
        if match:
            data['name'] = match.group(1).strip()
            print(f"✅ 이름: {data['name']}")
            break

    # 검진일
    date_patterns = [
        r'검진\s*일[:\s]*(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일',
        r'(\d{4})\s*년\s*(\d{1,2})\s*월\s*(\d{1,2})\s*일',
        r'(\d{4})-(\d{2})-(\d{2})',
        r'(\d{4})\.(\d{2})\.(\d{2})'
    ]
    for pattern in date_patterns:
        match = re.search(pattern, ocr_text)
        if match:
            year, month, day = match.groups()
            data['exam_date'] = f"{year}-{month.zfill(2)}-{day.zfill(2)}"
            print(f"✅ 검진일: {data['exam_date']}")
            break

    # 검진기관
    inst_patterns = [
        r'요양기관명[:\s]*([가-힣\s]+(?:병원|의원|보건소|센터|클리닉))',
        r'기관명[:\s]*([가-힣\s]+(?:병원|의원|보건소|센터|클리닉))'
    ]
    for pattern in inst_patterns:
        match = re.search(pattern, ocr_text)
        if match:
            data['institution_name'] = re.sub(r'\s+', ' ', match.group(1).strip())
            print(f"✅ 검진기관: {data['institution_name']}")
            break

    # 주민번호
    resident_patterns = [
        r'(\d{6}-\d\*{6})',
        r'주민번호[:\s]*(\d{6}-\d\*{6})'
    ]
    for pattern in resident_patterns:
        match = re.search(pattern, ocr_text)
        if match:
            data['resident_number'] = match.group(1)
            print(f"✅ 주민번호: {data['resident_number']}")
            break

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 2. 신체계측 (상세 정보 포함)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 키
    height_match = re.search(r'키.*?(\d{2,3}\.?\d{0,2})\s*cm', ocr_text, re.IGNORECASE)
    if height_match:
        data['height'] = float(height_match.group(1))
        data['lab_details']['height'] = {
            'value': data['height'],
            'unit': 'cm'
        }
        print(f"✅ 키: {data['height']} cm")

    # 몸무게
    weight_match = re.search(r'(?:몸무게|체중).*?(\d{2,3}\.?\d{0,2})\s*kg', ocr_text, re.IGNORECASE)
    if weight_match:
        data['weight'] = float(weight_match.group(1))
        data['lab_details']['weight'] = {
            'value': data['weight'],
            'unit': 'kg'
        }
        print(f"✅ 몸무게: {data['weight']} kg")

    # BMI
    bmi_match = re.search(r'체질량지수.*?(\d{1,2}\.?\d{0,2})', ocr_text, re.IGNORECASE)
    if bmi_match:
        bmi_value = float(bmi_match.group(1))
        if bmi_value < 100:  # 오류 필터링
            data['bmi'] = bmi_value
            # BMI 상태 판정
            if bmi_value >= 25:
                status = '비만'
            elif bmi_value >= 23:
                status = '과체중'
            elif bmi_value >= 18.5:
                status = '정상'
            else:
                status = '저체중'

            data['lab_details']['bmi'] = {
                'value': data['bmi'],
                'unit': 'kg/m²',
                'range': '18.5~22.9 정상, 23~24.9 과체중, ≥25 비만',
                'status': status
            }
            print(f"✅ BMI: {data['bmi']} ({status})")

    # 허리둘레
    waist_match = re.search(r'허리\s*둘레.*?(\d{2,3}\.?\d{0,2})\s*cm', ocr_text, re.IGNORECASE)
    if waist_match:
        waist_value = float(waist_match.group(1))
        data['waist_circumference'] = waist_value

        # 성별에 따른 판정 (일단 남성 기준)
        status = '복부비만' if waist_value >= 90 else '정상'

        data['lab_details']['waist_circumference'] = {
            'value': waist_value,
            'unit': 'cm',
            'range': '남 <90, 여 <85',
            'status': status
        }
        print(f"✅ 허리둘레: {waist_value} cm ({status})")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 3. 시력/청력
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 시력
    vision_match = re.search(r'시력.*?(\d\.?\d{0,2})\s*/\s*(\d\.?\d{0,2})', ocr_text, re.IGNORECASE)
    if vision_match:
        data['vision_left'] = vision_match.group(1)
        data['vision_right'] = vision_match.group(2)
        data['lab_details']['vision'] = {
            'left': data['vision_left'],
            'right': data['vision_right']
        }
        print(f"✅ 시력: {data['vision_left']}/{data['vision_right']}")

    # 청력
    hearing_match = re.search(r'청력.*?(정상|이상)\s*/\s*(정상|이상)', ocr_text, re.IGNORECASE)
    if hearing_match:
        data['hearing_left'] = hearing_match.group(1)
        data['hearing_right'] = hearing_match.group(2)
        data['lab_details']['hearing'] = {
            'left': data['hearing_left'],
            'right': data['hearing_right']
        }
        print(f"✅ 청력: {data['hearing_left']}/{data['hearing_right']}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 4. 혈압
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    bp_match = re.search(r'고혈압.*?(\d{2,3})\s*/\s*(\d{2,3})\s*mmHg', ocr_text, re.IGNORECASE)
    if bp_match:
        systolic = int(bp_match.group(1))
        diastolic = int(bp_match.group(2))

        data['blood_pressure_systolic'] = systolic
        data['blood_pressure_diastolic'] = diastolic

        # 혈압 상태 판정
        if systolic >= 140 or diastolic >= 90:
            status = '고혈압'
        elif systolic >= 130 or diastolic >= 85:
            status = '주의'
        else:
            status = '정상'

        data['blood_pressure_status'] = status
        data['lab_details']['blood_pressure'] = {
            'systolic': systolic,
            'diastolic': diastolic,
            'unit': 'mmHg',
            'range': '<120/80 정상, 130-139/85-89 주의, ≥140/90 고혈압',
            'status': status
        }
        print(f"✅ 혈압: {systolic}/{diastolic} mmHg ({status})")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 5. 혈액검사
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 혈색소
    hb_match = re.search(r'혈색소.*?(\d{1,2}\.?\d{0,2})\s*g/dL', ocr_text, re.IGNORECASE)
    if hb_match:
        hb_value = float(hb_match.group(1))
        data['hemoglobin'] = hb_value

        # 남성 기준 판정
        if hb_value < 13.0:
            status = '빈혈'
        elif hb_value <= 16.5:
            status = '정상'
        else:
            status = '높음'

        data['hemoglobin_status'] = status
        data['lab_details']['hemoglobin'] = {
            'value': hb_value,
            'unit': 'g/dL',
            'range': '남 13.0~16.5, 여 12.0~15.5',
            'gender': '남',
            'status': status
        }
        print(f"✅ 혈색소: {hb_value} g/dL ({status})")

    # 공복혈당
    sugar_match = re.search(r'공복혈당.*?(\d{2,3})\s*mg/dL', ocr_text, re.IGNORECASE)
    if sugar_match:
        sugar_value = int(sugar_match.group(1))
        data['blood_sugar'] = sugar_value

        # 혈당 판정
        if sugar_value >= 126:
            status = '당뇨'
        elif sugar_value >= 100:
            status = '공복혈당장애'
        else:
            status = '정상'

        data['blood_sugar_status'] = status
        data['lab_details']['blood_sugar'] = {
            'value': sugar_value,
            'unit': 'mg/dL',
            'range': '70~99 정상, 100~125 공복혈당장애, ≥126 당뇨',
            'status': status
        }
        print(f"✅ 공복혈당: {sugar_value} mg/dL ({status})")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 6. 이상지질혈증
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 총 콜레스테롤
    tc_match = re.search(r'총\s*콜레스테롤.*?(\d{2,3})\s*mg/dL', ocr_text, re.IGNORECASE)
    if tc_match:
        tc_value = int(tc_match.group(1))
        data['total_cholesterol'] = tc_value

        if tc_value >= 240:
            status = '위험'
        elif tc_value >= 200:
            status = '경계'
        else:
            status = '정상'

        data['cholesterol_status'] = status
        data['lab_details']['total_cholesterol'] = {
            'value': tc_value,
            'unit': 'mg/dL',
            'range': '<200 바람직, 200~239 경계, ≥240 위험',
            'status': status
        }
        print(f"✅ 총 콜레스테롤: {tc_value} mg/dL ({status})")

    # HDL 콜레스테롤
    hdl_match = re.search(r'HDL.*?(\d{2,3})\s*mg/dL', ocr_text, re.IGNORECASE)
    if hdl_match:
        hdl_value = int(hdl_match.group(1))
        data['hdl_cholesterol'] = hdl_value

        status = '좋음' if hdl_value >= 60 else ('정상' if hdl_value >= 40 else '낮음')

        data['lab_details']['hdl_cholesterol'] = {
            'value': hdl_value,
            'unit': 'mg/dL',
            'range': '≥60 좋음, 40~59 정상, <40 낮음',
            'status': status
        }
        print(f"✅ HDL 콜레스테롤: {hdl_value} mg/dL ({status})")

    # LDL 콜레스테롤
    ldl_match = re.search(r'LDL.*?(\d{2,3})\s*mg/dL', ocr_text, re.IGNORECASE)
    if ldl_match:
        ldl_value = int(ldl_match.group(1))
        data['ldl_cholesterol'] = ldl_value

        if ldl_value >= 160:
            status = '위험'
        elif ldl_value >= 130:
            status = '경계'
        else:
            status = '정상'

        data['lab_details']['ldl_cholesterol'] = {
            'value': ldl_value,
            'unit': 'mg/dL',
            'range': '<130 바람직, 130~159 경계, ≥160 위험',
            'status': status
        }
        print(f"✅ LDL 콜레스테롤: {ldl_value} mg/dL ({status})")

    # 중성지방
    tg_match = re.search(r'중성지방.*?(\d{2,3})\s*mg/dL', ocr_text, re.IGNORECASE)
    if tg_match:
        tg_value = int(tg_match.group(1))
        data['triglycerides'] = tg_value

        if tg_value >= 200:
            status = '위험'
        elif tg_value >= 150:
            status = '경계'
        else:
            status = '정상'

        data['lab_details']['triglycerides'] = {
            'value': tg_value,
            'unit': 'mg/dL',
            'range': '<150 정상, 150~199 경계, ≥200 위험',
            'status': status
        }
        print(f"✅ 중성지방: {tg_value} mg/dL ({status})")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 7. 간기능 검사
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # AST
    ast_match = re.search(r'AST.*?(\d{2,3})\s*IU/L', ocr_text, re.IGNORECASE)
    if ast_match:
        ast_value = int(ast_match.group(1))
        data['ast'] = ast_value

        status = '정상' if ast_value <= 50 else '이상'

        data['lab_details']['ast'] = {
            'value': ast_value,
            'unit': 'IU/L',
            'range': '≤50',
            'status': status
        }
        print(f"✅ AST: {ast_value} IU/L ({status})")

    # ALT
    alt_match = re.search(r'ALT.*?(\d{2,3})\s*IU/L', ocr_text, re.IGNORECASE)
    if alt_match:
        alt_value = int(alt_match.group(1))
        data['alt'] = alt_value

        status = '정상' if alt_value <= 50 else '이상'

        data['lab_details']['alt'] = {
            'value': alt_value,
            'unit': 'IU/L',
            'range': '≤50',
            'status': status
        }
        print(f"✅ ALT: {alt_value} IU/L ({status})")

    # γ-GTP
    gtp_match = re.search(r'γ?-?GTP.*?(\d{2,3})\s*IU/L', ocr_text, re.IGNORECASE)
    if gtp_match:
        gtp_value = int(gtp_match.group(1))
        data['gamma_gtp'] = gtp_value

        # 남성 기준
        status = '정상' if gtp_value <= 63 else '이상'

        data['lab_details']['gamma_gtp'] = {
            'value': gtp_value,
            'unit': 'IU/L',
            'range': '남 ≤63, 여 ≤35',
            'gender': '남',
            'status': status
        }
        print(f"✅ γ-GTP: {gtp_value} IU/L ({status})")

    # 간기능 종합 상태
    if 'ast' in data and 'alt' in data:
        if data.get('gamma_gtp', 0) > 63:
            data['liver_status'] = '이상'
        elif data['ast'] > 50 or data['alt'] > 50:
            data['liver_status'] = '이상'
        else:
            data['liver_status'] = '정상'

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 8. 신장기능 검사
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 크레아티닌
    cr_match = re.search(r'크레아티닌.*?(\d{1,2}\.?\d{0,2})\s*mg/dL', ocr_text, re.IGNORECASE)
    if cr_match:
        cr_value = float(cr_match.group(1))
        data['creatinine'] = cr_value

        data['lab_details']['creatinine'] = {
            'value': cr_value,
            'unit': 'mg/dL',
            'range': '남 0.7~1.4, 여 0.6~1.2'
        }
        print(f"✅ 크레아티닌: {cr_value} mg/dL")

    # eGFR
    egfr_match = re.search(r'e-?GFR.*?(\d{2,3})\s*mL', ocr_text, re.IGNORECASE)
    if egfr_match:
        egfr_value = float(egfr_match.group(1))
        data['egfr'] = egfr_value

        status = '정상' if egfr_value >= 60 else '저하'
        data['kidney_status'] = status

        data['lab_details']['egfr'] = {
            'value': egfr_value,
            'unit': 'mL/min/1.73m²',
            'range': '≥60 정상',
            'status': status
        }
        print(f"✅ eGFR: {egfr_value} mL/min ({status})")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 9. 요검사
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 요단백
    urine_match = re.search(r'요단백[:\s]*(음성|양성)', ocr_text, re.IGNORECASE)
    if urine_match:
        data['urine_protein'] = urine_match.group(1)
        data['urinalysis'] = urine_match.group(1)
        print(f"✅ 요단백: {data['urine_protein']}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 10. 흉부/구강
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 흉부질환
    chest_match = re.search(r'흉부.*?(정상|이상)', ocr_text, re.IGNORECASE)
    if chest_match:
        data['chest_disease'] = chest_match.group(1)
        print(f"✅ 흉부질환: {data['chest_disease']}")

    # 구강검진
    oral_match = re.search(r'구강[:\s]*(정상|이상)', ocr_text, re.IGNORECASE)
    if oral_match:
        data['oral_exam'] = oral_match.group(1)
        print(f"✅ 구강검진: {data['oral_exam']}")

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # 11. 의사 소견
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    # 의심 질환
    diseases = []
    if '비만' in ocr_text and '의심' in ocr_text:
        diseases.append('비만')
    if '고혈압' in ocr_text and '의심' in ocr_text:
        diseases.append('고혈압')
    if '당뇨' in ocr_text:
        diseases.append('당뇨')

    # 권고사항 추출
    recommendation_parts = []

    if diseases:
        recommendation_parts.append(f"◆ 의심 질환: {', '.join(diseases)}")

    # 생활습관 개선
    if '식사조절' in ocr_text or '체중 감량' in ocr_text:
        recommendation_parts.append("- 식사조절로 체중 감량, 전문가 지도 하에 운동 권장")

    # 확진검사
    if '확진검사' in ocr_text:
        match = re.search(r'(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일까지.*?확진검사', ocr_text)
        if match:
            recommendation_parts.append(f"- 당일 혈압이 고혈압 기준이므로 {match.group(1)}년 {match.group(2)}월 {match.group(3)}일까지 의료기관에서 고혈압 확진검사 받을 것")

    # 생활습관
    if '근력운동' in ocr_text:
        recommendation_parts.append("\n◆ 생활습관")
        recommendation_parts.append("- 근력운동 부족 → 규칙적인 근력운동으로 적정 근육량 유지")
    if '신체활동량' in ocr_text:
        recommendation_parts.append("- 신체활동량 부족 → 운동 생활화")

    # 기타 소견
    if data.get('gamma_gtp', 0) > 63:
        recommendation_parts.append("\n◆ 기타")
        recommendation_parts.append(f"- 간기능 수치(γ-GTP {data.get('gamma_gtp')}) 상승 → 간기능 이상 여부 추적 관찰 필요")

    if data.get('blood_sugar', 0) >= 126:
        if not any('기타' in p for p in recommendation_parts):
            recommendation_parts.append("\n◆ 기타")
        recommendation_parts.append(f"- 공복혈당 {data.get('blood_sugar')}로 당뇨 판정 → 고위험군이므로 6개월 간격 혈당 체크 권장")

    if recommendation_parts:
        data['doctor_recommendation'] = '\n'.join(recommendation_parts)
        print(f"✅ 의사 소견 추출 완료")

    # lab_details를 JSON 문자열로 변환
    data['lab_details_json'] = json.dumps(data['lab_details'], ensure_ascii=False)

    print(f"✅ 총 {len(data)}개 항목 추출 완료")
    return data


if __name__ == '__main__':
    # 테스트
    test_text = """
    건강검진 결과 통보서

    성명: 우지석
    주민번호: 670301-1******
    검진일: 2025년 05월 09일
    요양기관명: 장이편한내과의원

    키: 178.2 cm
    몸무게: 93.0 kg
    체질량지수: 29.3
    허리둘레: 101 cm

    시력(좌/우): 1.5 / 1.5
    청력(좌/우): 정상 / 정상

    고혈압(수축기/이완기): 147 / 104 mmHg

    혈색소: 16.2 g/dL
    공복혈당: 162 mg/dL

    총 콜레스테롤: 200 mg/dL
    HDL 콜레스테롤: 60 mg/dL
    LDL 콜레스테롤: 130 mg/dL
    중성지방: 150 mg/dL

    AST: 32 IU/L
    ALT: 37 IU/L
    γ-GTP: 77 IU/L

    크레아티닌: 0.7 mg/dL
    e-GFR: 120 mL/min

    요단백: 음성
    흉부질환: 정상
    구강: 정상
    """

    result = parse_health_check_enhanced(test_text)

    print("\n" + "=" * 100)
    print("파싱 결과")
    print("=" * 100)
    for key, value in result.items():
        if key != 'lab_details' and key != 'lab_details_json':
            print(f"{key}: {value}")

    print("\n" + "=" * 100)
    print("lab_details JSON")
    print("=" * 100)
    print(json.dumps(result['lab_details'], ensure_ascii=False, indent=2))
