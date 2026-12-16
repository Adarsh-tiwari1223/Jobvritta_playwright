import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class FloatRequirementPubliclyModal(BasePage):
    """Page Object for the 'Float Requirement Publicly' modal opened via the Public button."""

    def __init__(self, page: Page, logger=None):
        super().__init__(page)
        self.logger = logger

        # Scope to dialog title to avoid dynamic PrimeReact pr_id_* IDs
        self.dialog: Locator = page.get_by_role("dialog").filter(
            has_text="Float Requirement Publicly"
        )
        self.form: Locator = self.dialog.locator("#publishRequirementForm")

        # Prefilled basic fields
        self.req_id_input: Locator = self.dialog.locator("input[name='req_ID']")
        self.public_title_input: Locator = self.dialog.locator("input[name='req_Job_Title']")
        self.duration_input: Locator = self.dialog.locator("input[name='req_Duration']")
        self.location_input: Locator = self.dialog.locator("input[name='location']")
        self.openings_input: Locator = self.dialog.locator("input[name='no_Of_Openings']")

        # Optional fields
        self.jodit_editor: Locator = self.dialog.locator(".jodit-wysiwyg")
        self.primary_location_input: Locator = self.dialog.locator("input[name='primaryLocation']")
        self.work_model_input: Locator = self.dialog.locator("input[name='workModel']")
        self.work_model_desc_input: Locator = self.dialog.locator("textarea[name='workModelDescription']")
        self.salary_min_input: Locator = self.dialog.locator("input[name='salaryMin']")
        self.salary_max_input: Locator = self.dialog.locator("input[name='salaryMax']")
        self.equity_description_input: Locator = self.dialog.locator("input[name='equityDescription']")
        self.application_deadline_days_input: Locator = self.dialog.locator(
            "input[placeholder='Enter number of days']"
        )
        self.referral_milestone_days_input: Locator = self.dialog.locator(
            "input[name='referralMilestoneDays']"
        )
        self.referral_description_input: Locator = self.dialog.locator(
            "textarea[name='referralDescription']"
        )
        self.verified_employer_checkbox: Locator = self.dialog.locator(
            "label[for='isVerifiedEmployer']"
        )

        # Footer buttons
        self.save_button: Locator = self.dialog.get_by_role("button", name="SAVE", exact=True)
        self.cancel_button: Locator = self.dialog.get_by_role("button", name="CANCEL", exact=True)
        self.close_button: Locator = self.dialog.get_by_role("button", name="Close")

    @allure.step("Wait for Float Requirement Publicly modal")
    def wait_for_open(self):
        expect(self.dialog).to_be_visible(timeout=15000)
        expect(self.save_button).to_be_visible(timeout=10000)
        self._log("Float Requirement Publicly modal opened")

    def get_req_id(self) -> str:
        return self.req_id_input.input_value().strip()

    def get_public_title(self) -> str:
        return self.public_title_input.input_value().strip()

    @allure.step("Fill public Job Description in Jodit editor")
    def fill_description(self, description: str):
        self.jodit_editor.click()
        self.jodit_editor.fill(description)
        self._log("Filled public Job Description in Jodit editor")

    @allure.step("Fill optional public listing details")
    def fill_public_details(
        self,
        application_deadline_days: str | None = None,
        primary_location: str | None = None,
        work_model: str | None = None,
        work_model_description: str | None = None,
        salary_min: str | None = None,
        salary_max: str | None = None,
        equity_description: str | None = None,
        verified_employer: bool | None = None,
        referral_milestone_days: str | None = None,
        referral_description: str | None = None,
    ):
        if application_deadline_days is not None:
            self.application_deadline_days_input.fill(application_deadline_days)
        if primary_location:
            self.primary_location_input.fill(primary_location)
        if work_model:
            self.work_model_input.fill(work_model)
        if work_model_description:
            self.work_model_desc_input.fill(work_model_description)
        if salary_min:
            self.salary_min_input.fill(salary_min)
        if salary_max:
            self.salary_max_input.fill(salary_max)
        if equity_description:
            self.equity_description_input.fill(equity_description)
        if verified_employer is True:
            chk = self.dialog.locator("#isVerifiedEmployer")
            if not chk.is_checked():
                self.verified_employer_checkbox.click()
        if referral_milestone_days is not None:
            self.referral_milestone_days_input.fill(referral_milestone_days)
        if referral_description:
            self.referral_description_input.fill(referral_description)
        self._log("Filled public listing details (Location, Compensation, Employer, Referral)")

    @allure.step("Click SAVE to publish requirement publicly")
    def save(self) -> str:
        self.save_button.click()
        self.page.wait_for_load_state("networkidle")
        toast = self.get_toast_message(timeout=15000)
        self._log(f"Published requirement publicly; toast='{toast}'")
        return toast

    @allure.step("Cancel Float Requirement Publicly modal")
    def cancel(self):
        self.cancel_button.click()
        expect(self.dialog).to_be_hidden()
        self._log("Cancelled Float Requirement Publicly modal")
