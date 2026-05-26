"""TC-ADMIN-01 ~ TC-ADMIN-09  관리자 기능"""
import re
import time
import pytest
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, get_flash, screenshot, safe_click, accept_alert_if_present

W      = lambda d: WebDriverWait(d, 10)
UNIQUE = lambda: str(int(time.time()))[-6:]


@allure.feature("관리자")
class TestAdminAccess:

    @allure.story("접근 제어")
    @allure.title("TC-ADMIN-01 | 일반 유저의 관리자 페이지 접근 차단")
    def test_admin01_일반_유저_관리자_페이지_접근_차단(self, logged_in_driver):
        with allure.step("1. 일반 유저 로그인 상태로 /admin 접근"):
            logged_in_driver.get(f"{BASE_URL}/admin")
            screenshot(logged_in_driver, "/admin 접근 직후")

        with allure.step("2. 검증: 홈으로 리다이렉트 + 차단 메시지"):
            W(logged_in_driver).until(EC.url_to_be(f"{BASE_URL}/"))
            flash = get_flash(logged_in_driver)
            screenshot(logged_in_driver, "리다이렉트 후")
            assert "관리자만 접근할 수 있습니다" in flash, f"flash: {flash!r}"


@allure.feature("관리자")
class TestAdminDashboard:

    @allure.story("대시보드")
    @allure.title("TC-ADMIN-02 | 관리자 대시보드 조회")
    def test_admin02_관리자_대시보드_조회(self, admin_driver):
        with allure.step("1. /admin 접속"):
            admin_driver.get(f"{BASE_URL}/admin")
            W(admin_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="stat-products"]')))
            screenshot(admin_driver, "대시보드")

        with allure.step("2. 검증: 통계 위젯 + 최근 주문 테이블 표시"):
            assert admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="stat-products"]').is_displayed()
            assert admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="stat-users"]').is_displayed()
            assert admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="stat-orders"]').is_displayed()
            assert admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="recent-orders-table"]').is_displayed()

    @allure.story("상품 목록")
    @allure.title("TC-ADMIN-03 | 관리자 상품 목록 조회")
    def test_admin03_관리자_상품_목록_조회(self, admin_driver):
        with allure.step("1. /admin/products 접속"):
            admin_driver.get(f"{BASE_URL}/admin/products")
            W(admin_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="admin-product-table"]')))
            screenshot(admin_driver, "상품 목록")

        with allure.step("2. 검증: 상품 테이블 + 등록 버튼 표시"):
            assert admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="admin-product-table"]').is_displayed()
            assert admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="add-product-btn"]').is_displayed()


@allure.feature("관리자")
class TestAdminProductCRUD:

    @allure.story("상품 등록")
    @allure.title("TC-ADMIN-04 | 신규 상품 등록")
    def test_admin04_신규_상품_등록(self, admin_driver):
        product_name = f"테스트상품_{UNIQUE()}"

        with allure.step("1. 상품 등록 페이지 이동"):
            admin_driver.get(f"{BASE_URL}/admin/products/new")
            W(admin_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="product-name-input"]')))
            screenshot(admin_driver, "등록 폼")

        with allure.step(f"2. 상품 정보 입력 (이름: {product_name})"):
            admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-name-input"]').send_keys(product_name)
            admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-desc-input"]').send_keys("자동 테스트용 상품")
            admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-price-input"]').send_keys("15000")
            admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-stock-input"]').send_keys("10")
            admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-category-input"]').send_keys("테스트")
            screenshot(admin_driver, "폼 입력 완료")

        with allure.step("3. 등록하기 버튼 클릭"):
            admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-submit-btn"]').click()

        with allure.step("4. 검증: 상품 목록으로 이동 + 등록 메시지 + 목록에 상품명 표시"):
            W(admin_driver).until(EC.url_to_be(f"{BASE_URL}/admin/products"))
            flash = get_flash(admin_driver)
            screenshot(admin_driver, "등록 완료")
            assert "등록되었습니다" in flash, f"flash: {flash!r}"
            table = admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="admin-product-table"]')
            assert product_name in table.text

    @allure.story("상품 등록")
    @allure.title("TC-ADMIN-05 | 상품명 미입력 등록 시도")
    def test_admin05_상품명_미입력_등록_시도(self, admin_driver):
        with allure.step("1. 상품 등록 페이지 이동"):
            admin_driver.get(f"{BASE_URL}/admin/products/new")
            W(admin_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="product-name-input"]')))

        with allure.step("2. 상품명 비운 채 제출"):
            name_input = admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-name-input"]')
            name_input.clear()
            admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-submit-btn"]').click()
            screenshot(admin_driver, "미입력 제출 후")

        with allure.step("3. 검증: 폼 페이지 유지 또는 에러 표시"):
            still_on_form = "/admin/products/new" in admin_driver.current_url
            has_error = len(admin_driver.find_elements(By.CSS_SELECTOR, '[role="alert"]')) > 0
            assert still_on_form or has_error

    @allure.story("상품 수정")
    @allure.title("TC-ADMIN-06 | 상품 정보 수정")
    def test_admin06_상품_정보_수정(self, admin_driver):
        with allure.step("1. 상품 목록에서 첫 번째 상품 수정 버튼 클릭"):
            admin_driver.get(f"{BASE_URL}/admin/products")
            W(admin_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="edit-"]')))
            screenshot(admin_driver, "상품 목록")
            safe_click(admin_driver, admin_driver.find_elements(By.CSS_SELECTOR, '[data-testid^="edit-"]')[0])

        with allure.step("2. 수정 폼에서 상품명 변경"):
            W(admin_driver).until(EC.url_matches(r".*/admin/products/\d+/edit"))
            screenshot(admin_driver, "수정 폼")
            new_name = f"수정상품_{UNIQUE()}"
            name_input = admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-name-input"]')
            name_input.clear()
            name_input.send_keys(new_name)
            screenshot(admin_driver, "이름 변경 후")

        with allure.step("3. 수정 완료 버튼 클릭"):
            safe_click(admin_driver, admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-submit-btn"]'))

        with allure.step("4. 검증: 목록 이동 + 수정 메시지 + 변경된 이름 확인"):
            W(admin_driver).until(EC.url_to_be(f"{BASE_URL}/admin/products"))
            flash = get_flash(admin_driver)
            screenshot(admin_driver, "수정 완료")
            assert "수정되었습니다" in flash, f"flash: {flash!r}"
            table = admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="admin-product-table"]')
            assert new_name in table.text

    @allure.story("상품 수정")
    @allure.title("TC-ADMIN-07 | 상품 활성/비활성 전환")
    def test_admin07_상품_활성_비활성_전환(self, admin_driver):
        with allure.step("1. 첫 번째 상품 수정 페이지 이동"):
            admin_driver.get(f"{BASE_URL}/admin/products")
            W(admin_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="edit-"]')))
            safe_click(admin_driver, admin_driver.find_elements(By.CSS_SELECTOR, '[data-testid^="edit-"]')[0])
            W(admin_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, 'input[name="is_active"]')))
            screenshot(admin_driver, "수정 폼 - 활성 상태 확인")

        with allure.step("2. 활성 체크박스 토글"):
            checkbox = admin_driver.find_element(By.CSS_SELECTOR, 'input[name="is_active"]')
            safe_click(admin_driver, checkbox)
            screenshot(admin_driver, "체크박스 토글 후")
            safe_click(admin_driver, admin_driver.find_element(By.CSS_SELECTOR, '[data-testid="product-submit-btn"]'))

        with allure.step("3. 검증: 수정 완료 메시지"):
            W(admin_driver).until(EC.url_to_be(f"{BASE_URL}/admin/products"))
            flash = get_flash(admin_driver)
            screenshot(admin_driver, "전환 완료")
            assert "수정되었습니다" in flash, f"flash: {flash!r}"

    @allure.story("상품 삭제")
    @allure.title("TC-ADMIN-08 | 상품 비활성화(삭제)")
    def test_admin08_상품_비활성화_삭제(self, admin_driver):
        with allure.step("2. 활성 상품 하나 비활성화"):
            admin_driver.get(f"{BASE_URL}/admin/products")
            W(admin_driver).until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, '[data-testid^="delete-"]:not([data-testid^="delete-form"])')
            ))
            active_rows = admin_driver.find_elements(
                By.XPATH, '//tr[.//span[contains(@class,"bg-success")]]'
            )
            assert active_rows, "비활성화할 활성 상품이 없습니다"
            active_row = active_rows[0]
            screenshot(admin_driver, "삭제 전")
            delete_btn = active_row.find_element(
                By.CSS_SELECTOR, '[data-testid^="delete-"]:not([data-testid^="delete-form"])'
            )
            delete_form = delete_btn.find_element(By.XPATH, "./ancestor::form")
            admin_driver.execute_script("window.confirm = function() { return true; }")
            safe_click(admin_driver, delete_btn)
            accept_alert_if_present(admin_driver)
            W(admin_driver).until(EC.url_to_be(f"{BASE_URL}/admin/products"))
            screenshot(admin_driver, "삭제 후")

        with allure.step("3. 검증: 비활성화 메시지 확인"):
            alert = W(admin_driver).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="alert-info"]'))
            )
            assert "비활성화" in alert.text, f"alert: {alert.text!r}"


@allure.feature("관리자")
class TestAdminOrders:

    @allure.story("주문 관리")
    @allure.title("TC-ADMIN-09 | 주문 목록 조회")
    def test_admin09_주문_목록_조회(self, admin_driver):
        with allure.step("1. /admin/orders 접속"):
            admin_driver.get(f"{BASE_URL}/admin/orders")
            W(admin_driver).until(lambda d: d.current_url == f"{BASE_URL}/admin/orders")
            screenshot(admin_driver, "주문 목록")

        with allure.step("2. 검증: 테이블 존재"):
            tables = admin_driver.find_elements(By.TAG_NAME, "table")
            assert len(tables) > 0, "주문 테이블이 존재해야 합니다"
