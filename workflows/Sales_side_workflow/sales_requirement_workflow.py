import re
import allure
from playwright.sync_api import Page, expect
from core.config.settings import get_user, get_random_sales_user
from testdata.dynamic.requirement_posting_data import TestData
from utils.api.user_api import UserAPI
from pages.login.login_page import LoginPage
from pages.requirement.sales_requirement_posting_page import SalesRequirementPostingPage


class SalesRequirementWorkflow:
    """Workflow layer orchestrating Sales-side Requirement / Lead posting flows."""

    def __init__(self, page: Page, logger=None):
        self.page = page
        self.logger = logger
        self.login_page = LoginPage(page)
        self.sales_page = SalesRequirementPostingPage(page, logger)

    def _log(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    @allure.step("Login as Sales user: {user_name}")
    def login_as_sales(self, user_name: str | None = None):
        selected_user = user_name or get_random_sales_user()
        sales_user = get_user("sales", selected_user)
        if not sales_user["username"] or not sales_user["password"]:
            raise ValueError(f"Missing credentials in .env for sales user '{selected_user}'")

        self._active_username = sales_user["username"]
        # Clear any stale DB session before logging in
        UserAPI.logout_user_by_email(sales_user["username"])

        self.page.goto("/login", wait_until="domcontentloaded")
        self.page.wait_for_load_state("networkidle")
        self.login_page.login(sales_user["username"], sales_user["password"])
        try:
            expect(self.page).not_to_have_url(re.compile(r"/login/?$"), timeout=15000)
        except Exception:
            msg_loc = self.page.locator(".p-message-text, .p-inline-message-text, .p-toast-detail").first
            banner_msg = msg_loc.inner_text().strip() if msg_loc.count() > 0 else ""
            err = banner_msg or self.login_page.login_error_msg()
            raise AssertionError(
                f"Login failed for '{sales_user['username']}': {err or 'still on /login'}"
            )
        self._log(f"Logged in as sales user: {sales_user['username']}")

    @allure.step("Logout from current session")
    def logout(self):
        try:
            self.login_page.logout()
            self._log("Logged out from sales session via UI")
        except Exception:
            pass
        active_user = getattr(self, "_active_username", None)
        if active_user:
            try:
                UserAPI.logout_user_by_email(active_user)
                self._log(f"Cleared DB session via API for: {active_user}")
            except Exception:
                pass

    @allure.step("Navigate to Sales My Requirement")
    def open_sales_my_requirements(self):
        self.sales_page.navigate_to_sales_requirement()

    @allure.step("Post single Sales Requirement / Lead")
    def post_single_requirement(
        self, client_name: str | None = None, data: dict | None = None
    ) -> dict:
        self.sales_page.click_new()
        company = self.sales_page.select_client(stored_company=client_name)
        self._log(f"Selected client: {company}")

        req_data = data or TestData.generate_requirement_data()
        toast = self.sales_page.post_requirement(company, **req_data)
        details = self.sales_page.get_posted_requirement_details(req_data["job_title"])
        self._log(
            f"Requirement posted: {req_data['job_title']} (Req.ID: {details['req_id']}) "
            f"for {company} - Rate: ${req_data['rate']}/hr | Recruiters: {details['recruiters']}"
        )
        return {
            "client": company,
            "data": req_data,
            "toast": toast,
            "req_id": details["req_id"],
            "recruiters": details["recruiters"],
        }

    @allure.step("Allocate recruiters {recruiter_names} to requirement '{job_title_or_req_id}'")
    def allocate_recruiters(
        self, job_title_or_req_id: str, recruiter_names: list[str]
    ) -> list[str]:
        modal = self.sales_page.open_allocate_modal(job_title_or_req_id)
        for name in recruiter_names:
            modal.select_recruiter(name)
        allocated = modal.get_already_allocated_recruiters()
        modal.submit()
        if modal.dialog.is_visible():
            modal.close()
        return allocated

    @allure.step("Publish requirement '{job_title_or_req_id}' publicly to Talent Connect")
    def publish_requirement_publicly(
        self,
        job_title_or_req_id: str,
        description: str | None = None,
        public_details: dict | None = None,
    ) -> dict:
        modal = self.sales_page.open_public_modal(job_title_or_req_id)
        req_id = modal.get_req_id()
        public_title = modal.get_public_title()
        if description:
            modal.fill_description(description)
        if public_details:
            modal.fill_public_details(**public_details)
        toast = modal.save()
        return {"req_id": req_id, "public_title": public_title, "toast": toast}

    @allure.step("Publish an existing requirement publicly for user '{user_name}'")
    def publish_existing_requirement(
        self,
        job_title_or_req_id: str | None = None,
        user_name: str | None = None,
        description: str | None = None,
        public_details: dict | None = None,
    ) -> dict:
        self.login_as_sales(user_name=user_name)
        try:
            self.open_sales_my_requirements()
            if job_title_or_req_id:
                modal = self.sales_page.open_public_modal(job_title_or_req_id)
            else:
                row = self.page.locator("table tbody tr").filter(
                    has=self.page.get_by_role("button", name="Public", exact=True)
                ).first
                expect(row).to_be_visible(timeout=30000)
                row.get_by_role("button", name="Public", exact=True).click()
                from pages.requirement.float_requirement_publicly_modal import FloatRequirementPubliclyModal
                modal = FloatRequirementPubliclyModal(self.page, self.logger)
                modal.wait_for_open()

            req_id = modal.get_req_id()
            public_title = modal.get_public_title()
            desc = description or TestData.get_job_description(public_title)
            details = public_details or TestData.generate_public_listing_data()
            modal.fill_description(desc)
            modal.fill_public_details(**details)
            toast = modal.save()
            return {"req_id": req_id, "public_title": public_title, "toast": toast}
        finally:
            self.logout()

    @allure.step("Post {count} Sales Requirements for user '{user_name}'")
    def post_multiple_requirements(
        self, count: int = 1, user_name: str = "anil"
    ) -> list[dict]:
        self.login_as_sales(user_name=user_name)
        try:
            self.open_sales_my_requirements()

            results = []
            for idx in range(1, count + 1):
                self._log(f"========== Requirement {idx} START ==========")
                results.append(self.post_single_requirement())
                self._log(f"========== Requirement {idx} END ==========")
            return results
        finally:
            self.logout()

    @allure.step("Post and publish {count} Sales Requirements for user '{user_name}'")
    def post_and_publish_requirements(
        self, count: int = 2, user_name: str = "anil", with_public_jd: bool = True
    ) -> list[dict]:
        self.login_as_sales(user_name=user_name)
        try:
            self.open_sales_my_requirements()
            results = []
            for idx in range(1, count + 1):
                self._log(f"========== Post & Publish {idx}/{count} ({user_name}) START ==========")
                posted = self.post_single_requirement()
                desc = posted["data"]["job_description"] if with_public_jd else None
                published = self.publish_requirement_publicly(
                    posted["req_id"], description=desc
                )
                results.append({"posted": posted, "published": published})
                self._log(f"========== Post & Publish {idx}/{count} ({user_name}) END ==========")
            return results
        finally:
            self.logout()
