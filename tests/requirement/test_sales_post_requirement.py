import allure
import pytest
from core.config.settings import SALES_USERS, get_user
from testdata.dynamic.requirement_posting_data import TestData
from workflows.Admin.user_management_workflow import AdminUserWorkflow
from workflows.Sales_side_workflow.sales_requirement_workflow import SalesRequirementWorkflow


@allure.feature("Sales Requirement Posting")
@allure.story("Smoke - Post single requirement")
@pytest.mark.smoke
@pytest.mark.sales
def test_sales_post_requirement(page, logger):
    wf = SalesRequirementWorkflow(page, logger)
    results = wf.post_multiple_requirements(count=1, user_name="anil")
    assert len(results) == 1
    assert "success" in results[0]["toast"].lower(), f"Unexpected toast: {results[0]['toast']}"


@allure.feature("Sales Requirement Posting")
@allure.story("Regression - Post multiple requirements")
@pytest.mark.regression
@pytest.mark.sales
def test_sales_post_multiple_requirements(page, logger):
    wf = SalesRequirementWorkflow(page, logger)
    results = wf.post_multiple_requirements(count=3, user_name="anil")
    assert len(results) == 3
    for res in results:
        assert "success" in res["toast"].lower(), f"Unexpected toast: {res['toast']}"


@allure.feature("Sales Requirement Posting")
@allure.story("Post requirement and allocate recruiter via Req.ID modal")
@pytest.mark.regression
@pytest.mark.sales
def test_sales_post_and_allocate_recruiter(page, logger):
    wf = SalesRequirementWorkflow(page, logger)
    wf.login_as_sales(user_name="anil")
    try:
        wf.open_sales_my_requirements()
        posted = wf.post_single_requirement()
        assert "success" in posted["toast"].lower(), f"Unexpected toast: {posted['toast']}"
        assert posted["req_id"], "Expected Req.ID for posted requirement"

        # Reassign / allocate a recruiter from the Allocate Requirment modal
        wf.allocate_recruiters(posted["req_id"], ["Abhishek"])
    finally:
        wf.logout()


@allure.feature("Sales Requirement Posting")
@allure.story("Login as Nitin Shukla, add new requirement, and logout")
@pytest.mark.smoke
@pytest.mark.sales
def test_nitin_post_requirement_and_logout(page, logger):
    # Ensure Nitin has no stale active session via Admin /users Make Logout
    nitin_email = get_user("sales", "nitin")["username"]
    assert nitin_email, "Missing NITIN_USERNAME in .env"
    AdminUserWorkflow(page, logger).force_logout_user(nitin_email)

    wf = SalesRequirementWorkflow(page, logger)
    results = wf.post_multiple_requirements(count=1, user_name="nitin")
    assert len(results) == 1
    assert "success" in results[0]["toast"].lower(), f"Unexpected toast: {results[0]['toast']}"
    assert "/login" in page.url, f"Expected redirect to /login after logout, got: {page.url}"


@allure.feature("Sales Requirement Posting")
@allure.story("Post requirement and publish publicly to Talent Connect")
@pytest.mark.regression
@pytest.mark.sales
def test_sales_post_and_publish_publicly(page, logger):
    wf = SalesRequirementWorkflow(page, logger)
    wf.login_as_sales()
    try:
        wf.open_sales_my_requirements()
        posted = wf.post_single_requirement()
        assert "success" in posted["toast"].lower(), f"Unexpected post toast: {posted['toast']}"

        published = wf.publish_requirement_publicly(
            posted["data"]["job_title"],
            description=posted["data"]["job_description"],
            public_details=TestData.generate_public_listing_data(),
        )
        assert published["req_id"].isdigit(), f"Expected numeric Req.ID, got: {published['req_id']}"
        assert published["public_title"] == posted["data"]["job_title"]
        assert published["toast"], "Expected confirmation toast after publishing requirement publicly"
    finally:
        wf.logout()


@allure.feature("Sales Requirement Posting")
@allure.story("Each Sales user posts 2 requirements and publishes each publicly")
@pytest.mark.regression
@pytest.mark.sales
@pytest.mark.parametrize("sales_user_key", list(SALES_USERS.keys()))
def test_every_sales_post_and_publish_two_requirements(page, logger, sales_user_key):
    wf = SalesRequirementWorkflow(page, logger)
    results = wf.post_and_publish_requirements(count=2, user_name=sales_user_key)
    assert len(results) == 2
    for item in results:
        assert "success" in item["posted"]["toast"].lower(), (
            f"Unexpected post toast for {sales_user_key}: {item['posted']['toast']}"
        )
        assert item["published"]["req_id"] == item["posted"]["req_id"]
        assert item["published"]["toast"], (
            f"Expected confirmation toast after publishing requirement for {sales_user_key}"
        )


@allure.feature("Sales Requirement Posting")
@allure.story("Publish an existing requirement publicly to Talent Connect")
@pytest.mark.smoke
@pytest.mark.sales
def test_publish_existing_requirement(page, logger):
    wf = SalesRequirementWorkflow(page, logger)
    published = wf.publish_existing_requirement()
    assert published["req_id"].isdigit(), f"Expected numeric Req.ID, got: {published['req_id']}"
    assert published["toast"], "Expected confirmation toast after publishing existing requirement"


@allure.feature("Sales Requirement Posting")
@allure.story("Login as Shwetabh, create requirement with professional JD, publish publicly, and logout")
@pytest.mark.smoke
@pytest.mark.sales
def test_shwetabh_post_and_publish_publicly(page, logger):
    wf = SalesRequirementWorkflow(page, logger)
    wf.login_as_sales(user_name="shwetabh")
    try:
        wf.open_sales_my_requirements()
        posted = wf.post_single_requirement()
        assert "success" in posted["toast"].lower(), f"Unexpected post toast: {posted['toast']}"

        published = wf.publish_requirement_publicly(
            posted["data"]["job_title"],
            description=posted["data"]["job_description"],
            public_details=TestData.generate_public_listing_data(),
        )
        assert published["req_id"].isdigit(), f"Expected numeric Req.ID, got: {published['req_id']}"
        assert published["public_title"] == posted["data"]["job_title"]
        assert published["toast"], "Expected confirmation toast after publishing requirement publicly"
    finally:
        wf.logout()


@allure.feature("Sales Requirement Posting")
@allure.story("Each Sales user posts 2 requirements and publishes each publicly")
@pytest.mark.regression
@pytest.mark.sales
@pytest.mark.parametrize("sales_user_key", list(SALES_USERS.keys()))
def test_every_sales_post_and_publish_two_requirements(page, logger, sales_user_key):
    wf = SalesRequirementWorkflow(page, logger)
    results = wf.post_and_publish_requirements(count=2, user_name=sales_user_key)
    assert len(results) == 2
    for item in results:
        assert "success" in item["posted"]["toast"].lower(), (
            f"Unexpected post toast for {sales_user_key}: {item['posted']['toast']}"
        )
        assert item["published"]["req_id"] == item["posted"]["req_id"]
        assert item["published"]["toast"], (
            f"Expected confirmation toast after publishing requirement for {sales_user_key}"
        )


@allure.feature("Sales Requirement Posting")
@allure.story("Publish an existing requirement publicly to Talent Connect")
@pytest.mark.smoke
@pytest.mark.sales
def test_publish_existing_requirement(page, logger):
    wf = SalesRequirementWorkflow(page, logger)
    published = wf.publish_existing_requirement()
    assert published["req_id"].isdigit(), f"Expected numeric Req.ID, got: {published['req_id']}"
    assert published["toast"], "Expected confirmation toast after publishing existing requirement"
