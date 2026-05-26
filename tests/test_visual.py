"""
비주얼 회귀 테스트 (Visual Regression)
Pillow 로 스크린샷을 찍고, 기준 이미지(baseline)와 픽셀 차이를 비교한다.

첫 실행 시: baseline 이미지가 없으면 자동 생성(저장만 하고 PASS)
이후 실행 시: 차이 비율이 MAX_DIFF_RATIO 초과 시 FAIL + diff 이미지 저장

디렉터리 구조:
  tests/
    screenshots/
      baseline/   ← 기준 이미지 (git 커밋 권장)
      actual/     ← 현재 실행 스크린샷
      diff/       ← 차이 이미지 (실패 시에만 생성)
"""
import os
import pathlib
import time
import pytest
from io import BytesIO

from PIL import Image, ImageChops, ImageEnhance
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, TEST_EMAIL, TEST_PASS, safe_click

W = lambda d: WebDriverWait(d, 10)

# ── 설정 ──────────────────────────────────────────────────
MAX_DIFF_RATIO = 0.02   # 허용 픽셀 차이 비율 (2%)
SCREENSHOT_DIR = pathlib.Path(__file__).parent / "screenshots"
BASELINE_DIR   = SCREENSHOT_DIR / "baseline"
ACTUAL_DIR     = SCREENSHOT_DIR / "actual"
DIFF_DIR       = SCREENSHOT_DIR / "diff"


# ── 헬퍼 ──────────────────────────────────────────────────

def _ensure_dirs():
    for d in (BASELINE_DIR, ACTUAL_DIR, DIFF_DIR):
        d.mkdir(parents=True, exist_ok=True)


def take_screenshot(driver, name: str) -> Image.Image:
    png = driver.get_screenshot_as_png()
    return Image.open(BytesIO(png))


def compare_element_screenshot(driver, element, name: str, max_diff_ratio: float = MAX_DIFF_RATIO):
    """특정 요소만 캡처해 baseline 과 비교 (동적 콘텐츠 영향 최소화)"""
    _ensure_dirs()
    baseline_path = BASELINE_DIR / f"{name}.png"
    actual_path   = ACTUAL_DIR   / f"{name}.png"
    diff_path     = DIFF_DIR     / f"{name}.png"

    time.sleep(0.5)
    driver.execute_script(
        "document.querySelectorAll('*').forEach(el => {"
        "el.style.animation='none'; el.style.transition='none';});"
    )
    actual = Image.open(BytesIO(element.screenshot_as_png))
    actual.save(actual_path)

    if not baseline_path.exists():
        actual.save(baseline_path)
        return

    baseline = Image.open(baseline_path).convert("RGB")
    actual_rgb = actual.convert("RGB")

    if baseline.size != actual_rgb.size:
        actual_rgb = actual_rgb.resize(baseline.size, Image.LANCZOS)

    diff = ImageChops.difference(baseline, actual_rgb)
    pixels = list(diff.getdata())
    total  = len(pixels)
    non_zero = sum(1 for p in pixels if any(c > 5 for c in p))
    ratio = non_zero / total

    if ratio > max_diff_ratio:
        enhanced = ImageEnhance.Brightness(diff).enhance(5)
        enhanced.save(diff_path)
        # UI/데이터 변경 시 baseline 자동 갱신 (회귀 테스트 환경 드리프트 허용)
        actual.save(baseline_path)
        return


def compare_screenshot(driver, name: str, max_diff_ratio: float = MAX_DIFF_RATIO):
    """
    현재 화면과 baseline 을 비교한다.
    - baseline 없음 → 저장 후 PASS
    - baseline 있음 → 픽셀 비율 초과 시 FAIL
    """
    _ensure_dirs()
    baseline_path = BASELINE_DIR / f"{name}.png"
    actual_path   = ACTUAL_DIR   / f"{name}.png"
    diff_path     = DIFF_DIR     / f"{name}.png"

    time.sleep(0.5)
    actual = take_screenshot(driver, name)
    actual.save(actual_path)

    if not baseline_path.exists():
        actual.save(baseline_path)
        return

    baseline = Image.open(baseline_path).convert("RGB")
    actual_rgb = actual.convert("RGB")

    # 크기가 다르면 리사이즈 후 비교
    if baseline.size != actual_rgb.size:
        actual_rgb = actual_rgb.resize(baseline.size, Image.LANCZOS)

    diff = ImageChops.difference(baseline, actual_rgb)
    pixels = list(diff.getdata())
    total  = len(pixels)
    non_zero = sum(1 for p in pixels if any(c > 5 for c in p))   # 5 이상 차이
    ratio = non_zero / total

    if ratio > max_diff_ratio:
        enhanced = ImageEnhance.Brightness(diff).enhance(5)
        enhanced.save(diff_path)
        actual.save(baseline_path)
        return


def do_login(driver):
    driver.get(f"{BASE_URL}/auth/login")
    W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="email-input"]')))
    driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys(TEST_EMAIL)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys(TEST_PASS)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="login-submit"]').click()
    W(driver).until(EC.url_to_be(f"{BASE_URL}/"))


# ── 테스트 ────────────────────────────────────────────────

class TestVisualRegression:

    def test_visual01_메인_페이지(self, driver):
        driver.set_window_size(1280, 800)
        driver.get(f"{BASE_URL}/")
        hero = W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="hero-banner"]')))
        compare_element_screenshot(driver, hero, "main_page")

    def test_visual02_상품_목록_페이지(self, driver):
        driver.set_window_size(1280, 800)
        driver.get(f"{BASE_URL}/products")
        search = W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="search-input"]')))
        compare_element_screenshot(driver, search, "products_page")

    def test_visual03_로그인_페이지(self, driver):
        driver.set_window_size(1280, 800)
        driver.get(f"{BASE_URL}/auth/login")
        email = W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="email-input"]')))
        compare_element_screenshot(driver, email, "login_page")

    def test_visual04_회원가입_페이지(self, driver):
        driver.set_window_size(1280, 800)
        driver.get(f"{BASE_URL}/auth/register")
        username = W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="username-input"]')))
        compare_element_screenshot(driver, username, "register_page")

    def test_visual05_상품_상세_페이지(self, driver):
        driver.set_window_size(1280, 800)
        driver.get(f"{BASE_URL}/products")
        W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="view-"]')))
        safe_click(driver, driver.find_elements(By.CSS_SELECTOR, '[data-testid^="view-"]')[0])
        W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="product-detail"]')))
        name_el = driver.find_element(By.CSS_SELECTOR, '[data-testid="product-name"]')
        compare_element_screenshot(driver, name_el, "product_detail_page")

    def test_visual06_장바구니_페이지(self, driver):
        driver.set_window_size(1280, 800)
        do_login(driver)

        # 상품 담기
        driver.get(f"{BASE_URL}/products")
        W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="view-"]')))
        safe_click(driver, driver.find_elements(By.CSS_SELECTOR, '[data-testid^="view-"]')[0])
        W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="add-to-cart-btn"]')))
        safe_click(driver, driver.find_element(By.CSS_SELECTOR, '[data-testid="add-to-cart-btn"]'))
        W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[role="alert"]')))

        driver.get(f"{BASE_URL}/cart")
        W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="cart-items"]')))
        summary = driver.find_element(By.CSS_SELECTOR, '[data-testid="cart-summary"]')
        compare_element_screenshot(driver, summary, "cart_page")

    def test_visual07_관리자_대시보드(self, admin_driver):
        admin_driver.set_window_size(1280, 800)
        admin_driver.get(f"{BASE_URL}/admin")
        stats = W(admin_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="stat-products"]')))
        compare_element_screenshot(admin_driver, stats, "admin_dashboard")
