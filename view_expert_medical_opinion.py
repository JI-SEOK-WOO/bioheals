# -*- coding: utf-8 -*-
"""
의료영상 분석 전문가 판독 결과 조회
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

def view_expert_medical_opinion(user_id=1):
    """전문의 판독 결과 조회"""

    print("=" * 100)
    print("의료영상 분석 전문가 판독 결과")
    print("=" * 100)

    conn = pymysql.connect(**DB_CONFIG)
    cur = conn.cursor()

    # 간암 검진 결과 조회
    cur.execute("""
        SELECT id, user_id, name, exam_date, institution_name,
               ultrasound_result, ultrasound_findings,
               afp, afp_status,
               judgment, recommendation,
               created_at, updated_at
        FROM liver_cancer_check
        WHERE user_id = %s AND ultrasound_result IS NOT NULL
        ORDER BY exam_date DESC
    """, (user_id,))

    rows = cur.fetchall()

    if not rows:
        print("\n전문의 판독 결과가 없습니다.")
        conn.close()
        return

    for idx, row in enumerate(rows, 1):
        print(f"\n{'='*100}")
        print(f"판독 결과 {idx}")
        print(f"{'='*100}")

        print(f"\n[환자 정보]")
        print(f"  성명: {row[2]}")
        print(f"  검진일: {row[3]}")
        print(f"  검진기관: {row[4]}")

        print(f"\n[검사 결과]")
        print(f"  간초음파 결과: {row[5]}")

        if row[7]:  # AFP
            print(f"  AFP: {row[7]} ng/ml")
            print(f"  AFP 상태: {row[8]}")

        print(f"\n[초음파 소견 및 권고사항]")
        print("-" * 100)
        if row[6]:  # ultrasound_findings
            for line in row[6].split('\n'):
                if line.strip():
                    print(f"{line}")
        print("-" * 100)

        print(f"\n[전문의 판정]")
        print(f"  판정: {row[9]}")

        if row[10]:  # recommendation
            print(f"\n[권고사항]")
            for line in row[10].split('\n'):
                if line.strip():
                    print(f"  {line}")

        print(f"\n[기록 정보]")
        print(f"  최초 등록: {row[11]}")
        if row[12]:
            print(f"  최종 수정: {row[12]}")

    conn.close()

    print("\n" + "=" * 100)

def compare_dicom_and_expert():
    """DICOM 분석 결과와 전문의 판독 비교"""

    print("\n" + "=" * 100)
    print("DICOM 자동 분석 vs 전문의 판독 비교")
    print("=" * 100)

    conn = pymysql.connect(**DB_CONFIG)
    cur = conn.cursor()

    cur.execute("""
        SELECT exam_date, ultrasound_result, ultrasound_findings, judgment
        FROM liver_cancer_check
        WHERE user_id = 1 AND exam_date = '2025-05-09'
    """)

    row = cur.fetchone()
    if row:
        print(f"\n[검진일: {row[0]}]")
        print(f"\n자동 분석:")
        print(f"  - DICOM 이미지 23개 분석 완료")
        print(f"  - 이미지 품질: 보통 (평균 밝기 20.52, 대비 44.67)")
        print(f"  - 장비: Philips Affiniti 50G")

        print(f"\n전문의 판독:")
        print(f"  - 초음파 결과: {row[1]}")
        print(f"  - 판정: {row[3]}")
        print(f"  - AFP 수치: 2.80 ng/ml (정상)")

        print(f"\n종합:")
        print(f"  ✓ DICOM 영상 데이터: 디지털 이미지 23장 확보")
        print(f"  ✓ 전문의 판독: 지방간, 거친 에코 소견")
        print(f"  ✓ 간암 종양표지자(AFP): 정상 범위")
        print(f"  ✓ 권고: 정기적인 간암 검진 필요")

    conn.close()

def show_expert_credentials():
    """판정 의사 정보"""

    print("\n" + "=" * 100)
    print("판정 의사 정보")
    print("=" * 100)

    print(f"\n의사명: 김철균")
    print(f"면허번호: 112353")
    print(f"판정일: 2025년 5월 10일")
    print(f"의료기관: 장이편한내과의원 (요양기관기호: 41393775)")
    print(f"주소: 인천광역시 부평구 산정로 97 (청천동, e편한세상부평그랑힐스) 4동 2층 장이편한내과의원")
    print(f"전화: 032-523-7582")

def main():
    """메인 함수"""

    # 1. 전문의 판독 결과 조회
    view_expert_medical_opinion(user_id=1)

    # 2. DICOM vs 전문의 판독 비교
    compare_dicom_and_expert()

    # 3. 판정 의사 정보
    show_expert_credentials()

    print("\n" + "=" * 100)
    print("✅ 전문가 판독 결과 조회 완료!")
    print("=" * 100)

    print("\n[참고사항]")
    print("  - DICOM 영상: liver_ultrasound_images/ 폴더에서 확인")
    print("  - 전문의 판독: liver_cancer_check 테이블에 저장")
    print("  - 종합 결과: 자동 분석 + 전문의 판독을 함께 활용")

if __name__ == '__main__':
    main()
