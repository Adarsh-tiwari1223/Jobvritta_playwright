import allure
import pytest
from playwright.sync_api import expect
from workflows.Admin.purchase_workflow import PurchaseOrderWorkflow


@allure.feature("Purchase Orders")
@allure.story("Filter showPurchase table by Status = Joined (Admin only)")
@pytest.mark.admin
@pytest.mark.smoke
def test_filter_joined_purchase_records(page, logger):
    wf = PurchaseOrderWorkflow(page, logger)
    wf.login_as_admin()
    wf.open_purchase_list()

    statuses = wf.filter_joined_records()
    logger.info(f"Filtered Joined rows count: {len(statuses)}")
    assert len(statuses) > 0, "Expected at least one record with Status = Joined"

    non_joined = [s for s in statuses if s != wf.default_status]
    assert not non_joined, f"Found non-Joined records after filtering: {set(non_joined)}"


@allure.feature("Purchase Orders")
@allure.story("Open Edit Purchase Order modal from Joined Consultant Name")
@pytest.mark.admin
@pytest.mark.smoke
def test_open_edit_po_modal_for_joined_record(page, logger):
    wf = PurchaseOrderWorkflow(page, logger)
    wf.login_as_admin()
    wf.open_purchase_list()
    wf.filter_joined_records()

    _, modal = wf.open_first_joined_modal()
    assert modal.get_active_step_title() == wf.step1_title
    expect(modal.buying_rate_input).to_be_visible()
    expect(modal.submission_rate_input).to_be_visible()
    expect(modal.save_and_next_button).to_be_visible()
    expect(modal.next_button).to_be_visible()
    modal.close()


@allure.feature("Purchase Orders")
@allure.story("Navigate to Stepper 4 (Sub Vendor Information) in Edit PO modal")
@pytest.mark.admin
@pytest.mark.smoke
def test_navigate_to_step4_sub_vendor_info(page, logger):
    wf = PurchaseOrderWorkflow(page, logger)
    wf.login_as_admin()
    wf.open_purchase_list()
    wf.filter_joined_records()

    _, modal = wf.open_first_joined_modal()
    modal.go_to_step(wf.step4_title)

    assert modal.get_active_step_title() == wf.step4_title
    expect(modal.sub_vendor_input).to_be_visible()
    expect(modal.sub_vendor_contact_person_input).to_be_visible()
    expect(modal.sub_vendor_email_input).to_be_visible()
    expect(modal.previous_button).to_be_visible()
    expect(modal.save_and_next_button).to_be_visible()
    modal.close()


@allure.feature("Purchase Orders")
@allure.story("Edit PO Step 1 ends old PO and creates new PO, verified via Consultant Name filter")
@pytest.mark.admin
@pytest.mark.regression
def test_edit_po_step1_ends_old_and_creates_new(page, logger):
    wf = PurchaseOrderWorkflow(page, logger)
    wf.login_as_admin()
    wf.open_purchase_list()
    wf.filter_joined_records()

    consultant_name, modal = wf.open_first_joined_modal()
    wf.edit_step1_buying_rate(modal, dont_create_new_po=False)

    counts = wf.get_consultant_status_counts(consultant_name)
    assert counts[wf.ended_status] >= 1, (
        f"Expected old PO with Status '{wf.ended_status}' for '{consultant_name}', got: {counts['statuses']}"
    )
    assert counts[wf.default_status] >= 1, (
        f"Expected new PO with Status '{wf.default_status}' for '{consultant_name}', got: {counts['statuses']}"
    )


@allure.feature("Purchase Orders")
@allure.story("10-min cooldown period updates PO in place without creating a new PO")
@pytest.mark.admin
@pytest.mark.regression
def test_po_cooldown_period_updates_without_creating_new(page, logger):
    wf = PurchaseOrderWorkflow(page, logger)
    wf.login_as_admin()
    wf.open_purchase_list()
    wf.filter_joined_records()

    # 1. First edit: ends old PO, creates new PO, starts 10-min cooldown
    consultant_name, modal = wf.open_first_joined_modal()
    first_rate = wf.edit_step1_buying_rate(modal, dont_create_new_po=False)

    counts_after_first = wf.get_consultant_status_counts(consultant_name)
    assert counts_after_first[wf.ended_status] >= 1
    assert counts_after_first[wf.default_status] >= 1

    # 2. Second edit within 10-min cooldown: updates in place without creating a new PO
    modal = wf.open_joined_modal_for_consultant(consultant_name)
    cooldown_rate = str(int(float(first_rate)) + 1)
    wf.edit_step1_buying_rate(modal, new_rate=cooldown_rate)

    counts_after_cooldown = wf.get_consultant_status_counts(consultant_name)
    assert counts_after_cooldown[wf.ended_status] == counts_after_first[wf.ended_status], (
        f"Cooldown edit should not end another PO: expected {counts_after_first[wf.ended_status]}, "
        f"got {counts_after_cooldown[wf.ended_status]}"
    )
    assert counts_after_cooldown[wf.default_status] == counts_after_first[wf.default_status], (
        f"Cooldown edit should not create a new PO: expected {counts_after_first[wf.default_status]}, "
        f"got {counts_after_cooldown[wf.default_status]}"
    )

    updated_b_rate = wf.get_joined_buying_rate(consultant_name)
    logger.info(f"Updated B Rate in table after cooldown edit: {updated_b_rate}")
    assert cooldown_rate in updated_b_rate, (
        f"Expected B Rate to contain '{cooldown_rate}', got '{updated_b_rate}'"
    )


@allure.feature("Purchase Orders")
@allure.story("After 10-min cooldown expires, editing PO ends previous PO and creates a new PO")
@pytest.mark.admin
@pytest.mark.regression
@pytest.mark.slow
def test_po_after_cooldown_creates_new_and_ends_previous(page, logger):
    wf = PurchaseOrderWorkflow(page, logger)
    wf.login_as_admin()
    wf.open_purchase_list()
    wf.filter_joined_records()

    # 1. First edit: ends old PO, creates new PO, starts 10-min cooldown
    consultant_name, modal = wf.open_first_joined_modal()
    first_rate = wf.edit_step1_buying_rate(modal, dont_create_new_po=False)
    counts_after_first = wf.get_consultant_status_counts(consultant_name)

    # 2. Wait for 10-min cooldown to expire
    wf.wait_for_cooldown_expiry()

    # 3. Edit after cooldown expires: must end previous PO and create a new Joined PO
    modal = wf.open_joined_modal_for_consultant(consultant_name)
    post_cooldown_rate = str(int(float(first_rate)) + 1)
    wf.edit_step1_buying_rate(modal, new_rate=post_cooldown_rate, dont_create_new_po=False)

    counts_after_expiry = wf.get_consultant_status_counts(consultant_name)
    assert counts_after_expiry[wf.ended_status] == counts_after_first[wf.ended_status] + 1, (
        f"Expected previous PO to end after cooldown: expected {counts_after_first[wf.ended_status] + 1}, "
        f"got {counts_after_expiry[wf.ended_status]}"
    )
    assert counts_after_expiry[wf.default_status] == counts_after_first[wf.default_status], (
        f"Expected 1 new Joined PO replacing previous: expected {counts_after_first[wf.default_status]}, "
        f"got {counts_after_expiry[wf.default_status]}"
    )

    updated_b_rate = wf.get_joined_buying_rate(consultant_name)
    logger.info(f"Updated B Rate in table after post-cooldown edit: {updated_b_rate}")
    assert post_cooldown_rate in updated_b_rate, (
        f"Expected B Rate to contain '{post_cooldown_rate}', got '{updated_b_rate}'"
    )
