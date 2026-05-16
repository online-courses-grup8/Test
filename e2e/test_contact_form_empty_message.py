"""
Test Case #207 / Task #211 - Contact form message field required validation
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/207

Flow:
1. Navigate to the Contact Us page
2. Enter a valid name and email
3. Leave the message textarea empty
4. Click the Send Message button
5. Verify form submission is blocked
6. Verify message validation error is displayed
"""

from datetime import datetime, timezone

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


XPATH_CONTACT_FORM = (
    "//form[.//input[@id='user-name'] "
    "and .//input[@id='user-email'] "
    "and .//textarea[@id='user-message']]"
)
XPATH_NAME_INPUT = "//input[@id='user-name']"
XPATH_EMAIL_INPUT = "//input[@id='user-email']"
XPATH_MESSAGE_INPUT = "//textarea[@id='user-message']"
XPATH_SEND_MESSAGE_BUTTON = XPATH_CONTACT_FORM + "//button[@type='submit']"
XPATH_MESSAGE_ERROR = (
    "//textarea[@id='user-message']"
    "/following-sibling::p[contains(@class,'text-red-500')]"
)
XPATH_SUCCESS_TOAST = "//*[normalize-space()='Your message has been sent successfully!']"


class TestContactFormEmptyMessage:
    """
    Test Case #207 - Contact Us submit with message field empty only

    Azure DevOps Steps:
      Step 1 -> open_contact_page
      Step 2 -> fill valid name and email
      Step 3 -> leave message empty
      Step 4 -> click Send Message
      Step 5 -> assert form remains on contact and values are not cleared
      Step 6 -> assert message validation error is visible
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
    # Step 1: Navigate to Contact Us page
    # ------------------------------------------------------------------
    def open_contact_page(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        contact_url = self.url_for(frontend_url, "/contact")

        driver.get(contact_url)
        print(f"\n[STEP 1] Contact page opened: {contact_url}")

        wait.until(EC.url_contains("/contact"))

        assert "404" not in driver.title, (
            f"404 error on contact page. URL: {driver.current_url}"
        )

        form = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CONTACT_FORM))
        )

        assert form.is_displayed(), "Contact form is not visible on contact page"

        print("[STEP 1] Contact form is visible")

    # ------------------------------------------------------------------
    # Test Case #207 / Task #211
    # ------------------------------------------------------------------
    def test_contact_form_blocks_submission_when_message_is_empty(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)
        unique_suffix = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        valid_name = "Selenium Tester"
        valid_email = f"selenium.message.empty.{unique_suffix}@test.com"

        self.open_contact_page(driver, frontend_url)

        name_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_NAME_INPUT))
        )
        email_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT))
        )
        message_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_MESSAGE_INPUT))
        )

        self.scroll_to_element(driver, name_input)

        name_input.clear()
        name_input.send_keys(valid_name)

        email_input.clear()
        email_input.send_keys(valid_email)

        message_input.clear()

        print("[STEP 2] Valid name and email entered")
        print("[STEP 3] Message textarea left empty")

        send_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_SEND_MESSAGE_BUTTON))
        )

        self.scroll_to_element(driver, send_button)
        send_button.click()

        print("[STEP 4] Send Message button clicked")

        message_error = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_MESSAGE_ERROR))
        )
        error_text = message_error.text.strip()

        assert error_text != "", "Message validation error is empty"

        normalized_error = error_text.lower()

        assert (
            "message" in normalized_error
            or "required" in normalized_error
            or "blank" in normalized_error
        ), (
            f"Unexpected message validation error text: '{error_text}'"
        )

        assert "/contact" in driver.current_url, (
            "Form with empty message should stay on contact page, "
            f"but navigated to: {driver.current_url}"
        )

        assert name_input.get_attribute("value") == valid_name, (
            "Name field was cleared after empty message submit; "
            "submission should be blocked."
        )

        assert email_input.get_attribute("value") == valid_email, (
            "Email field was cleared after empty message submit; "
            "submission should be blocked."
        )

        assert message_input.get_attribute("value") == "", (
            "Message field should remain empty for this validation scenario."
        )

        success_messages = [
            toast
            for toast in driver.find_elements(By.XPATH, XPATH_SUCCESS_TOAST)
            if toast.is_displayed()
        ]

        assert success_messages == [], (
            "Success feedback was displayed even though message field was empty."
        )

        print(f"[STEP 5] Form submission blocked on: {driver.current_url}")
        print(f"[STEP 6] Message validation error displayed: '{error_text}'")
