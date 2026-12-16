import os
import time
import pytest
import allure
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = "https://stage.jobvritta.com/login"
BLOCKED_MESSAGE = "You are already logged in from another device/window/browser"

VIDEO_DIR = Path("reports/videos")
VIDEO_DIR.mkdir(parents=True, exist_ok=True)
PROFILE_PATH = Path("reports/temp_test_profile")


def get_employee_creds(credentials):
    user = os.getenv("EMPLOYEE_USERNAME")
    pwd = os.getenv("EMPLOYEE_PASSWORD")
    if user and pwd:
        return user, pwd
    emp = credentials.get("employees", {}).get("anil") or next(iter(credentials.get("employees", {}).values()))
    return emp["username"], emp["password"]


# ==============================================================================
# 1. SAME BROWSER MULTI-TAB ALLOWED
# ==============================================================================
@allure.feature("Concurrency & Session")
@allure.story("1. test_same_browser_multi_tab - Multi-tab allow hona")
def test_same_browser_multi_tab(credentials):
    """Same browser me kitne bhi tabs open karein, session active rehna chahiye."""
    user, pwd = get_employee_creds(credentials)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1280, "height": 720}
        )

        tab1 = context.new_page()
        tab1.goto(URL)
        tab1.wait_for_load_state("networkidle")
        tab1.locator("input[name='login_Name']").fill(user)
        tab1.locator("input[name='login_Password']").fill(pwd)
        tab1.locator("button:has-text('LOGIN')").click()
        tab1.wait_for_load_state("networkidle")
        time.sleep(2)

        # Tab 2 open karo usi browser context me
        tab2 = context.new_page()
        tab2.goto("https://stage.jobvritta.com/")
        tab2.wait_for_load_state("networkidle")
        time.sleep(2)

        assert not tab2.get_by_text(BLOCKED_MESSAGE).is_visible(), "Tab 2 got blocked!"
        assert "/login" not in tab2.url, "Tab 2 dropped to login!"
        context.close()
        browser.close()


# ==============================================================================
# 2. MULTI-TAB DUPLICATION - KEEP LOGIN ON EVERY DUPLICATED TAB
# ==============================================================================
@allure.feature("Concurrency & Session")
@allure.story("2. test_duplicate_tab_keeps_login_all_tabs - Duplicate tab maintains login")
def test_duplicate_tab_keeps_login_all_tabs(credentials):
    """Employee tab duplicate kare to har tab par session active rehna chahiye."""
    user, pwd = get_employee_creds(credentials)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()

        # Tab 1: Primary Login
        tab1 = context.new_page()
        tab1.goto(URL)
        tab1.wait_for_load_state("networkidle")
        tab1.locator("input[name='login_Name']").fill(user)
        tab1.locator("input[name='login_Password']").fill(pwd)
        tab1.locator("button:has-text('LOGIN')").click()
        tab1.wait_for_load_state("networkidle")
        time.sleep(2)

        assert "/login" not in tab1.url, "Tab 1 login failed!"

        # Tab 2: Duplicate Tab via window.open
        with tab1.expect_page() as new_page_info:
            tab1.evaluate("window.open(window.location.href, '_blank')")
        tab2 = new_page_info.value
        tab2.wait_for_load_state("networkidle")
        time.sleep(2)

        # Tab 3: Duplicate Tab via direct URL in same context
        tab3 = context.new_page()
        tab3.goto(tab1.url)
        tab3.wait_for_load_state("networkidle")
        time.sleep(2)

        # Check every duplicated tab
        for idx, tab in enumerate([tab1, tab2, tab3], 1):
            assert not tab.get_by_text(BLOCKED_MESSAGE).is_visible(), f"Tab {idx} showed concurrency block error!"
            assert "/login" not in tab.url, f"Tab {idx} dropped session to /login!"

        # Interleaved action: Tab 2 reloads, Tab 1 reloads
        tab2.reload()
        tab2.wait_for_load_state("networkidle")
        assert "/login" not in tab2.url, "Tab 2 lost session after reload!"

        tab1.reload()
        tab1.wait_for_load_state("networkidle")
        assert "/login" not in tab1.url, "Tab 1 lost session after reload!"

        context.close()
        browser.close()


# ==============================================================================
# 3. ADMIN FORCE LOGOUT -> AUTO-LOGOUT ON ALL TABS
# ==============================================================================
@allure.feature("Concurrency & Session")
@allure.story("3. test_admin_force_logout_all_tabs - Admin Make Logout se employee tabs auto-logout")
def test_admin_force_logout_all_tabs(credentials):
    """Admin jab 'Make Logout' click kare, to employee ke sabhi open tabs auto-logout ho kar /login par chale jane chahiye."""
    admin_cred = credentials["users"]["admin"]
    secret_pwd = credentials["secret"]["password"]
    user, pwd = get_employee_creds(credentials)

    with sync_playwright() as p:
        # STEP 1: Employee login karta hai aur 2 tabs open rakhta hai
        emp_browser = p.chromium.launch(headless=True)
        emp_ctx = emp_browser.new_context(
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1280, "height": 720}
        )

        emp_tab1 = emp_ctx.new_page()
        emp_tab1.goto(URL)
        emp_tab1.locator("input[name='login_Name']").fill(user)
        emp_tab1.locator("input[name='login_Password']").fill(pwd)
        emp_tab1.locator("button:has-text('LOGIN')").click()
        emp_tab1.wait_for_load_state("networkidle")

        emp_tab2 = emp_ctx.new_page()
        emp_tab2.goto("https://stage.jobvritta.com/")
        emp_tab2.wait_for_load_state("networkidle")

        # STEP 2: Admin login karke 'Make Logout' execute karta hai
        admin_browser = p.chromium.launch(headless=True)
        admin_pg = admin_browser.new_page()
        admin_pg.on("dialog", lambda d: d.accept())

        admin_pg.goto(URL)
        admin_pg.locator("input[name='login_Name']").fill(admin_cred["username"])
        admin_pg.locator("input[name='login_Password']").fill(admin_cred["password"])
        admin_pg.locator("button:has-text('LOGIN')").click()
        admin_pg.wait_for_timeout(2000)

        sec_input = admin_pg.locator("input[placeholder*='Secret'], input[name*='secret']")
        if sec_input.is_visible():
            sec_input.fill(secret_pwd)
            admin_pg.locator("button:has-text('SAVE')").click()
            admin_pg.wait_for_timeout(3000)

        # Users page par jakar employee search karo aur 'Make Logout' click karo
        admin_pg.goto("https://stage.jobvritta.com/users")
        admin_pg.wait_for_load_state("networkidle")
        search_box = admin_pg.locator("input[placeholder*='Search'], input[type='search'], input.p-inputtext").first
        search_box.fill(user)
        search_box.press("Enter")
        admin_pg.wait_for_timeout(2000)

        user_row = admin_pg.locator("tbody tr, .p-datatable-tbody tr").filter(has_text=user).first
        make_logout_btn = user_row.locator("p:has-text('Make Logout')")
        if make_logout_btn.count() > 0:
            make_logout_btn.first.click(force=True)
            admin_pg.wait_for_timeout(3000)
        admin_browser.close()

        # STEP 3: Verify karo ki employee ke dono tabs auto-logout ho gaye
        time.sleep(2)
        emp_tab1.reload()
        emp_tab2.reload()
        time.sleep(2)

        assert "/login" in emp_tab1.url or emp_tab1.locator("button:has-text('LOGIN')").is_visible(), "Tab 1 auto-logout nahi hua!"
        assert "/login" in emp_tab2.url or emp_tab2.locator("button:has-text('LOGIN')").is_visible(), "Tab 2 auto-logout nahi hua!"

        emp_ctx.close()
        emp_browser.close()


# ==============================================================================
# 4. SAME BROWSER CLOSE & REOPEN -> RELOGIN SUCCESS
# ==============================================================================
@allure.feature("Concurrency & Session")
@allure.story("4. test_same_browser_close_and_reopen - Same browser me re-login allow hona")
def test_same_browser_close_and_reopen(credentials):
    """User login -> browser close -> same browser open -> login success."""
    user, pwd = get_employee_creds(credentials)

    with sync_playwright() as p:
        # Step 1: Same browser me pehla login
        ctx1 = p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_PATH),
            headless=True,
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1280, "height": 720}
        )
        pg1 = ctx1.pages[0] if ctx1.pages else ctx1.new_page()
        pg1.goto(URL)
        pg1.locator("input[name='login_Name']").fill(user)
        pg1.locator("input[name='login_Password']").fill(pwd)
        pg1.locator("button:has-text('LOGIN')").click()
        pg1.wait_for_load_state("networkidle")
        time.sleep(2)

        # Step 2: Browser band kar diya
        ctx1.close()

        # Step 3: Wahi same browser dobara open karke login kiya
        ctx2 = p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_PATH),
            headless=True,
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1280, "height": 720}
        )
        pg2 = ctx2.pages[0] if ctx2.pages else ctx2.new_page()
        pg2.goto(URL)
        if "/login" in pg2.url:
            pg2.locator("input[name='login_Name']").fill(user)
            pg2.locator("input[name='login_Password']").fill(pwd)
            pg2.locator("button:has-text('LOGIN')").click()
            pg2.wait_for_load_state("networkidle")
            time.sleep(2)

        assert not pg2.get_by_text(BLOCKED_MESSAGE).is_visible(), "Same browser re-login blocked!"
        ctx2.close()


# ==============================================================================
# 5. DIFFERENT BROWSER / DEVICE LOGIN BLOCKED
# ==============================================================================
@allure.feature("Concurrency & Session")
@allure.story("5. test_different_browser_login_blocked - Doosre browser/device se login block hona")
def test_different_browser_login_blocked(credentials):
    """Ek browser active hone par doosre browser se login par block error aana chahiye."""
    user, pwd = get_employee_creds(credentials)

    with sync_playwright() as p:
        # Browser 1 (Active session)
        b1 = p.chromium.launch(headless=True)
        pg1 = b1.new_page()
        pg1.goto(URL)
        pg1.locator("input[name='login_Name']").fill(user)
        pg1.locator("input[name='login_Password']").fill(pwd)
        pg1.locator("button:has-text('LOGIN')").click()
        pg1.wait_for_load_state("networkidle")
        time.sleep(2)

        # Browser 2 (Doosra browser / Alag device profile with video recording)
        b2 = p.chromium.launch(headless=True)
        ctx_b2 = b2.new_context(
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1280, "height": 720}
        )
        pg2 = ctx_b2.new_page()
        pg2.goto(URL)
        pg2.locator("input[name='login_Name']").fill(user)
        pg2.locator("input[name='login_Password']").fill(pwd)
        pg2.locator("button:has-text('LOGIN')").click()
        time.sleep(3)

        assert pg2.get_by_text(BLOCKED_MESSAGE).is_visible(), "Expected block error not displayed!"

        ctx_b2.close()
        b2.close()
        b1.close()
