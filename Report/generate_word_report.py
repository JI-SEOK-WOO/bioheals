# -*- coding: utf-8 -*-
"""
개발완료보고서를 MS Word 형식으로 변환하는 스크립트
"""
import sys
import os

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

try:
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
except ImportError:
    print("❌ python-docx 라이브러리가 설치되지 않았습니다.")
    print("다음 명령어로 설치하세요: pip install python-docx")
    sys.exit(1)

def create_word_report():
    """개발완료보고서를 Word 문서로 생성"""
    
    # Word 문서 생성
    doc = Document()
    
    # 기본 스타일 설정
    style = doc.styles['Normal']
    style.font.name = '맑은 고딕'
    style.font.size = Pt(11)
    style._element.rPr.rFonts.set(qn('w:eastAsia'), '맑은 고딕')
    
    # 제목
    title = doc.add_heading('AI 질병진단 치료가이드 챗봇시스템 개발완료보고서', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 목차
    doc.add_heading('📋 목차', 1)
    toc_items = [
        '프로젝트 개요',
        '시스템 주요 기능',
        '기술 스택',
        '시스템 구조',
        '주요 화면 및 기능',
        '개발 완료 사항',
        '향후 계획'
    ]
    for item in toc_items:
        p = doc.add_paragraph(item, style='List Bullet')
    
    doc.add_page_break()
    
    # 1. 프로젝트 개요
    doc.add_heading('프로젝트 개요', 1)
    
    doc.add_heading('프로젝트명', 2)
    doc.add_paragraph('BioHeals - AI 기반 질병진단 및 치료가이드 챗봇시스템')
    
    doc.add_heading('개발 목적', 2)
    purpose_items = [
        'Harrison 내과학 기반 체계적인 증상 분석 및 진단 지원',
        '건강검진 결과서 자동 파싱 및 분석',
        'AI 기반 맞춤형 치료 가이드 제공',
        '병원 및 치료 방법 정보 제공'
    ]
    for item in purpose_items:
        doc.add_paragraph(item, style='List Bullet')
    
    doc.add_heading('개발 기간', 2)
    doc.add_paragraph('2024년 ~ 2025년')
    
    doc.add_page_break()
    
    # 2. 시스템 주요 기능
    doc.add_heading('시스템 주요 기능', 1)
    
    doc.add_heading('1. AI 문진 시스템', 2)
    doc.add_paragraph('Harrison 내과학 기반 구조화된 문진', style='List Bullet')
    doc.add_paragraph('• 증상 기술 (시작 시기, 진행 양상, 악화/완화 요인, 통증 강도 및 성질)', style='List Bullet 2')
    doc.add_paragraph('• 과거력 (만성질환, 심장질환, 호흡기질환, 암 병력, 수술 이력)', style='List Bullet 2')
    doc.add_paragraph('• 약물/알레르기 (현재 복용 약물, 항응고제, 스테로이드, 알레르기)', style='List Bullet 2')
    doc.add_paragraph('• 생활습관 (흡연, 음주, 수면, 스트레스)', style='List Bullet 2')
    doc.add_paragraph('• 위험요소 (가족력, 최근 여행, 감염 노출, 외상)', style='List Bullet 2')
    
    doc.add_heading('2. 건강검진 결과서 자동 분석', 2)
    doc.add_paragraph('지원 파일 형식: PDF, PNG, JPG, JPEG, WebP', style='List Bullet')
    doc.add_paragraph('OCR 기술: PaddleOCR 기반 한글/영어/특수문자 인식', style='List Bullet')
    doc.add_paragraph('자동 파싱 항목:', style='List Bullet')
    doc.add_paragraph('  - 일반 건강검진: 키/몸무게, BMI, 혈압, 혈색소, 공복혈당, 콜레스테롤, 간기능, 신장기능 등', style='List Bullet 2')
    doc.add_paragraph('  - 5종 암 검진: 위암, 간암, 대장암, 유방암, 자궁경부암 검진 결과', style='List Bullet 2')
    doc.add_paragraph('  - 심뇌혈관질환 위험평가: 혈압, 공복혈당 등', style='List Bullet 2')
    
    doc.add_heading('3. AI 진단 프로세스 (Harrison 기반 5단계)', 2)
    doc.add_paragraph('1차: RED FLAGS 체크 - 응급 신호 감지 및 즉시 응급실 권고', style='List Bullet')
    doc.add_paragraph('2차: 증상 기반 계통 분류 - 호흡기/심혈관/소화기/신경/내분비 계통 분류', style='List Bullet')
    doc.add_paragraph('3차: 질환 확률 분석 - 가능성 있는 질환을 확률(%)로 제시', style='List Bullet')
    doc.add_paragraph('4차: 검사 추천 - 증상별 권장 검사 (1차/2차 검사)', style='List Bullet')
    doc.add_paragraph('5차: 초기 치료 가이드 - 1차 진료 기준 치료 방향 제시', style='List Bullet')
    
    doc.add_heading('4. 의료영상 AI 분석', 2)
    doc.add_paragraph('지원 형식: PNG, JPG, JPEG, WebP', style='List Bullet')
    doc.add_paragraph('AI Vision API 기반 의료영상 분석', style='List Bullet')
    doc.add_paragraph('HIRA API 연동: 건강보험심사평가원 의료영상 정보 조회', style='List Bullet')
    
    doc.add_heading('5. 치료 방법 및 병원 정보 제공', 2)
    doc.add_paragraph('치료 방법 비교 테이블: 치료 효과, 부작용, 치유율, 사망률, 비용, 병원명, 진료과, 예약 정보', style='List Bullet')
    doc.add_paragraph('카카오맵 API 연동: 병원 위치 검색 및 지도 표시', style='List Bullet')
    doc.add_paragraph('국립암센터 데이터 연동: 간암 치료 정보 제공', style='List Bullet')
    
    doc.add_heading('6. AI 추가 상담', 2)
    doc.add_paragraph('ChatGPT API 기반 추가 질문 응답', style='List Bullet')
    doc.add_paragraph('문진 결과 기반 컨텍스트 제공', style='List Bullet')
    
    doc.add_page_break()
    
    # 3. 기술 스택
    doc.add_heading('기술 스택', 1)
    
    doc.add_heading('Backend', 2)
    backend_items = [
        'Python 3.x',
        'Flask - 웹 프레임워크',
        'MySQL - 데이터베이스',
        'PaddleOCR - OCR 엔진',
        'OpenAI API - GPT 모델 (GPT-3.5-turbo, GPT-4)',
        'Groq API - 빠른 추론을 위한 대체 API',
        'HIRA API - 건강보험심사평가원 의료영상 정보'
    ]
    for item in backend_items:
        doc.add_paragraph(item, style='List Bullet')
    
    doc.add_heading('Frontend', 2)
    frontend_items = [
        'Vue.js 3 - 프론트엔드 프레임워크',
        'Axios - HTTP 클라이언트',
        'Kakao Map API - 지도 서비스'
    ]
    for item in frontend_items:
        doc.add_paragraph(item, style='List Bullet')
    
    doc.add_heading('AI/ML', 2)
    ai_items = [
        'OpenAI GPT-3.5-turbo / GPT-4 - 자연어 처리',
        'Groq API - 고속 추론',
        'PaddleOCR - 이미지 텍스트 인식'
    ]
    for item in ai_items:
        doc.add_paragraph(item, style='List Bullet')
    
    doc.add_page_break()
    
    # 4. 시스템 구조
    doc.add_heading('시스템 구조', 1)
    doc.add_paragraph('BioHeals/')
    doc.add_paragraph('├── app.py                    # Flask 백엔드 메인 서버', style='List Bullet 2')
    doc.add_paragraph('├── frontend/                 # Vue.js 프론트엔드', style='List Bullet 2')
    doc.add_paragraph('│   ├── src/', style='List Bullet 2')
    doc.add_paragraph('│   │   ├── views/', style='List Bullet 2')
    doc.add_paragraph('│   │   │   ├── FormPage.vue      # 문진 페이지', style='List Bullet 2')
    doc.add_paragraph('│   │   │   └── ResultPage.vue    # 결과 페이지', style='List Bullet 2')
    doc.add_paragraph('│   │   └── components/', style='List Bullet 2')
    doc.add_paragraph('│   │       ├── HealthCheckUploadCard.vue', style='List Bullet 2')
    doc.add_paragraph('│   │       └── UploadSection.vue', style='List Bullet 2')
    doc.add_paragraph('├── parse_health_check_improved_v3.py  # 건강검진 파싱 로직', style='List Bullet 2')
    doc.add_paragraph('├── InternalMedicine/         # Harrison 내과학 자료', style='List Bullet 2')
    doc.add_paragraph('└── Report/                   # 개발보고서 및 스크린샷', style='List Bullet 2')
    
    doc.add_page_break()
    
    # 5. 주요 화면 및 기능
    doc.add_heading('주요 화면 및 기능', 1)
    
    doc.add_heading('1. 문진 화면 (문진1.PNG ~ 문진5.PNG)', 2)
    doc.add_paragraph('Harrison 기반 구조화된 문진 폼', style='List Bullet')
    doc.add_paragraph('  - 증상 기술 섹션', style='List Bullet 2')
    doc.add_paragraph('  - 과거력 섹션', style='List Bullet 2')
    doc.add_paragraph('  - 약물/알레르기 섹션', style='List Bullet 2')
    doc.add_paragraph('  - 생활습관 섹션', style='List Bullet 2')
    doc.add_paragraph('  - 위험요소 섹션', style='List Bullet 2')
    doc.add_paragraph('실시간 유효성 검사', style='List Bullet')
    doc.add_paragraph('진행 상황 표시', style='List Bullet')
    
    doc.add_heading('2. 건강검진 결과서 업로드', 2)
    doc.add_paragraph('일반 건강검진 결과서 (서일반건강검진_결과통보서.PNG 1~5)', style='List Bullet')
    doc.add_paragraph('  - OCR 기반 자동 파싱', style='List Bullet 2')
    doc.add_paragraph('  - 혈압, 혈색소, 공복혈당, 콜레스테롤, 간기능, 신장기능 등 자동 추출', style='List Bullet 2')
    doc.add_paragraph('5종 암 검진 결과서', style='List Bullet')
    doc.add_paragraph('  - 위암 검진 결과통보서 (위암검진결과통보서.PNG 1~2)', style='List Bullet 2')
    doc.add_paragraph('  - 간암 검진 결과통보서 (간암검진결과통보서.PNG 1~2)', style='List Bullet 2')
    doc.add_paragraph('  - 대장암 검진 결과통보서 (대장암검진결과통보서.PNG 1~2)', style='List Bullet 2')
    doc.add_paragraph('심뇌혈관질환 위험평가 (심뇌혈관질환위험평가.PNG 1~2)', style='List Bullet')
    doc.add_paragraph('  - 혈압, 공복혈당 등 자동 추출', style='List Bullet 2')
    
    doc.add_heading('3. 의료영상 업로드 (의료영상업로드.PNG 1~3)', 2)
    doc.add_paragraph('다중 파일 업로드 지원', style='List Bullet')
    doc.add_paragraph('AI Vision API 기반 분석', style='List Bullet')
    doc.add_paragraph('HIRA API 연동 의료영상 정보 조회', style='List Bullet')
    
    doc.add_heading('4. AI 분석 결과 (AI분석결과.PNG 1~5)', 2)
    doc.add_paragraph('Harrison 기반 5단계 진단 프로세스', style='List Bullet')
    doc.add_paragraph('  1. RED FLAGS 체크', style='List Bullet 2')
    doc.add_paragraph('  2. 증상 계통 분류', style='List Bullet 2')
    doc.add_paragraph('  3. 질환 확률 분석', style='List Bullet 2')
    doc.add_paragraph('  4. 검사 추천', style='List Bullet 2')
    doc.add_paragraph('  5. 초기 치료 가이드', style='List Bullet 2')
    doc.add_paragraph('치료 방법 비교 테이블', style='List Bullet')
    doc.add_paragraph('  - 치료 방법명, 효과, 부작용, 치유율, 사망률, 비용, 병원명, 진료과, 예약 정보', style='List Bullet 2')
    doc.add_paragraph('병원 지도 연동', style='List Bullet')
    doc.add_paragraph('  - 카카오맵 API 기반 병원 위치 표시', style='List Bullet 2')
    doc.add_paragraph('  - 병원 정보 인포윈도우', style='List Bullet 2')
    doc.add_paragraph('건강검진 결과 분석', style='List Bullet')
    doc.add_paragraph('  - 업로드된 건강검진 결과서 자동 분석', style='List Bullet 2')
    doc.add_paragraph('  - AI 닥터 전문 분석 제공', style='List Bullet 2')
    doc.add_paragraph('의료영상 AI 분석', style='List Bullet')
    doc.add_paragraph('  - 업로드된 의료영상 자동 분석', style='List Bullet 2')
    doc.add_paragraph('  - AI Vision API 기반 상세 분석 결과 제공', style='List Bullet 2')
    doc.add_paragraph('  - HIRA API 연동 의료영상 정보 조회', style='List Bullet 2')
    doc.add_paragraph('  - 이미지별 개별 분석 결과 표시', style='List Bullet 2')
    doc.add_paragraph('  - 의료영상 미리보기 및 분석 내용 상세 표시', style='List Bullet 2')
    doc.add_paragraph('  - 분석 항목:', style='List Bullet 2')
    doc.add_paragraph('    • 영상 종류 및 촬영 각도', style='List Bullet 3')
    doc.add_paragraph('    • 관찰 구조물 및 해부학적 구조', style='List Bullet 3')
    doc.add_paragraph('    • 장기 상태 (크기, 형태, 밀도, 위치, 이상 소견)', style='List Bullet 3')
    doc.add_paragraph('    • 특이 소견 및 병리적 변화', style='List Bullet 3')
    doc.add_paragraph('    • 주변 구조물 분석', style='List Bullet 3')
    doc.add_paragraph('    • 임상 권고사항', style='List Bullet 3')
    doc.add_paragraph('  - HIRA 의료영상 정보:', style='List Bullet 2')
    doc.add_paragraph('    • 의료영상 검사 코드 및 설명', style='List Bullet 3')
    doc.add_paragraph('    • 검사 비용 정보', style='List Bullet 3')
    doc.add_paragraph('    • 평균 비용 표시', style='List Bullet 3')
    doc.add_paragraph('의료영상 AI 분석', style='List Bullet')
    doc.add_paragraph('  - 업로드된 의료영상 자동 분석', style='List Bullet 2')
    doc.add_paragraph('  - AI Vision API 기반 상세 분석 결과 제공', style='List Bullet 2')
    doc.add_paragraph('  - HIRA API 연동 의료영상 정보 조회', style='List Bullet 2')
    doc.add_paragraph('  - 이미지별 개별 분석 결과 표시', style='List Bullet 2')
    doc.add_paragraph('  - 의료영상 미리보기 및 분석 내용 상세 표시', style='List Bullet 2')
    
    doc.add_page_break()
    
    # 6. 개발 완료 사항
    doc.add_heading('개발 완료 사항', 1)
    
    doc.add_heading('✅ 핵심 기능', 2)
    completed_items = [
        'Harrison 내과학 기반 구조화된 문진 시스템',
        '건강검진 결과서 OCR 및 자동 파싱 (PDF, PNG, JPG 지원)',
        'AI 기반 5단계 진단 프로세스',
        '의료영상 AI 분석 (AI Vision API)',
        '치료 방법 비교 테이블',
        '병원 정보 및 지도 연동 (카카오맵 API)',
        'AI 추가 상담 기능'
    ]
    for item in completed_items:
        doc.add_paragraph(f'☑ {item}', style='List Bullet')
    
    doc.add_heading('✅ 기술적 개선사항', 2)
    improvement_items = [
        'PaddleOCR 도입으로 한글/영어/특수문자 인식 정확도 향상',
        'OCR 오류 자동 보정 (예: 162 → 16.2, 105 → 1.05)',
        '다중 파일 업로드 지원',
        'API 키 자동 로테이션 (OpenAI, Groq)',
        '세션 스토리지 기반 데이터 관리',
        '반응형 UI/UX 개선'
    ]
    for item in improvement_items:
        doc.add_paragraph(f'☑ {item}', style='List Bullet')
    
    doc.add_heading('✅ 데이터 파싱 정확도 향상', 2)
    parsing_items = [
        '혈색소, 크레아티닌, eGFR 정확한 파싱',
        '키/몸무게 자동 계산 및 BMI 산출',
        '혈압, 공복혈당, 콜레스테롤 파싱',
        '검진일, 검사일자 자동 추출',
        '5종 암 검진 결과 파싱'
    ]
    for item in parsing_items:
        doc.add_paragraph(f'☑ {item}', style='List Bullet')
    
    doc.add_heading('✅ UI/UX 개선', 2)
    ui_items = [
        '좌측 정렬 적용 (오진사례, 동의보감 섹션)',
        '테이블 레이아웃 최적화',
        '긴 텍스트 자동 개행',
        '해리슨 진단 프로세스 시각화'
    ]
    for item in ui_items:
        doc.add_paragraph(f'☑ {item}', style='List Bullet')
    
    doc.add_page_break()
    
    # 7. 향후 계획
    doc.add_heading('향후 계획', 1)
    
    doc.add_heading('단기 계획', 2)
    short_term_items = [
        '사용자 인증 시스템 추가',
        '진단 이력 관리 기능',
        'PDF 리포트 다운로드 기능',
        '모바일 앱 개발'
    ]
    for item in short_term_items:
        doc.add_paragraph(f'☐ {item}', style='List Bullet')
    
    doc.add_heading('중장기 계획', 2)
    long_term_items = [
        '의료진 연동 기능',
        '실시간 상담 기능',
        '다국어 지원',
        'AI 모델 정확도 지속 개선',
        '추가 검진 항목 지원 확대'
    ]
    for item in long_term_items:
        doc.add_paragraph(f'☐ {item}', style='List Bullet')
    
    doc.add_page_break()
    
    # 참고 자료
    doc.add_heading('참고 자료', 1)
    
    doc.add_heading('스크린샷', 2)
    screenshot_items = [
        '문진 화면: 문진1.PNG ~ 문진5.PNG',
        '건강검진 결과서: 서일반건강검진_결과통보서.PNG (1~5)',
        '암 검진 결과서: 위암검진결과통보서.PNG, 간암검진결과통보서.PNG, 대장암검진결과통보서.PNG',
        '심뇌혈관질환: 심뇌혈관질환위험평가.PNG (1~2)',
        '의료영상: 의료영상업로드.PNG (1~3)',
        'AI 분석 결과: AI분석결과.PNG (1~5)'
    ]
    for item in screenshot_items:
        doc.add_paragraph(item, style='List Bullet')
    
    doc.add_heading('기술 문서', 2)
    doc_items = [
        'InternalMedicine/BIOHEALS_AI_Doctor_Harrison_Summary.txt - Harrison 내과학 요약',
        'TREATMENT_HOSPITAL_LINK_GUIDE.md - 치료 방법 테이블 병원 링크 기능 가이드',
        'HEALTH_CHECK_UPGRADE_GUIDE.md - 건강검진 파싱 업그레이드 가이드'
    ]
    for item in doc_items:
        doc.add_paragraph(item, style='List Bullet')
    
    # 개발팀
    doc.add_page_break()
    doc.add_heading('개발팀', 1)
    doc.add_paragraph('BioHeals 개발팀')
    
    # 작성일
    doc.add_heading('작성일', 1)
    doc.add_paragraph('2025년 12월')
    
    # 비고
    doc.add_heading('비고', 1)
    note_items = [
        '본 시스템은 의료 진단을 대체하는 것이 아닌, 참고용 정보 제공을 목적으로 합니다.',
        '정확한 진단은 반드시 의료 전문가에게 받아야 합니다.',
        'AI 분석 결과는 참고용이며, 최종 진단은 병원에서 받아야 합니다.'
    ]
    for item in note_items:
        doc.add_paragraph(item, style='List Bullet')
    
    # 파일 저장 (기존 파일이 열려있으면 다른 이름으로 저장)
    import time
    # 현재 스크립트의 디렉토리를 기준으로 경로 설정
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_path = os.path.join(script_dir, 'AI_질병진단_치료가이드_챗봇시스템_개발완료보고서')
    output_path = f"{base_path}.docx"
    
    # 파일이 열려있으면 타임스탬프 추가
    if os.path.exists(output_path):
        try:
            # 파일이 열려있는지 확인
            with open(output_path, 'r+b'):
                pass
        except PermissionError:
            # 파일이 열려있으면 새 이름으로 저장
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            output_path = f"{base_path}_{timestamp}.docx"
            print(f"⚠️ 기존 파일이 열려있어 새 파일명으로 저장합니다: {output_path}")
    
    doc.save(output_path)
    print(f"✅ Word 문서 생성 완료: {output_path}")

if __name__ == '__main__':
    try:
        create_word_report()
    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()

