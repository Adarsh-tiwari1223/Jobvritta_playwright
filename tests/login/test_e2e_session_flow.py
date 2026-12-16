import time
import pytest
import allure
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = "https://stage.jobvritta.com/login"
BLOCKED_MESSAGE = "You are already logged in from another device/window/browser"

USER = "namrata.pandey@tekinspirations.com"
PWD = "TA!3216"
VIDEO_DIR = Path("reports/videos")
VIDEO_DIR.mkdir(parents=True, exist_ok=True)
PROFILE_PATH = Path("reports/temp_test_profile")


def admin_make_logout(p, admin_cred, secret_pwd, emp_query="namrata"):
    """Helper to click Make Logout in Admin portal to release employee session."""
    b = p.chromium.launch(headless=True)
    pg = b.new_page()
    pg.on("dialog", lambda d: d.accept())

    pg.goto(URL)
    pg.wait_for_load_state("networkidle")
    pg.locator("input[name='login_Name']").fill(admin_cred["username"])
    pg.locator("input[name='login_Password']").fill(admin_cred["password"])
    pg.locator("button:has-text('LOGIN')").click()
    pg.wait_for_timeout(2000)

    sec = pg.locator("input[placeholder*='Secret'], input[name*='secret']")
    if sec.is_visible():
        sec.fill(secret_pwd)
        pg.locator("button:has-text('SAVE')").click()
        pg.wait_for_timeout(3000)

    pg.goto("https://stage.jobvritta.com/users")
    pg.wait_for_load_state("networkidle")
    pg.locator("input[placeholder*='Search'], input[type='search']").fill(emp_query)
    pg.wait_for_timeout(2000)

    btn = pg.locator("p:has-text('Make Logout')")
    if btn.count() > 0:
        btn.first.click()
        pg.wait_for_timeout(2000)
    b.close()


@allure.feature("Session Concurrency E2E")
@allure.story("Complete E2E Session Concurrency Lifecycle")
def test_e2e_all_session_rules(credentials):
    admin_cred = credentials["users"]["admin"]
    secret_pwd = credentials["secret"]["password"]

    with sync_playwright() as p:
        # Step 0: Initial unlock so employee has fresh state
        print("\n--- Setup: Ensuring employee is unlocked before test ---")
        admin_make_logout(p, admin_cred, secret_pwd, "namrata")
        time.sleep(2)

        # -------------------------------------------------------------
        # 1. MULTI-TAB IN SAME BROWSER
        # -------------------------------------------------------------
        print("\n--- 1. Testing Same Browser Multi-Tab ---")
        emp_browser = p.chromium.launch(headless=False)
        emp_context = emp_browser.new_context(
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1280, "height": 720}
        )

        tab1 = emp_context.new_page()
        tab1.goto(URL)
        tab1.wait_for_load_state("networkidle")
        tab1.locator("input[name='login_Name']").fill(USER)
        tab1.locator("input[name='login_Password']").fill(PWD)
        tab1.locator("button:has-text('LOGIN')").click()
        tab1.wait_for_load_state("networkidle")
        time.sleep(3)
        assert not tab1.get_by_text(BLOCKED_MESSAGE).is_visible(), "Employee login was blocked!"

        # Tab 2 open karo usi browser context me
        tab2 = emp_context.new_page()
        tab2.goto("https://stage.jobvritta.com/")
        tab2.wait_for_load_state("networkidle")
        time.sleep(2)
        assert not tab2.get_by_text(BLOCKED_MESSAGE).is_visible(), "Tab 2 got blocked!"
        print("PASS: Same browser multi-tab is working!")

        # -------------------------------------------------------------
        # 2. ADMIN 'MAKE LOGOUT' -> AUTO-LOGOUT ON ALL EMPLOYEE TABS
        # -------------------------------------------------------------
        print("\n--- 2. Testing Admin Make Logout Auto-Logout ---")
        admin_make_logout(p, admin_cred, secret_pwd, "namrata")
        time.sleep(2)

        # Verify employee tabs auto-logged out
        tab1.reload()
        tab2.reload()
        time.sleep(2)
        assert "/login" in tab1.url or tab1.locator("button:has-text('LOGIN')").is_visible(), "Tab 1 auto-logout nahi hua!"
        assert "/login" in tab2.url or tab2.locator("button:has-text('LOGIN')").is_visible(), "Tab 2 auto-logout nahi hua!"
        print("PASS: Admin Make Logout immediately logged out all tabs!")

        emp_context.close()
        emp_browser.close()

        # -------------------------------------------------------------
        # 3. SAME BROWSER CLOSE & REOPEN -> RELOGIN SUCCESS
        # -------------------------------------------------------------
        print("\n--- 3. Testing Same Browser Close & Reopen ---")
        # Step 3A: Open same browser & login
        ctx1 = p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_PATH),
            headless=False,
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1280, "height": 720}
        )
        pg1 = ctx1.pages[0] if ctx1.pages else ctx1.new_page()
        pg1.goto(URL)
        pg1.locator("input[name='login_Name']").fill(USER)
        pg1.locator("input[name='login_Password']").fill(PWD)
        pg1.locator("button:has-text('LOGIN')").click()
        pg1.wait_for_load_state("networkidle")
        time.sleep(3)

        # Step 3B: Close browser
        ctx1.close()

        # Step 3C: Reopen same browser
        ctx2 = p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_PATH),
            headless=False,
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1280, "height": 720}
        )
        pg2 = ctx2.pages[0] if ctx2.pages else ctx2.new_page()
        pg2.goto(URL)
        if "/login" in pg2.url:
            pg2.locator("input[name='login_Name']").fill(USER)
            pg2.locator("input[name='login_Password']").fill(PWD)
            pg2.locator("button:has-text('LOGIN')").click()
            pg2.wait_for_load_state("networkidle")
            time.sleep(3)

        assert not pg2.get_by_text(BLOCKED_MESSAGE).is_visible(), "Same browser re-login blocked!"
        print("PASS: Same browser close and reopen succeeded!")
        ctx2.close()

        # -------------------------------------------------------------
        # 4. DIFFERENT BROWSER / DEVICE LOGIN BLOCKED
        # -------------------------------------------------------------
        print("\n--- 4. Testing Different Browser / Device Blocked ---")
        # Browser 1: Active session
        b1 = p.chromium.launch(headless=False)
        p1 = b1.new_page()
        p1.goto(URL)
        p1.locator("input[name='login_Name']").fill(USER)
        p1.locator("input[name='login_Password']").fill(PWD)
        p1.locator("button:has-text('LOGIN')").click()
        p1.wait_for_load_state("networkidle")
        time.sleep(3)

        # Browser 2: Second browser attempting login (with video recording)
        b2 = p.chromium.launch(headless=False)
        ctx_b2 = b2.new_context(
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1280, "height": 720}
        )
        p2 = ctx_b2.new_page()
        p2.goto(URL)
        p2.locator("input[name='login_Name']").fill(USER)
        p2.locator("input[name='login_Password']").fill(PWD)
        p2.locator("button:has-text('LOGIN')").click()
        time.sleep(3)

        assert p2.get_by_text(BLOCKED_MESSAGE).is_visible(), "Expected block message not visible!"
        print("PASS: Second browser login blocked with 'Already logged in' error!")

        ctx_b2.close()
        b2.close()
        b1.close()

        print("\n=== ALL 4 E2E SCENARIOS COMPLETED & VERIFIED SUCCESSFULLY ===")
