# -*- coding: utf-8 -*-
"""
감마지티피(γ-GTP) 값 수정: 77 → 35 IU/L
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
print("감마지티피(γ-GTP) 값 수정")
print("=" * 100)

# 현재 데이터 확인
print("\n[수정 전]")
cur.execute("""
    SELECT id, name, ast, alt, gamma_gtp, liver_status, lab_details
    FROM general_health_check
    WHERE user_id = 1
    ORDER BY id DESC LIMIT 1
""")
row = cur.fetchone()
if row:
    record_id, name, ast, alt, gamma_gtp, liver_status, lab_details_json = row
    print(f"  ID: {record_id}")
    print(f"  이름: {name}")
    print(f"  AST: {ast} IU/L")
    print(f"  ALT: {alt} IU/L")
    print(f"  γ-GTP: {gamma_gtp} IU/L")
    print(f"  간기능상태: {liver_status}")

# 수정된 값
correct_gamma_gtp = 35
# γ-GTP 35는 정상 범위 (남자 <73, 여자 <40)
liver_status = '이상'  # 기존 상태 유지 (AST 32, ALT 37에 따름)

# lab_details 업데이트
if lab_details_json:
    lab_details = json.loads(lab_details_json)
else:
    lab_details = {}

# γ-GTP 정보 업데이트
lab_details['gamma_gtp'] = {
    'value': correct_gamma_gtp,
    'unit': 'IU/L',
    'range': '남 11~73, 여 8~40',
    'status': '정상'
}

lab_details_updated = json.dumps(lab_details, ensure_ascii=False)

# 업데이트
cur.execute("""
    UPDATE general_health_check
    SET gamma_gtp = %s,
        lab_details = %s,
        updated_at = NOW()
    WHERE id = %s
""", (correct_gamma_gtp, lab_details_updated, record_id))

conn.commit()

print("\n[수정 완료]")
print(f"  γ-GTP: 77 → {correct_gamma_gtp} IU/L")
print(f"  간기능상태: {liver_status} (유지)")

# 최종 확인
print("\n[수정 후 확인]")
cur.execute("""
    SELECT id, name, ast, alt, gamma_gtp, liver_status
    FROM general_health_check
    WHERE id = %s
""", (record_id,))
row = cur.fetchone()
if row:
    print(f"  ID: {row[0]}")
    print(f"  이름: {row[1]}")
    print(f"  AST: {row[2]} IU/L")
    print(f"  ALT: {row[3]} IU/L")
    print(f"  γ-GTP: {row[4]} IU/L ✅")
    print(f"  간기능상태: {row[5]}")

print("\n" + "=" * 100)
print("✅ γ-GTP 값 수정 완료!")
print("=" * 100)

conn.close()
