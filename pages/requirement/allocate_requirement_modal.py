import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class AllocateRequirementModal(BasePage):
    """Page Object for the 'Allocate Requirment' modal opened by clicking Req.ID on /salesMyRequirement."""

    def __init__(self, page: Page, logger=None):
        super().__init__(page)
        self.logger = logger

        # Note: title in DOM is spelled "Allocate Requirment"
        self.dialog: Locator = page.get_by_role("dialog").filter(has_text="Allocate Requirment")
        self.search_input: Locator = self.dialog.locator("input[placeholder='Search...']")
        self.recruiter_rows: Locator = self.dialog.locator("table").nth(1).locator("tbody tr")
        self.submit_button: Locator = self.dialog.get_by_role("button", name="SUBMIT", exact=True)
        self.close_button: Locator = self.dialog.get_by_role("button", name="CLOSE", exact=True)

    def _log(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    @allure.step("Wait for Allocate Requirement modal")
    def wait_for_open(self):
        expect(self.dialog).to_be_visible(timeout=15000)
        self._log("Allocate Requirement modal opened")

    def get_already_allocated_recruiters(self) -> list[str]:
        checked_rows = self.recruiter_rows.filter(has=self.page.locator(".p-checkbox-checked"))
        return [
            row.locator("td").nth(1).inner_text().strip()
            for row in checked_rows.all()
        ]

    @allure.step("Select recruiter '{recruiter_name}' in Allocate modal")
    def select_recruiter(self, recruiter_name: str):
        self.search_input.fill(recruiter_name)
        row = self.recruiter_rows.filter(has_text=recruiter_name).first
        expect(row).to_be_visible(timeout=10000)

        checkbox_input = row.locator("input[type='checkbox']")
        if not checkbox_input.is_checked() and not checkbox_input.is_disabled():
            row.locator(".p-checkbox-box").click()
            self._log(f"Selected recruiter: {recruiter_name}")
        else:
            self._log(f"Recruiter '{recruiter_name}' already allocated/disabled")

        self.search_input.fill("")

    @allure.step("Submit recruiter allocation")
    def submit(self):
        self.submit_button.click()
        self.page.wait_for_load_state("networkidle")
        self._log("Submitted recruiter allocation")

    @allure.step("Close Allocate Requirement modal")
    def close(self):
        self.close_button.click()
        expect(self.dialog).to_be_hidden()
        self._log("Closed Allocate Requirement modal")
