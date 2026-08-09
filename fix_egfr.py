# -*- coding: utf-8 -*-
"""
신사구체여과율(eGFR) 값 수정: 120 → 77 mL/min/1.73m²
"""

import sys
import pymysql
import json

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

DB_CONFIG = {
    'host': 'my8003.gabiadb.com',
    'port': 3306,
    'user': 'bioheals',
    'password': 'qkektks94@g',
    'database': 'bioheals',
    'charset': 'utf8mb4'
}

conn = pymysql.connect(**DB_CONFIG)
cur = conn.cursor()

print("=" * 100)
print("신사구체여과율(eGFR) 값 수정")
print("=" * 100)

# 현재 데이터 확인
print("\n[수정 전]")
cur.execute("""
    SELECT id, name, creatinine, egfr, kidney_status, lab_details
    FROM general_health_check
    WHERE user_id = 1
    ORDER BY id DESC LIMIT 1
""")
row = cur.fetchone()
if row:
    record_id, name, creatinine, egfr, kidney_status, lab_details_json = row
    print(f"  ID: {record_id}")
    print(f"  이름: {name}")
    print(f"  크레아티닌: {creatinine} mg/dL")
    print(f"  eGFR: {egfr} mL/min/1.73m²")
    print(f"  신장기능상태: {kidney_status}")

# 수정된 값
correct_egfr = 77.0
# eGFR 77은 60-89 범위 (경도 감소)
kidney_status = '경미한 신기능 저하'

# lab_details 업데이트
if lab_details_json:
    lab_details = json.loads(lab_details_json)
else:
    lab_details = {}

# eGFR 정보 추가/업데이트
lab_details['egfr'] = {
    'value': correct_egfr,
    'unit': 'mL/min/1.73m²',
    'range': '≥90 정상, 60~89 경도감소, 45~59 경증~중등도감소, 30~44 중등도~고도감소, 15~29 고도감소, <15 신부전',
    'status': kidney_status
}

# 크레아티닌 정보도 업데이트 (기존 값 유지)
lab_details['creatinine'] = {
    'value': float(creatinine),
    'unit': 'mg/dL',
    'range': '0.5~1.2 정상',
    'status': kidney_status
}

lab_details_updated = json.dumps(lab_details, ensure_ascii=False)

# 업데이트
cur.execute("""
    UPDATE general_health_check
    SET egfr = %s,
        kidney_status = %s,
        lab_details = %s,
        updated_at = NOW()
    WHERE id = %s
""", (correct_egfr, kidney_status, lab_details_updated, record_id))

conn.commit()

print("\n[수정 완료]")
print(f"  eGFR: 120.0 → {correct_egfr} mL/min/1.73m²")
print(f"  신장기능상태: 정상 → {kidney_status}")

# 최종 확인
print("\n[수정 후 확인]")
cur.execute("""
    SELECT id, name, creatinine, egfr, kidney_status
    FROM general_health_check
    WHERE id = %s
""", (record_id,))
row = cur.fetchone()
if row:
    print(f"  ID: {row[0]}")
    print(f"  이름: {row[1]}")
    print(f"  크레아티닌: {row[2]} mg/dL")
    print(f"  eGFR: {row[3]} mL/min/1.73m² ✅")
    print(f"  신장기능상태: {row[4]}")

print("\n" + "=" * 100)
print("✅ eGFR 값 수정 완료!")
print("=" * 100)

conn.close()
