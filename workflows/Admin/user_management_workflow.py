import re
import allure
from playwright.sync_api import Page, expect
from core.config.settings import USERS, SECRET_PASSWORD
from pages.login.login_page import LoginPage
from pages.settings.users_page import UsersPage


class AdminUserWorkflow:
    """Workflow layer for Admin User Management (/users) actions such as Make Logout."""

    def __init__(self, page: Page, logger=None):
        self.page = page
        self.logger = logger
        self.login_page = LoginPage(page)
        self.users_page = UsersPage(page, logger)

    def _log(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    @allure.step("Login as admin")
    def login_as_admin(self):
        self.page.goto("/login", wait_until="domcontentloaded")
        admin = USERS["admin"]
        if not admin["username"] or not admin["password"]:
            raise ValueError("Missing ADMIN_USERNAME or ADMIN_PASSWORD in .env")
        self.login_page.login(admin["username"], admin["password"])
        self._log(f"Logged in as admin: {admin['username']}")

        try:
            self.login_page.secret_password_input.wait_for(state="visible", timeout=5000)
            if SECRET_PASSWORD:
                self.login_page.submit_secret(SECRET_PASSWORD)
                self._log("Submitted admin secret password")
        except Exception:
            pass

        expect(self.page).not_to_have_url(re.compile(r"/login/?$"), timeout=15000)
        self.page.wait_for_load_state("networkidle")

    @allure.step("Logout from admin session")
    def logout(self):
        try:
            self.login_page.logout()
            self._log("Logged out from admin session")
        except Exception:
            pass

    @allure.step("Force logout user '{login_or_email}' via Admin /users")
    def force_logout_user(self, login_or_email: str) -> bool:
        self.login_as_admin()
        try:
            self.users_page.navigate()
            return self.users_page.make_logout_user(login_or_email)
        finally:
            self.logout()
