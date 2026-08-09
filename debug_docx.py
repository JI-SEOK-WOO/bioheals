# -*- coding: utf-8 -*-
"""
DOCX 파일 구조 확인 스크립트
"""

import sys

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

from docx import Document

docx_path = 'CheckUp/일반건강검진_결과통보서.docx'

try:
    print("=" * 100)
    print(f"DOCX 파일 분석: {docx_path}")
    print("=" * 100)

    doc = Document(docx_path)

    # 단락 수
    print(f"\n총 단락 수: {len(doc.paragraphs)}")
    print("\n단락 내용:")
    for i, paragraph in enumerate(doc.paragraphs[:20]):  # 처음 20개만
        if paragraph.text.strip():
            print(f"  [{i}] {paragraph.text[:100]}")

    # 표 수
    print(f"\n총 표 수: {len(doc.tables)}")
    print("\n표 내용:")
    for i, table in enumerate(doc.tables[:5]):  # 처음 5개 표만
        print(f"\n[표 {i+1}] - {len(table.rows)} 행 x {len(table.columns)} 열")
        for j, row in enumerate(table.rows[:10]):  # 각 표의 처음 10행만
            row_text = " | ".join([cell.text.strip() for cell in row.cells])
            if row_text.strip():
                print(f"  행 {j}: {row_text[:200]}")

except Exception as e:
    print(f"❌ 오류: {str(e)}")
    import traceback
    traceback.print_exc()
