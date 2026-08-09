# -*- coding: utf-8 -*-
"""
나머지 4개 테이블의 누락된 Comment 추가
"""

import sys
import pymysql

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
print("나머지 4개 테이블 Comment 추가")
print("=" * 100)

# stomach_cancer_check (3개)
print("\n1. stomach_cancer_check")
cur.execute("ALTER TABLE stomach_cancer_check MODIFY COLUMN endoscopy_result VARCHAR(20) COMMENT '위내시경결과'")
conn.commit()
print("  ✅ endoscopy_result - 위내시경결과")

cur.execute("ALTER TABLE stomach_cancer_check MODIFY COLUMN judgment TEXT COMMENT '판정'")
conn.commit()
print("  ✅ judgment - 판정")

cur.execute("ALTER TABLE stomach_cancer_check MODIFY COLUMN created_at TIMESTAMP COMMENT '생성일시'")
conn.commit()
print("  ✅ created_at - 생성일시")

# liver_cancer_check (3개)
print("\n2. liver_cancer_check")
cur.execute("ALTER TABLE liver_cancer_check MODIFY COLUMN ultrasound_result VARCHAR(20) COMMENT '간초음파결과'")
conn.commit()
print("  ✅ ultrasound_result - 간초음파결과")

cur.execute("ALTER TABLE liver_cancer_check MODIFY COLUMN judgment TEXT COMMENT '판정'")
conn.commit()
print("  ✅ judgment - 판정")

cur.execute("ALTER TABLE liver_cancer_check MODIFY COLUMN created_at TIMESTAMP COMMENT '생성일시'")
conn.commit()
print("  ✅ created_at - 생성일시")

# colon_cancer_check (4개)
print("\n3. colon_cancer_check")
cur.execute("ALTER TABLE colon_cancer_check MODIFY COLUMN fecal_occult_blood VARCHAR(20) COMMENT '분변잠혈검사'")
conn.commit()
print("  ✅ fecal_occult_blood - 분변잠혈검사")

cur.execute("ALTER TABLE colon_cancer_check MODIFY COLUMN colonoscopy_performed BOOLEAN COMMENT '대장내시경시행여부'")
conn.commit()
print("  ✅ colonoscopy_performed - 대장내시경시행여부")

cur.execute("ALTER TABLE colon_cancer_check MODIFY COLUMN judgment TEXT COMMENT '판정'")
conn.commit()
print("  ✅ judgment - 판정")

cur.execute("ALTER TABLE colon_cancer_check MODIFY COLUMN created_at TIMESTAMP COMMENT '생성일시'")
conn.commit()
print("  ✅ created_at - 생성일시")

# cardiovascular_risk_assessment (6개)
print("\n4. cardiovascular_risk_assessment")
cur.execute("ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN risk_score DECIMAL(5,2) COMMENT '위험도점수(%)'")
conn.commit()
print("  ✅ risk_score - 위험도점수(%)")

cur.execute("ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN blood_pressure_systolic INT COMMENT '수축기혈압(mmHg)'")
conn.commit()
print("  ✅ blood_pressure_systolic - 수축기혈압(mmHg)")

cur.execute("ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN smoking VARCHAR(20) COMMENT '흡연여부'")
conn.commit()
print("  ✅ smoking - 흡연여부")

cur.execute("ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN bmi DECIMAL(4,2) COMMENT '체질량지수(BMI)'")
conn.commit()
print("  ✅ bmi - 체질량지수(BMI)")

cur.execute("ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN recommendation TEXT COMMENT '권고사항'")
conn.commit()
print("  ✅ recommendation - 권고사항")

cur.execute("ALTER TABLE cardiovascular_risk_assessment MODIFY COLUMN created_at TIMESTAMP COMMENT '생성일시'")
conn.commit()
print("  ✅ created_at - 생성일시")

print("\n" + "=" * 100)
print("✅ 모든 누락된 Comment 추가 완료! (총 16개)")
print("=" * 100)

conn.close()
