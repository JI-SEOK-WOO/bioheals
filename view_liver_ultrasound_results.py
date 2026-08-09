# -*- coding: utf-8 -*-
"""
간초음파 영상 분석 결과 조회 및 표시
"""

import sys
import pymysql
import os
from PIL import Image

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

def view_liver_ultrasound_results(user_id=1):
    """간초음파 검진 결과 조회"""

    print("=" * 100)
    print("간초음파 검진 결과 조회")
    print("=" * 100)

    conn = pymysql.connect(**DB_CONFIG)
    cur = conn.cursor()

    # 간초음파 검진 결과 조회
    cur.execute("""
        SELECT id, user_id, name, exam_date, institution_name,
               ultrasound_result, ultrasound_findings, afp, afp_status,
               judgment, recommendation, created_at, updated_at
        FROM liver_cancer_check
        WHERE user_id = %s
        ORDER BY exam_date DESC
    """, (user_id,))

    rows = cur.fetchall()

    if not rows:
        print("\n간초음파 검진 결과가 없습니다.")
        conn.close()
        return

    for idx, row in enumerate(rows, 1):
        print(f"\n{'='*100}")
        print(f"검진 {idx}")
        print(f"{'='*100}")

        print(f"\n[기본 정보]")
        print(f"  ID: {row[0]}")
        print(f"  이름: {row[2]}")
        print(f"  검진일: {row[3]}")
        print(f"  검진기관: {row[4]}")

        print(f"\n[검사 결과]")
        print(f"  초음파 결과: {row[5] if row[5] else 'N/A'}")

        if row[7]:  # AFP
            print(f"  AFP: {row[7]} ng/mL")
            print(f"  AFP 상태: {row[8] if row[8] else 'N/A'}")

        print(f"\n[초음파 소견]")
        if row[6]:
            for line in row[6].split('\n'):
                print(f"  {line}")
        else:
            print("  소견 없음")

        print(f"\n[판정 및 권고]")
        print(f"  판정: {row[9] if row[9] else 'N/A'}")
        print(f"  권고사항: {row[10] if row[10] else 'N/A'}")

        print(f"\n[시스템 정보]")
        print(f"  생성일시: {row[11]}")
        print(f"  수정일시: {row[12] if row[12] else 'N/A'}")

    conn.close()

def view_saved_images(image_dir='liver_ultrasound_images'):
    """저장된 간초음파 이미지 목록 표시"""

    print("\n" + "=" * 100)
    print("저장된 간초음파 이미지")
    print("=" * 100)

    if not os.path.exists(image_dir):
        print(f"\n이미지 폴더가 없습니다: {image_dir}")
        return

    image_files = [f for f in os.listdir(image_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
    image_files.sort()

    if not image_files:
        print(f"\n이미지 파일이 없습니다.")
        return

    print(f"\n총 {len(image_files)}개 이미지 저장됨:")
    for idx, img_file in enumerate(image_files, 1):
        file_path = os.path.join(image_dir, img_file)
        file_size = os.path.getsize(file_path)
        print(f"  {idx}. {img_file} ({file_size:,} bytes)")

    print(f"\n📁 이미지 위치: {os.path.abspath(image_dir)}")

def show_statistics():
    """통계 정보 표시"""

    print("\n" + "=" * 100)
    print("간초음파 검진 통계")
    print("=" * 100)

    conn = pymysql.connect(**DB_CONFIG)
    cur = conn.cursor()

    # 총 검진 건수
    cur.execute("SELECT COUNT(*) FROM liver_cancer_check")
    total_count = cur.fetchone()[0]
    print(f"\n총 검진 건수: {total_count}건")

    # 최근 검진일
    cur.execute("SELECT MAX(exam_date) FROM liver_cancer_check")
    latest_date = cur.fetchone()[0]
    if latest_date:
        print(f"최근 검진일: {latest_date}")

    # 검진기관별 통계
    cur.execute("""
        SELECT institution_name, COUNT(*) as cnt
        FROM liver_cancer_check
        GROUP BY institution_name
        ORDER BY cnt DESC
    """)

    institutions = cur.fetchall()
    if institutions:
        print(f"\n[검진기관별]")
        for inst_name, cnt in institutions:
            print(f"  {inst_name}: {cnt}건")

    conn.close()

def main():
    """메인 함수"""

    # 1. 데이터베이스 결과 조회
    view_liver_ultrasound_results(user_id=1)

    # 2. 저장된 이미지 목록
    view_saved_images()

    # 3. 통계 정보
    show_statistics()

    print("\n" + "=" * 100)
    print("✅ 결과 조회 완료!")
    print("=" * 100)

    print("\n[추가 확인 방법]")
    print("  1. 이미지 파일: liver_ultrasound_images 폴더 확인")
    print("  2. 웹 인터페이스: http://localhost:5000 에서 확인 (서버 실행 시)")
    print("  3. 데이터베이스: liver_cancer_check 테이블 직접 조회")

if __name__ == '__main__':
    main()
