import allure
from playwright.sync_api import Page
from pages.base_page import BasePage


class CandidateSearchPage(BasePage):
    """Page Object for Jobvritta CandidateSearchPage Module."""

    def __init__(self, page: Page, logger=None):
        super().__init__(page)
        self.logger = logger
        self.nav_btn = page.get_by_role("button", name=" Candidate Search")

    def _log(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    @allure.step("Navigate to CandidateSearchPage")
    def navigate(self):
        self.nav_btn.click()
        self.page.wait_for_load_state("networkidle")
        self._log("Navigated to CandidateSearchPage")
