import pytest
import allure

from pages.sauce_demo_page import SauceDemoPage
from testdata.test_data import TestData
from playwright.sync_api import expect
from utils.yaml_reader import YMLReader

messages = YMLReader.read_yaml('messages.yml')

def test_sauce_demo_login(page, url):
    """Login to Sauce Demo using standard_user / secret_sauce and verify inventory loads.

    Uses the SauceDemoPage page object and TestData constants. Adds Allure steps and
    attaches screenshots at key points.
    """
    sauce = SauceDemoPage(page)

    with allure.step("Navigate to Sauce Demo"):
        sauce.navigate(url('SAUCE_DEMO_URL'))

    with allure.step("Submit login form"):
        sauce.login(TestData.SAUCE_USERNAME, TestData.SAUCE_PASSWORD)

    with allure.step("Verify inventory is visible"):
        try:
            #assert sauce.is_inventory_visible(), "Inventory list should be visible after successful login"
            #expect(sauce.is_inventory_visible()).to_be(True)
            expect(sauce.inventory_list).to_be_visible()
        except AssertionError:
            # Capture screenshot only on failure
            allure.attach(page.screenshot(), "Failure Screenshot", allure.attachment_type.PNG)
            raise

def test_sauce_demo_incorrect_password(page, url):
    """Attempt to login with an incorrect password and verify error message is displayed."""
    sauce = SauceDemoPage(page)

    with allure.step("Navigate to Sauce Demo"):
        sauce.navigate(url('SAUCE_DEMO_URL'))

    with allure.step("Submit login form with incorrect password"):
        sauce.login(TestData.SAUCE_USERNAME, "wrong_password")

    with allure.step("Verify error message is displayed"):
        try:
            #expect(sauce.get_error_text()).to_have_text(str(messages["invalid_login"]["error"]))
            expect(sauce.error_container).to_have_text(messages["invalid_login"]["error"])
        except AssertionError:
            allure.attach(page.screenshot(), "Failure Screenshot", allure.attachment_type.PNG)
            raise

def test_sauce_demo_incorrect_username(page, url):
    """Attempt to login with an incorrect username and verify error message is displayed."""
    sauce = SauceDemoPage(page)

    with allure.step("Navigate to Sauce Demo"):
        sauce.navigate(url('SAUCE_DEMO_URL'))

    with allure.step("Submit login form with incorrect username"):
        sauce.login("wrong_user", TestData.SAUCE_PASSWORD)

    with allure.step("Verify error message is displayed"):
        try:
            #expect(sauce.get_error_text()).to_have_text(str(messages["invalid_login"]["error"]))
            expect(sauce.error_container).to_have_text(messages["invalid_login"]["error"])
        except AssertionError:
            allure.attach(page.screenshot(), "Failure Screenshot", allure.attachment_type.PNG)
            raise
