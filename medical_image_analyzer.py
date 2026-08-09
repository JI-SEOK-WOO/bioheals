# -*- coding: utf-8 -*-
"""
의료영상 분석 프로그램 - 간초음파 DICOM 이미지 분석
"""

import sys
import os
import pydicom
import numpy as np
from PIL import Image
import json
from datetime import datetime
import pymysql

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

DB_CONFIG = {
    'host': 'my8003.gabiadb.com',
    'port': 3306,
    'user': 'bioheals',
    'password': 'qkektks94@g',
    'database': 'bioheals',
    'charset': 'utf8mb4'
}

class MedicalImageAnalyzer:
    def __init__(self, dicom_dir):
        self.dicom_dir = dicom_dir
        self.images = []
        self.metadata = {}

    def load_dicom_series(self):
        """DICOM 시리즈 파일 로드"""
        print(f"DICOM 파일 로딩: {self.dicom_dir}")

        dcm_files = [f for f in os.listdir(self.dicom_dir) if f.endswith('.dcm')]
        dcm_files.sort()

        print(f"  총 {len(dcm_files)}개 파일 발견")

        for idx, dcm_file in enumerate(dcm_files):
            file_path = os.path.join(self.dicom_dir, dcm_file)
            try:
                ds = pydicom.dcmread(file_path)

                # 첫 번째 파일에서 메타데이터 추출
                if idx == 0:
                    self.metadata = {
                        'patient_name': str(ds.get('PatientName', '')),
                        'patient_id': str(ds.get('PatientID', '')),
                        'patient_birth_date': str(ds.get('PatientBirthDate', '')),
                        'patient_sex': str(ds.get('PatientSex', '')),
                        'study_date': str(ds.get('StudyDate', '')),
                        'study_time': str(ds.get('StudyTime', '')),
                        'study_description': str(ds.get('StudyDescription', '')),
                        'series_description': str(ds.get('SeriesDescription', '')),
                        'modality': str(ds.get('Modality', '')),
                        'manufacturer': str(ds.get('Manufacturer', '')),
                        'model': str(ds.get('ManufacturerModelName', ''))
                    }

                    print(f"\n[메타데이터]")
                    print(f"  환자: {self.metadata['patient_name']}")
                    print(f"  검사: {self.metadata['study_description']}")
                    print(f"  날짜: {self.metadata['study_date']}")

                # 이미지 데이터 추출
                if hasattr(ds, 'pixel_array'):
                    self.images.append({
                        'file_name': dcm_file,
                        'pixel_array': ds.pixel_array,
                        'instance_number': ds.get('InstanceNumber', idx + 1)
                    })

            except Exception as e:
                print(f"  ⚠️ {dcm_file} 읽기 실패: {str(e)}")

        print(f"\n✅ {len(self.images)}개 이미지 로드 완료")
        return len(self.images) > 0

    def analyze_liver_ultrasound(self):
        """간초음파 이미지 분석"""
        print("\n[간초음파 분석]")

        analysis_result = {
            'total_images': len(self.images),
            'image_quality': '양호',
            'findings': []
        }

        # 이미지 품질 분석
        if len(self.images) > 0:
            # 평균 밝기 및 대비 분석
            brightness_values = []
            contrast_values = []

            for img_data in self.images[:5]:  # 처음 5개 이미지 샘플링
                pixel_array = img_data['pixel_array']
                brightness = np.mean(pixel_array)
                contrast = np.std(pixel_array)

                brightness_values.append(brightness)
                contrast_values.append(contrast)

            avg_brightness = np.mean(brightness_values)
            avg_contrast = np.mean(contrast_values)

            print(f"  평균 밝기: {avg_brightness:.2f}")
            print(f"  평균 대비: {avg_contrast:.2f}")

            analysis_result['avg_brightness'] = float(avg_brightness)
            analysis_result['avg_contrast'] = float(avg_contrast)

            # 이미지 품질 평가
            if avg_brightness > 50 and avg_contrast > 30:
                analysis_result['image_quality'] = '양호'
                print(f"  이미지 품질: 양호")
            else:
                analysis_result['image_quality'] = '보통'
                print(f"  이미지 품질: 보통")

        return analysis_result

    def save_representative_images(self, output_dir='liver_ultrasound_images', num_images=5):
        """대표 이미지 저장"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        print(f"\n[대표 이미지 저장]")

        # 이미지 간격 계산
        step = max(1, len(self.images) // num_images)
        saved_images = []

        for i in range(0, len(self.images), step):
            if len(saved_images) >= num_images:
                break

            img_data = self.images[i]
            pixel_array = img_data['pixel_array']

            # 이미지 저장
            img = Image.fromarray(pixel_array.astype(np.uint8))
            output_file = os.path.join(output_dir, f"liver_us_{img_data['instance_number']:03d}.png")
            img.save(output_file)

            saved_images.append(output_file)
            print(f"  저장: {output_file}")

        return saved_images

    def save_to_database(self, user_id=1):
        """데이터베이스에 저장"""
        print("\n[데이터베이스 저장]")

        conn = pymysql.connect(**DB_CONFIG)
        cur = conn.cursor()

        # 검사 날짜 파싱
        study_date_str = self.metadata['study_date']
        exam_date = f"{study_date_str[:4]}-{study_date_str[4:6]}-{study_date_str[6:8]}"

        # 분석 결과
        analysis = self.analyze_liver_ultrasound()

        # liver_cancer_check 테이블에 삽입
        sql = """
            INSERT INTO liver_cancer_check
            (user_id, name, exam_date, institution_name,
             ultrasound_result, ultrasound_findings,
             judgment, recommendation, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
        """

        # 초음파 소견 생성
        findings = f"간초음파 검사 완료. 총 {analysis['total_images']}개 이미지 획득.\n"
        findings += f"이미지 품질: {analysis['image_quality']}\n"
        findings += f"장비: {self.metadata['manufacturer']} {self.metadata['model']}"

        values = (
            user_id,
            self.metadata['patient_name'],
            exam_date,
            '장이편한내과의원',
            '검사완료',
            findings,
            '정밀검사 필요시 전문의 상담 권장',
            '정기적인 간초음파 검진 권장',
        )

        try:
            cur.execute(sql, values)
            conn.commit()
            record_id = cur.lastrowid
            print(f"  ✅ 데이터베이스 저장 완료 (ID: {record_id})")
            return record_id
        except Exception as e:
            print(f"  ❌ 저장 실패: {str(e)}")
            conn.rollback()
            return None
        finally:
            conn.close()

def main():
    print("=" * 100)
    print("의료영상 분석 프로그램 - 간초음파")
    print("=" * 100)

    # DICOM 디렉토리 경로
    dicom_dir = r'CheckUp\DCMData\3634\20250509\Series001'

    if not os.path.exists(dicom_dir):
        print(f"❌ 디렉토리를 찾을 수 없습니다: {dicom_dir}")
        return

    # 분석기 생성
    analyzer = MedicalImageAnalyzer(dicom_dir)

    # DICOM 파일 로드
    if analyzer.load_dicom_series():
        # 간초음파 분석
        analysis_result = analyzer.analyze_liver_ultrasound()

        # 대표 이미지 저장
        saved_images = analyzer.save_representative_images()

        # 데이터베이스 저장
        record_id = analyzer.save_to_database()

        print("\n" + "=" * 100)
        print("✅ 의료영상 분석 완료!")
        print("=" * 100)
    else:
        print("❌ DICOM 파일 로드 실패")

if __name__ == '__main__':
    main()
