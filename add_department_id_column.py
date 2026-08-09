#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""users 테이블에 department_id 컬럼 추가"""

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
        
        # 먼저 departments 테이블이 존재하는지 확인
        cursor.execute("SHOW TABLES LIKE 'departments'")
        if not cursor.fetchone():
            print("departments 테이블이 없습니다. 먼저 departments 테이블을 생성해주세요.")
            cursor.close()
            connection.close()
            return
        
        # users 테이블에 department_id 컬럼이 이미 있는지 확인
        cursor.execute("SHOW COLUMNS FROM users LIKE 'department_id'")
        if cursor.fetchone():
            print("users.department_id 컬럼이 이미 존재합니다.")
        else:
            print("users 테이블에 department_id 컬럼 추가 중...")
            try:
                # 외래키 제약조건을 나중에 추가하기 위해 먼저 컬럼만 추가
                cursor.execute("ALTER TABLE users ADD COLUMN department_id BIGINT NULL")
                print("컬럼 추가 완료")
                
                # 외래키 제약조건 추가
                cursor.execute("""
                    ALTER TABLE users 
                    ADD CONSTRAINT fk_users_department 
                    FOREIGN KEY (department_id) REFERENCES departments(id)
                """)
                print("외래키 제약조건 추가 완료")
                connection.commit()
            except Exception as e:
                error_msg = str(e)
                if 'Duplicate column name' in error_msg:
                    print("컬럼이 이미 존재합니다.")
                elif 'Duplicate key name' in error_msg:
                    print("외래키가 이미 존재합니다.")
                else:
                    print(f"오류: {error_msg}")
                    connection.rollback()
        
        # 최종 확인
        cursor.execute("SHOW COLUMNS FROM users LIKE 'department_id'")
        if cursor.fetchone():
            print("[OK] users.department_id 컬럼이 존재합니다.")
        else:
            print("[FAIL] users.department_id 컬럼이 없습니다.")
        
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
