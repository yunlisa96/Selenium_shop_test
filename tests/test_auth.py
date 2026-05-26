"""TC-AUTH-01 ~ TC-AUTH-12  인증 (회원가입 / 로그인 / 로그아웃)"""
import time
import pytest
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from conftest import BASE_URL, TEST_EMAIL, TEST_PASS, TEST_USERNAME, get_flash, screenshot

W      = lambda d: WebDriverWait(d, 10)
UNIQUE = lambda: str(int(time.time()))[-6:]


@allure.feature("인증")
class TestRegister:

    @allure.story("회원가입")
    @allure.title("TC-AUTH-01 | 정상 회원가입")
    def test_auth01_정상_회원가입(self, driver):
        uid = UNIQUE()
        with allure.step("1. 회원가입 페이지 이동"):
            driver.get(f"{BASE_URL}/auth/register")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="username-input"]')))
            screenshot(driver, "회원가입 페이지")

        with allure.step("2. 폼 입력 (아이디 / 이메일 / 비밀번호)"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="username-input"]').send_keys(f"user{uid}")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys(f"user{uid}@example.com")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys("password123")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password2-input"]').send_keys("password123")
            screenshot(driver, "폼 입력 완료")

        with allure.step("3. 가입 버튼 클릭"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="register-submit"]').click()

        with allure.step("4. 검증: 로그인 페이지로 이동 + 성공 메시지 확인"):
            W(driver).until(EC.url_contains("/auth/login"))
            flash = get_flash(driver)
            screenshot(driver, "가입 완료 후")
            assert "회원가입이 완료되었습니다" in flash, f"flash: {flash!r}"

    @allure.story("회원가입")
    @allure.title("TC-AUTH-02 | 아이디 2자 미만 → 가입 불가")
    def test_auth02_아이디_2자_미만(self, driver):
        with allure.step("1. 회원가입 페이지 이동"):
            driver.get(f"{BASE_URL}/auth/register")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="username-input"]')))

        with allure.step("2. 아이디 1자 입력 후 제출"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="username-input"]').send_keys("a")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys(f"short{UNIQUE()}@example.com")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys("password123")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password2-input"]').send_keys("password123")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="register-submit"]').click()
            screenshot(driver, "제출 후 에러 화면")

        with allure.step("3. 검증: 회원가입 페이지 유지 + 에러 메시지"):
            assert "/auth/register" in driver.current_url
            assert "2자 이상" in get_flash(driver)

    @allure.story("회원가입")
    @allure.title("TC-AUTH-03 | 이메일 형식 오류 → 가입 불가")
    def test_auth03_이메일_형식_오류(self, driver):
        with allure.step("1. 회원가입 페이지 이동"):
            driver.get(f"{BASE_URL}/auth/register")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="username-input"]')))

        with allure.step("2. 잘못된 이메일 형식 입력 후 제출"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="username-input"]').send_keys(f"user{UNIQUE()}")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys("notanemail")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys("password123")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password2-input"]').send_keys("password123")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="register-submit"]').click()
            screenshot(driver, "이메일 오류 화면")

        with allure.step("3. 검증: 회원가입 페이지 유지"):
            assert "/auth/register" in driver.current_url

    @allure.story("회원가입")
    @allure.title("TC-AUTH-04 | 비밀번호 6자 미만 → 가입 불가")
    def test_auth04_비밀번호_6자_미만(self, driver):
        with allure.step("1. 회원가입 페이지 이동"):
            driver.get(f"{BASE_URL}/auth/register")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="username-input"]')))

        with allure.step("2. 짧은 비밀번호(3자) 입력 후 제출"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="username-input"]').send_keys(f"user{UNIQUE()}")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys(f"pw{UNIQUE()}@example.com")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys("abc")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password2-input"]').send_keys("abc")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="register-submit"]').click()
            screenshot(driver, "비밀번호 오류 화면")

        with allure.step("3. 검증: 6자 이상 에러 메시지"):
            assert "/auth/register" in driver.current_url
            assert "6자 이상" in get_flash(driver)

    @allure.story("회원가입")
    @allure.title("TC-AUTH-05 | 비밀번호 불일치 → 가입 불가")
    def test_auth05_비밀번호_불일치(self, driver):
        with allure.step("1. 회원가입 페이지 이동"):
            driver.get(f"{BASE_URL}/auth/register")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="username-input"]')))

        with allure.step("2. 비밀번호 불일치 입력 후 제출"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="username-input"]').send_keys(f"user{UNIQUE()}")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys(f"mm{UNIQUE()}@example.com")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys("password123")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password2-input"]').send_keys("different456")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="register-submit"]').click()
            screenshot(driver, "비밀번호 불일치 에러 화면")

        with allure.step("3. 검증: 비밀번호 불일치 에러"):
            assert "/auth/register" in driver.current_url
            assert "비밀번호가 일치하지 않습니다" in get_flash(driver)

    @allure.story("회원가입")
    @allure.title("TC-AUTH-06 | 중복 이메일 → 가입 불가")
    def test_auth06_중복_이메일(self, driver):
        with allure.step("1. 회원가입 페이지 이동"):
            driver.get(f"{BASE_URL}/auth/register")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="username-input"]')))

        with allure.step(f"2. 이미 존재하는 이메일({TEST_EMAIL}) 입력 후 제출"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="username-input"]').send_keys(f"newuser{UNIQUE()}")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys(TEST_EMAIL)
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys("password123")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password2-input"]').send_keys("password123")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="register-submit"]').click()
            screenshot(driver, "중복 이메일 에러")

        with allure.step("3. 검증: 중복 이메일 에러 메시지"):
            assert "/auth/register" in driver.current_url
            assert "이미 사용 중인 이메일" in get_flash(driver)

    @allure.story("회원가입")
    @allure.title("TC-AUTH-07 | 중복 아이디 → 가입 불가")
    def test_auth07_중복_아이디(self, driver):
        with allure.step("1. 회원가입 페이지 이동"):
            driver.get(f"{BASE_URL}/auth/register")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="username-input"]')))

        with allure.step(f"2. 이미 존재하는 아이디({TEST_USERNAME}) 입력 후 제출"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="username-input"]').send_keys(TEST_USERNAME)
            driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys(f"new{UNIQUE()}@example.com")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys("password123")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password2-input"]').send_keys("password123")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="register-submit"]').click()
            screenshot(driver, "중복 아이디 에러")

        with allure.step("3. 검증: 중복 아이디 에러 메시지"):
            assert "/auth/register" in driver.current_url
            assert "이미 사용 중인 아이디" in get_flash(driver)

    @allure.story("회원가입")
    @allure.title("TC-AUTH-08 | 로그인 상태에서 회원가입 접근 → 홈 리다이렉트")
    def test_auth08_로그인_상태_register_접속(self, logged_in_driver):
        with allure.step("1. 로그인된 상태에서 /auth/register 직접 접근"):
            logged_in_driver.get(f"{BASE_URL}/auth/register")
            screenshot(logged_in_driver, "리다이렉트 전")

        with allure.step("2. 검증: 홈(/)으로 리다이렉트"):
            W(logged_in_driver).until(EC.url_to_be(f"{BASE_URL}/"))
            screenshot(logged_in_driver, "홈 리다이렉트 완료")
            assert logged_in_driver.current_url == f"{BASE_URL}/"


@allure.feature("인증")
class TestLogin:

    @allure.story("로그인")
    @allure.title("TC-AUTH-09 | 정상 로그인")
    def test_auth09_정상_로그인(self, driver):
        with allure.step("1. 로그인 페이지 이동"):
            driver.get(f"{BASE_URL}/auth/login")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="email-input"]')))
            screenshot(driver, "로그인 페이지")

        with allure.step(f"2. 이메일({TEST_EMAIL}) + 비밀번호 입력"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys(TEST_EMAIL)
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys(TEST_PASS)
            screenshot(driver, "입력 완료")

        with allure.step("3. 로그인 버튼 클릭"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="login-submit"]').click()

        with allure.step("4. 검증: 홈으로 이동 + 환영 메시지"):
            W(driver).until(EC.url_to_be(f"{BASE_URL}/"))
            flash = get_flash(driver)
            screenshot(driver, "로그인 성공")
            assert "환영합니다" in flash, f"flash: {flash!r}"

    @allure.story("로그인")
    @allure.title("TC-AUTH-10 | 잘못된 비밀번호 → 로그인 실패")
    def test_auth10_잘못된_비밀번호(self, driver):
        with allure.step("1. 로그인 페이지 이동"):
            driver.get(f"{BASE_URL}/auth/login")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="email-input"]')))

        with allure.step("2. 올바른 이메일 + 잘못된 비밀번호 입력 후 제출"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys(TEST_EMAIL)
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys("wrongpassword!")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="login-submit"]').click()
            screenshot(driver, "로그인 실패 화면")

        with allure.step("3. 검증: 로그인 페이지 유지 + 오류 메시지"):
            assert "/auth/login" in driver.current_url
            assert "이메일 또는 비밀번호가 올바르지 않습니다" in get_flash(driver)

    @allure.story("로그인")
    @allure.title("TC-AUTH-11 | 존재하지 않는 이메일 → 로그인 실패")
    def test_auth11_존재하지_않는_이메일(self, driver):
        with allure.step("1. 로그인 페이지 이동"):
            driver.get(f"{BASE_URL}/auth/login")
            W(driver).until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="email-input"]')))

        with allure.step("2. 존재하지 않는 이메일 입력 후 제출"):
            driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys("noexist@example.com")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys("anypassword")
            driver.find_element(By.CSS_SELECTOR, '[data-testid="login-submit"]').click()
            screenshot(driver, "존재하지 않는 계정 에러")

        with allure.step("3. 검증: 오류 메시지"):
            assert "/auth/login" in driver.current_url
            assert "이메일 또는 비밀번호가 올바르지 않습니다" in get_flash(driver)

    @allure.story("로그아웃")
    @allure.title("TC-AUTH-12 | 로그아웃 → 장바구니 접근 시 로그인 리다이렉트")
    def test_auth12_로그아웃(self, logged_in_driver):
        with allure.step("1. 로그아웃 버튼 클릭"):
            logged_in_driver.find_element(By.CSS_SELECTOR, '[data-testid="logout-btn"]').click()
            W(logged_in_driver).until(EC.url_to_be(f"{BASE_URL}/"))
            flash = get_flash(logged_in_driver)
            screenshot(logged_in_driver, "로그아웃 완료")
            assert "로그아웃" in flash, f"flash: {flash!r}"

        with allure.step("2. 로그아웃 후 /cart 접근 → 로그인 리다이렉트 확인"):
            logged_in_driver.get(f"{BASE_URL}/cart")
            W(logged_in_driver).until(EC.url_contains("/auth/login"))
            screenshot(logged_in_driver, "로그인 리다이렉트")
            assert "/auth/login" in logged_in_driver.current_url
