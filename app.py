# -*- coding: utf-8 -*-
# type: ignore

from flask import request, jsonify, send_from_directory, render_template, send_file, redirect
from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from sqlalchemy import text, or_
from openai import OpenAI
import base64
import json
import requests
import time
import sys
import os, datetime, jwt
import hashlib
import random
import string

# Windows 콘솔 인코딩 문제 해결
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass
import psycopg2
from dotenv import load_dotenv, set_key
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from PIL import Image
from pdf2image import convert_from_bytes
import re
from werkzeug.utils import secure_filename
import numpy as np
from threading import Thread

# PaddleOCR 초기화 (한 번만 수행하여 성능 최적화)
_paddleocr_reader = None
try:
    from paddleocr import PaddleOCR
    OCR_AVAILABLE = True
    def get_paddleocr_reader():
        global _paddleocr_reader
        if _paddleocr_reader is None:
            print("🔧 PaddleOCR 초기화 중... (한글/영어/특수문자 최적화)")
            _paddleocr_reader = PaddleOCR(use_textline_orientation=True, lang='korean')
            print("✅ PaddleOCR 초기화 완료")
        return _paddleocr_reader
except ImportError:
    OCR_AVAILABLE = False
    print("⚠️ paddleocr가 설치되지 않았습니다. pip install paddleocr로 설치해주세요.")
    def get_paddleocr_reader():
        raise Exception("PaddleOCR이 설치되지 않았습니다. pip install paddleocr로 설치해주세요.")

def warm_up_paddleocr():
    """
    PaddleOCR 모델을 미리 로드하여 첫 요청에서의 지연을 줄이기 위한 워밍업 함수.
    서버 시작 후 최초 요청 시 한 번만 실행된다.
    """
    if not OCR_AVAILABLE:
        return
    try:
        print("🔧 PaddleOCR warm-up 시작 (초기 요청에서 한 번만 실행)...")
        get_paddleocr_reader()
        print("✅ PaddleOCR warm-up 완료")
    except Exception as e:
        print(f"⚠️ PaddleOCR warm-up 실패: {str(e)}")

# 환경 변수 로드
ENV_PATH = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(ENV_PATH)
SERVICE_KEY = os.getenv("NCC_API_KEY")

# 여러 API 키 로드 (OPENAI_API_KEY, OPENAI_API_KEY2, OPENAI_API_KEY_2 등 모두 지원)
API_KEYS = []
for i in range(1, 10):  # OPENAI_API_KEY부터 OPENAI_API_KEY9까지 확인
    if i == 1:
        key = os.getenv("OPENAI_API_KEY")
        if key and key.strip():
            API_KEYS.append(key.strip())
            key_preview = key[:15] + "..." if len(key) > 15 else key
            print(f"✅ OPENAI_API_KEY 로드됨 ({key_preview})")
    else:
        # 두 가지 형식 모두 지원: OPENAI_API_KEY2 및 OPENAI_API_KEY_2
        key = os.getenv(f"OPENAI_API_KEY{i}") or os.getenv(f"OPENAI_API_KEY_{i}")
        if key and key.strip():
            API_KEYS.append(key.strip())
            key_preview = key[:15] + "..." if len(key) > 15 else key
            print(f"✅ OPENAI_API_KEY{i} (또는 OPENAI_API_KEY_{i}) 로드됨 ({key_preview})")

if not API_KEYS:
    print("❌ 사용 가능한 OPENAI_API_KEY가 없습니다.")
    raise EnvironmentError("❌ OPENAI_API_KEY가 누락되었습니다. .env 파일을 확인하세요.")

OPENAI_KEY = API_KEYS[0]  # 기본 키
current_key_index = 0  # 현재 사용 중인 키 인덱스

# Groq API 키 로드 (무료 fallback용) - 여러 개 지원
GROQ_API_KEYS = []
for i in range(1, 10):  # GROQ_API_KEY부터 GROQ_API_KEY_9까지 확인
    if i == 1:
        key = os.getenv("GROQ_API_KEY")
        if key:
            GROQ_API_KEYS.append(key)
            print(f"✅ GROQ_API_KEY 로드됨")
    else:
        key = os.getenv(f"GROQ_API_KEY_{i}")
        if key:
            GROQ_API_KEYS.append(key)
            print(f"✅ GROQ_API_KEY_{i} 로드됨")

if GROQ_API_KEYS:
    print(f"✅ 총 {len(GROQ_API_KEYS)}개의 Groq API 키 사용 가능 (무료 fallback)")
else:
    print(f"⚠️ GROQ_API_KEY가 없습니다. OpenRouter 크레딧 부족 시 동의보감 기반 응답만 제공됩니다.")

GROQ_API_KEY = GROQ_API_KEYS[0] if GROQ_API_KEYS else None
current_groq_key_index = 0

# 건강보험심사평가원 API 키 로드
HIRA_API_KEY = os.getenv('HIRA_API_KEY')
if HIRA_API_KEY and HIRA_API_KEY != 'YOUR_HIRA_API_KEY_HERE':
    print(f"✅ HIRA_API_KEY 로드됨 (병원 정보 조회 가능)")
else:
    print(f"⚠️ HIRA_API_KEY가 설정되지 않았습니다. 실제 병원 정보 조회가 제한됩니다.")
    print(f"   발급: https://www.data.go.kr/ 에서 '건강보험심사평가원_병원정보서비스' 검색")

CLIENT_ID = os.getenv('CLIENT_ID')
CLIENT_SECRET = os.getenv('CLIENT_SECRET')
from datetime import datetime
from parse_health_check_improved import parse_health_check_data_improved
app = Flask(__name__, static_folder='static', static_url_path='/static')

<<<<<<< HEAD
# Gunicorn이 요청을 받는지 확인하기 위한 WSGI 미들웨어
class RequestLogger:
    """모든 요청을 로깅하는 WSGI 미들웨어"""
    def __init__(self, app):
        self.app = app
    
    def __call__(self, environ, start_response):
        method = environ.get('REQUEST_METHOD', '')
        path = environ.get('PATH_INFO', '')
        content_length = environ.get('CONTENT_LENGTH', '')
        
        if path == '/chat' and method == 'POST':
            print("=" * 80, flush=True)
            print("🚨 [WSGI] /chat POST 요청이 WSGI 레벨에서 수신됨", flush=True)
            print(f"🚨 [WSGI] Content-Length: {content_length}", flush=True)
            print(f"🚨 [WSGI] REQUEST_METHOD: {method}", flush=True)
            print(f"🚨 [WSGI] PATH_INFO: {path}", flush=True)
            print(f"🚨 [WSGI] REMOTE_ADDR: {environ.get('REMOTE_ADDR', '알 수 없음')}", flush=True)
            sys.stdout.flush()
        
        return self.app(environ, start_response)

# WSGI 미들웨어 적용
app.wsgi_app = RequestLogger(app.wsgi_app)

=======
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
# 환경 구분 함수 (localhost vs bioheals.kr)
def is_localhost():
    """현재 요청이 localhost인지 확인"""
    host = request.host if request else None
    origin = request.headers.get('Origin') if request else None
    referer = request.headers.get('Referer') if request else None
    
    if host:
        if 'localhost' in host.lower() or '127.0.0.1' in host.lower() or ':5173' in host:
            return True
    if origin:
        if 'localhost' in origin.lower() or '127.0.0.1' in origin.lower() or ':5173' in origin:
            return True
    if referer:
        if 'localhost' in referer.lower() or '127.0.0.1' in referer.lower() or ':5173' in referer:
            return True
    
    return False

def is_production():
    """현재 요청이 프로덕션 환경(bioheals.kr)인지 확인"""
    host = request.host if request else None
    origin = request.headers.get('Origin') if request else None
    referer = request.headers.get('Referer') if request else None
    
    if host:
        if 'bioheals.kr' in host.lower() or 'bioheals.com' in host.lower():
            return True
    if origin:
        if 'bioheals.kr' in origin.lower() or 'bioheals.com' in origin.lower():
            return True
    if referer:
        if 'bioheals.kr' in referer.lower() or 'bioheals.com' in referer.lower():
            return True
    
    return False

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://bioheals:qkektks94%40g@my8003.gabiadb.com:3306/bioheals'
app.config['SECRET_KEY'] = os.getenv('JWT_SECRET', 'defaultsecret')  # ✅ .env에서 로드 추천
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# 요청 크기 제한 설정 (20개 파일 × 15MB = 최대 300MB + 오버헤드)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB (여러 파일 업로드 대응)
# MySQL 연결 풀 설정 (연결 끊김 방지)
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,  # 연결 사용 전 ping 체크
    'pool_recycle': 3600,   # 1시간마다 연결 재생성
    'pool_size': 10,        # 연결 풀 크기
    'max_overflow': 20      # 최대 추가 연결 수
}

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
CORS(app)

#CODEF API 토큰 관리
def read_token_from_env():
    access_token = os.getenv('ACCESS_TOKEN')
    expires_at = int(os.getenv('EXPIRES_AT') or 0)
    return access_token, expires_at

def write_token_to_env(token, expires_at):
    set_key(ENV_PATH, 'ACCESS_TOKEN', token)
    set_key(ENV_PATH, 'EXPIRES_AT', str(expires_at))

print(f"CLIENT_ID: {CLIENT_ID if CLIENT_ID else '❌ 미설정'}")
print(f"CLIENT_SECRET: {'✅ 설정됨' if CLIENT_SECRET else '❌ 미설정'}")

# CODEF API 자격 증명 확인
if not CLIENT_ID or not CLIENT_SECRET:
    print("⚠️ CODEF API 자격 증명이 설정되지 않았습니다.")
    print("⚠️ .env 파일에 CLIENT_ID와 CLIENT_SECRET을 추가하세요.")
    print("⚠️ CODEF API 기능이 비활성화됩니다.")

def request_new_token():
    print("🔍 request_new_token() called")

    # 자격 증명 확인
    if not CLIENT_ID or not CLIENT_SECRET:
        print("[WARN] CLIENT_ID 또는 CLIENT_SECRET이 없습니다. CODEF API를 사용할 수 없습니다.")
        return None

    url = 'https://oauth.codef.io/oauth/token'
    params = {
        'grant_type': 'client_credentials',
        'scope': 'read'
    }

    auth_str = f"{CLIENT_ID}:{CLIENT_SECRET}"
    auth_base64 = base64.b64encode(auth_str.encode('utf-8')).decode('utf-8')
    print(f"[INFO] 인증 문자열 (Base64): {auth_base64[:20]}...")
    headers = {
        'Authorization': f'Basic {auth_base64}',
        'Content-Type': 'application/x-www-form-urlencoded'
    }

    try:
        response = requests.post(url, data=params, headers=headers, timeout=10)
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data['access_token']
            expires_at = int(time.time()) + 60 * 60 * 24 * 7  # 7일
            write_token_to_env(access_token, expires_at)
            print("[INFO] ✅ CODEF 토큰 발급 성공 및 저장 완료")
            return access_token
        else:
            print(f"[WARN] CODEF 토큰 발급 실패: {response.status_code}")
            # 응답이 HTML인 경우 일부만 출력
            response_text = response.text[:500] if len(response.text) > 500 else response.text
            print(f"[WARN] 응답 내용: {response_text}")
            
            # 클라이언트 ID 오류인 경우 명확한 메시지
            if response.status_code == 500 and "No client found" in response_text:
                print("[WARN] ⚠️ CODEF API 클라이언트 ID가 등록되지 않았거나 잘못되었습니다.")
                print("[WARN] ⚠️ CODEF API 기능은 비활성화되지만, 다른 서비스는 정상 작동합니다.")
            elif response.status_code == 401:
                print("[WARN] ⚠️ CODEF API 인증 실패. CLIENT_ID 또는 CLIENT_SECRET을 확인하세요.")
            
            return None
    except requests.exceptions.Timeout:
        print("[WARN] CODEF 토큰 발급 타임아웃. CODEF API 기능은 사용할 수 없습니다.")
        return None
    except Exception as e:
        print(f"[WARN] CODEF 토큰 발급 예외 발생: {str(e)}")
        print("[WARN] CODEF API 기능은 비활성화되지만, 다른 서비스는 정상 작동합니다.")
        return None

def get_valid_token():
    access_token, expires_at = read_token_from_env()
    if access_token and time.time() < expires_at:
        return access_token
    return request_new_token()

# ========================================
# 동의보감 데이터 로딩 및 검색 시스템
# ========================================
DONGUIBOGAM_DIR = os.path.join(os.path.dirname(__file__), 'Donguibogam')
donguibogam_data = {}

def load_donguibogam_data():
    """동의보감 txt 파일들을 읽어서 메모리에 로딩"""
    global donguibogam_data

    try:
        if not os.path.exists(DONGUIBOGAM_DIR):
            print(f"⚠️ 동의보감 디렉토리를 찾을 수 없습니다: {DONGUIBOGAM_DIR}")
            return

        txt_files = [f for f in os.listdir(DONGUIBOGAM_DIR) if f.endswith('.txt')]

        for filename in txt_files:
            filepath = os.path.join(DONGUIBOGAM_DIR, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # 파일명에서 카테고리 추출
                    category = filename.replace('.txt', '')
                    donguibogam_data[category] = content
                    print(f"✅ 동의보감 로드: {category}")
            except Exception as e:
                print(f"⚠️ 동의보감 파일 로드 실패 ({filename}): {e}")

        print(f"📚 동의보감 데이터 로딩 완료: {len(donguibogam_data)}개 파일")

    except Exception as e:
        print(f"❌ 동의보감 데이터 로딩 오류: {e}")

def search_donguibogam(symptoms, body_area=None, main_symptom=None):
    """
    증상 기반으로 동의보감 데이터 검색

    Args:
        symptoms: 주요 증상 키워드 리스트 또는 문자열
        body_area: 신체 부위
        main_symptom: 주 증상

    Returns:
        관련된 동의보감 내용 리스트
    """
    # 환경변수로 동의보감 기능 완전 비활성화 가능 (메모리 절약)
    if os.getenv('DISABLE_DONGUIBOGAM') == '1':
        return []
    
    # 지연 로딩: 데이터가 없으면 자동으로 로드 (메모리 절약)
    global donguibogam_data
    if not donguibogam_data:
        try:
            print("📚 동의보감 데이터 지연 로딩 시작...")
            load_donguibogam_data()
        except Exception as e:
            print(f"⚠️ 동의보감 데이터 로딩 실패: {str(e)}")
            return []
    
    if not donguibogam_data:
        return []

    # 증상 키워드 정규화
    if isinstance(symptoms, str):
        keywords = [symptoms.lower()]
    else:
        keywords = [s.lower() for s in symptoms if s]

    # body_area와 main_symptom도 키워드에 추가
    if body_area:
        keywords.append(body_area.lower())
    if main_symptom:
        keywords.append(main_symptom.lower())

    # 키워드 매핑 (증상 -> 동의보감 용어)
    keyword_mapping = {
        '두통': ['두통', '머리', '뇌'],
        '발열': ['열병', '열', '발열', '감기'],
        '오한': ['오한', '찬', '감기'],
        '기침': ['기침', '폐', '감기'],
        '소화불량': ['소화', '위장', '비'],
        '복통': ['복통', '배', '위장', '소화'],
        '설사': ['설사', '대변', '소화'],
        '변비': ['변비', '대변', '소화'],
        '피로': ['피로', '기', '허'],
        '불면': ['불면', '정신', '심'],
        '스트레스': ['정신', '간', '울체'],
        '어지럼': ['어지럼', '간', '혈'],
        '통증': ['통증', '요통', '관절'],
        '관절통': ['관절', '통증'],
        '요통': ['요통', '허리', '신'],
        '가슴': ['심', '심혈관', '가슴'],
        '호흡': ['폐', '기침', '호흡'],
        '피부': ['피부', '발진'],
        '눈': ['간', '눈'],
        '귀': ['신', '귀'],
    }

    # 확장된 키워드 생성
    expanded_keywords = set(keywords)
    for keyword in keywords:
        for main_kw, related_kws in keyword_mapping.items():
            if main_kw in keyword:
                expanded_keywords.update(related_kws)

    # 관련 문서 검색
    results = []
    for category, content in donguibogam_data.items():
        content_lower = content.lower()
        score = 0

        # 키워드 매칭 점수 계산
        for keyword in expanded_keywords:
            if keyword in content_lower or keyword in category.lower():
                score += 1

        if score > 0:
            results.append({
                'category': category,
                'content': content,
                'score': score
            })

    # 점수 순으로 정렬
    results.sort(key=lambda x: x['score'], reverse=True)

    return results[:5]  # 상위 5개만 반환

@app.before_request
def initialize_token_once():
    # 모든 요청에 대한 로깅 (디버깅용)
    if request.path == '/chat' and request.method == 'POST':
        print(f"🔍 [before_request] /chat POST 요청 감지", flush=True)
        print(f"🔍 [before_request] Content-Length: {request.headers.get('Content-Length', '없음')}", flush=True)
        print(f"🔍 [before_request] Content-Type: {request.content_type}", flush=True)
        sys.stdout.flush()
    
    if not hasattr(app, "_token_initialized"):
        if CLIENT_ID and CLIENT_SECRET:
            print("[INFO] Running CODEF token initialization before first request...")
            try:
                token = get_valid_token()
                if not token:
                    print("[WARN] CODEF 토큰 초기화 실패. CODEF API 기능은 사용할 수 없지만 다른 서비스는 정상 작동합니다.")
            except Exception as e:
                print(f"[WARN] CODEF 토큰 초기화 중 오류 발생: {str(e)}")
                print("[WARN] CODEF API 기능은 비활성화되지만, 다른 서비스는 정상 작동합니다.")
        else:
            print("[INFO] CODEF API 자격 증명이 없어 토큰 초기화를 건너뜁니다.")

        # 메모리 절약: 동의보감 데이터는 지연 로딩 (필요할 때만 로드)
        # 서버 시작 시 메모리 사용량을 최소화하기 위해 초기 로딩 제거
        print("ℹ️ 동의보감 데이터는 필요 시 자동으로 로드됩니다 (지연 로딩).")

        # 메모리 절약: PaddleOCR 워밍업 기본 비활성화
        # 환경변수 ENABLE_PADDLEOCR_WARMUP=1로만 활성화 가능
        if OCR_AVAILABLE and os.getenv('ENABLE_PADDLEOCR_WARMUP'):
            try:
                def delayed_warm_up():
                    import time
                    # 서버 시작 후 60초 대기 (다른 초기화 작업 완료 후)
                    time.sleep(60)
                    warm_up_paddleocr()
                # 별도의 스레드에서 지연 워밍업 실행 (요청 지연 최소화)
                Thread(target=delayed_warm_up, daemon=True).start()
                print("ℹ️ PaddleOCR warm-up이 60초 후 백그라운드에서 실행됩니다.")
            except Exception as e:
                print(f"⚠️ PaddleOCR 워밍업 스레드 시작 실패: {str(e)}")
        else:
            print("ℹ️ PaddleOCR warm-up이 비활성화되었습니다 (메모리 절약). 필요 시 자동으로 로드됩니다.")

        app._token_initialized = True

# 요청 크기 제한 오류 처리
from werkzeug.exceptions import RequestEntityTooLarge

@app.errorhandler(RequestEntityTooLarge)
def handle_request_entity_too_large(e):
    """요청 크기가 너무 클 때 사용자 친화적인 오류 메시지 반환"""
    print(f"⚠️ 요청 크기 제한 초과: {request.content_length if request.content_length else '알 수 없음'} bytes")
    print(f"⚠️ 최대 허용 크기: {app.config.get('MAX_CONTENT_LENGTH', '알 수 없음')} bytes")
    sys.stdout.flush()
    return jsonify({
        'error': '요청 크기가 너무 큽니다. 파일 크기를 줄이거나 파일 수를 줄여서 다시 시도해주세요.',
        'max_size_mb': app.config.get('MAX_CONTENT_LENGTH', 500 * 1024 * 1024) // (1024 * 1024)
    }), 413

# log_request_info는 initialize_token_once에 통합됨

@app.route('/use-token')
def use_token():
    token = get_valid_token()
    if token:
        return jsonify({
            'access_token': token,
            'expires_at': os.getenv('EXPIRES_AT')
        })
    else:
        return jsonify({'error': 'Failed to obtain token'}), 500

def call_nhis_health_check_api(access_token):
    url = 'https://development.codef.io/v1/kr/public/pp/nhis-health-check'  # 또는 운영 환경 URL
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

    body = {
        "organization": "0002",  # 국민건강보험공단 기관코드
        "certType": "1",
        "loginType": "0",  # 공공기관: 1 = 공인인증서 로그인
        "certFile": "주민등록번호 또는 아이디",
        "password": "비밀번호",
        "birthDate": "YYYYMMDD",  # 생년월일
        "userName": "홍길동",
        "gender": "1",  # 1: 남, 2: 여
        "telecom": "S",  # SKT: S, KT: K, LG: L
        "phoneNo": "01012345678"
    }

    response = requests.post(url, headers=headers, json=body)
    if response.status_code == 200:
        data = response.json()
        print("[✅] 건강검진 정보 응답:", json.dumps(data, indent=2, ensure_ascii=False))
        return data
    else:
        print(f"[❌] API 호출 실패: {response.status_code} - {response.text}")
        return None
    
# GPT API 설정
print(f"🔍 API 키 확인 중...")
print(f"OPENAI_KEY 존재: {'✅' if OPENAI_KEY else '❌'}")
print(f"SERVICE_KEY 존재: {'✅' if SERVICE_KEY else '❌'}")

if not OPENAI_KEY:
    print("❌ OPENAI_KEY가 설정되지 않았습니다.")
    raise EnvironmentError("❌ OPENAI_KEY가 누락되었습니다. .env 파일을 확인하세요.")

if not SERVICE_KEY:
    print("⚠️ SERVICE_KEY가 설정되지 않았습니다. NCC API가 작동하지 않을 수 있습니다.")

# OpenAI 클라이언트 설정
def create_openai_client(api_key=None):
    """OpenAI 클라이언트를 생성하는 함수 (OpenRouter 사용)"""
    if api_key is None:
        api_key = API_KEYS[current_key_index]

    # API 키 유효성 검증
    if not api_key or not api_key.strip():
        raise ValueError("API 키가 비어있습니다.")
    
    # OpenRouter API 키 형식 확인 (선택적, 경고만 출력)
    if not api_key.startswith(("sk-or-", "sk-")):
        print(f"⚠️ 경고: API 키 형식이 예상과 다릅니다. OpenRouter는 'sk-or-v1-...' 형식을 사용합니다.")

    try:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key.strip()
        )
        return client
    except Exception as e:
        print(f"❌ 클라이언트 초기화 실패: {e}")
        # Fallback: 기본 OpenAI 클라이언트 시도
        return OpenAI(api_key=api_key.strip())

def get_next_api_key():
    """다음 API 키로 전환"""
    global current_key_index
    current_key_index = (current_key_index + 1) % len(API_KEYS)
    return API_KEYS[current_key_index]

def call_openai_with_fallback(model, messages, temperature=0.7, max_tokens=1000):
    """
    API 키 자동 로테이션 기능이 있는 OpenAI API 호출 함수
    402 에러 발생 시 자동으로 다음 키로 전환
    """
    global current_key_index

    attempts = 0
    max_attempts = len(API_KEYS)

    while attempts < max_attempts:
        try:
            current_api_key = API_KEYS[current_key_index]
            client = create_openai_client(current_api_key)

            print(f"🔄 API Key {current_key_index + 1}/{len(API_KEYS)} 사용 중... (모델: {model})")

            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            print(f"✅ API 호출 성공 (Key {current_key_index + 1})")
            return response

        except Exception as e:
            error_str = str(e)
            print(f"⚠️ API Key {current_key_index + 1} 오류: {error_str}")

            # 401 에러 또는 인증 실패인 경우 (유효하지 않은 API 키)
            if "401" in error_str or "auth" in error_str.lower() or "cookie" in error_str.lower() or "unauthorized" in error_str.lower():
                print(f"🔑 API 키 인증 실패 (Key {current_key_index + 1}) - 다음 API 키로 전환...")
                # API 키 형식 확인
                current_key_preview = API_KEYS[current_key_index][:10] + "..." if len(API_KEYS[current_key_index]) > 10 else API_KEYS[current_key_index]
                print(f"   사용된 키: {current_key_preview}")
                get_next_api_key()
                attempts += 1
                continue
            # 402 에러 또는 크레딧 부족 에러인 경우
            elif "402" in error_str or "credits" in error_str.lower() or "afford" in error_str.lower():
                print(f"💳 크레딧 부족 - 다음 API 키로 전환...")
                get_next_api_key()
                attempts += 1
                continue
            # 모델 오류인 경우 (모델이 없거나 접근 불가)
            elif "model" in error_str.lower():
                print(f"🔄 모델 '{model}' 사용 불가 - 대체 모델로 시도...")
                # 모델 변경 후 재시도
                raise Exception(f"MODEL_ERROR: {error_str}")
            else:
                # 다른 오류는 즉시 발생
                raise e

    # 모든 OpenRouter 키가 실패한 경우, Groq로 fallback 시도 (여러 키 로테이션)
    print(f"⚠️ 모든 OpenRouter API 키 ({len(API_KEYS)}개) 실패 - Groq로 fallback 시도...")
    if GROQ_API_KEYS:
        global current_groq_key_index
        groq_attempts = 0
        max_groq_attempts = len(GROQ_API_KEYS)

        while groq_attempts < max_groq_attempts:
            try:
                current_groq_key = GROQ_API_KEYS[current_groq_key_index]
                print(f"🔄 Groq API Key {current_groq_key_index + 1}/{len(GROQ_API_KEYS)} 사용 시도...")

                groq_client = OpenAI(
                    api_key=current_groq_key,
                    base_url="https://api.groq.com/openai/v1"
                )

                # Groq에서 사용 가능한 모델로 매핑
                groq_model = "llama-3.3-70b-versatile"  # Groq의 빠르고 무료인 모델

                response = groq_client.chat.completions.create(
                    model=groq_model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens
                )

                print(f"✅ Groq API 호출 성공 (Key {current_groq_key_index + 1}, 모델: {groq_model})")
                return response

            except Exception as groq_error:
                error_str = str(groq_error)
                print(f"⚠️ Groq API Key {current_groq_key_index + 1} 오류: {error_str}")

                # Rate limit 또는 크레딧 부족이면 다음 키로 전환
                if "rate" in error_str.lower() or "limit" in error_str.lower() or "quota" in error_str.lower():
                    print(f"💳 Groq API 할당량 초과 - 다음 키로 전환...")
                    current_groq_key_index = (current_groq_key_index + 1) % len(GROQ_API_KEYS)
                    groq_attempts += 1
                    continue
                else:
                    # 다른 오류는 즉시 발생
                    print(f"❌ Groq API 오류 (복구 불가): {error_str}")
                    break

        # 모든 Groq 키도 실패한 경우
        raise Exception(f"모든 API 키 (OpenRouter {len(API_KEYS)}개 + Groq {len(GROQ_API_KEYS)}개)에서 오류가 발생했습니다. API 키가 유효한지 확인하세요.")

    # Groq도 없으면 오류 발생
    error_msg = f"모든 OpenRouter API 키 ({len(API_KEYS)}개)에서 인증 실패 또는 크레딧 부족 오류가 발생했습니다.\n"
    error_msg += "해결 방법:\n"
    error_msg += "1. .env 파일의 OPENAI_API_KEY가 유효한 OpenRouter API 키인지 확인 (형식: sk-or-v1-...)\n"
    error_msg += "2. OpenRouter 계정에 크레딧이 충분한지 확인 (https://openrouter.ai/settings/credits)\n"
    error_msg += "3. .env 파일에 GROQ_API_KEY를 추가하여 무료 fallback 사용"
    raise Exception(error_msg)

try:
    client = create_openai_client()
    print(f"✅ 초기 OpenAI 클라이언트 생성 완료 (총 {len(API_KEYS)}개 키 사용 가능)")
except Exception as e:
    print(f"❌ OpenAI 클라이언트 초기화 실패: {e}")
    client = OpenAI(api_key=API_KEYS[0])

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 건강보험심사평가원 Open API 연동 함수
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def get_excellent_hospitals(limit=50):
    """
    건강보험심사평가원 우수기관병원평가정보 API를 통해 우수 등급 병원 조회

    Args:
        limit: 반환할 병원 수 (기본 50개, TOP 10 추천을 위해 충분한 수 조회)

    Returns:
        dict: 암호화된 요양기호를 키로 하는 우수기관 정보 딕셔너리
              {"암호화요양기호": {"name": "병원명", "grade": "등급", "item": "평가항목명"}}
    """
    if not HIRA_API_KEY or HIRA_API_KEY == 'YOUR_HIRA_API_KEY_HERE':
        print("⚠️ HIRA_API_KEY가 설정되지 않아 우수기관 정보를 조회할 수 없습니다.")
        return {}

    try:
        # 건강보험심사평가원 우수기관병원평가정보서비스 API
        base_url = "http://apis.data.go.kr/B551182/hospEvalInfoService/getHospEvalExcellentInfo"

        params = {
            'serviceKey': HIRA_API_KEY,
            'pageNo': '1',
            'numOfRows': str(limit),
            '_type': 'json'
        }

        print(f"🌟 우수기관병원평가정보 API 호출 중...")

        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        excellent_hospitals = {}
        if 'response' in data and 'body' in data['response']:
            items = data['response']['body'].get('items', {}).get('item', [])

            # items가 딕셔너리인 경우 (단일 결과)
            if isinstance(items, dict):
                items = [items]

            for item in items:
                encrypted_ykiho = item.get('ykiho', '')  # 암호화된 요양기호
                if encrypted_ykiho:
                    excellent_hospitals[encrypted_ykiho] = {
                        'name': item.get('yadmNm', '정보 없음'),
                        'grade': item.get('gradeNm', ''),  # 우수기관 등급명
                        'item': item.get('evItNm', ''),  # 평가항목명
                        'excellent_grade': item.get('exclGrade', '')  # 우수기관 등급
                    }

            print(f"   ✅ {len(excellent_hospitals)}개 우수기관 정보 조회 완료")

        return excellent_hospitals

    except Exception as e:
        print(f"❌ 우수기관병원평가정보 API 오류: {str(e)}")
        return {}


def search_hospitals_by_disease(disease_name, region=None, limit=10):
    """
    건강보험심사평가원 Open API를 통해 특정 질병 치료 가능한 우수 병원 TOP 10 검색

    Args:
        disease_name: 질병명 (예: "위염", "당뇨병" 등)
        region: 지역명 (예: "서울", "부산" 등) - 선택사항
        limit: 반환할 병원 수 (기본 10개 - TOP 10)

    Returns:
        list: 병원 정보 리스트 (우수기관 우선 정렬)
              [{"name": "병원명", "address": "주소", "phone": "전화번호",
                "specialty": "진료과목", "is_excellent": True/False,
                "excellent_grade": "등급명"}]
    """
    if not HIRA_API_KEY or HIRA_API_KEY == 'YOUR_HIRA_API_KEY_HERE':
        print("⚠️ HIRA_API_KEY가 설정되지 않아 병원 정보를 조회할 수 없습니다.")
        return []

    try:
        # 1단계: 우수기관 목록 조회
        excellent_hospitals_dict = get_excellent_hospitals(limit=100)

        # 2단계: 병원정보서비스 API로 일반 병원 목록 조회
        base_url = "http://apis.data.go.kr/B551182/hospInfoServicev2/getHospBasisList"

        params = {
            'serviceKey': HIRA_API_KEY,
            'pageNo': '1',
            'numOfRows': str(limit * 3),  # 우수기관 필터링을 위해 더 많이 조회
            'yadmNm': '',  # 병원명 (빈 문자열로 전체 검색)
            'sidoCd': '',  # 시도코드
            'sgguCd': '',  # 시군구코드
            'emdongNm': '',  # 읍면동명
            'ykiho': '',  # 요양기관번호
            '_type': 'json'
        }

        # 지역이 지정된 경우 시도코드 매핑
        sido_codes = {
            '서울': '110000', '부산': '260000', '대구': '270000', '인천': '280000',
            '광주': '290000', '대전': '300000', '울산': '310000', '세종': '360000',
            '경기': '410000', '강원': '420000', '충북': '430000', '충남': '440000',
            '전북': '450000', '전남': '460000', '경북': '470000', '경남': '480000',
            '제주': '500000'
        }

        if region and region in sido_codes:
            params['sidoCd'] = sido_codes[region]

        print(f"🏥 건강보험심사평가원 API 호출: 질병={disease_name}, 지역={region}")

        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        excellent_list = []  # 우수기관 리스트
        normal_list = []     # 일반 병원 리스트

        if 'response' in data and 'body' in data['response']:
            items = data['response']['body'].get('items', {}).get('item', [])

            # items가 딕셔너리인 경우 (단일 결과)
            if isinstance(items, dict):
                items = [items]

            for item in items:
                encrypted_ykiho = item.get('ykiho', '')

                hospital_info = {
                    'name': item.get('yadmNm', '정보 없음'),
                    'address': item.get('addr', '주소 정보 없음'),
                    'phone': item.get('telno', '전화번호 없음'),
                    'specialty': item.get('clCdNm', '진료과목 정보 없음'),
                    'is_excellent': False,
                    'excellent_grade': ''
                }

                # 우수기관 여부 확인
                if encrypted_ykiho in excellent_hospitals_dict:
                    hospital_info['is_excellent'] = True
                    hospital_info['excellent_grade'] = excellent_hospitals_dict[encrypted_ykiho].get('grade', '우수')
                    excellent_list.append(hospital_info)
                    print(f"   ⭐ 우수기관 발견: {hospital_info['name']} ({hospital_info['excellent_grade']})")
                else:
                    normal_list.append(hospital_info)

        # 우수기관을 상단에, 일반 병원을 하단에 배치하여 TOP 10 반환
        hospitals = excellent_list + normal_list
        top_10 = hospitals[:limit]

        print(f"   ✅ TOP {len(top_10)}개 병원 추천 완료 (우수기관: {len(excellent_list)}개, 일반: {len(top_10) - len(excellent_list)}개)")

        return top_10

    except Exception as e:
        print(f"❌ 건강보험심사평가원 API 오류: {str(e)}")
        return []


def get_medical_imaging_info(image_type, body_part=None):
    """
    건강보험심사평가원 의료영상진료정보조회서비스 API를 통해 의료영상 관련 진료 정보 조회

    Args:
        image_type: 영상 종류 (예: "X-ray", "CT", "MRI", "초음파" 등)
        body_part: 신체 부위 (예: "흉부", "복부", "두부" 등) - 선택사항

    Returns:
        dict: 의료영상 진료 정보
              {"procedures": [수가 정보 리스트],
               "avg_cost": 평균 비용,
               "description": 검사 설명}
    """
    if not HIRA_API_KEY or HIRA_API_KEY == 'YOUR_HIRA_API_KEY_HERE':
        print("⚠️ HIRA_API_KEY가 설정되지 않아 의료영상 진료 정보를 조회할 수 없습니다.")
        return None

    try:
        # 영상 종류를 한글 검사명으로 매핑
        imaging_keywords = {
            'X-ray': '방사선',
            'X-Ray': '방사선',
            'x-ray': '방사선',
            'CT': '전산화단층',
            'ct': '전산화단층',
            'MRI': '자기공명',
            'mri': '자기공명',
            '초음파': '초음파',
            'ultrasound': '초음파',
            'Ultrasound': '초음파',
            'PET': '양전자',
            'pet': '양전자'
        }

        # 신체 부위 키워드
        body_part_keywords = {
            '흉부': '흉부',
            'chest': '흉부',
            '복부': '복부',
            'abdomen': '복부',
            '두부': '두부',
            'head': '두부',
            '뇌': '뇌',
            'brain': '뇌',
            '척추': '척추',
            'spine': '척추',
            '골반': '골반',
            'pelvis': '골반'
        }

        # 검색 키워드 구성
        search_keyword = imaging_keywords.get(image_type, image_type)
        if body_part:
            body_keyword = body_part_keywords.get(body_part, body_part)
            search_keyword = f"{body_keyword} {search_keyword}"

        print(f"🔍 의료영상 진료정보 조회 시작: {search_keyword}")

        # 건강보험심사평가원 행위정보조회서비스 API
        base_url = "http://apis.data.go.kr/B551182/MdlRtrvInfoService/getMdlRtrvInfoList"

        params = {
            'serviceKey': HIRA_API_KEY,
            'pageNo': '1',
            'numOfRows': '20',
            'mdlNm': search_keyword,  # 의료행위명
            '_type': 'json'
        }

        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        procedures = []
        total_cost = 0
        count = 0

        if 'response' in data and 'body' in data['response']:
            items = data['response']['body'].get('items', {}).get('item', [])

            # items가 딕셔너리인 경우 (단일 결과)
            if isinstance(items, dict):
                items = [items]

            for item in items:
                procedure_info = {
                    'code': item.get('mdlCd', ''),  # 의료행위코드
                    'name': item.get('mdlNm', ''),  # 의료행위명
                    'relative_value': item.get('rvltVl', '0'),  # 상대가치점수
                    'cost': item.get('medcCst', '0'),  # 의료비용
                    'type': item.get('mdlKndCd', ''),  # 의료행위종류코드
                }

                # 비용 계산
                try:
                    cost_value = float(procedure_info['cost'].replace(',', ''))
                    total_cost += cost_value
                    count += 1
                except:
                    pass

                procedures.append(procedure_info)

            avg_cost = int(total_cost / count) if count > 0 else 0

            imaging_info = {
                'procedures': procedures[:10],  # 상위 10개만
                'avg_cost': avg_cost,
                'description': f"{search_keyword} 검사는 {len(procedures)}개의 관련 행위가 있으며, 평균 비용은 약 {avg_cost:,}원입니다.",
                'total_procedures': len(procedures)
            }

            print(f"✅ 의료영상 진료정보 {len(procedures)}개 조회 완료 (평균 비용: {avg_cost:,}원)")
            return imaging_info

        return None

    except Exception as e:
        print(f"❌ 의료영상 진료정보 조회 오류: {str(e)}")
        return None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 국립암센터 간암 라이브러리 API 연동 함수
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def get_liver_disease_treatments():
    """
    국립암센터_간암_라이브러리_간질환_치료_성분별 API 호출
    간질환 치료 약물 성분 정보 조회

    Returns:
        list: 간질환 치료 성분 리스트
              [{"drug_name": "약물명", "ingredient": "성분", "effect": "효과", "side_effects": "부작용"}]
    """
    if not SERVICE_KEY:
        print("⚠️ NCC_API_KEY가 설정되지 않아 간질환 치료 정보를 조회할 수 없습니다.")
        return []

    try:
        base_url = "http://apis.data.go.kr/B551182/liverCancerLibInfoService/getLiverDieaseTrtmList"

        params = {
            'serviceKey': SERVICE_KEY,
            'pageNo': '1',
            'numOfRows': '20',
            '_type': 'json'
        }

        print(f"🏥 국립암센터 간질환 치료 API 호출 중...")

        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        treatments = []
        if 'response' in data and 'body' in data['response']:
            items = data['response']['body'].get('items', {}).get('item', [])

            if isinstance(items, dict):
                items = [items]

            for item in items:
                treatment_info = {
                    'drug_name': item.get('drugNm', '정보 없음'),
                    'ingredient': item.get('ingrd', '성분 정보 없음'),
                    'effect': item.get('efcy', '효과 정보 없음'),
                    'side_effects': item.get('sideEffect', '부작용 정보 없음'),
                    'usage': item.get('usg', '사용법 정보 없음')
                }
                treatments.append(treatment_info)

            print(f"   ✅ {len(treatments)}개 간질환 치료 정보 조회 완료")

        return treatments

    except Exception as e:
        print(f"❌ 국립암센터 간질환 치료 API 오류: {str(e)}")
        return []


def get_liver_procedures():
    """
    국립암센터_간암_라이브러리_시술검사_종류별 API 호출
    간암 관련 시술 및 검사 정보 조회

    Returns:
        list: 시술/검사 정보 리스트
              [{"name": "시술명", "category": "분류", "description": "설명", "purpose": "목적"}]
    """
    if not SERVICE_KEY:
        print("⚠️ NCC_API_KEY가 설정되지 않아 시술/검사 정보를 조회할 수 없습니다.")
        return []

    try:
        base_url = "http://apis.data.go.kr/B551182/liverCancerLibInfoService/getPrcureExamList"

        params = {
            'serviceKey': SERVICE_KEY,
            'pageNo': '1',
            'numOfRows': '20',
            '_type': 'json'
        }

        print(f"🔬 국립암센터 시술/검사 API 호출 중...")

        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        procedures = []
        if 'response' in data and 'body' in data['response']:
            items = data['response']['body'].get('items', {}).get('item', [])

            if isinstance(items, dict):
                items = [items]

            for item in items:
                procedure_info = {
                    'name': item.get('prcureExamNm', '정보 없음'),
                    'category': item.get('prcureExamClNm', '분류 정보 없음'),
                    'description': item.get('prcureExamCn', '설명 정보 없음'),
                    'purpose': item.get('prcureExamPurps', '목적 정보 없음')
                }
                procedures.append(procedure_info)

            print(f"   ✅ {len(procedures)}개 시술/검사 정보 조회 완료")

        return procedures

    except Exception as e:
        print(f"❌ 국립암센터 시술/검사 API 오류: {str(e)}")
        return []


def get_liver_cancer_drugs():
    """
    국립암센터_간암_라이브러리_간암_치료_항암제_메타정보 API 호출
    간암 치료 항암제 정보 조회

    Returns:
        list: 항암제 정보 리스트
              [{"drug_name": "약물명", "type": "분류", "effect": "효과", "dosage": "용량", "caution": "주의사항"}]
    """
    if not SERVICE_KEY:
        print("⚠️ NCC_API_KEY가 설정되지 않아 항암제 정보를 조회할 수 없습니다.")
        return []

    try:
        base_url = "http://apis.data.go.kr/B551182/liverCancerLibInfoService/getLiverCancerTrtmList"

        params = {
            'serviceKey': SERVICE_KEY,
            'pageNo': '1',
            'numOfRows': '20',
            '_type': 'json'
        }

        print(f"💊 국립암센터 항암제 API 호출 중...")

        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        drugs = []
        if 'response' in data and 'body' in data['response']:
            items = data['response']['body'].get('items', {}).get('item', [])

            if isinstance(items, dict):
                items = [items]

            for item in items:
                drug_info = {
                    'drug_name': item.get('drugNm', '정보 없음'),
                    'type': item.get('drugClNm', '분류 정보 없음'),
                    'effect': item.get('efcy', '효과 정보 없음'),
                    'dosage': item.get('dosage', '용량 정보 없음'),
                    'caution': item.get('atpn', '주의사항 정보 없음'),
                    'side_effects': item.get('sideEffect', '부작용 정보 없음')
                }
                drugs.append(drug_info)

            print(f"   ✅ {len(drugs)}개 항암제 정보 조회 완료")

        return drugs

    except Exception as e:
        print(f"❌ 국립암센터 항암제 API 오류: {str(e)}")
        return []


def get_comprehensive_liver_treatment_info():
    """
    간 관련 질병에 대한 종합 치료 정보 조회
    3가지 국립암센터 API를 모두 호출하여 통합 정보 제공

    Returns:
        dict: {
            "disease_treatments": [...],  # 간질환 치료 약물
            "procedures": [...],           # 시술/검사
            "cancer_drugs": [...]          # 항암제
        }
    """
    print("🏥 국립암센터 간 관련 종합 치료 정보 조회 시작...")

    liver_info = {
        "disease_treatments": get_liver_disease_treatments(),
        "procedures": get_liver_procedures(),
        "cancer_drugs": get_liver_cancer_drugs()
    }

    total_items = (
        len(liver_info['disease_treatments']) +
        len(liver_info['procedures']) +
        len(liver_info['cancer_drugs'])
    )

    print(f"✅ 총 {total_items}개 간 관련 치료 정보 조회 완료")
    print(f"   - 간질환 치료: {len(liver_info['disease_treatments'])}개")
    print(f"   - 시술/검사: {len(liver_info['procedures'])}개")
    print(f"   - 항암제: {len(liver_info['cancer_drugs'])}개")

    return liver_info

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.BigInteger, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    user_type = db.Column(db.String(20), nullable=False, default='general')  # general or staff
    role_code = db.Column(db.Integer, default=0)
    created_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    birthdate = db.Column(db.String(10))  # YYYY-MM-DD
    phone = db.Column(db.String(20))
    address = db.Column(db.String(255))
    address_detail = db.Column(db.String(255))  # 상세주소
    gender = db.Column(db.String(10))

    # 의사/병원 내부직원 추가 정보
    hospital_name = db.Column(db.String(100))  # 병원 이름
    department = db.Column(db.String(100))     # 부서 (기존 호환성 유지)
    department_id = db.Column(db.BigInteger, db.ForeignKey('departments.id'), nullable=True)  # 진료과 ID (새 모델 연결)
    specialty = db.Column(db.String(100))      # 전문분야

# 건강검진 데이터 모델
class HealthCheckData(db.Model):
    __tablename__ = 'health_check_data'

    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    user_id = db.Column(db.BigInteger, nullable=False)
    consultation_id = db.Column(db.BigInteger, nullable=True)  # 문진과 연결 (선택)

    # 기본 정보
    exam_date = db.Column(db.Date, nullable=True)  # 검진일
    institution_name = db.Column(db.String(100))  # 검진기관명
    exam_type = db.Column(db.String(50))  # 검진 종류 (일반검진, 대장암검진 등)

    # 체격검사
    height = db.Column(db.Float)  # 키 (cm)
    weight = db.Column(db.Float)  # 몸무게 (kg)
    bmi = db.Column(db.Float)  # 체질량지수
    waist_circumference = db.Column(db.Float)  # 허리둘레 (cm)

    # 시력/청력
    vision_left = db.Column(db.String(10))  # 좌안 시력
    vision_right = db.Column(db.String(10))  # 우안 시력
    hearing_left = db.Column(db.String(20))  # 좌측 청력
    hearing_right = db.Column(db.String(20))  # 우측 청력

    # 혈압
    blood_pressure_systolic = db.Column(db.Integer)  # 수축기 혈압
    blood_pressure_diastolic = db.Column(db.Integer)  # 이완기 혈압
    blood_pressure_status = db.Column(db.String(20))  # 정상/주의/고혈압

    # 빈혈
    hemoglobin = db.Column(db.Float)  # 혈색소 (g/dL)
    hemoglobin_status = db.Column(db.String(20))  # 정상/빈혈 의심

    # 당뇨병
    blood_sugar = db.Column(db.Integer)  # 공복혈당 (mg/dL)
    blood_sugar_status = db.Column(db.String(20))  # 정상/주의/당뇨 의심

    # 이상지질혈증
    total_cholesterol = db.Column(db.Integer)  # 총 콜레스테롤 (mg/dL)
    hdl_cholesterol = db.Column(db.Integer)  # 고밀도 콜레스테롤 (mg/dL)
    ldl_cholesterol = db.Column(db.Integer)  # 저밀도 콜레스테롤 (mg/dL)
    triglycerides = db.Column(db.Integer)  # 중성지방 (mg/dL)
    cholesterol_status = db.Column(db.String(20))  # 정상/주의/위험

    # 신장질환
    creatinine = db.Column(db.Float)  # 혈청 크레아티닌 (mg/dL)
    egfr = db.Column(db.Float)  # 신사구체여과율 (mL/min/1.73m²)
    kidney_status = db.Column(db.String(50))  # 신장기능 이상 의심

    # 간장질환
    ast = db.Column(db.Integer)  # AST (IU/L)
    alt = db.Column(db.Integer)  # ALT (IU/L)
    gamma_gtp = db.Column(db.Integer)  # γGTP (IU/L)
    liver_status = db.Column(db.String(50))  # 간기능 이상 의심

    # 요검사
    urinalysis = db.Column(db.String(50))  # 요검사 결과
    urine_protein = db.Column(db.String(20))  # 요단백

    # 흉부질환
    chest_disease = db.Column(db.String(50))  # 흉부질환 결과

    # 구강검진
    oral_exam = db.Column(db.String(50))  # 구강검진 결과

    # 대장암 검진
    fecal_occult_blood = db.Column(db.String(20))  # 분변잠혈검사 (음성/양성)
    colon_exam_value = db.Column(db.String(50))  # 검사 수치 (예: 2.80 ng/ml)

    # 위암 검진
    stomach_exam = db.Column(db.String(50))  # 위내시경 결과

    # 간암 검진
    liver_exam = db.Column(db.String(50))  # 간 초음파 결과
    afp = db.Column(db.Float)  # 알파태아단백 (ng/ml)

    # 종합 소견
    overall_result = db.Column(db.Text)  # 종합 판정
    doctor_recommendation = db.Column(db.Text)  # 의사 권고사항
    ai_analysis = db.Column(db.Text)  # AI 분석 결과

    # OCR 원본 텍스트 (디버깅용)
    ocr_raw_text = db.Column(db.Text)

    created_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))

    # 인덱스
    __table_args__ = (
        db.Index('idx_user_health_check', 'user_id', 'exam_date'),
    )

# AI 문진 데이터 모델
class MedicalConsultation(db.Model):
    __tablename__ = 'medical_consultations'

    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)  # users 테이블과 연결
    age = db.Column(db.Integer)

    # 기본 증상 정보
    main_symptom = db.Column(db.Text)
    body_area = db.Column(db.String(50))
    body_part = db.Column(db.String(50))
    started_when = db.Column(db.Text)
    progression = db.Column(db.Text)
    additional_symptoms = db.Column(db.Text)
    history = db.Column(db.Text)
    exposure = db.Column(db.Text)
    etc = db.Column(db.Text)

    # Harrison 기반 추가 필드 - 증상 기술
    onset_type = db.Column(db.String(20))  # 갑자기/서서히
    aggravating_factors = db.Column(db.Text)  # 악화 요인
    relieving_factors = db.Column(db.Text)  # 완화 요인
    pain_intensity = db.Column(db.String(10))  # 통증 강도 (1-10)
    pain_nature = db.Column(db.Text)  # 통증 성질

    # Harrison 기반 - 과거력
    chronic_diseases = db.Column(db.Text)  # JSON 배열로 저장
    heart_disease = db.Column(db.Boolean, default=False)
    respiratory_disease = db.Column(db.Boolean, default=False)
    cancer_history = db.Column(db.Text)
    surgery_history = db.Column(db.Text)

    # Harrison 기반 - 약물/알레르기
    current_medications = db.Column(db.Text)
    anticoagulant = db.Column(db.Boolean, default=False)
    steroid = db.Column(db.Boolean, default=False)
    allergies = db.Column(db.Text)

    # Harrison 기반 - 생활습관
    smoking = db.Column(db.String(20))  # 비흡연/과거흡연/현재흡연
    smoking_amount = db.Column(db.String(20))
    alcohol = db.Column(db.String(20))
    alcohol_amount = db.Column(db.String(20))
    sleep_hours = db.Column(db.String(20))
    stress_level = db.Column(db.String(20))  # 낮음/보통/높음

    # Harrison 기반 - 위험요소
    family_history = db.Column(db.Text)
    recent_travel = db.Column(db.Text)
    trauma = db.Column(db.Text)

    # AI 응답 결과 저장 (선택사항)
    ai_response = db.Column(db.Text)
    cancer_type = db.Column(db.String(50))
    
    # 입력 해시 (문진 내용 + 파일 정보의 해시)
    input_hash = db.Column(db.String(64), index=True)
    
    # 분석 결과 JSON (treatment_list, hospital_list 등 전체 결과 저장)
    analysis_result_json = db.Column(db.Text)  # JSON 형식으로 전체 분석 결과 저장

    created_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    # 인덱스: user_id와 created_at으로 검색 최적화
    __table_args__ = (
        db.Index('idx_user_consultations', 'user_id', 'created_at'),
    )

# 결제 내역 모델
class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.BigInteger, primary_key=True)
    user_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)
    payment_type = db.Column(db.String(20), nullable=False)  # 'single', 'monthly', or 'yearly'
    payment_method = db.Column(db.String(20), nullable=False)  # 'card', 'auto', 'mobile'
    amount = db.Column(db.Integer, nullable=False)  # 결제 금액 (원)
    pg_provider = db.Column(db.String(50))  # 'inicis', 'nicepay', 'toss'
    pg_tid = db.Column(db.String(100))  # PG사 거래번호
    pg_oid = db.Column(db.String(100))  # 주문번호
    status = db.Column(db.String(20), default='pending')  # 'pending', 'completed', 'failed', 'cancelled'
    payment_data = db.Column(db.Text)  # 결제 상세 정보 (JSON)
    created_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    
    # 인덱스
    __table_args__ = (
        db.Index('idx_user_payments', 'user_id', 'created_at'),
        db.Index('idx_pg_tid', 'pg_tid'),
    )

# 진료과 모델
class Department(db.Model):
    __tablename__ = 'departments'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, unique=True)  # 진료과명 (내과, 외과 등)
    description = db.Column(db.Text)  # 진료과 설명
    created_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    
    # 관계
    doctors = db.relationship('User', backref='doctor_department', lazy=True, foreign_keys='User.department_id')

# 예약 모델
class Appointment(db.Model):
    __tablename__ = 'appointments'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)  # 환자
    doctor_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=True)  # 담당의사 (의사 user_id)
    department_id = db.Column(db.BigInteger, db.ForeignKey('departments.id'), nullable=True)  # 진료과
    
    appointment_date = db.Column(db.DateTime, nullable=False)  # 예약 일시
    appointment_time = db.Column(db.Time, nullable=False)  # 예약 시간
    status = db.Column(db.String(20), default='scheduled')  # 'scheduled', 'confirmed', 'completed', 'cancelled', 'no_show'
    reason = db.Column(db.Text)  # 내원 사유/증상
    notes = db.Column(db.Text)  # 비고
    reception_type = db.Column(db.String(20), default='desk')  # 'desk', 'tablet', 'phone', 'online'
    
    created_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    
    # 관계
    patient = db.relationship('User', foreign_keys=[patient_id], backref='patient_appointments')
    doctor = db.relationship('User', foreign_keys=[doctor_id], backref='doctor_appointments')
    department = db.relationship('Department', backref='appointments')
    
    # 인덱스
    __table_args__ = (
        db.Index('idx_appointment_date', 'appointment_date'),
        db.Index('idx_patient_appointments', 'patient_id', 'appointment_date'),
        db.Index('idx_doctor_appointments', 'doctor_id', 'appointment_date'),
    )

# 진료 기록 모델 (EMR)
class MedicalRecord(db.Model):
    __tablename__ = 'medical_records'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)  # 환자
    doctor_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)  # 담당의사
    appointment_id = db.Column(db.BigInteger, db.ForeignKey('appointments.id'), nullable=True)  # 예약 연결
    
    visit_date = db.Column(db.DateTime, nullable=False)  # 내원일시
    chief_complaint = db.Column(db.Text)  # 주소
    present_illness = db.Column(db.Text)  # 현병력
    past_history = db.Column(db.Text)  # 과거력
    physical_examination = db.Column(db.Text)  # 신체검진
    diagnosis = db.Column(db.Text)  # 진단명 (상병코드 포함 가능)
    diagnosis_code = db.Column(db.String(20))  # 상병코드 (ICD-10)
    treatment = db.Column(db.Text)  # 처방/치료 내용
    prescription = db.Column(db.Text)  # 처방약물
    instructions = db.Column(db.Text)  # 퇴원지시/안내사항
    notes = db.Column(db.Text)  # 비고
    
    # 비용 정보
    total_amount = db.Column(db.Integer, default=0)  # 총 진료비
    insurance_amount = db.Column(db.Integer, default=0)  # 보험 적용 금액
    patient_amount = db.Column(db.Integer, default=0)  # 본인부담금
    
    created_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))
    
    # 관계
    patient = db.relationship('User', foreign_keys=[patient_id], backref='medical_records')
    doctor = db.relationship('User', foreign_keys=[doctor_id], backref='doctor_records')
    appointment = db.relationship('Appointment', backref='medical_record')
    
    # 인덱스
    __table_args__ = (
        db.Index('idx_patient_records', 'patient_id', 'visit_date'),
        db.Index('idx_doctor_records', 'doctor_id', 'visit_date'),
        db.Index('idx_diagnosis_code', 'diagnosis_code'),
    )

# 의료 이미지 모델
class MedicalImage(db.Model):
    __tablename__ = 'medical_images'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)  # 환자
    doctor_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=True)  # 업로드한 의사
    medical_record_id = db.Column(db.BigInteger, db.ForeignKey('medical_records.id'), nullable=True)  # 진료기록 연결
    
    image_type = db.Column(db.String(50))  # 이미지 종류 ('wound', 'xray', 'ultrasound', 'ct', 'mri', 'photo', etc.)
    file_path = db.Column(db.String(500), nullable=False)  # 파일 저장 경로
    file_name = db.Column(db.String(255), nullable=False)  # 원본 파일명
    file_size = db.Column(db.Integer)  # 파일 크기 (bytes)
    description = db.Column(db.Text)  # 이미지 설명
    
    uploaded_via = db.Column(db.String(20), default='web')  # 'web', 'mobile', 'tablet'
    
    created_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    
    # 관계
    patient = db.relationship('User', foreign_keys=[patient_id], backref='medical_images')
    doctor = db.relationship('User', foreign_keys=[doctor_id], backref='uploaded_images')
    medical_record = db.relationship('MedicalRecord', backref='images')
    
    # 인덱스
    __table_args__ = (
        db.Index('idx_patient_images', 'patient_id', 'created_at'),
        db.Index('idx_record_images', 'medical_record_id'),
    )

# 증명서 모델
class MedicalCertificate(db.Model):
    __tablename__ = 'medical_certificates'
    
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)  # 환자
    doctor_id = db.Column(db.BigInteger, db.ForeignKey('users.id'), nullable=False)  # 발급 의사
    medical_record_id = db.Column(db.BigInteger, db.ForeignKey('medical_records.id'), nullable=True)  # 관련 진료기록
    
    certificate_type = db.Column(db.String(50), nullable=False)  # 'diagnosis', 'treatment', 'prescription', 'insurance', etc.
    purpose = db.Column(db.String(200))  # 발급 목적
    content = db.Column(db.Text)  # 증명서 내용
    issue_date = db.Column(db.Date, nullable=False)  # 발급일
    expiry_date = db.Column(db.Date)  # 유효기간
    
    # 파일 정보
    file_path = db.Column(db.String(500))  # PDF 파일 경로 (생성된 경우)
    certificate_number = db.Column(db.String(100), unique=True)  # 증명서 번호
    
    status = db.Column(db.String(20), default='issued')  # 'issued', 'revoked'
    
    created_at = db.Column(db.TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    
    # 관계
    patient = db.relationship('User', foreign_keys=[patient_id], backref='certificates')
    doctor = db.relationship('User', foreign_keys=[doctor_id], backref='issued_certificates')
    medical_record = db.relationship('MedicalRecord', backref='certificates')
    
    # 인덱스
    __table_args__ = (
        db.Index('idx_patient_certificates', 'patient_id', 'issue_date'),
        db.Index('idx_certificate_number', 'certificate_number'),
    )

@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.json
    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    birthdate = data.get('birthdate')
    phone = data.get('phone')
    address = data.get('address')
    address_detail = data.get('address_detail')  # 상세주소 추가
    gender = data.get('gender')
    # 필수 항목 확인
    if not name or not email or not password:
        return jsonify({'error': '이름, 이메일, 비밀번호는 필수입니다.'}), 400

    # 이메일 중복 체크
    if User.query.filter_by(email=email).first():
        return jsonify({'error': '이미 가입된 이메일입니다.'}), 409

    # 비밀번호 암호화
    hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')

    # 사용자 생성
    user_type = data.get('user_type')  # 'general' 또는 'staff'
    role_code = int(data.get('role_code', 0))  # staff일 경우만 값 있음

    # 의사/병원 내부직원 추가 정보
    hospital_name = data.get('hospital_name')
    department = data.get('department')
    specialty = data.get('specialty')

    new_user = User(
        name=name,
        gender=gender,
        email=email,
        password=hashed_pw,
        user_type=user_type,
        role_code=role_code,
        birthdate=birthdate,
        phone=phone,
        address=address,
        address_detail=address_detail,  # 상세주소 저장
        hospital_name=hospital_name,
        department=department,
        specialty=specialty
    )
    db.session.add(new_user)
    db.session.commit()

    return jsonify({'message': '회원가입 완료', 'user': {
        'id': new_user.id,
        'name': new_user.name,
        'email': new_user.email,
        'role_code': new_user.role_code,  # ✅ 존재하는 컬럼
        'user_type': new_user.user_type
    }}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.check_password_hash(user.password, password):
        return jsonify({'error': '이메일 또는 비밀번호가 올바르지 않습니다.'}), 401

    token_payload = {
        'user_id': user.id,
        'email': user.email,
        'user_type': user.user_type,
        'role_code': user.role_code,
        'birthdate': user.birthdate,
        'gender': user.gender
    }

    token = jwt.encode(token_payload, app.config['SECRET_KEY'], algorithm='HS256')

    return jsonify({
        'message': '로그인 성공',
        'token': token,
        'user': {
            'id': user.id,
            'email': user.email,
            'name': user.name,
            'role_code': user.role_code,
            'user_type': user.user_type,
            'birthdate': user.birthdate,
            'gender': user.gender
        }
    })

# ✅ 토큰 검증 예시 (보호된 API)
@app.route('/api/me', methods=['GET'])
def get_user_profile():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    if not token:
        return jsonify({'error': '토큰이 필요합니다'}), 401

    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        user_id = payload['user_id']

        # DB에서 사용자 조회
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': '사용자 정보를 찾을 수 없습니다.'}), 404

        # 나이 계산 (출생년도 기준) - 안전하게 처리
        age = None
        if user.birthdate:
            try:
                birth_date_str = str(user.birthdate)
                if '-' in birth_date_str:
                    birth_year = int(birth_date_str.split('-')[0])
                    current_year = datetime.now().year
                    age = current_year - birth_year + 1
            except (ValueError, AttributeError, IndexError) as e:
                print(f"⚠️ 나이 계산 오류 (user_id: {user_id}): {e}")
                age = None

        # 안전하게 속성 접근 (존재하지 않는 속성은 None 반환)
        return jsonify({
            'message': '토큰 인증 성공',
            'user_id': user.id,
            'name': getattr(user, 'name', None),
            'email': getattr(user, 'email', None),
            'birthdate': getattr(user, 'birthdate', None),
            'age': age,
            'user_type': getattr(user, 'user_type', None),
            'role_code': getattr(user, 'role_code', None),
            'gender': getattr(user, 'gender', None),
            'phone': getattr(user, 'phone', None),
            'address': getattr(user, 'address', None),
            'address_detail': getattr(user, 'address_detail', None),  # 상세주소 반환
            'hospital_name': getattr(user, 'hospital_name', None),
            'department': getattr(user, 'department', None),
            'specialty': getattr(user, 'specialty', None)
        })

    except jwt.ExpiredSignatureError:
        return jsonify({'error': '토큰 만료됨'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'error': '잘못된 토큰'}), 401
    except Exception as e:
        print(f"❌ /api/me 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'서버 오류: {str(e)}'}), 500

# 최근 문진 정보 조회 API
@app.route('/api/recent-consultation', methods=['GET'])
def get_recent_consultation():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    if not token:
        return jsonify({'error': '토큰이 필요합니다'}), 401

    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        user_id = payload['user_id']

        # DB에서 사용자 조회
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': '사용자 정보를 찾을 수 없습니다.'}), 404

        # 해당 사용자의 최근 문진 이력 조회 (user_id로 검색)
        recent_consultation = MedicalConsultation.query.filter_by(
            user_id=user_id
        ).order_by(MedicalConsultation.created_at.desc()).first()

        if not recent_consultation:
            print(f"ℹ️ 사용자 {user.name}의 최근 문진 이력 없음")
            return jsonify({'exists': False, 'data': None})

        print(f"✅ 사용자 {user.name}의 최근 문진 발견 (ID: {recent_consultation.id})")
        print(f"   - 주요 증상: {recent_consultation.main_symptom}")
        print(f"   - 대략적인 부위: {recent_consultation.body_area}")
        print(f"   - 구체적인 부위: {recent_consultation.body_part}")

        # chronic_diseases JSON 문자열을 배열로 변환
        chronic_diseases = []
        chronic_diseases_str = getattr(recent_consultation, 'chronic_diseases', None)
        if chronic_diseases_str:
            try:
                chronic_diseases = json.loads(chronic_diseases_str)
            except:
                chronic_diseases = []

        # 최근 문진 정보 반환 (Harrison 필드 포함) - 모든 필드 안전하게 처리
        # ⚠️ address와 addressDetail은 users 테이블에서 관리하므로 여기서 반환하지 않음
        response_data = {
            'exists': True,
            'data': {
                # 기본 증상 정보
                'main_symptom': getattr(recent_consultation, 'main_symptom', None) or '',
                'body_area': getattr(recent_consultation, 'body_area', None) or '',
                'body_part': getattr(recent_consultation, 'body_part', None) or '',
                'started_when': getattr(recent_consultation, 'started_when', None) or '',
                'progression': getattr(recent_consultation, 'progression', None) or '',
                'additional_symptoms': getattr(recent_consultation, 'additional_symptoms', None) or '',
                'history': getattr(recent_consultation, 'history', None) or '',
                'exposure': getattr(recent_consultation, 'exposure', None) or '',
                'etc': getattr(recent_consultation, 'etc', None) or '',
                # Harrison 기반 - 증상 기술
                'onset_type': getattr(recent_consultation, 'onset_type', None) or '',
                'aggravating_factors': getattr(recent_consultation, 'aggravating_factors', None) or '',
                'relieving_factors': getattr(recent_consultation, 'relieving_factors', None) or '',
                'pain_intensity': getattr(recent_consultation, 'pain_intensity', None) or '',
                'pain_nature': getattr(recent_consultation, 'pain_nature', None) or '',
                # Harrison 기반 - 과거력
                'chronic_diseases': chronic_diseases,
                'heart_disease': getattr(recent_consultation, 'heart_disease', False) or False,
                'respiratory_disease': getattr(recent_consultation, 'respiratory_disease', False) or False,
                'cancer_history': getattr(recent_consultation, 'cancer_history', None) or '',
                'surgery_history': getattr(recent_consultation, 'surgery_history', None) or '',
                # Harrison 기반 - 약물/알레르기
                'current_medications': getattr(recent_consultation, 'current_medications', None) or '',
                'anticoagulant': getattr(recent_consultation, 'anticoagulant', False) or False,
                'steroid': getattr(recent_consultation, 'steroid', False) or False,
                'allergies': getattr(recent_consultation, 'allergies', None) or '',
                # Harrison 기반 - 생활습관
                'smoking': getattr(recent_consultation, 'smoking', None) or '',
                'smoking_amount': getattr(recent_consultation, 'smoking_amount', None) or '',
                'alcohol': getattr(recent_consultation, 'alcohol', None) or '',
                'alcohol_amount': getattr(recent_consultation, 'alcohol_amount', None) or '',
                'sleep_hours': getattr(recent_consultation, 'sleep_hours', None) or '',
                'stress_level': getattr(recent_consultation, 'stress_level', None) or '',
                # Harrison 기반 - 위험요소
                'family_history': getattr(recent_consultation, 'family_history', None) or '',
                'recent_travel': getattr(recent_consultation, 'recent_travel', None) or '',
                'trauma': getattr(recent_consultation, 'trauma', None) or '',
                # 기타
                'created_at': recent_consultation.created_at.strftime('%Y-%m-%d %H:%M:%S')
            }
        }

        print(f"📤 반환할 데이터:")
        print(f"   - main_symptom: '{response_data['data']['main_symptom']}'")
        print(f"   - body_area: '{response_data['data']['body_area']}'")
        print(f"   - body_part: '{response_data['data']['body_part']}'")
        print(f"   - started_when: '{response_data['data']['started_when']}'")

        return jsonify(response_data)

    except jwt.ExpiredSignatureError:
        return jsonify({'error': '토큰 만료됨'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'error': '잘못된 토큰'}), 401
    except Exception as e:
        import traceback
        print(f"⚠️ 최근 문진 조회 오류: {str(e)}")
        print(f"⚠️ 전체 오류 내용:")
        traceback.print_exc()
        return jsonify({'error': '서버 오류 발생'}), 500

#def protected_route():
#    token = request.headers.get('Authorization', '').replace('Bearer ', '')
#    if not token:
#        return jsonify({'error': '토큰이 필요합니다'}), 401

#    try:
#        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
#       return jsonify({'message': '토큰 인증 성공', 'user_id': payload['user_id'], 'role': payload['role']})
#    except jwt.ExpiredSignatureError:
#        return jsonify({'error': '토큰 만료됨'}), 401
#    except jwt.InvalidTokenError:
#        return jsonify({'error': '잘못된 토큰'}), 401
        
# 암 종류별 NCC API 엔드포인트 매핑
CANCER_API_ENDPOINTS = {
    "간암": "http://apis.data.go.kr/B551172/Liver13/lvlDiagByType",
    "위암": "http://apis.data.go.kr/B551172/Gastric13/gslDiagByType",
    "폐암": "http://apis.data.go.kr/B551172/Lung13/lulDiagByType",
    "대장암": "http://apis.data.go.kr/B551172/Colon13/volDiagByType",
    "담도암": "http://apis.data.go.kr/B551172/Cholan13/chlDiagByType",
    "전립선암": "http://apis.data.go.kr/B551172/Prostate13/prlDiagByType",
    "췌장암": "http://apis.data.go.kr/B551172/Pancreatic13/pnlDiagByType",
    "신장암": "http://apis.data.go.kr/B551172/Kidney13/kilDiagByType"
}

def get_cancer_info(site):
    print(f"🔥 get_cancer_info({site}) 호출됨", flush=True)
    try:
        url = CANCER_API_ENDPOINTS.get(site)
        if not url:
            return {"error": f"지원하지 않는 암 종류입니다: {site}"}

        params = {
            "serviceKey": SERVICE_KEY,
            "type": "json",
            "pageNo": "1",
            "numOfRows": "100",
            "centerNm": "국립암센터",
            "fromYear": "2010",
            "toYear": "2019"
        }

        res = requests.get(url, params=params, timeout=5)
        res.raise_for_status()
        data = res.json()

        print("✅ NCC API 응답 원본:", json.dumps(data, indent=2, ensure_ascii=False), flush=True)

        #raw_items = data.get("response", {}).get("body", {}).get("items", [])
        raw_items = data.get("items", [])
        print(f"📊 정상 items 수신: {len(raw_items)}개", flush=True)
        if not raw_items:
            return []

        processed_items = []
        for item in raw_items:
            try:
                processed_items.append({
                    "centerNm": item.get("centerNm"),                 # 대상 센터 이름
                    "critYr": item.get("critYr"),                     # 기준년도
                    "ptAge": item.get("ptAge"),                       # 환자 연령
                    "ptSexCd": item.get("ptSexCd"),                   # 환자 성별 코드 (M/F)
                    "statsTrgtNm": item.get("statsTrgtNm"),           # 통계 대상 명 (C코드)
                    "ncsNmvl": int(item.get("ncsNmvl", 0)),           # 건수 분자 값
                    "wholNcsDnmvl": int(item.get("wholNcsDnmvl", 0)), # 전체 건수 분자 값
                    "ptCntNmvl": int(item.get("ptCntNmvl", 0)),        # 환자 수 분자 값
                    "wholPtCntDnmvl": int(item.get("wholPtCntDnmvl", 0)) # 전체 환자 수 분모 값
                })
            except Exception as e:
                print(f"⚠️ 데이터 파싱 실패: {e}")
                continue
        return processed_items

    except requests.exceptions.RequestException as e:
        return {"error": f"NCC API 호출 실패: {str(e)}"}

# 프론트에서 암 데이터 직접 호출용
@app.route("/cancer-info", methods=["GET"])
def cancer_info():
    site = request.args.get("site")
    if not site:
        return jsonify({"error": "암 종류(site) 파라미터가 필요합니다."}), 400

    info = get_cancer_info(site)
    if isinstance(info, dict) and "error" in info:
        return jsonify(info), 500

    return jsonify({"info": info})

# 간단한 POST 테스트 엔드포인트 (502 디버깅용)
@app.route("/api/test-post", methods=["POST"])
def test_post():
    """POST 요청이 서버에 도달하는지 테스트하는 엔드포인트"""
    print("=" * 80, flush=True)
    print("🧪 [test-post] POST 요청 수신", flush=True)
    print(f"🧪 [test-post] Content-Type: {request.content_type}", flush=True)
    print(f"🧪 [test-post] Content-Length: {request.headers.get('Content-Length', '없음')}", flush=True)
    print(f"🧪 [test-post] Method: {request.method}", flush=True)
    sys.stdout.flush()
    
    try:
        data = request.get_json() if request.is_json else request.form.to_dict()
        return jsonify({
            'success': True,
            'message': 'POST 요청이 서버에 도달했습니다',
            'received_data': data,
            'content_type': request.content_type
        })
    except Exception as e:
        print(f"❌ [test-post] 오류: {str(e)}", flush=True)
        sys.stdout.flush()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# API 연결 테스트 엔드포인트
@app.route("/api/test", methods=["GET"])
def test_api_connection():
    """API 연결 상태를 테스트하는 엔드포인트"""
    try:
        print("🧪 API 연결 테스트 시작...")

        # 간단한 테스트 요청 (API 키 로테이션 적용)
        response = call_openai_with_fallback(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": "안녕하세요. 연결 테스트입니다."}
            ],
            max_tokens=50
        )

        return jsonify({
            'success': True,
            'message': 'API 연결 성공',
            'response': response.choices[0].message.content,
            'api_keys_available': len(API_KEYS),
            'current_key_index': current_key_index + 1
        })

    except Exception as e:
        print(f"❌ API 테스트 실패: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e),
            'message': 'API 연결 실패',
            'api_keys_available': len(API_KEYS)
        }), 500

# ChatGPT API를 통한 추가 상담 엔드포인트
@app.route("/additional-consultation", methods=["POST"])
def additional_consultation():
    """문진 결과를 바탕으로 ChatGPT API를 호출하여 추가 상담을 제공하는 엔드포인트"""
    # 변수 초기화 (except 블록에서 사용하기 위해)
    user_message = ''
    ai_reply = ''
    user_info = {}
    
    try:
        data = request.json
        user_message = data.get('message', '')
        ai_reply = data.get('aiReply', '')
        user_info = data.get('userInfo', {})
        
        # ChatGPT에 전달할 컨텍스트 생성
        context = f"""
당신은 의료 상담을 도와주는 AI 어시스턴트입니다. 
다음은 사용자의 AI 질병 진단 결과와 추가 질문입니다.

**환자 정보:**
- 나이: {user_info.get('age', '미입력')}
- 성별: {user_info.get('gender', '미입력')}
- 주요 증상: {user_info.get('mainSymptom', '미입력')}
- 증상 부위: {user_info.get('bodyArea', '미입력')} > {user_info.get('bodyPart', '미입력')}

**AI 진단 결과:**
{ai_reply}

**사용자의 추가 질문:**
{user_message}

위 정보를 바탕으로 의료 상담을 제공해주세요. 
- 일반적인 의료 정보와 조언을 제공하세요
- 응급상황 시 즉시 병원 방문을 권하세요
"""

        # ChatGPT API 호출 (API 키 자동 로테이션 적용)
        print(f"🤖 ChatGPT API 호출 시작...")
        print(f"📝 컨텍스트 길이: {len(context)} 문자")

        messages = [
            {"role": "system", "content": "당신은 의료 상담을 도와주는 AI 어시스턴트입니다."},
            {"role": "user", "content": context}
        ]

        try:
            print(f"🔄 저렴한 모델로 시도 중...")
            response = call_openai_with_fallback(
                model="openai/gpt-3.5-turbo",  # 저렴한 모델 사용
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )
            print(f"✅ API 응답 성공")
            chatgpt_reply = response.choices[0].message.content
            fallback_used = False
        except Exception as model_error:
            error_str = str(model_error)
            print(f"⚠️ GPT-4o 모델 오류: {error_str}")

            # API 크레딧 부족 감지 시 fallback 응답 사용
            if "모든 API 키" in error_str or "크레딧" in error_str.lower() or "credit" in error_str.lower():
                print(f"💡 API 크레딧 부족 감지 - fallback 응답 생성")
                chatgpt_reply = generate_additional_consultation_fallback(user_message, user_info, ai_reply)
                fallback_used = True
            # MODEL_ERROR인 경우 대체 모델로 시도
            elif "MODEL_ERROR" in error_str:
                print(f"🔄 GPT-3.5-turbo로 대체 시도...")
                try:
                    response = call_openai_with_fallback(
                        model="gpt-3.5-turbo",
                        messages=messages,
                        temperature=0.7,
                        max_tokens=1000
                    )
                    print(f"✅ GPT-3.5-turbo 응답 성공")
                    chatgpt_reply = response.choices[0].message.content
                    fallback_used = False
                except Exception as backup_error:
                    backup_error_str = str(backup_error)
                    # 대체 모델도 크레딧 부족인 경우 fallback 사용
                    if "모든 API 키" in backup_error_str or "크레딧" in backup_error_str.lower():
                        print(f"💡 대체 모델도 크레딧 부족 - fallback 응답 생성")
                        chatgpt_reply = generate_additional_consultation_fallback(user_message, user_info, ai_reply)
                        fallback_used = True
                    else:
                        print(f"❌ 대체 모델도 실패: {str(backup_error)}")
                        raise backup_error
            else:
                raise model_error

        return jsonify({
            'success': True,
            'reply': chatgpt_reply,
            'message': '추가 상담이 완료되었습니다.',
            'fallback': fallback_used if 'fallback_used' in locals() else False
        })

    except Exception as e:
        print(f"❌ ChatGPT API 호출 오류: {str(e)}")
        print(f"🔍 오류 상세: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        
        error_str = str(e)
        
        # 변수가 초기화되지 않은 경우 기본값 설정
        if not user_message:
            user_message = ''
        if not user_info:
            user_info = {}
        if not ai_reply:
            ai_reply = ''
        
        # API 크레딧 부족 오류인 경우 fallback 응답 시도
        if "모든 API 키" in error_str or "크레딧" in error_str.lower() or "credit" in error_str.lower():
            try:
                fallback_reply = generate_additional_consultation_fallback(user_message, user_info, ai_reply)
                return jsonify({
                    'success': True,
                    'reply': fallback_reply,
                    'message': '대체 응답을 제공했습니다.',
                    'fallback': True
                })
            except Exception as fallback_error:
                print(f"❌ Fallback 응답 생성 실패: {str(fallback_error)}")
                traceback.print_exc()
        
        # 기존 키워드 기반 fallback (하위 호환성)
        user_message_lower = user_message.lower() if user_message else ""
        
        # 간단한 키워드 기반 응답 시스템 (기존 호환성 유지)
        # "간경환"도 "간경화"와 동일하게 처리
        try:
            if "간경화" in user_message or "간경변" in user_message or "간경환" in user_message:
                alternative_response = generate_liver_cirrhosis_response(user_message)
            elif "비리어드" in user_message or "바이러스" in user_message or "간염" in user_message:
                alternative_response = """
**비리어드 외 다른 B형 간염 치료 방법들:**

1. **텐오포비르 알라페나마이드 (TAF)**
   - 효과: HBV DNA 억제, 간경변 진행 지연
   - 부작용: 신장 기능 저하 위험 낮음
   - 비용: 연 400-600만원

2. **엔테카비어 (바라클루드)**
   - 효과: 강력한 항바이러스 효과
   - 부작용: 신장 기능 저하 가능성
   - 비용: 연 300-500만원

3. **라미부딘 + 아데포비어 조합**
   - 효과: 내성 발생 위험 감소
   - 부작용: 신장 기능 저하, 골밀도 감소
   - 비용: 연 200-400만원

4. **인터페론 치료**
   - 효과: 면역력 증진, HBeAg 혈청전환 가능
   - 부작용: 독감 유사 증상, 우울증
   - 비용: 6개월 200-300만원

**주의사항:**
- 모든 치료는 의사와 상담 후 결정해야 합니다
- 정기적인 간기능 검사가 필요합니다
- 금주와 금연이 필수입니다

정확한 진단과 치료는 반드시 간내과 전문의와 상담하세요.
"""
            else:
                # 일반적인 fallback 응답
                alternative_response = generate_additional_consultation_fallback(user_message, user_info, ai_reply)
            
            return jsonify({
                'success': True,
                'reply': alternative_response,
                'message': '대체 응답을 제공했습니다.',
                'fallback': True
            })
        except Exception as fallback_error2:
            print(f"❌ 키워드 기반 fallback도 실패: {str(fallback_error2)}")
            traceback.print_exc()
            # 최종 fallback: 간단한 안내 메시지
            return jsonify({
                'success': False,
                'error': '상담 처리 중 오류가 발생했습니다. 잠시 후 다시 시도해주세요.',
                'message': '죄송합니다. 일시적인 서버 오류가 발생했습니다. 잠시 후 다시 시도해주시거나, 관련 전문의와 직접 상담하시기 바랍니다.'
            }), 500

# 동의보감 검색 테스트 엔드포인트
@app.route("/api/donguibogam/search", methods=["GET"])
def test_donguibogam_search():
    """동의보감 검색 기능 테스트용 엔드포인트"""
    try:
        symptom = request.args.get('symptom', '')
        body_area = request.args.get('body_area', '')
        main_symptom = request.args.get('main_symptom', symptom)  # main_symptom 파라미터 추가

        if not symptom and not main_symptom:
            return jsonify({
                'success': False,
                'error': '증상 정보가 필요합니다.'
            }), 400

        # symptom이 리스트 형태일 수 있으므로 처리
        if isinstance(symptom, str) and symptom:
            symptoms_list = [symptom]
        else:
            symptoms_list = [symptom] if symptom else []

        results = search_donguibogam(
            symptoms=symptoms_list,
            body_area=body_area,
            main_symptom=main_symptom
        )

        return jsonify({
            'success': True,
            'query': {
                'symptom': symptom,
                'body_area': body_area
            },
            'results_count': len(results),
            'results': [
                {
                    'category': r['category'],
                    'content': r['content'],
                    'score': r['score']
                }
                for r in results
            ],
            'total_data_loaded': len(donguibogam_data)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 오진사례 웹 검색 엔드포인트
@app.route("/api/misdiagnosis/search", methods=["POST"])
def search_misdiagnosis():
    """문진 내용을 기반으로 오진사례를 웹 검색하여 찾는 엔드포인트"""
    try:
        data = request.json
        main_symptom = data.get('main_symptom', '')
        body_area = data.get('body_area', '')
        body_part = data.get('body_part', '')
        additional_symptoms = data.get('additional_symptoms', '')
        
        if not main_symptom:
            return jsonify({
                'success': False,
                'error': '주요 증상이 필요합니다.'
            }), 400
        
        # 검색 쿼리 구성
        search_query = f"{main_symptom} {body_area} {body_part} {additional_symptoms}".strip()
        search_query += " 오진사례 오진 케이스"
        
        print(f"🔍 오진사례 웹 검색 시작: {search_query}")
        
        # OpenAI API를 사용하여 오진사례 검색
        messages = [
            {
                "role": "system",
                "content": "당신은 의료 정보 검색 전문가입니다. 주어진 증상에 대한 오진사례와 주의사항을 찾아서 정리해주세요."
            },
            {
                "role": "user",
                "content": f"""다음 증상에 대한 오진사례와 주의사항을 찾아서 정리해주세요:

주요 증상: {main_symptom}
증상 부위: {body_area} > {body_part}
동반 증상: {additional_symptoms}

다음 형식으로 답변해주세요:

**오진 사례 및 주의사항**

1. 유사 증상에서의 오진 사례:
   - [오진된 질환명]: [실제 질환명]으로 오진된 사례
   - [설명]

2. 주의해야 할 질환:
   - [질환명]: [설명]

3. 감별 진단이 필요한 질환:
   - [질환명]: [설명]

위 정보는 참고용이며, 정확한 진단은 반드시 의료 전문가와 상담하세요."""
            }
        ]
        
        try:
            response = call_openai_with_fallback(
                model="openai/gpt-3.5-turbo",
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )
            misdiagnosis_text = response.choices[0].message.content
            
            return jsonify({
                'success': True,
                'misdiagnosis': misdiagnosis_text,
                'query': search_query
            })
        except Exception as api_error:
            error_str = str(api_error)
            print(f"⚠️ OpenAI API 오류: {error_str}")
            
            # Fallback: 간단한 안내 메시지
            fallback_text = f"""**오진 사례 및 주의사항**

{main_symptom} 증상은 여러 질환과 유사할 수 있어 정확한 진단이 중요합니다.

**주의사항:**
- 유사한 증상을 보이는 다른 질환과의 감별 진단이 필요합니다
- 정확한 진단을 위해서는 전문의와의 상담이 필수입니다
- 증상이 지속되거나 악화되면 즉시 병원을 방문하세요

위 정보는 참고용이며, 정확한 진단은 반드시 의료 전문가와 상담하세요."""
            
            return jsonify({
                'success': True,
                'misdiagnosis': fallback_text,
                'query': search_query,
                'fallback': True
            })
            
    except Exception as e:
        print(f"❌ 오진사례 검색 오류: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 동의보감 데이터 목록 조회
@app.route("/api/donguibogam/list", methods=["GET"])
def list_donguibogam_data():
    """로딩된 동의보감 데이터 목록 확인"""
    try:
        return jsonify({
            'success': True,
            'total_files': len(donguibogam_data),
            'categories': list(donguibogam_data.keys())
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# 챗봇에서 문진 데이터를 받을 수 있는 엔드포인트
@app.route("/chatbot-data", methods=["GET"])
def get_chatbot_data():
    """챗봇에서 문진 데이터를 요청할 때 사용하는 엔드포인트"""
    try:
        # URL 파라미터에서 데이터 추출
        ai_reply = request.args.get('aiReply', '')
        cancer_type = request.args.get('cancerType', '')
        cancer_info = request.args.get('cancerInfo', '')
        form_data = request.args.get('formData', '')
        has_data = request.args.get('hasData', 'false')
        
        if has_data == 'true':
            # 문진 데이터가 있는 경우
            result = {
                'hasData': True,
                'aiReply': ai_reply,
                'cancerType': cancer_type,
                'cancerInfo': cancer_info,
                'formData': form_data,
                'message': '문진 데이터를 성공적으로 받았습니다.'
            }
        else:
            # 문진 데이터가 없는 경우
            result = {
                'hasData': False,
                'message': '문진 데이터가 없습니다. 먼저 AI 문진을 완료해주세요.'
            }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'hasData': False,
            'error': f'데이터 처리 중 오류가 발생했습니다: {str(e)}'
        }), 500

@app.route("/assets/<path:filename>")
def static_assets(filename):
    """정적 자산 파일 제공 (JS, CSS, 이미지 등)"""
    assets_dir = os.path.join(os.path.dirname(__file__), 'static', 'assets')
    if not os.path.exists(os.path.join(assets_dir, filename)):
        return jsonify({'error': 'File not found'}), 404
    response = send_from_directory(assets_dir, filename)
    # MIME type 명시적으로 설정
    if filename.endswith('.js'):
        response.headers['Content-Type'] = 'application/javascript; charset=utf-8'
    elif filename.endswith('.css'):
        response.headers['Content-Type'] = 'text/css; charset=utf-8'
    # CORS 헤더 추가 (필요시)
    response.headers['Cache-Control'] = 'public, max-age=31536000'
    return response

@app.route("/", defaults={'path': ''})
@app.route("/<path:path>")
def catch_all(path):
    # 정적 파일 경로와 API 경로는 제외 (Flask의 static file handler가 먼저 처리하도록)
    # Flask는 기본적으로 static 파일을 자동 처리하므로, catch_all은 Vue Router 경로만 처리
    if path.startswith('api/') or path.startswith('api'):
        return jsonify({'message': 'API 요청 처리'}), 404
    # assets/는 Flask의 static handler나 위에 정의된 /assets/<path:filename> 라우트가 처리
    # CheckUp/는 아래에 정의된 /CheckUp/<path:filename> 라우트가 처리
    # 이 경로들은 catch_all에서 제외할 필요 없음 (Flask가 먼저 매칭)
    # Vue Router를 위한 SPA 라우팅: 모든 경로를 index.html로 리다이렉트
    return render_template("index.html")

# CheckUp 폴더의 정적 파일 제공
@app.route("/CheckUp/<path:filename>")
def checkup_files(filename):
    """CheckUp 폴더의 파일을 정적 파일로 제공"""
    checkup_dir = os.path.join(os.path.dirname(__file__), 'CheckUp')
    return send_from_directory(checkup_dir, filename)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 결제 관련 API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

@app.route('/api/payment/init', methods=['POST'])
def init_payment():
    """결제 초기화 - 결제 정보 생성 및 주문번호 발급"""
    try:
        data = request.json
        user_id = data.get('user_id')
        payment_type = data.get('payment_type')  # 'single', 'monthly', or 'yearly'
        payment_method = data.get('payment_method')  # 'card', 'auto', 'mobile'
        
        # payment_type에 따른 금액 자동 설정 (클라이언트에서 보낸 amount보다 우선)
        amount_map = {
            'single': 10000,
            'monthly': 30000,
            'yearly': 120000
        }
        amount = amount_map.get(payment_type, data.get('amount', 10000))
        
        if not user_id or not payment_type or not payment_method:
            return jsonify({
                'success': False,
                'error': '필수 정보가 누락되었습니다.'
            }), 400
        
        # 주문번호 생성 (타임스탬프 + 랜덤)
        import random
        timestamp = int(time.time() * 1000)
        random_num = random.randint(1000, 9999)
        order_id = f'BIH_{timestamp}_{random_num}'
        
        # 이니시스 결제를 위한 필수 필드 생성
        # 환경변수에서 가져오거나 기본값 사용 (테스트 계정 정보 참조)
        mid = os.getenv('VITE_INICIS_MID', 'INIpayTest')  # 테스트 MID: INIpayTest
        sign_key = os.getenv('VITE_INICIS_SIGNKEY', 'SU5JTElURV9UUklQTEVERVNfS0VZU1RS')  # 테스트 signkey
        
        # 디버깅: sign_key 값 확인
        if not sign_key or sign_key == 'production':
            print(f"⚠️ sign_key가 잘못된 값입니다. 기본값 사용: {sign_key}")
            sign_key = 'SU5JTElURV9UUklQTEVERVNfS0VZU1RS'
        
        print(f"📋 이니시스 결제 초기화: mid={mid}, sign_key 길이={len(sign_key) if sign_key else 0}")
        
        # mKey 생성: SHA256(signKey)
        m_key = hashlib.sha256(sign_key.encode('utf-8')).hexdigest()
        
        # signature 생성: SHA256("oid="+oid+"&price="+price+"&timestamp="+timestamp)
        signature_str = f"oid={order_id}&price={amount}&timestamp={timestamp}"
        signature = hashlib.sha256(signature_str.encode('utf-8')).hexdigest()
        
        # verification 생성: SHA256("oid="+oid+"&price="+price+"&signKey="+signKey+"&timestamp="+timestamp)
        verification_str = f"oid={order_id}&price={amount}&signKey={sign_key}&timestamp={timestamp}"
        verification = hashlib.sha256(verification_str.encode('utf-8')).hexdigest()
        
        # 환경 정보 저장 (결제 콜백에서 사용)
        origin = request.headers.get('Origin', '')
        referer = request.headers.get('Referer', '')
        host = request.headers.get('Host', '')
        
        # localhost인지 확인
        is_local = 'localhost' in origin.lower() or '127.0.0.1' in origin.lower() or \
                   'localhost' in referer.lower() or '127.0.0.1' in referer.lower() or \
                   'localhost' in host.lower() or '127.0.0.1' in host.lower() or \
                   ':5173' in origin or ':5173' in referer or ':5173' in host
        
        # 환경 정보를 payment_data에 저장
        environment_info = {
            'is_localhost': is_local,
            'origin': origin,
            'referer': referer,
            'host': host,
            'frontend_url': 'http://localhost:5173' if is_local else os.getenv('FRONTEND_URL', 'https://bioheals.kr')
        }
        
        # 결제 정보 DB에 저장 (pending 상태)
<<<<<<< HEAD
        try:
            payment = Payment(
                user_id=user_id,
                payment_type=payment_type,
                payment_method=payment_method,
                amount=amount,
                pg_oid=order_id,
                status='pending',
                payment_data=json.dumps(environment_info, ensure_ascii=False)  # 환경 정보 저장
            )
            db.session.add(payment)
            db.session.commit()
            print(f"📋 결제 초기화 완료: payment_id={payment.id}, 환경={environment_info['frontend_url']}")
        except Exception as db_error:
            db.session.rollback()
            print(f"❌ DB 저장 오류: {str(db_error)}")
            import traceback
            traceback.print_exc()
            raise db_error
=======
        payment = Payment(
            user_id=user_id,
            payment_type=payment_type,
            payment_method=payment_method,
            amount=amount,
            pg_oid=order_id,
            status='pending',
            payment_data=json.dumps(environment_info, ensure_ascii=False)  # 환경 정보 저장
        )
        db.session.add(payment)
        db.session.commit()
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
        
        print(f"📋 결제 초기화 완료: payment_id={payment.id}, 환경={environment_info['frontend_url']}")
        
        # 이니시스 결제에 필요한 필수 필드 반환
        return jsonify({
            'success': True,
            'order_id': order_id,
            'amount': amount,
            'payment_id': payment.id,
            'inicis_params': {
                'mid': mid,
                'mKey': m_key,
                'timestamp': timestamp,
                'signature': signature,
                'verification': verification,
                'version': '1.0',
                'use_chkfake': 'Y'  # 테스트용
            }
        })
    except Exception as e:
        print(f"❌ 결제 초기화 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'결제 초기화 실패: {str(e)}'
        }), 500

@app.route('/api/payment/approve', methods=['POST'])
def approve_payment():
    """결제 승인 - PG사로부터 결제 완료 후 검증 및 승인"""
    try:
        data = request.json
        payment_id = data.get('payment_id')
        order_id = data.get('order_id')
        pg_provider = data.get('pg_provider')  # 'inicis', 'nicepay', 'toss'
        pg_tid = data.get('pg_tid')  # PG사 거래번호
        payment_data = data.get('payment_data', {})  # PG사에서 받은 전체 결제 정보
        
        if not payment_id or not order_id:
            return jsonify({
                'success': False,
                'error': '필수 정보가 누락되었습니다.'
            }), 400
        
        # 결제 정보 조회
        payment = db.session.get(Payment, payment_id)
        if not payment:
            return jsonify({
                'success': False,
                'error': '결제 정보를 찾을 수 없습니다.'
            }), 404
        
        if payment.pg_oid != order_id:
            return jsonify({
                'success': False,
                'error': '주문번호가 일치하지 않습니다.'
            }), 400
        
        # TODO: 실제 PG사 API로 결제 검증
        # 현재는 시뮬레이션 (실제 연동 시 아래 주석 해제 및 구현)
        """
        if pg_provider == 'inicis':
            # 이니시스 결제 검증
            verify_result = verify_inicis_payment(pg_tid, order_id, payment.amount)
        elif pg_provider == 'nicepay':
            # 나이스페이 결제 검증
            verify_result = verify_nicepay_payment(pg_tid, order_id, payment.amount)
        elif pg_provider == 'toss':
            # 토스페이먼츠 결제 검증
            verify_result = verify_toss_payment(pg_tid, order_id, payment.amount)
        else:
            return jsonify({
                'success': False,
                'error': '지원하지 않는 PG사입니다.'
            }), 400
        
        if not verify_result['success']:
            payment.status = 'failed'
            db.session.commit()
            return jsonify({
                'success': False,
                'error': verify_result.get('error', '결제 검증 실패')
            }), 400
        """
        
        # 결제 완료 처리 (pg_tid가 없으면 임시로 order_id 사용)
<<<<<<< HEAD
        try:
            payment.pg_provider = pg_provider or 'inicis'
            payment.pg_tid = pg_tid or order_id
            payment.status = 'completed'
            payment.payment_data = json.dumps(payment_data, ensure_ascii=False)
            # updated_at은 자동으로 갱신되지만, 명시적으로 설정하여 확실히 함
            from datetime import timezone
            payment.updated_at = datetime.now(timezone.utc)
            db.session.commit()
        except Exception as db_error:
            db.session.rollback()
            print(f"❌ DB 업데이트 오류: {str(db_error)}")
            import traceback
            traceback.print_exc()
            raise db_error
        
        print(f"✅ 결제 승인 완료: payment_id={payment.id}, user_id={payment.user_id}, payment_type={payment.payment_type}, status={payment.status}, updated_at={payment.updated_at}")
=======
        payment.pg_provider = pg_provider or 'inicis'
        payment.pg_tid = pg_tid or order_id
        payment.status = 'completed'
        payment.payment_data = json.dumps(payment_data, ensure_ascii=False)
        # updated_at은 자동으로 갱신되지만, 명시적으로 설정하여 확실히 함
        from datetime import timezone
        payment.updated_at = datetime.now(timezone.utc)
        db.session.commit()
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
        
        print(f"✅ 결제 승인 완료: payment_id={payment.id}, user_id={payment.user_id}, payment_type={payment.payment_type}, status={payment.status}, updated_at={payment.updated_at}")
        
        return jsonify({
            'success': True,
            'payment_id': payment.id,
            'message': '결제가 완료되었습니다.',
            'payment': {
                'id': payment.id,
                'status': payment.status,
                'payment_type': payment.payment_type,
                'updated_at': payment.updated_at.isoformat() if payment.updated_at else None,
                'environment': 'localhost' if is_localhost() else 'production'
            }
        })
    except Exception as e:
        db.session.rollback()
        print(f"❌ 결제 승인 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'결제 승인 실패: {str(e)}'
        }), 500

@app.route('/payment/callback', methods=['GET', 'POST'])
def payment_callback():
    """이니시스 결제 콜백 처리 - 이니시스는 POST로 결제 결과를 전달 (예제 참조)"""
    # 변수 초기화 (예외 발생 시에도 사용 가능하도록 함수 시작 부분에서 초기화)
    origin = ''
    referer = ''
    host = ''
    is_local = False
    frontend_url = None
    payment_id = None
    order_id = None
    moid = ''
    pg_provider = 'inicis'
    result_code = ''
    
    try:
        # 이니시스는 POST로 결제 결과를 전달하므로 POST 데이터 확인
        if request.method == 'POST':
            # POST 요청: 이니시스가 form 데이터로 전달
            data = request.form.to_dict()
            # payment_id는 returnUrl의 쿼리 파라미터로만 전달됨
            payment_id = request.args.get('payment_id')
            pg_provider = request.args.get('pg_provider', 'inicis')
        else:
            # GET 요청인 경우 (직접 접근 또는 리디렉션 후)
            data = request.args.to_dict()
            payment_id = data.get('payment_id')
            pg_provider = data.get('pg_provider', 'inicis')
        
        # 이니시스에서 전달하는 주문번호 (orderNumber, oid, MOID 등)
        order_id = data.get('orderNumber') or data.get('oid') or data.get('MOID') or data.get('orderId') or data.get('order_id')
        moid = data.get('MOID') or order_id or ''
        
        # 이니시스에서 전달하는 파라미터
        result_code = data.get('resultCode', '') or data.get('resultcode', '')
        result_msg = data.get('resultMsg', '') or data.get('resultmsg', '')
        tid = data.get('tid') or data.get('TID', '')
        
        # 예제 참조: resultCode가 "0000"이면 승인 요청 필요
        auth_token = data.get('authToken') or ''
        auth_url = data.get('authUrl') or ''
        idc_name = data.get('idc_name') or ''
        net_cancel_url = data.get('netCancelUrl') or ''
        
        print(f"📋 결제 콜백 수신 (method={request.method})")
        print(f"📋 요청 정보: payment_id={payment_id}, order_id={order_id}, resultCode={result_code}, MOID={moid}")
        print(f"📋 request.args: {dict(request.args)}")
        print(f"📋 request.form: {dict(request.form) if request.method == 'POST' else 'N/A'}")
        print(f"📋 이니시스 데이터: {data}")
        
        # payment_id가 없으면 order_id로 Payment 조회 시도
        if not payment_id:
            if order_id:
                print(f"📋 payment_id가 없어서 order_id로 Payment 조회 시도: order_id={order_id}")
                payment = Payment.query.filter_by(pg_oid=order_id).first()
                if payment:
                    payment_id = payment.id
                    print(f"✅ order_id로 Payment 조회 성공: payment_id={payment_id}")
                else:
                    print(f"⚠️ order_id로 Payment 조회 실패: order_id={order_id}")
            else:
                print(f"⚠️ payment_id와 order_id 모두 없음")
        else:
            print(f"✅ payment_id 확인됨: payment_id={payment_id}")
        
        # payment_id가 여전히 없으면 오류
        if not payment_id:
            print(f"❌ payment_id를 찾을 수 없습니다. order_id={order_id}")
            raise ValueError(f"결제 정보를 찾을 수 없습니다. order_id={order_id}")
        
        # 예제 참조: resultCode가 "0000"이면 승인 요청 수행
        if result_code == "0000" and auth_token:
            try:
                # authUrl이 없으면 idc_name으로 생성 (예제 참조)
                if not auth_url and idc_name:
                    # 예제 참조: properties.js의 getAuthUrl 함수
                    base_url = "stdpay.inicis.com/api/payAuth"
                    if idc_name == 'fc':
                        auth_url = f"https://fc{base_url}"
                    elif idc_name == 'ks':
                        auth_url = f"https://ks{base_url}"
                    elif idc_name == 'stg':
                        auth_url = f"https://stg{base_url}"
                    else:
                        auth_url = f"https://{base_url}"  # 기본값
                
                if auth_url:
                    # 승인 요청을 위한 signature, verification 생성 (예제 참조)
                    sign_key = os.getenv('VITE_INICIS_SIGNKEY', 'SU5JTElURV9UUklQTEVERVNfS0VZU1RS')
                    timestamp = int(time.time() * 1000)
                    
                    # SHA256 Hash값 [대상: authToken, timestamp] (예제 참조)
                    signature_str = f"authToken={auth_token}&timestamp={timestamp}"
                    signature = hashlib.sha256(signature_str.encode('utf-8')).hexdigest()
                    
                    # SHA256 Hash값 [대상: authToken, signKey, timestamp] (예제 참조)
                    verification_str = f"authToken={auth_token}&signKey={sign_key}&timestamp={timestamp}"
                    verification = hashlib.sha256(verification_str.encode('utf-8')).hexdigest()
                    
                    # 승인 요청 파라미터 (예제 참조)
                    mid = data.get('mid') or os.getenv('VITE_INICIS_MID', 'INIpayTest')
                    approve_params = {
                        'mid': mid,
                        'authToken': auth_token,
                        'timestamp': str(timestamp),
                        'signature': signature,
                        'verification': verification,
                        'charset': 'UTF-8',
                        'format': 'JSON'
                    }
                    
                    # 승인 요청 (예제 참조)
                    print(f"📋 이니시스 승인 요청 시작: authUrl={auth_url}")
                    approve_response = requests.post(auth_url, data=approve_params, timeout=30)
                    approve_response.raise_for_status()
                    approve_result = approve_response.json()
                    
                    print(f"📋 이니시스 승인 응답: {approve_result}")
                    
                    # 승인 성공 시 결과 업데이트 (예제 참조)
                    approve_result_code = approve_result.get('resultCode', '')
                    if approve_result_code == '00' or approve_result_code == '0000':
                        # 승인 성공 - tid, MOID 등 업데이트
                        tid = approve_result.get('tid') or tid
                        moid = approve_result.get('MOID') or moid
                        result_code = approve_result_code
                        result_msg = approve_result.get('resultMsg', result_msg)
                        
                        # Payment 업데이트
                        if payment_id:
                            payment = db.session.get(Payment, payment_id)
                            if payment:
                                payment.pg_tid = tid or payment.pg_tid
                                payment.status = 'completed'
                                
                                # 기존 payment_data에서 환경 정보 추출
                                existing_data = {}
                                if payment.payment_data:
                                    try:
                                        existing_data = json.loads(payment.payment_data)
                                    except:
                                        pass
                                
                                # 환경 정보와 승인 결과 병합
                                merged_data = {
                                    **existing_data,
                                    'approve_result': approve_result
                                }
                                payment.payment_data = json.dumps(merged_data, ensure_ascii=False)
                                
                                # updated_at을 명시적으로 설정하여 확실히 함
                                from datetime import timezone
                                payment.updated_at = datetime.now(timezone.utc)
                                db.session.commit()
                                print(f"✅ 결제 승인 완료 및 DB 업데이트: payment_id={payment_id}, updated_at={payment.updated_at}")
                    else:
                        print(f"⚠️ 승인 요청 실패: {approve_result.get('resultMsg', '알 수 없는 오류')}")
                        # 승인 실패 시 망취소 요청 (예제 참조)
                        if net_cancel_url:
                            try:
                                # netCancelUrl 생성 (idc_name으로)
                                if not net_cancel_url.startswith('http'):
                                    base_cancel_url = "stdpay.inicis.com/api/netCancel"
                                    if idc_name == 'fc':
                                        net_cancel_url = f"https://fc{base_cancel_url}"
                                    elif idc_name == 'ks':
                                        net_cancel_url = f"https://ks{base_cancel_url}"
                                    elif idc_name == 'stg':
                                        net_cancel_url = f"https://stg{base_cancel_url}"
                                    else:
                                        net_cancel_url = f"https://{base_cancel_url}"
                                
                                cancel_response = requests.post(net_cancel_url, data=approve_params, timeout=30)
                                print(f"📋 망취소 요청 완료: {cancel_response.text}")
                            except Exception as cancel_error:
                                print(f"⚠️ 망취소 요청 실패: {str(cancel_error)}")
                            
            except Exception as approve_error:
                print(f"❌ 승인 요청 오류: {str(approve_error)}")
                import traceback
                traceback.print_exc()
                # 승인 요청 실패해도 프론트엔드로 리디렉션 (사용자에게 오류 표시)
        
        # 결제 승인 완료 후 바로 결과 페이지로 리디렉션 (PaymentCallback을 거치지 않음)
        # 프론트엔드 ResultPage에서 결제 완료 여부를 확인하여 문진 제출 처리
        # ⚠️ 이니시스(stdpay.inicis.com)의 Host/Origin을 그대로 사용하면 안 되므로,
        #    환경에 따라 동적으로 결정해야 함 (localhost vs bioheals.kr)
        
        # 환경에 따라 프론트엔드 URL 결정
        # 변수 업데이트 (이미 함수 시작 부분에서 초기화됨)
        origin = request.headers.get('Origin', '')
        referer = request.headers.get('Referer', '')
        host = request.headers.get('Host', '')
        
        # 1. Payment에서 저장된 환경 정보 확인 (결제 초기화 시 저장됨)
        if payment_id:
            payment = db.session.get(Payment, payment_id)
            if payment and payment.payment_data:
                try:
                    payment_data = json.loads(payment.payment_data)
                    if isinstance(payment_data, dict) and 'frontend_url' in payment_data:
                        frontend_url = payment_data['frontend_url']
                        print(f"🔍 Payment에서 환경 정보 로드: {frontend_url}")
                except Exception as e:
                    print(f"⚠️ Payment 환경 정보 파싱 실패: {e}")
                    pass
        
        # 2. Payment에서 환경 정보를 찾지 못한 경우 request.headers 확인
        if not frontend_url:
            # localhost인지 확인
            is_local = 'localhost' in origin.lower() or '127.0.0.1' in origin.lower() or \
                       'localhost' in referer.lower() or '127.0.0.1' in referer.lower() or \
                       'localhost' in host.lower() or '127.0.0.1' in host.lower() or \
                       ':5173' in origin or ':5173' in referer or ':5173' in host
            
            if is_local:
                frontend_url = 'http://localhost:5173'
                print(f"🔍 localhost 환경 감지 (헤더): origin={origin}, referer={referer}, host={host}")
            else:
                # 프로덕션 환경
                frontend_url = os.getenv('FRONTEND_URL', 'https://bioheals.kr')
                print(f"🔍 프로덕션 환경 (기본값): {frontend_url}")
        
        # 3. 최종 fallback
        if not frontend_url:
            frontend_url = os.getenv('FRONTEND_URL', 'http://localhost:5173')
            print(f"⚠️ 환경 정보를 찾을 수 없어 기본값 사용: {frontend_url}")
        
        # URL 파라미터 구성 (결제 완료 플래그 포함)
        params = {
            'payment_success': 'true',
            'payment_id': payment_id or '',
            'order_id': order_id or moid or '',  # order_id를 명시적으로 포함
            'pg_provider': pg_provider,
            'resultCode': result_code,
        }
        
        # URL 파라미터 문자열 생성 (빈 값 제외)
        from urllib.parse import urlencode
        param_string = urlencode({k: v for k, v in params.items() if v})
        redirect_url = f"{frontend_url}/result?{param_string}"
        
        print(f"📋 결제 승인 완료, 결과 페이지로 직접 리디렉션: {redirect_url}")
        print(f"📋 환경 정보: origin={origin}, referer={referer}, host={host}, is_local={is_local}")
        return redirect(redirect_url)
            
    except Exception as e:
        print(f"❌ 결제 콜백 처리 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        # 오류 발생 시에도 Vue.js 앱으로 리디렉션
        # 환경에 따라 동적으로 결정
        
        # payment_id가 없으면 request에서 다시 가져오기 (예외 발생 시)
        if not payment_id:
            payment_id = request.args.get('payment_id') or (request.form.get('payment_id') if request.method == 'POST' else None)
            print(f"📋 예외 처리 중 payment_id 재확인: payment_id={payment_id}")
        
        # order_id도 재확인
        if not order_id:
            if request.method == 'POST':
                order_id = request.form.get('orderNumber') or request.form.get('oid') or request.form.get('MOID')
            else:
                order_id = request.args.get('orderNumber') or request.args.get('oid') or request.args.get('MOID')
            print(f"📋 예외 처리 중 order_id 재확인: order_id={order_id}")
        
        if payment_id:
            try:
                payment = db.session.get(Payment, payment_id)
                if payment and payment.payment_data:
                    payment_data = json.loads(payment.payment_data)
                    if isinstance(payment_data, dict) and 'frontend_url' in payment_data:
                        frontend_url = payment_data['frontend_url']
            except:
                pass
        
        # Payment에서 환경 정보를 찾지 못한 경우 request.headers 확인
        if not frontend_url:
            origin = request.headers.get('Origin', '')
            referer = request.headers.get('Referer', '')
            host = request.headers.get('Host', '')
            is_local = 'localhost' in origin.lower() or '127.0.0.1' in origin.lower() or \
                       'localhost' in referer.lower() or '127.0.0.1' in referer.lower() or \
                       'localhost' in host.lower() or '127.0.0.1' in host.lower() or \
                       ':5173' in origin or ':5173' in referer or ':5173' in host
            
            if is_local:
                frontend_url = 'http://localhost:5173'
            else:
                frontend_url = os.getenv('FRONTEND_URL', 'https://bioheals.kr')
        
        # 최종 fallback
        if not frontend_url:
            frontend_url = os.getenv('FRONTEND_URL', 'http://localhost:5173')
        
        print(f"📋 오류 발생, 오류 페이지로 리디렉션: {frontend_url}/payment/error")
        return redirect(f"{frontend_url}/payment/error")

# 이니시스 결제 창 닫기는 프론트엔드로 직접 리디렉션되므로 Flask 라우트 불필요
# 이니시스는 closeUrl로 직접 프론트엔드(http://localhost:5173/payment/close)로 리디렉션

@app.route('/api/payment/check', methods=['POST'])
def check_payment():
    """결제 상태 확인"""
    try:
        data = request.json
        payment_id = data.get('payment_id')
        order_id = data.get('order_id')
        
        if not payment_id and not order_id:
            return jsonify({
                'success': False,
                'error': '결제 ID 또는 주문번호가 필요합니다.'
            }), 400
        
        if payment_id:
            payment = db.session.get(Payment, payment_id)
        else:
            payment = Payment.query.filter_by(pg_oid=order_id).first()
        
        if not payment:
            return jsonify({
                'success': False,
                'error': '결제 정보를 찾을 수 없습니다.'
            }), 404
        
        return jsonify({
            'success': True,
            'payment': {
                'id': payment.id,
                'status': payment.status,
                'amount': payment.amount,
                'payment_type': payment.payment_type,
                'payment_method': payment.payment_method,
                'created_at': payment.created_at.isoformat() if payment.created_at else None
            }
        })
    except Exception as e:
        print(f"❌ 결제 확인 오류: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'결제 확인 실패: {str(e)}'
        }), 500

@app.route('/api/payment/recent', methods=['GET'])
def get_recent_payment():
    """사용자의 최근 완료된 결제 확인 (월간 결제는 30일 기간 체크)"""
    try:
        # JWT 토큰에서 user_id 추출
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({
                'success': False,
                'error': '인증이 필요합니다.'
            }), 401
        
        token = auth_header.split(' ')[1]
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_id = payload.get('user_id') or payload.get('id')
        except jwt.InvalidTokenError:
            return jsonify({
                'success': False,
                'error': '유효하지 않은 토큰입니다.'
            }), 401
        
        if not user_id:
            return jsonify({
                'success': False,
                'error': '사용자 정보를 찾을 수 없습니다.'
            }), 400
        
        # 환경 구분 로그
        is_test_mode = is_localhost()
        if is_test_mode:
            print(f"🔍 환경: localhost - 결제 체크 진행")
        else:
            print(f"🔍 환경: production - 결제 체크 진행")
        
        # 모든 계정에 대해 정상적으로 결제 여부 확인 (테스트 모드 제거)
        from datetime import datetime, timedelta, timezone
        
        # 1회 결제: 최근 1시간 이내
        one_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
        recent_single_payment = Payment.query.filter(
            Payment.user_id == user_id,
            Payment.status == 'completed',
            Payment.payment_type == 'single',
            Payment.created_at >= one_hour_ago
        ).order_by(Payment.created_at.desc()).first()
        
        # 월간 결제: 최근 30일 이내
        thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
        recent_monthly_payment = Payment.query.filter(
            Payment.user_id == user_id,
            Payment.status == 'completed',
            Payment.payment_type == 'monthly',
            Payment.created_at >= thirty_days_ago
        ).order_by(Payment.created_at.desc()).first()
        
        # 년간 결제: 최근 365일 이내
        three_sixty_five_days_ago = datetime.now(timezone.utc) - timedelta(days=365)
        recent_yearly_payment = Payment.query.filter(
            Payment.user_id == user_id,
            Payment.status == 'completed',
            Payment.payment_type == 'yearly',
            Payment.created_at >= three_sixty_five_days_ago
        ).order_by(Payment.created_at.desc()).first()
        
        # 가장 최근 유효한 결제 확인 (우선순위: yearly > monthly > single)
        recent_payment = None
        if recent_yearly_payment:
            recent_payment = recent_yearly_payment
        elif recent_monthly_payment:
            recent_payment = recent_monthly_payment
        elif recent_single_payment:
            recent_payment = recent_single_payment
        
        if recent_payment:
            # 결제 완료 시간을 기준으로 기간 계산 (status가 'completed'로 변경된 시점)
            # updated_at이 있으면 updated_at 사용, 없으면 created_at 사용
            payment_date = recent_payment.updated_at if recent_payment.updated_at else recent_payment.created_at
            
            # DB에서 가져온 datetime이 timezone-naive일 수 있으므로 timezone-aware로 변환
            if payment_date:
                if payment_date.tzinfo is None:
                    # timezone-naive인 경우 UTC로 가정하고 timezone-aware로 변환
                    payment_date = payment_date.replace(tzinfo=timezone.utc)
            
            # 결제 유형에 따른 기간 만료 확인
            if recent_payment.payment_type == 'monthly':
                # 월간 결제: 결제 완료일 + 30일
                if payment_date:
                    expiry_date = payment_date + timedelta(days=30)
                    now = datetime.now(timezone.utc)
                    is_valid = now < expiry_date
                    
                    print(f"📋 월간 결제 체크: 결제일={payment_date}, 만료일={expiry_date}, 현재={now}, 유효={is_valid}")
                    
                    return jsonify({
                        'success': True,
                        'has_recent_payment': is_valid,
                        'payment': {
                            'id': recent_payment.id,
                            'status': recent_payment.status,
                            'payment_type': recent_payment.payment_type,
                            'created_at': recent_payment.created_at.isoformat() if recent_payment.created_at else None,
                            'updated_at': recent_payment.updated_at.isoformat() if recent_payment.updated_at else None,
                            'expiry_date': expiry_date.isoformat() if payment_date else None,
                            'is_valid': is_valid,
                            'environment': 'localhost' if is_localhost() else 'production'
                        }
                    })
            elif recent_payment.payment_type == 'yearly':
                # 년간 결제: 결제 완료일 + 365일
                if payment_date:
                    # payment_date는 이미 timezone-aware로 변환됨
                    expiry_date = payment_date + timedelta(days=365)
                    now = datetime.now(timezone.utc)
                    is_valid = now < expiry_date
                    
                    print(f"📋 년간 결제 체크: 결제일={payment_date}, 만료일={expiry_date}, 현재={now}, 유효={is_valid}")
                    
                    return jsonify({
                        'success': True,
                        'has_recent_payment': is_valid,
                        'payment': {
                            'id': recent_payment.id,
                            'status': recent_payment.status,
                            'payment_type': recent_payment.payment_type,
                            'created_at': recent_payment.created_at.isoformat() if recent_payment.created_at else None,
                            'updated_at': recent_payment.updated_at.isoformat() if recent_payment.updated_at else None,
                            'expiry_date': expiry_date.isoformat() if payment_date else None,
                            'is_valid': is_valid,
                            'environment': 'localhost' if is_localhost() else 'production'
                        }
                    })
            
            # 1회 결제인 경우: 결제 완료 후 1시간 이내만 유효
            if payment_date:
                # payment_date는 이미 timezone-aware로 변환됨
                one_hour_later = payment_date + timedelta(hours=1)
                now = datetime.now(timezone.utc)
                is_valid = now < one_hour_later
                
                print(f"📋 1회 결제 체크: 결제일={payment_date}, 유효기간 종료={one_hour_later}, 현재={now}, 유효={is_valid}")
                
                return jsonify({
                    'success': True,
                    'has_recent_payment': is_valid,
                    'payment': {
                        'id': recent_payment.id,
                        'status': recent_payment.status,
                        'payment_type': recent_payment.payment_type,
                        'created_at': recent_payment.created_at.isoformat() if recent_payment.created_at else None,
                        'updated_at': recent_payment.updated_at.isoformat() if recent_payment.updated_at else None,
                        'expiry_date': one_hour_later.isoformat() if payment_date else None,
                        'is_valid': is_valid,
                        'environment': 'localhost' if is_localhost() else 'production'
                    }
                })
            else:
                # payment_date가 없으면 유효하지 않음
                return jsonify({
                    'success': True,
                    'has_recent_payment': False,
                    'payment': {
                        'id': recent_payment.id,
                        'status': recent_payment.status,
                        'payment_type': recent_payment.payment_type,
                        'is_valid': False,
                        'environment': 'localhost' if is_localhost() else 'production'
                    }
                })
        else:
            return jsonify({
                'success': True,
                'has_recent_payment': False
            })
    except Exception as e:
        print(f"❌ 최근 결제 확인 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': f'최근 결제 확인 실패: {str(e)}'
        }), 500

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Dr.palette CRM API - 예약 시스템
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# 환자 확인 또는 생성 (CRM용)
@app.route('/api/crm/patients/check-or-create', methods=['POST'])
def check_or_create_patient():
    """이름과 생년월일로 환자 확인 또는 생성"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_type = payload.get('user_type', 'general')
            
            if user_type != 'staff':
                return jsonify({'error': '의료진만 사용할 수 있습니다.'}), 403
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        data = request.json
        name = data.get('name', '').strip()
        birthdate = data.get('birthdate', '').strip()
        
        if not name or not birthdate:
            return jsonify({'error': '이름과 생년월일이 필요합니다.'}), 400
        
        # 이름과 생년월일로 환자 검색
        patient = User.query.filter(
            User.name == name,
            User.birthdate == birthdate
        ).first()
        
        if patient:
            # 기존 환자 반환
            return jsonify({
                'success': True,
                'patient': {
                    'id': patient.id,
                    'name': patient.name,
                    'email': patient.email or '',
                    'phone': patient.phone or '',
                    'birthdate': patient.birthdate or ''
                },
                'is_new': False
            })
        else:
            # 신규 환자 생성
            # 임시 이메일 생성 (이메일은 고유해야 하므로)
            temp_email = f'temp_{"".join(random.choices(string.ascii_lowercase + string.digits, k=8))}@temp.bioheals.kr'
            
            # 이메일 중복 체크
            while User.query.filter_by(email=temp_email).first():
                temp_email = f'temp_{"".join(random.choices(string.ascii_lowercase + string.digits, k=8))}@temp.bioheals.kr'
            
            # 임시 비밀번호 생성 (나중에 변경 가능)
            temp_password = 'temp123!'  # 실제 운영에서는 더 강력한 비밀번호 생성 권장
            
            hashed_pw = bcrypt.generate_password_hash(temp_password).decode('utf-8')
            
            new_patient = User(
                name=name,
                email=temp_email,
                password=hashed_pw,
                birthdate=birthdate,
                user_type='general'
            )
            
            db.session.add(new_patient)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'patient': {
                    'id': new_patient.id,
                    'name': new_patient.name,
                    'email': new_patient.email,
                    'phone': new_patient.phone or '',
                    'birthdate': new_patient.birthdate or ''
                },
                'is_new': True,
                'message': '신규 환자가 등록되었습니다.'
            })
    except Exception as e:
        db.session.rollback()
        print(f"❌ 환자 확인/생성 오류: {str(e)}")
        return jsonify({'error': f'환자 확인/생성 실패: {str(e)}'}), 500

# 의사 목록 조회 (CRM용)
@app.route('/api/crm/doctors', methods=['GET'])
def get_doctors():
    """의사 목록 조회 API (CRM용)"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_type = payload.get('user_type', 'general')
            
            if user_type != 'staff':
                return jsonify({'error': '의료진만 조회할 수 있습니다.'}), 403
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        # 의사 조회 (user_type='staff'이고 role_code가 1인 사용자)
        # role_code 1은 의사, 8은 병원 관리자, 9는 시스템 관리자도 포함 가능
        doctors = User.query.filter(
            User.user_type == 'staff',
            User.role_code.in_([1, 8, 9])  # 의사, 병원 관리자, 시스템 관리자
        ).all()
        
        result = []
        for doctor in doctors:
            result.append({
                'id': doctor.id,
                'name': doctor.name,
                'email': doctor.email or '',
                'department': doctor.department or '',
                'specialty': doctor.specialty or ''
            })
        
        return jsonify({
            'success': True,
            'doctors': result
        })
    except Exception as e:
        print(f"❌ 의사 목록 조회 오류: {str(e)}")
        return jsonify({'error': f'의사 목록 조회 실패: {str(e)}'}), 500

# 환자 검색 (CRM용) - 기존 검색 기능 유지
@app.route('/api/crm/patients/search', methods=['GET'])
def search_patients():
    """환자 검색 API (CRM용)"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_type = payload.get('user_type', 'general')
            
            if user_type != 'staff':
                return jsonify({'error': '의료진만 검색할 수 있습니다.'}), 403
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        search_query = request.args.get('q', '').strip()
        limit = request.args.get('limit', type=int, default=20)
        
        if not search_query or len(search_query) < 2:
            return jsonify({
                'success': True,
                'patients': []
            })
        
        # 이름, 이메일, 전화번호로 검색
        query = User.query.filter(
            or_(
                User.name.like(f'%{search_query}%'),
                User.email.like(f'%{search_query}%'),
                User.phone.like(f'%{search_query}%')
            )
        ).limit(limit)
        
        patients = query.all()
        
        result = []
        for patient in patients:
            result.append({
                'id': patient.id,
                'name': patient.name,
                'email': patient.email,
                'phone': patient.phone or '',
                'birthdate': patient.birthdate or ''
            })
        
        return jsonify({
            'success': True,
            'patients': result
        })
    except Exception as e:
        print(f"❌ 환자 검색 오류: {str(e)}")
        return jsonify({'error': f'환자 검색 실패: {str(e)}'}), 500

# 예약 생성
@app.route('/api/appointments', methods=['POST'])
def create_appointment():
    """예약 생성"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_id = payload['user_id']
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        data = request.json
        patient_id = data.get('patient_id', user_id)  # 기본값: 로그인한 사용자
        doctor_id = data.get('doctor_id')
        doctor_ids = data.get('doctor_ids', [])  # 선택된 의사 ID 배열 (최대 2명)
        department_id = data.get('department_id')
        appointment_date_str = data.get('appointment_date')  # 'YYYY-MM-DD HH:MM:SS'
        appointment_time_str = data.get('appointment_time')  # 'HH:MM:SS'
        reason = data.get('reason')
        notes = data.get('notes')
        reception_type = data.get('reception_type', 'desk')
        
        if not patient_id:
            return jsonify({'error': '환자 ID가 필요합니다.'}), 400
        
        # patient_id가 users 테이블에 존재하는지 확인
        patient = User.query.get(patient_id)
        if not patient:
            return jsonify({'error': f'환자 ID {patient_id}가 존재하지 않습니다.'}), 400
        
        # 임시 의사 ID 목록 (DB 존재 확인 건너뛰기)
        TEMP_DOCTOR_IDS = [365365, 365366]
        
        # doctor_ids 배열이 있으면 첫 번째 의사를 doctor_id로 사용
        if doctor_ids and len(doctor_ids) > 0:
            # doctor_ids 배열의 모든 의사 존재 확인 (임시 ID는 건너뛰기)
            valid_doctor_ids = []
            for did in doctor_ids:
                # 임시 ID는 존재 확인 건너뛰기
                if did in TEMP_DOCTOR_IDS:
                    valid_doctor_ids.append(did)
                    print(f"ℹ️ 임시 의사 ID {did}는 존재 확인을 건너뜁니다.")
                else:
                    doc = User.query.get(did)
                    if doc:
                        valid_doctor_ids.append(did)
                    else:
                        print(f"⚠️ 의사 ID {did}가 존재하지 않습니다. 건너뜁니다.")
            
            # 유효한 의사 ID가 있으면 첫 번째를 doctor_id로 사용
            if valid_doctor_ids:
                doctor_id = valid_doctor_ids[0]
                # doctor_ids도 유효한 것만 사용
                doctor_ids = valid_doctor_ids
            else:
                # 유효한 의사가 없으면 doctor_id와 doctor_ids를 None으로 설정
                doctor_id = None
                doctor_ids = []
        
        # doctor_id가 제공된 경우 존재 확인 (임시 ID는 건너뛰기)
        if doctor_id:
            # 임시 ID는 존재 확인 건너뛰기
            if doctor_id not in TEMP_DOCTOR_IDS:
                doctor = User.query.get(doctor_id)
                if not doctor:
                    print(f"⚠️ 의사 ID {doctor_id}가 존재하지 않습니다. 의사 없이 예약을 생성합니다.")
                    doctor_id = None  # 의사 없이 예약 생성 가능하도록
        
        # department_id가 제공된 경우 존재 확인
        if department_id:
            department = Department.query.get(department_id)
            if not department:
                return jsonify({'error': f'진료과 ID {department_id}가 존재하지 않습니다.'}), 400
        
        if not appointment_date_str or not appointment_time_str:
            return jsonify({'error': '예약 날짜와 시간이 필요합니다.'}), 400
        
        # 날짜/시간 파싱 (다양한 형식 지원)
        try:
            # 날짜 형식 시도: 'YYYY-MM-DD HH:MM:SS' 또는 'YYYY-MM-DDTHH:MM:SS'
            if 'T' in appointment_date_str:
                appointment_date = datetime.fromisoformat(appointment_date_str.replace('Z', '+00:00'))
            else:
                appointment_date = datetime.strptime(appointment_date_str, '%Y-%m-%d %H:%M:%S')
        except ValueError as e:
            print(f"❌ 날짜 파싱 오류: {appointment_date_str}, 오류: {str(e)}")
            return jsonify({'error': f'날짜 형식이 올바르지 않습니다: {appointment_date_str}'}), 400
        
        try:
            # 시간 형식 시도: 'HH:MM:SS' 또는 'HH:MM'
            if len(appointment_time_str.split(':')) == 2:
                appointment_time = datetime.strptime(appointment_time_str, '%H:%M').time()
            else:
                appointment_time = datetime.strptime(appointment_time_str, '%H:%M:%S').time()
        except ValueError as e:
            print(f"❌ 시간 파싱 오류: {appointment_time_str}, 오류: {str(e)}")
            return jsonify({'error': f'시간 형식이 올바르지 않습니다: {appointment_time_str}'}), 400
        
        print(f"📋 예약 생성 요청: patient_id={patient_id}, doctor_id={doctor_id}, department_id={department_id}, date={appointment_date}, time={appointment_time}")
        
        # notes에 선택된 모든 의사 ID 추가 (2명 선택 시)
        if doctor_ids and len(doctor_ids) > 1:
            additional_doctors = ', '.join([str(did) for did in doctor_ids[1:]])
            if notes:
                notes = f"{notes}\n[추가 담당의사 ID: {additional_doctors}]"
            else:
                notes = f"[추가 담당의사 ID: {additional_doctors}]"
        
        # 예약 객체 생성 전 최종 검증
        print(f"📋 예약 데이터 검증:")
        print(f"  - patient_id: {patient_id} (타입: {type(patient_id)})")
        print(f"  - doctor_id: {doctor_id} (타입: {type(doctor_id)})")
        print(f"  - department_id: {department_id} (타입: {type(department_id)})")
        print(f"  - appointment_date: {appointment_date} (타입: {type(appointment_date)})")
        print(f"  - appointment_time: {appointment_time} (타입: {type(appointment_time)})")
        print(f"  - reason: {reason}")
        print(f"  - notes: {notes}")
        print(f"  - reception_type: {reception_type}")
        
        appointment = Appointment(
            patient_id=patient_id,
            doctor_id=doctor_id,
            department_id=department_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            reason=reason,
            notes=notes,
            reception_type=reception_type,
            status='scheduled'
        )
        
        try:
            db.session.add(appointment)
            db.session.commit()
            print(f"✅ 예약 생성 성공: appointment_id={appointment.id}")
        except Exception as db_error:
            db.session.rollback()
            print(f"❌ DB 저장 오류: {str(db_error)}")
            import traceback
            traceback.print_exc()
            raise db_error
        
        return jsonify({
            'success': True,
            'appointment': {
                'id': appointment.id,
                'patient_id': appointment.patient_id,
                'doctor_id': appointment.doctor_id,
                'department_id': appointment.department_id,
                'appointment_date': appointment_date_str,
                'appointment_time': appointment_time_str,
                'status': appointment.status,
                'reason': appointment.reason,
                'reception_type': appointment.reception_type
            }
        }), 201
    except ValueError as e:
        db.session.rollback()
        print(f"❌ 예약 생성 오류 (ValueError): {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'예약 생성 실패: {str(e)}'}), 400
    except Exception as e:
        db.session.rollback()
        print(f"❌ 예약 생성 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'예약 생성 실패: {str(e)}'}), 500

# 예약 목록 조회
@app.route('/api/appointments', methods=['GET'])
def get_appointments():
    """예약 목록 조회"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_id = payload['user_id']
            user_type = payload.get('user_type', 'general')
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        # 쿼리 파라미터
        patient_id = request.args.get('patient_id', type=int)
        doctor_id = request.args.get('doctor_id', type=int)
        department_id = request.args.get('department_id', type=int)
        status = request.args.get('status')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # 쿼리 빌드
        query = Appointment.query
        
        # 권한에 따라 필터링
        if user_type == 'general':
            # 일반 사용자는 자신의 예약만 조회
            query = query.filter(Appointment.patient_id == user_id)
        elif user_type == 'staff':
            # 의료진은 자신이 담당하는 예약 조회 (doctor_id가 있는 경우)
            if doctor_id:
                query = query.filter(Appointment.doctor_id == doctor_id)
            elif patient_id:
                query = query.filter(Appointment.patient_id == patient_id)
        else:
            # 관리자는 모든 예약 조회 가능
            if patient_id:
                query = query.filter(Appointment.patient_id == patient_id)
            if doctor_id:
                query = query.filter(Appointment.doctor_id == doctor_id)
        
        if department_id:
            query = query.filter(Appointment.department_id == department_id)
        if status:
            query = query.filter(Appointment.status == status)
        if start_date:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(Appointment.appointment_date >= start_dt)
        if end_date:
            end_dt = datetime.strptime(end_date + ' 23:59:59', '%Y-%m-%d %H:%M:%S')
            query = query.filter(Appointment.appointment_date <= end_dt)
        
        # 정렬 (예약일시 오름차순)
        query = query.order_by(Appointment.appointment_date.asc())
        
        appointments = query.all()
        
        result = []
        for apt in appointments:
            patient = User.query.get(apt.patient_id)
            doctor = User.query.get(apt.doctor_id) if apt.doctor_id else None
            department = Department.query.get(apt.department_id) if apt.department_id else None
            
            result.append({
                'id': apt.id,
                'patient_id': apt.patient_id,
                'patient_name': patient.name if patient else None,
                'doctor_id': apt.doctor_id,
                'doctor_name': doctor.name if doctor else None,
                'department_id': apt.department_id,
                'department_name': department.name if department else None,
                'appointment_date': apt.appointment_date.strftime('%Y-%m-%d %H:%M:%S') if apt.appointment_date else None,
                'appointment_time': apt.appointment_time.strftime('%H:%M:%S') if apt.appointment_time else None,
                'status': apt.status,
                'reason': apt.reason,
                'notes': apt.notes,
                'reception_type': apt.reception_type,
                'created_at': apt.created_at.isoformat() if apt.created_at else None
            })
        
        return jsonify({
            'success': True,
            'appointments': result,
            'total': len(result)
        })
    except Exception as e:
        print(f"❌ 예약 목록 조회 오류: {str(e)}")
        return jsonify({'error': f'예약 목록 조회 실패: {str(e)}'}), 500

# 예약 수정
@app.route('/api/appointments/<int:appointment_id>', methods=['PUT'])
def update_appointment(appointment_id):
    """예약 수정"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_id = payload['user_id']
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': '예약을 찾을 수 없습니다.'}), 404
        
        data = request.json
        
        if 'appointment_date' in data:
            appointment.appointment_date = datetime.strptime(data['appointment_date'], '%Y-%m-%d %H:%M:%S')
        if 'appointment_time' in data:
            appointment.appointment_time = datetime.strptime(data['appointment_time'], '%H:%M:%S').time()
        if 'doctor_id' in data:
            appointment.doctor_id = data['doctor_id']
        if 'department_id' in data:
            appointment.department_id = data['department_id']
        if 'status' in data:
            appointment.status = data['status']
        if 'reason' in data:
            appointment.reason = data['reason']
        if 'notes' in data:
            appointment.notes = data['notes']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'appointment': {
                'id': appointment.id,
                'status': appointment.status
            }
        })
    except Exception as e:
        db.session.rollback()
        print(f"❌ 예약 수정 오류: {str(e)}")
        return jsonify({'error': f'예약 수정 실패: {str(e)}'}), 500

# 예약 취소
@app.route('/api/appointments/<int:appointment_id>/cancel', methods=['POST'])
def cancel_appointment(appointment_id):
    """예약 취소"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_id = payload['user_id']
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': '예약을 찾을 수 없습니다.'}), 404
        
        appointment.status = 'cancelled'
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '예약이 취소되었습니다.'
        })
    except Exception as e:
        db.session.rollback()
        print(f"❌ 예약 취소 오류: {str(e)}")
        return jsonify({'error': f'예약 취소 실패: {str(e)}'}), 500

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Dr.palette CRM API - 진료 기록 (EMR)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# 진료 기록 생성
@app.route('/api/medical-records', methods=['POST'])
def create_medical_record():
    """진료 기록 생성"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            doctor_id = payload['user_id']
            user_type = payload.get('user_type', 'general')
            
            if user_type != 'staff':
                return jsonify({'error': '의료진만 진료 기록을 작성할 수 있습니다.'}), 403
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        data = request.json
        patient_id = data.get('patient_id')
        appointment_id = data.get('appointment_id')
        visit_date_str = data.get('visit_date')  # 'YYYY-MM-DD HH:MM:SS'
        chief_complaint = data.get('chief_complaint')
        present_illness = data.get('present_illness')
        past_history = data.get('past_history')
        physical_examination = data.get('physical_examination')
        diagnosis = data.get('diagnosis')
        diagnosis_code = data.get('diagnosis_code')
        treatment = data.get('treatment')
        prescription = data.get('prescription')
        instructions = data.get('instructions')
        notes = data.get('notes')
        total_amount = data.get('total_amount', 0)
        insurance_amount = data.get('insurance_amount', 0)
        patient_amount = data.get('patient_amount', 0)
        
        if not patient_id:
            return jsonify({'error': '환자 ID가 필요합니다.'}), 400
        
        visit_date = datetime.strptime(visit_date_str, '%Y-%m-%d %H:%M:%S') if visit_date_str else datetime.now()
        
        medical_record = MedicalRecord(
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_id=appointment_id,
            visit_date=visit_date,
            chief_complaint=chief_complaint,
            present_illness=present_illness,
            past_history=past_history,
            physical_examination=physical_examination,
            diagnosis=diagnosis,
            diagnosis_code=diagnosis_code,
            treatment=treatment,
            prescription=prescription,
            instructions=instructions,
            notes=notes,
            total_amount=total_amount,
            insurance_amount=insurance_amount,
            patient_amount=patient_amount
        )
        
        db.session.add(medical_record)
        
        # 예약 상태 업데이트
        if appointment_id:
            appointment = Appointment.query.get(appointment_id)
            if appointment:
                appointment.status = 'completed'
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'medical_record': {
                'id': medical_record.id,
                'patient_id': medical_record.patient_id,
                'doctor_id': medical_record.doctor_id,
                'visit_date': visit_date_str
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        print(f"❌ 진료 기록 생성 오류: {str(e)}")
        return jsonify({'error': f'진료 기록 생성 실패: {str(e)}'}), 500

# 진료 기록 목록 조회
@app.route('/api/medical-records', methods=['GET'])
def get_medical_records():
    """진료 기록 목록 조회"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_id = payload['user_id']
            user_type = payload.get('user_type', 'general')
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        patient_id = request.args.get('patient_id', type=int)
        doctor_id = request.args.get('doctor_id', type=int)
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        query = MedicalRecord.query
        
        # 권한에 따라 필터링
        if user_type == 'general':
            # 일반 사용자는 자신의 진료 기록만 조회
            query = query.filter(MedicalRecord.patient_id == user_id)
        elif user_type == 'staff':
            # 의료진은 자신이 담당한 진료 기록 조회
            if doctor_id and doctor_id == user_id:
                query = query.filter(MedicalRecord.doctor_id == doctor_id)
            elif patient_id:
                query = query.filter(MedicalRecord.patient_id == patient_id)
        else:
            if patient_id:
                query = query.filter(MedicalRecord.patient_id == patient_id)
            if doctor_id:
                query = query.filter(MedicalRecord.doctor_id == doctor_id)
        
        if start_date:
            start_dt = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(MedicalRecord.visit_date >= start_dt)
        if end_date:
            end_dt = datetime.strptime(end_date + ' 23:59:59', '%Y-%m-%d %H:%M:%S')
            query = query.filter(MedicalRecord.visit_date <= end_dt)
        
        query = query.order_by(MedicalRecord.visit_date.desc())
        
        records = query.all()
        
        result = []
        for record in records:
            patient = User.query.get(record.patient_id)
            doctor = User.query.get(record.doctor_id)
            
            result.append({
                'id': record.id,
                'patient_id': record.patient_id,
                'patient_name': patient.name if patient else None,
                'doctor_id': record.doctor_id,
                'doctor_name': doctor.name if doctor else None,
                'visit_date': record.visit_date.strftime('%Y-%m-%d %H:%M:%S') if record.visit_date else None,
                'chief_complaint': record.chief_complaint,
                'diagnosis': record.diagnosis,
                'diagnosis_code': record.diagnosis_code,
                'total_amount': record.total_amount,
                'patient_amount': record.patient_amount
            })
        
        return jsonify({
            'success': True,
            'medical_records': result,
            'total': len(result)
        })
    except Exception as e:
        print(f"❌ 진료 기록 목록 조회 오류: {str(e)}")
        return jsonify({'error': f'진료 기록 목록 조회 실패: {str(e)}'}), 500

# 진료 기록 상세 조회
@app.route('/api/medical-records/<int:record_id>', methods=['GET'])
def get_medical_record(record_id):
    """진료 기록 상세 조회"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_id = payload['user_id']
            user_type = payload.get('user_type', 'general')
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        record = MedicalRecord.query.get(record_id)
        if not record:
            return jsonify({'error': '진료 기록을 찾을 수 없습니다.'}), 404
        
        # 권한 확인
        if user_type == 'general' and record.patient_id != user_id:
            return jsonify({'error': '권한이 없습니다.'}), 403
        
        patient = User.query.get(record.patient_id)
        doctor = User.query.get(record.doctor_id)
        
        # 관련 이미지 조회
        images = MedicalImage.query.filter_by(medical_record_id=record_id).all()
        
        return jsonify({
            'success': True,
            'medical_record': {
                'id': record.id,
                'patient_id': record.patient_id,
                'patient_name': patient.name if patient else None,
                'doctor_id': record.doctor_id,
                'doctor_name': doctor.name if doctor else None,
                'visit_date': record.visit_date.strftime('%Y-%m-%d %H:%M:%S') if record.visit_date else None,
                'chief_complaint': record.chief_complaint,
                'present_illness': record.present_illness,
                'past_history': record.past_history,
                'physical_examination': record.physical_examination,
                'diagnosis': record.diagnosis,
                'diagnosis_code': record.diagnosis_code,
                'treatment': record.treatment,
                'prescription': record.prescription,
                'instructions': record.instructions,
                'notes': record.notes,
                'total_amount': record.total_amount,
                'insurance_amount': record.insurance_amount,
                'patient_amount': record.patient_amount,
                'images': [{
                    'id': img.id,
                    'file_path': img.file_path,
                    'file_name': img.file_name,
                    'image_type': img.image_type,
                    'description': img.description
                } for img in images]
            }
        })
    except Exception as e:
        print(f"❌ 진료 기록 조회 오류: {str(e)}")
        return jsonify({'error': f'진료 기록 조회 실패: {str(e)}'}), 500

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Dr.palette CRM API - 의료 이미지
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# 의료 이미지 업로드 (모바일/태블릿용) - CRM용
@app.route('/api/medical-images', methods=['POST'])
def upload_crm_medical_image():
    """의료 이미지 업로드 (모바일/태블릿용) - CRM용"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_id = payload['user_id']
            user_type = payload.get('user_type', 'general')
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        if 'file' not in request.files:
            return jsonify({'error': '파일이 없습니다.'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '파일명이 없습니다.'}), 400
        
        patient_id = request.form.get('patient_id', user_id if user_type == 'general' else None)
        medical_record_id = request.form.get('medical_record_id', type=int)
        image_type = request.form.get('image_type', 'photo')
        description = request.form.get('description', '')
        uploaded_via = request.form.get('uploaded_via', 'mobile')
        
        if not patient_id:
            return jsonify({'error': '환자 ID가 필요합니다.'}), 400
        
        # 파일 저장 디렉토리
        medical_images_dir = os.path.join(os.path.dirname(__file__), 'medical_images', str(patient_id))
        os.makedirs(medical_images_dir, exist_ok=True)
        
        # 파일명 생성 (타임스탬프 + 원본 파일명)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = secure_filename(file.filename)
        file_ext = os.path.splitext(filename)[1]
        saved_filename = f"{timestamp}_{filename}"
        file_path = os.path.join(medical_images_dir, saved_filename)
        
        # 파일 저장
        file.save(file_path)
        file_size = os.path.getsize(file_path)
        
        # DB 저장
        medical_image = MedicalImage(
            patient_id=patient_id,
            doctor_id=user_id if user_type == 'staff' else None,
            medical_record_id=medical_record_id,
            image_type=image_type,
            file_path=file_path,
            file_name=filename,
            file_size=file_size,
            description=description,
            uploaded_via=uploaded_via
        )
        
        db.session.add(medical_image)
        db.session.commit()
        
        # URL 생성 (static 파일 서빙용)
        image_url = f"/medical-images/{patient_id}/{saved_filename}"
        
        return jsonify({
            'success': True,
            'medical_image': {
                'id': medical_image.id,
                'patient_id': medical_image.patient_id,
                'file_path': image_url,
                'file_name': filename,
                'image_type': image_type,
                'description': description
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        print(f"❌ 의료 이미지 업로드 오류: {str(e)}")
        return jsonify({'error': f'의료 이미지 업로드 실패: {str(e)}'}), 500

# 의료 이미지 목록 조회
@app.route('/api/medical-images', methods=['GET'])
def get_medical_images():
    """의료 이미지 목록 조회"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_id = payload['user_id']
            user_type = payload.get('user_type', 'general')
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        patient_id = request.args.get('patient_id', type=int)
        medical_record_id = request.args.get('medical_record_id', type=int)
        
        query = MedicalImage.query
        
        if user_type == 'general':
            query = query.filter(MedicalImage.patient_id == user_id)
        else:
            if patient_id:
                query = query.filter(MedicalImage.patient_id == patient_id)
        
        if medical_record_id:
            query = query.filter(MedicalImage.medical_record_id == medical_record_id)
        
        query = query.order_by(MedicalImage.created_at.desc())
        
        images = query.all()
        
        result = []
        for img in images:
            # 파일 경로를 URL로 변환
            relative_path = img.file_path.replace(os.path.dirname(__file__) + os.sep, '').replace('\\', '/')
            image_url = f"/{relative_path}"
            
            result.append({
                'id': img.id,
                'patient_id': img.patient_id,
                'file_path': image_url,
                'file_name': img.file_name,
                'image_type': img.image_type,
                'description': img.description,
                'uploaded_via': img.uploaded_via,
                'created_at': img.created_at.isoformat() if img.created_at else None
            })
        
        return jsonify({
            'success': True,
            'medical_images': result,
            'total': len(result)
        })
    except Exception as e:
        print(f"❌ 의료 이미지 목록 조회 오류: {str(e)}")
        return jsonify({'error': f'의료 이미지 목록 조회 실패: {str(e)}'}), 500

# 의료 이미지 서빙
@app.route('/medical-images/<int:patient_id>/<path:filename>')
def serve_medical_image(patient_id, filename):
    """의료 이미지 파일 서빙"""
    try:
        medical_images_dir = os.path.join(os.path.dirname(__file__), 'medical_images', str(patient_id))
        return send_from_directory(medical_images_dir, filename)
    except:
        return jsonify({'error': '이미지를 찾을 수 없습니다.'}), 404

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Dr.palette CRM API - 통계/리포트
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# 월간 리포트
@app.route('/api/statistics/monthly-report', methods=['GET'])
def get_monthly_report():
    """월간 리포트 조회"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_type = payload.get('user_type', 'general')
            
            if user_type != 'staff':
                return jsonify({'error': '의료진만 조회할 수 있습니다.'}), 403
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        year = request.args.get('year', type=int, default=datetime.now().year)
        month = request.args.get('month', type=int, default=datetime.now().month)
        
        # 해당 월의 시작일/종료일
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)
        
        # 총 예약 수
        total_appointments = Appointment.query.filter(
            Appointment.appointment_date >= start_date,
            Appointment.appointment_date < end_date
        ).count()
        
        # 완료된 예약 수
        completed_appointments = Appointment.query.filter(
            Appointment.appointment_date >= start_date,
            Appointment.appointment_date < end_date,
            Appointment.status == 'completed'
        ).count()
        
        # 총 진료 기록 수
        total_records = MedicalRecord.query.filter(
            MedicalRecord.visit_date >= start_date,
            MedicalRecord.visit_date < end_date
        ).count()
        
        # 총 매출 (진료 기록의 총 금액 합계)
        revenue_result = db.session.query(db.func.sum(MedicalRecord.total_amount)).filter(
            MedicalRecord.visit_date >= start_date,
            MedicalRecord.visit_date < end_date
        ).scalar()
        total_revenue = revenue_result or 0
        
        # 본인부담금 합계
        patient_amount_result = db.session.query(db.func.sum(MedicalRecord.patient_amount)).filter(
            MedicalRecord.visit_date >= start_date,
            MedicalRecord.visit_date < end_date
        ).scalar()
        total_patient_amount = patient_amount_result or 0
        
        return jsonify({
            'success': True,
            'monthly_report': {
                'year': year,
                'month': month,
                'total_appointments': total_appointments,
                'completed_appointments': completed_appointments,
                'total_records': total_records,
                'total_revenue': total_revenue,
                'total_patient_amount': total_patient_amount
            }
        })
    except Exception as e:
        print(f"❌ 월간 리포트 조회 오류: {str(e)}")
        return jsonify({'error': f'월간 리포트 조회 실패: {str(e)}'}), 500

# 담당의별 매출 현황
@app.route('/api/statistics/doctor-revenue', methods=['GET'])
def get_doctor_revenue():
    """담당의별 매출 현황"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_type = payload.get('user_type', 'general')
            
            if user_type != 'staff':
                return jsonify({'error': '의료진만 조회할 수 있습니다.'}), 403
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        year = request.args.get('year', type=int, default=datetime.now().year)
        month = request.args.get('month', type=int, default=datetime.now().month)
        
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)
        
        # 담당의별 매출 집계
        from sqlalchemy import func
        
        results = db.session.query(
            MedicalRecord.doctor_id,
            User.name,
            func.count(MedicalRecord.id).label('record_count'),
            func.sum(MedicalRecord.total_amount).label('total_revenue'),
            func.sum(MedicalRecord.patient_amount).label('patient_amount')
        ).join(
            User, MedicalRecord.doctor_id == User.id
        ).filter(
            MedicalRecord.visit_date >= start_date,
            MedicalRecord.visit_date < end_date
        ).group_by(
            MedicalRecord.doctor_id, User.name
        ).all()
        
        doctor_revenue = []
        for result in results:
            doctor_revenue.append({
                'doctor_id': result.doctor_id,
                'doctor_name': result.name,
                'record_count': result.record_count,
                'total_revenue': result.total_revenue or 0,
                'patient_amount': result.patient_amount or 0
            })
        
        return jsonify({
            'success': True,
            'doctor_revenue': doctor_revenue
        })
    except Exception as e:
        print(f"❌ 담당의별 매출 현황 조회 오류: {str(e)}")
        return jsonify({'error': f'담당의별 매출 현황 조회 실패: {str(e)}'}), 500

# 상병코드별 현황
@app.route('/api/statistics/diagnosis-stats', methods=['GET'])
def get_diagnosis_stats():
    """상병코드별 현황"""
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'error': '인증이 필요합니다.'}), 401
        
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            user_type = payload.get('user_type', 'general')
            
            if user_type != 'staff':
                return jsonify({'error': '의료진만 조회할 수 있습니다.'}), 403
        except:
            return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
        
        year = request.args.get('year', type=int, default=datetime.now().year)
        month = request.args.get('month', type=int, default=datetime.now().month)
        
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)
        
        # 상병코드별 집계
        from sqlalchemy import func
        
        results = db.session.query(
            MedicalRecord.diagnosis_code,
            MedicalRecord.diagnosis,
            func.count(MedicalRecord.id).label('count')
        ).filter(
            MedicalRecord.visit_date >= start_date,
            MedicalRecord.visit_date < end_date,
            MedicalRecord.diagnosis_code.isnot(None)
        ).group_by(
            MedicalRecord.diagnosis_code, MedicalRecord.diagnosis
        ).order_by(
            func.count(MedicalRecord.id).desc()
        ).limit(20).all()
        
        diagnosis_stats = []
        for result in results:
            diagnosis_stats.append({
                'diagnosis_code': result.diagnosis_code,
                'diagnosis': result.diagnosis,
                'count': result.count
            })
        
        return jsonify({
            'success': True,
            'diagnosis_stats': diagnosis_stats
        })
    except Exception as e:
        print(f"❌ 상병코드별 현황 조회 오류: {str(e)}")
        return jsonify({'error': f'상병코드별 현황 조회 실패: {str(e)}'}), 500

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 건강검진 결과서 OCR 처리
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def detect_file_type(file_bytes):
    """파일 시그니처(매직 넘버)로 실제 파일 형식 감지"""
    if not file_bytes or len(file_bytes) < 2:
        return None

    # PDF: %PDF (처음 4바이트 확인)
    if len(file_bytes) >= 4 and file_bytes[:4] == b'%PDF':
        return '.pdf'

    # JPEG: FF D8 (처음 2바이트 확인)
    if len(file_bytes) >= 2 and file_bytes[:2] == b'\xFF\xD8':
        return '.jpg'

    # PNG: 89 50 4E 47 (처음 4바이트 확인)
    if len(file_bytes) >= 4 and file_bytes[:4] == b'\x89PNG':
        return '.png'

    # WebP: RIFF....WEBP (처음 4바이트 RIFF, 8-12바이트 WEBP)
    if len(file_bytes) >= 12 and file_bytes[:4] == b'RIFF' and file_bytes[8:12] == b'WEBP':
        return '.webp'

    # DICOM: 128 byte preamble + "DICM" (바이트 128-131에 DICM)
    if len(file_bytes) >= 132 and file_bytes[128:132] == b'DICM':
        return '.dcm'

    return None

def extract_text_from_image(file_bytes, file_extension):
    """이미지 또는 PDF에서 텍스트 추출 (PaddleOCR 사용 - 한글/영어/특수문자 최적화)"""
    if not OCR_AVAILABLE:
        raise Exception("PaddleOCR이 설치되지 않았습니다. pip install paddleocr로 설치해주세요.")
    
    try:
        ocr = get_paddleocr_reader()
        
        if file_extension.lower() == '.pdf':
            # PDF를 이미지로 변환 후 OCR
            try:
                # Poppler가 PATH에 있으면 자동으로 사용됨
                # DPI를 낮춰서 메모리 사용량 감소 및 처리 속도 향상
                # 프로덕션 환경에서는 메모리 제약이 있으므로 DPI를 더 낮춤
                dpi = 150 if not is_localhost() else 300  # 프로덕션: 150dpi, localhost: 300dpi
                
                # PDF를 페이지별로 처리하여 메모리 사용량 최소화
                # 전체 PDF를 한 번에 변환하되, 페이지별로 처리하고 즉시 메모리 해제
                text = ""
                
                # 전체 PDF를 이미지로 변환 (메모리 절약을 위해 DPI 낮춤)
                try:
                    images = convert_from_bytes(file_bytes, dpi=dpi)
                except Exception as convert_error:
                    # convert_from_bytes 실패 시 더 낮은 DPI로 재시도
                    print(f"⚠️ PDF 변환 실패 (DPI {dpi}), 100 DPI로 재시도: {str(convert_error)}")
                    dpi = 100
                    images = convert_from_bytes(file_bytes, dpi=dpi)
                
                if not images or len(images) == 0:
                    raise Exception("PDF 페이지를 읽을 수 없습니다.")
                
                print(f"📄 PDF 페이지 수: {len(images)}")
                sys.stdout.flush()
                
                # 페이지별로 처리하여 메모리 사용량 최소화
                # 최대 페이지 수 제한 (메모리 보호)
                max_pages = 50
                if len(images) > max_pages:
                    print(f"⚠️ PDF 페이지 수가 {max_pages}개를 초과합니다. 처음 {max_pages}개 페이지만 처리합니다.")
                    images = images[:max_pages]
                
                for page_num, image in enumerate(images, 1):
                    try:
                        print(f"📖 페이지 {page_num}/{len(images)} OCR 처리 중...")
                        sys.stdout.flush()
                        
                        # 이미지 크기 제한 (메모리 절약)
                        max_size = 2000  # 최대 너비/높이
                        if image.width > max_size or image.height > max_size:
                            ratio = min(max_size / image.width, max_size / image.height)
                            new_width = int(image.width * ratio)
                            new_height = int(image.height * ratio)
                            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                            print(f"📐 이미지 리사이즈: {image.width}x{image.height}")
                            sys.stdout.flush()
                        
                        # PaddleOCR로 텍스트 추출 (한글/영어/특수문자 최적화)
                        img_array = np.array(image)
                        
                        # 메모리 해제 (이미지 객체)
                        del image
                        images = None
                    
                        # 이미지 형식 확인 및 변환 (RGB로 통일)
                        if len(img_array.shape) == 2:
                            # 그레이스케일인 경우 RGB로 변환
                            img_array = np.stack([img_array] * 3, axis=-1)
                        elif len(img_array.shape) == 3 and img_array.shape[2] == 4:
                            # RGBA인 경우 RGB로 변환
                            img_array = img_array[:, :, :3]
                        elif len(img_array.shape) == 3 and img_array.shape[2] != 3:
                            # 예상치 못한 채널 수인 경우 RGB로 변환 시도
                            img_array = img_array[:, :, :3] if img_array.shape[2] > 3 else img_array
                        
                        # predict 메서드 사용 (최신 버전 권장)
                        results = None
                        try:
                            results = ocr.predict(img_array)
                        except (AttributeError, TypeError, IndexError, ValueError) as e:
                            # predict가 없거나 실패한 경우 ocr 메서드 사용
                            print(f"⚠️ predict 메서드 실패, ocr 메서드로 폴백: {str(e)}")
                            results = ocr.ocr(img_array)
                        
                        # 메모리 해제 (img_array)
                        del img_array
                        
                        page_text_lines = []
                        # PaddleOCR 결과 처리
                        if results:
                            # 디버깅: 결과 구조 확인 (첫 페이지만)
                            if page_num == 1:
                                print(f"🔍 [디버깅] results 타입: {type(results)}, 길이: {len(results) if isinstance(results, (list, tuple)) else 'N/A'}")
                            
                            # results가 리스트인 경우
                            if isinstance(results, list) and len(results) > 0:
                                result_obj = results[0]
                                
                                # 디버깅: result_obj 구조 확인 (첫 페이지만)
                                if page_num == 1:
                                    print(f"🔍 [디버깅] result_obj 타입: {type(result_obj)}")
                                    if hasattr(result_obj, 'keys'):
                                        print(f"🔍 [디버깅] result_obj keys: {list(result_obj.keys()) if hasattr(result_obj, 'keys') else 'N/A'}")
                                
                                # OCRResult 객체가 딕셔너리처럼 동작하는 경우
                                if hasattr(result_obj, 'keys') and hasattr(result_obj, 'get'):
                                    # 'rec_texts' 키 확인
                                    rec_texts = result_obj.get('rec_texts', None)
                                    if rec_texts and isinstance(rec_texts, list):
                                        page_text_lines.extend([str(t).strip() for t in rec_texts if t and str(t).strip()])
                                        if page_num == 1:
                                            print(f"🔍 [디버깅] rec_texts에서 {len(page_text_lines)}개 텍스트 추출")
                                    
                                    # 'text' 키 확인
                                    if not page_text_lines:
                                        text_value = result_obj.get('text', None)
                                        if text_value:
                                            if isinstance(text_value, list):
                                                page_text_lines.extend([str(t).strip() for t in text_value if t and str(t).strip()])
                                            elif isinstance(text_value, str) and text_value.strip():
                                                page_text_lines.append(text_value.strip())
                                    
                                    # 'json' 메서드로 JSON 변환 시도
                                    if not page_text_lines and hasattr(result_obj, 'json'):
                                        try:
                                            json_data = result_obj.json()
                                            if isinstance(json_data, dict):
                                                # JSON에서 텍스트 추출
                                                if 'rec_texts' in json_data:
                                                    rec_texts = json_data['rec_texts']
                                                    if isinstance(rec_texts, list):
                                                        page_text_lines.extend([str(t).strip() for t in rec_texts if t and str(t).strip()])
                                        except Exception as e:
                                            pass
                                
                                # rec_texts 속성 확인 (직접 접근)
                                if not page_text_lines and hasattr(result_obj, 'rec_texts'):
                                    rec_texts = getattr(result_obj, 'rec_texts', None)
                                    if rec_texts and isinstance(rec_texts, list):
                                        page_text_lines.extend([str(t).strip() for t in rec_texts if t and str(t).strip()])
                                
                                # rec_text 속성 확인 (단수형)
                                if not page_text_lines and hasattr(result_obj, 'rec_text'):
                                    rec_text = getattr(result_obj, 'rec_text', None)
                                    if rec_text:
                                        if isinstance(rec_text, list):
                                            page_text_lines.extend([str(t).strip() for t in rec_text if t and str(t).strip()])
                                        elif isinstance(rec_text, str) and rec_text.strip():
                                            page_text_lines.append(rec_text.strip())
                                
                                # text 속성 확인
                                if not page_text_lines and hasattr(result_obj, 'text'):
                                    text_attr = getattr(result_obj, 'text', None)
                                    if text_attr:
                                        if isinstance(text_attr, list):
                                            page_text_lines.extend([str(t).strip() for t in text_attr if t and str(t).strip()])
                                        elif isinstance(text_attr, str) and text_attr.strip():
                                            page_text_lines.append(text_attr.strip())
                                
                                # str 메서드로 문자열 변환 시도
                                if not page_text_lines and hasattr(result_obj, 'str'):
                                    try:
                                        str_result = result_obj.str()
                                        if str_result and isinstance(str_result, str) and len(str_result.strip()) > 0:
                                            # 문자열에서 텍스트 라인 추출
                                            lines = [line.strip() for line in str_result.split('\n') if line.strip()]
                                            page_text_lines.extend(lines)
                                    except Exception as e:
                                        pass
                                
                                # 리스트 구조인 경우 (기존 ocr 메서드 결과)
                                if not page_text_lines and isinstance(result_obj, list):
                                    for line_info in result_obj:
                                        if line_info and isinstance(line_info, list) and len(line_info) >= 2:
                                            try:
                                                # line_info[1]은 [텍스트, 신뢰도] 형태
                                                text_info = line_info[1]
                                                if isinstance(text_info, list) and len(text_info) > 0:
                                                    detected_text = text_info[0]
                                                    if detected_text and isinstance(detected_text, str):
                                                        text_clean = detected_text.strip()
                                                        if text_clean:
                                                            page_text_lines.append(text_clean)
                                            except (IndexError, TypeError, AttributeError) as e:
                                                continue
                                
                                # 모든 키를 순회하며 텍스트 찾기 (마지막 시도)
                                if not page_text_lines and hasattr(result_obj, 'keys'):
                                    try:
                                        for key in result_obj.keys():
                                            value = result_obj.get(key, None)
                                            if value and isinstance(value, list) and len(value) > 0:
                                                # 리스트의 첫 번째 항목이 문자열인지 확인
                                                if isinstance(value[0], str):
                                                    page_text_lines.extend([str(t).strip() for t in value if t and str(t).strip()])
                                                    break
                                    except Exception as e:
                                        pass
                        
                        page_text = "\n".join(page_text_lines)
                        text += f"\n\n========== 페이지 {page_num} ==========\n\n" + page_text
                        print(f"✅ 페이지 {page_num} 완료 ({len(page_text)} 문자)")
                        sys.stdout.flush()
                        
                        # 메모리 해제
                        del page_text_lines
                        page_text = None
                        # 현재 페이지 이미지는 for 루프가 자동으로 다음으로 넘어가므로 명시적 삭제 불필요
                    
                    except Exception as page_error:
                        print(f"⚠️ 페이지 {page_num} 처리 실패: {str(page_error)}")
                        sys.stdout.flush()
                        continue
                # 전체 이미지 리스트 메모리 해제
                del images
                
                print(f"✅ 전체 OCR 완료 (총 {len(text)} 문자)")
                import sys
                sys.stdout.flush()
                return text
            except Exception as pdf_error:
                # Poppler 없음 또는 PDF 처리 실패
                error_msg = str(pdf_error)
                if "poppler" in error_msg.lower() or "pdftoppm" in error_msg.lower():
                    raise Exception("PDF 처리를 위해서는 Poppler가 필요합니다. 이미지 파일(JPG, PNG)을 업로드하시거나 https://github.com/oschwartz10612/poppler-windows/releases/ 에서 Poppler를 다운로드하여 설치해주세요.")
                else:
                    raise Exception(f"PDF 처리 실패: {error_msg}")
        else:
            # 이미지 직접 OCR
            image = Image.open(BytesIO(file_bytes))
            
            # 이미지 크기 제한 (메모리 절약)
            max_size = 2000  # 최대 너비/높이
            if image.width > max_size or image.height > max_size:
                ratio = min(max_size / image.width, max_size / image.height)
                new_width = int(image.width * ratio)
                new_height = int(image.height * ratio)
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                print(f"📐 이미지 리사이즈: {image.width}x{image.height}")
                sys.stdout.flush()
            
            img_array = np.array(image)
            
            # 메모리 해제 (이미지 객체)
            del image
            
            # 이미지 형식 확인 및 변환 (RGB로 통일)
            if len(img_array.shape) == 2:
                # 그레이스케일인 경우 RGB로 변환
                img_array = np.stack([img_array] * 3, axis=-1)
            elif len(img_array.shape) == 3 and img_array.shape[2] == 4:
                # RGBA인 경우 RGB로 변환
                img_array = img_array[:, :, :3]
            elif len(img_array.shape) == 3 and img_array.shape[2] != 3:
                # 예상치 못한 채널 수인 경우 RGB로 변환 시도
                img_array = img_array[:, :, :3] if img_array.shape[2] > 3 else img_array
            
            # PaddleOCR로 텍스트 추출 (한글/영어/특수문자 최적화)
            # predict 메서드 사용 (최신 버전 권장)
            results = None
            try:
                results = ocr.predict(img_array)
            except (AttributeError, TypeError, IndexError, ValueError) as e:
                # predict가 없거나 실패한 경우 ocr 메서드 사용
                print(f"⚠️ predict 메서드 실패, ocr 메서드로 폴백: {str(e)}")
                results = ocr.ocr(img_array)
            
            text_lines = []
            # PaddleOCR 결과 처리 (OCRResult 객체 또는 리스트 구조 지원)
            if results and len(results) > 0:
                result_obj = results[0]
                
                # OCRResult 객체인 경우 - 모든 가능한 텍스트 속성 확인
                if not isinstance(result_obj, list):
                    try:
                        # rec_text 속성 확인
                        if hasattr(result_obj, 'rec_text'):
                            rec_text = getattr(result_obj, 'rec_text', None)
                            if rec_text:
                                if isinstance(rec_text, list):
                                    text_lines.extend([str(t).strip() for t in rec_text if t and str(t).strip()])
                                elif isinstance(rec_text, str) and rec_text.strip():
                                    text_lines.append(rec_text.strip())
                        
                        # text 속성 확인
                        if hasattr(result_obj, 'text'):
                            text_attr = getattr(result_obj, 'text', None)
                            if text_attr:
                                if isinstance(text_attr, list):
                                    text_lines.extend([str(t).strip() for t in text_attr if t and str(t).strip()])
                                elif isinstance(text_attr, str) and text_attr.strip():
                                    text_lines.append(text_attr.strip())
                        
                        # __dict__를 통해 모든 속성 확인
                        if not text_lines and hasattr(result_obj, '__dict__'):
                            obj_dict = result_obj.__dict__
                            for key, value in obj_dict.items():
                                if 'text' in key.lower() or 'rec' in key.lower():
                                    if isinstance(value, list):
                                        text_lines.extend([str(t).strip() for t in value if t and str(t).strip()])
                                    elif isinstance(value, str) and value.strip():
                                        text_lines.append(value.strip())
                    except (AttributeError, TypeError) as e:
                        pass
                
                # 리스트 구조인 경우 (기존 방식)
                elif isinstance(result_obj, list):
                    for line_info in result_obj:
                        if line_info and isinstance(line_info, list) and len(line_info) >= 2:
                            try:
                                # line_info[1]은 [텍스트, 신뢰도] 형태
                                text_info = line_info[1]
                                if isinstance(text_info, list) and len(text_info) > 0:
                                    detected_text = text_info[0]
                                    if detected_text and isinstance(detected_text, str):
                                        text_clean = detected_text.strip()
                                        if text_clean:
                                            text_lines.append(text_clean)
                            except (IndexError, TypeError, AttributeError) as e:
                                continue
            
            text = "\n".join(text_lines)
            
            # 메모리 해제
            del img_array
            del text_lines
            del results
            
            return text
    except Exception as e:
        print(f"❌ OCR 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        raise Exception(f"OCR 처리 실패: {str(e)}")

def parse_health_check_data(ocr_text):
    """OCR로 추출한 텍스트에서 건강검진 데이터 파싱"""
    data = {}

    # 검진 유형 감지
    is_colon_cancer_screening = False
    if '대장암' in ocr_text or '분변잠혈' in ocr_text:
        is_colon_cancer_screening = True
        data['screening_type'] = '대장암 검진'
    else:
        data['screening_type'] = '일반 건강검진'

    # 대장암 검진 결과 파싱
    if is_colon_cancer_screening:
        # 이름 추출
        name_patterns = [
            r'명\s+([가-힣]{2,4})',
            r'성명[:\s]*([가-힣]{2,4})',
            r'이름[:\s]*([가-힣]{2,4})'
        ]
        for pattern in name_patterns:
            match = re.search(pattern, ocr_text)
            if match:
                data['name'] = match.group(1).strip()
                break

        # 분변잠혈검사 결과 추출
        fecal_result_patterns = [
            r'결과[:\s]*(음성|양성)',
            r'분변잠혈[^\n]*?(음성|양성)',
        ]
        for pattern in fecal_result_patterns:
            match = re.search(pattern, ocr_text, re.IGNORECASE)
            if match:
                data['fecal_occult_blood'] = match.group(1)
                break

        # 검사 수치 추출 (ng/ml)
        value_patterns = [
            r'(\d+\.?\d*)\s*ng/ml',
            r'검사결과[:\s]*(\d+\.?\d*)',
        ]
        for pattern in value_patterns:
            match = re.search(pattern, ocr_text, re.IGNORECASE)
            if match:
                data['test_value'] = f"{match.group(1)} ng/ml"
                break

        # 요양기관명 추출
        institution_patterns = [
            r'요양기관명[:\s]*([가-힣\s]+(?:병원|의원|보건소|센터|클리닉|내과|외과|소아과|정형외과|이비인후과|산부인과|안과|치과|한의원))',
            r'기관명[:\s]*([가-힣\s]+(?:병원|의원|보건소|센터|클리닉|내과|외과|소아과|정형외과|이비인후과|산부인과|안과|치과|한의원))',
            r'의료기관[:\s]*([가-힣\s]+(?:병원|의원|보건소|센터|클리닉|내과|외과|소아과|정형외과|이비인후과|산부인과|안과|치과|한의원))',
        ]
        for pattern in institution_patterns:
            match = re.search(pattern, ocr_text)
            if match:
                institution_name = match.group(1).strip()
                # 불필요한 공백 제거
                institution_name = re.sub(r'\s+', ' ', institution_name)
                data['institution'] = institution_name
                break

        # 판정의사 추출 (참고용)
        doctor_patterns = [
            r'판정의사[:\s]*([가-힣]{2,4})',
            r'의사[:\s]*([가-힣]{2,4})',
        ]
        for pattern in doctor_patterns:
            match = re.search(pattern, ocr_text)
            if match:
                data['doctor'] = match.group(1).strip()
                break

        # 권고사항 추출
        recommendation_patterns = [
            r'권고사항[:\s]*([^\n]{10,200})',
            r'권고사항.*?[\n\r]+\s*([가-힣\s,\.]{20,200})',
        ]
        for pattern in recommendation_patterns:
            match = re.search(pattern, ocr_text, re.DOTALL)
            if match:
                recommendation = match.group(1).strip()
                # 불필요한 공백 제거
                recommendation = re.sub(r'\s+', ' ', recommendation)
                data['recommendation'] = recommendation[:200]  # 최대 200자
                break

        # 종합 소견
        if 'fecal_occult_blood' in data:
            if data['fecal_occult_blood'] == '음성':
                data['other_findings'] = f"대장암 검진 결과 음성 (분변잠혈검사). 현재 대장에 출혈성 병변이 없을 가능성이 높습니다."
            else:
                data['other_findings'] = f"대장암 검진 결과 양성 (분변잠혈검사). 대장내시경 등 추가 정밀검사가 필요합니다."

    # 일반 건강검진 데이터 파싱 (대장암 검진에도 포함될 수 있음)
    # 혈압 추출 - 우선순위: 고혈압 섹션 > 일반 혈압
    blood_pressure_patterns = [
        # 최우선: 고혈압 섹션의 데이터 (건강보험공단 형식)
        r'고혈압.*?(\d{2,3})\s*/\s*(\d{2,3})\s*mmHg',  # 고혈압(수축기/이완기) 147 / 104 mmHg
        r'고혈압.*?수축기.*?이완기.*?(\d{2,3})\s*/\s*(\d{2,3})',
        # mmHg 형식 (심뇌혈관질환 위험평가 페이지)
        r'(\d{2,3})mmHg\s*/\s*(\d{2,3})mmHg',         # 147mmHg / 104mmHg
        r'혈압.*?(\d{2,3})mmHg\s*/\s*(\d{2,3})mmHg',  # 혈압: 147mmHg / 104mmHg
        # 일반 형식
        r'혈압[:\s]*(\d{2,3})\s*/\s*(\d{2,3})',       # 혈압: 120/80
        r'혈압[:\s]+(\d{2,3})\s+/\s+(\d{2,3})',       # 혈압: 147 / 104 (공백 포함)
        r'(\d{2,3})\s*/\s*(\d{2,3})\s*mmHg',          # 147/104 mmHg
        r'수축기.*?(\d{2,3}).*?이완기.*?(\d{2,3})',     # 수축기 147 이완기 104
    ]

    systolic = None
    diastolic = None

    for pattern in blood_pressure_patterns:
        match = re.search(pattern, ocr_text, re.IGNORECASE | re.DOTALL)
        if match:
            if len(match.groups()) == 2:
                systolic = match.group(1)
                diastolic = match.group(2)
                # 고혈압 수치인지 확인 (130 이상이면 우선 채택)
                if int(systolic) >= 130 or int(diastolic) >= 85:
                    data['blood_pressure'] = f"{systolic}/{diastolic}"
                    print(f"✅ 혈압 추출 성공 (고혈압): {data['blood_pressure']} (패턴: {pattern})")
                    break
                elif 'blood_pressure' not in data:
                    # 정상 혈압이지만 다른 값이 없으면 일단 저장
                    data['blood_pressure'] = f"{systolic}/{diastolic}"
                    print(f"✅ 혈압 추출 (정상): {data['blood_pressure']} (패턴: {pattern})")
                    # break 하지 않고 계속 찾아서 고혈압 수치가 있으면 덮어쓰기

    # 혈당 추출 (공복혈당 - 더 다양한 형식 지원)
    blood_sugar_patterns = [
        # 최우선: 당뇨병 섹션 (건강보험공단 형식)
        r'당뇨병.*?공복.*?혈당.*?(\d{2,3})',      # 당뇨병 공복혈당(mg/dL) 101
        r'공복.*?혈당.*?\(mg/dL\).*?(\d{2,3})', # 공복혈당(mg/dL) 101
        # mmg/dL 형식 (심뇌혈관질환 위험평가 페이지)
        r'공복혈당[:\s]*(\d{2,3})\s*mg/dL',     # 공복혈당: 101mg/dL
        r'(\d{2,3})\s*mg/dL.*?공복',            # 101mg/dL (공복)
        # 일반 형식
        r'공복\s*혈당[:\s]*(\d{2,3})',           # 공복혈당: 101
        r'공복.*?혈당.*?(\d{2,3})',              # 공복 혈당 관련 후 숫자
        r'혈당[:\s]+(\d{2,3})\s*mg',             # 혈당: 101 mg
        r'glucose[:\s]*(\d{2,3})',               # glucose: 101
        r'FBS[:\s]*(\d{2,3})',                   # FBS: 101 (Fasting Blood Sugar)
    ]
    for pattern in blood_sugar_patterns:
        match = re.search(pattern, ocr_text, re.IGNORECASE | re.DOTALL)
        if match:
            blood_sugar_value = match.group(1)
            # 공복혈당 범위 확인 (50~400 mg/dL 정상 범위)
            if 50 <= int(blood_sugar_value) <= 400:
                data['blood_sugar'] = f"{blood_sugar_value} mg/dL"
                print(f"✅ 공복혈당 추출 성공: {data['blood_sugar']} (패턴: {pattern})")
                break

    # 콜레스테롤 추출
    cholesterol_patterns = [
        r'총\s*콜레스테롤[:\s]*(\d{2,3})',
        r'콜레스테롤[:\s]*(\d{2,3})',
        r'total\s*cholesterol[:\s]*(\d{2,3})'
    ]
    for pattern in cholesterol_patterns:
        match = re.search(pattern, ocr_text, re.IGNORECASE)
        if match:
            data['cholesterol'] = f"{match.group(1)} mg/dL"
            break

    # 키(신장) 추출 (정교한 파싱)
    height_value = None
    height_patterns = [
        r'키[:\s]*(\d{2,3}\.?\d{0,1})\s*(?:cm|CM)',
        r'신장[:\s]*(\d{2,3}\.?\d{0,1})\s*(?:cm|CM)',
        r'height[:\s]*(\d{2,3}\.?\d{0,1})\s*(?:cm|CM)',
        r'(?:키|신장)[:\s]*(\d{2,3}\.?\d{0,1})',
    ]
    for pattern in height_patterns:
        match = re.search(pattern, ocr_text, re.IGNORECASE)
        if match:
            try:
                height_value = float(match.group(1))
                # 키 범위 검증 (140~220 cm 사이여야 정상)
                if 140.0 <= height_value <= 220.0:
                    data['height'] = round(height_value, 1)
                    print(f"✅ 키 추출: {data['height']} cm")
                    break
                else:
                    height_value = None
            except ValueError:
                continue

    # 몸무게 추출 (정교한 파싱)
    weight_value = None
    weight_patterns = [
        r'몸무게[:\s]*(\d{2,3}\.?\d{0,1})\s*(?:kg|KG)',
        r'체중[:\s]*(\d{2,3}\.?\d{0,1})\s*(?:kg|KG)',
        r'weight[:\s]*(\d{2,3}\.?\d{0,1})\s*(?:kg|KG)',
        r'(?:몸무게|체중)[:\s]*(\d{2,3}\.?\d{0,1})',
    ]
    for pattern in weight_patterns:
        match = re.search(pattern, ocr_text, re.IGNORECASE)
        if match:
            try:
                weight_value = float(match.group(1))
                # 몸무게 범위 검증 (30~200 kg 사이여야 정상)
                if 30.0 <= weight_value <= 200.0:
                    data['weight'] = round(weight_value, 1)
                    print(f"✅ 몸무게 추출: {data['weight']} kg")
                    break
                else:
                    weight_value = None
            except ValueError:
                continue

    # BMI 추출 (정교한 파싱)
    bmi_value = None
    bmi_patterns = [
        r'BMI[:\s]*(\d{1,2}\.\d{1,2})',
        r'체질량지수[:\s]*(\d{1,2}\.\d{1,2})',
        r'BMI[:\s]*(\d{1,2}\.?\d{0,2})',
        r'체질량지수[:\s]*(\d{1,2}\.?\d{0,2})',
        r'(?:BMI|체질량지수)[:\s]*[^\d]*(\d{1,2}[\.,]\d{1,2})',
    ]

    for pattern in bmi_patterns:
        match = re.search(pattern, ocr_text, re.IGNORECASE)
        if match:
            bmi_str = match.group(1).replace(',', '.')
            try:
                bmi_value = float(bmi_str)
                # BMI 범위 검증 (15~50 사이여야 정상)
                if 15.0 <= bmi_value <= 50.0:
                    data['bmi'] = round(bmi_value, 2)
                    break
                else:
                    # 잘못된 값이면 계속 다음 패턴 시도
                    bmi_value = None
            except ValueError:
                continue

    # BMI를 찾지 못했거나 비정상적인 경우, 키와 몸무게로 계산
    if not bmi_value and 'height' in data and 'weight' in data:
        try:
            height_m = float(data['height']) / 100.0
            weight_kg = float(data['weight'])
            if height_m > 0:
                calculated_bmi = weight_kg / (height_m ** 2)
                if 15.0 <= calculated_bmi <= 50.0:
                    data['bmi'] = round(calculated_bmi, 2)
                    print(f"✅ BMI 재계산: {data['bmi']} (키: {data['height']}cm, 몸무게: {data['weight']}kg)")
        except:
            pass

    # 기타 소견 추출 (일반 검진용, 대장암 검진이 아닌 경우만)
    if not is_colon_cancer_screening:
        findings_patterns = [
            r'종합소견[:\s]*([^\n]+)',
            r'판정[:\s]*([^\n]+)',
            r'소견[:\s]*([^\n]+)'
        ]
        for pattern in findings_patterns:
            match = re.search(pattern, ocr_text)
            if match:
                data['other_findings'] = match.group(1).strip()
                break

    return data

@app.route("/api/upload-health-check", methods=["POST"])
def upload_health_check():
    """건강검진 결과서 파일 업로드 및 OCR 처리"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '파일이 업로드되지 않았습니다.'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'success': False, 'error': '파일이 선택되지 않았습니다.'}), 400

        original_filename = file.filename
        
        # 파일을 먼저 읽어서 실제 파일 형식 확인
        file_bytes = file.read()
        
        if not file_bytes or len(file_bytes) == 0:
            return jsonify({'success': False, 'error': '파일이 비어있습니다.'}), 400
        
        # 파일 시그니처로 실제 파일 형식 감지 (가장 확실한 방법)
        detected_extension = detect_file_type(file_bytes)
        
        # 파일명에서 확장자 추출
        filename_extension = os.path.splitext(original_filename)[1].lower()
        
        # MIME 타입 확인
        content_type = file.content_type or ''
        
        # 허용된 확장자
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.pdf']
        
        print(f"📁 업로드된 파일명: {original_filename}")
        print(f"📁 파일명 확장자: {filename_extension or '없음'}")
        print(f"📁 감지된 파일 형식: {detected_extension or '알 수 없음'}")
        print(f"📁 MIME 타입: {content_type or '없음'}")
        print(f"📁 파일 크기: {len(file_bytes)} bytes")
        import sys
        sys.stdout.flush()

        # 파일 형식 결정: 시그니처 > 확장자 > 파일명 키워드 > MIME 타입
        file_extension = None
        
        # 1순위: 파일 시그니처로 감지
        if detected_extension and detected_extension in allowed_extensions:
            file_extension = detected_extension
            print(f"✅ 파일 시그니처로 형식 확인: {file_extension}")
        # 2순위: 파일명 확장자
        elif filename_extension in allowed_extensions:
            file_extension = filename_extension
            print(f"✅ 파일명 확장자로 형식 확인: {file_extension}")
        # 3순위: 파일명에 키워드 포함 여부 (한글 파일명 대응)
        elif original_filename:
            filename_lower = original_filename.lower()
            if '.pdf' in filename_lower or 'pdf' in filename_lower:
                file_extension = '.pdf'
                print(f"✅ 파일명 키워드로 PDF 추론: {file_extension}")
            elif '.jpg' in filename_lower or '.jpeg' in filename_lower or 'jpg' in filename_lower or 'jpeg' in filename_lower:
                file_extension = '.jpg'
                print(f"✅ 파일명 키워드로 JPEG 추론: {file_extension}")
            elif '.png' in filename_lower or 'png' in filename_lower:
                file_extension = '.png'
                print(f"✅ 파일명 키워드로 PNG 추론: {file_extension}")
            elif '.webp' in filename_lower or 'webp' in filename_lower:
                file_extension = '.webp'
                print(f"✅ 파일명 키워드로 WebP 추론: {file_extension}")
        # 4순위: MIME 타입
        elif content_type:
            if 'pdf' in content_type.lower():
                file_extension = '.pdf'
            elif 'jpeg' in content_type.lower() or 'jpg' in content_type.lower():
                file_extension = '.jpg'
            elif 'png' in content_type.lower():
                file_extension = '.png'
            elif 'webp' in content_type.lower():
                file_extension = '.webp'
            if file_extension:
                print(f"✅ MIME 타입으로 형식 추론: {file_extension}")
        
        # 최종 검증: 파일 형식이 결정되지 않은 경우
        if not file_extension:
            # 파일명에 건강검진 관련 키워드가 있으면 PDF로 간주하고 시도
            if '건강' in original_filename or '검진' in original_filename or '결과' in original_filename:
                file_extension = '.pdf'
                print(f"⚠️ 파일 형식을 명확히 감지하지 못했지만, 건강검진 관련 파일명이므로 PDF로 시도: {file_extension}")
            else:
                error_msg = f'지원되지 않는 파일 형식입니다. (파일명: {original_filename}, 확장자: {filename_extension or "없음"}, 감지된 형식: {detected_extension or "없음"}, MIME: {content_type or "없음"})'
                print(f"❌ {error_msg}")
                sys.stdout.flush()
                return jsonify({'success': False, 'error': '지원되지 않는 파일 형식입니다. JPG, PNG, WebP, PDF 파일만 업로드 가능합니다.'}), 400
        
        # 확장자가 허용 목록에 없으면 오류
        if file_extension not in allowed_extensions:
            error_msg = f'지원되지 않는 파일 형식입니다. (파일명: {original_filename}, 확장자: {filename_extension or "없음"}, 감지된 형식: {detected_extension or "없음"}, MIME: {content_type or "없음"})'
            print(f"❌ {error_msg}")
            sys.stdout.flush()
            return jsonify({'success': False, 'error': '지원되지 않는 파일 형식입니다. JPG, PNG, WebP, PDF 파일만 업로드 가능합니다.'}), 400
        
        # 보안을 위한 파일명 정리
        filename = secure_filename(original_filename)
        print(f"✅ 파일 검증 통과: {filename} (최종 확장자: {file_extension})")
        sys.stdout.flush()

        # 사용자 정보 조회 (파일 저장 전에 미리 조회)
        user_id = request.form.get('user_id') or request.args.get('user_id')
        user_name = "비회원"
        user_phone = "00000000000"
        
        if not user_id:
            auth_header = request.headers.get('Authorization')
            if auth_header and auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
                try:
                    payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
                    user_id = payload.get('user_id')
                except:
                    pass
        
        if user_id:
            try:
                user = User.query.get(user_id)
                if user:
                    user_name = user.name or "이름없음"
                    user_phone = user.phone or "00000000000"
                    # 전화번호에서 하이픈 제거
                    user_phone = user_phone.replace('-', '').replace(' ', '')
            except Exception as user_error:
                print(f"⚠️ 사용자 정보 조회 실패: {str(user_error)}")
                sys.stdout.flush()

        # CheckUp 폴더에 파일 저장 (고객ID_이름_전화번호 형식)
        file_path = None
        try:
            checkup_dir = os.path.join(os.path.dirname(__file__), 'CheckUp')
            if not os.path.exists(checkup_dir):
                os.makedirs(checkup_dir)
                print(f"📁 CheckUp 폴더 생성: {checkup_dir}")
            
            # 건강검진명 가져오기 (기본값은 일반건강검진, OCR 파싱 후 업데이트 가능)
            exam_type = request.form.get('exam_type', '일반건강검진')
            exam_type_map = {
                'general': '일반건강검진',
                'stomach': '위암검진',
                'liver': '간암검진',
                'colon': '대장암검진',
                'cardiovascular': '심혈관검진'
            }
            exam_type_kr = exam_type_map.get(exam_type.lower(), exam_type)
            
            # 특수문자 제거 (파일명에 사용 불가능한 문자)
            user_name_safe = user_name.replace('/', '_').replace('\\', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('"', '_').replace('<', '_').replace('>', '_').replace('|', '_')
            exam_type_safe = exam_type_kr.replace('/', '_').replace('\\', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('"', '_').replace('<', '_').replace('>', '_').replace('|', '_')
            
            # 파일명: 고객ID_이름_전화번호_건강검진명.확장자
            saved_filename = f"{user_id}_{user_name_safe}_{user_phone}_{exam_type_safe}{file_extension}"
            file_path = os.path.join(checkup_dir, saved_filename)
            
            # 파일 저장
            with open(file_path, 'wb') as f:
                f.write(file_bytes)
            
            print(f"💾 건강검진 파일 저장 완료: {file_path}")
            sys.stdout.flush()
        except Exception as save_error:
            print(f"⚠️ 파일 저장 실패 (계속 진행): {str(save_error)}")
            sys.stdout.flush()
            # 파일 저장 실패해도 OCR 처리는 계속 진행

        # OCR로 텍스트 추출
        try:
            ocr_text = extract_text_from_image(file_bytes, file_extension)
        except Exception as ocr_error:
            # PaddleOCR이 설치되지 않은 경우 또는 OCR 실패
            print(f"⚠️ OCR 실패: {str(ocr_error)}")
            import sys
            sys.stdout.flush()
            error_message = str(ocr_error)
            if "설치되지 않았습니다" in error_message or "ImportError" in error_message:
                return jsonify({
                    'success': False,
                    'error': 'OCR 처리에 실패했습니다. PaddleOCR이 설치되어 있는지 확인하세요. (pip install paddleocr)'
                }), 500
            else:
                return jsonify({
                    'success': False,
                    'error': f'OCR 처리에 실패했습니다: {error_message}'
                }), 500

        # 🔍 OCR 원본 텍스트 출력
        print("=" * 100)
        print("🔍 [OCR 원본 텍스트 전체]")
        print("=" * 100)
        print(ocr_text)
        print("=" * 100)
        sys.stdout.flush()

        # 건강검진 데이터 파싱 (개선된 버전 사용)
        health_data = parse_health_check_data_improved(ocr_text)
        print("=" * 100)
        print("🔍 [파싱된 데이터 전체]")
        print("=" * 100)
        print(json.dumps(health_data, ensure_ascii=False, indent=2))
        print("=" * 100)
        sys.stdout.flush()

        if not health_data:
            print("⚠️ 건강검진 데이터를 찾을 수 없습니다.")
            import sys
            sys.stdout.flush()
            return jsonify({
                'success': False,
                'error': '건강검진 데이터를 찾을 수 없습니다. 파일이 올바른 건강검진 결과서인지 확인해주세요.'
            }), 400

        # OCR 파싱 결과에서 exam_type을 확인하여 파일명 업데이트
        try:
            parsed_exam_type = health_data.get('exam_type') or health_data.get('screening_type')
            if parsed_exam_type and file_path:
                checkup_dir = os.path.join(os.path.dirname(__file__), 'CheckUp')
                exam_type_map = {
                    'general': '일반건강검진',
                    'stomach': '위암검진',
                    'liver': '간암검진',
                    'colon': '대장암검진',
                    'cardiovascular': '심혈관검진',
                    '일반건강검진': '일반건강검진',
                    '대장암 검진': '대장암검진',
                    '위암검진': '위암검진',
                    '간암검진': '간암검진',
                    '심혈관검진': '심혈관검진'
                }
                
                # 한글 검진명에서 " 검진" 제거
                parsed_exam_type_clean = str(parsed_exam_type).replace(' 검진', '검진')
                exam_type_kr = exam_type_map.get(parsed_exam_type.lower(), exam_type_map.get(parsed_exam_type_clean, '일반건강검진'))
                
                # 새 파일명 생성
                user_name_safe = user_name.replace('/', '_').replace('\\', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('"', '_').replace('<', '_').replace('>', '_').replace('|', '_')
                exam_type_safe = exam_type_kr.replace('/', '_').replace('\\', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('"', '_').replace('<', '_').replace('>', '_').replace('|', '_')
                new_filename = f"{user_id}_{user_name_safe}_{user_phone}_{exam_type_safe}{file_extension}"
                new_file_path = os.path.join(checkup_dir, new_filename)
                
                # 파일명이 다르면 파일명 변경
                if file_path != new_file_path and os.path.exists(file_path):
                    try:
                        os.rename(file_path, new_file_path)
                        file_path = new_file_path
                        print(f"✅ 파일명 업데이트 완료: {new_file_path}")
                        sys.stdout.flush()
                    except Exception as rename_error:
                        print(f"⚠️ 파일명 변경 실패: {str(rename_error)}")
                        sys.stdout.flush()
        except Exception as update_error:
            print(f"⚠️ 파일명 업데이트 중 오류 (무시하고 계속 진행): {str(update_error)}")
            sys.stdout.flush()

        # 🗄️ HealthCheckData 테이블에 저장 (회원인 경우)
        saved_health_check_id = None  # AI 분석 후 업데이트용
        try:
            # user_id 추출 (요청 데이터나 JWT 토큰에서)
            user_id = request.form.get('user_id') or request.args.get('user_id')

            # JWT 토큰에서 user_id 추출 시도
            if not user_id:
                auth_header = request.headers.get('Authorization')
                if auth_header and auth_header.startswith('Bearer '):
                    token = auth_header.split(' ')[1]
                    try:
                        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
                        user_id = payload.get('user_id')
                    except:
                        pass

            if user_id:
                print(f"💾 건강검진 데이터를 DB에 저장 중... (user_id: {user_id})")

                # HealthCheckData 객체 생성
                health_check = HealthCheckData(
                    user_id=user_id,
                    consultation_id=None,  # 나중에 문진과 연결 가능

                    # 기본 정보
                    exam_date=health_data.get('exam_date'),
                    institution_name=health_data.get('institution_name'),
                    exam_type=health_data.get('exam_type'),

                    # 체격검사
                    height=health_data.get('height'),
                    weight=health_data.get('weight'),
                    bmi=health_data.get('bmi'),
                    waist_circumference=health_data.get('waist_circumference'),

                    # 시력/청력
                    vision_left=health_data.get('vision_left'),
                    vision_right=health_data.get('vision_right'),
                    hearing_left=health_data.get('hearing_left'),
                    hearing_right=health_data.get('hearing_right'),

                    # 혈압
                    blood_pressure_systolic=health_data.get('blood_pressure_systolic'),
                    blood_pressure_diastolic=health_data.get('blood_pressure_diastolic'),
                    blood_pressure_status=health_data.get('blood_pressure_status'),

                    # 빈혈
                    hemoglobin=health_data.get('hemoglobin'),
                    hemoglobin_status=health_data.get('hemoglobin_status'),

                    # 당뇨병
                    blood_sugar=health_data.get('blood_sugar'),
                    blood_sugar_status=health_data.get('blood_sugar_status'),

                    # 이상지질혈증
                    total_cholesterol=health_data.get('total_cholesterol'),
                    hdl_cholesterol=health_data.get('hdl_cholesterol'),
                    ldl_cholesterol=health_data.get('ldl_cholesterol'),
                    triglycerides=health_data.get('triglycerides'),
                    cholesterol_status=health_data.get('cholesterol_status'),

                    # 신장질환
                    creatinine=health_data.get('creatinine'),
                    egfr=health_data.get('egfr'),
                    kidney_status=health_data.get('kidney_status'),

                    # 간장질환
                    ast=health_data.get('ast'),
                    alt=health_data.get('alt'),
                    gamma_gtp=health_data.get('gamma_gtp'),
                    liver_status=health_data.get('liver_status'),

                    # 요검사
                    urinalysis=health_data.get('urinalysis'),
                    urine_protein=health_data.get('urine_protein'),

                    # 흉부질환
                    chest_disease=health_data.get('chest_disease'),

                    # 구강검진
                    oral_exam=health_data.get('oral_exam'),

                    # 대장암 검진
                    fecal_occult_blood=health_data.get('fecal_occult_blood'),
                    colon_exam_value=health_data.get('colon_exam_value'),

                    # 위암 검진
                    stomach_exam=health_data.get('stomach_exam'),

                    # 간암 검진
                    liver_exam=health_data.get('liver_exam'),
                    afp=health_data.get('afp'),

                    # 종합 소견
                    overall_result=health_data.get('overall_result'),
                    doctor_recommendation=health_data.get('doctor_recommendation'),
                    ai_analysis=None,  # AI 분석은 나중에 업데이트

                    # OCR 원본 (디버깅용, 첫 5000자만)
                    ocr_raw_text=ocr_text[:5000] if ocr_text else None
                )

                db.session.add(health_check)
                db.session.commit()

                print(f"✅ 건강검진 데이터 DB 저장 완료 (ID: {health_check.id})")

                # 저장된 health_check ID를 변수에 보관 (AI 분석 후 업데이트용)
                saved_health_check_id = health_check.id
                sys.stdout.flush()
            else:
                print("ℹ️ 비회원 사용자 - DB 저장 건너뜀 (sessionStorage만 사용)")
                sys.stdout.flush()

        except Exception as db_error:
            print(f"⚠️ 건강검진 데이터 DB 저장 실패: {str(db_error)}")
            print(f"⚠️ 상세 오류: {type(db_error).__name__}")
            import traceback
            traceback.print_exc()
            sys.stdout.flush()
            # DB 저장 실패해도 계속 진행 (sessionStorage에는 저장됨)

        # AI 분석은 "AI 진단 받기" 버튼 클릭 시에만 수행
        # 파일 업로드 시에는 OCR 및 파싱만 수행하여 API 키 사용을 최소화
        ai_analysis = None
        print("ℹ️ 파일 업로드 완료. AI 분석은 'AI 진단 받기' 버튼 클릭 시 수행됩니다.")
        sys.stdout.flush()

        return jsonify({
            'success': True,
            'data': health_data,
            'ai_analysis': ai_analysis,  # None 반환 (AI 진단 받기 시 생성)
            'raw_text': ocr_text  # 디버깅용
        })

    except Exception as e:
        print(f"❌ 건강검진 업로드 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        return jsonify({
            'success': False,
            'error': f'서버 오류가 발생했습니다: {str(e)}'
        }), 500

@app.route("/api/upload-medical-image", methods=["POST"])
def upload_medical_image():
    """의료영상 파일 업로드 및 AI 분석"""
    try:
        # 파일 크기 제한: 15MB (의료영상 파일은 DICOM 등으로 크기가 클 수 있으므로 제한 완화)
        MAX_FILE_SIZE = 15 * 1024 * 1024  # 15MB
        
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '파일이 업로드되지 않았습니다.'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'success': False, 'error': '파일이 선택되지 않았습니다.'}), 400

        original_filename = file.filename

        # 파일 크기 사전 체크 (Content-Length 헤더 확인)
        content_length = request.headers.get('Content-Length')
        if content_length:
            try:
                file_size = int(content_length)
                if file_size > MAX_FILE_SIZE:
                    return jsonify({
                        'success': False, 
                        'error': f'파일 크기가 너무 큽니다. 최대 {MAX_FILE_SIZE // (1024*1024)}MB까지 업로드 가능합니다. (현재: {file_size // (1024*1024)}MB)'
                    }), 400
            except ValueError:
                pass  # Content-Length 파싱 실패 시 무시하고 계속 진행

        # 파일을 먼저 읽어서 실제 파일 형식 확인
        file_bytes = file.read()

        if not file_bytes or len(file_bytes) == 0:
            return jsonify({'success': False, 'error': '파일이 비어있습니다.'}), 400
        
        # 파일 크기 재확인 (실제 읽은 데이터 기준)
        if len(file_bytes) > MAX_FILE_SIZE:
            return jsonify({
                'success': False, 
                'error': f'파일 크기가 너무 큽니다. 최대 {MAX_FILE_SIZE // (1024*1024)}MB까지 업로드 가능합니다. (현재: {len(file_bytes) // (1024*1024)}MB)'
            }), 400

        # 파일 시그니처로 실제 파일 형식 감지
        detected_extension = detect_file_type(file_bytes)

        # 파일명에서 확장자 추출
        filename_extension = os.path.splitext(original_filename)[1].lower()

        # MIME 타입 확인
        content_type = file.content_type or ''

        # 허용된 확장자 (의료영상은 이미지 및 DICOM 파일 허용, PDF 제외)
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.dcm']

        print(f"📁 의료영상 파일명: {original_filename}")
        print(f"📁 파일명 확장자: {filename_extension or '없음'}")
        print(f"📁 감지된 파일 형식: {detected_extension or '알 수 없음'}")
        print(f"📁 MIME 타입: {content_type or '없음'}")
        print(f"📁 파일 크기: {len(file_bytes)} bytes")
        import sys
        sys.stdout.flush()

        # 파일 형식 결정
        file_extension = None

        # 1순위: 파일 시그니처로 감지
        if detected_extension and detected_extension in allowed_extensions:
            file_extension = detected_extension
            print(f"✅ 파일 시그니처로 형식 확인: {file_extension}")
        # 2순위: 파일명 확장자
        elif filename_extension in allowed_extensions:
            file_extension = filename_extension
            print(f"✅ 파일명 확장자로 형식 확인: {file_extension}")
        # 3순위: MIME 타입
        elif content_type:
            if 'jpeg' in content_type.lower() or 'jpg' in content_type.lower():
                file_extension = '.jpg'
            elif 'png' in content_type.lower():
                file_extension = '.png'
            elif 'webp' in content_type.lower():
                file_extension = '.webp'
            elif 'dicom' in content_type.lower():
                file_extension = '.dcm'
            if file_extension:
                print(f"✅ MIME 타입으로 형식 추론: {file_extension}")

        if not file_extension or file_extension not in allowed_extensions:
            return jsonify({'success': False, 'error': '지원되지 않는 파일 형식입니다. JPG, PNG, WebP, DCM (DICOM) 파일만 업로드 가능합니다.'}), 400

        print(f"✅ 의료영상 파일 검증 통과: {original_filename} (형식: {file_extension})")
        sys.stdout.flush()

        # 촬영날짜 변수 초기화 (DICOM 파일에서 추출할 예정)
        shooting_date = None

        # CheckUp 폴더에 원본 파일 저장 (고객ID_이름_전화번호 형식)
        try:
            checkup_dir = os.path.join(os.path.dirname(__file__), 'CheckUp')
            if not os.path.exists(checkup_dir):
                os.makedirs(checkup_dir)
                print(f"📁 CheckUp 폴더 생성: {checkup_dir}")
            
            # 사용자 정보 조회
            user_id = request.form.get('user_id') or request.args.get('user_id')
            user_name = "비회원"
            user_phone = "00000000000"
            
            if not user_id:
                auth_header = request.headers.get('Authorization')
                if auth_header and auth_header.startswith('Bearer '):
                    token = auth_header.split(' ')[1]
                    try:
                        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
                        user_id = payload.get('user_id')
                    except:
                        pass
            
            if user_id:
                try:
                    user = User.query.get(user_id)
                    if user:
                        user_name = user.name or "이름없음"
                        user_phone = user.phone or "00000000000"
                        # 전화번호에서 하이픈 제거
                        user_phone = user_phone.replace('-', '').replace(' ', '')
                except Exception as user_error:
                    print(f"⚠️ 사용자 정보 조회 실패: {str(user_error)}")
                    sys.stdout.flush()
            
            # 의료영상명
            medical_image_type = "의료영상"
            
            # 특수문자 제거 (파일명에 사용 불가능한 문자)
            user_name_safe = user_name.replace('/', '_').replace('\\', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('"', '_').replace('<', '_').replace('>', '_').replace('|', '_')
            medical_type_safe = medical_image_type.replace('/', '_').replace('\\', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('"', '_').replace('<', '_').replace('>', '_').replace('|', '_')
            
            # 파일명: 고객ID_이름_전화번호_의료영상.확장자
            saved_filename = f"{user_id}_{user_name_safe}_{user_phone}_{medical_type_safe}{file_extension}"
            file_path = os.path.join(checkup_dir, saved_filename)
            
            # 원본 파일 저장
            with open(file_path, 'wb') as f:
                f.write(file_bytes)
            
            print(f"💾 의료영상 원본 파일 저장 완료: {file_path}")
            sys.stdout.flush()
        except Exception as save_error:
            print(f"⚠️ 의료영상 파일 저장 실패 (계속 진행): {str(save_error)}")
            sys.stdout.flush()
            # 파일 저장 실패해도 계속 진행

        # DICOM 파일 처리 (촬영날짜 등 메타데이터만 추출하여 가볍게 처리)
        if file_extension == '.dcm':
            dicom_data = None
            dicom_buffer = None
            try:
                import pydicom
                from io import BytesIO
                import gc

                print("🔬 DICOM 파일 메타데이터 추출 중...")

                # DICOM 파일 읽기 (메타데이터 중심, 픽셀 데이터는 건너뜀)
                dicom_buffer = BytesIO(file_bytes)
                dicom_data = pydicom.dcmread(dicom_buffer, stop_before_pixels=True)

                # DICOM 메타데이터 출력 (디버깅용 - 가벼운 필드만)
                if hasattr(dicom_data, 'Modality'):
                    print(f"📋 Modality: {dicom_data.Modality}")
                if hasattr(dicom_data, 'StudyDescription'):
                    print(f"📋 Study: {dicom_data.StudyDescription}")
                
                # DICOM 촬영날짜 추출 (StudyDate 태그)
                if hasattr(dicom_data, 'StudyDate') and dicom_data.StudyDate:
                    try:
                        study_date_str = str(dicom_data.StudyDate)
                        # DICOM 날짜 형식: YYYYMMDD (예: 20240115)
                        if len(study_date_str) == 8 and study_date_str.isdigit():
                            # YYYY-MM-DD 형식으로 변환
                            shooting_date = f"{study_date_str[:4]}-{study_date_str[4:6]}-{study_date_str[6:8]}"
                            print(f"📅 DICOM 촬영날짜 추출: {shooting_date}")
                        else:
                            print(f"⚠️ DICOM StudyDate 형식이 올바르지 않음: {study_date_str}")
                    except Exception as date_error:
                        print(f"⚠️ DICOM 촬영날짜 파싱 실패: {str(date_error)}")

            except Exception as dicom_error:
                print(f"⚠️ DICOM 메타데이터 처리 중 오류 발생 (계속 진행): {str(dicom_error)}")
                # 메타데이터 추출 실패는致命적 오류가 아니므로 400을 반환하지 않고 계속 진행
            finally:
                # 메모리 해제 (명시적으로 삭제하여 즉시 가비지 컬렉션 유도)
                if dicom_data is not None:
                    del dicom_data
                if dicom_buffer is not None:
                    dicom_buffer.close()
                    del dicom_buffer
                # file_bytes도 DICOM 처리 후 즉시 해제 (메모리 절약)
                if 'file_bytes' in locals():
                    del file_bytes
                # 가비지 컬렉션 강제 실행 (메모리 즉시 해제)
                import gc
                gc.collect()
                print("🧹 DICOM 처리 메모리 해제 완료")

        # MIME 타입 결정
        mime_type = 'image/jpeg'
        if file_extension == '.png' or file_extension == '.dcm':
            # DICOM은 원본 그대로 저장 (AI 분석 시 변환)
            mime_type = 'image/png' if file_extension == '.png' else 'application/dicom'
        elif file_extension == '.webp':
            mime_type = 'image/webp'

        # AI 분석은 "AI 진단 받기" 버튼 클릭 시에만 수행
        # 파일 업로드 시에는 파일 저장만 수행하여 메모리 사용 최소화
        analysis_data = None
        print("ℹ️ 의료영상 파일 업로드 완료. AI 분석은 'AI 진단 받기' 버튼 클릭 시 수행됩니다.")
        print(f"💾 파일 경로: {file_path if 'file_path' in locals() else '저장 실패'}")
        sys.stdout.flush()

        # 촬영날짜는 DICOM 파일인 경우 위에서 추출됨 (shooting_date 변수에 저장됨)

        # 메모리 절약: base64 인코딩은 AI 분석 시에만 수행 (파일 경로만 반환)
        return jsonify({
            'success': True,
            'data': {
                'analysis': analysis_data,  # None 반환 (AI 진단 받기 시 생성)
                'filename': original_filename,
                'file_type': file_extension,
                'file_path': file_path if 'file_path' in locals() else None,  # 파일 경로 반환 (base64 대신)
                'mime_type': mime_type,
                'hira_imaging_info': None,  # AI 분석 후 image_type이 결정되면 조회
                'shooting_date': shooting_date  # DICOM 파일에서 추출한 촬영날짜 (자동 입력용)
            }
        })

    except MemoryError as e:
        print(f"❌ 의료영상 업로드 메모리 부족 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': '서버 메모리가 부족합니다. 파일 크기를 줄이거나 잠시 후 다시 시도해주세요.'
        }), 503
    except OSError as e:
        # 디스크 공간 부족 등 파일 시스템 오류
        print(f"❌ 의료영상 업로드 파일 시스템 오류: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': '파일 저장 중 오류가 발생했습니다. 잠시 후 다시 시도해주세요.'
        }), 503
    except Exception as e:
        error_msg = str(e)
        print(f"❌ 의료영상 업로드 오류: {error_msg}")
        import traceback
        traceback.print_exc()
        
        # 503 관련 오류 감지
        if '503' in error_msg or 'Service Unavailable' in error_msg or 'timeout' in error_msg.lower():
            return jsonify({
                'success': False,
                'error': '서버가 일시적으로 과부하 상태입니다. 잠시 후 다시 시도해주세요.'
            }), 503
        
        return jsonify({
            'success': False,
            'error': f'서버 오류가 발생했습니다: {error_msg}'
        }), 500

def calculate_input_hash(form, health_check_files=None, medical_image_files=None):
    """입력 데이터의 해시를 계산하여 동일한 입력인지 확인"""
    hash_data = {
        # 문진 내용
        'main_symptom': form.get('main_symptom', ''),
        'body_area': form.get('body_area', ''),
        'body_part': form.get('body_part', ''),
        'started_when': form.get('started_when', ''),
        'progression': form.get('progression', ''),
        'additional_symptoms': form.get('additional_symptoms', ''),
        'history': form.get('history', ''),
        'exposure': form.get('exposure', ''),
        'etc': form.get('etc', ''),
        'age': form.get('age'),
        'gender': form.get('gender', ''),
        # Harrison 필드들
        'onset_type': form.get('onset_type', ''),
        'aggravating_factors': form.get('aggravating_factors', ''),
        'relieving_factors': form.get('relieving_factors', ''),
        'pain_intensity': form.get('pain_intensity', ''),
        'pain_nature': form.get('pain_nature', ''),
        'chronic_diseases': json.dumps(form.get('chronic_diseases', []), sort_keys=True) if isinstance(form.get('chronic_diseases'), list) else form.get('chronic_diseases', ''),
        'heart_disease': form.get('heart_disease', False),
        'respiratory_disease': form.get('respiratory_disease', False),
        'cancer_history': form.get('cancer_history', ''),
        'surgery_history': form.get('surgery_history', ''),
        'current_medications': form.get('current_medications', ''),
        'anticoagulant': form.get('anticoagulant', False),
        'steroid': form.get('steroid', False),
        'allergies': form.get('allergies', ''),
        'smoking': form.get('smoking', ''),
        'smoking_amount': form.get('smoking_amount', ''),
        'alcohol': form.get('alcohol', ''),
        'alcohol_amount': form.get('alcohol_amount', ''),
        'sleep_hours': form.get('sleep_hours', ''),
        'stress_level': form.get('stress_level', ''),
        'family_history': form.get('family_history', ''),
        'recent_travel': form.get('recent_travel', ''),
        'trauma': form.get('trauma', ''),
        # 파일 정보 (용량이 작은 메타데이터만 사용)
        'health_check_files': [],
        'medical_image_files': []
    }
    
    # 건강검진 파일 정보 추가
    if health_check_files:
        for file in health_check_files:
            if file and file.filename:
                file.seek(0, 2)  # 파일 끝으로 이동
                file_size = file.tell()
                file.seek(0)  # 파일 시작으로 복귀
                hash_data['health_check_files'].append({
                    'filename': file.filename,
                    'size': file_size
                })
    
    # 의료영상 파일 정보 추가 (form에서 넘어온 메타데이터만 사용 - base64 등 대용량은 제외)
    # 프론트에서 medical_image_meta 필드로 파일명/크기/타입만 전달
    medical_image_meta = form.get('medical_image_meta', [])
    if isinstance(medical_image_meta, list):
        for img_meta in medical_image_meta:
            if isinstance(img_meta, dict):
                hash_data['medical_image_files'].append({
                    'filename': img_meta.get('filename', ''),
                    'size': img_meta.get('file_size', 0),
                    'file_type': img_meta.get('file_type', '')
                })
    
    # JSON 문자열로 변환하여 해시 계산
    hash_string = json.dumps(hash_data, sort_keys=True, ensure_ascii=False)
    input_hash = hashlib.sha256(hash_string.encode('utf-8')).hexdigest()
    
    return input_hash

# 메인 문진 처리
@app.route("/chat", methods=["POST"])
def chat():
<<<<<<< HEAD
    # 요청 수신 즉시 로그 출력 (Gunicorn worker가 요청을 받았는지 확인)
    print("=" * 80, flush=True)
    print("🔥 /chat 엔드포인트 요청 수신", flush=True)
    print(f"📋 Content-Type: {request.content_type}", flush=True)
    print(f"📋 Method: {request.method}", flush=True)
    print(f"📋 Remote Addr: {request.remote_addr}", flush=True)
    print(f"📋 URL: {request.url}", flush=True)
    content_length = request.headers.get('Content-Length')
    if content_length:
        try:
            size_mb = int(content_length) / (1024 * 1024)
            print(f"📋 요청 크기: {size_mb:.2f}MB ({content_length} bytes)", flush=True)
        except:
            print(f"📋 요청 크기: {content_length} bytes", flush=True)
    else:
        print("📋 요청 크기: 알 수 없음 (Content-Length 헤더 없음)", flush=True)
    sys.stdout.flush()
    
=======
    # 변수 초기화 (예외 처리에서 사용 가능하도록)
    form = {}
    user_id = None
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
    try:
        # JWT 토큰으로 사용자 인증
        token = request.headers.get('Authorization', '')
        print(f"📋 Authorization 헤더: {'있음' if token else '없음'}", flush=True)
        sys.stdout.flush()
        if token.startswith('Bearer '):
            token = token.replace('Bearer ', '')
        if token:
            try:
                payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
                user_id = payload['user_id']
                print(f"✅ 인증된 사용자 ID: {user_id}")
            except:
                print("⚠️ 토큰 인증 실패 - 비회원 문진으로 처리")

        # FormData 또는 JSON 요청 처리
        if request.content_type and 'multipart/form-data' in request.content_type:
            # FormData로 전송된 경우
            form = {}
            # JSON 필드 파싱
            for key in request.form:
                value = request.form[key]
                # JSON 문자열인 경우 파싱
                if value.startswith('{') or value.startswith('['):
                    try:
                        form[key] = json.loads(value)
                    except:
                        form[key] = value
                else:
                    form[key] = value
            
            # 건강검진 파일 처리
            health_check_files = request.files.getlist('health_check_files')
            health_check_exam_types = request.form.getlist('health_check_exam_types')
            
            print(f"📁 건강검진 파일 수신: {len(health_check_files)}개")
            
            # 각 건강검진 파일 분석 및 DB 저장
            analyzed_health_check_results = {}
            total_files = len([f for f in health_check_files if f and f.filename])
            print(f"📋 총 {total_files}개 건강검진 파일 처리 시작")
            sys.stdout.flush()
            
            # 파일 처리 시작 시간 기록 (타임아웃 방지)
            import time
            processing_start_time = time.time()
            max_processing_time = 600  # 최대 10분 (여러 파일 처리 시간 확보)
            
            for idx, file in enumerate(health_check_files):
                if not file or file.filename == '':
                    continue
                
                # 처리 시간 확인 (여러 파일 처리 시간 확보)
                elapsed_time = time.time() - processing_start_time
                if elapsed_time > max_processing_time:
                    print(f"⚠️ 파일 처리 시간이 {max_processing_time}초를 초과했습니다. 처리된 파일로 계속 진행합니다.")
                    sys.stdout.flush()
                    # break 대신 continue로 변경하여 이미 처리된 파일로 계속 진행
                    # 하지만 너무 오래 걸리면 중단 (안전장치)
                    if elapsed_time > max_processing_time * 1.5:  # 15분 초과 시에만 중단
                        print(f"⚠️ 처리 시간이 {max_processing_time * 1.5}초를 초과하여 중단합니다.")
                        break
                    continue
                
                exam_type = health_check_exam_types[idx] if idx < len(health_check_exam_types) else 'general'
                print(f"🔍 [{idx+1}/{total_files}] {exam_type} 검진 파일 분석 시작: {file.filename} (경과 시간: {elapsed_time:.1f}초)")
                sys.stdout.flush()
                
                try:
                    # 파일 읽기
                    file_bytes = file.read()
                    file.seek(0)  # 파일 포인터 리셋
                    
                    # 파일 크기 확인 (10MB 제한 - 일반건강검진 파일은 기본이므로 크기 제한 완화)
                    file_size_mb = len(file_bytes) / (1024 * 1024)
                    if file_size_mb > 10:
                        print(f"⚠️ 파일 크기가 너무 큽니다 ({file_size_mb:.2f}MB). 10MB 이하만 처리 가능합니다.")
                        sys.stdout.flush()
                        continue
                    
                    print(f"📋 파일 크기: {file_size_mb:.2f}MB")
                    sys.stdout.flush()
                    
                    # 파일 형식 감지
                    detected_extension = detect_file_type(file_bytes)
                    filename_extension = os.path.splitext(file.filename)[1].lower()
                    file_extension = detected_extension if detected_extension in ['.jpg', '.jpeg', '.png', '.webp', '.pdf'] else filename_extension
                    
                    # CheckUp 폴더에 파일 저장 (고객ID_이름_전화번호 형식)
                    try:
                        checkup_dir = os.path.join(os.path.dirname(__file__), 'CheckUp')
                        if not os.path.exists(checkup_dir):
                            os.makedirs(checkup_dir)
                            print(f"📁 CheckUp 폴더 생성: {checkup_dir}")
                        
                        # 사용자 정보 조회
                        user_name = "비회원"
                        user_phone = "00000000000"
                        
                        if user_id:
                            try:
                                user = User.query.get(user_id)
                                if user:
                                    user_name = user.name or "이름없음"
                                    user_phone = user.phone or "00000000000"
                                    # 전화번호에서 하이픈 제거
                                    user_phone = user_phone.replace('-', '').replace(' ', '')
                            except Exception as user_error:
                                print(f"⚠️ 사용자 정보 조회 실패: {str(user_error)}")
                                sys.stdout.flush()
                        
                        # 건강검진명 매핑
                        exam_type_map = {
                            'general': '일반건강검진',
                            'stomach': '위암검진',
                            'liver': '간암검진',
                            'colon': '대장암검진',
                            'cardiovascular': '심혈관검진'
                        }
                        exam_type_kr = exam_type_map.get(exam_type.lower(), exam_type)
                        
                        # 특수문자 제거 (파일명에 사용 불가능한 문자)
                        user_name_safe = user_name.replace('/', '_').replace('\\', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('"', '_').replace('<', '_').replace('>', '_').replace('|', '_')
                        exam_type_safe = exam_type_kr.replace('/', '_').replace('\\', '_').replace(':', '_').replace('*', '_').replace('?', '_').replace('"', '_').replace('<', '_').replace('>', '_').replace('|', '_')
                        
                        # 파일명: 고객ID_이름_전화번호_건강검진명.확장자
                        saved_filename = f"{user_id}_{user_name_safe}_{user_phone}_{exam_type_safe}{file_extension}"
                        file_path = os.path.join(checkup_dir, saved_filename)
                        
                        # 파일 저장
                        with open(file_path, 'wb') as f:
                            f.write(file_bytes)
                        
                        print(f"💾 {exam_type} 검진 파일 저장 완료: {file_path}")
                        sys.stdout.flush()
                    except Exception as save_error:
                        print(f"⚠️ {exam_type} 검진 파일 저장 실패 (계속 진행): {str(save_error)}")
                        sys.stdout.flush()
                        # 파일 저장 실패해도 OCR 처리는 계속 진행
                    
                    # OCR 처리 (타임아웃 방지를 위해 최적화)
                    file_ocr_start = time.time()
                    print(f"🔍 OCR 처리 시작...")
                    sys.stdout.flush()
                    try:
                        # OCR 처리 (여러 파일 처리 시간 확보를 위해 시간 제한 완화)
                        ocr_text = extract_text_from_image(file_bytes, file_extension)
                        ocr_elapsed = time.time() - file_ocr_start
                        print(f"✅ OCR 완료: {len(ocr_text)} 문자 추출 (소요 시간: {ocr_elapsed:.1f}초)")
                        sys.stdout.flush()
                    except Exception as ocr_error:
                        ocr_elapsed = time.time() - file_ocr_start
                        print(f"❌ OCR 처리 실패 (소요 시간: {ocr_elapsed:.1f}초): {str(ocr_error)}")
                        sys.stdout.flush()
                        # OCR 실패해도 다음 파일 처리 계속
                        continue
                    
                    # 건강검진 데이터 파싱
                    parse_start = time.time()
                    print(f"🔍 건강검진 데이터 파싱 시작...")
                    sys.stdout.flush()
                    try:
                        health_data = parse_health_check_data_improved(ocr_text)
                        parse_elapsed = time.time() - parse_start
                        print(f"✅ 파싱 완료 (소요 시간: {parse_elapsed:.1f}초)")
                        sys.stdout.flush()
                    except Exception as parse_error:
                        parse_elapsed = time.time() - parse_start
                        print(f"❌ 파싱 실패 (소요 시간: {parse_elapsed:.1f}초): {str(parse_error)}")
                        sys.stdout.flush()
                        # 파싱 실패해도 다음 파일 처리 계속
                        continue
                    
                    if health_data:
                        # exam_type 설정
                        health_data['exam_type'] = exam_type
                        
                        # 분석 결과 저장
                        analyzed_health_check_results[exam_type] = health_data
                        print(f"✅ {exam_type} 검진 분석 완료 및 결과 저장")
                        sys.stdout.flush()
                        
                        # DB에 저장 (회원인 경우)
                        saved_health_check_id = None
                        if user_id:
                            try:
                                health_check = HealthCheckData(
                                    user_id=user_id,
                                    consultation_id=None,
                                    exam_date=health_data.get('exam_date'),
                                    institution_name=health_data.get('institution_name'),
                                    exam_type=health_data.get('exam_type'),
                                    height=health_data.get('height'),
                                    weight=health_data.get('weight'),
                                    bmi=health_data.get('bmi'),
                                    waist_circumference=health_data.get('waist_circumference'),
                                    vision_left=health_data.get('vision_left'),
                                    vision_right=health_data.get('vision_right'),
                                    hearing_left=health_data.get('hearing_left'),
                                    hearing_right=health_data.get('hearing_right'),
                                    blood_pressure_systolic=health_data.get('blood_pressure_systolic'),
                                    blood_pressure_diastolic=health_data.get('blood_pressure_diastolic'),
                                    blood_pressure_status=health_data.get('blood_pressure_status'),
                                    hemoglobin=health_data.get('hemoglobin'),
                                    hemoglobin_status=health_data.get('hemoglobin_status'),
                                    blood_sugar=health_data.get('blood_sugar'),
                                    blood_sugar_status=health_data.get('blood_sugar_status'),
                                    total_cholesterol=health_data.get('total_cholesterol'),
                                    hdl_cholesterol=health_data.get('hdl_cholesterol'),
                                    ldl_cholesterol=health_data.get('ldl_cholesterol'),
                                    triglycerides=health_data.get('triglycerides'),
                                    cholesterol_status=health_data.get('cholesterol_status'),
                                    ast=health_data.get('ast'),
                                    alt=health_data.get('alt'),
                                    gamma_gtp=health_data.get('gamma_gtp'),
                                    creatinine=health_data.get('creatinine'),
                                    egfr=health_data.get('egfr'),
                                    kidney_status=health_data.get('kidney_status'),
                                    urine_protein=health_data.get('urine_protein'),
                                    urinalysis=health_data.get('urinalysis'),
                                    chest_disease=health_data.get('chest_disease'),
                                    oral_exam=health_data.get('oral_exam'),
                                    fecal_occult_blood=health_data.get('fecal_occult_blood'),
                                    colon_exam_value=health_data.get('colon_exam_value'),
                                    stomach_exam=health_data.get('stomach_exam'),
                                    liver_exam=health_data.get('liver_exam'),
                                    afp=health_data.get('afp'),
                                    doctor_recommendation=health_data.get('doctor_recommendation')
                                )
                                db.session.add(health_check)
                                db.session.commit()
                                saved_health_check_id = health_check.id
                                print(f"✅ {exam_type} 검진 데이터 DB 저장 완료 (ID: {saved_health_check_id})")
                            except Exception as db_error:
                                print(f"❌ {exam_type} 검진 데이터 DB 저장 실패: {str(db_error)}")
                                db.session.rollback()
                        
                        # 분석 결과는 이미 위에서 저장됨
                        print(f"✅ {exam_type} 검진 파일 분석 완료: {file.filename}")
                        sys.stdout.flush()
                    else:
                        print(f"⚠️ {exam_type} 검진 데이터 파싱 실패: {file.filename}")
                except Exception as parse_error:
                    print(f"❌ {exam_type} 검진 파일 분석 오류: {str(parse_error)}")
                    import traceback
                    traceback.print_exc()
                    sys.stdout.flush()
                    # 오류 발생해도 다음 파일 처리 계속
                    continue
            
            total_elapsed = time.time() - processing_start_time
            print(f"📋 건강검진 파일 처리 완료: {len(analyzed_health_check_results)}개 성공 (총 소요 시간: {total_elapsed:.1f}초)")
            sys.stdout.flush()
            
            # 분석된 건강검진 결과를 form에 추가
            if analyzed_health_check_results:
                form['health_check_results'] = analyzed_health_check_results
                print(f"✅ 건강검진 분석 결과 {len(analyzed_health_check_results)}개 유형 추가됨")
        else:
            # JSON 요청 처리
<<<<<<< HEAD
            print("📋 JSON 요청으로 처리")
            sys.stdout.flush()
            form = request.json
            if not form:
                print("⚠️ JSON 데이터가 없습니다.")
                sys.stdout.flush()
            else:
                print(f"📋 JSON 데이터 수신: {list(form.keys()) if form else '없음'}")
                sys.stdout.flush()
=======
            form = request.json if request.json is not None else {}
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
            health_check_files = None

        # 🔍 입력 해시 계산 및 기존 결과 조회 (회원인 경우만)
        input_hash = None
        existing_result = None
        if user_id:
            try:
                input_hash = calculate_input_hash(form, health_check_files)
                print(f"🔍 입력 해시 계산 완료: {input_hash[:16]}...")
                
                # DB에서 동일한 해시를 가진 기존 분석 결과 조회
                existing_consultation = MedicalConsultation.query.filter_by(
                    user_id=user_id,
                    input_hash=input_hash
                ).order_by(MedicalConsultation.created_at.desc()).first()
                
                if existing_consultation and existing_consultation.analysis_result_json:
                    try:
                        existing_result = json.loads(existing_consultation.analysis_result_json)
                        print(f"✅ 기존 분석 결과 발견 (ID: {existing_consultation.id}, 생성일: {existing_consultation.created_at})")
                        print(f"   → API 호출 없이 기존 결과 반환")
                    except Exception as parse_error:
                        print(f"⚠️ 기존 결과 JSON 파싱 실패: {str(parse_error)}")
                        existing_result = None
                else:
                    print(f"ℹ️ 기존 분석 결과 없음 → 새로 분석 수행")
            except Exception as hash_error:
                print(f"⚠️ 입력 해시 계산 실패: {str(hash_error)}")
                import traceback
                traceback.print_exc()
        
        # 기존 결과가 있으면 바로 반환
        if existing_result:
            print("=" * 100)
            print("✅ 기존 분석 결과 반환 (API 호출 없음)")
            print("=" * 100)
            return jsonify(existing_result)

        # 🔍 백엔드 수신 데이터 상세 로그
        print("=" * 100)
        print("🔍 [백엔드] /chat 엔드포인트 - 수신된 Harrison 필드 확인:")
        print(f"  onset_type: '{form.get('onset_type')}' (type: {type(form.get('onset_type'))})")
        print(f"  aggravating_factors: '{form.get('aggravating_factors')}' (type: {type(form.get('aggravating_factors'))})")
        print(f"  relieving_factors: '{form.get('relieving_factors')}' (type: {type(form.get('relieving_factors'))})")
        print(f"  pain_intensity: '{form.get('pain_intensity')}' (type: {type(form.get('pain_intensity'))})")
        print(f"  pain_nature: '{form.get('pain_nature')}' (type: {type(form.get('pain_nature'))})")
        print(f"  smoking: '{form.get('smoking')}' (type: {type(form.get('smoking'))})")
        print(f"  alcohol: '{form.get('alcohol')}' (type: {type(form.get('alcohol'))})")
        print(f"  sleep_hours: '{form.get('sleep_hours')}' (type: {type(form.get('sleep_hours'))})")
        print(f"  stress_level: '{form.get('stress_level')}' (type: {type(form.get('stress_level'))})")
        print(f"  family_history: '{form.get('family_history')}' (type: {type(form.get('family_history'))})")
        print(f"  recent_travel: '{form.get('recent_travel')}' (type: {type(form.get('recent_travel'))})")
        print(f"  trauma: '{form.get('trauma')}' (type: {type(form.get('trauma'))})")
        print("=" * 100)
        sys.stdout.flush()

        # 동의보감 데이터 검색 (환경변수로 비활성화 가능 - 메모리 절약)
        donguibogam_results = []
        if not os.getenv('DISABLE_DONGUIBOGAM'):
            symptoms_keywords = [
                form.get('main_symptom', ''),
                form.get('additional_symptoms', ''),
                form.get('body_part', ''),
            ]
            donguibogam_results = search_donguibogam(
                symptoms=symptoms_keywords,
                body_area=form.get('body_area'),
                main_symptom=form.get('main_symptom')
            )

        # 동의보감 정보를 프롬프트에 추가
        donguibogam_context = ""
        if donguibogam_results:
            donguibogam_context = "\n\n동의보감 관련 참고 자료:\n"
            for idx, result in enumerate(donguibogam_results[:3], 1):  # 상위 3개만
                # 따옴표를 이스케이프하여 f-string 문법 오류 방지
                content = str(result['content']).replace('"""', '""" ')
                category = str(result['category']).replace('"""', '""" ')
                donguibogam_context += f"\n{idx}. {category}:\n{content}\n"
            print(f"📚 동의보감 검색 결과: {len(donguibogam_results)}개 발견")

        # 건강검진 데이터 컨텍스트 생성
        health_check_context = ""
        health_check_data = form.get('health_check_data')
        if health_check_data:
            health_check_context = "\n\n건강검진 결과 (최근 검진 데이터):\n"
            if health_check_data.get('blood_pressure'):
                health_check_context += f"- 혈압: {health_check_data['blood_pressure']}\n"
            if health_check_data.get('blood_sugar'):
                health_check_context += f"- 공복혈당: {health_check_data['blood_sugar']}\n"
            if health_check_data.get('cholesterol'):
                health_check_context += f"- 총 콜레스테롤: {health_check_data['cholesterol']}\n"
            if health_check_data.get('bmi'):
                health_check_context += f"- BMI: {health_check_data['bmi']}\n"
            if health_check_data.get('other_findings'):
                other_findings = str(health_check_data['other_findings']).replace('"""', '""" ')
                health_check_context += f"- 종합소견: {other_findings}\n"
            print(f"🏥 건강검진 데이터 포함됨: {list(health_check_data.keys())}")

        # 의료영상 데이터 AI 분석 수행
        medical_image_context = ""
        medical_image_data = form.get('medical_image_data')
        medical_image_meta = form.get('medical_image_meta', [])  # 촬영날짜 포함 메타데이터
        medical_image_analyses = []
        
        # medical_image_meta를 filename을 키로 하는 딕셔너리로 변환 (촬영날짜 조회용)
        meta_dict = {}
        if isinstance(medical_image_meta, list):
            for meta in medical_image_meta:
                if isinstance(meta, dict):
                    filename = meta.get('filename', '')
                    if filename:
                        meta_dict[filename] = meta
        
        if medical_image_data:
            print(f"🔬 의료영상 데이터 분석 시작: {len(medical_image_data) if isinstance(medical_image_data, list) else 1}개 파일")
            
            # medical_image_data가 리스트인 경우와 단일 객체인 경우 모두 처리
            image_list = medical_image_data if isinstance(medical_image_data, list) else [medical_image_data]
            
            for idx, image_data in enumerate(image_list):
                if not image_data:
                    continue
                    
                # base64_image 또는 file_path 중 하나를 사용
                base64_image = image_data.get('base64_image')
                file_path = image_data.get('file_path')
                mime_type = image_data.get('mime_type', 'image/jpeg')
                filename = image_data.get('filename', f'의료영상_{idx+1}')
                
                # 촬영날짜 조회 (메타데이터에서)
                shooting_date = ''
                if filename in meta_dict:
                    shooting_date = meta_dict[filename].get('shooting_date', '')
                
                # base64_image가 없으면 file_path에서 파일을 읽어서 base64로 변환 (메모리 절약)
                if not base64_image and file_path:
                    try:
                        from io import BytesIO
                        from PIL import Image
                        
                        print(f"📂 파일 경로에서 이미지 읽기: {file_path}")
                        
                        # 파일이 존재하는지 확인
                        if not os.path.exists(file_path):
                            print(f"⚠️ {filename}: 파일 경로가 존재하지 않습니다: {file_path}")
                            continue
                        
                        # 파일 읽기
                        with open(file_path, 'rb') as f:
                            file_bytes = f.read()
                        
                        # DICOM 파일인 경우 PNG로 변환
                        file_extension = os.path.splitext(file_path)[1].lower()
                        if file_extension == '.dcm':
                            try:
                                import pydicom
                                dicom_data = pydicom.dcmread(BytesIO(file_bytes))
                                pixel_array = dicom_data.pixel_array
                                
                                # 픽셀 데이터를 0-255 범위로 정규화
                                if pixel_array.max() > 255:
                                    pixel_array = ((pixel_array - pixel_array.min()) / (pixel_array.max() - pixel_array.min()) * 255).astype(np.uint8)
                                else:
                                    pixel_array = pixel_array.astype(np.uint8)
                                
                                # PIL Image로 변환
                                if len(pixel_array.shape) == 2:
                                    image = Image.fromarray(pixel_array, mode='L')
                                else:
                                    image = Image.fromarray(pixel_array)
                                
                                # PNG로 변환
                                buffer = BytesIO()
                                image.save(buffer, format='PNG')
                                file_bytes = buffer.getvalue()
                                mime_type = 'image/png'
                                print(f"✅ DICOM → PNG 변환 완료: {len(file_bytes)} bytes")
                            except Exception as dicom_error:
                                print(f"⚠️ DICOM 변환 실패, 원본 사용: {str(dicom_error)}")
                        
                        # base64 인코딩
                        base64_image = base64.b64encode(file_bytes).decode('utf-8')
                        print(f"✅ base64 인코딩 완료: {len(base64_image)} characters")
                        
                        # 메모리 해제
                        del file_bytes
                        if 'image' in locals():
                            del image
                        if 'buffer' in locals():
                            del buffer
                        
                    except Exception as file_error:
                        print(f"⚠️ {filename}: 파일 읽기/변환 실패: {str(file_error)}")
                        continue
                
                if not base64_image:
                    print(f"⚠️ {filename}: base64 이미지 데이터가 없고 파일 경로도 없습니다.")
                    continue
                
                try:
                    print(f"🔬 {filename} AI 분석 중...")
                    
                    analysis_prompt = """이 의료 영상을 기술적으로 분석하고 다음 JSON 형식으로 응답해주세요:

{
  "image_type": "영상 종류 (X-ray, CT, MRI, 초음파 등)",
  "imaging_angle": "촬영 각도/방향 (AP, Lateral, Axial 등)",
  "anatomical_structures": "관찰되는 주요 장기 및 해부학적 구조물",
  "organ_status": {
    "size": "크기 (정상 범위 대비 비대/위축 여부)",
    "shape": "형태 및 윤곽 (대칭성, 경계 명확성)",
    "density": "밀도/신호 강도 (정상 대비 증가/감소)",
    "position": "위치 (정상 위치 대비 변위 여부)",
    "abnormalities": "석회화, 결절, 종괴 등의 이상 소견"
  },
  "surrounding_structures": "인접 장기/조직과의 관계, 공간 점유/압박 소견",
  "special_findings": "음영 변화, 밀도 분포, 비정상 신호/패턴 등 특이 소견",
  "clinical_recommendations": "전문의 확인 필요 소견, 추가 검사 권장사항, 추적 관찰 필요 부분"
}

**중요**:
- 반드시 위 JSON 형식으로만 응답하세요.
- 각 항목은 간결하지만 기술적으로 정확하게 기술하세요.
- 값이 없는 경우 "특이사항 없음" 또는 "해당없음"으로 표시하세요.
- 이는 영상의 기술적 특징 분석이며, 최종 진단은 전문의의 판단이 필요합니다."""

                    vision_messages = [
                        {
                            "role": "system",
                            "content": "당신은 의료 영상 분석 전문가입니다. 영상에서 관찰되는 해부학적 구조와 장기의 상태를 기술적으로 분석합니다. 반드시 요청된 JSON 형식으로만 응답하며, 크기, 형태, 밀도, 위치 등을 객관적으로 기술합니다. 확정적 진단은 피하고 '~으로 보임', '~시사함' 등의 표현을 사용합니다."
                        },
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": analysis_prompt
                                },
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:{mime_type};base64,{base64_image}"
                                    }
                                }
                            ]
                        }
                    ]

                    # Vision API 호출
                    vision_response = call_openai_with_fallback(
                        model="openai/gpt-4o-mini",  # Vision 지원 모델
                        messages=vision_messages,
                        temperature=0.3,  # JSON 생성을 위해 낮은 temperature
                        max_tokens=1500
                    )

                    ai_analysis_text = vision_response.choices[0].message.content
                    print(f"✅ {filename} AI 분석 완료: {len(ai_analysis_text)} characters")

                    # JSON 파싱 시도
                    analysis_data = {}
                    try:
                        json_text = ai_analysis_text
                        if '```json' in json_text:
                            json_text = json_text.split('```json')[1].split('```')[0].strip()
                        elif '```' in json_text:
                            json_text = json_text.split('```')[1].split('```')[0].strip()

                        analysis_data = json.loads(json_text)
                        print(f"✅ {filename} JSON 파싱 성공")
                    except Exception as json_error:
                        print(f"⚠️ {filename} JSON 파싱 실패, 원본 텍스트 사용: {str(json_error)}")
                        analysis_data = {'raw_analysis': ai_analysis_text}

                    # 분석 결과 저장 (촬영날짜 포함)
                    medical_image_analyses.append({
                        'filename': filename,
                        'analysis': analysis_data,
                        'shooting_date': shooting_date  # 촬영날짜 추가
                    })
                    
                    # 컨텍스트에 추가
                    medical_image_context += f"\n\n의료영상 {idx+1} ({filename}):\n"
                    if analysis_data.get('image_type'):
                        medical_image_context += f"- 영상 종류: {analysis_data['image_type']}\n"
                    if analysis_data.get('anatomical_structures'):
                        medical_image_context += f"- 관찰 구조물: {analysis_data['anatomical_structures']}\n"
                    if analysis_data.get('organ_status', {}).get('abnormalities'):
                        medical_image_context += f"- 이상 소견: {analysis_data['organ_status']['abnormalities']}\n"
                    if analysis_data.get('clinical_recommendations'):
                        medical_image_context += f"- 권고사항: {analysis_data['clinical_recommendations']}\n"
                    
                    # HIRA 의료영상 정보 조회
                    if analysis_data.get('image_type'):
                        try:
                            hira_imaging_info = get_medical_imaging_info(analysis_data['image_type'])
                            if hira_imaging_info:
                                medical_image_analyses[-1]['hira_imaging_info'] = hira_imaging_info
                        except Exception as hira_error:
                            print(f"⚠️ HIRA 의료영상 정보 조회 실패: {str(hira_error)}")
                    
                except Exception as ai_error:
                    print(f"⚠️ {filename} AI 분석 실패: {str(ai_error)}")
                    # 촬영날짜 조회 (메타데이터에서)
                    shooting_date = ''
                    if filename in meta_dict:
                        shooting_date = meta_dict[filename].get('shooting_date', '')
                    medical_image_analyses.append({
                        'filename': filename,
                        'analysis': {'raw_analysis': f"AI 영상 분석을 생성하지 못했습니다: {str(ai_error)}"},
                        'shooting_date': shooting_date  # 촬영날짜 추가
                    })
            
            if medical_image_context:
                print(f"✅ 의료영상 분석 완료: {len(medical_image_analyses)}개 파일")
            else:
                print(f"⚠️ 의료영상 분석 결과가 없습니다.")

        # f-string 내부에 들어갈 폼 데이터를 안전하게 처리
        def safe_str(value):
            """따옴표를 이스케이프하여 f-string 문법 오류 방지"""
            return str(value).replace('"""', '""" ') if value else ''

        prompt = f"""
        당신은 Harrison 내과학 기반의 증상 분석 및 진단 보조 AI입니다.

        환자 기본 정보:
        - 나이: {safe_str(form.get('age'))}
        - 성별: {safe_str(form.get('gender'))}
        {health_check_context}
        {medical_image_context}

        문진 결과:
        - 주요 증상: {safe_str(form.get('main_symptom'))}
        - 통증 부위: {safe_str(form.get('body_area', '미입력'))} > {safe_str(form.get('body_part', '미입력'))}
        - 증상 시작: {safe_str(form.get('started_when'))}
        - 증상 경과: {safe_str(form.get('progression'))}
        - 동반 증상: {safe_str(form.get('additional_symptoms'))}
        - 과거 병력/복용약: {safe_str(form.get('history'))}
        - 감염 노출/여행: {safe_str(form.get('exposure'))}
        - 기타: {safe_str(form.get('etc'))}
        {donguibogam_context}

        ================================================
        [!] STEP 1: RED FLAGS 체크 (최우선)
        ================================================
        다음 응급 신호가 있는지 확인하세요:
        - 의식 변화, 혼미
        - 호흡곤란, 호흡수 증가
        - 40도 이상 고열
        - 흉통 + 발한 + 방사통
        - 신경학적 결손(구음장애, 편측마비)
        - 지속 구토, 탈수
        - 토혈/혈변
        - 심한 복통 + 반발통
        - 급격한 체중 감소

        [!] RED FLAG 감지 시 즉시 응급실 방문 권고 메시지 출력 후 진단 중단

        ================================================
        [2] STEP 2: 증상 기반 계통 분류
        ================================================
        환자의 증상을 다음 계통으로 분류하세요:

        [A] 호흡기계
        - 주증상: 기침, 가래, 호흡곤란, 천명, 흉통, 발열
        - 주요 감별:
          * 급성 기침 -> 감기/인후염, 폐렴
          * 만성 기침 >8주 -> 후비루, 천식, GERD, 폐암
          * 천명 -> 천식/COPD
        - 필요 검사: X-ray, CBC, CRP, SpO2

        [B] 심혈관계
        - 주증상: 흉통, 두근거림, 실신, 부종
        - 감별:
          * 운동 시 흉통 -> 협심증
          * 지속 통증 -> 심근경색
          * 날카로운 통증 -> 심낭염
        - 필요 검사: EKG, Troponin, 혈압

        [C] 소화기계
        - 주증상: 복통, 설사, 변비, 속쓰림, 구토
        - 위치별 감별:
          * 우상복부 -> 담낭염/간염
          * 상복부 -> 위염/궤양/췌장염
          * 우하복부 -> 충수염
        - 필요 검사: CBC, 복부초음파, 간기능

        [D] 신경계
        - 주증상: 두통, 어지러움, 마비
        - 감별:
          * 갑작스런 두통 -> 지주막하출혈
          * 회전성 어지러움 -> 뇌졸중 vs BPPV
          * 한쪽 약화 -> 중풍
        - 필요 검사: FAST, 신경학적 진찰

        [E] 내분비계
        - 주증상: 갈증, 체중 변화, 피로, 손떨림
        - 감별:
          * 다뇨+갈증 -> 당뇨
          * 손떨림+체중감소 -> 갑상선항진
          * 추위민감 -> 갑상선저하
        - 필요 검사: 혈당, 갑상선 기능

        ================================================
        [3] STEP 3: 질환 확률 스코어링
        ================================================
        Harrison 내과학 기반으로 가능성 있는 질환을 확률(%)로 제시하세요.

        예시:
        [질환 확률 분석]
        1. 급성 기관지염 (35%)
        2. 상기도 감염 (30%)
        3. 천식 악화 (20%)
        4. 폐렴 (10%)
        5. COPD 악화 (5%)

        ================================================
        [4] STEP 4: 검사 추천 알고리즘
        ================================================
        증상별 1차 검사를 명확히 제시하세요:

        [권장 검사]
        1차 필수 검사:
        - (구체적인 검사 항목)
        - (예상 비용 및 소요 시간)

        2차 정밀 검사 (필요 시):
        - (구체적인 검사 항목)

        ================================================
        [5] STEP 5: 초기 치료 가이드
        ================================================
        1차 진료 기준의 초기 치료 방향을 제시하세요.

        [1차 치료 방향]
        - 약물 치료: (구체적인 약물명 및 용법)
        - 생활 관리: (구체적인 지침)
        - 경과 관찰: (언제 재방문해야 하는지)

        ================================================
        [OUTPUT] 최종 응답 형식
        ================================================

        [RED FLAGS 체크]
        - (응급 신호 유무)

        [증상 계통 분류]
        - 해당 계통: (호흡기/심혈관/소화기/신경/내분비)
        - 주요 증상 분석

        [질환 확률 분석]
        1. 질환명 (확률%)
        2. ...

        [권장 검사]
        - 1차 검사:
        - 2차 검사:

        [치료 및 병원 안내]
        반드시 아래 형식의 표를 작성하세요. 진단한 질병에 맞는 실제 치료 방법들을 포함해야 합니다.

        | 치료 방법명 | 치료 효과 | 주요 부작용 | 평균 치유율(%) | 사망률(%) | 평균 비용(만원) | 병원명 | 진료과 | 예약 |
        | --- | --- | --- | --- | --- | --- | --- | --- | --- |
        | (실제 치료법 1) | (구체적 효과) | (실제 부작용) | (통계 기반 수치) | (통계 기반 수치) | (실제 비용) | (실제 병원 이름) | (해당 진료과) | (예약 정보) |
        | (실제 치료법 2) | (구체적 효과) | (실제 부작용) | (통계 기반 수치) | (통계 기반 수치) | (실제 비용) | (실제 병원 이름) | (해당 진료과) | (예약 정보) |

        [!] 주의: 반드시 환자의 증상과 진단한 질병에 맞는 실제 치료 방법을 작성하세요.
        [!] 병원명 컬럼에는 실제 존재하는 병원 이름(예: 서울대학교병원, 삼성서울병원, 자혜내과의원 등)을 작성하세요.

        [!] 중요: 암 진단은 의료 전문가의 정밀 검사와 전문의 판단이 필요합니다. AI는 암 진단을 할 수 없으며, 증상만으로 암 가능성을 판단하는 것은 매우 위험합니다. [암 가능성 판단] 섹션은 생성하지 마세요.

        ================================================

        [!] 주의사항:
        - ** 같은 강조 문자, ### 기호는 사용하지 마세요
        - 마크다운 헤더(#, ##)는 사용 가능합니다
        - 표는 반드시 | 기호로 구분하세요
        """

        messages = [
            {"role": "system", "content": "당신은 의료 상담을 도와주는 AI 진단 도우미입니다."},
            {"role": "user", "content": prompt}
        ]

        # fallback 사용 여부 플래그 초기화
        fallback_used = False
        
        try:
            # 저렴한 모델 우선 시도 (OpenRouter에서 gpt-3.5-turbo는 매우 저렴)
            response = call_openai_with_fallback(
                model="openai/gpt-3.5-turbo",  # 또는 "meta-llama/llama-3.1-8b-instruct:free" (무료)
                messages=messages,
                temperature=0.7,
                max_tokens=2000
            )
            reply = response.choices[0].message.content
            fallback_used = False
        except Exception as model_error:
            error_str = str(model_error)
            print(f"⚠️ GPT-4o 모델 오류, 대체 모델 시도: {error_str}")

            # API 크레딧 부족 또는 모든 키 실패인 경우 fallback 응답 사용
            if "모든 API 키" in error_str or "크레딧" in error_str.lower() or "credit" in error_str.lower():
                print(f"💡 API 크레딧 부족 감지 - 동의보감 기반 fallback 응답 생성")
                reply = generate_fallback_response(form, donguibogam_results)
                fallback_used = True
            # MODEL_ERROR인 경우 대체 모델로 시도
            elif "MODEL_ERROR" in error_str:
                try:
                    response = call_openai_with_fallback(
                        model="gpt-3.5-turbo",
                        messages=messages,
                        temperature=0.7,
                        max_tokens=2000
                    )
                    reply = response.choices[0].message.content
                    fallback_used = False
                except Exception as backup_error:
                    backup_error_str = str(backup_error)
                    # 대체 모델도 크레딧 부족인 경우 fallback 사용
                    if "모든 API 키" in backup_error_str or "크레딧" in backup_error_str.lower():
                        print(f"💡 대체 모델도 크레딧 부족 - fallback 응답 생성")
                        reply = generate_fallback_response(form, donguibogam_results)
                        fallback_used = True
                    else:
                        print(f"❌ 대체 모델도 실패: {str(backup_error)}")
                        raise backup_error
            else:
                raise model_error

        print("✅ GPT 응답:", flush=True)
        print(reply, flush=True)

        cancers = list(CANCER_API_ENDPOINTS.keys())  # 암 리스트
        cancer_match = None

        # 암 가능성 파악 (대괄호 형식과 마크다운 헤더 형식 모두 지원)
        # [암 가능성 판단] 섹션은 위험하므로 제거 - 암 진단은 전문의만 가능
        # AI 응답에서 [암 가능성 판단] 섹션 제거
        if '[암 가능성 판단]' in reply:
            # 암 가능성 판단 섹션을 제거
            parts = reply.split('[암 가능성 판단]')
            if len(parts) > 1:
                # 섹션 제목부터 다음 섹션 또는 끝까지 제거
                cancer_section_text = parts[1].split('[')[0].split('##')[0].split('[NOTE]')[0]
                reply = parts[0] + '[NOTE]' + parts[1].split('[NOTE]')[1] if '[NOTE]' in parts[1] else parts[0]
                print(f"⚠️ [암 가능성 판단] 섹션 제거됨 (안전상 이유)")
        
        # 암 정보는 건강검진 데이터나 의료영상에서만 추출
        cancer_match = None

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 🏥 건강보험심사평가원 API - 실제 병원 정보 조회
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        hospital_list = []

        # AI 응답에서 진단한 질병명 추출 (질환 확률 분석 섹션에서 1순위 질병 추출)
        diagnosed_disease = None
        # 대괄호 형식과 마크다운 헤더 형식 모두 지원
        disease_section = None
        if '[질환 확률 분석]' in reply:
            disease_section = reply.split('[질환 확률 분석]')[1].split('[')[0]
        elif '## 질환 확률 분석' in reply or '## 질환 확률' in reply:
            # 마크다운 헤더 형식 지원
            parts = reply.split('## 질환 확률 분석')
            if len(parts) > 1:
                # 다음 헤더나 섹션까지 추출
                next_section = parts[1].split('##')[0].split('[질환')[0]
                disease_section = next_section
        
        if disease_section:
            lines = disease_section.strip().split('\n')
            for line in lines:
                if line.strip() and ('1.' in line or '•' in line or '-' in line):
                    # "1. 위염 (85%)" 또는 "1. 간경화 (60%)" 형태에서 질병명만 추출
                    disease_text = line.split('.', 1)[-1].split('(')[0].strip()
                    disease_text = disease_text.replace('•', '').replace('-', '').strip()
                    if disease_text and len(disease_text) > 1:
                        diagnosed_disease = disease_text
                        print(f"🩺 진단된 질병: {diagnosed_disease}")
                        break

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # 🏥 국립암센터 간암 라이브러리 API - 간 관련 질병 감지 및 상세 정보 조회
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        liver_treatment_info = None
        is_liver_related = False

        # 간 관련 키워드 감지
        liver_keywords = ['간', '肝', 'liver', '간염', '간경화', '간경변', '간암', '간질환', '지방간', '간기능']

        if diagnosed_disease:
            for keyword in liver_keywords:
                if keyword in diagnosed_disease.lower() or keyword in form.get('main_symptom', '').lower():
                    is_liver_related = True
                    print(f"🔍 간 관련 질병 감지: {diagnosed_disease}")
                    break

        # 간 관련 질병인 경우 국립암센터 API 호출
        if is_liver_related and SERVICE_KEY:
            try:
                print("🏥 국립암센터 간 관련 종합 치료 정보 조회 중...")
                liver_treatment_info = get_comprehensive_liver_treatment_info()

                if liver_treatment_info:
                    total_items = (
                        len(liver_treatment_info.get('disease_treatments', [])) +
                        len(liver_treatment_info.get('procedures', [])) +
                        len(liver_treatment_info.get('cancer_drugs', []))
                    )
                    print(f"✅ 국립암센터 데이터 {total_items}개 조회 완료")
            except Exception as liver_error:
                print(f"❌ 국립암센터 API 호출 중 오류: {str(liver_error)}")
                liver_treatment_info = None

        # 진단된 질병이 있으면 병원 정보 조회
        if diagnosed_disease and HIRA_API_KEY and HIRA_API_KEY != 'YOUR_HIRA_API_KEY_HERE':
            try:
                # 사용자 주소에서 지역 추출 (서울, 부산, 대구 등)
                user_region = None
                user_address = form.get('address', '')
                regions = ['서울', '부산', '대구', '인천', '광주', '대전', '울산', '세종',
                          '경기', '강원', '충북', '충남', '전북', '전남', '경북', '경남', '제주']
                for region in regions:
                    if region in user_address:
                        user_region = region
                        break

                print(f"🏥 건강보험심사평가원 API 호출 시작: 질병={diagnosed_disease}, 지역={user_region}")
                hospital_list = search_hospitals_by_disease(diagnosed_disease, user_region, limit=10)

                if hospital_list:
                    print(f"✅ {len(hospital_list)}개 병원 정보 조회 완료")
                else:
                    print("⚠️ 조회된 병원 정보가 없습니다.")
            except Exception as hospital_error:
                print(f"❌ 병원 정보 조회 중 오류: {str(hospital_error)}")
                hospital_list = []

        # 치료 방법 테이블 파싱 (fallback 응답도 포함)
        # 대괄호 형식과 마크다운 헤더 형식 모두 지원
        has_treatment_section = '[치료 및 병원 안내]' in reply or '## 치료 및 병원 안내' in reply or '## 치료' in reply
        treatment_list = parse_treatment_table(reply) if has_treatment_section else []
        print(f"🔍 파싱된 치료 방법 테이블: {len(treatment_list)}개 항목", flush=True)

        # 조회된 병원 정보를 치료 방법 테이블에 자동 매핑
        if hospital_list and treatment_list:
            print(f"🏥 {len(hospital_list)}개 병원을 치료 방법 테이블에 매핑 중...")
            for i, treatment in enumerate(treatment_list):
                # 병원명이 비어있거나 일반적인 진료과 이름만 있는 경우
                if not treatment.get('hospital') or treatment.get('hospital').strip() == '-' or \
                   any(dept in treatment.get('hospital', '') for dept in ['내과', '외과', '정형외과', '피부과', '산부인과']):
                    # 순환하면서 병원 할당
                    hospital_idx = i % len(hospital_list)
                    hospital_info = hospital_list[hospital_idx]
                    treatment['hospital'] = hospital_info.get('name', '')
                    print(f"  - {treatment.get('method')} -> {treatment['hospital']}")

        print("🔍 암 매칭 결과:", cancer_match, flush=True)

        # 응답 데이터 구성
        response_data = {
            "reply": reply,
            "cancer": cancer_match,
            "fallback": fallback_used,
            "treatment_list": treatment_list,  # ✅ 치료 방법 테이블 데이터 추가
            "hospital_list": hospital_list,  # ✅ 건강보험심사평가원 실제 병원 정보
            "diagnosed_disease": diagnosed_disease,  # ✅ 진단된 질병명
            "liver_treatment_info": liver_treatment_info,  # ✅ 국립암센터 간 관련 치료 정보
            "donguibogam": [
                {
                    "category": r['category'],
                    "content": r['content'],
                    "relevance_score": r['score']
                }
                for r in donguibogam_results[:5]
            ] if donguibogam_results else [],
            "health_check_results": form.get('health_check_results', {})  # ✅ 5대 암검진 결과서 추가
        }

        # 암 정보 추가 (있는 경우)
        if cancer_match:
            cancer_info = get_cancer_info(cancer_match)
            response_data["cancer_info"] = cancer_info

        # 의료영상 분석 결과 추가
        if medical_image_analyses:
            response_data["medical_image_analyses"] = medical_image_analyses
            print(f"✅ 의료영상 분석 결과 응답에 포함: {len(medical_image_analyses)}개 파일")

        # ✅ MySQL에 문진 데이터 저장 (회원만 가능)
        if user_id:
            try:
                # chronic_diseases를 JSON 문자열로 변환
                chronic_diseases_list = form.get('chronic_diseases', [])
                chronic_diseases_str = json.dumps(chronic_diseases_list) if chronic_diseases_list else None

                # 🔍 Harrison 필드 디버깅 로그
                print("=" * 80)
                print("🔍 Harrison 필드 수신 확인:")
                print(f"  onset_type: '{form.get('onset_type')}'")
                print(f"  aggravating_factors: '{form.get('aggravating_factors')}'")
                print(f"  relieving_factors: '{form.get('relieving_factors')}'")
                print(f"  pain_intensity: '{form.get('pain_intensity')}'")
                print(f"  pain_nature: '{form.get('pain_nature')}'")
                print(f"  smoking: '{form.get('smoking')}'")
                print(f"  alcohol: '{form.get('alcohol')}'")
                print(f"  sleep_hours: '{form.get('sleep_hours')}'")
                print(f"  stress_level: '{form.get('stress_level')}'")
                print(f"  family_history: '{form.get('family_history')}'")
                print(f"  recent_travel: '{form.get('recent_travel')}'")
                print(f"  trauma: '{form.get('trauma')}'")
                print("=" * 80)
                sys.stdout.flush()

                # ✅ 빈 문자열('')을 None으로 변환 (DB에서 빈 문자열은 NULL로 저장되므로)
                def get_value(key, default=None):
                    """빈 문자열을 None으로 변환"""
                    value = form.get(key)
                    # 값이 None이거나 빈 문자열이면 None 반환, 그 외에는 값 그대로 반환
                    if value is None or value == '':
                        return None
                    return value

                consultation = MedicalConsultation(
                    user_id=user_id,  # 외래키로 users 테이블과 연결
                    age=form.get('age'),
                    main_symptom=get_value('main_symptom'),
                    body_area=get_value('body_area'),
                    body_part=get_value('body_part'),
                    started_when=get_value('started_when'),
                    progression=get_value('progression'),
                    additional_symptoms=get_value('additional_symptoms'),
                    history=get_value('history'),
                    exposure=get_value('exposure'),
                    etc=get_value('etc'),
                    # Harrison 기반 - 증상 기술
                    onset_type=get_value('onset_type'),
                    aggravating_factors=get_value('aggravating_factors'),
                    relieving_factors=get_value('relieving_factors'),
                    pain_intensity=get_value('pain_intensity'),
                    pain_nature=get_value('pain_nature'),
                    # Harrison 기반 - 과거력
                    chronic_diseases=chronic_diseases_str,
                    heart_disease=form.get('heart_disease', False),
                    respiratory_disease=form.get('respiratory_disease', False),
                    cancer_history=get_value('cancer_history'),
                    surgery_history=get_value('surgery_history'),
                    # Harrison 기반 - 약물/알레르기
                    current_medications=get_value('current_medications'),
                    anticoagulant=form.get('anticoagulant', False),
                    steroid=form.get('steroid', False),
                    allergies=get_value('allergies'),
                    # Harrison 기반 - 생활습관
                    smoking=get_value('smoking'),
                    smoking_amount=get_value('smoking_amount'),
                    alcohol=get_value('alcohol'),
                    alcohol_amount=get_value('alcohol_amount'),
                    sleep_hours=get_value('sleep_hours'),
                    stress_level=get_value('stress_level'),
                    # Harrison 기반 - 위험요소
                    family_history=get_value('family_history'),
                    recent_travel=get_value('recent_travel'),
                    trauma=get_value('trauma'),
                    # AI 응답
                    ai_response=reply,
                    cancer_type=cancer_match,
                    # 입력 해시 및 분석 결과 JSON 저장
                    input_hash=input_hash,
                    analysis_result_json=json.dumps(response_data, ensure_ascii=False)
                )

                # 🔍 저장 전 consultation 객체 확인
                print("=" * 80)
                print("🔍 저장될 consultation 객체 Harrison 필드:")
                print(f"  onset_type: '{consultation.onset_type}'")
                print(f"  aggravating_factors: '{consultation.aggravating_factors}'")
                print(f"  relieving_factors: '{consultation.relieving_factors}'")
                print(f"  pain_intensity: '{consultation.pain_intensity}'")
                print(f"  pain_nature: '{consultation.pain_nature}'")
                print(f"  smoking: '{consultation.smoking}'")
                print(f"  alcohol: '{consultation.alcohol}'")
                print(f"  sleep_hours: '{consultation.sleep_hours}'")
                print(f"  stress_level: '{consultation.stress_level}'")
                print(f"  family_history: '{consultation.family_history}'")
                print(f"  recent_travel: '{consultation.recent_travel}'")
                print(f"  trauma: '{consultation.trauma}'")
                print("=" * 80)
                sys.stdout.flush()

                db.session.add(consultation)
                db.session.commit()
                print(f"✅ 문진 데이터 MySQL 저장 완료 - ID: {consultation.id}, user_id: {user_id}")

                # 🔍 저장 후 DB에서 다시 조회해서 확인
                saved_consultation = MedicalConsultation.query.get(consultation.id)
                print("=" * 80)
                print("🔍 저장 후 DB에서 조회한 Harrison 필드:")
                print(f"  onset_type: '{saved_consultation.onset_type}'")
                print(f"  aggravating_factors: '{saved_consultation.aggravating_factors}'")
                print(f"  relieving_factors: '{saved_consultation.relieving_factors}'")
                print(f"  pain_intensity: '{saved_consultation.pain_intensity}'")
                print(f"  pain_nature: '{saved_consultation.pain_nature}'")
                print(f"  smoking: '{saved_consultation.smoking}'")
                print(f"  alcohol: '{saved_consultation.alcohol}'")
                print(f"  sleep_hours: '{saved_consultation.sleep_hours}'")
                print(f"  stress_level: '{saved_consultation.stress_level}'")
                print(f"  family_history: '{saved_consultation.family_history}'")
                print(f"  recent_travel: '{saved_consultation.recent_travel}'")
                print(f"  trauma: '{saved_consultation.trauma}'")
                print("=" * 80)
                sys.stdout.flush()
            except Exception as db_error:
                print(f"⚠️ MySQL 저장 실패: {str(db_error)}")
                db.session.rollback()
                # 저장 실패해도 AI 응답은 반환
        else:
            print("ℹ️ 비회원 문진 - DB 저장 건너뜀")

        print("🔥 /chat 최종 응답:", json.dumps(response_data, indent=2, ensure_ascii=False), flush=True)
        return jsonify(response_data)
    
    except Exception as e:
        error_str = str(e)
<<<<<<< HEAD
        print("=" * 80)
        print(f"❌ /chat 엔드포인트 오류 발생")
        print(f"❌ 오류 메시지: {error_str}")
        print(f"❌ 오류 타입: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        print("=" * 80)
        sys.stdout.flush()
=======
        import traceback
        traceback.print_exc()
        print(f"⚠️ 오류 발생: {error_str}", flush=True)
>>>>>>> ae46e5354c14da60e5aae6262f56fe0962dd5d05
        
        # form이 정의되지 않은 경우 기본값 사용
        if 'form' not in locals():
            form = {}
        if 'user_id' not in locals():
            user_id = None
        
        # API 크레딧 부족 오류인 경우 fallback 응답 시도
        if "모든 API 키" in error_str or "크레딧" in error_str.lower() or "credit" in error_str.lower():
            try:
                # 동의보감 검색 재시도
                symptoms_keywords = [
                    form.get('main_symptom', ''),
                    form.get('additional_symptoms', ''),
                    form.get('body_part', ''),
                ]
                donguibogam_results = search_donguibogam(
                    symptoms=symptoms_keywords,
                    body_area=form.get('body_area'),
                    main_symptom=form.get('main_symptom')
                )
                
                fallback_reply = generate_fallback_response(form, donguibogam_results)
                
                # fallback 응답에서도 treatment_list 파싱 (대괄호 형식과 마크다운 헤더 형식 모두 지원)
                has_fallback_treatment = '[치료 및 병원 안내]' in fallback_reply or '## 치료 및 병원 안내' in fallback_reply or '## 치료' in fallback_reply
                fallback_treatment_list = parse_treatment_table(fallback_reply) if has_fallback_treatment else []
                
                response_data = {
                    "reply": fallback_reply,
                    "cancer": None,
                    "fallback": True,
                    "treatment_list": fallback_treatment_list,  # ✅ fallback 응답에도 treatment_list 포함
                    "donguibogam": [
                        {
                            "category": r['category'],
                            "content": r['content'],
                            "relevance_score": r['score']
                        }
                        for r in donguibogam_results[:5]
                    ] if donguibogam_results else []
                }
                
                # fallback 응답도 DB에 저장 시도 (회원만)
                if user_id:
                    try:
                        # chronic_diseases를 JSON 문자열로 변환
                        chronic_diseases_list = form.get('chronic_diseases', [])
                        chronic_diseases_str = json.dumps(chronic_diseases_list) if chronic_diseases_list else None

                        # ✅ 빈 문자열('')을 None으로 변환 (DB에서 빈 문자열은 NULL로 저장되므로)
                        def get_value(key, default=None):
                            """빈 문자열을 None으로 변환"""
                            value = form.get(key)
                            # 값이 None이거나 빈 문자열이면 None 반환, 그 외에는 값 그대로 반환
                            if value is None or value == '':
                                return None
                            return value

                        # fallback 응답의 경우에도 입력 해시 계산 (form이 있는 경우)
                        fallback_input_hash = None
                        try:
                            fallback_input_hash = calculate_input_hash(form, None)
                        except:
                            pass
                        
                        consultation = MedicalConsultation(
                            user_id=user_id,
                            age=form.get('age'),
                            main_symptom=get_value('main_symptom'),
                            body_area=get_value('body_area'),
                            body_part=get_value('body_part'),
                            started_when=get_value('started_when'),
                            progression=get_value('progression'),
                            additional_symptoms=get_value('additional_symptoms'),
                            history=get_value('history'),
                            exposure=get_value('exposure'),
                            etc=get_value('etc'),
                            # Harrison 기반 - 증상 기술
                            onset_type=get_value('onset_type'),
                            aggravating_factors=get_value('aggravating_factors'),
                            relieving_factors=get_value('relieving_factors'),
                            pain_intensity=get_value('pain_intensity'),
                            pain_nature=get_value('pain_nature'),
                            # Harrison 기반 - 과거력
                            chronic_diseases=chronic_diseases_str,
                            heart_disease=form.get('heart_disease', False),
                            respiratory_disease=form.get('respiratory_disease', False),
                            cancer_history=get_value('cancer_history'),
                            surgery_history=get_value('surgery_history'),
                            # Harrison 기반 - 약물/알레르기
                            current_medications=get_value('current_medications'),
                            anticoagulant=form.get('anticoagulant', False),
                            steroid=form.get('steroid', False),
                            allergies=get_value('allergies'),
                            # Harrison 기반 - 생활습관
                            smoking=get_value('smoking'),
                            smoking_amount=get_value('smoking_amount'),
                            alcohol=get_value('alcohol'),
                            alcohol_amount=get_value('alcohol_amount'),
                            sleep_hours=get_value('sleep_hours'),
                            stress_level=get_value('stress_level'),
                            # Harrison 기반 - 위험요소
                            family_history=get_value('family_history'),
                            recent_travel=get_value('recent_travel'),
                            trauma=get_value('trauma'),
                            # AI 응답
                            ai_response=fallback_reply,
                            cancer_type=None,
                            # 입력 해시 및 분석 결과 JSON 저장
                            input_hash=fallback_input_hash,
                            analysis_result_json=json.dumps(response_data, ensure_ascii=False)
                        )
                        db.session.add(consultation)
                        db.session.commit()
                        print(f"✅ Fallback 응답 MySQL 저장 완료 (모든 Harrison 필드 포함) - user_id: {user_id}")
                    except Exception as db_error:
                        print(f"⚠️ Fallback 응답 저장 실패: {str(db_error)}")
                        db.session.rollback()
                
                return jsonify(response_data)
            except Exception as fallback_error:
                print(f"❌ Fallback 응답 생성 실패: {str(fallback_error)}")
        
        # 일반 오류 메시지 반환 (사용자 친화적)
        user_friendly_message = "죄송합니다. AI 진단 서비스에 일시적인 문제가 발생했습니다."
        if "네트워크" in error_str.lower() or "connection" in error_str.lower():
            user_friendly_message += " 네트워크 연결을 확인해주세요."
        elif "시간" in error_str.lower() or "timeout" in error_str.lower():
            user_friendly_message += " 요청 시간이 초과되었습니다. 잠시 후 다시 시도해주세요."
        else:
            user_friendly_message += " 잠시 후 다시 시도해주세요."
        
        return jsonify({
            "reply": f"{user_friendly_message}\n\n기본 의료 정보:\n- 응급 상황 시 즉시 응급실을 방문하세요.",
            "error": True,
            "fallback": False
        }), 500

def generate_liver_cirrhosis_response(user_message):
    """간경화 관련 질문에 대한 응답 생성"""
    return """
**간경화(간경변) 완전 치유에 대한 정보:**

간경화는 만성적인 간 손상으로 인해 간 조직이 흉터 조직으로 바뀌는 상태입니다.

**중요 안내:**
간경화는 일반적으로 "완전 치유"가 어려운 질환입니다. 그러나 조기 진단과 적절한 치료로 질병 진행을 멈추거나 늦출 수 있으며, 일부 경우에는 간 기능이 개선될 수 있습니다.

**치료 방법:**

1. **원인 제거 (가장 중요)**
   - 만성 간염 바이러스 치료 (B형/C형 간염)
   - 금주 (알코올성 간경화)
   - 비만 관리 및 당뇨 치료 (비알코올성 지방간)

2. **약물 치료**
   - 항바이러스제 (간염 바이러스 제거)
   - 간 보호제 및 항산화제
   - 간문맥압 항진증 치료제

3. **간이식 (진행된 경우)**
   - 말기 간경화 환자에게 가장 효과적인 치료
   - 5년 생존율: 70-80%
   - 비용: 약 1억원 이상

4. **증상 관리**
   - 복수, 황달, 간성뇌증 등 합병증 관리
   - 정기적인 간기능 검사 및 모니터링

5. **생활습관 개선**
   - 금주 및 금연 필수
   - 저염식 (복수 예방)
   - 충분한 휴식 및 스트레스 관리

**한방 치료 관점:**
- 동의보감에서는 간경화를 간장부 질환으로 분류
- 간기능 회복을 위한 한약 처방 가능
- 반드시 한의사와 상담 후 진행

**주의사항:**
- 간경화는 진행성 질환이므로 조기 진단이 중요합니다
- 정기적인 간기능 검사가 필수입니다
- 자신의 진단을 믿지 말고 간내과 전문의와 상담하세요
- 간이식이 필요한 경우 전문 의료진의 판단을 받아야 합니다

**결론:**
"완전 치유"보다는 "질병 진행 중단 및 간 기능 개선"이 더 현실적인 목표입니다. 조기 진단과 적절한 치료, 생활습관 개선으로 좋은 결과를 얻을 수 있습니다.

[NOTE] 위 정보는 참고용이며, 정확한 진단과 치료는 반드시 간내과 전문의와 상담하세요.
"""

def generate_additional_consultation_fallback(user_message, user_info, ai_reply):
    """추가 상담용 fallback 응답 생성"""
    user_message_lower = user_message.lower() if user_message else ""
    
    # 질문 키워드에 따른 응답 분기
    # "간경환"도 "간경화"와 동일하게 처리
    if "간경화" in user_message or "간경변" in user_message or "간경환" in user_message or "완전치료" in user_message or "완전 치료" in user_message:
        return generate_liver_cirrhosis_response(user_message)
    elif "간염" in user_message or "비리어드" in user_message or "바이러스" in user_message:
        return """**간염 치료 방법에 대한 정보:**

**B형 간염 치료:**
1. **텐오포비르 알라페나마이드 (TAF)**
   - 효과: HBV DNA 억제, 간경변 진행 지연
   - 부작용: 신장 기능 저하 위험 낮음
   - 비용: 연 400-600만원

2. **엔테카비어 (바라클루드)**
   - 효과: 강력한 항바이러스 효과
   - 부작용: 신장 기능 저하 가능성
   - 비용: 연 300-500만원

3. **라미부딘 + 아데포비어 조합**
   - 효과: 내성 발생 위험 감소
   - 부작용: 신장 기능 저하, 골밀도 감소
   - 비용: 연 200-400만원

4. **인터페론 치료**
   - 효과: 면역력 증진, HBeAg 혈청전환 가능
   - 부작용: 독감 유사 증상, 우울증
   - 비용: 6개월 200-300만원

**C형 간염 치료:**
- 직접 작용 항바이러스제(DAA) 사용
- 치료 성공율: 95% 이상
- 치료 기간: 8-12주

**주의사항:**
- 모든 치료는 의사와 상담 후 결정해야 합니다
- 정기적인 간기능 검사가 필요합니다
- 금주와 금연이 필수입니다

정확한 진단과 치료는 반드시 간내과 전문의와 상담하세요.
"""
    else:
        # 일반적인 응답
        main_symptom = user_info.get('mainSymptom', '증상')
        ai_reply_preview = ai_reply[:300] + "..." if ai_reply and len(ai_reply) > 300 else (ai_reply or "정보 없음")
        
        return f"""**추가 상담 응답:**

**질문: {user_message}**

**이전 진단 요약:**
{main_symptom}에 대한 정보를 바탕으로, 다음과 같이 답변드립니다.

**일반적인 의료 상담 안내:**

1. **정확한 진단**: 의료 전문가와 직접 상담하시기 바랍니다
2. **응급 상황**: 급성 증상이나 응급 상황 시 즉시 병원을 방문하세요
3. **약물 상담**: 복용 중인 약물에 대해 의사와 상담하세요
4. **정기 검진**: 지속적인 증상은 정기적인 건강검진이 필요합니다

**문의하신 내용: {user_message}**

이 질문에 대해 더 자세한 상담을 원하시면:
- 간내과, 소화기내과 등 관련 전문의와 직접 상담하시기 바랍니다
- 병원 방문 시 증상 일지와 약물 복용 이력을 준비하시면 도움이 됩니다

[NOTE] 위 정보는 참고용이며, 정확한 진단과 치료는 반드시 의료 전문가와 상담하세요.
"""

def generate_fallback_response(form, donguibogam_results):
    """API 크레딧 부족 시 동의보감 데이터를 기반으로 기본 진단 정보 생성"""
    main_symptom = form.get('main_symptom', '증상')
    age = form.get('age', '미입력')
    gender = form.get('gender', '미입력')
    body_area = form.get('body_area', '미입력')
    body_part = form.get('body_part', '미입력')
    
    # 동의보감 기반 기본 응답 생성
    donguibogam_text = ""
    if donguibogam_results:
        donguibogam_text = "\n\n[참고: 동의보감 자료]\n"
        for idx, result in enumerate(donguibogam_results[:3], 1):
            # 내용 일부만 표시 (너무 길면 잘라냄)
            content_preview = result['content'][:500] + "..." if len(result['content']) > 500 else result['content']
            donguibogam_text += f"\n{idx}. {result['category']}:\n{content_preview}\n"
    
    fallback_reply = f"""[증상 요약]
환자 정보: {age}세 {gender}
주요 증상: {main_symptom}
증상 부위: {body_area} > {body_part}
{donguibogam_text}

[유사 사례]
제공된 증상 정보를 바탕으로, 유사한 증상을 보이는 경우가 있을 수 있습니다. 정확한 진단을 위해서는 의료 전문가의 상담이 필요합니다.

[치료 및 병원 안내]
정확한 치료 방법은 증상의 원인에 따라 달라질 수 있습니다. 다음과 같은 병원에서 전문의 상담을 받으시기 바랍니다:

- 내과: 전반적인 증상 평가 및 기본 검사
- 가정의학과: 종합적인 건강 상담 및 진단
- 응급실: 급성 증상이나 응급 상황 시

[한방 치료 및 동의보감 관점]
{donguibogam_text if donguibogam_text else "동의보감 자료를 기반으로 한 한방적 관점 분석은 전문 한의사와의 상담을 통해 받으시기 바랍니다."}

[오진 사례 및 주의사항]
증상이 다양하고 개인차가 있으므로, 정확한 진단을 위해 다음을 권장합니다:
- 상세한 병력 조사 및 신체 검진
- 필요 시 영상 검사 및 검사실 검사
- 전문의의 종합적인 판단

[NOTE] 중요 안내: 암 진단은 반드시 의료 전문가의 정밀 검사와 전문의 판단이 필요합니다. 증상만으로 암 가능성을 판단하는 것은 위험할 수 있습니다.

[NOTE] 중요 안내: 현재 AI 서비스에 일시적인 문제가 있어, 위 정보는 기본 참고 자료입니다.
"""
    
    return fallback_reply

def parse_treatment_table(reply_text):
    treatment_data = []
    inside_table = False
    header_found = False

    for line in reply_text.splitlines():
        line = line.strip()
        if not line:
            continue
            
        if '|' in line:
            # 헤더 찾기 (치료 방법명이 포함된 라인)
            if '치료 방법명' in line or '치료방법명' in line:
                header_found = True
                inside_table = True
                continue  # 표 헤더 스킵
            
            # 헤더를 찾은 후 데이터 라인 처리
            if inside_table and header_found:
                # 파이프로 분리하고 빈 문자열 제거
                columns = [col.strip() for col in line.split('|') if col.strip()]

                # 9개 컬럼이 있는 경우 (치료 방법명, 치료 효과, 주요 부작용, 치유율, 사망률, 비용, 병원명, 진료과, 예약)
                if len(columns) >= 9:
                    # 더미 행 필터링 (모든 컬럼이 '---'이거나 비어있는 경우 제외)
                    if not all(col.strip() in ['---', '', '-'] for col in columns[:6]):  # 최소한 치료 방법명, 효과, 부작용, 치유율, 사망률, 비용 중 하나라도 값이 있어야 함
                        treatment_data.append({
                            "method": columns[0] if len(columns) > 0 else '',
                            "effect": columns[1] if len(columns) > 1 else '',
                            "side_effects": columns[2] if len(columns) > 2 else '',
                            "cure_rate": columns[3] if len(columns) > 3 else '',
                            "mortality_rate": columns[4] if len(columns) > 4 else '',
                            "average_cost": columns[5] if len(columns) > 5 else '',
                            "hospital": columns[6] if len(columns) > 6 else '',
                            "department": columns[7] if len(columns) > 7 else '',
                            "reserve": columns[8] if len(columns) > 8 else ''
                        })
                # 8개 컬럼이 있는 경우 (치료 방법명, 치료 효과, 주요 부작용, 치유율, 사망률, 비용, 병원, 예약)
                elif len(columns) == 8:
                    # 더미 행 필터링
                    if not all(col.strip() in ['---', '', '-'] for col in columns[:6]):
                        treatment_data.append({
                            "method": columns[0] if len(columns) > 0 else '',
                            "effect": columns[1] if len(columns) > 1 else '',
                            "side_effects": columns[2] if len(columns) > 2 else '',
                            "cure_rate": columns[3] if len(columns) > 3 else '',
                            "mortality_rate": columns[4] if len(columns) > 4 else '',
                            "average_cost": columns[5] if len(columns) > 5 else '',
                            "hospital": columns[6] if len(columns) > 6 else '',
                            "department": '',
                            "reserve": columns[7] if len(columns) > 7 else ''
                        })
                # 7개 컬럼인 경우 (예시 형식과 호환 - 구버전)
                elif len(columns) == 7:
                    # 더미 행 필터링
                    if not all(col.strip() in ['---', '', '-'] for col in columns[:6]):
                        treatment_data.append({
                            "method": columns[0] if len(columns) > 0 else '',
                            "effect": columns[1] if len(columns) > 1 else '',
                            "side_effects": columns[2] if len(columns) > 2 else '',
                            "cure_rate": columns[3] if len(columns) > 3 else '',
                            "mortality_rate": columns[4] if len(columns) > 4 else '',
                            "average_cost": columns[5] if len(columns) > 5 else '',
                            "hospital": columns[6] if len(columns) > 6 else '',
                            "department": '',
                            "reserve": ''
                        })
                # 구분선 스킵 (--- 같은 것)
                elif len(columns) > 0 and all(c in ['-', ':', '='] for c in ''.join(columns)):
                    continue

    print(f"📊 parse_treatment_table 결과: {len(treatment_data)}개 항목 파싱됨")
    return treatment_data

def generate_pdf_report(consultation_data):
    """AI 진단 결과를 PDF로 생성하는 함수"""
    try:
        # 한글 폰트 등록 (Windows 맑은 고딕)
        font_path = "C:/Windows/Fonts/malgun.ttf"
        if os.path.exists(font_path):
            pdfmetrics.registerFont(TTFont('Malgun', font_path))
            font_name = 'Malgun'
        else:
            # 폰트가 없으면 기본 폰트 사용 (한글 깨질 수 있음)
            font_name = 'Helvetica'

        # PDF 메모리 버퍼 생성
        buffer = BytesIO()

        # PDF 문서 생성
        doc = SimpleDocTemplate(buffer, pagesize=A4,
                              topMargin=0.5*inch, bottomMargin=0.5*inch,
                              leftMargin=0.5*inch, rightMargin=0.5*inch)

        # 스타일 정의
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontName=font_name,
            fontSize=20,
            alignment=TA_CENTER,
            spaceAfter=30,
            textColor=colors.HexColor('#D4AF37')
        )

        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontName=font_name,
            fontSize=14,
            spaceAfter=12,
            textColor=colors.HexColor('#1a1a1a')
        )

        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontName=font_name,
            fontSize=10,
            spaceAfter=12,
            leading=14
        )

        # PDF 컨텐츠 구성
        content = []

        # 제목
        content.append(Paragraph("AI 진단 결과 보고서", title_style))
        content.append(Spacer(1, 0.3*inch))

        # 환자 정보
        content.append(Paragraph("환자 정보", heading_style))
        patient_info = [
            ['이름', consultation_data.get('name', '')],
            ['생년월일', consultation_data.get('birthdate', '')],
            ['나이', f"{consultation_data.get('age', '')}세"],
            ['성별', consultation_data.get('gender', '')],
            ['연락처', consultation_data.get('phone', '')],
            ['주소', consultation_data.get('address', '')]
        ]

        patient_table = Table(patient_info, colWidths=[1.5*inch, 4*inch])
        patient_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F5DEB3')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 8)
        ]))
        content.append(patient_table)
        content.append(Spacer(1, 0.3*inch))

        # 증상 정보
        content.append(Paragraph("증상 정보", heading_style))
        symptom_info = [
            ['주요 증상', consultation_data.get('main_symptom', '')],
            ['통증 부위', f"{consultation_data.get('body_area', '')} > {consultation_data.get('body_part', '')}"],
            ['증상 시작', consultation_data.get('started_when', '')],
            ['증상 경과', consultation_data.get('progression', '')],
            ['동반 증상', consultation_data.get('additional_symptoms', '')],
            ['과거 병력', consultation_data.get('history', '')],
            ['감염/여행', consultation_data.get('exposure', '')],
            ['기타', consultation_data.get('etc', '')]
        ]

        symptom_table = Table(symptom_info, colWidths=[1.5*inch, 4*inch])
        symptom_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#F5DEB3')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 8)
        ]))
        content.append(symptom_table)
        content.append(Spacer(1, 0.3*inch))

        # AI 진단 결과
        content.append(Paragraph("AI 진단 결과", heading_style))

        # AI 응답 텍스트를 줄바꿈 처리
        ai_response = consultation_data.get('ai_response', '')
        # 텍스트를 단락으로 분리
        paragraphs = ai_response.split('\n')
        for para in paragraphs:
            if para.strip():
                # HTML 특수 문자 이스케이프
                para_escaped = para.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                content.append(Paragraph(para_escaped, body_style))

        content.append(Spacer(1, 0.3*inch))

        # 진단 날짜
        content.append(Paragraph(f"진단 날짜: {consultation_data.get('created_at', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}", body_style))

        # PDF 생성
        doc.build(content)

        # 버퍼 위치를 처음으로 이동
        buffer.seek(0)

        return buffer

    except Exception as e:
        print(f"❌ PDF 생성 오류: {str(e)}")
        raise e

# PDF 다운로드 엔드포인트
@app.route("/api/download-pdf/<int:consultation_id>", methods=["GET"])
def download_pdf(consultation_id):
    """진단 결과를 PDF로 다운로드하는 엔드포인트"""
    try:
        # 데이터베이스에서 진단 기록 조회
        consultation = MedicalConsultation.query.get(consultation_id)

        if not consultation:
            return jsonify({"error": "진단 기록을 찾을 수 없습니다."}), 404

        # 진단 데이터를 딕셔너리로 변환
        consultation_data = {
            'name': consultation.name,
            'birthdate': consultation.birthdate,
            'age': consultation.age,
            'gender': consultation.gender,
            'phone': consultation.phone,
            'address': consultation.address,
            'main_symptom': consultation.main_symptom,
            'body_area': consultation.body_area,
            'body_part': consultation.body_part,
            'started_when': consultation.started_when,
            'progression': consultation.progression,
            'additional_symptoms': consultation.additional_symptoms,
            'history': consultation.history,
            'exposure': consultation.exposure,
            'etc': consultation.etc,
            'ai_response': consultation.ai_response,
            'created_at': consultation.created_at.strftime('%Y-%m-%d %H:%M:%S') if consultation.created_at else ''
        }

        # PDF 생성
        pdf_buffer = generate_pdf_report(consultation_data)

        # 파일명 생성 (이름_날짜.pdf)
        filename = f"AI진단결과_{consultation.name}_{datetime.now().strftime('%Y%m%d')}.pdf"

        # PDF 파일 전송
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )

    except Exception as e:
        print(f"❌ PDF 다운로드 오류: {str(e)}")
        return jsonify({"error": f"PDF 다운로드 실패: {str(e)}"}), 500

# 세션 데이터로 PDF 다운로드 (consultation_id 없이)
@app.route("/api/download-current-pdf", methods=["POST"])
def download_current_pdf():
    """현재 진단 결과를 PDF로 다운로드하는 엔드포인트"""
    try:
        # 요청 본문에서 진단 데이터 받기
        consultation_data = request.json

        if not consultation_data:
            return jsonify({"error": "진단 데이터가 없습니다."}), 400

        # PDF 생성
        pdf_buffer = generate_pdf_report(consultation_data)

        # 파일명 생성
        filename = f"AI진단결과_{consultation_data.get('name', 'Unknown')}_{datetime.now().strftime('%Y%m%d')}.pdf"

        # PDF 파일 전송
        return send_file(
            pdf_buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )

    except Exception as e:
        print(f"❌ PDF 다운로드 오류: {str(e)}")
        return jsonify({"error": f"PDF 다운로드 실패: {str(e)}"}), 500

if __name__ == "__main__":
    with app.app_context():
        try:
            db.session.execute(text('SELECT 1'))
            print("✅ DB 연결 성공. 서버 시작 중...")

            # ✅ 테이블 생성 (없는 경우만)
            db.create_all()
            print("✅ 데이터베이스 테이블 확인/생성 완료 (medical_consultations 포함)")

            # CODEF 토큰 초기화 (자격 증명이 있는 경우만)
            if CLIENT_ID and CLIENT_SECRET:
                try:
                    token = get_valid_token()
                    if token:
                        print("✅ CODEF 토큰이 유효하거나 새로 발급되었습니다.")
                    else:
                        print("⚠️ CODEF 토큰 발급 실패. CODEF API 기능은 사용할 수 없지만 다른 서비스는 정상 작동합니다.")
                except Exception as e:
                    print(f"⚠️ CODEF 토큰 초기화 중 오류 발생: {str(e)}")
                    print("⚠️ CODEF API 기능은 비활성화되지만, 다른 서비스는 정상 작동합니다.")
            else:
                print("ℹ️ CODEF API 자격 증명이 없습니다. CODEF 기능은 사용할 수 없습니다.")

            # API 키 정보 출력
            print(f"📊 사용 가능한 OpenAI API 키: {len(API_KEYS)}개")

        except Exception as e:
            print(f"❌ DB 연결 실패: {e}")
            exit(1)  # 실패 시 서버 실행 중단

    port = int(os.environ.get("PORT", 5000))
    print(f"🚀 서버 시작: http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port)