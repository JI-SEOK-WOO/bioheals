#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
동의보감 통합 테스트 스크립트
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_donguibogam_list():
    """동의보감 데이터 목록 조회 테스트"""
    print("\n" + "="*50)
    print("📚 동의보감 데이터 목록 조회 테스트")
    print("="*50)

    response = requests.get(f"{BASE_URL}/api/donguibogam/list")
    data = response.json()

    print(f"✅ 로딩된 파일 수: {data.get('total_files')}")
    print(f"📋 카테고리 목록:")
    for category in data.get('categories', []):
        print(f"  - {category}")

def test_donguibogam_search(symptom, body_area=""):
    """동의보감 검색 테스트"""
    print("\n" + "="*50)
    print(f"🔍 동의보감 검색 테스트: '{symptom}'")
    print("="*50)

    params = {'symptom': symptom}
    if body_area:
        params['body_area'] = body_area

    response = requests.get(f"{BASE_URL}/api/donguibogam/search", params=params)
    data = response.json()

    print(f"검색 결과: {data.get('results_count')}개 발견")

    for idx, result in enumerate(data.get('results', []), 1):
        print(f"\n{idx}. {result['category']} (관련도: {result['score']})")
        print("-" * 40)
        print(result['content'][:200] + "...")

def test_chat_with_donguibogam():
    """문진 + 동의보감 통합 테스트"""
    print("\n" + "="*50)
    print("💬 문진 + 동의보감 통합 테스트")
    print("="*50)

    test_form = {
        "age": "35",
        "gender": "남성",
        "main_symptom": "두통",
        "body_area": "머리",
        "body_part": "앞머리",
        "started_when": "3일 전",
        "progression": "점점 심해짐",
        "additional_symptoms": "어지럼증, 눈의 피로",
        "history": "없음",
        "exposure": "없음",
        "etc": "스트레스가 많음"
    }

    print("📝 전송 데이터:")
    print(json.dumps(test_form, indent=2, ensure_ascii=False))

    response = requests.post(f"{BASE_URL}/chat", json=test_form)

    if response.status_code == 200:
        data = response.json()

        print("\n✅ 문진 성공!")
        print(f"\n📚 동의보감 검색 결과: {len(data.get('donguibogam', []))}개")

        for idx, dgb in enumerate(data.get('donguibogam', []), 1):
            print(f"\n{idx}. {dgb['category']} (관련도: {dgb['relevance_score']})")

        print("\n" + "="*50)
        print("💡 AI 응답 (처음 500자):")
        print("="*50)
        print(data.get('reply', '')[:500])
        print("...")

    else:
        print(f"❌ 오류 발생: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    try:
        print("\n🚀 동의보감 통합 테스트 시작")

        # 1. 동의보감 데이터 로딩 확인
        test_donguibogam_list()

        # 2. 증상별 검색 테스트
        test_donguibogam_search("두통")
        test_donguibogam_search("소화불량")
        test_donguibogam_search("기침", "폐")

        # 3. 문진 통합 테스트
        test_chat_with_donguibogam()

        print("\n" + "="*50)
        print("✅ 모든 테스트 완료!")
        print("="*50)

    except requests.exceptions.ConnectionError:
        print("\n❌ 서버에 연결할 수 없습니다.")
        print("💡 먼저 Flask 서버를 실행하세요: python app.py")
    except Exception as e:
        print(f"\n❌ 테스트 중 오류 발생: {e}")
