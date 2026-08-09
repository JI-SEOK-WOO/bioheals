# -*- coding: utf-8 -*-
"""
누락된 컬럼 Comment 추가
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

connection = pymysql.connect(**DB_CONFIG)
print("✅ 데이터베이스 연결 성공\n")

# general_health_check 누락된 Comment
missing_comments = [
    ("id", "INT AUTO_INCREMENT PRIMARY KEY", "고유번호"),
    ("height", "DECIMAL(5,2)", "키(cm)"),
    ("vision_left", "VARCHAR(10)", "시력(좌)"),
    ("blood_pressure_systolic", "INT", "수축기혈압(mmHg)"),
    ("hemoglobin", "DECIMAL(4,2)", "혈색소(g/dL)"),
    ("total_cholesterol", "INT", "총콜레스테롤(mg/dL)"),
    ("ast", "INT", "AST(IU/L)"),
    ("creatinine", "DECIMAL(4,2)", "크레아티닌(mg/dL)"),
    ("urinalysis", "VARCHAR(20)", "요검사"),
    ("chest_disease", "VARCHAR(20)", "흉부질환"),
    ("created_at", "TIMESTAMP", "생성일시"),
]

with connection.cursor() as cursor:
    print("=" * 100)
    print("누락된 Comment 추가")
    print("=" * 100)

    for col_name, col_type, comment in missing_comments:
        try:
            if col_name == "id":
                sql = f"ALTER TABLE general_health_check MODIFY COLUMN {col_name} {col_type} COMMENT '{comment}'"
            else:
                sql = f"ALTER TABLE general_health_check MODIFY COLUMN {col_name} {col_type} COMMENT '{comment}'"

            cursor.execute(sql)
            connection.commit()
            print(f"✅ {col_name:30s} {comment}")
        except Exception as e:
            print(f"❌ {col_name}: {str(e)}")

print("\n" + "=" * 100)
print("최종 확인")
print("=" * 100)

with connection.cursor() as cursor:
    cursor.execute("SHOW FULL COLUMNS FROM general_health_check")
    columns = cursor.fetchall()

    for col in columns:
        field = col[0]
        comment = col[8] if len(col) > 8 else ''
        if not comment or comment == '':
            print(f"⚠️ {field:30s} (Comment 없음)")

    print(f"\n총 {len(columns)}개 컬럼")

connection.close()
