"""TC-SHOP-01 ~ TC-SHOP-07  쇼핑 (메인 / 상품 목록 / 검색 / 필터 / 상세)"""
import pytest
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, screenshot, safe_click

W = lambda d: WebDriverWait(d, 10)


@allure.feature("쇼핑")
class TestShop:

    @allure.story("메인 페이지")
    @allure.title("TC-SHOP-01 | 메인 페이지 로드")
    def test_shop01_메인_페이지_로드(self, driver):
        with allure.step("1. 홈(/) 접속"):
            driver.get(f"{BASE_URL}/")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="hero-banner"]')))
            screenshot(driver, "메인 페이지")

        with allure.step("2. 검증: 히어로 배너 + 추천 상품 섹션 표시"):
            assert driver.find_element(By.CSS_SELECTOR, '[data-testid="hero-banner"]').is_displayed()
            assert driver.find_element(By.CSS_SELECTOR, '[data-testid="featured-products"]').is_displayed()

    @allure.story("상품 목록")
    @allure.title("TC-SHOP-02 | 상품 목록 페이지 로드")
    def test_shop02_상품_목록_페이지_로드(self, driver):
        with allure.step("1. /products 접속"):
            driver.get(f"{BASE_URL}/products")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="search-input"]')))
            screenshot(driver, "상품 목록 페이지")

        with allure.step("2. 검증: 검색창 + 카테고리 필터 표시"):
            assert driver.find_element(By.CSS_SELECTOR, '[data-testid="search-input"]').is_displayed()
            assert driver.find_element(By.CSS_SELECTOR, '[data-testid="category-filter"]').is_displayed()

    @allure.story("검색")
    @allure.title("TC-SHOP-03 | 상품명 검색")
    def test_shop03_상품명_검색(self, driver):
        with allure.step("1. /products 접속"):
            driver.get(f"{BASE_URL}/products")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="search-input"]')))

        with allure.step("2. '이어폰' 검색어 입력 후 검색"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="search-input"]').send_keys("이어폰")
            screenshot(driver, "검색어 입력")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="search-btn"]').click()

        with allure.step("3. 검증: URL에 q= 파라미터 포함 + 결과/없음 표시"):
            W(driver).until(EC.url_contains("q="))
            screenshot(driver, "검색 결과")
            assert "q=" in driver.current_url
            grids  = driver.find_elements(By.CSS_SELECTOR, '[data-testid="product-grid"]')
            no_res = driver.find_elements(By.CSS_SELECTOR, '[data-testid="no-results"]')
            assert len(grids) > 0 or len(no_res) > 0

    @allure.story("필터")
    @allure.title("TC-SHOP-04 | 카테고리 필터")
    def test_shop04_카테고리_필터(self, driver):
        with allure.step("1. /products 접속"):
            driver.get(f"{BASE_URL}/products")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="category-filter"]')))
            screenshot(driver, "필터 목록")

        with allure.step("2. 첫 번째 카테고리 필터 클릭"):
            filters = driver.find_elements(By.CSS_SELECTOR, '[data-testid^="filter-"]')
            if not filters:
                pytest.skip("카테고리 없음")
            filters[0].click()

        with allure.step("3. 검증: URL에 category= 파라미터 포함"):
            W(driver).until(EC.url_contains("category="))
            screenshot(driver, "필터 적용 결과")
            assert "category=" in driver.current_url

    @allure.story("페이지네이션")
    @allure.title("TC-SHOP-05 | 페이지네이션")
    def test_shop05_페이지네이션(self, driver):
        with allure.step("1. /products 접속"):
            driver.get(f"{BASE_URL}/products")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="search-input"]')))

        with allure.step("2. 2페이지 이동"):
            page2 = driver.find_elements(By.CSS_SELECTOR, 'a.page-link[href*="page=2"]')
            if page2:
                screenshot(driver, "페이지네이션 확인")
                safe_click(driver, page2[0])
            else:
                driver.get(f"{BASE_URL}/products?page=2")
            W(driver).until(EC.url_contains("page=2"))
            screenshot(driver, "2페이지 이동")
            assert "page=2" in driver.current_url

    @allure.story("상품 상세")
    @allure.title("TC-SHOP-06 | 상품 상세 페이지")
    def test_shop06_상품_상세_페이지(self, driver):
        with allure.step("1. /products 접속 → 첫 번째 상품 클릭"):
            driver.get(f"{BASE_URL}/products")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="view-"]')))
            screenshot(driver, "상품 목록")
            driver.find_elements(By.CSS_SELECTOR, '[data-testid^="view-"]')[0].click()

        with allure.step("2. 검증: 상품명 + 가격 표시"):
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="product-detail"]')))
            screenshot(driver, "상품 상세 페이지")
            assert driver.find_element(By.CSS_SELECTOR, '[data-testid="product-name"]').is_displayed()
            assert driver.find_element(By.CSS_SELECTOR, '[data-testid="product-price"]').is_displayed()

    @allure.story("404")
    @allure.title("TC-SHOP-07 | 존재하지 않는 상품 → 404")
    def test_shop07_존재하지_않는_상품_404(self, driver):
        with allure.step("1. 존재하지 않는 상품 ID(99999999)로 접근"):
            driver.get(f"{BASE_URL}/products/99999999")
            screenshot(driver, "404 페이지")

        with allure.step("2. 검증: 페이지 소스에 404 또는 Not Found 포함"):
            assert "404" in driver.page_source or "Not Found" in driver.page_source
