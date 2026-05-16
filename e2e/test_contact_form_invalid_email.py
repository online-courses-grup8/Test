"""
Test Case / Task #209 - Contact form invalid email validation
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/209

Flow:
1. Navigate to the Contact Us page
2. Enter a valid name and message
3. Enter an invalid email format
4. Click the Send Message button
5. Verify form submission is blocked
6. Verify email validation error is displayed
"""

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
XPATH_EMAIL_ERROR = (
    "//input[@id='user-email']"
    "/following-sibling::p[contains(@class,'text-red-500')]"
)


class TestContactFormInvalidEmail:
    """
    Task #209 - Contact Us form invalid email validation

    Azure DevOps Steps:
      Step 1 -> open_contact_page
      Step 2 -> fill valid name and message
      Step 3 -> fill invalid email
      Step 4 -> click Send Message
      Step 5 -> assert form values remain / URL stays on contact
      Step 6 -> assert email validation error is visible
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
    # Test Case / Task #209
    # ------------------------------------------------------------------
    def test_invalid_email_validation_blocks_contact_form_submission(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)
        invalid_email = "invalid-email-format"
        valid_name = "Selenium Tester"
        valid_message = "Please send me more information about the courses."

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
        email_input.send_keys(invalid_email)

        message_input.clear()
        message_input.send_keys(valid_message)

        print("[STEP 2] Valid name and message entered")
        print(f"[STEP 3] Invalid email entered: '{invalid_email}'")

        send_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_SEND_MESSAGE_BUTTON))
        )

        self.scroll_to_element(driver, send_button)
        send_button.click()

        print("[STEP 4] Send Message button clicked")

        email_error = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_ERROR))
        )
        error_text = email_error.text.strip()

        assert error_text != "", "Email validation error is empty"

        assert "email" in error_text.lower() or "valid" in error_text.lower(), (
            f"Unexpected email validation error text: '{error_text}'"
        )

        assert "/contact" in driver.current_url, (
            "Form with invalid email should stay on contact page, "
            f"but navigated to: {driver.current_url}"
        )

        assert email_input.get_attribute("value") == invalid_email, (
            "Form appears to have been cleared after invalid email submit; "
            "submission should be blocked."
        )

        assert message_input.get_attribute("value") == valid_message, (
            "Message field was cleared after invalid email submit; "
            "submission should be blocked."
        )

        print(f"[STEP 5] Form submission blocked on: {driver.current_url}")
        print(f"[STEP 6] Email validation error displayed: '{error_text}'")
