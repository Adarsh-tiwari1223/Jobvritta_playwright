import re
import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage
from pages.purchase.edit_purchase_order_modal import EditPurchaseOrderModal


class ShowPurchasePage(BasePage):
    """Page Object for the Jobvritta /showPurchase (Admin PO Management) page."""

    def __init__(self, page: Page, logger=None):
        super().__init__(page)
        self.logger = logger

        # Accordion Filter header (avoids dynamic PrimeReact pr_id_* IDs and aria-label="Expand"/"Collapse")
        self.filter_tab: Locator = page.locator("a.p-accordion-header-link", has_text="Filter")

        # Filter form inputs & dropdowns
        self.po_or_start_date_dropdown: Locator = (
            page.locator("div.field")
            .filter(has=page.locator("label[for='POorStart_Date']"))
            .locator(".p-dropdown")
        )
        self.from_date_input: Locator = page.locator("input[name='From_Date']")
        self.to_date_input: Locator = page.locator("input[name='To_Date']")
        self.req_id_input: Locator = page.locator("input[name='Req_ID']")
        self.consultant_name_input: Locator = page.locator("input[name='Consultant_Name']")
        self.end_client_input: Locator = page.locator("input[name='End_Client']")
        self.prime_vendor_input: Locator = page.locator("input[name='Vendor_Company_Name']")
        self.sub_vendor_input: Locator = page.locator("input[name='Sub_Vendor_Company']")

        self.type_dropdown: Locator = (
            page.locator("div.field")
            .filter(has=page.locator("label[for='CompanyType']"))
            .locator(".p-dropdown")
        )
        self.company_name_dropdown: Locator = (
            page.locator("div.field")
            .filter(has=page.locator("label[for='Company']"))
            .locator(".p-dropdown")
        )
        self.branch_multiselect: Locator = (
            page.locator("div.field")
            .filter(has=page.locator("p", has_text=re.compile(r"^Branch\s*$")))
            .locator(".p-multiselect")
        )
        self.team_name_dropdown: Locator = (
            page.locator("div.field")
            .filter(has=page.locator("label[for='Team_Name']"))
            .locator(".p-dropdown")
        )
        self.status_multiselect: Locator = (
            page.locator("div.field")
            .filter(has=page.locator("label", has_text=re.compile(r"^Status\s*$")))
            .locator(".p-multiselect")
        )
        self.sales_status_dropdown: Locator = (
            page.locator("div.field")
            .filter(has=page.locator("label[for='s_User_Status']"))
            .locator(".p-dropdown")
        )
        self.recruiter_status_dropdown: Locator = (
            page.locator("div.field")
            .filter(has=page.locator("label[for='r_User_Status']"))
            .locator(".p-dropdown")
        )
        self.req_category_dropdown: Locator = (
            page.locator("div.field")
            .filter(has=page.locator("label[for='req_Category']"))
            .locator(".p-dropdown")
        )
        self.sales_manager_dropdown: Locator = (
            page.locator("div")
            .filter(has=page.locator("label", has_text=re.compile(r"^Sales Manager\s*$")))
            .locator(".p-dropdown")
            .first
        )
        self.recruiter_dropdown: Locator = (
            page.locator("div")
            .filter(has=page.locator("label", has_text=re.compile(r"^Recruiter\s*$")))
            .locator(".p-dropdown")
            .first
        )
        self.tax_term_dropdown: Locator = (
            page.locator("div.field")
            .filter(has=page.locator("label[for='tax_Term']"))
            .locator(".p-dropdown")
        )

        # Action buttons inside filter
        self.search_button: Locator = page.get_by_role("button", name="SEARCH", exact=True)
        self.clear_button: Locator = page.get_by_role("button", name="CLEAR", exact=True)

        # Table locators
        self.table_headers: Locator = page.locator("table thead th")
        self.table_rows: Locator = page.locator("table tbody tr")

    def _log(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    @allure.step("Navigate to {path}")
    def navigate(self, path: str = "/showPurchase"):
        try:
            self.page.goto(path, wait_until="domcontentloaded")
        except Exception as exc:
            if "ERR_HTTP2_PROTOCOL_ERROR" in str(exc):
                self.page.goto(path, wait_until="domcontentloaded")
            else:
                raise
        expect(self.filter_tab).to_be_visible(timeout=60000)
        expect(self.table_headers.first).to_be_visible(timeout=60000)
        expect(self.table_rows.first).to_be_visible(timeout=60000)
        self._log(f"Navigated to {path}")

    @allure.step("Open Filter accordion")
    def open_filter(self):
        expect(self.filter_tab).to_be_visible()
        if self.filter_tab.get_attribute("aria-expanded") != "true":
            self.filter_tab.click()
        expect(self.search_button).to_be_visible()
        self._log("Opened Filter accordion")

    @allure.step("Select Status values: {statuses}")
    def select_status(self, statuses: list[str]):
        self.open_filter()
        self.status_multiselect.locator(".p-multiselect-trigger").click()
        panel = self.page.locator(".p-multiselect-panel:visible").last
        expect(panel).to_be_visible()

        for status in statuses:
            option = panel.get_by_role("option", name=status, exact=True)
            expect(option).to_be_visible()
            if option.get_attribute("aria-selected") != "true":
                option.click()
                self._log(f"Selected Status option: {status}")
            else:
                self._log(f"Status option already selected: {status}")

        self.page.keyboard.press("Escape")

    @allure.step("Click SEARCH button")
    def click_search(self):
        self.search_button.click()
        self.page.wait_for_load_state("networkidle")
        self._log("Clicked SEARCH")

    @allure.step("Click CLEAR button")
    def clear_filters(self):
        self.open_filter()
        self.clear_button.click()
        self.page.wait_for_load_state("networkidle")
        self._log("Cleared filters")

    @allure.step("Filter records by Status: {statuses}")
    def filter_by_status(self, statuses: list[str] | None = None):
        if statuses is None:
            statuses = ["Joined"]
        self.select_status(statuses)
        self.click_search()

    @allure.step("Filter records by Consultant Name: {consultant_name}")
    def filter_by_consultant_name(
        self,
        consultant_name: str,
        clear_first: bool = True,
        statuses: list[str] | None = None,
    ):
        if clear_first:
            self.clear_filters()
        if statuses:
            self.select_status(statuses)
        self.open_filter()
        self.consultant_name_input.fill(consultant_name)
        self._log(f"Entered Consultant Name filter: {consultant_name}")
        self.click_search()

    def get_column_index(self, column_name: str) -> int:
        headers = [h.inner_text().strip() for h in self.table_headers.all()]
        if column_name not in headers:
            raise ValueError(f"'{column_name}' column not found in table headers: {headers}")
        return headers.index(column_name)

    def get_cell_text(self, row_locator: Locator, column_name: str) -> str:
        col_idx = self.get_column_index(column_name)
        return row_locator.locator("td").nth(col_idx).inner_text().strip()

    def get_status_column_index(self) -> int:
        return self.get_column_index("Status")

    def get_all_status_values(self) -> list[str]:
        status_idx = self.get_status_column_index()
        texts = self.page.locator(f"table tbody tr td:nth-child({status_idx + 1})").all_inner_texts()
        return [t.strip() for t in texts]

    def get_rows_by_status(self, status: str = "Joined") -> Locator:
        status_idx = self.get_status_column_index()
        return self.table_rows.filter(
            has=self.page.locator(f"td:nth-child({status_idx + 1})").filter(
                has_text=re.compile(rf"^{re.escape(status)}$")
            )
        )

    @allure.step("Open Edit Purchase Order modal from Consultant Name cell")
    def open_edit_modal_for_row(self, row_locator: Locator) -> EditPurchaseOrderModal:
        consultant_idx = self.get_column_index("Consultant Name")
        consultant_cell = row_locator.locator("td").nth(consultant_idx)
        clickable = consultant_cell.locator("a, button, span").first
        if clickable.count() > 0:
            clickable.click()
        else:
            consultant_cell.click()

        modal = EditPurchaseOrderModal(self.page, self.logger)
        modal.wait_for_open()
        return modal

    @allure.step("Open Edit Purchase Order modal for first Joined record")
    def open_first_joined_po_modal(self) -> EditPurchaseOrderModal:
        joined_rows = self.get_rows_by_status("Joined")
        expect(joined_rows.first).to_be_visible()
        return self.open_edit_modal_for_row(joined_rows.first)
