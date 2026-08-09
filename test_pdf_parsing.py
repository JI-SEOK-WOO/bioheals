# -*- coding: utf-8 -*-
import sys
import os

# 현재 디렉토리를 Python 경로에 추가
sys.path.insert(0, os.path.dirname(__file__))

from parse_health_check_improved_v3 import parse_health_check_data_improved

# 테스트용 OCR 텍스트 (실제 PDF에서 추출된 것과 유사)
test_ocr_text = """
건강검진 결과 통보서

수진자 성명: 우지석
검진일: 2025년 05월 09일
요양기관명: 장이편한내과의원

1. 신체계측
키: 172.6 cm
몸무게: 78.1 kg
체질량지수: 26.2 kg/m²
허리둘레: 93.0 cm

2. 시력 및 청력
시력(좌/우): 1.5 / 1.5
청력(좌/우): 정상 / 정상

3. 혈압측정
고혈압(수축기/이완기): 147 / 104 mmHg
판정: 고혈압 의심

4. 혈액검사
혈색소: 16.2 g/dL
공복혈당: 101 mg/dL

5. 신장기능검사
혈청 크레아티닌: 1.05 mg/dL
신사구체여과율(e-GFR): 77 mL/min/1.73m²

6. 간기능검사
AST(SGOT): 32 IU/L
ALT(SGPT): 37 IU/L
γ-GTP: 35 IU/L

7. 요검사
요단백: 정상

8. 흉부질환
흉부X선 검사: 정상

9. 대장암 검진
분변잠혈검사: 음성
대장암 검사 수치: 2.80 ng/ml
"""

print("=" * 100)
print("Health Check PDF Parsing Test")
print("=" * 100)
print()

# 파싱 실행
result = parse_health_check_data_improved(test_ocr_text)

print("\n" + "=" * 100)
print("Parsing Results Summary")
print("=" * 100)

# 주요 항목 출력
important_fields = [
    ('혈압 (수축기)', 'blood_pressure_systolic'),
    ('혈압 (이완기)', 'blood_pressure_diastolic'),
    ('혈압 (상태)', 'blood_pressure_status'),
    ('혈압 (문자열)', 'blood_pressure'),
    ('공복혈당', 'blood_sugar'),
    ('BMI', 'bmi'),
    ('AST', 'ast'),
    ('ALT', 'alt'),
]

for label, key in important_fields:
    value = result.get(key, '❌ 없음')
    if key == 'blood_pressure_systolic' or key == 'blood_pressure_diastolic':
        if value == 'MISSING':
            print(f"[X] {label}: {value}")
        elif key == 'blood_pressure_systolic' and value == 147:
            print(f"[OK] {label}: {value} mmHg (CORRECT!)")
        elif key == 'blood_pressure_diastolic' and value == 104:
            print(f"[OK] {label}: {value} mmHg (CORRECT!)")
        else:
            print(f"[WARN] {label}: {value} mmHg (Expected: 147/104)")
    elif key == 'blood_pressure':
        if value == '147/104':
            print(f"[OK] {label}: {value} (CORRECT!)")
        else:
            print(f"[WARN] {label}: {value} (Expected: 147/104)")
    else:
        print(f"   {label}: {value}")

print("\n" + "=" * 100)
print("🎯 결과 검증")
print("=" * 100)

# 검증
systolic = result.get('blood_pressure_systolic')
diastolic = result.get('blood_pressure_diastolic')
bp_string = result.get('blood_pressure')

if systolic == 147 and diastolic == 104 and bp_string == '147/104':
    print("✅✅✅ 파싱 성공! 모든 혈압 데이터가 정확합니다!")
elif systolic == 147 and diastolic == 104:
    print("⚠️ 수축기/이완기는 정확하지만 blood_pressure 문자열이 잘못되었습니다.")
elif bp_string == '147/104':
    print("⚠️ blood_pressure 문자열은 정확하지만 개별 값이 잘못되었습니다.")
else:
    print("❌❌❌ 파싱 실패! 혈압 데이터가 정확하지 않습니다!")
    print(f"   예상: 147/104")
    print(f"   실제: {systolic}/{diastolic} (blood_pressure: {bp_string})")

print("\n" + "=" * 100)
