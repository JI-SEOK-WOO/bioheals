# -*- coding: utf-8 -*-
"""
건강검진 데이터베이스 테이블 생성 및 데이터 입력 스크립트
"""

import sys
import json
import pymysql
from datetime import datetime

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# 데이터베이스 연결 정보
DB_CONFIG = {
    'host': 'my8003.gabiadb.com',
    'port': 3306,
    'user': 'bioheals',
    'password': 'qkektks94@g',
    'database': 'bioheals',
    'charset': 'utf8mb4'
}

def create_connection():
    """데이터베이스 연결 생성"""
    try:
        connection = pymysql.connect(**DB_CONFIG)
        print("✅ 데이터베이스 연결 성공")
        return connection
    except Exception as e:
        print(f"❌ 데이터베이스 연결 실패: {str(e)}")
        return None

def create_tables(connection):
    """5개의 건강검진 테이블 생성"""
    try:
        with connection.cursor() as cursor:
            print("\n" + "=" * 100)
            print("테이블 생성 시작")
            print("=" * 100)

            # SQL 파일 읽기
            with open('create_health_check_tables.sql', 'r', encoding='utf-8') as f:
                sql_script = f.read()

            # 각 CREATE TABLE 문을 분리하여 실행
            tables = []
            current_sql = []
            in_create = False

            for line in sql_script.split('\n'):
                line = line.strip()

                # 주석 제거
                if line.startswith('--'):
                    continue

                if line.startswith('CREATE TABLE'):
                    in_create = True
                    current_sql = [line]
                elif in_create:
                    current_sql.append(line)
                    if line.endswith(';'):
                        tables.append('\n'.join(current_sql))
                        current_sql = []
                        in_create = False

            # 각 테이블 생성 실행
            for i, sql in enumerate(tables):
                table_name = sql.split('`')[1] if '`' in sql else sql.split()[5]
                print(f"\n{i+1}. {table_name} 테이블 생성 중...")
                try:
                    cursor.execute(sql)
                    connection.commit()
                    print(f"   ✅ {table_name} 생성 완료")
                except Exception as e:
                    print(f"   ⚠️ {table_name} 생성 오류: {str(e)}")

            print("\n✅ 테이블 생성 작업이 완료되었습니다.")
            return True

    except Exception as e:
        print(f"\n❌ 테이블 생성 실패: {str(e)}")
        import traceback
        traceback.print_exc()
        connection.rollback()
        return False

def insert_general_health_check(connection, data, user_id=1):
    """일반건강검진 데이터 입력"""
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO general_health_check (
                user_id, name, exam_date, institution_name,
                height, weight, bmi, waist_circumference,
                blood_pressure_systolic, blood_pressure_diastolic,
                hemoglobin, blood_sugar,
                total_cholesterol, hdl_cholesterol, ldl_cholesterol, triglycerides,
                ast, alt, gamma_gtp,
                creatinine, egfr,
                urine_protein, chest_disease
            ) VALUES (
                %s, %s, %s, %s,
                %s, %s, %s, %s,
                %s, %s,
                %s, %s,
                %s, %s, %s, %s,
                %s, %s, %s,
                %s, %s,
                %s, %s
            )
            """

            values = (
                user_id,
                data.get('name'),
                data.get('exam_date'),
                data.get('institution_name'),
                data.get('height'),
                data.get('weight'),
                data.get('bmi') if data.get('bmi', 0) < 100 else None,  # BMI 오류 수정
                data.get('waist_circumference'),
                data.get('blood_pressure_systolic'),
                data.get('blood_pressure_diastolic'),
                data.get('hemoglobin'),
                data.get('blood_sugar'),
                data.get('total_cholesterol'),
                data.get('hdl_cholesterol'),
                data.get('ldl_cholesterol'),
                data.get('triglycerides'),
                data.get('ast'),
                data.get('alt'),
                data.get('gamma_gtp'),
                data.get('creatinine'),
                data.get('egfr'),
                data.get('urine_protein'),
                data.get('chest_disease')
            )

            cursor.execute(sql, values)
            connection.commit()
            print(f"✅ 일반건강검진 데이터 입력 완료 (ID: {cursor.lastrowid})")
            return cursor.lastrowid

    except Exception as e:
        print(f"❌ 일반건강검진 데이터 입력 실패: {str(e)}")
        connection.rollback()
        return None

def insert_stomach_cancer_check(connection, data, user_id=1):
    """위암 검진 데이터 입력"""
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO stomach_cancer_check (
                user_id, name, exam_date, institution_name,
                endoscopy_result, biopsy, judgment
            ) VALUES (
                %s, %s, %s, %s,
                %s, %s, %s
            )
            """

            values = (
                user_id,
                data.get('name'),
                data.get('exam_date'),
                data.get('institution_name'),
                data.get('endoscopy_result'),
                data.get('biopsy'),
                data.get('judgment')
            )

            cursor.execute(sql, values)
            connection.commit()
            print(f"✅ 위암검진 데이터 입력 완료 (ID: {cursor.lastrowid})")
            return cursor.lastrowid

    except Exception as e:
        print(f"❌ 위암검진 데이터 입력 실패: {str(e)}")
        connection.rollback()
        return None

def insert_liver_cancer_check(connection, data, user_id=1):
    """간암 검진 데이터 입력"""
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO liver_cancer_check (
                user_id, name, exam_date, institution_name,
                ultrasound_result, afp, judgment
            ) VALUES (
                %s, %s, %s, %s,
                %s, %s, %s
            )
            """

            values = (
                user_id,
                data.get('name'),
                data.get('exam_date'),
                data.get('institution_name'),
                data.get('ultrasound_result'),
                data.get('afp'),
                data.get('judgment')
            )

            cursor.execute(sql, values)
            connection.commit()
            print(f"✅ 간암검진 데이터 입력 완료 (ID: {cursor.lastrowid})")
            return cursor.lastrowid

    except Exception as e:
        print(f"❌ 간암검진 데이터 입력 실패: {str(e)}")
        connection.rollback()
        return None

def insert_colon_cancer_check(connection, data, user_id=1):
    """대장암 검진 데이터 입력"""
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO colon_cancer_check (
                user_id, name, exam_date, institution_name,
                fecal_occult_blood, test_value, judgment
            ) VALUES (
                %s, %s, %s, %s,
                %s, %s, %s
            )
            """

            values = (
                user_id,
                data.get('name'),
                data.get('exam_date'),
                data.get('institution_name'),
                data.get('fecal_occult_blood'),
                data.get('test_value'),
                data.get('judgment')
            )

            cursor.execute(sql, values)
            connection.commit()
            print(f"✅ 대장암검진 데이터 입력 완료 (ID: {cursor.lastrowid})")
            return cursor.lastrowid

    except Exception as e:
        print(f"❌ 대장암검진 데이터 입력 실패: {str(e)}")
        connection.rollback()
        return None

def insert_cardiovascular_risk(connection, data, user_id=1):
    """심뇌혈관질환 위험평가 데이터 입력"""
    try:
        with connection.cursor() as cursor:
            sql = """
            INSERT INTO cardiovascular_risk_assessment (
                user_id, name, assessment_date,
                risk_score, risk_grade,
                blood_pressure_systolic, blood_pressure_diastolic,
                blood_sugar, total_cholesterol,
                smoking, recommendation
            ) VALUES (
                %s, %s, %s,
                %s, %s,
                %s, %s,
                %s, %s,
                %s, %s
            )
            """

            values = (
                user_id,
                data.get('name'),
                data.get('assessment_date'),
                data.get('risk_score'),
                data.get('risk_grade'),
                data.get('blood_pressure_systolic'),
                data.get('blood_pressure_diastolic'),
                data.get('blood_sugar'),
                data.get('total_cholesterol'),
                data.get('smoking'),
                data.get('recommendation')
            )

            cursor.execute(sql, values)
            connection.commit()
            print(f"✅ 심뇌혈관질환 위험평가 데이터 입력 완료 (ID: {cursor.lastrowid})")
            return cursor.lastrowid

    except Exception as e:
        print(f"❌ 심뇌혈관질환 위험평가 데이터 입력 실패: {str(e)}")
        connection.rollback()
        return None

def main():
    print("=" * 100)
    print("건강검진 데이터베이스 테이블 생성 및 데이터 입력")
    print("=" * 100)

    # 데이터베이스 연결
    connection = create_connection()
    if not connection:
        return

    try:
        # 1. 테이블 생성
        if not create_tables(connection):
            return

        # 2. JSON 파일에서 데이터 로드
        print("\n" + "=" * 100)
        print("JSON 파일에서 데이터 로드 중...")
        print("=" * 100)

        with open('health_check_results.json', 'r', encoding='utf-8') as f:
            results = json.load(f)

        # 3. 데이터 입력
        print("\n" + "=" * 100)
        print("데이터 입력 시작")
        print("=" * 100)

        user_id = 1  # 테스트용 user_id (실제로는 로그인한 사용자 ID 사용)

        # 일반건강검진
        if 'general' in results:
            print("\n1. 일반건강검진 데이터 입력")
            insert_general_health_check(connection, results['general'], user_id)

        # 위암 검진
        if 'stomach' in results:
            print("\n2. 위암검진 데이터 입력")
            insert_stomach_cancer_check(connection, results['stomach'], user_id)

        # 간암 검진
        if 'liver' in results:
            print("\n3. 간암검진 데이터 입력")
            insert_liver_cancer_check(connection, results['liver'], user_id)

        # 대장암 검진
        if 'colon' in results:
            print("\n4. 대장암검진 데이터 입력")
            insert_colon_cancer_check(connection, results['colon'], user_id)

        # 심뇌혈관질환 위험평가
        if 'cardiovascular' in results:
            print("\n5. 심뇌혈관질환 위험평가 데이터 입력")
            insert_cardiovascular_risk(connection, results['cardiovascular'], user_id)

        print("\n" + "=" * 100)
        print("✅ 모든 작업이 성공적으로 완료되었습니다!")
        print("=" * 100)

    except Exception as e:
        print(f"\n❌ 오류 발생: {str(e)}")

    finally:
        if connection:
            connection.close()
            print("\n데이터베이스 연결 종료")

if __name__ == '__main__':
    main()
