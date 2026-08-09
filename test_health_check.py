# -*- coding: utf-8 -*-
"""건강검진 업로드 기능 테스트 스크립트"""

import requests
import json
import os
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

# 테스트용 가상 건강검진 이미지 생성
def create_test_health_check_image():
    """테스트용 건강검진 결과서 이미지 생성"""
    # 800x600 흰색 배경 이미지 생성
    img = Image.new('RGB', (800, 600), color='white')
    draw = ImageDraw.Draw(img)

    # 텍스트 추가 (건강검진 데이터)
    texts = [
        "건강검진 결과서",
        "",
        "혈압: 120/80",
        "공복혈당: 95 mg/dL",
        "총 콜레스테롤: 180 mg/dL",
        "BMI: 23.5",
        "",
        "종합소견: 정상 범위 내 소견"
    ]

    y_position = 50
    for text in texts:
        draw.text((50, y_position), text, fill='black')
        y_position += 60

    # BytesIO로 변환
    img_bytes = BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)

    return img_bytes

def test_health_check_upload():
    """건강검진 업로드 API 테스트"""
    print("=" * 60)
    print("건강검진 업로드 기능 테스트")
    print("=" * 60)

    # 테스트 이미지 생성
    print("\n1. 테스트 이미지 생성 중...")
    test_image = create_test_health_check_image()
    print("✅ 테스트 이미지 생성 완료")

    # API 엔드포인트
    url = "http://127.0.0.1:5000/api/upload-health-check"

    # 파일 업로드
    print(f"\n2. API 호출: {url}")
    files = {'file': ('test_health_check.png', test_image, 'image/png')}

    try:
        response = requests.post(url, files=files, timeout=30)

        print(f"\n3. 응답 상태 코드: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print("\n✅ 업로드 성공!")
            print("\n추출된 건강검진 데이터:")
            print(json.dumps(data, indent=2, ensure_ascii=False))

            if data.get('success'):
                health_data = data.get('data', {})
                print("\n📊 파싱된 건강검진 정보:")
                print(f"  - 혈압: {health_data.get('blood_pressure', '없음')}")
                print(f"  - 혈당: {health_data.get('blood_sugar', '없음')}")
                print(f"  - 콜레스테롤: {health_data.get('cholesterol', '없음')}")
                print(f"  - BMI: {health_data.get('bmi', '없음')}")
                print(f"  - 기타 소견: {health_data.get('other_findings', '없음')}")

                return True
            else:
                print(f"\n❌ 업로드 실패: {data.get('error')}")
                return False
        else:
            print(f"\n❌ HTTP 오류: {response.status_code}")
            print(f"응답 내용: {response.text}")
            return False

    except requests.exceptions.ConnectionError:
        print("\n❌ 서버 연결 실패!")
        print("Flask 서버가 실행 중인지 확인하세요.")
        print("서버 실행 명령: python app.py")
        return False
    except Exception as e:
        print(f"\n❌ 예외 발생: {str(e)}")
        return False

def test_basic_endpoints():
    """기본 엔드포인트 테스트"""
    print("\n" + "=" * 60)
    print("기본 엔드포인트 테스트")
    print("=" * 60)

    endpoints = [
        ("GET", "http://127.0.0.1:5000/", "메인 페이지"),
    ]

    results = []
    for method, url, name in endpoints:
        try:
            if method == "GET":
                response = requests.get(url, timeout=5)

            status = "✅" if response.status_code == 200 else "❌"
            print(f"{status} {name}: {response.status_code}")
            results.append(response.status_code == 200)
        except Exception as e:
            print(f"❌ {name}: 오류 - {str(e)}")
            results.append(False)

    return all(results)

if __name__ == "__main__":
    print("\n🔍 BioHeals 건강검진 업로드 기능 테스트")
    print("=" * 60)

    # 기본 엔드포인트 테스트
    basic_test = test_basic_endpoints()

    # 건강검진 업로드 테스트
    upload_test = test_health_check_upload()

    # 결과 요약
    print("\n" + "=" * 60)
    print("📋 테스트 결과 요약")
    print("=" * 60)
    print(f"기본 엔드포인트 테스트: {'✅ 통과' if basic_test else '❌ 실패'}")
    print(f"건강검진 업로드 테스트: {'✅ 통과' if upload_test else '❌ 실패'}")

    if basic_test and upload_test:
        print("\n✅ 모든 테스트 통과!")
        print("\n💡 다음 단계:")
        print("1. 웹 브라우저에서 http://127.0.0.1:5000 접속")
        print("2. 문진 페이지에서 건강검진 결과서 업로드 섹션 확인")
        print("3. 실제 건강검진 결과서 이미지 업로드 테스트")
    else:
        print("\n❌ 일부 테스트 실패")
        print("\n🔧 문제 해결 방법:")
        print("1. Flask 서버가 실행 중인지 확인")
        print("2. Tesseract OCR이 설치되어 있는지 확인")
        print("3. 가상환경 활성화 여부 확인")
