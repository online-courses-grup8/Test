"""
Test Case #206 / Task #210 - Contact form successful message submission
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/206

Flow:
1. Navigate to the Contact Us page
2. Enter a valid name
3. Enter a valid email
4. Enter a valid message
5. Click the Send Message button
6. Verify success feedback is displayed
"""

from datetime import datetime, timezone

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


XPATH_CONTACT_HEADING = "//*[normalize-space()='Ready to Get Started?']"
XPATH_CONTACT_FORM = (
    "//form[.//input[@id='user-name'] "
    "and .//input[@id='user-email'] "
    "and .//textarea[@id='user-message']]"
)
XPATH_NAME_INPUT = "//input[@id='user-name']"
XPATH_EMAIL_INPUT = "//input[@id='user-email']"
XPATH_MESSAGE_INPUT = "//textarea[@id='user-message']"
XPATH_SEND_MESSAGE_BUTTON = XPATH_CONTACT_FORM + "//button[@type='submit']"
XPATH_SUCCESS_TOAST = "//*[normalize-space()='Your message has been sent successfully!']"
XPATH_FIELD_ERRORS = XPATH_CONTACT_FORM + "//*[contains(@class,'text-red-500')]"


class TestContactFormSuccessfulSubmission:
    """
    Test Case #206 - Contact Us form successful submission

    Azure DevOps Steps:
      Step 1 -> open_contact_page
      Step 2 -> fill name
      Step 3 -> fill email
      Step 4 -> fill message
      Step 5 -> click Send Message
      Step 6 -> assert success feedback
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

        heading = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CONTACT_HEADING))
        )
        form = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CONTACT_FORM))
        )

        assert heading.is_displayed(), "Contact page heading is not visible"
        assert form.is_displayed(), "Contact form is not visible"

        print("[STEP 1] Contact heading and form are visible")

    # ------------------------------------------------------------------
    # Test Case #206 / Task #210
    # ------------------------------------------------------------------
    def test_contact_form_successful_message_submission(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)
        unique_suffix = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        valid_name = "John Doe"
        valid_email = f"john.selenium.{unique_suffix}@test.com"
        valid_message = (
            "Please send me details about the online course programs. "
            "This is a valid Selenium test message."
        )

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
        print(f"[STEP 2] Valid name entered: '{valid_name}'")

        email_input.clear()
        email_input.send_keys(valid_email)
        print(f"[STEP 3] Valid email entered: '{valid_email}'")

        message_input.clear()
        message_input.send_keys(valid_message)
        print("[STEP 4] Valid message entered")

        send_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_SEND_MESSAGE_BUTTON))
        )

        self.scroll_to_element(driver, send_button)
        send_button.click()
        print("[STEP 5] Send Message button clicked")

        success_toast = WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.XPATH, XPATH_SUCCESS_TOAST))
        )
        success_text = success_toast.text.strip()

        assert "successfully" in success_text.lower(), (
            f"Expected success feedback after valid submit, got: '{success_text}'"
        )

        assert "/contact" in driver.current_url, (
            "Contact form success should stay on contact page or show feedback, "
            f"but navigated to: {driver.current_url}"
        )

        visible_errors = [
            error
            for error in driver.find_elements(By.XPATH, XPATH_FIELD_ERRORS)
            if error.is_displayed() and error.text.strip()
        ]

        assert visible_errors == [], (
            "Validation errors were displayed after valid submit: "
            f"{[error.text.strip() for error in visible_errors]}"
        )

        wait.until(lambda d: name_input.get_attribute("value") == "")
        wait.until(lambda d: email_input.get_attribute("value") == "")
        wait.until(lambda d: message_input.get_attribute("value") == "")

        print(f"[STEP 6] Success feedback displayed: '{success_text}'")
        print("[STEP 6] Form fields were cleared after successful submission")
