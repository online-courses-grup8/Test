"""
Test Case #202 / Task #213 - Registration with an already registered email address

Flow:
1. Navigate to the registration page
2. Fill all fields with valid data using an already registered email
3. Click the Create account button
4. Verify a duplicate email error is displayed
5. Verify the user remains on the registration page
"""

import os

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


FIRST_NAME = "Ada"
LAST_NAME = "Lovelace"
REGISTERED_EMAIL = os.environ.get("REGISTERED_EMAIL", "ozrdursun@gmail.com")
PHONE_NUMBER = "05559998877"
PASSWORD = "Test@1234"

XPATH_FIRST_NAME_INPUT = "//input[@id='firstName']"
XPATH_LAST_NAME_INPUT = "//input[@id='lastName']"
XPATH_EMAIL_INPUT = "//input[@id='email']"
XPATH_PHONE_INPUT = "//input[@id='phoneNumber']"
XPATH_PASSWORD_INPUT = "//input[@id='password']"
XPATH_CONFIRM_INPUT = "//input[@id='confirm']"
XPATH_CREATE_ACCOUNT_BUTTON = (
    "//main//button[@type='submit' and "
    "contains(normalize-space(), 'Create account')]"
)
XPATH_REGISTER_FORM = "//*[.//input[@id='firstName'] and .//input[@id='email']]"
XPATH_EMAIL_ERROR = (
    "//label[normalize-space()='Email address']"
    "/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_GLOBAL_ERROR = "//form//*[@role='alert']"
XPATH_VISIBLE_REGISTER_ERRORS = (
    "//form//*[contains(@class,'text-red') or @role='alert']"
)
XPATH_SUCCESS_TOAST = (
    "//*[contains(normalize-space(), 'Account created') "
    "or contains(normalize-space(), 'Welcome')]"
)


class TestRegisterDuplicateEmail:
    """
    Test Case #202 - Registration with an already registered email address

    Azure DevOps Steps:
      Step 1 -> open_register_page
      Step 2 -> fill valid data with an already registered email
      Step 3 -> click Create account
      Step 4 -> assert duplicate email error
      Step 5 -> assert URL still contains /register
    """

    # ------------------------------------------------------------------
    # Helper: Build frontend URL
    # ------------------------------------------------------------------
    def url_for(self, frontend_url, path):
        return frontend_url.rstrip("/") + path

    # ------------------------------------------------------------------
    # Helper: Scroll to element
    # ------------------------------------------------------------------
    def scroll_to_element(self, driver, element):
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            element,
        )

    # ------------------------------------------------------------------
    # Helper: Fill input by XPath
    # ------------------------------------------------------------------
    def fill_field(self, driver, xpath, value):
        field = driver.find_element(By.XPATH, xpath)
        self.scroll_to_element(driver, field)
        field.clear()
        field.send_keys(value)

    # ------------------------------------------------------------------
    # Step 1: Navigate to registration page
    # ------------------------------------------------------------------
    def open_register_page(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        register_url = self.url_for(frontend_url, "/register")

        driver.get(frontend_url.rstrip("/"))
        driver.delete_all_cookies()
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")

        driver.get(register_url)
        print(f"\n[STEP 1] Register page opened: {register_url}")

        wait.until(EC.url_contains("/register"))

        assert "404" not in driver.title, (
            f"404 error on register page. URL: {driver.current_url}"
        )

        first_name_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_FIRST_NAME_INPUT))
        )

        assert first_name_input.is_displayed(), (
            "First name input is not visible on register page"
        )

        print("[STEP 1] Register form is visible")

    # ------------------------------------------------------------------
    # Step 2: Fill valid data with already registered email
    # ------------------------------------------------------------------
    def fill_valid_data_with_registered_email(self, driver):
        self.fill_field(driver, XPATH_FIRST_NAME_INPUT, FIRST_NAME)
        self.fill_field(driver, XPATH_LAST_NAME_INPUT, LAST_NAME)
        self.fill_field(driver, XPATH_EMAIL_INPUT, REGISTERED_EMAIL)
        self.fill_field(driver, XPATH_PHONE_INPUT, PHONE_NUMBER)
        self.fill_field(driver, XPATH_PASSWORD_INPUT, PASSWORD)
        self.fill_field(driver, XPATH_CONFIRM_INPUT, PASSWORD)

        phone_value = driver.find_element(By.XPATH, XPATH_PHONE_INPUT).get_attribute(
            "value"
        )

        assert phone_value == "0555 999 8877", (
            f"Phone number was not formatted as expected. Got: '{phone_value}'"
        )

        print("[STEP 2] All required fields are filled with valid data")
        print(f"[STEP 2] Already registered email entered: {REGISTERED_EMAIL}")

    # ------------------------------------------------------------------
    # Helper: Assert duplicate email error text
    # ------------------------------------------------------------------
    def assert_duplicate_email_error(self, error_texts):
        assert error_texts, (
            "Expected a duplicate email validation error, but no error was displayed."
        )

        combined_error = " ".join(error_texts).lower()

        assert "email" in combined_error, (
            f"Expected duplicate email error to mention email. Errors: {error_texts}"
        )

        assert (
            "already" in combined_error
            or "exist" in combined_error
            or "registered" in combined_error
            or "taken" in combined_error
            or "account" in combined_error
        ), f"Expected duplicate-registration wording. Errors: {error_texts}"

    # ------------------------------------------------------------------
    # Test Case #202 / Task #213
    # ------------------------------------------------------------------
    def test_register_with_already_registered_email_is_rejected(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 30)

        self.open_register_page(driver, frontend_url)
        initial_url = driver.current_url

        self.fill_valid_data_with_registered_email(driver)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_CREATE_ACCOUNT_BUTTON))
        )

        self.scroll_to_element(driver, submit_button)
        submit_button.click()
        print("[STEP 3] Create account button clicked")

        wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_VISIBLE_REGISTER_ERRORS))
        )

        visible_errors = [
            error.text.strip()
            for error in driver.find_elements(By.XPATH, XPATH_VISIBLE_REGISTER_ERRORS)
            if error.is_displayed() and error.text.strip()
        ]

        email_errors = [
            error.text.strip()
            for error in driver.find_elements(By.XPATH, XPATH_EMAIL_ERROR)
            if error.is_displayed() and error.text.strip()
        ]
        global_errors = [
            error.text.strip()
            for error in driver.find_elements(By.XPATH, XPATH_GLOBAL_ERROR)
            if error.is_displayed() and error.text.strip()
        ]

        duplicate_errors = email_errors or global_errors or visible_errors
        self.assert_duplicate_email_error(duplicate_errors)

        assert "/register" in driver.current_url, (
            "User should remain on register page after duplicate email, "
            f"but navigated to: {driver.current_url}"
        )

        assert driver.current_url.rstrip("/") == initial_url.rstrip("/"), (
            "Register URL changed after duplicate email submit. "
            f"Before: {initial_url}, after: {driver.current_url}"
        )

        register_form = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_REGISTER_FORM))
        )

        assert register_form.is_displayed(), (
            "Register form should remain visible after duplicate email validation."
        )

        success_messages = [
            message.text.strip()
            for message in driver.find_elements(By.XPATH, XPATH_SUCCESS_TOAST)
            if message.is_displayed() and message.text.strip()
        ]

        assert success_messages == [], (
            "Account creation success UI appeared even though email already exists. "
            f"Messages: {success_messages}"
        )

        print(f"[STEP 4] Duplicate email error displayed: {duplicate_errors}")
        print(f"[STEP 5] User remains on register page: {driver.current_url}")
