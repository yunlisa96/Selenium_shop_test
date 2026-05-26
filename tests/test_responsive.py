"""
반응형(Responsive) UI 테스트
mobile / tablet / desktop 뷰포트에서 주요 페이지 레이아웃 검증
"""
import pytest
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import (
    BASE_URL, make_driver, VIEWPORTS, SCROLL_TOLERANCE,
    VideoRecorder, screenshot, safe_click,
)

W = lambda d: WebDriverWait(d, 10)


# ── 뷰포트별 드라이버 fixture ──────────────────────────────

@pytest.fixture(params=list(VIEWPORTS.keys()))
def vp_driver(request):
    vp_name = request.param
    width, height = VIEWPORTS[vp_name]
    d = make_driver()
    d._recorder = VideoRecorder(d)
    d._recorder.start()
    d.set_window_size(width, height)
    d._vp_name = vp_name
    yield d
    d._recorder.stop()
    d.quit()


@pytest.fixture
def mobile_vp_driver():
    """모바일 전용 뷰포트 드라이버"""
    width, height = VIEWPORTS["mobile"]
    d = make_driver()
    d._recorder = VideoRecorder(d)
    d._recorder.start()
    d.set_window_size(width, height)
    d._vp_name = "mobile"
    yield d
    d._recorder.stop()
    d.quit()


# ── 헬퍼 ──────────────────────────────────────────────────

def check_no_horizontal_scroll(driver, vp_name: str):
    tolerance = SCROLL_TOLERANCE[vp_name]
    window_w  = driver.execute_script("return window.innerWidth;")
    body_w    = driver.execute_script("return document.body.scrollWidth;")
    assert body_w <= window_w + tolerance, (
        f"[{vp_name}] 가로 스크롤 발생: body={body_w}px, window={window_w}px"
    )


def is_visible(driver, css: str) -> bool:
    els = driver.find_elements(By.CSS_SELECTOR, css)
    return len(els) > 0 and els[0].is_displayed()


# ── 테스트 ────────────────────────────────────────────────

@allure.feature("반응형 UI")
class TestResponsive:

    @allure.story("메인 페이지")
    @allure.title("RESP-01 | 메인 페이지 레이아웃")
    def test_resp01_메인_페이지_레이아웃(self, vp_driver):
        vp = vp_driver._vp_name
        allure.dynamic.parameter("뷰포트", vp)

        with allure.step(f"1. [{vp}] 홈 접속"):
            vp_driver.get(f"{BASE_URL}/")
            W(vp_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="hero-banner"]')))
            screenshot(vp_driver, f"메인 [{vp}]")

        with allure.step(f"2. 검증: 가로 스크롤 없음 + 히어로 배너 표시"):
            check_no_horizontal_scroll(vp_driver, vp)
            assert is_visible(vp_driver, '[data-testid="hero-banner"]'), "히어로 배너가 보여야 합니다"

    @allure.story("상품 목록")
    @allure.title("RESP-02 | 상품 목록 페이지 레이아웃")
    def test_resp02_상품_목록_페이지_레이아웃(self, vp_driver):
        vp = vp_driver._vp_name
        allure.dynamic.parameter("뷰포트", vp)

        with allure.step(f"1. [{vp}] /products 접속"):
            vp_driver.get(f"{BASE_URL}/products")
            W(vp_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="search-input"]')))
            screenshot(vp_driver, f"상품 목록 [{vp}]")

        with allure.step("2. 검증: 가로 스크롤 없음 + 검색창 표시"):
            check_no_horizontal_scroll(vp_driver, vp)
            assert is_visible(vp_driver, '[data-testid="search-input"]'), "검색창이 보여야 합니다"

    @allure.story("로그인")
    @allure.title("RESP-03 | 로그인 페이지 레이아웃")
    def test_resp03_로그인_페이지_레이아웃(self, vp_driver):
        vp = vp_driver._vp_name
        allure.dynamic.parameter("뷰포트", vp)

        with allure.step(f"1. [{vp}] /auth/login 접속"):
            vp_driver.get(f"{BASE_URL}/auth/login")
            W(vp_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="email-input"]')))
            screenshot(vp_driver, f"로그인 [{vp}]")

        with allure.step("2. 검증: 가로 스크롤 없음 + 입력칸 + 버튼 표시"):
            check_no_horizontal_scroll(vp_driver, vp)
            assert is_visible(vp_driver, '[data-testid="email-input"]'), "이메일 입력칸이 보여야 합니다"
            assert is_visible(vp_driver, '[data-testid="login-submit"]'), "로그인 버튼이 보여야 합니다"

    @allure.story("회원가입")
    @allure.title("RESP-04 | 회원가입 페이지 레이아웃")
    def test_resp04_회원가입_페이지_레이아웃(self, vp_driver):
        vp = vp_driver._vp_name
        allure.dynamic.parameter("뷰포트", vp)

        with allure.step(f"1. [{vp}] /auth/register 접속"):
            vp_driver.get(f"{BASE_URL}/auth/register")
            W(vp_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="username-input"]')))
            screenshot(vp_driver, f"회원가입 [{vp}]")

        with allure.step("2. 검증: 가로 스크롤 없음 + 가입 버튼 표시"):
            check_no_horizontal_scroll(vp_driver, vp)
            assert is_visible(vp_driver, '[data-testid="register-submit"]'), "가입 버튼이 보여야 합니다"

    @allure.story("상품 상세")
    @allure.title("RESP-05 | 상품 상세 페이지 레이아웃")
    def test_resp05_상품_상세_페이지_레이아웃(self, vp_driver):
        vp = vp_driver._vp_name
        allure.dynamic.parameter("뷰포트", vp)

        with allure.step(f"1. [{vp}] 첫 번째 상품 클릭"):
            vp_driver.get(f"{BASE_URL}/products")
            W(vp_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="view-"]')))
            safe_click(vp_driver, vp_driver.find_elements(By.CSS_SELECTOR, '[data-testid^="view-"]')[0])
            W(vp_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="product-detail"]')))
            screenshot(vp_driver, f"상품 상세 [{vp}]")

        with allure.step("2. 검증: 가로 스크롤 없음 + 상품명·가격 표시"):
            check_no_horizontal_scroll(vp_driver, vp)
            assert is_visible(vp_driver, '[data-testid="product-name"]'), "상품명이 보여야 합니다"
            assert is_visible(vp_driver, '[data-testid="product-price"]'), "가격이 보여야 합니다"

    @allure.story("네비게이션")
    @allure.title("RESP-06 | 모바일 햄버거 메뉴 동작")
    def test_resp06_모바일_햄버거_메뉴(self, mobile_vp_driver):
        vp = mobile_vp_driver._vp_name
        allure.dynamic.parameter("뷰포트", vp)

        with allure.step("1. 홈 접속"):
            mobile_vp_driver.get(f"{BASE_URL}/")
            W(mobile_vp_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="hero-banner"]')))

        with allure.step("2. 햄버거 버튼(.navbar-toggler) 클릭"):
            toggler = W(mobile_vp_driver).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".navbar-toggler"))
            )
            safe_click(mobile_vp_driver, toggler)
            screenshot(mobile_vp_driver, "햄버거 메뉴 클릭 후")

        with allure.step("3. 검증: 네비 메뉴 펼쳐짐"):
            W(mobile_vp_driver).until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".navbar-collapse.show")))
            screenshot(mobile_vp_driver, "메뉴 펼쳐진 상태")
            assert is_visible(mobile_vp_driver, ".navbar-collapse.show"), "네비 메뉴가 펼쳐져야 합니다"
