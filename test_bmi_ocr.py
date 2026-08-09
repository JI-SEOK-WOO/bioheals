# -*- coding: utf-8 -*-
import re
import sys

# OCR 텍스트 (이전 로그에서 가져온 것)
ocr_text = """
키 (cm 및 몸무게 kg)                              172.6 / 78.1

                       저체           상 ae       [비만
비만/복부비만         체질량지수 6973               aie sa   ee  내    pac

허리 둘레 cm)          ;        Lae     i 복부 비만(남 90이상, Of 85이상)
"""

print("=" * 80)
print("OCR 텍스트에서 '26' 패턴 검색")
print("=" * 80)

# "26"을 포함하는 모든 패턴 찾기
patterns_to_find = [
    r'26[\.\s,]*2',
    r'26\s*\.\s*2',
    r'2\s*6\s*\.\s*2',
    r'체질량지수[^\d]*(\d+)',
    r'BMI[^\d]*(\d+)',
]

for pattern in patterns_to_find:
    matches = re.finditer(pattern, ocr_text, re.IGNORECASE)
    for match in matches:
        print(f"✅ 패턴 '{pattern}' 발견: {match.group()} (위치: {match.start()}-{match.end()})")
        # 컨텍스트 출력
        start = max(0, match.start() - 30)
        end = min(len(ocr_text), match.end() + 30)
        context = ocr_text[start:end]
        print(f"   컨텍스트: ...{context}...")

print("\n" + "=" * 80)
print("OCR 텍스트 전체에서 숫자 패턴 추출")
print("=" * 80)

# 모든 숫자 패턴 찾기
all_numbers = re.findall(r'\d+\.?\d*', ocr_text)
print(f"발견된 모든 숫자: {all_numbers}")

print("\n" + "=" * 80)
print("'체질량지수' 키워드 근처 텍스트 분석")
print("=" * 80)

# "체질량지수" 근처 100자 추출
bmi_match = re.search(r'체질량지수', ocr_text)
if bmi_match:
    start = max(0, bmi_match.start() - 50)
    end = min(len(ocr_text), bmi_match.end() + 50)
    context = ocr_text[start:end]
    print(f"체질량지수 근처 텍스트:\n{context}")

    # 근처에서 숫자 찾기
    numbers_near = re.findall(r'\d+\.?\d*', context)
    print(f"\n근처 숫자들: {numbers_near}")
