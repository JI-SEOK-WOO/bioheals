"""
bcrypt 해시 검증 스크립트
사용법: python verify_bcrypt.py "비밀번호"
"""

import bcrypt
import sys
import os

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    os.system('chcp 65001 > nul 2>&1')  # UTF-8 설정
    sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None

# 제공된 bcrypt 해시
bcrypt_hash = "$2b$12$yaM024RPBSSpzvmUcUH9AeZm5r.BppR5cq6cUzTWw19dmEQ1ht.AO"

def verify_password(password, hash_value):
    """bcrypt 해시와 비밀번호 일치 여부 확인"""
    try:
        # 문자열을 bytes로 변환
        if isinstance(password, str):
            password = password.encode('utf-8')
        if isinstance(hash_value, str):
            hash_value = hash_value.encode('utf-8')
        
        # bcrypt로 검증
        result = bcrypt.checkpw(password, hash_value)
        return result
    except Exception as e:
        print(f"검증 중 오류 발생: {e}")
        return False

def analyze_hash(hash_value):
    """bcrypt 해시 구조 분석"""
    parts = hash_value.split('$')
    if len(parts) >= 4:
        version = parts[1]  # '2b'
        cost = parts[2]     # '12'
        salt_and_hash = parts[3]
        salt = salt_and_hash[:22]
        hash_part = salt_and_hash[22:]
        
        print("=== bcrypt Hash Analysis ===")
        print(f"Full Hash: {hash_value}")
        print(f"Version: {version}")
        print(f"Cost Factor: {cost} (2^{cost} = {2**int(cost)} rounds)")
        print(f"Salt: {salt} (22 chars)")
        print(f"Hash: {hash_part} (31 chars)")
        print("=" * 30)

if __name__ == "__main__":
    analyze_hash(bcrypt_hash)
    
    if len(sys.argv) > 1:
        password = sys.argv[1]
        print(f"\nVerifying password '{password}'...")
        if verify_password(password, bcrypt_hash):
            print("[SUCCESS] Password matches!")
        else:
            print("[FAILED] Password does NOT match.")
    else:
        print("\nUsage: python verify_bcrypt.py 'password_to_verify'")
        print("Example: python verify_bcrypt.py 'mypassword'")

