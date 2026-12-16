import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class UsersPage(BasePage):
    """Page Object for Admin User Management (/users)."""

    def __init__(self, page: Page, logger=None):
        super().__init__(page)
        self.logger = logger
        self.search_input: Locator = page.locator("input[placeholder='Search...']").first
        self.table_rows: Locator = page.locator("table tbody tr")

    def _log(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    @allure.step("Navigate to /users")
    def navigate(self):
        try:
            self.page.goto("/users", wait_until="domcontentloaded")
        except Exception as exc:
            if "ERR_HTTP2_PROTOCOL_ERROR" in str(exc):
                self.page.goto("/users", wait_until="domcontentloaded")
            else:
                raise
        expect(self.search_input).to_be_visible(timeout=60000)
        expect(self.table_rows.first).to_be_visible(timeout=60000)
        self._log("Navigated to /users")

    @allure.step("Search user '{query}'")
    def search_user(self, query: str):
        self.search_input.fill(query)
        self.search_input.press("Enter")
        self.page.wait_for_load_state("networkidle")
        self._log(f"Searched user: {query}")

    @allure.step("Click 'Make Logout' for user '{login_or_email}'")
    def make_logout_user(self, login_or_email: str) -> bool:
        self.search_user(login_or_email)
        row = self.table_rows.filter(has_text=login_or_email).first
        expect(row).to_be_visible(timeout=15000)

        make_logout_btn = row.locator("p", has_text="Make Logout").first
        if make_logout_btn.count() > 0 and make_logout_btn.is_visible():
            make_logout_btn.click()
            # Handle optional PrimeReact confirm dialog if shown
            confirm_yes = self.page.locator("button.p-confirm-dialog-accept, button:has-text('Yes')").first
            try:
                confirm_yes.wait_for(state="visible", timeout=2000)
                confirm_yes.click()
            except Exception:
                pass
            self.page.wait_for_load_state("networkidle")
            self._log(f"Clicked 'Make Logout' for: {login_or_email}")
            return True

        self._log(f"'Make Logout' not visible for: {login_or_email} (user may already be logged out)")
        return False
