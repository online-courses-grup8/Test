"""
Test Case #80 / Task #220 - Login with correct email but wrong password
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/80

Flow:
1. Navigate to the login page
2. Enter a valid registered email address
3. Enter an incorrect password
4. Click the Sign in button
5. Verify an error message is displayed
6. Verify the user remains on the login page
"""

import os

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


TEST_EMAIL = os.environ.get("TEST_EMAIL", "ozrdursun@gmail.com")
WRONG_PASSWORD = os.environ.get("WRONG_PASSWORD", "WrongPass123!")

XPATH_EMAIL_INPUT = "//input[@id='email']"
XPATH_PASSWORD_INPUT = "//input[@id='password']"
XPATH_SUBMIT_BUTTON = "//main//button[@type='submit']"
XPATH_GLOBAL_ERROR = "//p[@role='alert']"
XPATH_ANY_ERROR = "//*[@role='alert' or contains(@class,'text-red')]"
XPATH_SUCCESS_HEADING = "//*[normalize-space()='Welcome back!']"


class TestLoginWrongPassword:
    """
    Test Case #80 - correct email but wrong password

    Azure DevOps Steps:
      Step 1 -> open_login_page
      Step 2 -> enter registered email
      Step 3 -> enter wrong password
      Step 4 -> click Sign in
      Step 5 -> assert error message
      Step 6 -> assert URL still contains /login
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
    # Test Case #80 / Task #220
    # ------------------------------------------------------------------
    def test_login_with_correct_email_but_wrong_password_is_rejected(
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
        email_input.send_keys(TEST_EMAIL)
        print(f"[STEP 2] Registered email entered: '{TEST_EMAIL}'")

        password_input.clear()
        password_input.send_keys(WRONG_PASSWORD)
        print("[STEP 3] Incorrect password entered")

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_SUBMIT_BUTTON))
        )

        self.scroll_to_element(driver, submit_button)
        submit_button.click()
        print("[STEP 4] Sign in button clicked")

        wait.until(EC.presence_of_element_located((By.XPATH, XPATH_ANY_ERROR)))

        global_errors = driver.find_elements(By.XPATH, XPATH_GLOBAL_ERROR)
        visible_global_errors = [
            error
            for error in global_errors
            if error.is_displayed() and error.text.strip()
        ]

        assert len(visible_global_errors) > 0, (
            "Expected a login error for wrong password, but no global error "
            "message was displayed."
        )

        error_text = visible_global_errors[0].text.strip()
        normalized_error = error_text.lower()

        assert (
            "invalid" in normalized_error
            or "password" in normalized_error
            or "credential" in normalized_error
            or "failed" in normalized_error
            or "şifre" in normalized_error
            or "hatalı" in normalized_error
        ), f"Unexpected wrong-password error message: '{error_text}'"

        assert "/login" in driver.current_url, (
            "User should remain on login page after wrong password, "
            f"but navigated to: {driver.current_url}"
        )

        success_headings = [
            heading
            for heading in driver.find_elements(By.XPATH, XPATH_SUCCESS_HEADING)
            if heading.is_displayed()
        ]

        assert success_headings == [], (
            "Login success UI was displayed even though password was wrong."
        )

        email_input_after_error = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT))
        )

        assert email_input_after_error.is_displayed(), (
            "Login form should remain visible after failed login attempt."
        )

        print(f"[STEP 5] Error message displayed: '{error_text}'")
        print(f"[STEP 6] URL still contains /login: {driver.current_url}")
