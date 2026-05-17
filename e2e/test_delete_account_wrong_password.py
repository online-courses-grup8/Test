"""
Test Case #268 / Task #269 - Delete Account with wrong password

Flow:
1. Log in with a valid test user
2. Navigate to the My Profile page
3. Open the Delete Account confirmation form
4. Enter an incorrect password
5. Click Confirm Delete
6. Verify an error message is displayed
7. Verify the user stays on the profile page and the account is not deleted
"""

import os
import unicodedata
from urllib.parse import urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


TEST_EMAIL = os.environ.get("TEST_EMAIL", "ozrdursun@gmail.com")
TEST_PASSWORD = os.environ.get("TEST_PASSWORD", "Dursun123.")
WRONG_DELETE_PASSWORD = os.environ.get(
    "WRONG_DELETE_PASSWORD",
    "WrongPass@999",
)

XPATH_EMAIL_INPUT = "//input[@id='email']"
XPATH_PASSWORD_INPUT = "//input[@id='password']"
XPATH_LOGIN_SUBMIT_BUTTON = "//main//button[@type='submit']"

XPATH_DELETE_SECTION = (
    "//*[normalize-space()='Delete Account']"
    "/ancestor::div[contains(@class,'border-red')][1]"
)
XPATH_START_DELETE_BUTTON = (
    XPATH_DELETE_SECTION
    + "//button[normalize-space()='I want to delete my account']"
)
XPATH_DELETE_PASSWORD_INPUT = (
    XPATH_DELETE_SECTION
    + "//input[@name='password' and @type='password' "
    + "and @placeholder='Confirm with your password']"
)
XPATH_CANCEL_DELETE_BUTTON = XPATH_DELETE_SECTION + "//button[normalize-space()='Cancel']"
XPATH_CONFIRM_DELETE_BUTTON = (
    XPATH_DELETE_SECTION + "//button[normalize-space()='Confirm Delete']"
)

WRONG_PASSWORD_ERROR_TOKENS = (
    "incorrect",
    "wrong",
    "invalid",
    "failed",
    "hatal",
    "yanl",
)


class TestDeleteAccountWrongPassword:
    """
    Test Case #268 - Delete Account wrong password

    Azure DevOps Steps:
      Step 1 -> login_with_test_user
      Step 2 -> open_profile_page
      Step 3 -> open_delete_confirmation
      Step 4 -> enter wrong password
      Step 5 -> click Confirm Delete
      Step 6 -> assert error message
      Step 7 -> assert profile/session still active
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

    def scroll_to_element(self, driver, element):
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            element,
        )

    def reset_browser_session(self, driver, frontend_url):
        driver.get(frontend_url.rstrip("/"))
        driver.delete_all_cookies()
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")

    def login_with_test_user(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        login_url = self.url_for(frontend_url, "/login")

        self.reset_browser_session(driver, frontend_url)
        driver.get(login_url)
        print(f"\n[STEP 1] Login page opened: {login_url}")

        wait.until(EC.url_contains("/login"))

        email_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT))
        )
        password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_PASSWORD_INPUT))
        )

        email_input.clear()
        email_input.send_keys(TEST_EMAIL)

        password_input.clear()
        password_input.send_keys(TEST_PASSWORD)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_LOGIN_SUBMIT_BUTTON))
        )
        self.scroll_to_element(driver, submit_button)
        submit_button.click()

        wait.until(lambda d: "/login" not in self.current_path(d))
        print(f"[STEP 1] Logged in with test user: {TEST_EMAIL}")

    def open_profile_page(self, driver, frontend_url):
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

        delete_section = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_DELETE_SECTION))
        )
        self.scroll_to_element(driver, delete_section)

        assert delete_section.is_displayed(), "Delete Account section is not visible"

        print(f"[STEP 2] My Profile page opened: {driver.current_url}")
        print("[STEP 2] Delete Account section is visible")

        return delete_section

    def open_delete_confirmation(self, driver):
        wait = WebDriverWait(driver, 25)

        start_delete_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_START_DELETE_BUTTON))
        )
        self.scroll_to_element(driver, start_delete_button)
        start_delete_button.click()

        password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_DELETE_PASSWORD_INPUT))
        )
        cancel_button = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CANCEL_DELETE_BUTTON))
        )
        confirm_button = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CONFIRM_DELETE_BUTTON))
        )

        assert password_input.is_displayed(), (
            "Delete confirmation password input is not visible"
        )
        assert cancel_button.is_displayed(), "Cancel button is not visible"
        assert confirm_button.is_displayed(), "Confirm Delete button is not visible"

        print("[STEP 3] Delete confirmation dialog opened")

        return password_input

    def find_wrong_password_error_text(self, driver):
        body_text = driver.find_element(By.TAG_NAME, "body").text

        for line in body_text.splitlines():
            normalized_line = self.normalize_text(line)
            if any(token in normalized_line for token in WRONG_PASSWORD_ERROR_TOKENS):
                return line.strip()

        return ""

    def assert_wrong_password_error_is_displayed(self, driver):
        wait = WebDriverWait(driver, 25)

        error_text = wait.until(
            lambda d: self.find_wrong_password_error_text(d) or False
        )

        assert error_text, (
            "Expected a wrong-password error after Confirm Delete, but no "
            "visible error message was found."
        )

        print(f"[STEP 6] Wrong password error displayed: '{error_text}'")

    def assert_account_is_not_deleted(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)

        assert "/profile" in self.current_path(driver), (
            "User should stay on My Profile page after wrong delete password, "
            f"but current URL is: {driver.current_url}"
        )

        password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_DELETE_PASSWORD_INPUT))
        )
        assert password_input.is_displayed(), (
            "Delete confirmation form should remain visible after wrong password."
        )

        profile_url = self.url_for(frontend_url, "/profile")
        driver.get(profile_url)
        wait.until(
            lambda d: "/profile" in self.current_path(d)
            or "/login" in self.current_path(d)
        )

        assert "/login" not in self.current_path(driver), (
            "User session ended after wrong delete password; account may have "
            f"been deleted. Current URL: {driver.current_url}"
        )

        delete_section = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_DELETE_SECTION))
        )
        assert delete_section.is_displayed(), (
            "Profile data should still be accessible after wrong delete password."
        )

        print("[STEP 7] User stayed on profile page and session is still active")

    def test_delete_account_with_wrong_password_is_rejected(
        self,
        driver,
        frontend_url,
    ):
        assert TEST_PASSWORD != WRONG_DELETE_PASSWORD, (
            "WRONG_DELETE_PASSWORD must not be the same as TEST_PASSWORD."
        )

        wait = WebDriverWait(driver, 25)

        self.login_with_test_user(driver, frontend_url)
        self.open_profile_page(driver, frontend_url)

        password_input = self.open_delete_confirmation(driver)
        password_input.clear()
        password_input.send_keys(WRONG_DELETE_PASSWORD)
        print("[STEP 4] Incorrect delete password entered")

        confirm_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_CONFIRM_DELETE_BUTTON))
        )
        self.scroll_to_element(driver, confirm_button)
        confirm_button.click()
        print("[STEP 5] Confirm Delete button clicked")

        self.assert_wrong_password_error_is_displayed(driver)
        self.assert_account_is_not_deleted(driver, frontend_url)
