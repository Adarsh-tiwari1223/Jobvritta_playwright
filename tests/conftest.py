import allure
import pytest
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright
from core.config.settings import (
    BASE_URL,
    BASE_URL_NEW,
    HEADLESS,
    DEFAULT_TIMEOUT,
    USERS,
    EMPLOYEES,
    SECRET_PASSWORD,
)
from utils.logger_setup import setup_logger

SCREENSHOTS_DIR = Path("reports") / "screenshots"
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)


def pytest_addoption(parser):
    parser.addoption("--headless", action="store_true", default=False, help="Run browser in headless mode")


@pytest.fixture(scope="session")
def config():
    return {
        "settings": {
            "base_url": BASE_URL,
            "base_url_new": BASE_URL_NEW,
            "browser": {
                "name": "chromium",
                "headless": HEADLESS,
                "viewport": None,
                "args": ["--start-maximized"],
                "timeout": {"default": DEFAULT_TIMEOUT, "navigation": DEFAULT_TIMEOUT},
                "context": {"ignore_https_errors": True, "accept_downloads": True},
                "slow_mo": 0,
            },
        },
        "credentials": {
            "users": USERS,
            "employees": EMPLOYEES,
            "secret": {"password": SECRET_PASSWORD},
        },
    }


@pytest.fixture(scope="session")
def settings(config):
    return config["settings"]


@pytest.fixture(scope="session")
def credentials(config):
    return config["credentials"]


@pytest.fixture(scope="session")
def logger():
    return setup_logger()


@pytest.fixture
def browser_context(settings, request):
    base_url = settings["base_url"]
    browser_cfg = settings["browser"]
    headless = request.config.getoption("--headless") or browser_cfg["headless"]

    with sync_playwright() as p:
        launch_args = list(browser_cfg.get("args", ["--start-maximized"]))
        if "--window-size=1920,1080" not in launch_args:
            launch_args.append("--window-size=1920,1080")
        browser = p.chromium.launch(
            headless=headless,
            args=launch_args,
        )
        context = browser.new_context(
            viewport=browser_cfg["viewport"],
            base_url=base_url
        )
        context.set_default_timeout(60000)
        yield context
        context.close()
        browser.close()


@pytest.fixture
def page(browser_context, request):
    page = browser_context.new_page()
    request.node._playwright_page = page  # store ref for hook to access
    yield page
    page.close()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)

    if rep.when == "call" and rep.failed:
        page = getattr(item, "_playwright_page", None)
        if page is None:
            # try getting from fixture
            page = item.funcargs.get("page", None)

        if page:
            try:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                path = SCREENSHOTS_DIR / f"FAILED_{item.name}_{timestamp}.png"
                page.screenshot(path=str(path), full_page=True)
                allure.attach.file(
                    str(path),
                    name=f"screenshot_{item.name}",
                    attachment_type=allure.attachment_type.PNG
                )
            except Exception as e:
                allure.attach(
                    f"Screenshot failed: {e}",
                    name="screenshot_error",
                    attachment_type=allure.attachment_type.TEXT
                )

        # Attach log file
        log_path = Path("reports") / "test.log"
        if log_path.exists():
            allure.attach.file(
                str(log_path),
                name="test.log",
                attachment_type=allure.attachment_type.TEXT
            )

        # Attach traceback
        if hasattr(rep, "longreprtext") and rep.longreprtext:
            allure.attach(
                rep.longreprtext,
                name="traceback",
                attachment_type=allure.attachment_type.TEXT
            )

        # Attach page HTML
        if page:
            try:
                allure.attach(
                    page.content(),
                    name="page_source",
                    attachment_type=allure.attachment_type.HTML
                )
            except Exception:
                pass
