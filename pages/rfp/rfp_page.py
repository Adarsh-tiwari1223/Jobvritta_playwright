import allure
from playwright.sync_api import Page
from pages.base_page import BasePage


class RfpPage(BasePage):
    """Page Object for Jobvritta RfpPage Module."""

    def __init__(self, page: Page, logger=None):
        super().__init__(page)
        self.logger = logger
        self.nav_btn = page.get_by_role("button", name=" RFP")

    def _log(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    @allure.step("Navigate to RfpPage")
    def navigate(self):
        self.nav_btn.click()
        self.page.wait_for_load_state("networkidle")
        self._log("Navigated to RfpPage")
