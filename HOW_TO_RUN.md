# Selenium 테스트 실행 가이드 (Allure Report)

## 리포트 미리보기

테스트를 실행하면 아래와 같은 Allure 리포트를 확인할 수 있습니다.

- **Overview** : 전체 통과/실패/스킵 현황
- **Suites** : 기능별(인증 / 쇼핑 / 장바구니 / 관리자) 트리
- 각 테스트 클릭 시:
  - 단계별 `with allure.step()` 내역
  - 단계마다 찍힌 📸 스크린샷
  - 🎬 GIF 녹화 (전체 흐름)
  - 🔗 실패 시점 URL + 📄 페이지 소스

---

## 디렉터리 구조

```
selenium-tests/
├── conftest.py              # fixture + VideoRecorder + Allure hook
├── pytest.ini               # --alluredir=allure-results 기본 설정
├── requirements.txt         # allure-pytest, selenium, Pillow 등
├── .env.example             # 환경변수 예시
└── tests/
    ├── test_auth.py         # TC-AUTH-01~12  인증
    ├── test_shop.py         # TC-SHOP-01~07  쇼핑
    ├── test_cart.py         # TC-CART-01~10  장바구니/결제
    ├── test_admin.py        # TC-ADMIN-01~09 관리자
    ├── test_visual.py       # 비주얼 회귀 (Pillow 스크린샷 비교)
    └── test_responsive.py   # 반응형 UI (뷰포트별)
```

---

## 1. 최초 환경 설정

```bash
cd selenium-tests

# 가상환경
python3 -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate

# Python 패키지
pip install -r requirements.txt

# 환경변수 파일
cp .env.example .env
# .env 열어서 BASE_URL, 계정 정보 확인
```

### Allure CLI 설치 (리포트 열람용, 최초 1회)

```bash
# macOS
brew install allure

# Windows (Scoop)
scoop install allure

# 수동 설치 (Java 필요)
# https://github.com/allure-framework/allure2/releases 에서 zip 다운로드 후 PATH 등록
```

> Chrome & ChromeDriver는 Selenium 4.6+ 의 **Selenium Manager**가 자동 설치합니다.

---

## 2. 테스트 실행

```bash
# 전체 실행 (allure-results/ 자동 생성)
pytest

# 특정 파일만
pytest tests/test_auth.py
pytest tests/test_cart.py
pytest tests/test_responsive.py

# 특정 TC만
pytest -k "test_auth01 or test_auth09"

# 창 없이 실행 (CI)
HEADLESS=true pytest
```

---

## 3. Allure 리포트 열기

```bash
# 로컬 서버로 바로 열기 (브라우저 자동 실행)
allure serve allure-results

# 또는 정적 파일로 먼저 생성 후 열기
allure generate allure-results -o allure-report --clean
allure open allure-report
```

`allure serve` 실행 후 브라우저에서 `http://localhost:PORT` 로 접속됩니다.

---

## 4. 리포트 구조 설명

| 탭 | 내용 |
|---|---|
| Overview | 전체 통과율, 심각도별 분포, 실행 시간 |
| Suites | 기능(feature) > 스토리(story) > 테스트 트리 |
| Behaviors | @allure.feature / @allure.story 기준 분류 |
| Timeline | 테스트 실행 시간 순서 |

### 개별 테스트 클릭 시

```
Test Body
  ├── 1. 페이지 이동           ← allure.step
  │     └── 📸 스크린샷        ← screenshot() 함수 호출
  ├── 2. 폼 입력
  │     └── 📸 스크린샷
  ├── 3. 버튼 클릭
  └── 4. 검증
        └── 📸 스크린샷

Attachments
  ├── 🔗 현재 URL
  ├── 📸 최종 스크린샷 [성공/실패]
  ├── 📄 페이지 소스 (실패 시에만)
  └── 🎬 테스트 녹화 (GIF)     ← VideoRecorder 자동 첨부
```

---

## 5. 환경변수 (.env)

| 변수 | 기본값 | 설명 |
|---|---|---|
| BASE_URL | http://localhost:5001 | 테스트 대상 서버 |
| TEST_EMAIL | user@shop.com | 일반 유저 이메일 |
| TEST_PASSWORD | user1234 | 일반 유저 비밀번호 |
| TEST_USERNAME | user | 일반 유저 아이디 |
| ADMIN_EMAIL | admin@shop.com | 관리자 이메일 |
| ADMIN_PASSWORD | admin1234 | 관리자 비밀번호 |
| HEADLESS | false | true = 창 없이 실행 |

---

## 6. 비주얼 회귀 테스트 워크플로

1. **최초 실행** → `tests/screenshots/baseline/` 에 기준 이미지 생성 → SKIP
2. **이후 실행** → 현재 화면과 비교, 픽셀 차이 2% 초과 시 FAIL
3. **diff 이미지** → `tests/screenshots/diff/` 저장
4. **baseline 갱신** → `baseline/` 폴더 삭제 후 재실행
