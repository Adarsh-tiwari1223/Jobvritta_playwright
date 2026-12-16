import allure
import pytest
from pages.login.login_page import LoginPage
from pages.invoices.invoices_page import InvoicesPage


@allure.feature("InvoicesPage Module")
@allure.story("Navigate to InvoicesPage and verify surface load")
@pytest.mark.smoke
def test_navigate_invoices(page, credentials, logger):
    page.goto("/login")
    page.wait_for_load_state("networkidle")

    login_page = LoginPage(page)
    admin = credentials['users']['admin']
    secret = credentials['secret']['password']
    login_page.login(admin['username'], admin['password'])
    page.wait_for_timeout(2000)
    login_page.submit_secret(secret)
    page.wait_for_load_state("networkidle")

    module_page = InvoicesPage(page, logger)
    module_page.navigate()
    logger.info("Successfully navigated to InvoicesPage")
