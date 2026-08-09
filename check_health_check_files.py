# -*- coding: utf-8 -*-
import pymysql
import sys

# 출력 인코딩 설정
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# DB 연결
connection = pymysql.connect(
    host='my8003.gabiadb.com',
    user='bioheals',
    password='qkektks94@g',
    database='bioheals',
    port=3306,
    charset='utf8mb4'
)

try:
    with connection.cursor(pymysql.cursors.DictCursor) as cursor:
        # 우지석 사용자의 건강검진 파일 조회
        sql = """
        SELECT
            id,
            created_at,
            blood_pressure,
            blood_sugar,
            cholesterol,
            bmi,
            other_findings
        FROM health_check_files
        WHERE user_id = 2
        ORDER BY created_at DESC
        LIMIT 5
        """
        cursor.execute(sql)
        results = cursor.fetchall()

        if not results:
            print("[!] 건강검진 파일이 없습니다.")
        else:
            print("=" * 100)
            print(f"[OK] 우지석 사용자의 건강검진 파일 {len(results)}건 조회")
            print("=" * 100)

            for idx, row in enumerate(results, 1):
                print(f"\n[{idx}] ID: {row['id']} | 등록: {row['created_at']}")
                print(f"    혈압: '{row['blood_pressure']}'")
                print(f"    공복혈당: '{row['blood_sugar']}'")
                print(f"    콜레스테롤: '{row['cholesterol']}'")
                print(f"    BMI: '{row['bmi']}'")
                print(f"    기타소견: '{row['other_findings']}'")

finally:
    connection.close()
