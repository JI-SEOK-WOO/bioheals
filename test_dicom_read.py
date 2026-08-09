# -*- coding: utf-8 -*-
"""
DICOM 파일 읽기 및 메타데이터 확인
"""

import sys
import pydicom
import numpy as np
from PIL import Image
import os

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# DICOM 파일 경로
dicom_file = r'CheckUp\DCMData\3634\20250509\Series001\VR00001.dcm'

print("=" * 100)
print("DICOM 파일 읽기 테스트")
print("=" * 100)

# DICOM 파일 읽기
ds = pydicom.dcmread(dicom_file)

print("\n[환자 정보]")
print(f"  환자 이름: {ds.get('PatientName', 'N/A')}")
print(f"  환자 ID: {ds.get('PatientID', 'N/A')}")
print(f"  환자 생년월일: {ds.get('PatientBirthDate', 'N/A')}")
print(f"  환자 성별: {ds.get('PatientSex', 'N/A')}")

print("\n[검사 정보]")
print(f"  검사 날짜: {ds.get('StudyDate', 'N/A')}")
print(f"  검사 시간: {ds.get('StudyTime', 'N/A')}")
print(f"  검사 설명: {ds.get('StudyDescription', 'N/A')}")
print(f"  시리즈 설명: {ds.get('SeriesDescription', 'N/A')}")
print(f"  장비 제조사: {ds.get('Manufacturer', 'N/A')}")
print(f"  장비 모델: {ds.get('ManufacturerModelName', 'N/A')}")

print("\n[이미지 정보]")
print(f"  모달리티: {ds.get('Modality', 'N/A')}")
print(f"  이미지 크기: {ds.get('Rows', 'N/A')} x {ds.get('Columns', 'N/A')}")
print(f"  Photometric Interpretation: {ds.get('PhotometricInterpretation', 'N/A')}")
print(f"  Samples Per Pixel: {ds.get('SamplesPerPixel', 'N/A')}")

# 이미지 데이터 추출
if hasattr(ds, 'pixel_array'):
    pixel_array = ds.pixel_array
    print(f"  Pixel Array Shape: {pixel_array.shape}")
    print(f"  Pixel Array Type: {pixel_array.dtype}")
    print(f"  Pixel Array Range: {pixel_array.min()} ~ {pixel_array.max()}")

    # 이미지 저장
    if len(pixel_array.shape) == 3:
        # RGB 이미지
        img = Image.fromarray(pixel_array.astype(np.uint8))
    else:
        # Grayscale 이미지
        img = Image.fromarray(pixel_array.astype(np.uint8))

    output_file = 'dicom_sample_001.png'
    img.save(output_file)
    print(f"\n✅ 이미지 저장: {output_file}")
else:
    print("  ⚠️ Pixel Array 없음")

print("\n" + "=" * 100)
