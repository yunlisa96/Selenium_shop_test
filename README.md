# Selenium Shop Test

ShopTest 쇼핑몰을 대상으로 한 **Selenium + pytest** E2E 테스트 프로젝트입니다.  
인증, 쇼핑, 장바구니, 관리자, 반응형 UI, 비주얼 회귀 테스트를 포함하며 **Allure Report**와 **pytest-html** 리포트를 지원합니다.

## 주요 기능

- **Allure Report** — 단계별 스크린샷, 실패 시 페이지 소스, GIF 녹화 첨부
- **pytest-html** — `report.html` 자동 생성
- **비주얼 회귀** — Pillow 기반 스크린샷 비교 (`tests/screenshots/baseline/`)
- **반응형 테스트** — mobile / tablet / desktop 뷰포트 검증

## 테스트 범위

| 파일 | 설명 |
|------|------|
| `tests/test_auth.py` | TC-AUTH-01~12 인증 (로그인, 회원가입, 로그아웃) |
| `tests/test_shop.py` | TC-SHOP-01~07 쇼핑 (목록, 검색, 필터, 페이지네이션) |
| `tests/test_cart.py` | TC-CART-01~10 장바구니 / 결제 |
| `tests/test_admin.py` | TC-ADMIN-01~09 관리자 (접근 제어, 상품 CRUD, 주문) |
| `tests/test_responsive.py` | RESP-01~06 반응형 UI (뷰포트별 레이아웃) |
| `tests/test_visual.py` | 비주얼 회귀 (메인, 상품, 로그인, 장바구니 등) |

## 사전 요구사항

- Python 3.9+
- Google Chrome
- ShopTest 쇼핑몰 서버 실행 중 (`BASE_URL`, 기본 `http://localhost:5001`)
- Allure CLI (리포트 열람 시, 선택)

> Selenium 4.6+는 **Selenium Manager**가 ChromeDriver를 자동으로 관리합니다.

## 설치 및 실행

```bash
# 1. 저장소 클론
git clone https://github.com/yunlisa96/Selenium_shop_test.git
cd Selenium_shop_test

# 2. 가상환경
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. 의존성 설치
pip install -r requirements.txt

# 4. 환경변수 설정
cp .env.example .env
# .env 에서 BASE_URL, 테스트 계정 확인

# 5. 테스트 실행
pytest
```

### 실행 예시

```bash
# 특정 파일만
pytest tests/test_auth.py
pytest tests/test_cart.py

# 특정 TC만
pytest -k "test_cart09"

# Headless (CI)
HEADLESS=true pytest
```

## 리포트 확인

### pytest-html

테스트 실행 후 프로젝트 루트에 `report.html`이 생성됩니다. (`.gitignore` 제외)

### Allure Report

```bash
# macOS
brew install allure

# 리포트 열기
allure serve allure-results
```

자세한 리포트 구조와 Allure 설치 방법은 [HOW_TO_RUN.md](./HOW_TO_RUN.md)를 참고하세요.

## 환경변수 (`.env`)

| 변수 | 기본값 | 설명 |
|------|--------|------|
| `BASE_URL` | `http://localhost:5001` | 테스트 대상 서버 |
| `TEST_EMAIL` | `user@shop.com` | 일반 유저 이메일 |
| `TEST_PASSWORD` | `user1234` | 일반 유저 비밀번호 |
| `TEST_USERNAME` | `user` | 일반 유저 아이디 |
| `ADMIN_EMAIL` | `admin@shop.com` | 관리자 이메일 |
| `ADMIN_PASSWORD` | `admin1234` | 관리자 비밀번호 |
| `HEADLESS` | `false` | `true`면 브라우저 창 없이 실행 |

## 프로젝트 구조

```
.
├── conftest.py              # fixture, VideoRecorder, Allure hook
├── pytest.ini               # pytest / Allure / HTML 리포트 설정
├── requirements.txt
├── .env.example
├── HOW_TO_RUN.md            # 상세 실행 가이드
└── tests/
    ├── test_auth.py
    ├── test_shop.py
    ├── test_cart.py
    ├── test_admin.py
    ├── test_responsive.py
    ├── test_visual.py
    └── screenshots/
        └── baseline/        # 비주얼 회귀 기준 이미지
```

## 비주얼 회귀 테스트

1. **최초 실행** — `tests/screenshots/baseline/`에 기준 이미지 생성
2. **이후 실행** — 현재 화면과 픽셀 비교 (허용 차이 2%)
3. **차이 발생 시** — `tests/screenshots/diff/`에 diff 이미지 저장, baseline 자동 갱신

## 라이선스

이 프로젝트는 학습 및 테스트 자동화 실습용입니다.
