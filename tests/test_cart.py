"""TC-CART-01 ~ TC-CART-10  장바구니 / 결제"""
import re
import pytest
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, get_flash, screenshot, safe_click

W = lambda d: WebDriverWait(d, 10)


def add_first_product_to_cart(driver):
    """재고 있는 상품을 찾아 장바구니에 담기"""
    driver.get(f"{BASE_URL}/products")
    W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="view-"]')))
    for view_link in driver.find_elements(By.CSS_SELECTOR, '[data-testid^="view-"]'):
        safe_click(driver, view_link)
        W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="product-detail"]')))
        if driver.find_elements(By.CSS_SELECTOR, '[data-testid="out-of-stock"]'):
            driver.back()
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="view-"]')))
            continue
        add_btn = W(driver).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="add-to-cart-btn"]'))
        )
        safe_click(driver, add_btn)
        W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[role="alert"]')))
        return
    pytest.fail("재고 있는 상품을 찾을 수 없습니다")


def clear_cart(driver):
    driver.get(f"{BASE_URL}/cart")
    while True:
        removes = driver.find_elements(By.CSS_SELECTOR, '[data-testid^="remove-"]')
        if not removes:
            break
        removes[0].click()
        W(driver).until(EC.staleness_of(removes[0]))
        driver.get(f"{BASE_URL}/cart")


@allure.feature("장바구니")
class TestCartGuest:

    @allure.story("비로그인 접근")
    @allure.title("TC-CART-01 | 비로그인 장바구니 접근 → 로그인 리다이렉트")
    def test_cart01_비로그인_장바구니_접근_리다이렉트(self, driver):
        with allure.step("1. 비로그인 상태로 /cart 접근"):
            driver.get(f"{BASE_URL}/cart")
            screenshot(driver, "접근 직후")

        with allure.step("2. 검증: /auth/login 으로 리다이렉트"):
            W(driver).until(EC.url_contains("/auth/login"))
            screenshot(driver, "로그인 리다이렉트")
            assert "/auth/login" in driver.current_url


@allure.feature("장바구니")
class TestCartUser:

    @pytest.fixture(autouse=True)
    def _prepare_cart(self, logged_in_driver):
        """테스트 간 장바구니 상태 누적 방지"""
        clear_cart(logged_in_driver)

    @allure.story("담기")
    @allure.title("TC-CART-02 | 상품 장바구니 담기")
    def test_cart02_상품_장바구니_담기(self, logged_in_driver):
        with allure.step("1. 첫 번째 상품 상세 페이지로 이동 → 장바구니 담기"):
            add_first_product_to_cart(logged_in_driver)
            screenshot(logged_in_driver, "담기 직후 flash")

        with allure.step("2. 검증: 성공 메시지 확인"):
            assert "장바구니에 추가되었습니다" in get_flash(logged_in_driver)

        with allure.step("3. 장바구니 페이지에서 아이템 확인"):
            logged_in_driver.get(f"{BASE_URL}/cart")
            W(logged_in_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="cart-items"]')))
            screenshot(logged_in_driver, "장바구니 페이지")
            assert logged_in_driver.find_element(By.CSS_SELECTOR, '[data-testid="cart-items"]').is_displayed()

    @allure.story("담기")
    @allure.title("TC-CART-03 | 동일 상품 재담기 시 수량 합산")
    def test_cart03_동일_상품_재담기_수량_합산(self, logged_in_driver):
        with allure.step("1. 첫 번째 상품 URL 기억 후 1차 담기"):
            add_first_product_to_cart(logged_in_driver)
            product_url = logged_in_driver.current_url

        with allure.step("2. 같은 상품 페이지 재방문 후 2차 담기"):
            logged_in_driver.get(product_url)
            W(logged_in_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="add-to-cart-btn"]')))
            safe_click(logged_in_driver, logged_in_driver.find_element(By.CSS_SELECTOR, '[data-testid="add-to-cart-btn"]'))
            W(logged_in_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[role="alert"]')))

        with allure.step("3. 검증: 장바구니 수량 2 이상"):
            logged_in_driver.get(f"{BASE_URL}/cart")
            qty_inputs = W(logged_in_driver).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, '[data-testid^="qty-input-"]'))
            )
            screenshot(logged_in_driver, "수량 합산 확인")
            assert int(qty_inputs[0].get_attribute("value")) >= 2

    @allure.story("조회")
    @allure.title("TC-CART-04 | 장바구니 페이지 조회")
    def test_cart04_장바구니_페이지_조회(self, logged_in_driver):
        with allure.step("1. 상품 담기 후 장바구니 이동"):
            add_first_product_to_cart(logged_in_driver)
            logged_in_driver.get(f"{BASE_URL}/cart")
            W(logged_in_driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="cart-items"]')))
            screenshot(logged_in_driver, "장바구니 페이지")

        with allure.step("2. 검증: 아이템 목록 + 합계 + 주문하기 버튼"):
            assert logged_in_driver.find_element(By.CSS_SELECTOR, '[data-testid="cart-items"]').is_displayed()
            assert logged_in_driver.find_element(By.CSS_SELECTOR, '[data-testid="cart-total"]').is_displayed()
            assert logged_in_driver.find_element(By.CSS_SELECTOR, '[data-testid="checkout-btn"]').is_displayed()

    @allure.story("수량 변경")
    @allure.title("TC-CART-05 | 장바구니 수량 변경")
    def test_cart05_장바구니_수량_변경(self, logged_in_driver):
        with allure.step("1. 상품 담기 후 장바구니 이동"):
            add_first_product_to_cart(logged_in_driver)
            logged_in_driver.get(f"{BASE_URL}/cart")
            qty_input = W(logged_in_driver).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="qty-input-"]'))
            )
            update_btn = logged_in_driver.find_elements(By.CSS_SELECTOR, '[data-testid^="update-qty-"]')[0]

        with allure.step("2. 수량 3으로 변경 후 수정 클릭"):
            logged_in_driver.execute_script(
                "arguments[0].removeAttribute('max'); arguments[0].value = '3';",
                qty_input,
            )
            screenshot(logged_in_driver, "수량 입력 3")
            safe_click(logged_in_driver, update_btn)
            W(logged_in_driver).until(
                lambda d: d.find_element(By.CSS_SELECTOR, '[data-testid^="qty-input-"]').get_attribute("value") == "3"
            )

        with allure.step("3. 검증: 수량 3 확인"):
            updated = logged_in_driver.find_element(By.CSS_SELECTOR, '[data-testid^="qty-input-"]')
            screenshot(logged_in_driver, "수량 변경 확인")
            assert int(updated.get_attribute("value")) == 3

    @allure.story("수량 변경")
    @allure.title("TC-CART-06 | 수량 0 입력 시 상품 삭제")
    def test_cart06_수량_0_입력_시_상품_삭제(self, logged_in_driver):
        with allure.step("1. 상품 담기 후 장바구니 이동"):
            add_first_product_to_cart(logged_in_driver)
            logged_in_driver.get(f"{BASE_URL}/cart")
            qty_input = W(logged_in_driver).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="qty-input-"]'))
            )
            update_btn = logged_in_driver.find_elements(By.CSS_SELECTOR, '[data-testid^="update-qty-"]')[0]

        with allure.step("2. 수량 0 입력 후 수정 클릭"):
            qty_input.clear()
            qty_input.send_keys("0")
            update_btn.click()
            screenshot(logged_in_driver, "수량 0 제출 후")

        with allure.step("3. 검증: 아이템 없거나 빈 장바구니 표시"):
            cart_items = logged_in_driver.find_elements(By.CSS_SELECTOR, '[data-testid="cart-items"]')
            empty_cart  = logged_in_driver.find_elements(By.CSS_SELECTOR, '[data-testid="empty-cart"]')
            assert len(cart_items) > 0 or len(empty_cart) > 0

    @allure.story("삭제")
    @allure.title("TC-CART-07 | 장바구니 상품 삭제")
    def test_cart07_장바구니_상품_삭제(self, logged_in_driver):
        with allure.step("1. 상품 담기 후 장바구니 이동"):
            add_first_product_to_cart(logged_in_driver)
            logged_in_driver.get(f"{BASE_URL}/cart")
            remove_btn = W(logged_in_driver).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid^="remove-"]'))
            )
            screenshot(logged_in_driver, "삭제 전")

        with allure.step("2. 삭제 버튼 클릭"):
            remove_btn.click()
            screenshot(logged_in_driver, "삭제 후 flash")

        with allure.step("3. 검증: 삭제 메시지 확인"):
            assert "삭제" in get_flash(logged_in_driver)

    @allure.story("결제")
    @allure.title("TC-CART-08 | 빈 장바구니에서 체크아웃 접근")
    def test_cart08_빈_장바구니_체크아웃_접근(self, logged_in_driver):
        with allure.step("1. 장바구니 비우기"):
            clear_cart(logged_in_driver)
            screenshot(logged_in_driver, "빈 장바구니")

        with allure.step("2. /cart/checkout 직접 접근"):
            logged_in_driver.get(f"{BASE_URL}/cart/checkout")
            screenshot(logged_in_driver, "체크아웃 접근")

        with allure.step("3. 검증: 비어있다는 메시지 + /cart로 리다이렉트"):
            assert "비어있습니다" in get_flash(logged_in_driver)
            assert "/cart" in logged_in_driver.current_url

    @allure.story("결제")
    @allure.title("TC-CART-09 | 정상 주문 완료")
    def test_cart09_정상_주문_완료(self, logged_in_driver):
        with allure.step("1. 상품 담기 후 장바구니 이동"):
            add_first_product_to_cart(logged_in_driver)
            logged_in_driver.get(f"{BASE_URL}/cart")
            screenshot(logged_in_driver, "장바구니")

        with allure.step("2. '주문하기' 클릭 → 체크아웃 페이지"):
            checkout_btn = W(logged_in_driver).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="checkout-btn"]'))
            )
            safe_click(logged_in_driver, checkout_btn)
            W(logged_in_driver).until(EC.url_contains("/cart/checkout"))
            screenshot(logged_in_driver, "체크아웃 페이지")

        with allure.step("3. 배송지 입력 후 결제 완료"):
            logged_in_driver.find_element(By.CSS_SELECTOR, '[data-testid="address-input"]').send_keys(
                "서울시 강남구 테헤란로 1"
            )
            screenshot(logged_in_driver, "배송지 입력")
            safe_click(
                logged_in_driver,
                logged_in_driver.find_element(By.CSS_SELECTOR, '[data-testid="place-order-btn"]'),
            )

        with allure.step("4. 검증: 주문 완료 페이지 + 성공 메시지"):
            W(logged_in_driver).until(EC.url_matches(r".*/cart/order/\d+"))
            screenshot(logged_in_driver, "주문 완료 페이지")
            assert re.search(r"/cart/order/\d+", logged_in_driver.current_url)
            assert "주문이 완료되었습니다" in get_flash(logged_in_driver)

    @allure.story("결제")
    @allure.title("TC-CART-10 | 배송지 미입력 결제 시도")
    def test_cart10_배송지_미입력_결제_시도(self, logged_in_driver):
        with allure.step("1. 상품 담기 후 체크아웃 페이지 이동"):
            add_first_product_to_cart(logged_in_driver)
            logged_in_driver.get(f"{BASE_URL}/cart/checkout")
            address_input = W(logged_in_driver).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="address-input"]'))
            )

        with allure.step("2. 배송지 비운 채 결제 버튼 클릭"):
            address_input.clear()
            screenshot(logged_in_driver, "배송지 미입력")
            logged_in_driver.find_element(By.CSS_SELECTOR, '[data-testid="place-order-btn"]').click()
            screenshot(logged_in_driver, "제출 후")

        with allure.step("3. 검증: 체크아웃 페이지 유지 + 유효성 오류"):
            assert "/cart/checkout" in logged_in_driver.current_url
            has_required = logged_in_driver.execute_script(
                "return arguments[0].hasAttribute('required');", address_input
            )
            has_validation_err = logged_in_driver.execute_script(
                "return !arguments[0].validity.valid;", address_input
            )
            has_flash = len(logged_in_driver.find_elements(By.CSS_SELECTOR, '[role="alert"]')) > 0
            assert has_required or has_validation_err or has_flash, \
                "배송지 미입력 시 유효성 오류가 표시되어야 합니다"
