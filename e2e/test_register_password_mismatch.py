"""
Test Case #201 / Task #214 - Register Page Password and confirm password do not match

Flow:
1. Navigate to the registration page
2. Fill all fields with valid data
3. Enter different values in Password and Confirm password fields
4. Click the Create account button
5. Verify the form does not submit
6. Verify "Passwords do not match" is displayed on the confirm password field
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


FIRST_NAME = "Ada"
LAST_NAME = "Lovelace"
EMAIL = "password.mismatch@example.com"
PHONE_NUMBER = "05555555555"
PASSWORD = "Test@1234"
CONFIRM_PASSWORD = "Different@5678"
EXPECTED_CONFIRM_ERROR = "Passwords do not match"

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
XPATH_REGISTER_FORM = "//*[.//input[@id='firstName'] and .//input[@id='confirm']]"
XPATH_CONFIRM_ERROR = (
    "//label[normalize-space()='Confirm password']"
    "/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_VISIBLE_REGISTER_ERRORS = (
    "//form//*[contains(@class,'text-red') or @role='alert']"
)
XPATH_SUCCESS_TOAST = (
    "//*[contains(normalize-space(), 'Account created') "
    "or contains(normalize-space(), 'Welcome')]"
)


class TestRegisterPasswordMismatch:
    """
    Test Case #201 - Register Page Password and confirm password do not match

    Azure DevOps Steps:
      Step 1 -> open_register_page
      Step 2 -> fill all fields with valid data
      Step 3 -> use mismatched password values
      Step 4 -> click Create account
      Step 5 -> assert form does not submit
      Step 6 -> assert confirm password validation error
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
    # Step 2/3: Fill valid fields with mismatched passwords
    # ------------------------------------------------------------------
    def fill_valid_data_with_password_mismatch(self, driver):
        self.fill_field(driver, XPATH_FIRST_NAME_INPUT, FIRST_NAME)
        self.fill_field(driver, XPATH_LAST_NAME_INPUT, LAST_NAME)
        self.fill_field(driver, XPATH_EMAIL_INPUT, EMAIL)
        self.fill_field(driver, XPATH_PHONE_INPUT, PHONE_NUMBER)
        self.fill_field(driver, XPATH_PASSWORD_INPUT, PASSWORD)
        self.fill_field(driver, XPATH_CONFIRM_INPUT, CONFIRM_PASSWORD)

        phone_value = driver.find_element(By.XPATH, XPATH_PHONE_INPUT).get_attribute(
            "value"
        )

        assert phone_value == "0555 555 5555", (
            f"Phone number was not formatted as expected. Got: '{phone_value}'"
        )

        print("[STEP 2] All required fields are filled with valid data")
        print("[STEP 3] Password and Confirm password values are different")

    # ------------------------------------------------------------------
    # Test Case #201 / Task #214
    # ------------------------------------------------------------------
    def test_register_with_mismatched_passwords_is_rejected(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)

        self.open_register_page(driver, frontend_url)
        initial_url = driver.current_url

        self.fill_valid_data_with_password_mismatch(driver)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_CREATE_ACCOUNT_BUTTON))
        )

        self.scroll_to_element(driver, submit_button)
        submit_button.click()
        print("[STEP 4] Create account button clicked")

        confirm_error = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CONFIRM_ERROR))
        )
        error_text = confirm_error.text.strip()

        assert error_text == EXPECTED_CONFIRM_ERROR, (
            f"Expected confirm password error '{EXPECTED_CONFIRM_ERROR}', "
            f"got '{error_text}'"
        )

        visible_errors = [
            error.text.strip()
            for error in driver.find_elements(By.XPATH, XPATH_VISIBLE_REGISTER_ERRORS)
            if error.is_displayed() and error.text.strip()
        ]

        assert visible_errors == [EXPECTED_CONFIRM_ERROR], (
            "Only confirm password mismatch error should be visible. "
            f"Visible errors: {visible_errors}"
        )

        assert "/register" in driver.current_url, (
            "User should remain on register page after mismatched passwords, "
            f"but navigated to: {driver.current_url}"
        )

        assert driver.current_url.rstrip("/") == initial_url.rstrip("/"), (
            "Register URL changed after password mismatch submit. "
            f"Before: {initial_url}, after: {driver.current_url}"
        )

        register_form = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_REGISTER_FORM))
        )

        assert register_form.is_displayed(), (
            "Register form should remain visible after password mismatch validation."
        )

        success_messages = [
            message.text.strip()
            for message in driver.find_elements(By.XPATH, XPATH_SUCCESS_TOAST)
            if message.is_displayed() and message.text.strip()
        ]

        assert success_messages == [], (
            "Account creation success UI appeared even though passwords did not match. "
            f"Messages: {success_messages}"
        )

        print("[STEP 5] Form did not submit and user stayed on register page")
        print(f"[STEP 6] Confirm password error displayed: '{error_text}'")
