import allure
from playwright.sync_api import Page
from pages.base_page import BasePage


class AllocationPage(BasePage):
    """Page Object for Jobvritta AllocationPage Module."""

    def __init__(self, page: Page, logger=None):
        super().__init__(page)
        self.logger = logger
        self.nav_btn = page.get_by_role("button", name=" Allocation")

    def _log(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    @allure.step("Navigate to AllocationPage")
    def navigate(self):
        self.nav_btn.click()
        self.page.wait_for_load_state("networkidle")
        self._log("Navigated to AllocationPage")
