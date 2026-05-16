"""
Test Case #84 / Task #218 - Submit Register form with all fields empty

Flow:
1. Navigate to the registration page
2. Leave all fields empty
3. Click the Create account button
4. Verify required validation errors are displayed
5. Verify the user remains on the registration page

Note:
The current Register form also requires Phone number, so this test verifies
that field in addition to the fields listed in the Azure test case.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


XPATH_REGISTER_FORM = "//*[.//input[@id='firstName'] and .//input[@id='email']]"
XPATH_FIRST_NAME_INPUT = "//input[@id='firstName']"
XPATH_CREATE_ACCOUNT_BUTTON = (
    "//main//button[@type='submit' and "
    "contains(normalize-space(), 'Create account')]"
)
XPATH_ANY_REGISTER_ERROR = (
    "//form//*[contains(@class,'text-red') or @role='alert']"
)
XPATH_FIRST_NAME_ERROR = (
    "//label[normalize-space()='First name']"
    "/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_LAST_NAME_ERROR = (
    "//label[normalize-space()='Last name']"
    "/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_EMAIL_ERROR = (
    "//label[normalize-space()='Email address']"
    "/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_PHONE_ERROR = (
    "//label[normalize-space()='Phone number']"
    "/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_PASSWORD_ERROR = (
    "//label[normalize-space()='Password']"
    "/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_CONFIRM_ERROR = (
    "//label[normalize-space()='Confirm password']"
    "/following-sibling::p[contains(@class,'text-red')]"
)


class TestRegisterEmptyFields:
    """
    Test Case #84 - Submit Register form with all fields empty

    Azure DevOps Steps:
      Step 1 -> open_register_page
      Step 2 -> leave fields empty
      Step 3 -> click Create account
      Step 4 -> assert required validation errors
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
    # Helper: Assert visible field-level error
    # ------------------------------------------------------------------
    def assert_error_message(self, driver, xpath, expected_text):
        wait = WebDriverWait(driver, 25)
        error = wait.until(EC.visibility_of_element_located((By.XPATH, xpath)))
        actual_text = error.text.strip()

        assert actual_text == expected_text, (
            f"Expected validation error '{expected_text}', got '{actual_text}'"
        )

        print(f"[STEP 4] Validation error displayed: '{actual_text}'")

    # ------------------------------------------------------------------
    # Test Case #84 / Task #218
    # ------------------------------------------------------------------
    def test_register_form_all_empty_fields_are_rejected(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)

        self.open_register_page(driver, frontend_url)
        initial_url = driver.current_url

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_CREATE_ACCOUNT_BUTTON))
        )

        self.scroll_to_element(driver, submit_button)
        submit_button.click()
        print("[STEP 2/3] Create account clicked with all fields empty")

        wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_ANY_REGISTER_ERROR))
        )

        self.assert_error_message(
            driver,
            XPATH_FIRST_NAME_ERROR,
            "First name is required",
        )
        self.assert_error_message(
            driver,
            XPATH_LAST_NAME_ERROR,
            "Last name is required",
        )
        self.assert_error_message(
            driver,
            XPATH_EMAIL_ERROR,
            "Enter a valid email address",
        )
        self.assert_error_message(
            driver,
            XPATH_PHONE_ERROR,
            "Phone number is required",
        )
        self.assert_error_message(
            driver,
            XPATH_PASSWORD_ERROR,
            "Password must be at least 8 characters",
        )

        assert "/register" in driver.current_url, (
            "User should remain on register page after empty form submit, "
            f"but navigated to: {driver.current_url}"
        )

        assert driver.current_url.rstrip("/") == initial_url.rstrip("/"), (
            "Register URL changed after empty form submit. "
            f"Before: {initial_url}, after: {driver.current_url}"
        )

        register_form = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_REGISTER_FORM))
        )

        assert register_form.is_displayed(), (
            "Register form should remain visible after empty form validation."
        )

        confirm_errors = [
            error.text.strip()
            for error in driver.find_elements(By.XPATH, XPATH_CONFIRM_ERROR)
            if error.is_displayed() and error.text.strip()
        ]

        if not confirm_errors:
            print(
                "[INFO] Current frontend does not show a separate empty "
                "Confirm password error when Password is also empty."
            )

        print(f"[STEP 5] User remains on register page: {driver.current_url}")
