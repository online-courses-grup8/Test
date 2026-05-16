"""
Test Case #266 / Task #267 - Delete Account with correct password

Flow:
1. Log in with a dedicated disposable test account
2. Navigate to My Profile and scroll to Delete Account
3. Open the delete confirmation form
4. Enter the correct password and click Confirm Delete
5. Verify the user is redirected away from My Profile
6. Verify login fails with the deleted account credentials
"""

import os
from urllib.parse import urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


MAIN_TEST_EMAIL = os.environ.get("TEST_EMAIL", "ozrdursun@gmail.com")
DELETE_TEST_EMAIL = os.environ.get(
    "DELETE_TEST_EMAIL",
    "delete.test.user@example.com",
)
DELETE_TEST_PASSWORD = os.environ.get("DELETE_TEST_PASSWORD", "Dursun123.")

XPATH_EMAIL_INPUT = "//input[@id='email']"
XPATH_LOGIN_PASSWORD_INPUT = "//input[@id='password']"
XPATH_LOGIN_SUBMIT_BUTTON = "//main//button[@type='submit']"
XPATH_LOGIN_ERROR = "//*[@role='alert' or contains(@class,'text-red')]"

XPATH_REGISTER_FIRST_NAME_INPUT = "//input[@id='firstName']"
XPATH_REGISTER_LAST_NAME_INPUT = "//input[@id='lastName']"
XPATH_REGISTER_EMAIL_INPUT = "//input[@id='email']"
XPATH_REGISTER_PHONE_INPUT = "//input[@id='phoneNumber']"
XPATH_REGISTER_PASSWORD_INPUT = "//input[@id='password']"
XPATH_REGISTER_CONFIRM_INPUT = "//input[@id='confirm']"
XPATH_REGISTER_SUBMIT_BUTTON = (
    "//form[.//input[@id='firstName']]//button[@type='submit']"
)
XPATH_REGISTER_ERROR = "//*[@role='alert' or contains(@class,'text-red')]"

XPATH_DELETE_ACCOUNT_SECTION = "//div[.//h3[normalize-space()='Delete Account']]"
XPATH_DELETE_WARNING = (
    XPATH_DELETE_ACCOUNT_SECTION
    + "//*[contains(normalize-space(.), 'permanently') "
    + "and contains(normalize-space(.), 'cannot be undone')]"
)
XPATH_OPEN_DELETE_BUTTON = (
    XPATH_DELETE_ACCOUNT_SECTION
    + "//button[normalize-space()='I want to delete my account']"
)
XPATH_CONFIRM_PASSWORD_INPUT = (
    XPATH_DELETE_ACCOUNT_SECTION
    + "//input[@name='password' and @placeholder='Confirm with your password']"
)
XPATH_CANCEL_BUTTON = XPATH_DELETE_ACCOUNT_SECTION + "//button[normalize-space()='Cancel']"
XPATH_CONFIRM_DELETE_BUTTON = (
    XPATH_DELETE_ACCOUNT_SECTION + "//button[normalize-space()='Confirm Delete']"
)
XPATH_DELETE_SUCCESS_MESSAGE = (
    "//*[contains(normalize-space(.), 'Account successfully deleted') "
    "or contains(normalize-space(.), 'Account deleted successfully')]"
)


class TestDeleteAccountCorrectPassword:
    """
    Test Case #266 - correct password deletes a disposable account permanently.

    Azure DevOps Steps:
      Step 1 -> login_with_disposable_user
      Step 2 -> open_profile_delete_account_section
      Step 3 -> enter correct password
      Step 4 -> click Confirm Delete
      Step 5 -> navigate to login page
      Step 6 -> attempt login with deleted account
      Step 7 -> assert login fails
    """

    # ------------------------------------------------------------------
    # Helper: Build frontend URL
    # ------------------------------------------------------------------
    def url_for(self, frontend_url, path):
        return frontend_url.rstrip("/") + path

    # ------------------------------------------------------------------
    # Helper: Current URL path
    # ------------------------------------------------------------------
    def current_path(self, driver):
        return urlparse(driver.current_url).path

    # ------------------------------------------------------------------
    # Helper: Scroll to element
    # ------------------------------------------------------------------
    def scroll_to_element(self, driver, element):
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            element,
        )

    # ------------------------------------------------------------------
    # Helper: Clear browser session
    # ------------------------------------------------------------------
    def clear_browser_session(self, driver, frontend_url):
        driver.get(frontend_url.rstrip("/"))
        driver.delete_all_cookies()
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")
        print("[SETUP] Browser cookies and storage cleared")

    # ------------------------------------------------------------------
    # Safety: Do not run against the shared test account
    # ------------------------------------------------------------------
    def assert_disposable_account_configured(self):
        assert DELETE_TEST_EMAIL != MAIN_TEST_EMAIL, (
            "Delete account test must not run against the shared TEST_EMAIL. "
            "Use DELETE_TEST_EMAIL for a disposable account."
        )
        assert DELETE_TEST_EMAIL and DELETE_TEST_PASSWORD, (
            "DELETE_TEST_EMAIL and DELETE_TEST_PASSWORD are required for this "
            "destructive test."
        )

    # ------------------------------------------------------------------
    # Helper: Try logging in with disposable account
    # ------------------------------------------------------------------
    def try_login_with_disposable_user(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        login_url = self.url_for(frontend_url, "/login")

        driver.get(login_url)
        print(f"\n[STEP 1] Login page opened: {login_url}")

        wait.until(EC.url_contains("/login"))

        email_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT))
        )
        password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_LOGIN_PASSWORD_INPUT))
        )

        email_input.clear()
        email_input.send_keys(DELETE_TEST_EMAIL)

        password_input.clear()
        password_input.send_keys(DELETE_TEST_PASSWORD)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_LOGIN_SUBMIT_BUTTON))
        )
        self.scroll_to_element(driver, submit_button)
        submit_button.click()

        wait.until(
            lambda d: "/login" not in self.current_path(d)
            or any(
                error.is_displayed() and error.text.strip()
                for error in d.find_elements(By.XPATH, XPATH_LOGIN_ERROR)
            )
        )

        return "/login" not in self.current_path(driver)

    # ------------------------------------------------------------------
    # Setup: Create disposable account if a previous run deleted it
    # ------------------------------------------------------------------
    def register_disposable_user(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        register_url = self.url_for(frontend_url, "/register")

        driver.get(register_url)
        print(f"[SETUP] Register page opened: {register_url}")

        wait.until(EC.url_contains("/register"))

        first_name = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_REGISTER_FIRST_NAME_INPUT))
        )
        last_name = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_REGISTER_LAST_NAME_INPUT))
        )
        email = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_REGISTER_EMAIL_INPUT))
        )
        phone = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_REGISTER_PHONE_INPUT))
        )
        password = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_REGISTER_PASSWORD_INPUT))
        )
        confirm = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_REGISTER_CONFIRM_INPUT))
        )

        first_name.clear()
        first_name.send_keys("delete")
        last_name.clear()
        last_name.send_keys("user")
        email.clear()
        email.send_keys(DELETE_TEST_EMAIL)
        phone.clear()
        phone.send_keys("0555 555 5555")
        password.clear()
        password.send_keys(DELETE_TEST_PASSWORD)
        confirm.clear()
        confirm.send_keys(DELETE_TEST_PASSWORD)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_REGISTER_SUBMIT_BUTTON))
        )
        self.scroll_to_element(driver, submit_button)
        submit_button.click()

        wait.until(
            lambda d: "/register" not in self.current_path(d)
            or any(
                error.is_displayed() and error.text.strip()
                for error in d.find_elements(By.XPATH, XPATH_REGISTER_ERROR)
            )
        )

        errors = [
            error.text.strip()
            for error in driver.find_elements(By.XPATH, XPATH_REGISTER_ERROR)
            if error.is_displayed() and error.text.strip()
        ]

        assert "/register" not in self.current_path(driver), (
            "Disposable account could not be created for the delete-account "
            f"test. Errors: {errors}"
        )

        print(f"[SETUP] Disposable user registered: {DELETE_TEST_EMAIL}")

    # ------------------------------------------------------------------
    # Setup: Ensure disposable account exists before destructive flow
    # ------------------------------------------------------------------
    def ensure_disposable_account_exists(self, driver, frontend_url):
        self.clear_browser_session(driver, frontend_url)

        if self.try_login_with_disposable_user(driver, frontend_url):
            print("[SETUP] Disposable account already exists")
            self.clear_browser_session(driver, frontend_url)
            return

        print("[SETUP] Disposable account login failed; creating it again")
        self.clear_browser_session(driver, frontend_url)
        self.register_disposable_user(driver, frontend_url)
        self.clear_browser_session(driver, frontend_url)

    # ------------------------------------------------------------------
    # Step 1: Log in with disposable account
    # ------------------------------------------------------------------
    def login_with_disposable_user(self, driver, frontend_url):
        assert self.try_login_with_disposable_user(driver, frontend_url), (
            "Disposable account could not log in. It may already be deleted or "
            "the credentials may be wrong."
        )

        print(f"[STEP 1] Disposable user logged in: {DELETE_TEST_EMAIL}")

    # ------------------------------------------------------------------
    # Step 2: Navigate to Delete Account section
    # ------------------------------------------------------------------
    def open_profile_delete_account_section(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        profile_url = self.url_for(frontend_url, "/profile")

        driver.get(profile_url)
        print(f"[STEP 2] My Profile page opened: {profile_url}")

        wait.until(EC.url_contains("/profile"))

        section = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_DELETE_ACCOUNT_SECTION))
        )
        warning = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_DELETE_WARNING))
        )
        open_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_OPEN_DELETE_BUTTON))
        )

        self.scroll_to_element(driver, section)

        assert "permanently" in warning.text.lower(), (
            f"Delete warning should mention permanent deletion, got: '{warning.text}'"
        )
        assert "cannot be undone" in warning.text.lower(), (
            f"Delete warning should mention undo risk, got: '{warning.text}'"
        )

        print("[STEP 2] Delete Account warning and button are visible")

        open_button.click()
        print("[STEP 2] Delete Account confirmation form opened")

        password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CONFIRM_PASSWORD_INPUT))
        )
        cancel_button = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CANCEL_BUTTON))
        )
        confirm_button = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_CONFIRM_DELETE_BUTTON))
        )

        assert password_input.is_displayed(), "Confirm password input is not visible"
        assert cancel_button.is_displayed(), "Cancel button is not visible"
        assert confirm_button.is_displayed(), "Confirm Delete button is not visible"

        print("[STEP 2] Password field, Cancel and Confirm Delete buttons are visible")

    # ------------------------------------------------------------------
    # Step 7: Assert deleted account cannot log in
    # ------------------------------------------------------------------
    def assert_deleted_account_login_fails(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        login_url = self.url_for(frontend_url, "/login")

        driver.get(login_url)
        print(f"[STEP 5] Login page opened again: {login_url}")

        wait.until(EC.url_contains("/login"))

        email_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT))
        )
        password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_LOGIN_PASSWORD_INPUT))
        )

        email_input.clear()
        email_input.send_keys(DELETE_TEST_EMAIL)

        password_input.clear()
        password_input.send_keys(DELETE_TEST_PASSWORD)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_LOGIN_SUBMIT_BUTTON))
        )
        self.scroll_to_element(driver, submit_button)
        submit_button.click()
        print("[STEP 6] Login attempted with deleted account credentials")

        wait.until(EC.presence_of_element_located((By.XPATH, XPATH_LOGIN_ERROR)))

        visible_errors = [
            error.text.strip()
            for error in driver.find_elements(By.XPATH, XPATH_LOGIN_ERROR)
            if error.is_displayed() and error.text.strip()
        ]

        assert visible_errors, (
            "Expected login error after deleting the account, but no error was "
            "displayed."
        )

        error_text = " ".join(visible_errors)
        normalized_error = error_text.lower()

        assert (
            "invalid" in normalized_error
            or "password" in normalized_error
            or "not found" in normalized_error
            or "account" in normalized_error
            or "hatal" in normalized_error
            or "sifre" in normalized_error
        ), f"Unexpected deleted-account login error: '{error_text}'"

        assert "/login" in self.current_path(driver), (
            "Deleted account should stay on login page after failed login, "
            f"but current URL is: {driver.current_url}"
        )

        print(f"[STEP 7] Login failed as expected: '{error_text}'")

    # ------------------------------------------------------------------
    # Test Case #266 / Task #267
    # ------------------------------------------------------------------
    def test_delete_account_with_correct_password_removes_account_permanently(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)

        self.assert_disposable_account_configured()
        self.ensure_disposable_account_exists(driver, frontend_url)
        self.clear_browser_session(driver, frontend_url)
        self.login_with_disposable_user(driver, frontend_url)
        self.open_profile_delete_account_section(driver, frontend_url)

        password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CONFIRM_PASSWORD_INPUT))
        )
        password_input.clear()
        password_input.send_keys(DELETE_TEST_PASSWORD)
        print("[STEP 3] Correct disposable account password entered")

        confirm_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_CONFIRM_DELETE_BUTTON))
        )
        self.scroll_to_element(driver, confirm_button)
        confirm_button.click()
        print("[STEP 4] Confirm Delete button clicked")

        wait.until(
            lambda d: "/profile" not in self.current_path(d)
            or any(
                message.is_displayed()
                for message in d.find_elements(By.XPATH, XPATH_DELETE_SUCCESS_MESSAGE)
            )
        )

        success_messages = [
            message.text.strip()
            for message in driver.find_elements(By.XPATH, XPATH_DELETE_SUCCESS_MESSAGE)
            if message.is_displayed() and message.text.strip()
        ]

        if success_messages:
            success_text = success_messages[0]
            if "Account deleted successfully." in success_text:
                success_text = "Account deleted successfully."
            elif "Account successfully deleted" in success_text:
                success_text = "Account successfully deleted"
            print(f"[STEP 4] Delete success message displayed: '{success_text}'")

        wait.until(lambda d: "/profile" not in self.current_path(d))

        assert "/profile" not in self.current_path(driver), (
            "User should be redirected away from My Profile after account deletion, "
            f"but current URL is: {driver.current_url}"
        )

        print(f"[STEP 4] User redirected after deletion: {driver.current_url}")

        self.clear_browser_session(driver, frontend_url)
        self.assert_deleted_account_login_fails(driver, frontend_url)
