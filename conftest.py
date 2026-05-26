"""
pytest 공통 fixture + Allure 리포트 자동화
─────────────────────────────────────────
• VideoRecorder : 브라우저 화면을 GIF로 녹화 (Pillow)
• 자동 스크린샷  : 각 단계별 + 실패 시 강조
• 자동 비디오    : 테스트 종료 후 GIF 첨부
• 페이지 소스    : 실패 시 HTML 첨부
• 환경 정보      : allure-results/environment.properties 자동 생성
"""
from __future__ import annotations  # Python 3.9 에서 X | Y 타입 힌트 지원
import os
import threading
import time
import pathlib
import pytest
import allure
from io import BytesIO
from dotenv import load_dotenv
from PIL import Image
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

load_dotenv()

# ── 환경 변수 ──────────────────────────────────────────────
BASE_URL      = os.getenv("BASE_URL",       "http://localhost:5001")
TEST_EMAIL    = os.getenv("TEST_EMAIL",     "user@shop.com")
TEST_PASS     = os.getenv("TEST_PASSWORD",  "user1234")
TEST_USERNAME = os.getenv("TEST_USERNAME",  "user")
ADMIN_EMAIL   = os.getenv("ADMIN_EMAIL",    "admin@shop.com")
ADMIN_PASS    = os.getenv("ADMIN_PASSWORD", "admin1234")
HEADLESS      = os.getenv("HEADLESS", "false").lower() == "true"

# 반응형 뷰포트 (test_responsive.py 에서도 import)
VIEWPORTS = {
    "mobile":  (390,  844),
    "tablet":  (768, 1024),
    "desktop": (1280, 800),
}
SCROLL_TOLERANCE = {"mobile": 40, "tablet": 5, "desktop": 5}


# ══════════════════════════════════════════════════════════
# VideoRecorder : 브라우저 스크린샷을 GIF로 변환
# ══════════════════════════════════════════════════════════

class VideoRecorder:
    FPS       = 3        # 초당 프레임 수
    MAX_WIDTH = 960      # 가로 최대 픽셀 (파일 크기 절감)

    def __init__(self, driver: webdriver.Chrome):
        self.driver   = driver
        self.frames: list[Image.Image] = []
        self._running = False
        self._thread: threading.Thread | None = None

    def start(self):
        self._running = True
        self._thread  = threading.Thread(target=self._capture, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=3)

    def _capture(self):
        interval = 1.0 / self.FPS
        while self._running:
            try:
                png = self.driver.get_screenshot_as_png()
                img = Image.open(BytesIO(png)).convert("RGB")
                if img.width > self.MAX_WIDTH:
                    h = int(img.height * self.MAX_WIDTH / img.width)
                    img = img.resize((self.MAX_WIDTH, h), Image.LANCZOS)
                self.frames.append(img)
            except Exception:
                pass
            time.sleep(interval)

    def get_gif_bytes(self) -> bytes:
        if not self.frames:
            return b""
        buf = BytesIO()
        self.frames[0].save(
            buf, format="GIF", save_all=True,
            append_images=self.frames[1:],
            loop=0,
            duration=int(1000 / self.FPS),
            optimize=True,
        )
        return buf.getvalue()


# ══════════════════════════════════════════════════════════
# 드라이버 헬퍼
# ══════════════════════════════════════════════════════════

def make_driver(headless: bool = HEADLESS) -> webdriver.Chrome:
    opts = Options()
    if headless:
        opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--window-size=1280,800")
    return webdriver.Chrome(options=opts)


def _attach_recorder(driver: webdriver.Chrome) -> webdriver.Chrome:
    """드라이버에 VideoRecorder 를 붙이고 녹화 시작"""
    driver._recorder = VideoRecorder(driver)
    driver._recorder.start()
    return driver


def do_login(driver: webdriver.Chrome, email: str, password: str):
    driver.get(f"{BASE_URL}/auth/login")
    wait = WebDriverWait(driver, 10)
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="email-input"]')))
    driver.find_element(By.CSS_SELECTOR, '[data-testid="email-input"]').send_keys(email)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="password-input"]').send_keys(password)
    driver.find_element(By.CSS_SELECTOR, '[data-testid="login-submit"]').click()
    wait.until(EC.url_to_be(f"{BASE_URL}/"))


def safe_click(driver: webdriver.Chrome, element) -> None:
    """스크롤 후 클릭, 가로막힘 시 JS 클릭으로 재시도"""
    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
        element,
    )
    time.sleep(0.2)
    try:
        WebDriverWait(driver, 5).until(EC.element_to_be_clickable(element))
        element.click()
    except Exception:
        driver.execute_script("arguments[0].click();", element)


def accept_alert_if_present(driver: webdriver.Chrome, timeout: int = 3) -> bool:
    """confirm/alert 다이얼로그가 뜨면 수락"""
    try:
        WebDriverWait(driver, timeout).until(EC.alert_is_present())
        driver.switch_to.alert.accept()
        return True
    except Exception:
        return False


def get_flash(driver: webdriver.Chrome) -> str:
    """flash 메시지 텍스트 반환"""
    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, '[role="alert"]'))
        )
        alerts = driver.find_elements(By.CSS_SELECTOR, '[role="alert"]')
        return " ".join(a.text.strip() for a in alerts if a.text.strip())
    except Exception:
        return ""


# ══════════════════════════════════════════════════════════
# allure 중간 스크린샷 헬퍼 (테스트 파일에서 호출)
# ══════════════════════════════════════════════════════════

def screenshot(driver: webdriver.Chrome, label: str = ""):
    """현재 화면을 allure 리포트에 첨부 (with allure.step() 내부에서 사용)"""
    try:
        allure.attach(
            driver.get_screenshot_as_png(),
            name=f"📸 {label}" if label else "📸 스크린샷",
            attachment_type=allure.attachment_type.PNG,
        )
    except Exception:
        pass


# ══════════════════════════════════════════════════════════
# Fixtures
# ══════════════════════════════════════════════════════════

@pytest.fixture
def base_url():
    return BASE_URL


@pytest.fixture
def driver():
    """테스트마다 새 브라우저 + GIF 녹화"""
    d = _attach_recorder(make_driver())
    yield d
    d._recorder.stop()
    d.quit()


@pytest.fixture
def logged_in_driver():
    """일반 유저 로그인 완료 + GIF 녹화"""
    d = _attach_recorder(make_driver())
    do_login(d, TEST_EMAIL, TEST_PASS)
    yield d
    d._recorder.stop()
    d.quit()


@pytest.fixture
def admin_driver():
    """관리자 로그인 완료 + GIF 녹화"""
    d = _attach_recorder(make_driver())
    do_login(d, ADMIN_EMAIL, ADMIN_PASS)
    yield d
    d._recorder.stop()
    d.quit()


@pytest.fixture
def wait(driver):
    return WebDriverWait(driver, 10)


# ══════════════════════════════════════════════════════════
# Allure 자동 첨부 Hook
# ══════════════════════════════════════════════════════════

def _find_driver(item) -> webdriver.Chrome | None:
    for name in ("driver", "logged_in_driver", "admin_driver", "vp_driver", "mobile_vp_driver"):
        if name in item.funcargs:
            return item.funcargs[name]
    return None


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep     = outcome.get_result()

    if call.when != "call":
        return

    driver = _find_driver(item)
    if driver is None:
        return

    # ① 현재 URL
    try:
        allure.attach(
            driver.current_url,
            name="🔗 현재 URL",
            attachment_type=allure.attachment_type.TEXT,
        )
    except Exception:
        pass

    # ② 최종 스크린샷
    try:
        label = "📸 최종 스크린샷 [실패]" if rep.failed else "📸 최종 스크린샷 [성공]"
        allure.attach(
            driver.get_screenshot_as_png(),
            name=label,
            attachment_type=allure.attachment_type.PNG,
        )
    except Exception:
        pass

    # ③ 실패 시 페이지 소스
    if rep.failed:
        try:
            allure.attach(
                driver.page_source,
                name="📄 페이지 소스 (실패 시점)",
                attachment_type=allure.attachment_type.HTML,
            )
        except Exception:
            pass

    # ④ GIF 비디오
    recorder: VideoRecorder | None = getattr(driver, "_recorder", None)
    if recorder:
        recorder.stop()
        gif = recorder.get_gif_bytes()
        if gif:
            allure.attach(
                gif,
                name="🎬 테스트 녹화 (GIF)",
                attachment_type=allure.attachment_type.GIF,
            )


# ══════════════════════════════════════════════════════════
# Allure 환경 정보 자동 생성
# ══════════════════════════════════════════════════════════

def pytest_configure(config):
    allure_dir = config.getoption("--alluredir", default=None)
    if allure_dir:
        env_path = pathlib.Path(allure_dir) / "environment.properties"
        env_path.parent.mkdir(parents=True, exist_ok=True)
        env_path.write_text(
            f"BASE_URL={BASE_URL}\n"
            f"Browser=Chrome\n"
            f"Framework=Selenium+pytest\n"
            f"Recording=GIF(Pillow)\n",
            encoding="utf-8",
        )
