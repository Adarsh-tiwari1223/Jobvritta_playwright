import re
import random
import allure
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from pages.requirement.allocate_requirement_modal import AllocateRequirementModal
from pages.requirement.float_requirement_publicly_modal import FloatRequirementPubliclyModal


class SalesRequirementPostingPage(BasePage):
    def __init__(self, page: Page, logger=None):
        super().__init__(page)
        self.logger = logger

    def _log(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    @allure.step("Get company from Client Contact Person")
    def get_company_from_client_contact(self) -> str:
        self.page.get_by_role("button", name=" Masters").click()
        self.page.get_by_role("link", name=" Client Contact Person").click()
        self.page.wait_for_load_state("networkidle")
        rows = self.page.locator("//tbody/tr")
        total = rows.count()
        if total == 0:
            raise ValueError("No company names found in Client Contact Person")
        idx = random.randint(1, total)
        name = self.page.locator(f"//tbody/tr[{idx}]/td[3]").inner_text().strip()
        self._log(f"Picked company from Client Contact Person: {name}")
        return name

    @allure.step("Navigate to Sales My Requirement")
    def navigate_to_sales_requirement(self):
        self.page.goto("/salesMyRequirement", wait_until="domcontentloaded")
        expect(self.page.get_by_role("button", name="New")).to_be_visible(timeout=60000)
        self._log("Navigated to Sales My Requirement")

    @allure.step("Click New button")
    def click_new(self):
        self.page.get_by_role("button", name="New").click()
        self.page.wait_for_load_state("networkidle")
        self._log("Clicked New button")

    @allure.step("Check and click radio button in dialog")
    def _click_radio_in_dialog(self) -> bool:
        try:
            radio = self.page.locator("div.p-dialog-content").locator("td > .p-radiobutton > .p-radiobutton-box").first
            radio.wait_for(state="visible", timeout=5000)
            radio.click()
            self._log("Radio found — selected directly")
            return True
        except Exception:
            self._log("No radio found in dialog")
            return False

    @allure.step("Search and select client: {stored_company}")
    def _search_and_select_client(self, stored_company: str):
        self._log("No radio found — running search flow")
        dialog = self.page.locator("div.p-dialog-content")

        combobox = dialog.get_by_role("combobox", name="Search Client/Company")
        combobox.wait_for(state="visible", timeout=10000)
        combobox.click()
        combobox.fill("")
        combobox.press_sequentially(stored_company, delay=40)
        self._log(f"Typed in combobox: {stored_company}")

        suggestion = self.page.get_by_role("option").filter(has_text=stored_company).first
        suggestion.wait_for(state="visible", timeout=15000)
        suggestion.click()
        self._log(f"Picked suggestion: {stored_company}")

        dialog.locator(".p-button.p-component.p-button-warning").click()
        self._log("Clicked Search button")

        radio = dialog.locator("td > .p-radiobutton > .p-radiobutton-box").first
        radio.wait_for(state="visible", timeout=60000)
        radio.click()
        self._log("Selected radio after search")

    @allure.step("Close history dialog if present")
    def _close_history_dialog(self):
        try:
            history_close = self.page.locator("[role='dialog']").filter(
                has_text="History of today posted Req"
            ).locator("button[aria-label='Close']")
            history_close.wait_for(state="visible", timeout=3000)
            history_close.click()
            self._log("Closed history dialog")
        except Exception:
            pass

    @allure.step("Select client")
    def select_client(self, stored_company: str | None = None) -> str:
        if self._click_radio_in_dialog():
            self._close_history_dialog()
            self.page.wait_for_load_state("networkidle")
            company = stored_company or self.page.locator("div.p-dialog-content td:nth-child(3)").first.inner_text().strip()
            self._log(f"Client selected: {company}")
            return company

        # No radio — close the open dialog first so it doesn't intercept sidebar clicks, then fetch company from Masters
        close_btn = self.page.locator("div.p-dialog:visible button[aria-label='Close']").first
        if close_btn.is_visible():
            close_btn.click()
            self.page.wait_for_timeout(500)
        company = self.get_company_from_client_contact()
        self._log(f"Fetched company from Masters: {company}")

        # Return to Sales My Requirement and click New again
        self.navigate_to_sales_requirement()
        self.click_new()

        # Now search and select
        self._search_and_select_client(company)
        self._close_history_dialog()
        self.page.wait_for_load_state("networkidle")
        return company

    @allure.step("Fill job title: {job_title}")
    def _fill_job_title(self, job_title: str):
        self.page.locator("input[name='req_Job_Title']").fill(job_title)
        self._log(f"Filled job title: {job_title}")

    @allure.step("Select job term: {job_term}")
    def _select_job_term(self, job_term: str, duration: str | None = None):
        self.page.locator("span").filter(has_text="Contract").click()
        self.page.get_by_role("option", name=job_term, exact=True).click()
        self._log(f"Selected job term: {job_term}")
        if job_term in ("Contract", "Contract-to-Hire") and duration:
            self.page.locator("input[name='req_Duration']").fill(duration)
            self._log(f"Filled duration: {duration}")

    @allure.step("Select job type: Remote")
    def _select_job_type(self):
        self.page.locator("span").filter(has_text="Onsite").click()
        self.page.get_by_role("option", name="Remote").click()
        self._log("Selected job type: Remote")

    @allure.step("Select location: Seoul")
    def _select_location(self):
        self.page.get_by_role("combobox", name="Search State").click()
        self.page.get_by_role("combobox", name="Search State").fill("s")
        self.page.get_by_role("option", name="Seoul").click()
        self.page.get_by_role("combobox", name="Search City").click()
        self.page.get_by_role("combobox", name="Search City").fill("s")
        self.page.get_by_role("option", name="Seoul").click()
        self._log("Selected location: Seoul")

    @allure.step("Fill rate: {rate}")
    def _fill_rate(self, rate: str):
        self.page.locator("input[name='req_Rate']").fill(rate)
        self._log(f"Filled rate: {rate}")

    @allure.step("Select client category: Tier 1 Vendor")
    def _select_client_category(self):
        self.page.locator("span").filter(has_text="Select Client Category").click()
        self.page.get_by_text("Tier 1 Vendor", exact=True).click()
        self._log("Selected client category: Tier 1 Vendor")

    @allure.step("Select client type: Direct Client")
    def _select_client_type(self):
        self.page.locator("span.p-dropdown-label", has_text="Select Client Type").click()
        panel = self.page.locator(".p-dropdown-panel:visible").last
        expect(panel).to_be_visible(timeout=10000)
        option = panel.get_by_role("option", name="Direct Client", exact=True).first
        expect(option).to_be_visible(timeout=10000)
        option.click()
        self._log("Selected client type: Direct Client")

    @allure.step("Select visa")
    def _select_visa(self):
        self.page.get_by_text("Select Visa").click()
        self.page.get_by_role("checkbox").nth(2).click()
        self._log("Selected visa")

    @allure.step("Select industry type")
    def _select_industry_type(self):
        self.page.locator("span").filter(has_text="Select Industry Type").click()
        self.page.get_by_role("option", name="dont Know").click()
        self._log("Selected industry type")

    @allure.step("Select skills category: {category} > {subcategory}")
    def _select_skills_category(self, category: str, subcategory: str):
        self.page.locator("span").filter(has_text="Select Skills Category").click()
        self.page.get_by_role("option", name=category).click()
        self.page.locator("span").filter(has_text="Select Sub Category").click()
        self.page.get_by_role("option", name=subcategory).click()
        self._log(f"Selected skills category: {category} > {subcategory}")

    @allure.step("Fill required skills: {skills}")
    def _fill_required_skills(self, skills: str):
        self.page.locator("input[name='req_RequiredSkill']").fill(skills)
        self._log(f"Filled required skills: {skills}")

    @allure.step("Select interview process: Skype")
    def _select_interview_process(self):
        self.page.locator("span").filter(has_text="Tel/Spark Hire").click()
        self.page.get_by_role("option", name="Tel/Skype + F2F", exact=True).click()
        self._log("Selected interview process: Tel/Skype + F2F")

    @allure.step("Select special constraints: No Constraints")
    def _select_special_constraints(self):
        self.page.get_by_text("Select Special Constraints").click()
        self.page.get_by_role("option", name="No Constraints").click()
        self._log("Selected special constraints: No Constraints")

    @allure.step("Select client communication: Phone")
    def _select_client_communication(self):
        self.page.locator("div.p-multiselect-label.p-placeholder", has_text="Select Client Communication").click()
        self.page.locator("li").filter(has_text="Phone").first.click()
        self._log("Selected client communication: Phone")

    @allure.step("Fill job description and additional info")
    def _fill_descriptions(self, job_description: str, additional_info: str):
        self.fill_ckeditor_by_label("Job Description", job_description)
        self._log("Filled job description")
        self.fill_ckeditor_by_label("Additional Info", additional_info)
        self._log("Filled additional info")

    @allure.step("Save requirement")
    def _save(self):
        self.page.locator("button").filter(has_text="SAVE").click()
        self._log("Clicked SAVE button")

    @allure.step("Get toast")
    def _get_toast(self, job_title: str, rate: str):
        toast = ""
        try:
            el = self.page.locator(
                ".p-toast-detail, .p-toast-summary, .p-toast-message-text, .p-toast-message"
            ).first
            el.wait_for(state="attached", timeout=60000)
            toast = el.inner_text().strip()
            if toast:
                return toast
        except Exception:
            pass

        self._log(f"Toast: '{toast}'")
        assert toast, f"No success toast after saving requirement: '{job_title}'"
        return toast

    @allure.step("Post requirement for client: {client_name}")
    def post_requirement(self, client_name: str, job_title: str, rate: str,
                         skills: str, job_term: str = "Contract", duration: str | None = None,
                         positions: str = "1", job_description: str = "", additional_info: str = ""):
        self._fill_job_title(job_title)
        self._select_job_term(job_term, duration)
        self._select_job_type()
        self._select_location()
        self._fill_rate(rate)
        self._select_client_category()
        self._select_client_type()
        self._select_visa()
        self._select_industry_type()
        self._select_skills_category("JAVA/J2EE", "Java Lead")
        self._fill_required_skills(skills)
        self._select_interview_process()
        self._select_special_constraints()
        self._select_client_communication()
        self._fill_descriptions(job_description, additional_info)
        self._save()
        toast = self._get_toast(job_title, rate)
        assert "Successful" in toast or "success" in toast.lower(), f"Unexpected toast: {toast}"
        return toast

    def get_column_index(self, column_name: str) -> int:
        headers = [h.inner_text().strip() for h in self.page.locator("table thead th").all()]
        for idx, h in enumerate(headers):
            if column_name.lower() in h.lower():
                return idx
        raise ValueError(f"'{column_name}' column not found in table headers: {headers}")

    @allure.step("Get Req.ID and allocated Recruiters for '{job_title}'")
    def get_posted_requirement_details(self, job_title: str) -> dict:
        row = self.page.locator("table tbody tr").filter(has_text=job_title).first
        expect(row).to_be_visible(timeout=30000)

        req_id_idx = self.get_column_index("Req.ID")
        recruiter_idx = self.get_column_index("Recruiter")

        req_id = row.locator("td").nth(req_id_idx).inner_text().strip()
        raw_recruiter_text = row.locator("td").nth(recruiter_idx).inner_text().strip()

        # Recruiter cells are formatted like "0-\nShubham Singh\n0-\nSameer Singh"
        normalized = " ".join(raw_recruiter_text.split())
        parts = [p.strip() for p in re.split(r"\b\d+-\s*", normalized) if p.strip()]

        self._log(f"Posted Req.ID: {req_id} | Allocated Recruiters: {parts}")
        return {
            "req_id": req_id,
            "recruiters": parts,
            "raw_recruiter_text": raw_recruiter_text,
        }

    @allure.step("Open Allocate Requirement modal for '{job_title_or_req_id}'")
    def open_allocate_modal(self, job_title_or_req_id: str) -> AllocateRequirementModal:
        row = self.page.locator("table tbody tr").filter(has_text=job_title_or_req_id).first
        expect(row).to_be_visible(timeout=30000)
        req_id_idx = self.get_column_index("Req.ID")
        req_cell = row.locator("td").nth(req_id_idx)
        clickable = req_cell.locator("a, button, span").first
        if clickable.count() > 0:
            clickable.click()
        else:
            req_cell.click()

        modal = AllocateRequirementModal(self.page, self.logger)
        modal.wait_for_open()
        return modal

    @allure.step("Open Float Requirement Publicly modal for '{job_title_or_req_id}'")
    def open_public_modal(self, job_title_or_req_id: str) -> FloatRequirementPubliclyModal:
        row = self.page.locator("table tbody tr").filter(has_text=job_title_or_req_id).first
        expect(row).to_be_visible(timeout=30000)
        public_btn = row.get_by_role("button", name="Public", exact=True)
        expect(public_btn).to_be_visible(timeout=10000)
        public_btn.click()

        modal = FloatRequirementPubliclyModal(self.page, self.logger)
        modal.wait_for_open()
        return modal

        