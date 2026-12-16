import allure
import pytest
from pages.login.login_page import LoginPage
from pages.modules.modules_page import ModulesPage


@allure.feature("ModulesPage Module")
@allure.story("Navigate to ModulesPage and verify surface load")
@pytest.mark.smoke
def test_navigate_modules(page, credentials, logger):
    page.goto("/login")
    page.wait_for_load_state("networkidle")

    login_page = LoginPage(page)
    admin = credentials['users']['admin']
    secret = credentials['secret']['password']
    login_page.login(admin['username'], admin['password'])
    page.wait_for_timeout(2000)
    login_page.submit_secret(secret)
    page.wait_for_load_state("networkidle")

    module_page = ModulesPage(page, logger)
    module_page.navigate()
    logger.info("Successfully navigated to ModulesPage")
