# -*- coding: utf-8 -*-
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

# general_health_check id
cur.execute("ALTER TABLE general_health_check CHANGE COLUMN id id INT AUTO_INCREMENT COMMENT '고유번호'")
conn.commit()
print("1. general_health_check.id Comment 추가")

# stomach_cancer_check id
cur.execute("ALTER TABLE stomach_cancer_check CHANGE COLUMN id id INT AUTO_INCREMENT COMMENT '고유번호'")
conn.commit()
print("2. stomach_cancer_check.id Comment 추가")

# liver_cancer_check id
cur.execute("ALTER TABLE liver_cancer_check CHANGE COLUMN id id INT AUTO_INCREMENT COMMENT '고유번호'")
conn.commit()
print("3. liver_cancer_check.id Comment 추가")

# colon_cancer_check id
cur.execute("ALTER TABLE colon_cancer_check CHANGE COLUMN id id INT AUTO_INCREMENT COMMENT '고유번호'")
conn.commit()
print("4. colon_cancer_check.id Comment 추가")

# cardiovascular_risk_assessment id
cur.execute("ALTER TABLE cardiovascular_risk_assessment CHANGE COLUMN id id INT AUTO_INCREMENT COMMENT '고유번호'")
conn.commit()
print("5. cardiovascular_risk_assessment.id Comment 추가")

print("\n모든 id 컬럼 Comment 추가 완료!")
conn.close()
