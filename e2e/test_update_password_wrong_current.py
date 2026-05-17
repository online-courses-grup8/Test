"""
Test Case #262 / Task #263 - Update password with incorrect current password

Flow:
1. Log in with a valid test user
2. Navigate to the My Profile page and scroll to Change Password
3. Enter an incorrect current password
4. Enter and confirm a valid new password
5. Click Update Password
6. Verify an error message is displayed
7. Verify the old password still works
"""

import os

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


TEST_EMAIL = os.environ.get("TEST_EMAIL", "ozrdursun@gmail.com")
TEST_PASSWORD = os.environ.get("TEST_PASSWORD", "Dursun123.")
WRONG_CURRENT_PASSWORD = os.environ.get("WRONG_CURRENT_PASSWORD", "WrongOld@123")
NEW_PASSWORD = os.environ.get("NEW_PASSWORD", "NewPass123!")

XPATH_EMAIL_INPUT = "//input[@id='email']"
XPATH_LOGIN_PASSWORD_INPUT = "//input[@id='password']"
XPATH_LOGIN_SUBMIT_BUTTON = "//main//button[@type='submit']"

XPATH_CHANGE_PASSWORD_HEADING = "//*[normalize-space()='Change Password']"
XPATH_CURRENT_PASSWORD_INPUT = "//input[@id='oldPassword']"
XPATH_NEW_PASSWORD_INPUT = "//input[@id='newPassword']"
XPATH_CONFIRM_NEW_PASSWORD_INPUT = "//input[@id='newPassword2']"
XPATH_UPDATE_PASSWORD_BUTTON = (
    "//form[.//input[@id='oldPassword']]"
    "//button[normalize-space()='Update Password' or .//*[normalize-space()='Saving...']]"
)
XPATH_CHANGE_PASSWORD_ERROR = (
    "//form[.//input[@id='oldPassword']]"
    "//*[contains(@class,'text-red') or contains(@class,'bg-red') or @role='alert']"
)


class TestUpdatePasswordWrongCurrent:
    """
    Test Case #262 - update password with incorrect current password.

    Azure DevOps Steps:
      Step 1 -> login_with_test_user
      Step 2 -> open_profile_change_password_section
      Step 3 -> fill incorrect current password
      Step 4 -> fill valid new password and confirmation
      Step 5 -> click Update Password
      Step 6 -> assert error message
      Step 7 -> assert old password still works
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
    # Helper: Clear browser session
    # ------------------------------------------------------------------
    def clear_browser_session(self, driver, frontend_url):
        driver.get(frontend_url.rstrip("/"))
        driver.delete_all_cookies()
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")
        print("[SETUP] Browser cookies and storage cleared")

    # ------------------------------------------------------------------
    # Step 1 / Step 7: Log in with a test user
    # ------------------------------------------------------------------
    def login_with_test_user(self, driver, frontend_url, password):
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
        email_input.send_keys(TEST_EMAIL)

        password_input.clear()
        password_input.send_keys(password)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_LOGIN_SUBMIT_BUTTON))
        )
        self.scroll_to_element(driver, submit_button)
        submit_button.click()

        wait.until(lambda d: "/login" not in d.current_url)

        assert "/login" not in driver.current_url, (
            "Login with the expected password failed. "
            f"Current URL: {driver.current_url}"
        )

        print(f"[STEP 1] Test user logged in with email: {TEST_EMAIL}")

    # ------------------------------------------------------------------
    # Step 2: Navigate to My Profile page and Change Password section
    # ------------------------------------------------------------------
    def open_profile_change_password_section(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        profile_url = self.url_for(frontend_url, "/profile")

        driver.get(profile_url)
        print(f"[STEP 2] My Profile page opened: {profile_url}")

        wait.until(EC.url_contains("/profile"))

        current_password_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CURRENT_PASSWORD_INPUT))
        )
        heading = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CHANGE_PASSWORD_HEADING))
        )

        self.scroll_to_element(driver, heading)

        assert current_password_input.is_displayed(), (
            "Current password field is not visible on My Profile page."
        )

        print("[STEP 2] Change Password section is visible")

    # ------------------------------------------------------------------
    # Step 6: Verify error message
    # ------------------------------------------------------------------
    def assert_wrong_current_password_error(self, driver):
        wait = WebDriverWait(driver, 25)

        def visible_matching_error(browser):
            errors = browser.find_elements(By.XPATH, XPATH_CHANGE_PASSWORD_ERROR)
            for error in errors:
                text = error.text.strip()
                normalized_text = text.lower()
                if (
                    error.is_displayed()
                    and text
                    and (
                        "current password" in normalized_text
                        or "incorrect" in normalized_text
                        or "wrong" in normalized_text
                        or "failed" in normalized_text
                    )
                ):
                    return error
            return False

        error = wait.until(visible_matching_error)
        error_text = error.text.strip()

        assert (
            "incorrect" in error_text.lower()
            or "current password" in error_text.lower()
        ), f"Unexpected wrong-current-password error message: '{error_text}'"

        print(f"[STEP 6] Error message displayed: '{error_text}'")

    # ------------------------------------------------------------------
    # Test Case #262 / Task #263
    # ------------------------------------------------------------------
    def test_update_password_with_incorrect_current_password_is_rejected(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)

        assert TEST_PASSWORD != WRONG_CURRENT_PASSWORD, (
            "WRONG_CURRENT_PASSWORD must be different from TEST_PASSWORD."
        )
        assert NEW_PASSWORD != TEST_PASSWORD, (
            "NEW_PASSWORD must be different from TEST_PASSWORD."
        )

        self.clear_browser_session(driver, frontend_url)
        self.login_with_test_user(driver, frontend_url, TEST_PASSWORD)
        self.open_profile_change_password_section(driver, frontend_url)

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
        current_password_input.send_keys(WRONG_CURRENT_PASSWORD)
        print("[STEP 3] Incorrect current password entered")

        new_password_input.clear()
        new_password_input.send_keys(NEW_PASSWORD)

        confirm_new_password_input.clear()
        confirm_new_password_input.send_keys(NEW_PASSWORD)
        print("[STEP 4] New password and confirmation entered")

        update_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_UPDATE_PASSWORD_BUTTON))
        )
        self.scroll_to_element(driver, update_button)
        update_button.click()
        print("[STEP 5] Update Password button clicked")

        self.assert_wrong_current_password_error(driver)

        self.clear_browser_session(driver, frontend_url)
        self.login_with_test_user(driver, frontend_url, TEST_PASSWORD)
        self.open_profile_change_password_section(driver, frontend_url)

        print("[STEP 7] Old password still works; password was not changed")
