import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class EditPurchaseOrderModal(BasePage):
    """Page Object for the 'Edit Purchase Order' modal opened from /showPurchase."""

    def __init__(self, page: Page, logger=None):
        super().__init__(page)
        self.logger = logger

        # Dialog & Header (avoids dynamic PrimeReact pr_id_* IDs)
        self.dialog: Locator = page.get_by_role("dialog", name="Edit Purchase Order")
        self.close_button: Locator = self.dialog.get_by_role("button", name="Close")

        # Stepper
        self.steps_items: Locator = self.dialog.locator(".p-steps .p-steps-item")
        self.current_step: Locator = self.dialog.locator(".p-steps .p-steps-current .p-steps-title")

        # Step 1: Position Information inputs
        self.buying_rate_input: Locator = self.dialog.locator("input[name='bRate']")
        self.submission_rate_input: Locator = self.dialog.locator("input[name='sRate']")
        self.margin_input: Locator = self.dialog.locator("input[name='mRate']")

        # Note: in the DOM, 'Sales Branch' uses for='recruiterBranchID' and 'Recruiters Branch' uses for='salesBranchID'
        self.sales_branch_dropdown: Locator = (
            self.dialog.locator("div.field")
            .filter(has=self.dialog.locator("label[for='recruiterBranchID']"))
            .locator(".p-dropdown")
        )
        self.recruiters_branch_dropdown: Locator = (
            self.dialog.locator("div.field")
            .filter(has=self.dialog.locator("label[for='salesBranchID']"))
            .locator(".p-dropdown")
        )

        self.sales_franchise_margin_input: Locator = self.dialog.locator("input[name='salesBranchPer']")
        self.recruiter_franchise_margin_input: Locator = self.dialog.locator("input[name='recBranchPer']")
        self.noida_margin_input: Locator = self.dialog.locator("input[name='homeBranchPerA']")
        self.bhubaneswar_margin_input: Locator = self.dialog.locator("input[name='homeBranchPerB']")

        # Checkboxes (click .p-checkbox-box since input is inside .p-hidden-accessible)
        self.discount_checkbox: Locator = self._checkbox_box("is_Discount")
        self.w2_checkbox: Locator = self._checkbox_box("is_W2")
        self.pv_referral_checkbox: Locator = self._checkbox_box("pV_Referal")
        self.sv_referral_checkbox: Locator = self._checkbox_box("sV_Referals")
        self.both_referral_checkbox: Locator = self._checkbox_box("both")
        self.dont_create_new_po_checkbox: Locator = self._checkbox_box("changeDirect")

        # Action buttons
        self.history_button: Locator = self.dialog.locator("button:has(span.pi-history)")
        self.see_details_button: Locator = self.dialog.get_by_role("button", name="see details", exact=True)
        self.save_and_next_button: Locator = self.dialog.get_by_role("button", name="SAVE & NEXT", exact=True)
        self.next_button: Locator = self.dialog.get_by_role("button", name="NEXT", exact=True)
        self.previous_button: Locator = self.dialog.get_by_role("button", name="PREVIOUS", exact=True)

        # Step 4: Sub Vendor Information inputs & dropdowns
        self.sub_vendor_input: Locator = self.dialog.locator("input[name='sub_Vendor_Company']")
        self.sub_vendor_contact_person_input: Locator = self.dialog.locator("input[name='sub_Vendor_Contact_Person']")
        self.sub_vendor_email_input: Locator = self.dialog.locator("input[name='sub_Vendor_Contact_Person_Email']")
        self.sub_vendor_phone_input: Locator = self.dialog.locator("input[name='sub_Vendor_Contact_Person_Phone']")
        self.sub_vendor_ext_input: Locator = self.dialog.locator("input[name='sub_Vendor_Contact_Person_Ext']")
        self.sub_vendor_cell_input: Locator = self.dialog.locator("input[name='sub_Vendor_Contact_Person_CellNo']")
        self.sub_vendor_billing_cycle_dropdown: Locator = (
            self.dialog.locator("div.field")
            .filter(has=self.dialog.locator("label[for='sub_Vendor_Billing_Cycle']"))
            .locator(".p-dropdown")
        )
        self.sub_vendor_payment_term_dropdown: Locator = (
            self.dialog.locator("div.field")
            .filter(has=self.dialog.locator("label[for='sub_Vendor_Payment_Term']"))
            .locator(".p-dropdown")
        )

    def _checkbox_box(self, input_name: str) -> Locator:
        return (
            self.dialog.locator("div.field")
            .filter(has=self.dialog.locator(f"input[name='{input_name}']"))
            .locator(".p-checkbox-box")
        )

    def _log(self, msg: str):
        if self.logger:
            self.logger.info(msg)

    @allure.step("Wait for Edit Purchase Order modal to be visible")
    def wait_for_open(self):
        expect(self.dialog).to_be_visible(timeout=15000)
        self._log("Edit Purchase Order modal opened")

    def get_active_step_title(self) -> str:
        return self.current_step.inner_text().strip()

    def get_buying_rate(self) -> str:
        return self.buying_rate_input.input_value().strip()

    @allure.step("Update Buying Rate to {rate}")
    def set_buying_rate(self, rate: str):
        self.buying_rate_input.fill(rate)
        self.buying_rate_input.press("Tab")
        self._log(f"Set Buying Rate: {rate}")

    @allure.step("Update Submission Rate to {rate}")
    def set_submission_rate(self, rate: str):
        self.submission_rate_input.fill(rate)
        self._log(f"Set Submission Rate: {rate}")

    @allure.step("Toggle 'Don't Create New PO' checkbox (checked={checked})")
    def set_dont_create_new_po(self, checked: bool = True):
        checkbox_input = self.dialog.locator("input[name='changeDirect']")
        if checkbox_input.count() == 0:
            self._log("'Don't Create New PO' checkbox is not present in DOM; skipping")
            return
        is_checked = checkbox_input.is_checked()
        if is_checked != checked:
            self.dont_create_new_po_checkbox.click()
            self._log(f"Set 'Don't Create New PO' to {checked}")

    @allure.step("Click SAVE & NEXT")
    def click_save_and_next(self):
        self.save_and_next_button.click()
        self.page.wait_for_load_state("networkidle")
        self._log("Clicked SAVE & NEXT")

    @allure.step("Click NEXT")
    def click_next(self):
        self.next_button.click()
        self._log("Clicked NEXT")

    @allure.step("Click PREVIOUS")
    def click_previous(self):
        self.previous_button.click()
        self._log("Clicked PREVIOUS")

    @allure.step("Navigate stepper to '{target_step_title}'")
    def go_to_step(self, target_step_title: str, max_steps: int = 6):
        for _ in range(max_steps):
            if self.get_active_step_title() == target_step_title:
                self._log(f"Reached step: {target_step_title}")
                return
            self.click_next()
        raise AssertionError(
            f"Could not reach step '{target_step_title}'; current step is '{self.get_active_step_title()}'"
        )

    @allure.step("Select Sub Vendor '{option_text}'")
    def select_sub_vendor(self, search_text: str, option_text: str):
        self.auto_suggest_select(self.sub_vendor_input, search_text, option_text)

    @allure.step("Select Sub Vendor Billing Cycle '{cycle}'")
    def select_billing_cycle(self, cycle: str):
        self.dropdown_select(self.sub_vendor_billing_cycle_dropdown, cycle)

    @allure.step("Select Sub Vendor Payment Term '{term}'")
    def select_payment_term(self, term: str):
        self.dropdown_select(self.sub_vendor_payment_term_dropdown, term)

    @allure.step("Close Edit Purchase Order modal")
    def close(self):
        self.close_button.click()
        expect(self.dialog).to_be_hidden()
        self._log("Closed Edit Purchase Order modal")
