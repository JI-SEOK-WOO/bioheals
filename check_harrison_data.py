import pymysql
import json
from datetime import datetime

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
        # 최근 5개 문진 데이터 조회
        sql = """
        SELECT
            id,
            created_at,
            user_id,
            main_symptom,
            onset_type,
            aggravating_factors,
            relieving_factors,
            pain_intensity,
            pain_nature,
            smoking,
            alcohol,
            sleep_hours,
            stress_level,
            family_history,
            recent_travel,
            trauma
        FROM medical_consultations
        ORDER BY created_at DESC
        LIMIT 10
        """
        cursor.execute(sql)
        results = cursor.fetchall()

        print("=" * 100)
        print(f"[OK] 최근 10개 문진 데이터 조회 결과")
        print("=" * 100)

        if not results:
            print("[!] 데이터가 없습니다.")
        else:
            for idx, row in enumerate(results, 1):
                print(f"\n[{idx}] ID: {row['id']} | 등록: {row['created_at']}")
                print(f"    user_id: {row['user_id']}")
                print(f"    주요증상: {row['main_symptom']}")
                print(f"    onset_type: '{row['onset_type']}'")
                print(f"    aggravating_factors: '{row['aggravating_factors']}'")
                print(f"    relieving_factors: '{row['relieving_factors']}'")
                print(f"    pain_intensity: '{row['pain_intensity']}'")
                print(f"    pain_nature: '{row['pain_nature']}'")
                print(f"    smoking: '{row['smoking']}'")
                print(f"    alcohol: '{row['alcohol']}'")
                print(f"    sleep_hours: '{row['sleep_hours']}'")
                print(f"    stress_level: '{row['stress_level']}'")
                print(f"    family_history: '{row['family_history']}'")
                print(f"    recent_travel: '{row['recent_travel']}'")
                print(f"    trauma: '{row['trauma']}'")

        print("\n" + "=" * 100)
        print(f"총 {len(results)}개 데이터 확인 완료")
        print("=" * 100)

finally:
    connection.close()
