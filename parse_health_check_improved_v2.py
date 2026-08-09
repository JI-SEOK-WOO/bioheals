# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# parse_health_check_improved_v2.py
# 일반건강검진 결과통보서 PDF → OCR → 파싱 → 구조화 → 출력 → DB 저장
# 완전 재작성된 안정·정확·확장형 파싱 엔진 v2
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

import re
import json
import os

try:
    from pdf2image import convert_from_bytes
    from paddleocr import PaddleOCR
    import numpy as np
    from PIL import Image
    OCR_AVAILABLE = True
    # PaddleOCR 초기화 (한 번만 수행)
    _paddleocr_reader = None
    def get_paddleocr_reader():
        global _paddleocr_reader
        if _paddleocr_reader is None:
            print("🔧 PaddleOCR 초기화 중...")
            _paddleocr_reader = PaddleOCR(use_textline_orientation=True, lang='korean')
            print("✅ PaddleOCR 초기화 완료")
        return _paddleocr_reader
except Exception as e:
    print(f"⚠️ PaddleOCR 초기화 실패: {e}")
    OCR_AVAILABLE = False
    def get_paddleocr_reader():
        raise Exception("PaddleOCR을 사용할 수 없습니다.")

try:
    import pymysql
    DB_AVAILABLE = True
except:
    DB_AVAILABLE = False


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 도구 함수 (값 정규화, 숫자 변환 등)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def to_float(val):
    if val is None:
        return None
    try:
        return float(val)
    except:
        return None


def extract_number(text):
    if not text:
        return None
    m = re.search(r"(\d+\.?\d*)", text)
    return float(m.group(1)) if m else None


def clean_text(text):
    if not text:
        return ""
    text = re.sub(r"[^\S\r\n]+", " ", text)  # 여러 공백 단일화
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# PDF → OCR 텍스트 추출
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def extract_pdf_text(pdf_path):
    if not OCR_AVAILABLE:
        print("OCR 라이브러리 누락 - 텍스트 추출 불가")
        return None

    try:
        with open(pdf_path, "rb") as f:
            file_bytes = f.read()

        images = convert_from_bytes(file_bytes, dpi=300)
        final_text = ""
        ocr = get_paddleocr_reader()

        for idx, img in enumerate(images):
            # PaddleOCR로 텍스트 추출
            img_array = np.array(img)
            results = ocr.ocr(img_array, cls=True)
            text_lines = []
            if results and results[0]:
                for line in results[0]:
                    if line and len(line) >= 2:
                        text_lines.append(line[1][0])
            page_text = "\n".join(text_lines)
            final_text += f"\n\n===== PAGE {idx+1} =====\n\n" + page_text

        return clean_text(final_text)

    except Exception as e:
        print(f"OCR 오류 발생: {e}")
        return None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 파싱 주요 구조
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def parse_health_check_v2(ocr_text):
    """
    전체 OCR 원문에서 각 섹션을 구조적으로 추출하여 JSON 구조로 반환.
    """

    data = {
        "basic": {},
        "metrics": {},
        "blood": {},
        "urine": {},
        "xray": {},
        "history": {},
        "cancer_screening": {},
        "recommendations": {}
    }

    # ------------------------------------------------------
    # 1. 기본 정보 (성명, 생년월일, 검진일, 검진기관)
    # ------------------------------------------------------
    name_match = re.search(r"(성명|이름)\s*[:\s]\s*([가-힣]{2,4})", ocr_text)
    if name_match:
        data["basic"]["name"] = name_match.group(2)

    date_match = re.search(r"(검진일|검사일)[:\s]*(\d{4})[.\-년 ]*(\d{1,2})[.\-월 ]*(\d{1,2})", ocr_text)
    if date_match:
        y, m, d = date_match.group(2), date_match.group(3), date_match.group(4)
        data["basic"]["exam_date"] = f"{y}-{m.zfill(2)}-{d.zfill(2)}"

    inst_match = re.search(r"(검진기관|요양기관)[^\n]{0,5}([가-힣A-Za-z0-9\s]+(의원|병원|센터|내과))", ocr_text)
    if inst_match:
        data["basic"]["institution"] = clean_text(inst_match.group(2))

    # ------------------------------------------------------
    # 2. 계측 검사 (키, 몸무게, BMI, 허리둘레, 시력, 청력, 혈압)
    # ------------------------------------------------------

    height = extract_number(re.search(r"키[:\s]*([\d\.]+)", ocr_text).group(1) if re.search(r"키[:\s]*([\d\.]+)", ocr_text) else None)
    weight = extract_number(re.search(r"(몸무게|체중)[:\s]*([\d\.]+)", ocr_text).group(2) if re.search(r"(몸무게|체중)[:\s]*([\d\.]+)", ocr_text) else None)
    waist = extract_number(re.search(r"(허리둘레|복부둘레)[:\s]*([\d\.]+)", ocr_text).group(2) if re.search(r"(허리둘레|복부둘레)[:\s]*([\d\.]+)", ocr_text) else None)

    if height: data["metrics"]["height"] = height
    if weight: data["metrics"]["weight"] = weight

    # BMI
    bmi = None
    if height and weight:
        h_m = height / 100
        bmi = round(weight / (h_m * h_m), 1)
        data["metrics"]["bmi"] = bmi

    if waist: data["metrics"]["waist"] = waist

    # 시력
    vision_match = re.search(r"시력[^\d]*(\d\.?\d*)\s*\/\s*(\d\.?\d*)", ocr_text)
    if vision_match:
        data["metrics"]["vision_left"] = to_float(vision_match.group(1))
        data["metrics"]["vision_right"] = to_float(vision_match.group(2))

    # 청력
    hearing_match = re.search(r"청력[^\d]*(\d+)\s*\/\s*(\d+)", ocr_text)
    if hearing_match:
        data["metrics"]["hearing_left"] = int(hearing_match.group(1))
        data["metrics"]["hearing_right"] = int(hearing_match.group(2))

    # 혈압
    bp_match = re.search(r"(혈압|고혈압)[^\d]*(\d{2,3})\s*\/\s*(\d{2,3})", ocr_text)
    if bp_match:
        data["metrics"]["bp_sys"] = int(bp_match.group(2))
        data["metrics"]["bp_dia"] = int(bp_match.group(3))

    # ------------------------------------------------------
    # 3. 혈액 검사 (빈혈, 당뇨, 지질, 간기능, 신장)
    # ------------------------------------------------------

    # 혈색소
    hb_match = re.search(r"(혈색소|헤모글로빈)[^\d]*(\d+\.?\d*)", ocr_text)
    if hb_match:
        data["blood"]["hemoglobin"] = to_float(hb_match.group(2))

    # 공복혈당
    sugar_match = re.search(r"(공복혈당|혈당)[^\d]*(\d+\.?\d*)", ocr_text)
    if sugar_match:
        data["blood"]["blood_sugar"] = to_float(sugar_match.group(2))

    # 총콜레스테롤
    tc_match = re.search(r"(총\s*콜레스테롤|TC)[^\d]*(\d+\.?\d*)", ocr_text)
    if tc_match:
        data["blood"]["total_cholesterol"] = to_float(tc_match.group(2))

    # HDL / LDL / 중성지방
    hdl_match = re.search(r"HDL[^\d]*(\d+\.?\d*)", ocr_text)
    if hdl_match:
        data["blood"]["hdl"] = to_float(hdl_match.group(1))

    ldl_match = re.search(r"LDL[^\d]*(\d+\.?\d*)", ocr_text)
    if ldl_match:
        data["blood"]["ldl"] = to_float(ldl_match.group(1))

    tg_match = re.search(r"(중성지방|TG)[^\d]*(\d+\.?\d*)", ocr_text)
    if tg_match:
        data["blood"]["triglyceride"] = to_float(tg_match.group(2))

    # 간기능 (AST/ALT)
    ast_match = re.search(r"AST[^\d]*(\d+\.?\d*)", ocr_text)
    alt_match = re.search(r"ALT[^\d]*(\d+\.?\d*)", ocr_text)
    if ast_match: data["blood"]["ast"] = to_float(ast_match.group(1))
    if alt_match: data["blood"]["alt"] = to_float(alt_match.group(1))

    # γGTP
    ggtp_match = re.search(r"(γ|GGT|GTP)[^\d]*(\d+\.?\d*)", ocr_text)
    if ggtp_match:
        data["blood"]["ggtp"] = to_float(ggtp_match.group(2))

    # 신장 (Creatinine, eGFR)
    cr_match = re.search(r"(크레아티닌|Cr)[^\d]*(\d+\.?\d*)", ocr_text)
    if cr_match:
        data["blood"]["creatinine"] = to_float(cr_match.group(2))

    egfr_match = re.search(r"eGFR[^\d]*(\d+\.?\d*)", ocr_text)
    if egfr_match:
        data["blood"]["egfr"] = to_float(egfr_match.group(1))

    # ------------------------------------------------------
    # 4. 요검사
    # ------------------------------------------------------
    urine_protein = re.search(r"요단백[^\w]*(양성|음성|\+|\-)", ocr_text)
    if urine_protein:
        val = urine_protein.group(1)
        data["urine"]["protein"] = "양성" if val in ["+", "양성"] else "음성"

    urine_glucose = re.search(r"요당[^\w]*(양성|음성|\+|\-)", ocr_text)
    if urine_glucose:
        val = urine_glucose.group(1)
        data["urine"]["sugar"] = "양성" if val in ["+", "양성"] else "음성"

    # ------------------------------------------------------
    # 5. 흉부 X-ray
    # ------------------------------------------------------
    chest_match = re.search(r"(흉부|X-ray).*?(정상|이상|의심)", ocr_text)
    if chest_match:
        data["xray"]["result"] = chest_match.group(2)

    # ------------------------------------------------------
    # 6. 과거병력 / 진찰
    # ------------------------------------------------------
    oral_match = re.search(r"(구강검진)[^\n]*(정상|이상|의심)", ocr_text)
    if oral_match:
        data["history"]["oral"] = oral_match.group(2)

    # ------------------------------------------------------
    # 7. 암검진 (위암, 간암, 대장암 등)
    # ------------------------------------------------------

    # 위암
    gastric_match = re.search(r"위암검진[^\n]*(정상|일반질환\s*의심|의심|이상)", ocr_text)
    if gastric_match:
        data["cancer_screening"]["stomach"] = gastric_match.group(1)

    # 대장암
    colon_match = re.search(r"대장암.*?(음성|양성|정상|의심)", ocr_text)
    if colon_match:
        data["cancer_screening"]["colon"] = colon_match.group(1)

    # 간암 (AFP)
    afp_match = re.search(r"AFP[^\d]*(\d+\.?\d*)", ocr_text)
    if afp_match:
        data["cancer_screening"]["afp"] = to_float(afp_match.group(1))

    # ------------------------------------------------------
    # 8. 권고사항
    # ------------------------------------------------------
    recommend_match = re.search(r"(권고사항|의사\s*소견)[:\s]*([^\n]{10,200})", ocr_text)
    if recommend_match:
        data["recommendations"]["doctor"] = clean_text(recommend_match.group(2))

    return data
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 파싱 결과를 보기 좋게 출력하는 함수 (PDF 레이아웃 유사)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def print_section(title, width=80):
    print("\n" + "═" * width)
    print(title.center(width))
    print("═" * width)


def print_keyval(label, value, width=80):
    key = f"{label}:"
    print(f"{key:<20} {value}")


def format_output_v2(data):
    """
    OCR → 파싱된 결과를 일반건강검진 결과통보서 스타일로 출력
    """

    print_section("일반건강검진 결과통보서 (파싱 v2)")

    # 1. 기본 정보
    print_section("1. 기본 정보")
    base = data.get("basic", {})
    print_keyval("성명", base.get("name", "-"))
    print_keyval("검진일", base.get("exam_date", "-"))
    print_keyval("검진기관", base.get("institution", "-"))

    # 2. 계측검사
    print_section("2. 계측 검사")
    m = data.get("metrics", {})
    print_keyval("키(cm)", m.get("height", "-"))
    print_keyval("몸무게(kg)", m.get("weight", "-"))
    print_keyval("BMI", m.get("bmi", "-"))
    print_keyval("허리둘레(cm)", m.get("waist", "-"))
    print_keyval("시력(좌)", m.get("vision_left", "-"))
    print_keyval("시력(우)", m.get("vision_right", "-"))
    print_keyval("청력(좌)", m.get("hearing_left", "-"))
    print_keyval("청력(우)", m.get("hearing_right", "-"))
    print_keyval("혈압(수축/이완)", f"{m.get('bp_sys','-')} / {m.get('bp_dia','-')}")

    # 3. 혈액 검사
    print_section("3. 혈액 검사")
    b = data.get("blood", {})
    print_keyval("혈색소", b.get("hemoglobin", "-"))
    print_keyval("공복혈당", b.get("blood_sugar", "-"))
    print_keyval("총콜레스테롤", b.get("total_cholesterol", "-"))
    print_keyval("HDL", b.get("hdl", "-"))
    print_keyval("LDL", b.get("ldl", "-"))
    print_keyval("중성지방", b.get("triglyceride", "-"))
    print_keyval("AST", b.get("ast", "-"))
    print_keyval("ALT", b.get("alt", "-"))
    print_keyval("γ-GTP", b.get("ggtp", "-"))
    print_keyval("크레아티닌", b.get("creatinine", "-"))
    print_keyval("eGFR", b.get("egfr", "-"))

    # 4. 요검사
    print_section("4. 요검사")
    u = data.get("urine", {})
    print_keyval("요단백", u.get("protein", "-"))
    print_keyval("요당", u.get("sugar", "-"))

    # 5. 흉부 X-ray
    print_section("5. 흉부 X-ray")
    x = data.get("xray", {})
    print_keyval("판정", x.get("result", "-"))

    # 6. 과거병력 / 진찰
    print_section("6. 진찰/과거병력")
    h = data.get("history", {})
    print_keyval("구강검진", h.get("oral", "-"))

    # 7. 암 검진
    print_section("7. 암 검진")
    c = data.get("cancer_screening", {})
    print_keyval("위암", c.get("stomach", "-"))
    print_keyval("대장암", c.get("colon", "-"))
    print_keyval("AFP(간암)", c.get("afp", "-"))

    # 8. 의사 권고사항
    print_section("8. 권고사항")
    r = data.get("recommendations", {})
    print_keyval("의사 소견", r.get("doctor", "-"))

    print("\n" + "═" * 80)
    print("※ 본 결과는 OCR 기반 자동 분석으로 실제 값과 일부 차이가 있을 수 있습니다.".center(80))
    print("═" * 80)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# MySQL 저장 함수
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def save_to_db_v2(connection, data, user_id=1):
    """
    JSON 구조를 MySQL DB에 저장.
    기존보다 훨씬 안정적이며 누락 방지함.
    """
    if not DB_AVAILABLE:
        print("❗ pymysql 미설치 → DB 저장 불가")
        return None

    try:
        with connection.cursor() as cursor:

            sql = """
                INSERT INTO general_health_check_v2 (
                    user_id, json_data
                ) VALUES (%s, %s)
            """

            cursor.execute(sql, (user_id, json.dumps(data, ensure_ascii=False)))
            connection.commit()

            inserted_id = cursor.lastrowid
            print(f"✅ DB 저장 완료 (ID: {inserted_id})")
            return inserted_id

    except Exception as e:
        print(f"❌ DB 저장 오류: {e}")
        connection.rollback()
        return None
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 메인 실행 함수 (PDF → OCR → 파싱 → 출력 → DB저장)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def process_pdf_v2(pdf_path, save_db=False, db_conn=None, user_id=1):
    """
    PDF 파일 한 개를 처리하는 전체 파이프라인.
    1) OCR
    2) 파싱
    3) 출력
    4) DB 저장(옵션)
    """

    print("\n\n" + "=" * 80)
    print(f"📄 처리 시작: {pdf_path}")
    print("=" * 80)

    # 1) OCR
    ocr_text = extract_pdf_text(pdf_path)
    if not ocr_text:
        print("❌ OCR 결과 없음 — 종료합니다.")
        return None

    # 2) 파싱
    data = parse_health_check_v2(ocr_text)

    # 3) 출력 (사람이 보기 좋은 형태)
    format_output_v2(data)

    # 4) DB 저장
    if save_db and db_conn:
        save_to_db_v2(db_conn, data, user_id)

    return data


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 독립 실행 가능한 main
# 쓰임새: python parse_health_check_improved_v2.py input.pdf
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

if __name__ == "__main__":
    import sys

    print("\n★★★ 일반건강검진 결과통보서 PDF 파서 v2 ★★★\n")

    if len(sys.argv) < 2:
        print("사용법: python parse_health_check_improved_v2.py <pdf파일경로>")
        sys.exit(0)

    pdf_file = sys.argv[1]

    if not os.path.exists(pdf_file):
        print(f"❌ 파일 없음: {pdf_file}")
        sys.exit(0)

    # OCR → 파싱 → 출력
    process_pdf_v2(pdf_file, save_db=False)
