import pymysql
import json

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
        # 우지석 사용자 찾기
        sql = "SELECT id, name, email FROM users WHERE name LIKE '%우지석%' OR name LIKE '%지석%'"
        cursor.execute(sql)
        user = cursor.fetchone()

        if not user:
            print("[!] 우지석 사용자를 찾을 수 없습니다.")
        else:
            print("=" * 100)
            print(f"[OK] 사용자 정보: {user['name']} (ID: {user['id']}, Email: {user['email']})")
            print("=" * 100)

            # 해당 사용자의 최근 문진 데이터 조회
            sql2 = """
            SELECT
                id,
                created_at,
                main_symptom,
                ai_response
            FROM medical_consultations
            WHERE user_id = %s
            ORDER BY created_at DESC
            LIMIT 5
            """
            cursor.execute(sql2, (user['id'],))
            consultations = cursor.fetchall()

            if not consultations:
                print("[!] 문진 데이터가 없습니다.")
            else:
                print(f"\n[OK] 최근 문진 {len(consultations)}건 조회")
                for idx, cons in enumerate(consultations, 1):
                    print(f"\n[{idx}] ID: {cons['id']} | 날짜: {cons['created_at']}")
                    print(f"    주증상: {cons['main_symptom']}")

                    # AI 응답에서 건강검진 관련 부분 찾기
                    ai_resp = cons['ai_response'] or ""
                    if '공복혈당' in ai_resp or '혈당' in ai_resp:
                        print(f"    [건강검진 분석 포함]")
                        # 공복혈당 관련 부분 추출
                        lines = ai_resp.split('\n')
                        for line in lines:
                            if '공복혈당' in line or '혈당' in line or '판정' in line:
                                print(f"      - {line.strip()}")

finally:
    connection.close()
