#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""CRM 테이블 존재 확인"""

import pymysql
import sys

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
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

def main():
    try:
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        print("=" * 50)
        print("CRM 테이블 존재 확인")
        print("=" * 50)
        
        tables_to_check = [
            'departments',
            'appointments',
            'medical_records',
            'medical_images',
            'medical_certificates'
        ]
        
        all_ok = True
        for table in tables_to_check:
            cursor.execute(f"SHOW TABLES LIKE '{table}'")
            if cursor.fetchone():
                # 컬럼 개수 확인
                cursor.execute(f"SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = '{table}'")
                col_count = cursor.fetchone()[0]
                print(f"[OK] {table} (컬럼: {col_count}개)")
            else:
                print(f"[FAIL] {table} 테이블이 없습니다.")
                all_ok = False
        
        # users.department_id 확인
        cursor.execute("SHOW COLUMNS FROM users LIKE 'department_id'")
        if cursor.fetchone():
            print(f"[OK] users.department_id")
        else:
            print(f"[FAIL] users.department_id 컬럼이 없습니다.")
            all_ok = False
        
        # departments 테이블 데이터 확인
        cursor.execute("SELECT COUNT(*) FROM departments")
        dept_count = cursor.fetchone()[0]
        print(f"\n기본 진료과 데이터: {dept_count}개")
        
        if dept_count > 0:
            cursor.execute("SELECT name FROM departments LIMIT 5")
            depts = cursor.fetchall()
            print("  - " + ", ".join([d[0] for d in depts]))
        
        print("\n" + "=" * 50)
        if all_ok:
            print("모든 테이블이 정상적으로 생성되었습니다!")
        else:
            print("일부 테이블/컬럼이 누락되었습니다.")
        print("=" * 50)
        
        cursor.close()
        connection.close()
        
    except Exception as e:
        print(f"오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()








<<<<<<< HEAD

=======
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
