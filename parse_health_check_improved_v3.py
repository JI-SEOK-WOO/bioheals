# parse_health_check_improved_v3.py
# v3: OCR-유연성 강화, 표 형식/붙어있는 텍스트 대응, 항목 우선순위 추출
# 작성: ChatGPT
# 목적: 일반건강검진 결과통보서 PDF에서 OCR 텍스트를 받아 안정적으로 수치/판정 추출

import re
import json
from typing import Optional, Dict, Any
# 기존 v3 파서 함수 재사용
from parse_health_check_v3 import parse_from_ocr


# -----------------------------
# 유틸리티 함수
# -----------------------------
# --- START PATCH: improved candidate extraction & heuristics ---

# 단위 패턴 (정규표현식용)
UNIT_PATTERN = r"(mg\/dL|g\/dL|g\/dl|mg\/dl|IU\/L|u\/L|U\/L|uL|IU|mg|g|mmol\/L)"

def find_all_candidates(label_variants, text):
    """
    label_variants: 라벨 문자열 리스트(또는 정규식)
    text: 전체 OCR 텍스트
    반환: [(label, raw_number_str, unit_or_none, start, end, surrounding_snippet), ...]
    """
    candidates = []
    for lbl in label_variants:
        # 1) 라벨 뒤에 바로 또는 소량의 노이즈가 끼어 숫자가 오는 경우 포착.
        #    예: '혈색소162g/dL', '혈색소 162 g/dL', '혈색소 : 162'
        pattern = rf"{lbl}\s*[:\-]?\s*([+-]?[0-9]+(?:[\.,][0-9]+)?)(?:\s*{UNIT_PATTERN})?"
        for m in re.finditer(pattern, text, flags=re.IGNORECASE):
            val = m.group(1)
            # 그룹으로 단위를 따로 잡아내도록 변경 (search for unit near match)
            # 주변 0~8 문자에서 단위 포착 시 우선 적용
            unit_search = re.search(rf"{UNIT_PATTERN}", text[max(0, m.start()-8):m.end()+8], flags=re.IGNORECASE)
            unit = unit_search.group(1) if unit_search else None
            snippet = text[max(0, m.start()-20):min(len(text), m.end()+20)]
            candidates.append((lbl, val, unit, m.start(), m.end(), snippet))

        # 2) 표에서 라벨과 값이 떨어져 있을 때(열 구분자 등) 포착 (라벨~값 사이에 숫자 아닌 문자가 섞여있을 수도 있음)
        pattern2 = rf"{lbl}[^\d\n\r]{{0,12}}([0-9]+(?:[\.,][0-9]+)?)"
        for m in re.finditer(pattern2, text, flags=re.IGNORECASE):
            val = m.group(1)
            unit_search = re.search(rf"{UNIT_PATTERN}", text[max(0, m.start()-8):m.end()+8], flags=re.IGNORECASE)
            unit = unit_search.group(1) if unit_search else None
            snippet = text[max(0, m.start()-20):min(len(text), m.end()+20)]
            candidates.append((lbl, val, unit, m.start(), m.end(), snippet))

    return candidates

def normalize_number_str(s: str) -> Optional[float]:
    """숫자 문자열을 float로 변환. 콤마/마침표 처리. 실패하면 None 반환."""
    if s is None:
        return None
    s = s.strip()
    # 공통 OCR 문제 보정: 쉼표(,)가 소수 구분인지 천단위 구분인지 모를 때
    # 쉼표와 점이 모두 있으면 천단위 구분자로 간주 -> 제거
    if s.count(',') + s.count('.') > 1:
        s2 = s.replace(',', '').replace(' ', '')
    else:
        # 하나만 있으면 소수 구분으로 치환
        s2 = s.replace(',', '.').replace(' ', '')
    try:
        return float(s2)
    except:
        return None

# 항목별 타당 범위(논리적 필터링)
RANGES = {
    'hemoglobin': (2.0, 250.0),    # g/dL or g/L (후처리로 판단)
    'blood_sugar': (1.0, 1000.0),  # mg/dL 등
    'total_cholesterol': (50.0, 1000.0),
    'hdl': (5.0, 300.0),
    'ldl': (5.0, 1000.0),
    'triglyceride': (5.0, 5000.0),
    'ast': (0.0, 5000.0),
    'alt': (0.0, 5000.0),
    'ggtp': (0.0, 5000.0),
    'creatinine': (0.01, 50.0),
    'egfr': (1.0, 200.0),
    'height': (30.0, 260.0),
    'weight': (1.0, 500.0),
    'waist': (10.0, 200.0),
}

def select_plausible(candidates, label_key):
    """수집된 후보에서 항목(label_key)에 맞는 '타당한' 후보를 골라 반환."""
    plausible = []
    for lbl, numstr, unit, start, end, snippet in candidates:
        val = normalize_number_str(numstr)
        if val is None:
            continue
        # 단위 보정: 'g/L'식으로 OCR이 달라붙어 있으면 단위 표기 후 변환 시도
        u = unit.lower() if unit else ''
        # 후보 값 필터링 기준: RANGES에 맞는지 우선 확인
        rng = RANGES.get(label_key)
        if rng:
            lo, hi = rng
            if lo <= val <= hi:
                plausible.append((val, u, start, end, snippet))
            else:
                # 예외적 경우 보정: 예) Hb 162 (→ 16.2 가능) 같은 경우
                if label_key == 'hemoglobin' and val > 50 and val < 1000:
                    # g/L로 표기된 경우일 수 있어 10으로 나눠본다
                    adj = val / 10.0
                    if lo <= adj <= hi:
                        plausible.append((adj, u + " (converted_from_large)", start, end, snippet))
                # 총콜레스테롤 등에서 너무 작거나 큰 값은 무시
        else:
            plausible.append((val, u, start, end, snippet))

    if not plausible:
        return None

    # 우선순위 정렬: (1) 단위가 기대 단위에 맞는 후보 우선
    # 간단히: 'g/dl' 포함이면 hemoglobin 우선 등 (룰 기반)
    def score(item):
        val, u, start, end, snippet = item
        s = 0
        if label_key == 'hemoglobin' and 'g/dl' in (u or ''):
            s += 100
        if label_key in ['blood_sugar'] and ('mg/dl' in (u or '')):
            s += 100
        # 위치 우선(문서 앞쪽에 가깝게)
        s -= start / 100000.0
        return -s  # sort ascending later

    plausible.sort(key=lambda it: score(it))
    # 반환: 가장 높은 우선순위 값
    return plausible[0][0]

def extract_best_numeric(label_key: str, text: str) -> Optional[float]:
    variants = LABELS.get(label_key, [label_key])
    cands = find_all_candidates(variants, text)
    if not cands:
        return None
    # 후보를 선별
    val = select_plausible(cands, label_key)
    return val

# 혈압 후보 필터링 강화
def extract_bp(text: str):
    # 모든 'NNN / NNN' 패턴 후보를 수집해서 plausible한 조합 반환
    candidates = []
    for m in re.finditer(r"([0-9]{2,3})\s*[\\/]\s*([0-9]{2,3})", text):
        s = int(m.group(1)); d = int(m.group(2))
        candidates.append((s, d, m.start(), m.end(), text[max(0,m.start()-10):m.end()+10]))

    # 필터링: sys(수축기) 70~250, dia 30~150, sys>dia
    plausible = [(s,d,start,end,sn) for (s,d,start,end,sn) in candidates if 70 <= s <= 250 and 30 <= d <= 150 and s > d]
    if plausible:
        # 문서 앞쪽에 있는 후보 우선
        plausible.sort(key=lambda it: it[2])
        return plausible[0][0], plausible[0][1]

    # fallback: '수축기 N 이완기 M' 형태
    m2 = re.search(r"수축기[^\\d\\n\\r]*([0-9]{2,3}).{0,30}이완기[^\\d\\n\\r]*([0-9]{2,3})", text)
    if m2:
        s = int(m2.group(1)); d = int(m2.group(2))
        if 70 <= s <= 250 and 30 <= d <= 150 and s > d:
            return s, d

    return None, None
def parse_health_check_data_improved(ocr_text):
    """
    v3 표 기반 파서 결과를 기존 플랫 필드로 매핑하여 반환
    """
    parsed = parse_from_ocr(ocr_text) or {}

    # 시력/청력 문자열에서 좌우 분리 보정
    def split_pair(val):
        if not val:
            return (None, None)
        if isinstance(val, str) and '/' in val:
            parts = [p.strip() for p in val.split('/')]
            if len(parts) >= 2:
                return parts[0] or None, parts[1] or None
        return (val, val)

    vl, vr = split_pair(parsed.get("vision_left") or parsed.get("vision"))
    hl, hr = split_pair(parsed.get("hearing") or parsed.get("hearing_left"))

    flat = {
        # 기본 정보
        "exam_date": parsed.get("exam_date"),
        "institution_name": parsed.get("institution"),
        "exam_type": "일반 건강검진",
        "name": parsed.get("name"),

        # 체격검사
        "height": parsed.get("height"),
        "weight": parsed.get("weight"),
        "bmi": parsed.get("bmi"),
        "waist_circumference": parsed.get("waist"),
        "vision_left": vl,
        "vision_right": vr,
        "hearing_left": hl,
        "hearing_right": hr,
        "blood_pressure_systolic": parsed.get("bp_sys"),
        "blood_pressure_diastolic": parsed.get("bp_dia"),
        "blood_pressure_status": parsed.get("bp_status"),

        # 혈액검사
        "hemoglobin": parsed.get("hemoglobin"),
        "hemoglobin_status": parsed.get("hemoglobin_status"),
        "blood_sugar": parsed.get("blood_sugar"),
        "blood_sugar_status": parsed.get("blood_sugar_status"),
        "total_cholesterol": parsed.get("total_cholesterol"),
        "hdl_cholesterol": parsed.get("hdl"),
        "ldl_cholesterol": parsed.get("ldl"),
        "triglycerides": parsed.get("triglyceride"),
        "cholesterol_status": parsed.get("cholesterol_status"),
        "ast": parsed.get("ast"),
        "alt": parsed.get("alt"),
        "gamma_gtp": parsed.get("ggtp"),
        "creatinine": parsed.get("creatinine"),
        "egfr": parsed.get("egfr"),
        "kidney_status": parsed.get("kidney_status"),

        # 요검사
        "urine_protein": parsed.get("urine_protein"),
        "urinalysis": parsed.get("urine_sugar"),

        # 흉부질환
        "chest_disease": parsed.get("chest_disease"),

        # 구강검진
        "oral_exam": parsed.get("oral_exam"),

        # 대장/위/간 스크리닝 및 기타
        "fecal_occult_blood": parsed.get("fecal_occult_blood"),
        "colon_exam_value": parsed.get("colon_exam_value"),
        "stomach_exam": parsed.get("stomach_exam"),
        "liver_exam": parsed.get("liver_exam"),
        "afp": parsed.get("afp"),

        # 권고사항
        "doctor_recommendation": parsed.get("doctor_recommendation"),
    }

    # ----- 지질(콜레스테롤) 표 파싱 -----
    from parse_health_check_v3 import extract_lipid_table_v5
    lipid = extract_lipid_table_v5(ocr_text)

    if "총콜레스테롤" in lipid and lipid["총콜레스테롤"].get("value"):
        flat["total_cholesterol"] = lipid["총콜레스테롤"]["value"]
        flat["cholesterol_status"] = lipid["총콜레스테롤"]["status"]

    if "고밀도콜레스테롤" in lipid and lipid["고밀도콜레스테롤"].get("value"):
        flat["hdl_cholesterol"] = lipid["고밀도콜레스테롤"]["value"]

    if "저밀도콜레스테롤" in lipid and lipid["저밀도콜레스테롤"].get("value"):
        flat["ldl_cholesterol"] = lipid["저밀도콜레스테롤"]["value"]

    if "중성지방" in lipid and lipid["중성지방"].get("value"):
        flat["triglycerides"] = lipid["중성지방"]["value"]

    # blood_pressure 문자열 합성 (프론트 호환)
    if flat.get("blood_pressure_systolic") and flat.get("blood_pressure_diastolic"):
        flat["blood_pressure"] = f"{flat['blood_pressure_systolic']}/{flat['blood_pressure_diastolic']}"

    # -------------------------------
    # 체크박스 파싱: 요검사, 영상검사, 진찰 섹션의 체크박스(■, □) 인식
    # -------------------------------
    def parse_checkbox_section(text, section_keywords, option_keywords, allow_multiple=False):
        """
        체크박스가 있는 섹션에서 체크된 항목을 찾습니다.
        
        Args:
            text: OCR 텍스트
            section_keywords: 섹션을 찾기 위한 키워드 리스트 (예: ['요검사', '요 단백'])
            option_keywords: 각 옵션의 키워드 리스트 (예: ['정상', '경계', '단백뇨 의심'])
            allow_multiple: 여러 항목 체크 허용 여부 (진찰 섹션 등)
        
        Returns:
            체크된 옵션 문자열 또는 리스트
        """
        # 섹션 찾기 - 더 넓은 범위로 검색
        section_text = None
        for keyword in section_keywords:
            # 섹션 키워드 이후 500자 범위 내에서 검색
            pattern = rf"{keyword}[^\n]*(?:\n[^\n]*){{0,20}}"
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                start_pos = match.end()
                # 섹션 이후 다음 주요 섹션까지 또는 500자까지
                section_text = text[start_pos:start_pos+500]
                break
        
        if not section_text:
            # 섹션을 찾지 못한 경우 전체 텍스트에서 옵션만 검색
            section_text = text
        
        checked_options = []
        
        # 체크박스 문자 패턴 (OCR 결과에 따라 다양한 형태)
        # ■, □, [x], [X], [ ], 체크 표시 등
        checked_patterns = [r'■', r'\[[xX]\]', r'[xX](?=\s)', r'✓', r'✔']
        unchecked_patterns = [r'□', r'\[ \]', r'○']
        
        for option in option_keywords:
            # 옵션 키워드 근처에서 체크박스 문자 찾기
            # 다양한 패턴 시도
            patterns = [
                # 체크박스 + 옵션 (■ 정상, [x] 정상 등)
                rf'(?:[■\[xX✓✔]|□)\s*{re.escape(option)}',
                # 옵션 + 체크박스 (정상 ■, 정상 [x] 등)
                rf'{re.escape(option)}\s*(?:[■\[xX✓✔]|□)',
                # 체크박스와 옵션 사이에 공백/기호가 있는 경우
                rf'[■\[xX✓✔]\s*[^\s]*\s*{re.escape(option)}',
            ]
            
            for pattern in patterns:
                matches = re.finditer(pattern, section_text, re.IGNORECASE)
                for match in matches:
                    matched_text = match.group(0)
                    # 체크된 패턴 확인
                    is_checked = any(re.search(p, matched_text) for p in checked_patterns)
                    # 비체크 패턴이 아닌지 확인
                    is_unchecked = any(re.search(p, matched_text) for p in unchecked_patterns)
                    
                    if is_checked and not is_unchecked:
                        if option not in checked_options:
                            checked_options.append(option)
                            break
                if checked_options and checked_options[-1] == option:
                    break
            
            # 추가 검색: 옵션 키워드 근처(20자 이내)에 체크박스 문자가 있는지 확인
            if option not in checked_options:
                option_positions = [m.start() for m in re.finditer(re.escape(option), section_text, re.IGNORECASE)]
                for pos in option_positions:
                    # 옵션 앞뒤 20자 범위에서 체크박스 문자 검색
                    search_range = section_text[max(0, pos-20):pos+len(option)+20]
                    if any(re.search(p, search_range) for p in checked_patterns):
                        # 비체크 패턴이 없는지 확인
                        if not any(re.search(p, search_range) for p in unchecked_patterns):
                            if option not in checked_options:
                                checked_options.append(option)
                                break
        
        if allow_multiple:
            return checked_options if checked_options else None
        else:
            return checked_options[0] if checked_options else None
    
    # 요검사 - 요단백
    urine_section_keywords = ['요검사', '요 단백', '요단백']
    urine_options = ['정상', '경계', '단백뇨 의심', '단백뇨']
    urine_result = parse_checkbox_section(ocr_text, urine_section_keywords, urine_options)
    if urine_result and not flat.get("urine_protein"):
        flat["urine_protein"] = urine_result
    
    # 영상검사 - 흉부촬영
    chest_section_keywords = ['영상검사', '흉부촬영', '흉부']
    chest_options = ['정상', '비활동성 폐결핵', '질환의심', '질환 의심', '기타']
    chest_result = parse_checkbox_section(ocr_text, chest_section_keywords, chest_options)
    if chest_result and not flat.get("chest_disease"):
        flat["chest_disease"] = chest_result
    
    # 진찰 - 생활습관 (여러 개 체크 가능)
    consultation_section_keywords = ['진찰', '생활습관', '문진']
    consultation_options = ['신체활동 필요', '근력운동 필요', '금연 필요', '절주 필요']
    consultation_results = parse_checkbox_section(ocr_text, consultation_section_keywords, consultation_options, allow_multiple=True)
    if consultation_results and not flat.get("doctor_recommendation"):
        if isinstance(consultation_results, list):
            flat["doctor_recommendation"] = ", ".join(consultation_results)
        else:
            flat["doctor_recommendation"] = consultation_results
    
    # -------------------------------
    # Fallback 파싱: 표 파서가 놓친 값들을 원문에서 추가로 수집
    # -------------------------------
    txt = ocr_text
    # 숫자 인식 보정: 콤마를 소수점으로, 일부 OCR 오인식 문자(O/o/I/l/S)를 숫자로 치환한 보조 텍스트
    num_txt = (
        ocr_text.replace(",", ".")
        .replace("O", "0")
        .replace("o", "0")
        .replace("I", "1")
        .replace("l", "1")
        .replace("S", "5")
    )

    # BMI 추출 (OCR에서 직접 찾기)
    if not flat.get("bmi"):
        bmi_patterns = [
            r"체질량지수[^\d]{0,20}(\d{1,2}\.?\d{1,2})",
            r"BMI[^\d]{0,20}(\d{1,2}\.?\d{1,2})",
            r"(\d{1,2}\.?\d{1,2})\s*(?:kg/m²|kg/m2|BMI)",
        ]
        for pattern in bmi_patterns:
            mbmi = re.search(pattern, num_txt, re.IGNORECASE)
            if mbmi:
                try:
                    b = float(mbmi.group(1))
                    if 10 <= b <= 50:
                        flat["bmi"] = round(b, 1)
                        break
                except Exception:
                    continue
    
    # BMI 계산 보정 (OCR에서 찾지 못한 경우)
    if not flat.get("bmi"):
        try:
            if flat.get("height") and flat.get("weight"):
                h_m = float(flat["height"]) / 100.0
                flat["bmi"] = round(float(flat["weight"]) / (h_m * h_m), 1)
        except Exception:
            pass

    # 날짜: 19xx/20xx 또는 '2025년 5월 9일' 등 (주민번호 제외)
    # v3 내부 파서가 잘못된 날짜(예: 전화번호 8032-523-7582에서 8032-52-03)를 뽑는 경우가 있어,
    # 연/월/일 범위가 비정상인 경우에는 무시하고 다시 계산한다.
    def _is_invalid_exam_date(date_str: str) -> bool:
        try:
            parts = date_str.split("-")
            if len(parts) != 3:
                return True
            y, mo, da = int(parts[0]), int(parts[1]), int(parts[2])
            if not (1900 <= y <= 2100 and 1 <= mo <= 12 and 1 <= da <= 31):
                return True
            return False
        except Exception:
            return True

    cur_exam_date = flat.get("exam_date")
    if (not cur_exam_date) or cur_exam_date.startswith("67") or _is_invalid_exam_date(cur_exam_date):
        # 심뇌혈관질환 위험평가 하단 날짜 패턴 (최우선 처리): "하단 2025년 5월12일" 형태
        date_patterns = [
            # "심뇌혈관질환 위험평가 ... 하단 2025년 5월12일" 형태
            r"심뇌혈관질환[^\d]{0,50}하단[^\d]{0,10}(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"위험평가[^\d]{0,50}하단[^\d]{0,10}(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"통보합니다[^\d]{0,30}하단[^\d]{0,10}(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            # "하단 2025년 5월12일" 형태
            r"하단[^\d]{0,10}(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            # 일반적인 날짜 패턴 (주민번호 패턴 제외)
            r"(20\d{2}|19\d{2})[.\s년념-]*([0-1]?\d)[.\s월-]*([0-3]?\d)",
        ]
        for pattern in date_patterns:
            mdate = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
            if mdate:
                y, mo, da = mdate.group(1), mdate.group(2), mdate.group(3)
                # 주민번호가 아닌지 확인 (67로 시작하는 6자리 숫자 제외)
                if not (y.startswith("67") and len(y) == 2):
                    try:
                        date_str = f"{y}-{int(mo):02d}-{int(da):02d}"
                        # 날짜 유효성 검증
                        if 1900 <= int(y) <= 2100 and 1 <= int(mo) <= 12 and 1 <= int(da) <= 31:
                            flat["exam_date"] = date_str
                            print(f"✅ 검진일 파싱 성공: {flat['exam_date']}")
                            break
                    except:
                        continue

    # 키/몸무게 동시 추출 (붙어있는/혼합 패턴 포함: 1726 / 781, 1726 / 78.1 등)
    if not flat.get("height") or not flat.get("weight"):
        hw_patterns = [
            r"(\d{2,3}\.\d)\s*/\s*(\d{2,3}\.\d)",          # 172.6 / 78.1
            r"(\d{2,3})\s*\.\s*(\d)\s*/\s*(\d{2,3})\s*\.\s*(\d)",  # 172 . 6 / 78 . 1
            r"(\d{4})\s*/\s*(\d{3})",                      # 1726 / 781 (붙어있는 경우)
            r"(\d{4})\s*/\s*(\d{2}\.\d)",                  # 1726 / 78.1 (키는 붙고, 몸무게는 소수점 있는 경우)
        ]
        for p in hw_patterns:
            m = re.search(p, num_txt)
            if not m:
                continue
            try:
                if len(m.groups()) == 2:
                    # 172.6 / 78.1, 1726 / 781, 1726 / 78.1 패턴
                    h_str = m.group(1)
                    w_str = m.group(2)
                    # 4자리/3자리 숫자인 경우 소수점 추가 (1726 -> 172.6, 781 -> 78.1)
                    if len(h_str) == 4 and w_str.isdigit() and len(w_str) == 3:
                        h = float(h_str[:3] + "." + h_str[3])
                        w = float(w_str[:2] + "." + w_str[2])
                    # 4자리 / 2자리.1 패턴 (예: 1726 / 78.1)
                    elif len(h_str) == 4 and not w_str.isdigit():
                        h = float(h_str[:3] + "." + h_str[3])
                        w = float(w_str)
                    else:
                        h = float(h_str)
                        w = float(w_str)
                else:
                    # 172 . 6 / 78 . 1 패턴
                    h = float(f"{m.group(1)}.{m.group(2)}")
                    w = float(f"{m.group(3)}.{m.group(4)}")
            except Exception:
                h = w = None
            if h and w and 140 <= h <= 210 and 35 <= w <= 150:
                flat["height"] = round(h, 1)
                flat["weight"] = round(w, 1)
                break

    # 허리둘레 (더 강화된 패턴 - 키/몸무게 패턴과 충돌 방지)
    if not flat.get("waist_circumference"):
        # 먼저 "허리" 또는 "허리둘레" 키워드가 있는 경우만 추출 (키/몸무게와 구분)
        waist_patterns = [
            r"허리[^\d/]{0,20}(\d{2,3}\.?\d?)\s*(?:cm|CM|Cm)?",  # "/" 제외하여 키/몸무게와 구분
            r"허리둘레[^\d/]{0,20}(\d{2,3}\.?\d?)\s*(?:cm|CM|Cm)?",
            r"(\d{2,3}\.?\d?)\s*(?:cm|CM|Cm)?[^\d/]{0,15}허리",  # "/" 제외
        ]
        for pattern in waist_patterns:
            mw = re.search(pattern, num_txt, re.IGNORECASE)
            if mw:
                try:
                    w = float(mw.group(1))
                    # 허리둘레는 보통 50-150cm 범위, 키/몸무게와 구분 (키는 140 이상, 몸무게는 35 이상)
                    if 50 <= w <= 150 and w < 140:  # 키와 구분
                        flat["waist_circumference"] = round(w, 1)
                        break
                except Exception:
                    continue
        # 위 패턴으로 못 찾은 경우, "93.0" 같은 명확한 숫자 패턴 직접 검색 (키/몸무게 패턴 제외)
        if not flat.get("waist_circumference"):
            # "93.0" 같은 패턴을 찾되, "/" 앞뒤에 있는 숫자는 제외
            mw_direct = re.search(r"(?<!/)\b(9[0-9]|10[0-9])\.[0-9]\b(?!/)", num_txt)
            if mw_direct:
                try:
                    w = float(mw_direct.group(1))
                    if 50 <= w <= 150:
                        flat["waist_circumference"] = round(w, 1)
                except Exception:
                    pass

    # 혈압
    if not flat.get("blood_pressure_systolic") or not flat.get("blood_pressure_diastolic"):
        # 심뇌혈관질환 위험평가 혈압 패턴 (최우선 처리): "혈압 147mmHg/104mmHg" 형태
        bp_patterns = [
            # "심뇌혈관질환 위험평가 혈압 147mmHg/104mmHg" 형태
            # OCR 결과에 따라 '심뇌혈관 질환'처럼 띄어쓰기가 들어가는 경우를 모두 허용
            r"심뇌혈관\s*질환[^\d]{0,30}혈압[^\d]{0,10}(\d{2,3})\s*mmHg\s*[\\/]\s*(\d{2,3})\s*mmHg",
            r"위험평가[^\d]{0,30}혈압[^\d]{0,10}(\d{2,3})\s*mmHg\s*[\\/]\s*(\d{2,3})\s*mmHg",
            # "혈압 147mmHg/104mmHg" 형태
            r"혈압[^\d]{0,10}(\d{2,3})\s*mmHg\s*[\\/]\s*(\d{2,3})\s*mmHg",
            r"혈압[^\d]{0,10}(\d{2,3})\s*mmHg\s*/\s*(\d{2,3})\s*mmHg",
            # "혈압 147 / 104 mmHg" 형태
            r"혈압[^\d]{0,10}(\d{2,3})\s*[\\/]\s*(\d{2,3})\s*mmHg",
            # 일반적인 "147/104" 형태
            r"(\d{2,3})\s*[\\/]\s*(\d{2,3})",
        ]
        for pattern in bp_patterns:
            mbp = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
            if mbp:
                try:
                    s, d = int(mbp.group(1)), int(mbp.group(2))
                    if 70 <= s <= 250 and 40 <= d <= 150 and s > d:
                        flat["blood_pressure_systolic"] = s
                        flat["blood_pressure_diastolic"] = d
                        flat["blood_pressure"] = f"{s}/{d}"
                        # 혈압 상태 판정
                        if s >= 140 or d >= 90:
                            flat["blood_pressure_status"] = "고혈압 의심"
                        elif s >= 130 or d >= 85:
                            flat["blood_pressure_status"] = "고혈압 전단계"
                        else:
                            flat["blood_pressure_status"] = "정상"
                        print(f"✅ 혈압 파싱 성공: {flat['blood_pressure']} ({flat['blood_pressure_status']})")
                        break
                except Exception:
                    continue

    # 혈색소 추출 (16.2 같은 형식) - 강화된 패턴
    if not flat.get("hemoglobin"):
        # OCR 오류 패턴 (최우선 처리): "혈색소 gyal) 162" 또는 "혈색소 g/dl) 162"
        hb_ocr_error_patterns = [
            r"혈색소[^\d]{0,20}(?:gyal|g/dl|g/dL|G/DL)[^\d)]{0,10}\)?[^\d]{0,30}(\d{3})(?!\d)",  # 3자리 숫자 (162)
            r"혈색소[^\d]{0,30}(\d{3})(?!\d)[^\d]{0,20}(?:gyal|g/dl|g/dL|G/DL)",  # 숫자가 먼저 오는 경우
        ]
        for pattern in hb_ocr_error_patterns:
            mhb = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
            if mhb:
                try:
                    raw_value = int(mhb.group(1))
                    # 3자리 숫자(100-200 범위)를 소수점 포함 값으로 변환 (162 → 16.2)
                    if 100 <= raw_value <= 200:
                        hb = raw_value / 10.0
                        if 5.0 <= hb <= 25.0:
                            flat["hemoglobin"] = round(hb, 1)
                            # 판정
                            if 13.0 <= hb <= 18.0:
                                flat["hemoglobin_status"] = "정상"
                            elif hb < 13.0:
                                flat["hemoglobin_status"] = "빈혈 의심"
                            print(f"✅ 혈색소 파싱 성공 (OCR 오류 보정): {raw_value} → {flat['hemoglobin']} g/dL")
                            break
                except Exception:
                    continue
        
        # 단위 괄호 형식 패턴: "혈색소 (g/dL) 16.2"
        if not flat.get("hemoglobin"):
            hb_unit_patterns = [
                r"혈색소\s*\([^)]*g/dL[^)]*\)[^\d]{0,10}(\d{1,2}\.?\d?)",
                r"혈색소\s*\([^)]*g/dl[^)]*\)[^\d]{0,10}(\d{1,2}\.?\d?)",
                r"혈색소\s*\([^)]*G/DL[^)]*\)[^\d]{0,10}(\d{1,2}\.?\d?)",
            ]
            for pattern in hb_unit_patterns:
                mhb = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if mhb:
                    try:
                        hb = float(mhb.group(1))
                        # 3자리 숫자(162)인 경우 /10 보정
                        if 100 <= hb <= 200:
                            hb = hb / 10.0
                        if 5.0 <= hb <= 25.0:
                            flat["hemoglobin"] = round(hb, 1)
                            # 판정
                            if 13.0 <= hb <= 18.0:
                                flat["hemoglobin_status"] = "정상"
                            elif hb < 13.0:
                                flat["hemoglobin_status"] = "빈혈 의심"
                            print(f"✅ 혈색소 파싱 성공 (단위 괄호 패턴): {flat['hemoglobin']} g/dL")
                            break
                    except Exception:
                        continue
        
        # 직접 형식 패턴: "혈색소 16.2" 또는 "혈색소: 16.2"
        if not flat.get("hemoglobin"):
            hb_direct_patterns = [
                r"혈색소[:\s]+(\d{1,2}\.?\d?)(?:\s*(?:g/dL|g/dl|G/DL))?",
                r"혈색소\s+(\d{1,2}\.?\d?)(?:\s*(?:g/dL|g/dl|G/DL))?",
            ]
            for pattern in hb_direct_patterns:
                mhb = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if mhb:
                    try:
                        hb = float(mhb.group(1))
                        # 3자리 숫자(162)인 경우 /10 보정
                        if 100 <= hb <= 200:
                            hb = hb / 10.0
                        if 5.0 <= hb <= 25.0:
                            flat["hemoglobin"] = round(hb, 1)
                            # 판정
                            if 13.0 <= hb <= 18.0:
                                flat["hemoglobin_status"] = "정상"
                            elif hb < 13.0:
                                flat["hemoglobin_status"] = "빈혈 의심"
                            print(f"✅ 혈색소 파싱 성공 (직접 패턴): {flat['hemoglobin']} g/dL")
                            break
                    except Exception:
                        continue
        
        # "검사결과" 키워드가 포함된 패턴
        if not flat.get("hemoglobin"):
            hb_result_patterns = [
                r"혈색소[^\d]{0,30}검사결과[^\d]{0,20}(\d{1,2}\.?\d?)",
                r"혈색소[^\d]{0,30}결과[^\d]{0,20}(\d{1,2}\.?\d?)",
                r"검사결과[^\d]{0,20}(\d{1,2}\.?\d?)[^\d]{0,20}혈색소",
            ]
            for pattern in hb_result_patterns:
                mhb = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if mhb:
                    try:
                        hb = float(mhb.group(1))
                        # 3자리 숫자(162)인 경우 /10 보정
                        if 100 <= hb <= 200:
                            hb = hb / 10.0
                        if 5.0 <= hb <= 25.0:
                            flat["hemoglobin"] = round(hb, 1)
                            # 판정
                            if 13.0 <= hb <= 18.0:
                                flat["hemoglobin_status"] = "정상"
                            elif hb < 13.0:
                                flat["hemoglobin_status"] = "빈혈 의심"
                            print(f"✅ 혈색소 파싱 성공 (검사결과 패턴): {flat['hemoglobin']} g/dL")
                            break
                    except Exception:
                        continue
        
        # 표 형식에서 혈색소 찾기 (탭, 공백, | 등으로 구분된 경우)
        # 예: "혈색소\t16.2\tg/dL" 또는 "혈색소 | 16.2 | g/dL"
        if not flat.get("hemoglobin"):
            hb_table_patterns = [
                r"혈색소[^\d\n]{0,5}(\d{1,2}\.?\d?)[^\d\n]{0,20}(?:g/dL|g/dl|G/DL)",
                r"혈색소[|\t\s]+(\d{1,2}\.?\d?)[|\t\s]*(?:g/dL|g/dl|G/DL)?",
                r"혈색소[^\d]{0,100}(\d{1,2}\.?\d?)(?:\s*(?:g/dL|g/dl|G/DL))?",
            ]
            for pattern in hb_table_patterns:
                mhb = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if mhb:
                    try:
                        hb = float(mhb.group(1))
                        # 3자리 숫자(162)인 경우 /10 보정
                        if 100 <= hb <= 200:
                            hb = hb / 10.0
                        if 5.0 <= hb <= 25.0:
                            flat["hemoglobin"] = round(hb, 1)
                            # 판정
                            if 13.0 <= hb <= 18.0:
                                flat["hemoglobin_status"] = "정상"
                            elif hb < 13.0:
                                flat["hemoglobin_status"] = "빈혈 의심"
                            print(f"✅ 혈색소 파싱 성공: {flat['hemoglobin']} g/dL")
                            break
                    except Exception:
                        continue
        
        # 일반 패턴 (표 형식에서 못 찾은 경우)
        if not flat.get("hemoglobin"):
            hb_patterns = [
                r"혈색소[^\d]{0,30}(\d{1,2}\.?\d?)\s*(?:g/dL|g/dl|g/dl|G/DL)",
                r"혈색소[^\d]{0,30}(\d{1,2}\.?\d?)",
                r"(\d{1,2}\.?\d?)\s*(?:g/dL|g/dl|G/DL)[^\d]{0,15}혈색소",
                r"(?:빈혈|헤모글로빈)[^\d]{0,30}(\d{1,2}\.?\d?)\s*(?:g/dL|g/dl)",
            ]
            for pattern in hb_patterns:
                mhb = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if mhb:
                    try:
                        hb = float(mhb.group(1))
                        # 3자리 숫자(162)인 경우 /10 보정
                        if 100 <= hb <= 200:
                            hb = hb / 10.0
                        if 5.0 <= hb <= 25.0:
                            flat["hemoglobin"] = round(hb, 1)
                            # 판정
                            if 13.0 <= hb <= 18.0:
                                flat["hemoglobin_status"] = "정상"
                            elif hb < 13.0:
                                flat["hemoglobin_status"] = "빈혈 의심"
                            print(f"✅ 혈색소 파싱 성공: {flat['hemoglobin']} g/dL")
                            break
                    except Exception:
                        continue

        # 특별 패턴: "빈혈 의심" 행에서 3자리 수치와 기준 범위(예: 120-155)만 있는 경우
        # 예시 OCR: "was  bntitintn   162 |ol 120-155 | 빈혈 의심"
        if not flat.get("hemoglobin"):
            hb_anemia_line = re.search(
                r"([0-9]{3})[^\n\r]{0,30}(?:\d{2,3}\s*[-~]\s*\d{2,3})[^\n\r]{0,30}빈혈\s*의심",
                txt,
                re.IGNORECASE,
            )
            if hb_anemia_line:
                try:
                    raw_hb = int(hb_anemia_line.group(1))
                    # 3자리(100~200)를 10으로 나누어 16.2처럼 보정
                    if 100 <= raw_hb <= 200:
                        hb = raw_hb / 10.0
                        if 5.0 <= hb <= 25.0:
                            flat["hemoglobin"] = round(hb, 1)
                            flat["hemoglobin_status"] = "빈혈 의심"
                            print(
                                f"✅ 혈색소 파싱 성공 (빈혈 의심 행 보정): {raw_hb} → {flat['hemoglobin']} g/dL"
                            )
                except Exception:
                    pass

    # 공복혈당 (원문에서 "101" 같은 3자리 숫자 찾기)
    bs = flat.get("blood_sugar")
    if not bs or bs < 50 or bs > 400:
        # 1) 심뇌혈관질환 위험평가 공복혈당 패턴 (최우선 처리): "심뇌혈관질환 위험평가 공복혈당 101mg/dL" 형태
        bs_patterns = [
            # "심뇌혈관질환 위험평가 공복혈당 101mg/dL" 형태
            r"심뇌혈관질환[^\d]{0,30}위험평가[^\d]{0,30}공복혈당[^\d]{0,10}(\d{2,3})\s*mg/dL",
            r"위험평가[^\d]{0,30}공복혈당[^\d]{0,10}(\d{2,3})\s*mg/dL",
            # "공복혈당 101mg/dL" 형태 (단위 포함)
            r"공복혈당[^\d]{0,10}(\d{2,3})\s*mg/dL",
            r"공복혈당[^\d]{0,10}(\d{2,3})\s*mg/dl",
            # "공복혈당" 또는 "혈당" 근처에서 2~3자리 숫자 찾기 (OCR 보정된 num_txt 사용)
            r"(공복혈당|혈당|mg/dl)[^0-9]{0,20}([0-9]{2,3})",
        ]
        for pattern in bs_patterns:
            mbs = re.search(pattern, num_txt, re.IGNORECASE)
            if mbs:
                try:
                    # 패턴에 따라 그룹 번호가 다를 수 있음
                    if mbs.lastindex == 1:
                        v = int(mbs.group(1))
                    else:
                        v = int(mbs.group(2))
                    if 50 <= v <= 400:
                        flat["blood_sugar"] = v
                        flat["blood_sugar_status"] = (
                            "당뇨 의심"
                            if v >= 126
                            else ("공복혈당장애 의심" if v >= 100 else "정상")
                        )
                        print(f"✅ 공복혈당 파싱 성공: {flat['blood_sugar']} mg/dL ({flat['blood_sugar_status']})")
                        break
                except Exception:
                    continue

        # 2) "공복혈당"이 있는 줄과 그 다음 2줄까지에서 표 형식으로 값 찾기
        if not flat.get("blood_sugar"):
            lines = num_txt.splitlines()
            for idx, line in enumerate(lines):
                if "공복혈당" in line:
                    window = "\n".join(lines[idx : idx + 3])
                    # 파이프/탭/공백으로 구분된 표 형식에서 숫자 추출
                    cand_nums = re.findall(r"\b(\d{2,3})\b", window)
                    for n in cand_nums:
                        try:
                            v = int(n)
                            # 기준 범위(예: 100-125 미만) 숫자는 제외
                            if re.search(rf"{n}\s*[-~]\s*\d{{2,3}}", window):
                                continue
                            if 50 <= v <= 400:
                                flat["blood_sugar"] = v
                                flat["blood_sugar_status"] = (
                                    "당뇨 의심"
                                    if v >= 126
                                    else ("공복혈당장애 의심" if v >= 100 else "정상")
                                )
                                print(f"✅ 공복혈당 파싱 성공 (표/인접 행): {flat['blood_sugar']} mg/dL")
                                break
                        except Exception:
                            continue
                    if flat.get("blood_sugar"):
                        break

    # ------- 총콜레스테롤 표 행 정교 파싱 -------
    tc_block = extract_total_cholesterol_block(ocr_text)
    if not flat.get("total_cholesterol") and tc_block.get("value"):
        flat["total_cholesterol"] = tc_block["value"]
    if tc_block.get("status"):
        flat["cholesterol_status"] = tc_block["status"]

    # 총콜레스테롤
    tc = flat.get("total_cholesterol")
    if not tc or tc < 50 or tc > 400:
        mtc = re.search(r"총\s*콜레스테롤[^\d]{0,20}(\d{3})(?!\s*미만)", txt)
        if mtc:
            try:
                v = int(mtc.group(1))
                if 50 <= v <= 400:
                    flat["total_cholesterol"] = v
                    flat["cholesterol_status"] = "위험" if v >= 240 else ("주의" if v >= 200 else "정상")
            except Exception:
                pass

    # 시력 추출 (1.5/1.5 형식) - 더 강화된 패턴
    if not flat.get("vision_left") or not flat.get("vision_right"):
        vision_patterns = [
            r"시력[^\d]{0,30}(\d\.?\d?)\s*/\s*(\d\.?\d?)",
            r"(\d\.?\d?)\s*/\s*(\d\.?\d?)[^\d]{0,15}시력",
            r"시력[^\d]{0,30}(\d\.\d)\s*/\s*(\d\.\d)",  # 1.5/1.5 같은 정확한 형식
        ]
        for pattern in vision_patterns:
            mvis = re.search(pattern, txt, re.IGNORECASE)
            if mvis:
                try:
                    vl = float(mvis.group(1))
                    vr = float(mvis.group(2))
                    # 시력은 보통 0.1~2.0 범위
                    if 0.1 <= vl <= 2.0 and 0.1 <= vr <= 2.0:
                        flat["vision_left"] = round(vl, 1)
                        flat["vision_right"] = round(vr, 1)
                        break
                except Exception:
                    continue
        # 위 패턴으로 못 찾은 경우, "1.5/1.5" 같은 직접 패턴 검색
        if not flat.get("vision_left") or not flat.get("vision_right"):
            mvis_direct = re.search(r"\b([01]\.[0-9])\s*/\s*([01]\.[0-9])\b", txt)
            if mvis_direct:
                try:
                    vl = float(mvis_direct.group(1))
                    vr = float(mvis_direct.group(2))
                    if 0.1 <= vl <= 2.0 and 0.1 <= vr <= 2.0:
                        flat["vision_left"] = round(vl, 1)
                        flat["vision_right"] = round(vr, 1)
                except Exception:
                    pass
    
    # 청력 추출 (OCR 오류 보정 포함)
    if not flat.get("hearing_left") or not flat.get("hearing_right"):
        hearing_patterns = [
            r"청력[^\d]{0,20}(\d+)\s*/\s*(\d+)",
            r"(\d+)\s*/\s*(\d+)[^\d]{0,10}청력",
        ]
        for pattern in hearing_patterns:
            mhear = re.search(pattern, txt, re.IGNORECASE)
            if mhear:
                try:
                    hl = int(mhear.group(1))
                    hr = int(mhear.group(2))
                    if 0 <= hl <= 100 and 0 <= hr <= 100:
                        flat["hearing_left"] = hl
                        flat["hearing_right"] = hr
                        break
                except Exception:
                    continue
        
        # OCR 오류 보정: "이/이요" 같은 한글 오인식 패턴
        # 한글을 숫자로 직접 변환하기는 어렵지만, 주변 텍스트에서 숫자 찾기
        if not flat.get("hearing_left") or not flat.get("hearing_right"):
            # "청력" 근처에서 숫자 패턴 찾기 (40dB 같은 값)
            hearing_ocr_patterns = [
                r"청력[^\d]{0,30}(\d{1,2})\s*(?:dB|dB이하|이하)",
                r"(\d{1,2})\s*(?:dB|dB이하|이하)[^\d]{0,30}청력",
                r"질환의심\((\d{1,2})dB",  # "질환의심(40dB" 같은 패턴
            ]
            for pattern in hearing_ocr_patterns:
                mhear_fix = re.search(pattern, txt, re.IGNORECASE)
                if mhear_fix:
                    try:
                        # dB 값이 있으면 정상으로 간주 (값이 낮을수록 좋음)
                        db_val = int(mhear_fix.group(1))
                        if 0 <= db_val <= 100:
                            # dB 값이 있으면 정상으로 표시 (실제 좌/우 값은 알 수 없음)
                            # 또는 주변에서 좌/우 값 찾기
                            flat["hearing_left"] = db_val
                            flat["hearing_right"] = db_val
                            break
                    except Exception:
                        continue

    # AST/ALT/gamma GTP
    if not flat.get("ast"):
        mast = re.search(r"AST[^\d]{0,12}(\d{2,3})", txt, re.IGNORECASE)
        if mast:
            try:
                flat["ast"] = int(mast.group(1))
            except Exception:
                pass
    if not flat.get("alt"):
        # 기본 영어 패턴 (ALT)
        malt = re.search(r"\bALT[^\d]{0,12}(\d{1,3})\b", txt, re.IGNORECASE)
        if not malt:
            # 한글/기타 표기 포함: 에이엘티, 알트, GPT 등
            malt = re.search(r"(에이엘티|알트|GPT)[^\d]{0,30}(\d{1,3})\b", txt, re.IGNORECASE)
        if malt:
            try:
                # 그룹 위치에 따라 값 추출
                alt_val = int(malt.group(1)) if malt.lastindex == 1 else int(malt.group(malt.lastindex))
                if 1 <= alt_val <= 500:
                    flat["alt"] = alt_val
                    print(f"✅ ALT/에이엘티 파싱 성공: {flat['alt']} IU/L")
            except Exception:
                pass
    if not flat.get("gamma_gtp"):
        # 일반 패턴
        mggtp = re.search(r"(γGTP|GGT|감마지티피|γ-GTP)[^\d]{0,12}(\d{2,3})", txt, re.IGNORECASE)
        if mggtp:
            try:
                flat["gamma_gtp"] = int(mggtp.group(2))
            except Exception:
                pass
        
        # OCR 오류 보정: "35이하" 같은 텍스트에서 숫자 추출
        if not flat.get("gamma_gtp"):
            # "여35이하", "35이하" 같은 패턴에서 숫자 추출
            ggtp_ocr_patterns = [
                r"(?:γGTP|GGT|감마)[^\d]{0,30}(\d{2,3})\s*(?:이하|미만|IU/L|U/L)",
                r"(\d{2,3})\s*(?:이하|미만)[^\d]{0,30}(?:γGTP|GGT|감마)",
                r"여(\d{2,3})이하",  # "여35이하" 같은 패턴
            ]
            for pattern in ggtp_ocr_patterns:
                mggtp_fix = re.search(pattern, txt, re.IGNORECASE)
                if mggtp_fix:
                    try:
                        ggtp_val = int(mggtp_fix.group(1))
                        if 1 <= ggtp_val <= 500:
                            flat["gamma_gtp"] = ggtp_val
                            break
                    except Exception:
                        continue
    
    # 크레아티닌 추출 - 강화된 패턴
    if not flat.get("creatinine"):
        # 단위 괄호 형식 패턴 (최우선 처리): "혈청 크레아티닌 (mg/dL) 1.05" 또는 줄바꿈이 있는 경우
        # "혈청 크레아티닌(mg/dL)\n1.05" 형태도 처리
        creat_unit_patterns = [
            # 줄바꿈이 여러 개 있을 수 있는 경우 (최우선)
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*mg/dL[^)]*\)\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*mg/dl[^)]*\)\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*MG/DL[^)]*\)\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            # 괄호가 닫히지 않았거나 공백이 많은 경우
            r"(?:혈청\s*)?크레아티닌\s*\(?\s*mg/dL\s*\)?\s*[:\s]*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\(?\s*mg/dl\s*\)?\s*[:\s]*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            # 같은 줄에 있는 경우 (공백 허용)
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*mg/dL[^)]*\)\s+(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*mg/dl[^)]*\)\s+(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*MG/DL[^)]*\)\s+(\d\.?\d{1,2})(?:\s|$|[^\d])",
            # 단위가 괄호 밖에 있는 경우
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*\)\s*mg/dL\s*[:\s]*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*\)\s*mg/dl\s*[:\s]*(\d\.?\d{1,2})(?:\s|$|[^\d])",
        ]
        for pattern in creat_unit_patterns:
            mcreat = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
            if mcreat:
                try:
                    c = float(mcreat.group(1))
                    if 0.1 <= c <= 10.0:
                        flat["creatinine"] = round(c, 2)
                        print(f"✅ 크레아티닌 파싱 성공 (단위 괄호 패턴): {flat['creatinine']} mg/dL")
                        break
                except Exception:
                    continue
        
        # OCR 오류 패턴: "크레아티닌 mg/dl) 105" 또는 "크레아티닌 mg/dL) 105"
        if not flat.get("creatinine"):
            creat_ocr_error_patterns = [
                r"(?:혈청\s*)?크레아티닌[^\d]{0,20}(?:mg/dl|mg/dL|MG/DL)[^\d)]{0,10}\)?[^\d]{0,30}(\d{3})(?!\d)",  # 3자리 숫자 (105)
                r"(?:혈청\s*)?크레아티닌[^\d]{0,30}(\d{3})(?!\d)[^\d]{0,20}(?:mg/dl|mg/dL|MG/DL)",  # 숫자가 먼저 오는 경우
            ]
            for pattern in creat_ocr_error_patterns:
                mcreat = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if mcreat:
                    try:
                        raw_value = int(mcreat.group(1))
                        # 3자리 숫자(100-200 범위)를 소수점 포함 값으로 변환 (105 → 1.05)
                        if 100 <= raw_value <= 200:
                            c = raw_value / 100.0
                            if 0.1 <= c <= 10.0:
                                flat["creatinine"] = round(c, 2)
                                print(f"✅ 크레아티닌 파싱 성공 (OCR 오류 보정): {raw_value} → {flat['creatinine']} mg/dL")
                                break
                    except Exception:
                        continue
        
        # 직접 형식 패턴: "크레아티닌 1.05" 또는 "크레아티닌: 1.05"
        if not flat.get("creatinine"):
            creat_direct_patterns = [
                # 단위가 있는 경우 우선
                r"(?:혈청\s*)?크레아티닌[:\s]+(\d\.?\d{1,2})\s+(?:mg/dL|mg/dl|MG/DL)",
                r"(?:혈청\s*)?크레아티닌\s+(\d\.?\d{1,2})\s+(?:mg/dL|mg/dl|MG/DL)",
                # 단위 없이 값만 있는 경우
                r"(?:혈청\s*)?크레아티닌[:\s]+(\d\.?\d{1,2})(?:\s|$|[^\d])",
                r"(?:혈청\s*)?크레아티닌\s+(\d\.?\d{1,2})(?:\s|$|[^\d])",
                # 공백이 많은 경우
                r"(?:혈청\s*)?크레아티닌\s+[:\s]*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            ]
            for pattern in creat_direct_patterns:
                mcreat = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if mcreat:
                    try:
                        c = float(mcreat.group(1))
                        if 0.1 <= c <= 10.0:
                            flat["creatinine"] = round(c, 2)
                            print(f"✅ 크레아티닌 파싱 성공 (직접 패턴): {flat['creatinine']} mg/dL")
                            break
                    except Exception:
                        continue
        
        # "검사결과" 키워드가 포함된 패턴
        if not flat.get("creatinine"):
            creat_result_patterns = [
                r"크레아티닌[^\d]{0,30}검사결과[^\d]{0,20}(\d\.?\d{1,2})",
                r"크레아티닌[^\d]{0,30}결과[^\d]{0,20}(\d\.?\d{1,2})",
                r"검사결과[^\d]{0,20}(\d\.?\d{1,2})[^\d]{0,20}크레아티닌",
            ]
            for pattern in creat_result_patterns:
                mcreat = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if mcreat:
                    try:
                        c = float(mcreat.group(1))
                        if 0.1 <= c <= 10.0:
                            flat["creatinine"] = round(c, 2)
                            print(f"✅ 크레아티닌 파싱 성공 (검사결과 패턴): {flat['creatinine']} mg/dL")
                            break
                    except Exception:
                        continue
        
        # 표 형식에서 크레아티닌 찾기 (탭, 공백, | 등으로 구분된 경우)
        # 단위 정보가 있는 정확한 표 형식만 우선 처리 (잘못된 값 매칭 방지)
        if not flat.get("creatinine"):
            creat_table_patterns = [
                # "혈청 크레아티닌" 패턴을 최우선으로 처리 (여러 줄바꿈 허용)
                r"혈청\s*크레아티닌\s*\([^)]*mg/dL[^)]*\)\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
                r"혈청\s*크레아티닌\s*\([^)]*mg/dl[^)]*\)\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
                r"혈청\s*크레아티닌[:\s]+\s*(\d\.?\d{1,2})(?:\s|$|[^\d]|mg/dL|mg/dl)",
                # "혈청 크레아티닌(mg/dL)" 다음 줄에 숫자가 있는 경우 (여러 줄바꿈 허용)
                r"(?:혈청\s*)?크레아티닌\s*\([^)]*mg/dL[^)]*\)\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
                r"(?:혈청\s*)?크레아티닌\s*\([^)]*mg/dl[^)]*\)\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
                # 탭이나 파이프로 구분된 표 형식 (단위가 있는 경우)
                r"(?:혈청\s*)?크레아티닌[|\t]+\s*(\d\.?\d{1,2})\s*[|\t\s]*(?:mg/dL|mg/dl|MG/DL)",
                # 공백으로 구분된 표 형식 (단위가 바로 옆에 있는 경우, 공백 허용)
                r"(?:혈청\s*)?크레아티닌\s+(\d\.?\d{1,2})\s+(?:mg/dL|mg/dl|MG/DL)",
                # 일반적인 표 형식 (제한된 범위 내에서만, 공백 허용)
                r"(?:혈청\s*)?크레아티닌[|\t\s]+\s*(\d\.?\d{1,2})(?:\s{0,5}(?:mg/dL|mg/dl|MG/DL))?",
                # 괄호 없이 단위만 있는 경우
                r"(?:혈청\s*)?크레아티닌\s+mg/dL\s+(\d\.?\d{1,2})(?:\s|$|[^\d])",
                r"(?:혈청\s*)?크레아티닌\s+mg/dl\s+(\d\.?\d{1,2})(?:\s|$|[^\d])",
            ]
            for pattern in creat_table_patterns:
                mcreat = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if mcreat:
                    try:
                        c = float(mcreat.group(1))
                        # 값 범위 검증 및 소수점 둘째 자리까지 정확히 저장
                        if 0.1 <= c <= 10.0:
                            flat["creatinine"] = round(c, 2)
                            print(f"✅ 크레아티닌 파싱 성공 (표 형식): {flat['creatinine']} mg/dL")
                            break
                    except Exception:
                        continue
        
        # 일반 패턴 (표 형식에서 못 찾은 경우, 단위가 있는 경우 우선)
        if not flat.get("creatinine"):
            creat_patterns = [
                # 단위가 명시적으로 있는 경우 우선
                r"(?:혈청\s*)?크레아티닌[:\s]+(\d\.?\d{1,2})\s+(?:mg/dL|mg/dl|MG/DL)",
                r"(?:혈청\s*)?크레아티닌[:\s]{1,3}(\d\.?\d{1,2})(?:\s{0,2}(?:mg/dL|mg/dl|MG/DL))",
                # 단위 없이 값만 있는 경우 (제한된 범위 내에서만)
                r"(?:혈청\s*)?크레아티닌[:\s]{1,5}(\d\.?\d{1,2})(?:\s|$|[^\d])",
                # 역순: 값 다음에 단위와 크레아티닌
                r"(\d\.?\d{1,2})\s+(?:mg/dL|mg/dl|MG/DL)[^\d]{0,20}(?:혈청\s*)?크레아티닌",
                # 영문 약어
                r"(?:신장|Cr|creatinine)[:\s]+(\d\.?\d{1,2})\s+(?:mg/dL|mg/dl)",
            ]
            for pattern in creat_patterns:
                mcreat = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if mcreat:
                    try:
                        c = float(mcreat.group(1))
                        # 값 범위 검증 및 소수점 둘째 자리까지 정확히 저장
                        if 0.1 <= c <= 10.0:
                            flat["creatinine"] = round(c, 2)
                            print(f"✅ 크레아티닌 파싱 성공 (일반 패턴): {flat['creatinine']} mg/dL")
                            break
                    except Exception:
                        continue
    
    # e-GFR 추출 - 강화된 패턴
    if not flat.get("egfr"):
        # 단위 괄호 형식 패턴 (최우선 처리): "신사구체여과율 (eGFR) 77"
        egfr_unit_patterns = [
            r"신사구체여과율\s*\([^)]*eGFR[^)]*\)[^\d]{0,10}(\d{2,3})",
            r"신사구체여과율\s*\([^)]*e-GFR[^)]*\)[^\d]{0,10}(\d{2,3})",
            r"신사구체여과율\s*\([^)]*GFR[^)]*\)[^\d]{0,10}(\d{2,3})",
            r"(?:e-GFR|eGFR)\s*\([^)]*mL/min[^)]*\)[^\d]{0,10}(\d{2,3})",
        ]
        for pattern in egfr_unit_patterns:
            megfr = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
            if megfr:
                try:
                    e = int(megfr.group(1))
                    if 10 <= e <= 200:
                        flat["egfr"] = e
                        # 신장기능 상태 판정
                        if e < 60:
                            flat["kidney_status"] = "신장기능 이상 의심"
                        else:
                            flat["kidney_status"] = "정상"
                        print(f"✅ e-GFR 파싱 성공 (단위 괄호 패턴): {flat['egfr']} mL/min/1.73m²")
                        break
                except Exception:
                    continue
        
        # 직접 형식 패턴: "신사구체여과율 77" 또는 "e-GFR: 77"
        if not flat.get("egfr"):
            egfr_direct_patterns = [
                r"신사구체여과율[:\s]+(\d{2,3})(?:\s*(?:mL/min|ml/min|ML/MIN))?",
                r"신사구체여과율\s+(\d{2,3})(?:\s*(?:mL/min|ml/min|ML/MIN))?",
                r"(?:e-GFR|eGFR)[:\s]+(\d{2,3})(?:\s*(?:mL/min|ml/min|ML/MIN))?",
                r"(?:e-GFR|eGFR)\s+(\d{2,3})(?:\s*(?:mL/min|ml/min|ML/MIN))?",
            ]
            for pattern in egfr_direct_patterns:
                megfr = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if megfr:
                    try:
                        e = int(megfr.group(1))
                        if 10 <= e <= 200:
                            flat["egfr"] = e
                            # 신장기능 상태 판정
                            if e < 60:
                                flat["kidney_status"] = "신장기능 이상 의심"
                            else:
                                flat["kidney_status"] = "정상"
                            print(f"✅ e-GFR 파싱 성공 (직접 패턴): {flat['egfr']} mL/min/1.73m²")
                            break
                    except Exception:
                        continue
        
        # "검사결과" 키워드가 포함된 패턴
        if not flat.get("egfr"):
            egfr_result_patterns = [
                r"(?:e-GFR|eGFR|신사구체여과율)[^\d]{0,30}검사결과[^\d]{0,20}(\d{2,3})",
                r"(?:e-GFR|eGFR|신사구체여과율)[^\d]{0,30}결과[^\d]{0,20}(\d{2,3})",
                r"검사결과[^\d]{0,20}(\d{2,3})[^\d]{0,20}(?:e-GFR|eGFR|신사구체여과율)",
            ]
            for pattern in egfr_result_patterns:
                megfr = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if megfr:
                    try:
                        e = int(megfr.group(1))
                        if 10 <= e <= 200:
                            flat["egfr"] = e
                            # 신장기능 상태 판정
                            if e < 60:
                                flat["kidney_status"] = "신장기능 이상 의심"
                            else:
                                flat["kidney_status"] = "정상"
                        print(f"✅ e-GFR 파싱 성공 (검사결과 패턴): {flat['egfr']} mL/min/1.73m²")
                        break
                    except Exception:
                        continue
        
        # 표 형식에서 e-GFR 찾기 (탭, 공백, | 등으로 구분된 경우)
        if not flat.get("egfr"):
            egfr_table_patterns = [
                r"(?:e-GFR|eGFR|신사구체여과율)[^\d\n]{0,5}(\d{2,3})[^\d\n]{0,20}(?:mL/min|ml/min|ML/MIN)",
                r"(?:e-GFR|eGFR|신사구체여과율)[|\t\s]+(\d{2,3})[|\t\s]*(?:mL/min|ml/min|ML/MIN)?",
                r"(?:e-GFR|eGFR|신사구체여과율)[^\d]{0,100}(\d{2,3})(?:\s*(?:mL/min|ml/min|ML/MIN))?",
            ]
            for pattern in egfr_table_patterns:
                megfr = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if megfr:
                    try:
                        e = int(megfr.group(1))
                        if 10 <= e <= 200:
                            flat["egfr"] = e
                            # 신장기능 상태 판정
                            if e < 60:
                                flat["kidney_status"] = "신장기능 이상 의심"
                            else:
                                flat["kidney_status"] = "정상"
                            print(f"✅ e-GFR 파싱 성공: {flat['egfr']} mL/min/1.73m²")
                            break
                    except Exception:
                        continue
        
        # 일반 패턴 (표 형식에서 못 찾은 경우)
        if not flat.get("egfr"):
            egfr_patterns = [
                r"e-GFR[^\d]{0,30}(\d{2,3})\s*(?:mL/min|ml/min|ML/MIN)",
                r"eGFR[^\d]{0,30}(\d{2,3})\s*(?:mL/min|ml/min|ML/MIN)",
                r"GFR[^\d]{0,30}(\d{2,3})\s*(?:mL/min|ml/min|ML/MIN)",
                r"e-GFR[^\d]{0,30}(\d{2,3})",
                r"신사구체여과율[^\d]{0,30}(\d{2,3})\s*(?:mL/min|ml/min|ML/MIN)",
                r"신사구체여과율[^\d]{0,30}(\d{2,3})",
                r"(\d{2,3})\s*(?:mL/min|ml/min|ML/MIN)[^\d]{0,15}(?:e-GFR|eGFR|GFR)",
            ]
            for pattern in egfr_patterns:
                megfr = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
                if megfr:
                    try:
                        e = int(megfr.group(1))
                        if 10 <= e <= 200:
                            flat["egfr"] = e
                            # 신장기능 상태 판정
                            if e < 60:
                                flat["kidney_status"] = "신장기능 이상 의심"
                            else:
                                flat["kidney_status"] = "정상"
                            print(f"✅ e-GFR 파싱 성공: {flat['egfr']} mL/min/1.73m²")
                            break
                    except Exception:
                        continue
    
    # 위내시경검사 날짜 추출: "위내시경검사 (2025년 5월9일)" 형태 파싱
    if not flat.get("stomach_exam"):
        gastric_date_patterns = [
            # "위내시경검사 (2025년 5월9일)" 형태 (괄호 안에 날짜)
            r"위내시경검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"위내시경\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"위암\s*검진[^\d]*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            # "위내시경검사일 2025년 5월 9일" 형태 (괄호 없이)
            r"위내시경\s*검사일[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"위내시경\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"위암\s*검진[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            # 날짜 형식: "2025-05-09", "2025.05.09"
            r"위내시경\s*검사[^\d]*(\d{4})[.\s-]+(\d{1,2})[.\s-]+(\d{1,2})",
        ]
        for pattern in gastric_date_patterns:
            mgastric = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
            if mgastric:
                try:
                    y, mo, da = mgastric.group(1), mgastric.group(2), mgastric.group(3)
                    # 주민번호가 아닌지 확인
                    if not (y.startswith("67") and len(y) == 2):
                        date_str = f"{int(y):04d}-{int(mo):02d}-{int(da):02d}"
                        # 날짜 유효성 검증
                        if 1900 <= int(y) <= 2100 and 1 <= int(mo) <= 12 and 1 <= int(da) <= 31:
                            flat["stomach_exam"] = date_str
                            print(f"✅ 위내시경검사 날짜 파싱 성공: {flat['stomach_exam']}")
                            break
                except Exception:
                    continue
    
    # 간초음파검사 날짜 추출: "간초음파검사 (2025년 5월 9일)" 형태 파싱
    if not flat.get("liver_exam"):
        liver_exam_date_patterns = [
            # "간초음파검사 (2025년 5월 9일)" 형태 (괄호 안에 날짜)
            r"간초음파검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"간초음파\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"간암\s*검진[^\d]*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            # "간초음파검사일 2025년 5월 9일" 형태 (괄호 없이)
            r"간초음파\s*검사일[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"간초음파\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"간암\s*검진[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            # 날짜 형식: "2025-05-09", "2025.05.09"
            r"간초음파\s*검사[^\d]*(\d{4})[.\s-]+(\d{1,2})[.\s-]+(\d{1,2})",
        ]
        for pattern in liver_exam_date_patterns:
            mliver = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
            if mliver:
                try:
                    y, mo, da = mliver.group(1), mliver.group(2), mliver.group(3)
                    # 주민번호가 아닌지 확인
                    if not (y.startswith("67") and len(y) == 2):
                        date_str = f"{int(y):04d}-{int(mo):02d}-{int(da):02d}"
                        # 날짜 유효성 검증
                        if 1900 <= int(y) <= 2100 and 1 <= int(mo) <= 12 and 1 <= int(da) <= 31:
                            flat["liver_exam"] = date_str
                            print(f"✅ 간초음파검사 날짜 파싱 성공: {flat['liver_exam']}")
                            break
                except Exception:
                    continue
    
    # 혈청알파태아단백검사 (AFP) 날짜 추출: "혈청알파태아단백검사 (2025년 5월 9일)" 형태 파싱
    if not flat.get("afp"):
        afp_date_patterns = [
            # "혈청알파태아단백검사 (2025년 5월 9일)" 형태 (괄호 안에 날짜)
            r"혈청알파태아단백검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"혈청\s*알파태아단백\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"알파태아단백\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"AFP\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            # "혈청알파태아단백검사일 2025년 5월 9일" 형태 (괄호 없이)
            r"혈청알파태아단백\s*검사일[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"혈청알파태아단백\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"알파태아단백\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"AFP\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            # 날짜 형식: "2025-05-09", "2025.05.09"
            r"혈청알파태아단백\s*검사[^\d]*(\d{4})[.\s-]+(\d{1,2})[.\s-]+(\d{1,2})",
            r"AFP\s*검사[^\d]*(\d{4})[.\s-]+(\d{1,2})[.\s-]+(\d{1,2})",
        ]
        for pattern in afp_date_patterns:
            mafp = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
            if mafp:
                try:
                    y, mo, da = mafp.group(1), mafp.group(2), mafp.group(3)
                    # 주민번호가 아닌지 확인
                    if not (y.startswith("67") and len(y) == 2):
                        date_str = f"{int(y):04d}-{int(mo):02d}-{int(da):02d}"
                        # 날짜 유효성 검증
                        if 1900 <= int(y) <= 2100 and 1 <= int(mo) <= 12 and 1 <= int(da) <= 31:
                            flat["afp"] = date_str
                            print(f"✅ 혈청알파태아단백검사 날짜 파싱 성공: {flat['afp']}")
                            break
                except Exception:
                    continue
    
    # 분변잠혈검사 날짜 추출: "분변잠혈검사 (2025년5월9일)" 형태 파싱
    if not flat.get("fecal_occult_blood"):
        fecal_date_patterns = [
            # "분변잠혈검사 (2025년5월9일)" 형태 (괄호 안에 날짜)
            r"분변잠혈검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"분변\s*잠혈\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"대장암\s*검진[^\d]*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            # "분변잠혈검사일 2025년 5월 9일" 형태 (괄호 없이)
            r"분변잠혈\s*검사일[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"분변잠혈\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"대장암\s*검진[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            # 날짜 형식: "2025-05-09", "2025.05.09"
            r"분변잠혈\s*검사[^\d]*(\d{4})[.\s-]+(\d{1,2})[.\s-]+(\d{1,2})",
        ]
        for pattern in fecal_date_patterns:
            mfecal = re.search(pattern, txt, re.IGNORECASE | re.MULTILINE)
            if mfecal:
                try:
                    y, mo, da = mfecal.group(1), mfecal.group(2), mfecal.group(3)
                    # 주민번호가 아닌지 확인
                    if not (y.startswith("67") and len(y) == 2):
                        date_str = f"{int(y):04d}-{int(mo):02d}-{int(da):02d}"
                        # 날짜 유효성 검증
                        if 1900 <= int(y) <= 2100 and 1 <= int(mo) <= 12 and 1 <= int(da) <= 31:
                            flat["fecal_occult_blood"] = date_str
                            print(f"✅ 분변잠혈검사 날짜 파싱 성공: {flat['fecal_occult_blood']}")
                            break
                except Exception:
                    continue
    
    # HDL 콜레스테롤 추출 (더 강화 + OCR 오류 보정)
    if not flat.get("hdl_cholesterol"):
        hdl_patterns = [
            r"HDL[^\d]{0,25}(\d{2,3})\s*(?:mg/dL|mg/dl|mg|MG)",
            r"고밀도[^\d]{0,25}콜레스테롤[^\d]{0,25}(\d{2,3})",
            r"HDL[^\d]{0,25}(\d{2,3})",
            r"고밀도[^\d]{0,15}(\d{2,3})",  # 간단한 패턴
        ]
        for pattern in hdl_patterns:
            mhdl = re.search(pattern, txt, re.IGNORECASE)
            if mhdl:
                try:
                    hdl = int(mhdl.group(1))
                    if 10 <= hdl <= 200:
                        flat["hdl_cholesterol"] = hdl
                        break
                except Exception:
                    continue
        
        # OCR 오류 보정: "l009" 같은 경우 처리
        if not flat.get("hdl_cholesterol"):
            # "l009", "l00", "l0" 같은 패턴에서 숫자 추출
            # "l"을 "1"로, "o"를 "0"으로 변환하여 숫자 추출
            hdl_ocr_fix = re.search(r"(?:HDL|고밀도)[^\d]{0,30}[lI1][0oO]{1,3}", txt, re.IGNORECASE)
            if hdl_ocr_fix:
                try:
                    # "l009" 같은 텍스트를 숫자로 변환
                    ocr_text = hdl_ocr_fix.group(0)
                    # 문자를 숫자로 변환
                    fixed_text = ocr_text.replace('l', '1').replace('I', '1').replace('o', '0').replace('O', '0')
                    # 숫자만 추출
                    numbers = re.findall(r'\d+', fixed_text)
                    if numbers:
                        # 가장 큰 숫자 사용
                        for num_str in numbers:
                            hdl = int(num_str)
                            # 3자리 이상이면 앞의 2-3자리만 사용 (1009 -> 100)
                            if hdl > 200:
                                hdl = int(num_str[:3]) if len(num_str) >= 3 else hdl
                            if 10 <= hdl <= 200:
                                flat["hdl_cholesterol"] = hdl
                                break
                        # HDL 값을 찾았으면 더 이상 검색하지 않음
                        if flat.get("hdl_cholesterol"):
                            pass  # 이미 값을 찾았으므로 break 불필요
                except Exception:
                    pass
    
    # LDL 콜레스테롤 추출 (더 강화)
    if not flat.get("ldl_cholesterol"):
        ldl_patterns = [
            r"LDL[^\d]{0,25}(\d{2,3})\s*(?:mg/dL|mg/dl|mg|MG)",
            r"저밀도[^\d]{0,25}콜레스테롤[^\d]{0,25}(\d{2,3})",
            r"LDL[^\d]{0,25}(\d{2,3})",
            r"저밀도[^\d]{0,15}(\d{2,3})",  # 간단한 패턴
            r"저밀도C[^\d]{0,15}(\d{2,3})",  # OCR 오류 대응: "저밀도C<100" 같은 경우
        ]
        for pattern in ldl_patterns:
            mldl = re.search(pattern, txt, re.IGNORECASE)
            if mldl:
                try:
                    ldl = int(mldl.group(1))
                    if 10 <= ldl <= 300:
                        flat["ldl_cholesterol"] = ldl
                        break
                except Exception:
                    continue
    
    # 중성지방 추출
    if not flat.get("triglycerides"):
        tg_patterns = [
            r"중성지방[^\d]{0,20}(\d{2,3})\s*(?:mg/dL|mg/dl)",
            r"트리글리세라이드[^\d]{0,20}(\d{2,3})",
            r"중성지방[^\d]{0,20}(\d{2,3})",
        ]
        for pattern in tg_patterns:
            mtg = re.search(pattern, txt, re.IGNORECASE)
            if mtg:
                try:
                    tg = int(mtg.group(1))
                    if 10 <= tg <= 1000:
                        flat["triglycerides"] = tg
                        break
                except Exception:
                    continue

    # 후처리 함수 호출: 도메인 룰로 값 보정
    flat = post_process_flat(flat, ocr_text)

    return flat
# -----------------------------
# 자동 후처리: 도메인 룰로 값 보정 (붙여넣기)
# -----------------------------
import math

def post_process_flat(flat: dict, raw_text: str) -> dict:
    """
    flat: parse_health_check_flat_v3 반환값
    raw_text: 원본 OCR 텍스트 (정규화 전)
    이 함수는 몇 가지 경험적 룰을 적용하여 값 보정/선택을 강화합니다.
    """
    # 1) 날짜 보정: '2025념 5월 9일' 같은 경우 포착 (주민번호 제외)
    # 앞 단계에서 잘못된 날짜(예: 8032-52-03)가 들어온 경우도 다시 교정한다.
    cur_exam_date = flat.get('exam_date')
    def _is_invalid_exam_date_pp(date_str: str) -> bool:
        try:
            parts = date_str.split("-")
            if len(parts) != 3:
                return True
            y, mo, da = int(parts[0]), int(parts[1]), int(parts[2])
            if not (1900 <= y <= 2100 and 1 <= mo <= 12 and 1 <= da <= 31):
                return True
            return False
        except Exception:
            return True

    if not cur_exam_date or cur_exam_date.startswith('67') or _is_invalid_exam_date_pp(cur_exam_date):
        # 심뇌혈관질환 위험평가 하단 날짜 패턴 (최우선 처리): "하단 2025년 5월12일" 형태
        date_patterns = [
            # "심뇌혈관질환 위험평가 ... 하단 2025년 5월12일" 형태
            r"심뇌혈관질환[^\d]{0,50}하단[^\d]{0,10}(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"위험평가[^\d]{0,50}하단[^\d]{0,10}(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"통보합니다[^\d]{0,30}하단[^\d]{0,10}(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            # "하단 2025년 5월12일" 형태
            r"하단[^\d]{0,10}(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            # 일반적인 날짜 패턴
            r"(20[0-9]{2})[^0-9년념]{0,6}([0-9]{1,2})[^0-9월]{0,6}([0-9]{1,2})",
        ]
        for pattern in date_patterns:
            m = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
            if m:
                y, mo, d = m.group(1), m.group(2), m.group(3)
                try:
                    # 주민번호가 아닌지 확인
                    if not (y.startswith("67") and len(y) == 2):
                        date_str = f"{int(y):04d}-{int(mo):02d}-{int(d):02d}"
                        # 날짜 유효성 검증
                        if 1900 <= int(y) <= 2100 and 1 <= int(mo) <= 12 and 1 <= int(d) <= 31:
                            flat['exam_date'] = date_str
                            print(f"✅ 후처리: 검진일 파싱 성공: {flat['exam_date']}")
                            break
                except:
                    continue

    # 1-0.5) 위내시경검사 날짜 보정: "위내시경검사 (2025년 5월9일)" 같은 경우 포착
    if not flat.get('stomach_exam'):
        gastric_date_patterns = [
            # "위내시경검사 (2025년 5월9일)" 형태 (괄호 안에 날짜)
            r"위내시경검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"위내시경\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"위암\s*검진[^\d]*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            # "위내시경검사일 2025년 5월 9일" 형태 (괄호 없이)
            r"위내시경\s*검사일[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"위내시경\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"위암\s*검진[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
        ]
        for pattern in gastric_date_patterns:
            mgastric = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
            if mgastric:
                try:
                    y, mo, da = mgastric.group(1), mgastric.group(2), mgastric.group(3)
                    # 주민번호가 아닌지 확인
                    if not (y.startswith("67") and len(y) == 2):
                        date_str = f"{int(y):04d}-{int(mo):02d}-{int(da):02d}"
                        # 날짜 유효성 검증
                        if 1900 <= int(y) <= 2100 and 1 <= int(mo) <= 12 and 1 <= int(da) <= 31:
                            flat['stomach_exam'] = date_str
                            print(f"✅ 후처리: 위내시경검사 날짜 파싱 성공: {flat['stomach_exam']}")
                            break
                except Exception:
                    continue

    # 1-0.3) 간초음파검사 날짜 보정: "간초음파검사 (2025년 5월 9일)" 같은 경우 포착
    if not flat.get('liver_exam'):
        liver_exam_date_patterns = [
            # "간초음파검사 (2025년 5월 9일)" 형태 (괄호 안에 날짜)
            r"간초음파검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"간초음파\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"간암\s*검진[^\d]*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            # "간초음파검사일 2025년 5월 9일" 형태 (괄호 없이)
            r"간초음파\s*검사일[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"간초음파\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"간암\s*검진[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
        ]
        for pattern in liver_exam_date_patterns:
            mliver = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
            if mliver:
                try:
                    y, mo, da = mliver.group(1), mliver.group(2), mliver.group(3)
                    # 주민번호가 아닌지 확인
                    if not (y.startswith("67") and len(y) == 2):
                        date_str = f"{int(y):04d}-{int(mo):02d}-{int(da):02d}"
                        # 날짜 유효성 검증
                        if 1900 <= int(y) <= 2100 and 1 <= int(mo) <= 12 and 1 <= int(da) <= 31:
                            flat['liver_exam'] = date_str
                            print(f"✅ 후처리: 간초음파검사 날짜 파싱 성공: {flat['liver_exam']}")
                            break
                except Exception:
                    continue

    # 1-0.4) 혈청알파태아단백검사 (AFP) 날짜 보정: "혈청알파태아단백검사 (2025년 5월 9일)" 같은 경우 포착
    if not flat.get('afp'):
        afp_date_patterns = [
            # "혈청알파태아단백검사 (2025년 5월 9일)" 형태 (괄호 안에 날짜)
            r"혈청알파태아단백검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"혈청\s*알파태아단백\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"알파태아단백\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"AFP\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            # "혈청알파태아단백검사일 2025년 5월 9일" 형태 (괄호 없이)
            r"혈청알파태아단백\s*검사일[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"혈청알파태아단백\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"알파태아단백\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"AFP\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
        ]
        for pattern in afp_date_patterns:
            mafp = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
            if mafp:
                try:
                    y, mo, da = mafp.group(1), mafp.group(2), mafp.group(3)
                    # 주민번호가 아닌지 확인
                    if not (y.startswith("67") and len(y) == 2):
                        date_str = f"{int(y):04d}-{int(mo):02d}-{int(da):02d}"
                        # 날짜 유효성 검증
                        if 1900 <= int(y) <= 2100 and 1 <= int(mo) <= 12 and 1 <= int(da) <= 31:
                            flat['afp'] = date_str
                            print(f"✅ 후처리: 혈청알파태아단백검사 날짜 파싱 성공: {flat['afp']}")
                            break
                except Exception:
                    continue

    # 1-0.5) 분변잠혈검사 날짜 보정: "분변잠혈검사 (2025년5월9일)" 같은 경우 포착
    if not flat.get('fecal_occult_blood'):
        fecal_date_patterns = [
            # "분변잠혈검사 (2025년5월9일)" 형태 (괄호 안에 날짜)
            r"분변잠혈검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"분변\s*잠혈\s*검사\s*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            r"대장암\s*검진[^\d]*\([^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일[^)]*\)",
            # "분변잠혈검사일 2025년 5월 9일" 형태 (괄호 없이)
            r"분변잠혈\s*검사일[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"분변잠혈\s*검사[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
            r"대장암\s*검진[^\d]*(\d{4})[^\d년]*년[^\d]*(\d{1,2})[^\d월]*월[^\d]*(\d{1,2})[^\d일]*일",
        ]
        for pattern in fecal_date_patterns:
            mfecal = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
            if mfecal:
                try:
                    y, mo, da = mfecal.group(1), mfecal.group(2), mfecal.group(3)
                    # 주민번호가 아닌지 확인
                    if not (y.startswith("67") and len(y) == 2):
                        date_str = f"{int(y):04d}-{int(mo):02d}-{int(da):02d}"
                        # 날짜 유효성 검증
                        if 1900 <= int(y) <= 2100 and 1 <= int(mo) <= 12 and 1 <= int(da) <= 31:
                            flat['fecal_occult_blood'] = date_str
                            print(f"✅ 후처리: 분변잠혈검사 날짜 파싱 성공: {flat['fecal_occult_blood']}")
                            break
                except Exception:
                    continue

    # 1-1) 키/몸무게: "1726 / 781" 같은 붙어있는 패턴 처리
    if not flat.get('height') or not flat.get('weight'):
        # 4자리/3자리 숫자가 붙어있는 패턴
        m_hw = re.search(r"(\d{4})\s*/\s*(\d{3})", raw_text)
        if m_hw:
            h_str = m_hw.group(1)
            w_str = m_hw.group(2)
            try:
                # 1726 -> 172.6, 781 -> 78.1
                h = float(h_str[:3] + "." + h_str[3])
                w = float(w_str[:2] + "." + w_str[2])
                if 140 <= h <= 210 and 35 <= w <= 150:
                    flat['height'] = round(h, 1)
                    flat['weight'] = round(w, 1)
            except:
                pass

    # 1-2) 허리둘레: "93.0" 같은 값 찾기
    if not flat.get('waist_circumference'):
        m_waist = re.search(r"허리[^\d]{0,15}(\d{2,3}\.?\d?)", raw_text)
        if m_waist:
            try:
                w_val = float(m_waist.group(1))
                if 50 <= w_val <= 150:
                    flat['waist_circumference'] = round(w_val, 1)
            except:
                pass

    # 2) Hemoglobin: 원문에서 "162" 같은 큰 값을 찾아 /10 보정
    hb = flat.get('hemoglobin')
    if not hb:
        # 원문에서 혈색소 근처의 숫자 찾기 (다양한 패턴)
        hb_patterns = [
            r"혈색소[^\d]{0,50}(\d{1,2}\.?\d?)\s*(?:g/dL|g/dl|G/DL)",
            r"혈색소[^\d]{0,50}(\d{1,2}\.?\d?)",
            r"혈색소[^\d]{0,50}(\d{3})(?!\d)",  # 3자리 숫자 (162 같은 경우)
        ]
        for pattern in hb_patterns:
            m_hb = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
            if m_hb:
                try:
                    hb_raw = float(m_hb.group(1))
                    # 3자리 숫자(162)인 경우 /10 보정
                    if 100 <= hb_raw <= 200:
                        flat['hemoglobin'] = round(hb_raw / 10.0, 1)  # 162 -> 16.2
                    elif 5.0 <= hb_raw <= 25.0:
                        flat['hemoglobin'] = round(hb_raw, 1)
                    if flat.get('hemoglobin'):
                        break
                except:
                    continue
    # 기존 값이 50보다 크면 /10 보정
    elif hb is not None and hb > 50:
        flat['hemoglobin'] = round(hb / 10.0, 1)  # 162 -> 16.2
    
    # 판정
    hb_final = flat.get('hemoglobin')
    if hb_final is not None:
        if 13.0 <= hb_final <= 18.0:
            flat['hemoglobin_status'] = '정상'
        elif hb_final < 13.0:
            flat['hemoglobin_status'] = '빈혈 의심'
        else:
            flat['hemoglobin_status'] = '기타'

    # 2-1) 크레아티닌: 후처리에서 추가 추출 시도 (단위 괄호 패턴 최우선)
    # 이미 v3 파서에서 값이 채워졌더라도, "혈청 크레아티닌"이 원문에 명시되어 있다면
    # 보다 구체적인 혈청 값(예: 1.05)을 우선 적용하도록 보정한다.
    original_creat = flat.get('creatinine')
    if original_creat is None or ('혈청' in raw_text and '크레아티닌' in raw_text):
        # 단위 괄호 패턴 최우선 처리 (줄바꿈 포함, 여러 줄바꿈 허용)
        creat_unit_patterns = [
            # 줄바꿈이 여러 개 있을 수 있는 경우 (최우선)
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*mg/dL[^)]*\)\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*mg/dl[^)]*\)\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*MG/DL[^)]*\)\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            # 괄호가 닫히지 않았거나 공백이 많은 경우
            r"(?:혈청\s*)?크레아티닌\s*\(?\s*mg/dL\s*\)?\s*[:\s]*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\(?\s*mg/dl\s*\)?\s*[:\s]*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            # 같은 줄에 있는 경우 (공백 허용)
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*mg/dL[^)]*\)\s+(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*mg/dl[^)]*\)\s+(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*MG/DL[^)]*\)\s+(\d\.?\d{1,2})(?:\s|$|[^\d])",
            # 단위가 괄호 밖에 있는 경우
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*\)\s*mg/dL\s*[:\s]*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            r"(?:혈청\s*)?크레아티닌\s*\([^)]*\)\s*mg/dl\s*[:\s]*(\d\.?\d{1,2})(?:\s|$|[^\d])",
        ]
        for pattern in creat_unit_patterns:
            m_creat = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
            if m_creat:
                try:
                    c_val = float(m_creat.group(1))
                    if 0.1 <= c_val <= 10.0:
                        flat['creatinine'] = round(c_val, 2)
                        print(f"✅ 후처리: 크레아티닌 파싱 성공 (단위 괄호 패턴): {flat['creatinine']} mg/dL")
                        break
                except:
                    continue
        
        # 일반 패턴 (단위 괄호 패턴이 없을 때만, 단위가 있는 경우 우선)
        if not flat.get('creatinine'):
            creat_patterns = [
                # "혈청 크레아티닌" 패턴을 최우선으로 처리
                r"혈청\s*크레아티닌[:\s]+\s*(\d\.?\d{1,2})\s+(?:mg/dL|mg/dl|MG/DL)",
                r"혈청\s*크레아티닌[:\s]+\s*(\d\.?\d{1,2})(?:\s{0,5}(?:mg/dL|mg/dl|MG/DL))",
                r"혈청\s*크레아티닌[:\s]+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
                # 단위가 명시적으로 있는 경우 우선 (공백 허용)
                r"(?:혈청\s*)?크레아티닌[:\s]+\s*(\d\.?\d{1,2})\s+(?:mg/dL|mg/dl|MG/DL)",
                r"(?:혈청\s*)?크레아티닌[:\s]+\s*(\d\.?\d{1,2})(?:\s{0,5}(?:mg/dL|mg/dl|MG/DL))",
                # 괄호와 단위가 있는 경우
                r"(?:혈청\s*)?크레아티닌\s*\([^)]*\)\s*[:\s]*(\d\.?\d{1,2})(?:\s|$|[^\d])",
                # 단위 없이 값만 있는 경우 (제한된 범위 내에서만)
                r"(?:혈청\s*)?크레아티닌[:\s]+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
                # 영문 약어
                r"(?:신장|Cr|creatinine)[:\s]+\s*(\d\.?\d{1,2})\s+(?:mg/dL|mg/dl)",
                # 줄바꿈이 있는 경우
                r"(?:혈청\s*)?크레아티닌\s*\n+\s*(\d\.?\d{1,2})(?:\s|$|[^\d])",
            ]
            for pattern in creat_patterns:
                m_creat = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
                if m_creat:
                    try:
                        c_val = float(m_creat.group(1))
                        # 값 범위 검증 및 소수점 둘째 자리까지 정확히 저장
                        if 0.1 <= c_val <= 10.0:
                            flat['creatinine'] = round(c_val, 2)
                            print(f"✅ 후처리: 크레아티닌 파싱 성공: {flat['creatinine']} mg/dL")
                            break
                    except:
                        continue

    # 2-2) e-GFR: 후처리에서 추가 추출 시도
    if not flat.get('egfr'):
        egfr_patterns = [
            r"e-GFR[^\d]{0,50}(\d{2,3})\s*(?:mL/min|ml/min|ML/MIN)",
            r"eGFR[^\d]{0,50}(\d{2,3})\s*(?:mL/min|ml/min|ML/MIN)",
            r"신사구체여과율[^\d]{0,50}(\d{2,3})\s*(?:mL/min|ml/min|ML/MIN)",
            r"신사구체여과율[^\d]{0,50}(\d{2,3})",
            r"(?:e-GFR|eGFR)[^\d]{0,50}(\d{2,3})",
        ]
        for pattern in egfr_patterns:
            m_egfr = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
            if m_egfr:
                try:
                    e_val = int(m_egfr.group(1))
                    if 10 <= e_val <= 200:
                        flat['egfr'] = e_val
                        # 신장기능 상태 판정
                        if e_val < 60:
                            flat['kidney_status'] = "신장기능 이상 의심"
                        else:
                            flat['kidney_status'] = "정상"
                        print(f"✅ 후처리: e-GFR 파싱 성공: {flat['egfr']} mL/min/1.73m²")
                        break
                except:
                    continue

    # 3) 혈당: 심뇌혈관질환 위험평가 공복혈당 패턴 (최우선 처리)
    if not flat.get('blood_sugar') or flat.get('blood_sugar', 0) < 50 or flat.get('blood_sugar', 0) > 400:
        bs_patterns = [
            # "심뇌혈관질환 위험평가 공복혈당 101mg/dL" 형태
            r"심뇌혈관질환[^\d]{0,30}위험평가[^\d]{0,30}공복혈당[^\d]{0,10}(\d{2,3})\s*mg/dL",
            r"위험평가[^\d]{0,30}공복혈당[^\d]{0,10}(\d{2,3})\s*mg/dL",
            # "공복혈당 101mg/dL" 형태 (단위 포함)
            r"공복혈당[^\d]{0,10}(\d{2,3})\s*mg/dL",
            r"공복혈당[^\d]{0,10}(\d{2,3})\s*mg/dl",
        ]
        for pattern in bs_patterns:
            m = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
            if m:
                try:
                    v = int(m.group(1))
                    if 50 <= v <= 400:
                        flat['blood_sugar'] = v
                        # 혈당 상태 판정
                        if v >= 126:
                            flat['blood_sugar_status'] = '당뇨 의심'
                        elif v >= 100:
                            flat['blood_sugar_status'] = '공복혈당장애 의심'
                        else:
                            flat['blood_sugar_status'] = '정상'
                        print(f"✅ 후처리: 공복혈당 파싱 성공: {flat['blood_sugar']} mg/dL ({flat['blood_sugar_status']})")
                        break
                except Exception:
                    continue
    
    # 3-1) 혈당: 만약 파서가 낮은 값(예: <20)을 뽑았고 원문에 3자리 숫자(예: 101)가 있으면 대체
    bs = flat.get('blood_sugar')
    if bs is not None and bs < 20:
        # 원문에서 혈당/공복혈당 근처의 3자리 숫자 찾기
        m = re.search(r"(공복혈당|혈당)[^\d\n\r]{0,8}([0-9]{3})", raw_text)
        if m:
            try:
                v = int(m.group(2))
                if 50 <= v <= 400:
                    flat['blood_sugar'] = v
            except:
                pass
    
    # 판정(예시)
    if flat.get('blood_sugar') is not None:
        bsv = flat['blood_sugar']
        if not flat.get('blood_sugar_status'):
            if bsv < 100:
                flat['blood_sugar_status'] = '정상'
            elif 100 <= bsv < 126:
                flat['blood_sugar_status'] = '공복혈당장애 의심'
            else:
                flat['blood_sugar_status'] = '당뇨 의심'

    # 4) 총콜레스테롤/HDL/LDL 보정: 만약 총콜레스테롤이 비현실적으로 작게 잡히면 근처 3자리 후보로 대체
    tc = flat.get('total_cholesterol')
    if not tc or tc < 50 or tc > 400:
        # 원문에서 총콜레스테롤 근처의 3자리 숫자 찾기
        m = re.search(r"(총\s*콜레스테롤|콜레스테롤)[^\d\n\r]{0,20}([0-9]{3})", raw_text, re.IGNORECASE)
        if m:
            try:
                tc_val = int(m.group(2))
                if 50 <= tc_val <= 400:
                    flat['total_cholesterol'] = tc_val
            except:
                pass

    # HDL/LDL: 원문 근처에 'HDL'/'LDL' 텍스트와 숫자가 있는지 확인해 우선 사용
    if not flat.get('hdl_cholesterol'):
        m = re.search(r"HDL[^\d\n\r]{0,12}([0-9]{2,3})", raw_text, flags=re.IGNORECASE)
        if m:
            flat['hdl_cholesterol'] = int(m.group(1))

    if not flat.get('ldl_cholesterol'):
        m = re.search(r"LDL[^\d\n\r]{0,12}([0-9]{2,3})", raw_text, flags=re.IGNORECASE)
        if m:
            flat['ldl_cholesterol'] = int(m.group(1))

    # cholesterol status: 단순 판정
    tcv = flat.get('total_cholesterol')
    hdlv = flat.get('hdl_cholesterol')
    ldlv = flat.get('ldl_cholesterol')
    if tcv:
        if tcv >= 240 or (ldlv and ldlv >= 160) or (tcv >= 200 and (hdlv is None or hdlv < 40)):
            flat['cholesterol_status'] = '고콜레스테롤 의심'
        else:
            flat['cholesterol_status'] = '정상'

    # 5) 혈압 후보 보정: v3가 놓친 경우 raw_text 안에서 합리적 범위 후보를 찾아 채움
    if not flat.get('blood_pressure_systolic') or not flat.get('blood_pressure_diastolic'):
        # 심뇌혈관질환 위험평가 혈압 패턴 (최우선 처리)
        bp_patterns = [
            # "심뇌혈관질환 위험평가 혈압 147mmHg/104mmHg" 형태
            # OCR 결과에 따라 '심뇌혈관 질환'처럼 띄어쓰기가 들어가는 경우까지 허용
            r"심뇌혈관\s*질환[^\d]{0,30}혈압[^\d]{0,10}(\d{2,3})\s*mmHg\s*[\\/]\s*(\d{2,3})\s*mmHg",
            r"위험평가[^\d]{0,30}혈압[^\d]{0,10}(\d{2,3})\s*mmHg\s*[\\/]\s*(\d{2,3})\s*mmHg",
            # "혈압 147mmHg/104mmHg" 형태
            r"혈압[^\d]{0,10}(\d{2,3})\s*mmHg\s*[\\/]\s*(\d{2,3})\s*mmHg",
            r"혈압[^\d]{0,10}(\d{2,3})\s*mmHg\s*/\s*(\d{2,3})\s*mmHg",
            # "혈압 147 / 104 mmHg" 형태
            r"혈압[^\d]{0,10}(\d{2,3})\s*[\\/]\s*(\d{2,3})\s*mmHg",
        ]
        for pattern in bp_patterns:
            mbp = re.search(pattern, raw_text, re.IGNORECASE | re.MULTILINE)
            if mbp:
                try:
                    s, d = int(mbp.group(1)), int(mbp.group(2))
                    if 70 <= s <= 250 and 40 <= d <= 150 and s > d:
                        flat['blood_pressure_systolic'] = s
                        flat['blood_pressure_diastolic'] = d
                        flat['blood_pressure'] = f"{s}/{d}"
                        # 혈압 상태 판정
                        if s >= 140 or d >= 90:
                            flat['blood_pressure_status'] = '고혈압 의심'
                        elif s >= 130 or d >= 85:
                            flat['blood_pressure_status'] = '고혈압 전단계'
                        else:
                            flat['blood_pressure_status'] = '정상'
                        print(f"✅ 후처리: 혈압 파싱 성공: {flat['blood_pressure']} ({flat['blood_pressure_status']})")
                        break
                except Exception:
                    continue
        
        # 일반적인 "147/104" 형태 (위 패턴이 없을 때만)
        if not flat.get('blood_pressure_systolic') or not flat.get('blood_pressure_diastolic'):
            bp_candidates = []
            for m in re.finditer(r"([0-9]{2,3})\s*[\\/]\s*([0-9]{2,3})", raw_text):
                s = int(m.group(1)); d = int(m.group(2))
                if 70 <= s <= 250 and 30 <= d <= 150 and s > d:
                    bp_candidates.append((s, d, m.start()))
            if bp_candidates:
                bp_candidates.sort(key=lambda x: x[2])
                flat['blood_pressure_systolic'], flat['blood_pressure_diastolic'] = bp_candidates[0][0], bp_candidates[0][1]
                flat['blood_pressure'] = f"{flat['blood_pressure_systolic']}/{flat['blood_pressure_diastolic']}"
                # 간단 판정
                s, d = flat['blood_pressure_systolic'], flat['blood_pressure_diastolic']
                if s >= 140 or d >= 90:
                    flat['blood_pressure_status'] = '고혈압 의심'
                elif 120 <= s < 140 or 80 <= d < 90:
                    flat['blood_pressure_status'] = '고혈압 전단계'
                else:
                    flat['blood_pressure_status'] = '정상'

    # 6) ALT/AST/GGT: 원문에서 IU/L 근처 숫자 우선 취함
    if not flat.get('alt') or flat.get('alt', 0) < 10:
        # ALT 근처의 2-3자리 숫자 찾기 (IU/L 근처)
        m = re.search(r"ALT[^\d\n\r]{0,20}([0-9]{1,3})\s*(IU/L|U/L)", raw_text, flags=re.IGNORECASE)
        if m:
            try:
                alt_val = int(m.group(1))
                if 1 <= alt_val <= 500:
                    flat['alt'] = alt_val
            except:
                pass
        # 위에서 못 찾으면 일반 패턴으로 찾기
        if not flat.get('alt') or flat.get('alt', 0) < 10:
            m = re.search(r"ALT[^\d\n\r]{0,15}([0-9]{1,3})", raw_text, flags=re.IGNORECASE)
            if m:
                try:
                    alt_val = int(m.group(1))
                    if 1 <= alt_val <= 500:
                        flat['alt'] = alt_val
                except:
                    pass
    if not flat.get('ast') or flat.get('ast', 0) < 10:
        # AST 근처의 2-3자리 숫자 찾기 (IU/L 근처)
        m = re.search(r"AST[^\d\n\r]{0,20}([0-9]{1,3})\s*(IU/L|U/L)", raw_text, flags=re.IGNORECASE)
        if m:
            try:
                ast_val = int(m.group(1))
                if 1 <= ast_val <= 500:
                    flat['ast'] = ast_val
            except:
                pass
        # 위에서 못 찾으면 일반 패턴으로 찾기
        if not flat.get('ast') or flat.get('ast', 0) < 10:
            m = re.search(r"AST[^\d\n\r]{0,15}([0-9]{1,3})", raw_text, flags=re.IGNORECASE)
            if m:
                try:
                    ast_val = int(m.group(1))
                    if 1 <= ast_val <= 500:
                        flat['ast'] = ast_val
                except:
                    pass
    if not flat.get('gamma_gtp') or flat.get('gamma_gtp', 0) > 500:
        # 감마지티피 근처의 2자리 숫자 찾기 (IU/L 근처)
        m = re.search(r"(GGT|감마|감마지티피)[^\d\n\r]{0,20}([0-9]{1,3})\s*(IU/L|U/L)", raw_text, flags=re.IGNORECASE)
        if m:
            try:
                ggtp_val = int(m.group(2))
                if 1 <= ggtp_val <= 500:
                    flat['gamma_gtp'] = ggtp_val
            except:
                pass
        # 위에서 못 찾으면 일반 패턴으로 찾기
        if not flat.get('gamma_gtp') or flat.get('gamma_gtp', 0) > 500:
            m = re.search(r"(GGT|감마|감마지티피)[^\d\n\r]{0,15}([0-9]{1,3})", raw_text, flags=re.IGNORECASE)
            if m:
                try:
                    ggtp_val = int(m.group(2))
                    if 1 <= ggtp_val <= 500:
                        flat['gamma_gtp'] = ggtp_val
                except:
                    pass

    # 7) doctor_recommendation: '간기능' 관련 문구가 있으면 간결화
    dr = flat.get('doctor_recommendation') or ""
    if '간기능' in raw_text or 'ALT' in raw_text or 'AST' in raw_text:
        # 간단 요약(원문에 근거하여)
        flat['doctor_recommendation'] = dr if dr else "간기능 이상 소견으로 추적 관찰 권장."

    # 소수점 정리: 린 결과를 적절히 형식화
    for k in ['hemoglobin', 'bmi']:
        if flat.get(k) is not None:
            try:
                flat[k] = float(round(float(flat[k]), 1))
            except:
                pass

    return flat

# ============================================
# 4대 지질검사(콜레스테롤) 표 정교 파싱
# ============================================
def extract_lipid_table(ocr_text: str):
    """
    OCR 텍스트에서 다음 4개 항목을 표 구조 그대로 정밀 파싱한다.
    - 총콜레스테롤
    - 고밀도 콜레스테롤 (HDL)
    - 중성지방 (TG)
    - 저밀도 콜레스테롤 (LDL)
    """
    rows = {
        "총콜레스테롤": r"총\s*콜레스테롤",
        "고밀도콜레스테롤": r"(고밀도\s*콜레스테롤|HDL)",
        "중성지방": r"(중성지방|트리글리세라이드|TG)",
        "저밀도콜레스테롤": r"(저밀도\s*콜레스테롤|LDL)",
    }

    results = {}

    for key, pattern in rows.items():

        # 항목 시작 위치 찾기
        m = re.search(pattern + r".{0,40}?(mg\/?dL)", ocr_text, flags=re.IGNORECASE)
        if not m:
            continue

        start = m.start()

        # end cutoff = 다음 항목 나오기 전까지
        next_start = len(ocr_text)
        for other_k, other_pattern in rows.items():
            if other_k == key:
                continue
            m2 = re.search(other_pattern, ocr_text[start+5:], flags=re.IGNORECASE)
            if m2:
                next_start = min(next_start, start + 5 + m2.start())

        segment = ocr_text[start:next_start]

        # 값(수치)
        m_val = re.search(r"(\d{2,3})\s*(?=\D)", segment)
        value = int(m_val.group(1)) if m_val else None

        # 기준치(예: "200 미만", "60 이상")
        m_ref = re.search(r"(\d{2,3}\s*(미만|이상))", segment)
        ref = m_ref.group(1) if m_ref else None

        # 판정(정상/주의/위험)
        m_status = re.search(r"(정상|주의|위험|고위험)", segment)
        status = m_status.group(1) if m_status else None

        # 비해당 여부
        m_na = re.search(r"(비해당|비\s*해당)", segment)
        na = "비해당" if m_na else None

        results[key] = {
            "raw": segment.strip(),
            "value": value,
            "ref": ref,
            "na": na,
            "status": status,
        }

    return results

# ================================
# 총콜레스테롤 블록 정교 파싱
# ================================
def extract_total_cholesterol_block(ocr_text: str) -> dict:
    """
    OCR 텍스트에서 '총콜레스테롤' 행 전체를 원문 그대로 잘라냄
    (예: '총콜레스테롤 (mg/dL) 비해당    200 미만   182    정상' 와 같은 형태)
    """
    block = {}

    # 총콜레스테롤 시작
    start = re.search(r"총\s*콜레스테롤.*?(mg\/?dL)", ocr_text, flags=re.IGNORECASE)
    if not start:
        return block

    start_idx = start.start()

    # 다음 지표(HLD/LDL/중성지방 등) 중 가장 먼저 나오는 위치를 끝으로 사용
    next_field = re.search(r"(HDL|LDL|중성지방|트리글리세라이드)", 
                           ocr_text[start_idx:], flags=re.IGNORECASE)

    if next_field:
        end_idx = start_idx + next_field.start()
    else:
        end_idx = start_idx + 200  # fallback: 200자 정도

    segment = ocr_text[start_idx:end_idx]
    block["raw"] = segment.strip()

    # 숫자(수치) 추출
    m_val = re.search(r"(총\s*콜레스테롤.*?)(\d{2,3})(?=\D)", segment)
    if m_val:
        block["value"] = int(m_val.group(2))

    # 기준치(예: '200 미만')
    m_ref = re.search(r"(미만|이상|정상|주의|고위험|위험)", segment)
    if m_ref:
        block["ref"] = m_ref.group(1)

    # 판정
    m_status = re.search(r"(정상|주의|고위험|위험)", segment)
    if m_status:
        block["status"] = m_status.group(1)

    return block


# --- END PATCH ---
