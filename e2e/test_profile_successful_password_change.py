"""
Test Case #136 / Task #261 - Successful password change on My Profile page

Flow:
1. Log in with a valid test user
2. Navigate to My Profile and scroll to the Change Password section
3. Enter the correct current password
4. Enter and confirm a strong new password
5. Click Update Password
6. Verify a success message is displayed
7. Log out and verify login succeeds with the new password

The test restores the original password at the end so the shared test account
does not stay changed after the run.
"""

import os
import unicodedata
from urllib.parse import urlparse

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


TEST_EMAIL = os.environ.get("TEST_EMAIL", "ozrdursun@gmail.com")
TEST_PASSWORD = os.environ.get("TEST_PASSWORD", "NewPass@2024!")
SUCCESS_NEW_PASSWORD = os.environ.get(
    "SUCCESS_NEW_PASSWORD",
    "NewPass@2025!",
)

XPATH_EMAIL_INPUT = "//input[@id='email']"
XPATH_LOGIN_PASSWORD_INPUT = "//input[@id='password']"
XPATH_LOGIN_SUBMIT_BUTTON = "//main//button[@type='submit']"
XPATH_LOGIN_ERROR = "//*[@role='alert' or contains(@class,'text-red')]"

XPATH_CHANGE_PASSWORD_HEADING = "//*[normalize-space()='Change Password']"
XPATH_CURRENT_PASSWORD_INPUT = "//input[@id='oldPassword']"
XPATH_NEW_PASSWORD_INPUT = "//input[@id='newPassword']"
XPATH_CONFIRM_NEW_PASSWORD_INPUT = "//input[@id='newPassword2']"
XPATH_UPDATE_PASSWORD_BUTTON = (
    "//form[.//input[@id='oldPassword']]"
    "//button[normalize-space()='Update Password' or .//*[contains(.,'Saving')]]"
)

PASSWORD_SUCCESS_TOKENS = (
    "password updated",
    "password changed",
    "updated successfully",
    "changed successfully",
    "basar",
    "guncel",
)

PASSWORD_SPECIAL_CHARS = "!@#$%^&*()_+-="


class TestProfileSuccessfulPasswordChange:
    """
    Test Case #136 - successful password change with valid passwords.

    Azure DevOps Steps:
      Step 1 -> login_with_password
      Step 2 -> open_profile_change_password_section
      Step 3 -> fill current password
      Step 4 -> fill new password and confirmation
      Step 5 -> click Update Password
      Step 6 -> assert success feedback
      Step 7 -> clear session and log in with the new password
    """

    def url_for(self, frontend_url, path):
        return frontend_url.rstrip("/") + path

    def current_path(self, driver):
        return urlparse(driver.current_url).path

    def normalize_text(self, text):
        return (
            unicodedata.normalize("NFKD", text)
            .encode("ascii", "ignore")
            .decode("ascii")
            .lower()
        )

    def assert_can_be_used_as_new_password(self, password, label):
        assert len(password) >= 8, f"{label} must be at least 8 characters."
        assert any(char.isupper() for char in password), (
            f"{label} must contain at least one uppercase letter."
        )
        assert any(char.isdigit() for char in password), (
            f"{label} must contain at least one number."
        )
        assert any(char in PASSWORD_SPECIAL_CHARS for char in password), (
            f"{label} must contain one of these special characters: "
            f"{PASSWORD_SPECIAL_CHARS}"
        )

    def scroll_to_element(self, driver, element):
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            element,
        )

    def clear_browser_session(self, driver, frontend_url):
        parsed_url = urlparse(frontend_url)
        origin = f"{parsed_url.scheme}://{parsed_url.netloc}"

        driver.get(frontend_url.rstrip("/"))

        try:
            driver.execute_cdp_cmd("Network.clearBrowserCookies", {})
            driver.execute_cdp_cmd("Network.clearBrowserCache", {})
            driver.execute_cdp_cmd(
                "Storage.clearDataForOrigin",
                {"origin": origin, "storageTypes": "all"},
            )
        except Exception:
            driver.delete_all_cookies()

        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")

    def has_visible_login_error(self, driver):
        errors = driver.find_elements(By.XPATH, XPATH_LOGIN_ERROR)
        return any(error.is_displayed() and error.text.strip() for error in errors)

    def attempt_login(self, driver, frontend_url, password):
        wait = WebDriverWait(driver, 12)
        login_url = self.url_for(frontend_url, "/login")

        self.clear_browser_session(driver, frontend_url)
        driver.get(login_url)
        wait.until(EC.url_contains("/login"))

        email_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT))
        )
        password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_LOGIN_PASSWORD_INPUT))
        )

        email_input.clear()
        email_input.send_keys(TEST_EMAIL)

        password_input.clear()
        password_input.send_keys(password)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_LOGIN_SUBMIT_BUTTON))
        )
        self.scroll_to_element(driver, submit_button)
        submit_button.click()

        try:
            wait.until(
                lambda d: "/login" not in self.current_path(d)
                or self.has_visible_login_error(d)
            )
        except TimeoutException:
            return False

        return "/login" not in self.current_path(driver)

    def login_with_password(self, driver, frontend_url, password, step_label):
        assert self.attempt_login(driver, frontend_url, password), (
            f"Login failed for {TEST_EMAIL}. Current URL: {driver.current_url}"
        )

        print(f"{step_label} Logged in with test user: {TEST_EMAIL}")

    def open_profile_change_password_section(self, driver, frontend_url, step_label):
        wait = WebDriverWait(driver, 25)
        profile_url = self.url_for(frontend_url, "/profile")

        driver.get(profile_url)
        wait.until(
            lambda d: "/profile" in self.current_path(d)
            or "/login" in self.current_path(d)
        )

        assert "/login" not in self.current_path(driver), (
            "Expected authenticated user to access /profile, but user was "
            f"redirected to login. Current URL: {driver.current_url}"
        )

        heading = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CHANGE_PASSWORD_HEADING))
        )
        current_password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CURRENT_PASSWORD_INPUT))
        )
        new_password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_NEW_PASSWORD_INPUT))
        )
        confirm_new_password_input = wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, XPATH_CONFIRM_NEW_PASSWORD_INPUT)
            )
        )

        self.scroll_to_element(driver, heading)

        assert current_password_input.is_displayed(), (
            "Current password field is not visible."
        )
        assert new_password_input.is_displayed(), "New password field is not visible."
        assert confirm_new_password_input.is_displayed(), (
            "Confirm new password field is not visible."
        )

        print(f"{step_label} Change Password section is visible")

    def find_success_message_text(self, driver):
        body_text = driver.find_element(By.TAG_NAME, "body").text
        normalized_body = self.normalize_text(body_text)

        if not any(token in normalized_body for token in PASSWORD_SUCCESS_TOKENS):
            return ""

        for line in body_text.splitlines():
            normalized_line = self.normalize_text(line)
            if any(token in normalized_line for token in PASSWORD_SUCCESS_TOKENS):
                return line.strip()

        return "Password change success feedback is visible"

    def assert_password_change_success_message(self, driver, step_label):
        wait = WebDriverWait(driver, 25)
        success_text = wait.until(lambda d: self.find_success_message_text(d) or False)

        assert success_text, (
            "Expected password change success feedback, but no visible success "
            "message was found."
        )

        print(f"{step_label} Success message displayed: '{success_text}'")

    def change_password(self, driver, frontend_url, current_password, new_password, prefix):
        wait = WebDriverWait(driver, 25)

        self.open_profile_change_password_section(driver, frontend_url, f"{prefix}[STEP 2]")

        current_password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CURRENT_PASSWORD_INPUT))
        )
        new_password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_NEW_PASSWORD_INPUT))
        )
        confirm_new_password_input = wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, XPATH_CONFIRM_NEW_PASSWORD_INPUT)
            )
        )

        current_password_input.clear()
        current_password_input.send_keys(current_password)
        print(f"{prefix}[STEP 3] Current password entered")

        new_password_input.clear()
        new_password_input.send_keys(new_password)

        confirm_new_password_input.clear()
        confirm_new_password_input.send_keys(new_password)
        print(f"{prefix}[STEP 4] New password and confirmation entered")

        update_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_UPDATE_PASSWORD_BUTTON))
        )
        self.scroll_to_element(driver, update_button)
        update_button.click()
        print(f"{prefix}[STEP 5] Update Password button clicked")

        self.assert_password_change_success_message(driver, f"{prefix}[STEP 6]")

    def restore_original_password_if_needed(self, driver, frontend_url):
        if self.attempt_login(driver, frontend_url, TEST_PASSWORD):
            print("[CLEANUP] Original password already works")
            return

        assert self.attempt_login(driver, frontend_url, SUCCESS_NEW_PASSWORD), (
            "Cleanup could not log in with either the original password or the "
            "temporary new password. Manual account check may be needed."
        )

        self.change_password(
            driver,
            frontend_url,
            SUCCESS_NEW_PASSWORD,
            TEST_PASSWORD,
            "[CLEANUP]",
        )
        self.clear_browser_session(driver, frontend_url)

        assert self.attempt_login(driver, frontend_url, TEST_PASSWORD), (
            "Cleanup changed the password back, but login with the original "
            "password still failed."
        )
        print("[CLEANUP] Password restored to original value")

    def test_successful_password_change_allows_login_with_new_password(
        self,
        driver,
        frontend_url,
    ):
        assert TEST_PASSWORD != SUCCESS_NEW_PASSWORD, (
            "SUCCESS_NEW_PASSWORD must be different from TEST_PASSWORD."
        )
        self.assert_can_be_used_as_new_password(TEST_PASSWORD, "TEST_PASSWORD")
        self.assert_can_be_used_as_new_password(
            SUCCESS_NEW_PASSWORD,
            "SUCCESS_NEW_PASSWORD",
        )

        self.restore_original_password_if_needed(driver, frontend_url)

        try:
            print(f"\n[STEP 1] Preparing password change test for: {TEST_EMAIL}")
            self.login_with_password(driver, frontend_url, TEST_PASSWORD, "[STEP 1]")

            self.change_password(
                driver,
                frontend_url,
                TEST_PASSWORD,
                SUCCESS_NEW_PASSWORD,
                "",
            )

            assert self.attempt_login(driver, frontend_url, SUCCESS_NEW_PASSWORD), (
                "Login with the new password failed after successful password "
                f"change. Current URL: {driver.current_url}"
            )
            print("[STEP 7] Login succeeds with the new password")
        finally:
            self.restore_original_password_if_needed(driver, frontend_url)
