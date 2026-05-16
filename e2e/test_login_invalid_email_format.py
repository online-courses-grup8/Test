"""
Test Case #82 / Task #219 - Login with invalid email format
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/82

Flow:
1. Navigate to the login page
2. Enter an invalid email format
3. Enter any valid-length password
4. Click the Sign in button
5. Verify the form does not submit
6. Verify email validation error is displayed
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


INVALID_EMAIL = "notanemail"
PASSWORD_VALUE = "AnyPassword123!"

XPATH_EMAIL_INPUT = "//input[@id='email']"
XPATH_PASSWORD_INPUT = "//input[@id='password']"
XPATH_SUBMIT_BUTTON = "//main//button[@type='submit']"
XPATH_EMAIL_ERROR = (
    "//label[normalize-space()='Email address']"
    "/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_GLOBAL_ERROR = "//p[@role='alert']"
XPATH_SUCCESS_HEADING = "//*[normalize-space()='Welcome back!']"


class TestLoginInvalidEmailFormat:
    """
    Test Case #82 - Login with invalid email format

    Azure DevOps Steps:
      Step 1 -> open_login_page
      Step 2 -> enter invalid email
      Step 3 -> enter password
      Step 4 -> click Sign in
      Step 5 -> assert form does not submit
      Step 6 -> assert email validation error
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
    # Step 1: Navigate to login page
    # ------------------------------------------------------------------
    def open_login_page(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        login_url = self.url_for(frontend_url, "/login")

        driver.get(frontend_url.rstrip("/"))
        driver.delete_all_cookies()
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")

        driver.get(login_url)
        print(f"\n[STEP 1] Login page opened: {login_url}")

        wait.until(EC.url_contains("/login"))

        assert "404" not in driver.title, (
            f"404 error on login page. URL: {driver.current_url}"
        )

        email_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT))
        )

        assert email_input.is_displayed(), "Email input is not visible on login page"

        print("[STEP 1] Login form is visible")

    # ------------------------------------------------------------------
    # Test Case #82 / Task #219
    # ------------------------------------------------------------------
    def test_login_with_invalid_email_format_is_rejected(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)

        self.open_login_page(driver, frontend_url)

        email_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT))
        )
        password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_PASSWORD_INPUT))
        )

        email_input.clear()
        email_input.send_keys(INVALID_EMAIL)
        print(f"[STEP 2] Invalid email entered: '{INVALID_EMAIL}'")

        password_input.clear()
        password_input.send_keys(PASSWORD_VALUE)
        print("[STEP 3] Password entered")

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_SUBMIT_BUTTON))
        )

        self.scroll_to_element(driver, submit_button)
        submit_button.click()
        print("[STEP 4] Sign in button clicked")

        email_error = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_ERROR))
        )
        error_text = email_error.text.strip()

        assert error_text != "", "Email validation error is empty"

        assert "email" in error_text.lower() or "valid" in error_text.lower(), (
            f"Unexpected invalid email error message: '{error_text}'"
        )

        assert "/login" in driver.current_url, (
            "User should remain on login page after invalid email format, "
            f"but navigated to: {driver.current_url}"
        )

        email_input_after_error = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT))
        )

        assert email_input_after_error.is_displayed(), (
            "Login form should remain visible after invalid email format."
        )

        success_headings = [
            heading
            for heading in driver.find_elements(By.XPATH, XPATH_SUCCESS_HEADING)
            if heading.is_displayed()
        ]

        assert success_headings == [], (
            "Login success UI was displayed even though email format was invalid."
        )

        visible_global_errors = [
            error
            for error in driver.find_elements(By.XPATH, XPATH_GLOBAL_ERROR)
            if error.is_displayed() and error.text.strip()
        ]

        assert visible_global_errors == [], (
            "Invalid email format should be rejected by form validation before "
            f"global server error is shown: {[e.text.strip() for e in visible_global_errors]}"
        )

        print(f"[STEP 5] Form stayed on login page: {driver.current_url}")
        print(f"[STEP 6] Email validation error displayed: '{error_text}'")
