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
        # 우지석 사용자의 최근 문진 조회 (ID: 2)
        sql = """
        SELECT
            id,
            created_at,
            main_symptom,
            ai_response
        FROM medical_consultations
        WHERE user_id = 2
        ORDER BY created_at DESC
        LIMIT 1
        """
        cursor.execute(sql)
        result = cursor.fetchone()

        if not result:
            print("데이터가 없습니다.")
        else:
            print("=" * 100)
            print(f"문진 ID: {result['id']}")
            print(f"날짜: {result['created_at']}")
            print(f"주증상: {result['main_symptom']}")
            print("=" * 100)
            print("\nAI 응답 전체 내용:")
            print("=" * 100)
            print(result['ai_response'])
            print("=" * 100)

            # 공복혈당 관련 부분만 추출
            if result['ai_response']:
                lines = result['ai_response'].split('\n')
                print("\n건강검진 관련 내용:")
                print("=" * 100)
                in_health_section = False
                for line in lines:
                    if '건강검진' in line or '혈당' in line or '혈압' in line or 'BMI' in line or '콜레스테롤' in line:
                        in_health_section = True
                    if in_health_section:
                        print(line)
                        if line.strip() == '':
                            in_health_section = False

finally:
    connection.close()
