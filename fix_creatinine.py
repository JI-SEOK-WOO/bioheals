# -*- coding: utf-8 -*-
"""
혈청 크레아티닌 값 수정: 0.7 → 1.05 mg/dL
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
print("혈청 크레아티닌 값 수정")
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
    print(f"  eGFR: {egfr}")
    print(f"  신장기능상태: {kidney_status}")

    # lab_details 파싱
    if lab_details_json:
        lab_details = json.loads(lab_details_json)
        if 'creatinine' in lab_details:
            print(f"  lab_details.creatinine: {lab_details['creatinine']}")

# 수정된 값
correct_creatinine = 1.05
correct_egfr = 120.0  # 기존 값 유지 (필요시 재계산)
kidney_status = '정상'

# lab_details 업데이트
if lab_details_json:
    lab_details = json.loads(lab_details_json)
else:
    lab_details = {}

lab_details['creatinine'] = {
    'value': correct_creatinine,
    'unit': 'mg/dL',
    'range': '0.5~1.2 정상',
    'status': kidney_status
}

lab_details_updated = json.dumps(lab_details, ensure_ascii=False)

# 업데이트
cur.execute("""
    UPDATE general_health_check
    SET creatinine = %s,
        kidney_status = %s,
        lab_details = %s,
        updated_at = NOW()
    WHERE id = %s
""", (correct_creatinine, kidney_status, lab_details_updated, record_id))

conn.commit()

print("\n[수정 완료]")
print(f"  크레아티닌: 0.7 → {correct_creatinine} mg/dL")
print(f"  eGFR: {egfr} (유지)")
print(f"  신장기능상태: {kidney_status}")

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
    print(f"  크레아티닌: {row[2]} mg/dL ✅")
    print(f"  eGFR: {row[3]}")
    print(f"  신장기능상태: {row[4]}")

print("\n" + "=" * 100)
print("✅ 크레아티닌 값 수정 완료!")
print("=" * 100)

conn.close()
