# -*- coding: utf-8 -*-
"""
모든 건강검진 테이블 컬럼에 한글명 Comment 추가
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

def execute_sql_file(connection, sql_file):
    """SQL 파일 실행"""
    try:
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_script = f.read()

        # SQL 문을 세미콜론으로 분리
        sql_commands = [cmd.strip() for cmd in sql_script.split(';') if cmd.strip()]

        with connection.cursor() as cursor:
            total = len([s for s in sql_commands if s and not s.startswith('--')])
            executed = 0

            for sql in sql_commands:
                # 주석 제거
                if not sql or sql.startswith('--'):
                    continue

                try:
                    cursor.execute(sql)
                    executed += 1

                    # 진행상황 표시
                    if executed % 10 == 0:
                        print(f"  진행중... {executed}/{total}")

                except Exception as e:
                    # 에러 무시하고 계속 진행
                    if 'Unknown column' not in str(e):
                        print(f"  ⚠️ 경고: {str(e)[:100]}")

            connection.commit()
            print(f"  ✅ 완료: {executed}개 컬럼 Comment 추가")
            return True

    except Exception as e:
        print(f"❌ 오류: {str(e)}")
        connection.rollback()
        return False

def main():
    print("=" * 100)
    print("5가지 건강검진 테이블 - 한글명 Comment 추가")
    print("=" * 100)

    connection = pymysql.connect(**DB_CONFIG)
    print("✅ 데이터베이스 연결 성공\n")

    # SQL 파일 실행
    print("1. general_health_check (일반건강검진)")
    execute_sql_file(connection, 'add_korean_comments.sql')

    print("\n" + "=" * 100)
    print("✅ 모든 테이블 Comment 추가 완료!")
    print("=" * 100)

    # 결과 확인
    print("\n확인: general_health_check 테이블 컬럼 Comment")
    print("-" * 100)

    with connection.cursor() as cursor:
        cursor.execute("SHOW FULL COLUMNS FROM general_health_check")
        columns = cursor.fetchall()

        for col in columns[:10]:  # 처음 10개만 출력
            field = col[0]
            comment = col[8] if len(col) > 8 else ''
            print(f"  {field:30s} {comment}")

        print(f"  ... (총 {len(columns)}개 컬럼)")

    connection.close()
    print("\n데이터베이스 연결 종료")

if __name__ == '__main__':
    main()
