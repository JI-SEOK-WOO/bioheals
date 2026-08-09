#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
이미지 최적화 스크립트
home-hero-ai.png 파일을 압축하고 WebP로 변환
"""

import os
import sys
from PIL import Image

def optimize_image(input_path, output_path_png=None, output_path_webp=None, quality=85, max_width=1920):
    """
    이미지를 최적화합니다.
    
    Args:
        input_path: 입력 이미지 경로
        output_path_png: 출력 PNG 경로 (None이면 원본 덮어쓰기)
        output_path_webp: 출력 WebP 경로 (None이면 생성 안 함)
        quality: 압축 품질 (1-100, 높을수록 품질 좋음)
        max_width: 최대 너비 (초과 시 리사이즈)
    """
    try:
        # 이미지 열기
        img = Image.open(input_path)
        original_size = os.path.getsize(input_path)
        print(f"📁 원본 파일 크기: {original_size / (1024*1024):.2f} MB")
        print(f"📐 원본 이미지 크기: {img.size[0]}x{img.size[1]}")
        
        # 이미지 크기 조정 (너무 크면 리사이즈)
        if img.size[0] > max_width:
            ratio = max_width / img.size[0]
            new_height = int(img.size[1] * ratio)
            img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
            print(f"📐 리사이즈된 크기: {img.size[0]}x{img.size[1]}")
        
        # PNG 최적화 저장
        if output_path_png is None:
            output_path_png = input_path
        
        # PNG 최적화 (압축 레벨 9)
        img.save(output_path_png, 'PNG', optimize=True, compress_level=9)
        png_size = os.path.getsize(output_path_png)
        png_reduction = (1 - png_size / original_size) * 100
        print(f"✅ PNG 최적화 완료: {png_size / (1024*1024):.2f} MB ({png_reduction:.1f}% 감소)")
        
        # WebP 변환 (선택사항)
        if output_path_webp:
            # RGBA 모드인 경우 처리
            if img.mode == 'RGBA':
                # WebP는 RGBA 지원
                img.save(output_path_webp, 'WEBP', quality=quality, method=6)
            else:
                img.save(output_path_webp, 'WEBP', quality=quality, method=6)
            
            webp_size = os.path.getsize(output_path_webp)
            webp_reduction = (1 - webp_size / original_size) * 100
            print(f"✅ WebP 변환 완료: {webp_size / (1024*1024):.2f} MB ({webp_reduction:.1f}% 감소)")
            print(f"💡 WebP 파일을 사용하면 {webp_reduction:.1f}% 크기 감소 효과가 있습니다!")
        
        return True
        
    except ImportError:
        print("❌ PIL/Pillow가 설치되지 않았습니다.")
        print("설치 방법: pip install Pillow")
        return False
    except Exception as e:
        print(f"❌ 오류 발생: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    # 이미지 경로
    input_path = os.path.join('frontend', 'src', 'assets', 'images', 'home-hero-ai.png')
    output_path_png = input_path  # 원본 덮어쓰기
    output_path_webp = os.path.join('frontend', 'src', 'assets', 'images', 'home-hero-ai.webp')
    
    if not os.path.exists(input_path):
        print(f"❌ 파일을 찾을 수 없습니다: {input_path}")
        sys.exit(1)
    
    print("🖼️ 이미지 최적화 시작...")
    print("=" * 50)
    
    # 최적화 실행
    success = optimize_image(
        input_path=input_path,
        output_path_png=output_path_png,
        output_path_webp=output_path_webp,
        quality=85,  # WebP 품질 (85는 좋은 품질과 크기의 균형)
        max_width=1920  # 최대 너비 1920px
    )
    
    print("=" * 50)
    if success:
        print("✅ 이미지 최적화 완료!")
        print(f"\n📝 다음 단계:")
        print(f"1. WebP를 사용하려면 HeroSection.vue와 Home.vue에서")
        print(f"   .png를 .webp로 변경하세요.")
        print(f"2. 또는 최적화된 PNG를 그대로 사용하세요.")
    else:
        print("❌ 이미지 최적화 실패")
        sys.exit(1)

