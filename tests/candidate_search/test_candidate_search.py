import allure
import pytest
from pages.login.login_page import LoginPage
from pages.candidate_search.candidate_search_page import CandidateSearchPage


@allure.feature("CandidateSearchPage Module")
@allure.story("Navigate to CandidateSearchPage and verify surface load")
@pytest.mark.smoke
def test_navigate_candidate_search(page, credentials, logger):
    page.goto("/login")
    page.wait_for_load_state("networkidle")

    login_page = LoginPage(page)
    admin = credentials['users']['admin']
    secret = credentials['secret']['password']
    login_page.login(admin['username'], admin['password'])
    page.wait_for_timeout(2000)
    login_page.submit_secret(secret)
    page.wait_for_load_state("networkidle")

    module_page = CandidateSearchPage(page, logger)
    module_page.navigate()
    logger.info("Successfully navigated to CandidateSearchPage")
