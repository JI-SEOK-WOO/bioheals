# PG사 환경변수 설정 가이드

## 📋 개요
각 PG사(이니시스, 나이스페이, 토스페이먼츠)의 결제 연동을 위해 필요한 환경변수를 설정하는 방법입니다.

---

## 🔧 설정 방법

### 1단계: `.env` 파일 생성

`frontend` 폴더에 `.env` 파일을 생성합니다.

```bash
# Windows PowerShell
cd frontend
New-Item -ItemType File -Path ".env" -Force

# 또는 직접 파일 생성
# frontend/.env 파일을 생성
```

### 2단계: 환경변수 값 입력

`.env` 파일에 아래 형식으로 각 PG사의 키 값을 입력합니다:

```env
# 이니시스
VITE_INICIS_MID=your_inicis_mid_here
VITE_INICIS_MKEY=your_inicis_mkey_here

# 나이스페이
VITE_NICEPAY_CLIENT_ID=your_nicepay_client_id_here
VITE_NICEPAY_MODE=development

# 토스페이먼츠
VITE_TOSS_CLIENT_KEY=test_ck_..._or_live_ck_...
```

---

## 📝 각 PG사별 키 발급 방법

### 1. 이니시스 (KG이니시스)

#### 키 발급 위치
- **이니시스 가맹점 관리자**: https://iniweb.inicis.com/
- 로그인 후 **가맹점 정보** → **가맹점 정보 조회** 메뉴

#### 필요한 정보
- **MID (가맹점 ID)**: 예) `inipaytest`
- **MKEY (가맹점 키)**: 예) `ItEQKi3rY7uvDS8l`

#### `.env` 설정 예시
```env
# 테스트 계정 (INIpayTest)
VITE_INICIS_MID=INIpayTest
VITE_INICIS_MKEY=ItEQKi3rY7uvDS8l
```

#### 테스트 계정 정보
- **테스트 MID**: `INIpayTest` (일반결제용)
- **로그인 ID**: `INIpayTest`
- **로그인 P.W**: `inicis~1111`
- **가맹점관리자**: https://iniweb.inicis.com/
- **INIAPI key**: `ItEQKi3rY7uvDS8l`
- **signkey**: `SU5JTElURV9UUklQTEVERVNfS0VZU1RS`

#### 테스트 주의사항
1. 테스트 계정으로 결제 시 지불수단별로 거래가 실승인됩니다.
2. 테스트 거래건은 당일 자정(24:00) 이전에 자동으로 취소처리됩니다.
3. 가상계좌 입금건은 가맹점관리자 또는 환불 API를 통해 환불요청해야 환불처리됩니다 (자동취소X).
4. 국민카드, 카카오뱅크 카드는 테스트 결제가 불가하여 오류가 발생될 수 있습니다. 다른 카드로 테스트해주세요.

---

### 2. 나이스페이 (나이스페이먼츠)

#### 키 발급 위치
- **나이스페이 관리자**: https://npg.nicepay.co.kr/
- 로그인 후 **가맹점 관리** → **가맹점 정보** 메뉴

#### 필요한 정보
- **CLIENT_ID**: 예) `S0_0a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6`
- **MODE**: 
  - 테스트: `development`
  - 운영: `production`

#### `.env` 설정 예시
```env
VITE_NICEPAY_CLIENT_ID=S0_0a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
VITE_NICEPAY_MODE=development
```

---

### 3. 토스페이먼츠

#### 키 발급 위치
- **토스페이먼츠 관리자**: https://developers.tosspayments.com/
- 로그인 후 **내 가맹점** → **가맹점 정보** → **시크릿 키** 메뉴

#### 필요한 정보
- **CLIENT_KEY**: 
  - 테스트: `test_ck_...`로 시작
  - 운영: `live_ck_...`로 시작

#### `.env` 설정 예시
```env
# 테스트 환경
VITE_TOSS_CLIENT_KEY=test_ck_DocsOaPz8L5KkmNPzroW47XLw4

# 운영 환경
VITE_TOSS_CLIENT_KEY=live_ck_...
```

---

## ⚙️ 사용 중인 PG사만 설정

현재 `PaymentModal.vue`에서 기본 PG는 **이니시스**로 설정되어 있습니다.

```javascript
const selectedPG = ref('inicis') // 기본 PG
```

### 이니시스만 사용하는 경우
```env
# 이니시스만 설정
VITE_INICIS_MID=your_inicis_mid
VITE_INICIS_MKEY=your_inicis_mkey
```

### 나이스페이로 변경하는 경우
1. `PaymentModal.vue`에서 `selectedPG` 변경:
   ```javascript
   const selectedPG = ref('nicepay') // 나이스페이로 변경
   ```
2. `.env`에 나이스페이 키 설정:
   ```env
   VITE_NICEPAY_CLIENT_ID=your_nicepay_client_id
   VITE_NICEPAY_MODE=development
   ```

### 토스페이먼츠로 변경하는 경우
1. `PaymentModal.vue`에서 `selectedPG` 변경:
   ```javascript
   const selectedPG = ref('toss') // 토스페이먼츠로 변경
   ```
2. `.env`에 토스페이먼츠 키 설정:
   ```env
   VITE_TOSS_CLIENT_KEY=test_ck_...
   ```

---

## 🔄 환경변수 적용 방법

### 개발 서버 재시작
환경변수를 변경한 후에는 **반드시 개발 서버를 재시작**해야 합니다:

```bash
# 개발 서버 중지 (Ctrl+C)
# 그 다음 다시 시작
npm run dev
```

### 빌드 시
프로덕션 빌드 시에도 환경변수가 포함됩니다:

```bash
npm run build
```

---

## 🔒 보안 주의사항

### ⚠️ 중요
1. **`.env` 파일은 절대 Git에 커밋하지 마세요**
   - `.gitignore`에 `.env`가 포함되어 있는지 확인
   - 실제 키 값이 노출되면 보안 위험

2. **`.env.example` 파일 사용**
   - 템플릿은 `.env.example`에 저장
   - 실제 키 값은 `.env`에만 저장

3. **운영 환경**
   - 운영 서버에서는 환경변수를 서버 설정에서 관리
   - CI/CD 파이프라인에서 환경변수 주입

---

## ✅ 확인 방법

환경변수가 제대로 로드되었는지 확인:

1. 브라우저 개발자 도구 콘솔에서 확인:
   ```javascript
   console.log(import.meta.env.VITE_INICIS_MID)
   ```

2. 결제 모달에서 결제 시도 시 PG사 위젯이 정상적으로 열리는지 확인

---

## 📞 문제 해결

### 환경변수가 적용되지 않는 경우
1. `.env` 파일이 `frontend` 폴더 루트에 있는지 확인
2. 환경변수 이름이 `VITE_`로 시작하는지 확인
3. 개발 서버를 재시작했는지 확인
4. 파일 인코딩이 UTF-8인지 확인

### PG사 위젯이 열리지 않는 경우
1. 해당 PG사의 스크립트가 `index.html`에 로드되어 있는지 확인
2. 환경변수 값이 올바른지 확인
3. 브라우저 콘솔에서 에러 메시지 확인

---

## 📚 참고 자료

- [이니시스 개발자 가이드](https://www.inicis.com/)
- [나이스페이 개발자 가이드](https://developer.nicepay.co.kr/)
- [토스페이먼츠 개발자 가이드](https://docs.tosspayments.com/)






