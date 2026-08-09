# parse_health_check_v3.py
# v3: 표(테이블) 기반 고정밀 파서 (OCR 표 영역 전용)
# 사용: from parse_health_check_v3 import parse_from_ocr ; data = parse_from_ocr(ocr_text)

import re
import json
from typing import Dict, Any, List, Tuple


# -----------------------
# 보정/유틸 함수
# -----------------------
def normalize_text(s: str) -> str:
    """OCR 잡음(특수문자, 비표준 공백, 잘못된 문자 등) 정리"""
    if not s:
        return ""
    # 통일 공백
    s = s.replace("\r", "\n")
    s = re.sub(r"[ \t\u3000]+", " ", s)
    # 흔한 OCR 기호들 제거/치환
    s = s.replace("O", "0") if False else s  # 보수적 처리: 대문 O->0는 맥락에 따라 위험하기에 사용하지 않음
    s = s.replace("·", ".")
    s = s.replace("‚", ".")
    s = s.replace("，", ",")
    s = s.replace("／", "/")
    s = re.sub(r"[^\x00-\x7F\u3131-\u318E\uAC00-\uD7A30-9\.\,\/\%\-\+\u3131-\u318F\u1100-\u11FF\u3130-\u318F\s가-힣()·]", " ", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def find_all_numbers(s: str) -> List[float]:
    """문자열에서 숫자들을 찾아 float로 반환 (정상화 적용)"""
    if not s:
        return []
    # 숫자 패턴: 1) 3/2 with slash, 2) decimals, 3) long ints
    tokens = re.findall(r"\d+[.,]?\d*", s)
    nums = []
    for t in tokens:
        t2 = t.replace(",", ".")
        try:
            n = float(t2)
        except:
            continue
        nums.append(n)
    return nums


def heuristically_fix_value(n: float, field_hint: str = "") -> float:
    """
    OCR이 숫자에서 소수점이 사라지거나 붙어버린 경우 보정.
    - height: 140-210 ideal
    - weight: 30-200 ideal
    - bmi: 10-60 ideal
    - hb: 6-20 ideal (혹은 60-200 -> divide by 10)
    - common rule: if n is unreasonably large, try dividing by 10 or 100
    """
    if n is None:
        return None
    # integers that should be decimals: e.g., 1726 -> 172.6 (if in plausible range after /10)
    # Try heuristics
    # If field_hint suggests height or weight prefer that heuristic
    def try_divs(x):
        candidates = [x]
        if x >= 100 and x < 10000:
            candidates.append(x / 10.0)
        if x >= 1000:
            candidates.append(x / 100.0)
        return candidates

    candidates = try_divs(n)
    # scoring by plausibility ranges
    best = None
    best_score = 1e9

    for c in candidates:
        score = 0
        # pick based on field_hint
        if field_hint in ("height",):
            # closer to 170 ideal
            if 100 <= c <= 250:
                score = abs(c - 170)
            else:
                score = abs(c - 500)
        elif field_hint in ("weight",):
            if 20 <= c <= 250:
                score = abs(c - 70)
            else:
                score = abs(c - 500)
        elif field_hint in ("bmi",):
            if 10 <= c <= 60:
                score = abs(c - 24)
            else:
                score = abs(c - 500)
        elif field_hint in ("hemoglobin",):
            # Hb usually 10~18
            if 5 <= c <= 25:
                score = abs(c - 14)
            else:
                score = abs(c/10.0 - 14) + 50
        elif field_hint in ("blood_sugar",):
            if 40 <= c <= 500:
                score = abs(c - 100)
            else:
                score = abs(c - 1000)
        else:
            # general: prefer values in clinical ranges
            if 0 <= c <= 300:
                score = abs(c - 50)
            else:
                score = abs(c - 1000)

        if score < best_score:
            best_score = score
            best = c

    return round(best, 1)


def choose_best_pair(nums: List[float], hint1: str, hint2: str) -> Tuple[Any, Any]:
    """두 숫자 조합 중에서 첫은 height, 둘은 weight 같은 경우에 가장 그럴듯한 조합을 골라 반환"""
    if not nums:
        return None, None
    # if exactly two numbers, use heuristics
    if len(nums) == 2:
        h = heuristically_fix_value(nums[0], hint1)
        w = heuristically_fix_value(nums[1], hint2)
        # also check alt order (maybe OCR swapped)
        h2 = heuristically_fix_value(nums[1], hint1)
        w2 = heuristically_fix_value(nums[0], hint2)
        # choose combination where both in plausible ranges
        def plausible(hv, wv):
            return 100 <= hv <= 230 and 20 <= wv <= 300
        if plausible(h, w):
            return h, w
        if plausible(h2, w2):
            return h2, w2
        # else pick the one where height closer to 170
        if abs(h - 170) + abs(w - 70) <= abs(h2 - 170) + abs(w2 - 70):
            return h, w
        else:
            return h2, w2
    # if >2, try sliding windows
    for i in range(len(nums)-1):
        a = heuristically_fix_value(nums[i], hint1)
        b = heuristically_fix_value(nums[i+1], hint2)
        if 100 <= a <= 230 and 20 <= b <= 300:
            return a, b
    return None, None

# ==========================================================
# 지질검사 4개 항목(총콜·HDL·LDL·중성지방) 표 정밀 파싱
# ==========================================================
def extract_lipid_table_v5(text: str):
    """
    기준치(미만/이상/비해당) + 숫자 패턴을 이용해
    총콜/HDL/LDL/TG 을 항목명 없이도 파싱하는 버전.
    """

    lipid = {
        "총콜레스테롤": {"value": None, "ref": None, "status": None},
        "고밀도콜레스테롤": {"value": None, "ref": None, "status": None},
        "저밀도콜레스테롤": {"value": None, "ref": None, "status": None},
        "중성지방": {"value": None, "ref": None, "status": None}
    }

    # OCR 전체에서 기준치 패턴을 먼저 잡는다
    # ex) "200미만", "60이상", "130미만"
    ref_pattern = r"(\d{2,3})\s*(미만|이상)"

    refs = re.findall(ref_pattern, text)
    # ex) [("200","미만"), ("60","이상"), ("130","미만")]

    # 일반적 순서: 총콜 → HDL → LDL → TG
    ref_order = ["총콜레스테롤", "고밀도콜레스테롤", "저밀도콜레스테롤", "중성지방"]

    for idx, ref in enumerate(refs):
        if idx >= 4:
            break

        value_range = int(ref[0])
        condition = ref[1]

        key = ref_order[idx]
        lipid[key]["ref"] = f"{value_range}{condition}"

        # 기준치 바로 근처 숫자를 value로 추출
        seg_pattern = rf"{value_range}\s*{condition}(.{{0,20}}?)(\d{{2,3}})"
        m = re.search(seg_pattern, text)

        if m:
            lipid[key]["value"] = int(m.group(2))

        # 판정(정상/의심 등)
        status_m = re.search(r"(정상|의심|위험|유질환자|낮음)", m.group(1) if m else "", re.UNICODE)
        if status_m:
            lipid[key]["status"] = status_m.group(1)

    return lipid

# -----------------------
# 핵심 추출 함수 (행 기반)
# -----------------------
def parse_table_lines(lines: List[str]) -> Dict[str, Any]:
    data = {
        "exam_date": None,
        "institution_name": None,
        "exam_type": "일반 건강검진",
        "name": None,
        "height": None,
        "weight": None,
        "bmi": None,
        "waist_circumference": None,
        "vision_left": None,
        "vision_right": None,
        "hearing_left": None,
        "hearing_right": None,
        "blood_pressure_systolic": None,
        "blood_pressure_diastolic": None,
        "blood_pressure_status": None,
        "hemoglobin": None,
        "hemoglobin_status": None,
        "blood_sugar": None,
        "blood_sugar_status": None,
        "total_cholesterol": None,
        "hdl_cholesterol": None,
        "ldl_cholesterol": None,
        "triglycerides": None,
        "cholesterol_status": None,
        "ast": None,
        "alt": None,
        "gamma_gtp": None,
        "liver_status": None,
        "creatinine": None,
        "egfr": None,
        "kidney_status": None,
        "urine_protein": None,
        "urinalysis": None,
        "chest_disease": None,
        "oral_exam": None,
        "fecal_occult_blood": None,
        "colon_exam_value": None,
        "stomach_exam": None,
        "liver_exam": None,
        "afp": None,
        "doctor_recommendation": None
    }

    # Normalize lines first
    nlines = [normalize_text(l) for l in lines if l.strip() != ""]
    # create a joined context for fuzzy searches
    full_text = " ".join(nlines)

    # Basic fields from anywhere
    name_m = re.search(r"수검자\s*성명\s*[:\s]*([가-힣]{2,4})", full_text)
    if name_m:
        data["name"] = name_m.group(1)
    else:
        # fallback: look for pattern like "우지석 670301-1"
        m = re.search(r"([가-힣]{2,4})\s+\d{6}-\d", full_text)
        if m:
            data["name"] = m.group(1)

    inst_m = re.search(r"(요양기관명|검진기관|장이편한내과의원|장[이]편한)[^\n]{0,40}", full_text, re.IGNORECASE)
    if inst_m:
        data["institution_name"] = inst_m.group(0).strip()

    date_m = re.search(r"(\d{4})[년\.\- ]*(\d{1,2})[월\.\- ]*(\d{1,2})", full_text)
    if date_m:
        y, mo, d = date_m.group(1), date_m.group(2), date_m.group(3)
        data["exam_date"] = f"{y}-{mo.zfill(2)}-{d.zfill(2)}"

    # iterate each normalized line and detect patterns
    for line in nlines:
        low = line.lower()

        # ----- 키/몸무게 패턴 -----
        if any(k in line for k in ["키", "몸무게", "체중", "키/몸무게", "cm / kg", "cm/kg"]):
            # find numbers in the line (including patterns like 1726 / 781)
            # treat slash-delimited pairs first
            pair_slash = re.search(r"(\d+[.,]?\d*)\s*[/\\]\s*(\d+[.,]?\d*)", line)
            if pair_slash:
                a = float(pair_slash.group(1).replace(",", "."))
                b = float(pair_slash.group(2).replace(",", "."))
                h, w = choose_best_pair([a, b], "height", "weight")
                if h and w:
                    data["height"] = h
                    data["weight"] = w
                    # attempt BMI if present nearby or calculate
                    try:
                        if data["height"] and data["weight"]:
                            data["bmi"] = round(data["weight"] / ((data["height"]/100.0)**2), 1)
                    except:
                        pass
                    continue
            # if no slash pairs, try all numbers on the line
            nums = find_all_numbers(line)
            if nums:
                # try to select plausible height & weight pair
                h, w = choose_best_pair(nums, "height", "weight")
                if h and w:
                    data["height"] = h
                    data["weight"] = w
                    try:
                        data["bmi"] = round(data["weight"] / ((data["height"]/100.0)**2), 1)
                    except:
                        pass
                    continue

        # ----- BMI 단독 -----
        if "체질량" in line or "BMI" in line or "질량지수" in line:
            nums = find_all_numbers(line)
            if nums:
                v = heuristically_fix_value(nums[0], "bmi")
                data["bmi"] = v
                continue

        # ----- 허리둘레 -----
        if "허리" in line or "복부" in line:
            nums = find_all_numbers(line)
            if nums:
                v = heuristically_fix_value(nums[0], "waist")
                # waist plausible range
                if 40 <= v <= 150:
                    data["waist_circumference"] = v
                    continue

        # ----- 시력 -----
        if "시력" in line:
            m = re.search(r"(\d(\.\d+)?)\s*[/\\]\s*(\d(\.\d+)?)", line)
            if m:
                data["vision_left"] = float(m.group(1))
                data["vision_right"] = float(m.group(3))
                continue
            # sometimes separated numbers after keyword
            nums = find_all_numbers(line)
            if len(nums) >= 2:
                data["vision_left"] = nums[0]
                data["vision_right"] = nums[1]
                continue

        # ----- 청력 -----
        if "청력" in line:
            m = re.search(r"(정상|이상|[0-9]+)\s*[/\\]\s*(정상|이상|[0-9]+)", line)
            if m:
                left = m.group(1)
                right = m.group(2)
                # store raw
                try:
                    data["hearing_left"] = int(left) if left.isdigit() else left
                except:
                    data["hearing_left"] = left
                try:
                    data["hearing_right"] = int(right) if right.isdigit() else right
                except:
                    data["hearing_right"] = right
                continue

        # ----- 혈압 -----
        if "혈압" in line or "고혈압" in line:
            # look for a slash pair like 147 / 104
            m = re.search(r"(\d{2,3})\s*[/\\]\s*(\d{2,3})", line)
            if m:
                sys_val = int(m.group(1))
                dia_val = int(m.group(2))
                # plausibility checks
                if 70 <= sys_val <= 260 and 30 <= dia_val <= 180:
                    data["blood_pressure_systolic"] = sys_val
                    data["blood_pressure_diastolic"] = dia_val
                    if sys_val >= 140 or dia_val >= 90:
                        data["blood_pressure_status"] = "고혈압 의심"
                    elif sys_val >= 130 or dia_val >= 85:
                        data["blood_pressure_status"] = "주의"
                    else:
                        data["blood_pressure_status"] = "정상"
                    continue

        # ----- 혈색소 (Hb) -----
        if "혈색소" in line or "헤모글로빈" in line or re.search(r"\bhb\b", line, re.IGNORECASE):
            nums = find_all_numbers(line)
            if nums:
                raw = nums[0]
                # many OCRs read 16.2 as 162, so fix heuristically
                if raw > 30:
                    raw_fixed = heuristically_fix_value(raw, "hemoglobin")
                else:
                    raw_fixed = round(raw, 1)
                # 값 범위 검증 (5.0 ~ 25.0)
                if 5.0 <= raw_fixed <= 25.0:
                    data["hemoglobin"] = raw_fixed
                    if data["hemoglobin"] < 12:
                        data["hemoglobin_status"] = "빈혈 의심"
                    else:
                        data["hemoglobin_status"] = "정상"
                    continue
            # 같은 줄에 없으면 다음 줄에서 찾기 (표 형식)
            if data.get("hemoglobin") is None:
                # 현재 줄 다음 3줄까지 확인
                line_idx = nlines.index(line) if line in nlines else -1
                if line_idx >= 0 and line_idx < len(nlines) - 1:
                    for next_line in nlines[line_idx+1:line_idx+4]:
                        nums = find_all_numbers(next_line)
                        if nums:
                            raw = nums[0]
                            if raw > 30:
                                raw_fixed = heuristically_fix_value(raw, "hemoglobin")
                            else:
                                raw_fixed = round(raw, 1)
                            if 5.0 <= raw_fixed <= 25.0:
                                data["hemoglobin"] = raw_fixed
                                if data["hemoglobin"] < 12:
                                    data["hemoglobin_status"] = "빈혈 의심"
                                else:
                                    data["hemoglobin_status"] = "정상"
                                break
                    if data.get("hemoglobin"):
                        continue

        # ----- 공복혈당 -----
        if "공복" in line and ("혈당" in line or "mg/dl" in line.lower() or "mg/dl" in line):
            nums = find_all_numbers(line)
            if nums:
                gs = nums[0]
                # sometimes 101 read ok, sometimes 10.1 read -> round to int
                if gs < 30:  # unlikely blood sugar
                    gs = heuristically_fix_value(gs, "blood_sugar")
                data["blood_sugar"] = int(round(gs))
                if data["blood_sugar"] >= 126:
                    data["blood_sugar_status"] = "당뇨 의심"
                elif data["blood_sugar"] >= 100:
                    data["blood_sugar_status"] = "주의"
                else:
                    data["blood_sugar_status"] = "정상"
                continue
        # "혈당" alone fallback
        if "혈당" in line and data.get("blood_sugar") is None:
            nums = find_all_numbers(line)
            if nums:
                gs = nums[0]
                if gs < 30:
                    gs = heuristically_fix_value(gs, "blood_sugar")
                data["blood_sugar"] = int(round(gs))
                if data["blood_sugar"] >= 126:
                    data["blood_sugar_status"] = "당뇨 의심"
                elif data["blood_sugar"] >= 100:
                    data["blood_sugar_status"] = "주의"
                else:
                    data["blood_sugar_status"] = "정상"
                continue

        # ----- 지질 (총콜레스테롤, HDL, LDL, 중성지방) -----
        #if any(k in line for k in ["총콜레스테롤", "total cholesterol", "tc", "콜레스테롤"]):
            nums = find_all_numbers(line)
            if nums:
                data["total_cholesterol"] = int(round(heuristically_fix_value(nums[0], "total_cholesterol")))
                if data["total_cholesterol"] >= 240:
                    data["cholesterol_status"] = "위험"
                elif data["total_cholesterol"] >= 200:
                    data["cholesterol_status"] = "주의"
                else:
                    data["cholesterol_status"] = "정상"
                continue
        #if re.search(r"\bHDL\b", line, re.IGNORECASE) or "고밀도" in line:
            nums = find_all_numbers(line)
            if nums:
                data["hdl_cholesterol"] = int(round(heuristically_fix_value(nums[0], "hdl")))
                continue
        #if re.search(r"\bLDL\b", line, re.IGNORECASE) or "저밀도" in line:
            nums = find_all_numbers(line)
            if nums:
                data["ldl_cholesterol"] = int(round(heuristically_fix_value(nums[0], "ldl")))
                continue
        #if any(k in line for k in ["중성지방", "tg", "triglyceride"]):
            nums = find_all_numbers(line)
            if nums:
                data["triglycerides"] = int(round(heuristically_fix_value(nums[0], "triglyceride")))
                continue

        # ----- 간수치 AST / ALT / γGTP -----
        if re.search(r"\bAST\b", line, re.IGNORECASE) and data.get("ast") is None:
            nums = find_all_numbers(line)
            if nums:
                data["ast"] = int(round(heuristically_fix_value(nums[0], "ast")))
                continue
        if re.search(r"\bALT\b", line, re.IGNORECASE) and data.get("alt") is None:
            nums = find_all_numbers(line)
            if nums:
                data["alt"] = int(round(heuristically_fix_value(nums[0], "alt")))
                continue
        if re.search(r"(γGTP|GTP|GGT)", line, re.IGNORECASE) and data.get("gamma_gtp") is None:
            nums = find_all_numbers(line)
            if nums:
                data["gamma_gtp"] = int(round(heuristically_fix_value(nums[0], "gamma_gtp")))
                continue

        # ----- 신장 (Cr / eGFR) -----
        if re.search(r"(크레아티닌|creatinin|cr[^a-z])", line, re.IGNORECASE) and data.get("creatinine") is None:
            nums = find_all_numbers(line)
            if nums:
                cr_val = round(heuristically_fix_value(nums[0], "creatinine"), 2)
                # 값 범위 검증 (0.1 ~ 10.0)
                if 0.1 <= cr_val <= 10.0:
                    data["creatinine"] = cr_val
                    continue
            # 같은 줄에 없으면 다음 줄에서 찾기 (표 형식)
            if data.get("creatinine") is None:
                line_idx = nlines.index(line) if line in nlines else -1
                if line_idx >= 0 and line_idx < len(nlines) - 1:
                    for next_line in nlines[line_idx+1:line_idx+4]:
                        nums = find_all_numbers(next_line)
                        if nums:
                            cr_val = round(heuristically_fix_value(nums[0], "creatinine"), 2)
                            if 0.1 <= cr_val <= 10.0:
                                data["creatinine"] = cr_val
                                break
                    if data.get("creatinine"):
                        continue
        if re.search(r"(e[- ]?gfr|신사구체여과율)", line, re.IGNORECASE) and data.get("egfr") is None:
            nums = find_all_numbers(line)
            if nums:
                egfr_val = int(round(heuristically_fix_value(nums[0], "egfr")))
                # 값 범위 검증 (10 ~ 200)
                if 10 <= egfr_val <= 200:
                    data["egfr"] = egfr_val
                    if data["egfr"] < 60:
                        data["kidney_status"] = "신장기능 이상 의심"
                    else:
                        data["kidney_status"] = "정상"
                    continue
            # 같은 줄에 없으면 다음 줄에서 찾기 (표 형식)
            if data.get("egfr") is None:
                line_idx = nlines.index(line) if line in nlines else -1
                if line_idx >= 0 and line_idx < len(nlines) - 1:
                    for next_line in nlines[line_idx+1:line_idx+4]:
                        nums = find_all_numbers(next_line)
                        if nums:
                            egfr_val = int(round(heuristically_fix_value(nums[0], "egfr")))
                            if 10 <= egfr_val <= 200:
                                data["egfr"] = egfr_val
                                if data["egfr"] < 60:
                                    data["kidney_status"] = "신장기능 이상 의심"
                                else:
                                    data["kidney_status"] = "정상"
                                break
                    if data.get("egfr"):
                        continue

        # ----- 분변잠혈 (대장암) -----
        if "분변" in line or "잠혈" in line or "분변잠혈" in line:
            m = re.search(r"(양성|음성|\+|\-)", line)
            if m:
                val = m.group(1)
                if val in ["+", "양성"]:
                    data["fecal_occult_blood"] = "양성"
                else:
                    data["fecal_occult_blood"] = "음성"
                continue

        # ----- AFP (간암표지자) -----
        if re.search(r"\bAFP\b", line, re.IGNORECASE):
            nums = find_all_numbers(line)
            if nums:
                data["afp"] = round(heuristically_fix_value(nums[0], "afp"), 2)
                continue

        # ----- 흉부결과, 구강검진, 권고사항 등 (문구 기반) -----
        if "흉부" in line or "x-ray" in line.lower() or "흉부촬영" in line:
            if "정상" in line:
                data["chest_disease"] = "정상"
            elif "의심" in line or "이상" in line:
                data["chest_disease"] = "이상"
            continue

        if "구강" in line and ("정상" in line or "이상" in line):
            if "정상" in line:
                data["oral_exam"] = "정상"
            else:
                data["oral_exam"] = "이상"
            continue

        # 권고사항 키워드
        if "권고" in line or "추적" in line or "정밀" in line or "내시경" in line:
            # append as recommendation (short)
            prev = data.get("doctor_recommendation") or ""
            if prev:
                data["doctor_recommendation"] = prev + " / " + line
            else:
                data["doctor_recommendation"] = line
            continue

    # final small fixes: some numeric fields derived from others
    if data.get("height") and data.get("weight") and not data.get("bmi"):
        try:
            data["bmi"] = round(data["weight"] / ((data["height"]/100.0)**2), 1)
        except:
            pass

    # ----------------------------------------------------
    # 지질 검사(총콜·HDL·LDL·중성지방) 표 기반 정밀 파싱
    # ----------------------------------------------------
    lipid = extract_lipid_table_v5(full_text)

    if "총콜레스테롤" in lipid and lipid["총콜레스테롤"].get("value"):
        data["total_cholesterol"] = lipid["총콜레스테롤"]["value"]
        data["cholesterol_status"] = lipid["총콜레스테롤"]["status"]

    if "고밀도콜레스테롤" in lipid and lipid["고밀도콜레스테롤"].get("value"):
        data["hdl_cholesterol"] = lipid["고밀도콜레스테롤"]["value"]

    if "저밀도콜레스테롤" in lipid and lipid["저밀도콜레스테롤"].get("value"):
        data["ldl_cholesterol"] = lipid["저밀도콜레스테롤"]["value"]

    if "중성지방" in lipid and lipid["중성지방"].get("value"):
        data["triglycerides"] = lipid["중성지방"]["value"]

    return data


# -----------------------
# Entry function: OCR 원문 넣으면 라인 단위 분리 후 parse
# -----------------------
def parse_from_ocr(ocr_text: str) -> Dict[str, Any]:
    """
    OCR 원문(전체 페이지)을 입력받아서 표 기반으로 파싱한 결과 dict 반환.
    추천 사용: parse_from_ocr(ocr_text) ; 결과 JSON 저장/전송 가능
    """
    if not ocr_text:
        return {}

    # split into lines using page markers and newlines; keep order
    # we expect OCR to include "===== PAGE X =====" or "========== 페이지" or just newlines
    # Normalize page markers to newline and then get lines
    # Keep lines that have some alphanumeric content
    cleaned = ocr_text.replace("=====", " ").replace("PAGE", " ").replace("페이지", " ")
    cleaned = normalize_text(cleaned)
    # split into logical lines based on original newline characters preserved in input
    # Some OCR may have collapsed lines; attempt to split on '  ' double spaces that separate cols
    raw_lines = re.split(r"\n+", ocr_text)
    # fallback: if no newline, split by '  ' groups
    if len(raw_lines) <= 1:
        raw_lines = re.split(r"\s{2,}", cleaned)

    # normalize per-line and filter
    norm_lines = [normalize_text(l) for l in raw_lines if l.strip() != ""]
    return parse_table_lines(norm_lines)


# -----------------------
# Pretty print & JSON helper
# -----------------------
def pretty_print_result(res: Dict[str, Any]):
    print("\n=== 파싱 결과 (v3 표기반) ===")
    print(json.dumps(res, ensure_ascii=False, indent=2))


# -----------------------
# CLI 테스트용 main
# -----------------------
if __name__ == "__main__":
    import sys
    if len(sys.argv) >= 2:
        infile = sys.argv[1]
        with open(infile, 'r', encoding='utf-8') as f:
            ocr_text = f.read()
        result = parse_from_ocr(ocr_text)
        pretty_print_result(result)
    else:
        print("Usage: python parse_health_check_v3.py <ocr_text_file.txt>")
        print("또는 파이썬에서 parse_from_ocr(ocr_text) 호출하여 사용하세요.")
