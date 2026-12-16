import time
import allure
from playwright.sync_api import Page, expect
from core.config.settings import (
    USERS,
    SECRET_PASSWORD,
    PURCHASE_PATH,
    PO_DEFAULT_STATUS,
    PO_ENDED_STATUS,
    PO_HISTORY_STATUSES,
    PO_COOLDOWN_WAIT_SECONDS,
    PO_DEFAULT_BUYING_RATE,
    PO_STEP1_TITLE,
    PO_STEP4_TITLE,
)
from pages.login.login_page import LoginPage
from pages.purchase.show_purchase_page import ShowPurchasePage
from pages.purchase.edit_purchase_order_modal import EditPurchaseOrderModal


class PurchaseOrderWorkflow:
    """Workflow layer orchestrating Admin Purchase Order (/showPurchase) business flows."""

    def __init__(self, page: Page, logger=None):
        self.page = page
        self.logger = logger

        self.purchase_path = PURCHASE_PATH
        self.default_status = PO_DEFAULT_STATUS
        self.ended_status = PO_ENDED_STATUS
        self.history_statuses = list(PO_HISTORY_STATUSES)
        self.default_buying_rate = PO_DEFAULT_BUYING_RATE
        self.cooldown_wait_seconds = PO_COOLDOWN_WAIT_SECONDS
        self.step1_title = PO_STEP1_TITLE
        self.step4_title = PO_STEP4_TITLE

        self.login_page = LoginPage(page)
        self.purchase_page = ShowPurchasePage(page, logger)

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

        self.page.wait_for_load_state("networkidle")

    @allure.step("Logout from current session")
    def logout(self):
        try:
            self.login_page.logout()
            self._log("Logged out from admin session")
        except Exception:
            pass

    @allure.step("Open Purchase Orders list page")
    def open_purchase_list(self):
        self.purchase_page.navigate(self.purchase_path)

    @allure.step("Filter Purchase Orders by default status")
    def filter_joined_records(self) -> list[str]:
        self.purchase_page.filter_by_status([self.default_status])
        return self.purchase_page.get_all_status_values()

    @allure.step("Open Edit Purchase Order modal for first Joined record")
    def open_first_joined_modal(self) -> tuple[str, EditPurchaseOrderModal]:
        first_joined_row = self.purchase_page.get_rows_by_status(self.default_status).first
        expect(first_joined_row).to_be_visible()
        consultant_name = self.purchase_page.get_cell_text(first_joined_row, "Consultant Name")
        self._log(f"Selected {self.default_status} PO for Consultant: {consultant_name}")
        modal = self.purchase_page.open_edit_modal_for_row(first_joined_row)
        return consultant_name, modal

    @allure.step("Open Edit Purchase Order modal for Joined record of '{consultant_name}'")
    def open_joined_modal_for_consultant(self, consultant_name: str) -> EditPurchaseOrderModal:
        self.open_purchase_list()
        self.purchase_page.filter_by_consultant_name(
            consultant_name, clear_first=False, statuses=self.history_statuses
        )
        joined_row = self.purchase_page.get_rows_by_status(self.default_status).first
        expect(joined_row).to_be_visible()
        return self.purchase_page.open_edit_modal_for_row(joined_row)

    @allure.step("Edit Step 1 Buying Rate and save")
    def edit_step1_buying_rate(
        self,
        modal: EditPurchaseOrderModal,
        new_rate: str | None = None,
        dont_create_new_po: bool = False,
    ) -> str:
        if new_rate is None:
            current_rate = modal.get_buying_rate()
            new_rate = (
                str(int(float(current_rate)) + 1)
                if current_rate
                else self.default_buying_rate
            )

        modal.set_dont_create_new_po(dont_create_new_po)
        modal.set_buying_rate(new_rate)
        modal.click_save_and_next()
        if modal.dialog.is_visible():
            modal.close()
        return new_rate

    @allure.step("Fetch status counts for Consultant '{consultant_name}'")
    def get_consultant_status_counts(self, consultant_name: str) -> dict:
        self.open_purchase_list()
        self.purchase_page.filter_by_consultant_name(
            consultant_name, clear_first=False, statuses=self.history_statuses
        )
        statuses = self.purchase_page.get_all_status_values()
        counts = {
            "statuses": statuses,
            self.default_status: statuses.count(self.default_status),
            self.ended_status: statuses.count(self.ended_status),
        }
        self._log(
            f"Status counts for '{consultant_name}' -> "
            f"{self.ended_status}: {counts[self.ended_status]}, "
            f"{self.default_status}: {counts[self.default_status]}"
        )
        return counts

    def get_joined_buying_rate(self, consultant_name: str) -> str:
        joined_row = self.purchase_page.get_rows_by_status(self.default_status).first
        expect(joined_row).to_be_visible()
        return self.purchase_page.get_cell_text(joined_row, "B Rate")

    @allure.step("Wait for 10-minute cooldown period to expire")
    def wait_for_cooldown_expiry(self):
        self._log(f"Waiting {self.cooldown_wait_seconds}s for cooldown period to expire...")
        time.sleep(self.cooldown_wait_seconds)
