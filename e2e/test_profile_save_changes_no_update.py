"""
Test Case #264 / Task #265 - Save Changes with no profile field updated

Flow:
1. Log in with a valid test user
2. Navigate to the My Profile page
3. Clear the Update Profile fields and do not choose a profile photo
4. Click Save Changes
5. Verify the "Please update at least one field." error banner is displayed
6. Verify the user remains on the My Profile page
"""

import os

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


TEST_EMAIL = os.environ.get("TEST_EMAIL", "ozrdursun@gmail.com")
TEST_PASSWORD = os.environ.get("TEST_PASSWORD", "Dursun123.")

XPATH_EMAIL_INPUT = "//input[@id='email']"
XPATH_LOGIN_PASSWORD_INPUT = "//input[@id='password']"
XPATH_LOGIN_SUBMIT_BUTTON = "//main//button[@type='submit']"

XPATH_UPDATE_PROFILE_HEADING = "//*[normalize-space()='Update Profile']"
XPATH_UPDATE_PROFILE_FORM = (
    "//form[.//input[@id='firstName'] and .//button[normalize-space()='Save Changes']]"
)
XPATH_FIRST_NAME_INPUT = "//input[@id='firstName']"
XPATH_LAST_NAME_INPUT = "//input[@id='lastName']"
XPATH_PHONE_INPUT = "//input[@id='phone']"
XPATH_SAVE_CHANGES_BUTTON = (
    "//form[.//input[@id='firstName']]//button[normalize-space()='Save Changes']"
)
XPATH_EMPTY_UPDATE_ERROR = (
    "//form[.//input[@id='firstName']]"
    "//*[contains(normalize-space(.), 'Please update at least one field.')]"
)
XPATH_PROFILE_UPDATE_SUCCESS = (
    "//*[contains(normalize-space(.), 'Profile updated') "
    "or contains(normalize-space(.), 'Profile updated successfully')]"
)


class TestProfileSaveChangesNoUpdate:
    """
    Test Case #264 - Save Changes with no Update Profile field populated.

    Azure DevOps Steps:
      Step 1 -> login_with_test_user and open_profile_page
      Step 2 -> clear update profile fields
      Step 3 -> click Save Changes
      Step 4 -> assert red error banner
      Step 5 -> assert user remains on /profile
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
    # Helper: Clear a React controlled input
    # ------------------------------------------------------------------
    def clear_controlled_input(self, driver, element):
        self.scroll_to_element(driver, element)
        driver.execute_script(
            """
            const input = arguments[0];
            const setter = Object.getOwnPropertyDescriptor(
              window.HTMLInputElement.prototype,
              'value'
            ).set;
            setter.call(input, '');
            input.dispatchEvent(new Event('input', { bubbles: true }));
            input.dispatchEvent(new Event('change', { bubbles: true }));
            """,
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
    # Step 1: Log in with a test user account
    # ------------------------------------------------------------------
    def login_with_test_user(self, driver, frontend_url):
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
        password_input.send_keys(TEST_PASSWORD)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_LOGIN_SUBMIT_BUTTON))
        )
        self.scroll_to_element(driver, submit_button)
        submit_button.click()

        wait.until(lambda d: "/login" not in d.current_url)

        assert "/login" not in driver.current_url, (
            "Login failed before profile update validation test. "
            f"Current URL: {driver.current_url}"
        )

        print(f"[STEP 1] Test user logged in with email: {TEST_EMAIL}")

    # ------------------------------------------------------------------
    # Step 1: Navigate to My Profile page
    # ------------------------------------------------------------------
    def open_profile_page(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        profile_url = self.url_for(frontend_url, "/profile")

        driver.get(profile_url)
        print(f"[STEP 1] My Profile page opened: {profile_url}")

        wait.until(EC.url_contains("/profile"))
        form = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_UPDATE_PROFILE_FORM))
        )
        heading = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_UPDATE_PROFILE_HEADING))
        )

        self.scroll_to_element(driver, heading)

        assert form.is_displayed(), "Update Profile form is not visible"
        print("[STEP 1] Update Profile form is visible")

    # ------------------------------------------------------------------
    # Step 2: Clear Update Profile fields
    # ------------------------------------------------------------------
    def clear_update_profile_fields(self, driver):
        wait = WebDriverWait(driver, 25)

        first_name = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_FIRST_NAME_INPUT))
        )
        last_name = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_LAST_NAME_INPUT))
        )
        phone = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_PHONE_INPUT))
        )

        initial_values = {
            "firstName": first_name.get_attribute("value") or "",
            "lastName": last_name.get_attribute("value") or "",
            "phone": phone.get_attribute("value") or "",
        }

        if not any(value.strip() for value in initial_values.values()):
            pytest.xfail(
                "The profile test user has no existing text fields to clear, "
                "so the Save Changes button stays disabled."
            )

        for field in [first_name, last_name, phone]:
            self.clear_controlled_input(driver, field)
            wait.until(lambda _driver: field.get_attribute("value") == "")

        print(f"[STEP 2] Profile fields cleared: {initial_values}")

    # ------------------------------------------------------------------
    # Step 4: Verify empty-update error banner
    # ------------------------------------------------------------------
    def assert_empty_update_error(self, driver):
        wait = WebDriverWait(driver, 25)

        error = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMPTY_UPDATE_ERROR))
        )
        error_text = error.text.strip()

        assert error_text == "Please update at least one field.", (
            f"Unexpected empty-update error message: '{error_text}'"
        )

        success_messages = [
            message
            for message in driver.find_elements(By.XPATH, XPATH_PROFILE_UPDATE_SUCCESS)
            if message.is_displayed()
        ]

        assert success_messages == [], (
            "Profile update success message was displayed even though no field "
            "was submitted."
        )

        print(f"[STEP 4] Error banner displayed: '{error_text}'")

    # ------------------------------------------------------------------
    # Test Case #264 / Task #265
    # ------------------------------------------------------------------
    def test_save_changes_with_no_profile_field_updated_is_rejected(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)

        self.clear_browser_session(driver, frontend_url)
        self.login_with_test_user(driver, frontend_url)
        self.open_profile_page(driver, frontend_url)
        self.clear_update_profile_fields(driver)

        save_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_SAVE_CHANGES_BUTTON))
        )
        self.scroll_to_element(driver, save_button)
        save_button.click()
        print("[STEP 3] Save Changes button clicked with empty profile fields")

        self.assert_empty_update_error(driver)

        assert "/profile" in driver.current_url, (
            "User should remain on My Profile page after empty update attempt, "
            f"but current URL is: {driver.current_url}"
        )

        print(f"[STEP 5] User remained on My Profile page: {driver.current_url}")
