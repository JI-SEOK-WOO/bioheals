# -*- coding: utf-8 -*-
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from parse_health_check_improved_v3 import parse_health_check_data_improved

test_ocr = """
고혈압(수축기/이완기): 147 / 104 mmHg
공복혈당: 101 mg/dL
체질량지수: 26.2
AST: 32 IU/L
ALT: 37 IU/L
"""

print("Testing health check parsing...")
result = parse_health_check_data_improved(test_ocr)

print("\n=== Results ===")
print(f"Blood Pressure Systolic: {result.get('blood_pressure_systolic')}")
print(f"Blood Pressure Diastolic: {result.get('blood_pressure_diastolic')}")
print(f"Blood Pressure String: {result.get('blood_pressure')}")
print(f"Blood Sugar: {result.get('blood_sugar')}")
print(f"BMI: {result.get('bmi')}")
print(f"AST: {result.get('ast')}")
print(f"ALT: {result.get('alt')}")

if result.get('blood_pressure_systolic') == 147 and result.get('blood_pressure_diastolic') == 104:
    print("\n[SUCCESS] Blood pressure parsed correctly: 147/104")
else:
    print(f"\n[FAIL] Blood pressure wrong: {result.get('blood_pressure_systolic')}/{result.get('blood_pressure_diastolic')}")
