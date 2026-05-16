"""
Test Case #134 / Task #135 - Write a Review Form Validation and Submission

Flow:
1. Navigate to a course detail page
2. Click Post Review without filling any fields and verify required-field errors
3. Select a star rating, fill name/email/message, submit, and verify success
"""

from uuid import uuid4

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


COURSES_URL = "https://onlinecourses.site/courses"

XPATH_COURSE_CARD = "//div[contains(@class,'ed-2-single-course')]"
XPATH_FIRST_COURSE_TITLE_LINK = (
    "(" + XPATH_COURSE_CARD + "//h5/a[contains(@class,'hover:text-edpurple')])[1]"
)

XPATH_REVIEW_TITLE = "//h5[normalize-space()='Write a Review']"
XPATH_REVIEW_FORM = XPATH_REVIEW_TITLE + "/following-sibling::form"
XPATH_NAME_INPUT = XPATH_REVIEW_FORM + "//input[@id='user-name' or @placeholder='Your Name']"
XPATH_EMAIL_INPUT = XPATH_REVIEW_FORM + "//input[@id='user-email' or @placeholder='Your Email']"
XPATH_MESSAGE_INPUT = (
    XPATH_REVIEW_FORM + "//textarea[@id='user-message' or @placeholder='Your Message']"
)
XPATH_STAR_BUTTONS = (
    XPATH_REVIEW_TITLE
    + "/following-sibling::div[contains(@class,'mb-[14px]')]//button[@type='button']"
)
XPATH_SUBMIT_BUTTON = (
    XPATH_REVIEW_FORM + "//button[@type='submit' and contains(., 'Post Review')]"
)

XPATH_NAME_ERROR = (
    XPATH_REVIEW_FORM + "//label[@for='user-name']/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_EMAIL_ERROR = (
    XPATH_REVIEW_FORM + "//label[@for='user-email']/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_MESSAGE_ERROR = (
    XPATH_REVIEW_FORM + "//label[@for='user-message']/following-sibling::p[contains(@class,'text-red')]"
)
XPATH_SUCCESS_TOAST = "//*[contains(., 'Your message has been sent successfully!')]"


class TestReviewForm:
    """
    Review form Selenium E2E test for Test Case #134 / Task #135.
    """

    def scroll_to_element(self, driver, element):
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            element,
        )

    def click_with_js(self, driver, element):
        self.scroll_to_element(driver, element)
        driver.execute_script("arguments[0].click();", element)

    def open_first_course_detail_page(self, driver):
        wait = WebDriverWait(driver, 25)

        driver.get(COURSES_URL)
        print(f"\n[STEP 1] Courses page opened: {COURSES_URL}")

        title_link = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_FIRST_COURSE_TITLE_LINK))
        )

        course_title = title_link.text.strip()
        course_href = title_link.get_attribute("href") or ""

        assert course_title != "", "First course title is empty"
        assert "/courses/" in course_href, (
            f"Expected first course href to contain '/courses/', got: {course_href}"
        )

        driver.get(course_href)
        wait.until(EC.url_contains("/courses/"))

        assert "404" not in driver.title, (
            f"404 error on course detail page. URL: {driver.current_url}"
        )

        wait.until(EC.visibility_of_element_located((By.XPATH, XPATH_REVIEW_TITLE)))

        print(f"[STEP 1] Course detail page opened: {driver.current_url}")
        print(f"[STEP 1] Course title             : {course_title}")

    def wait_for_review_form(self, driver):
        wait = WebDriverWait(driver, 25)

        form = wait.until(EC.visibility_of_element_located((By.XPATH, XPATH_REVIEW_FORM)))
        self.scroll_to_element(driver, form)

        stars = wait.until(
            EC.presence_of_all_elements_located((By.XPATH, XPATH_STAR_BUTTONS))
        )
        assert len(stars) == 5, f"Expected 5 star buttons, found: {len(stars)}"

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_SUBMIT_BUTTON))
        )

        assert submit_button.is_displayed(), "Post Review button is not visible"

        print("[STEP 1] Review form is visible")

    def wait_for_required_field_errors(self, driver):
        wait = WebDriverWait(driver, 25)

        name_error = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_NAME_ERROR))
        )
        email_error = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_ERROR))
        )
        message_error = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_MESSAGE_ERROR))
        )

        errors = [name_error.text.strip(), email_error.text.strip(), message_error.text.strip()]

        assert all(errors), f"Expected visible validation messages, got: {errors}"

        print(f"[STEP 2] Required field errors displayed: {errors}")

    def fill_review_form(self, driver):
        wait = WebDriverWait(driver, 25)

        name_input = wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_NAME_INPUT)))
        email_input = wait.until(EC.element_to_be_clickable((By.XPATH, XPATH_EMAIL_INPUT)))
        message_input = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_MESSAGE_INPUT))
        )

        test_name = "Selenium Review User"
        test_email = f"selenium.review.{uuid4().hex[:8]}@example.com"
        test_message = "This course review was submitted by Selenium automation."

        self.scroll_to_element(driver, name_input)
        name_input.clear()
        name_input.send_keys(test_name)

        email_input.clear()
        email_input.send_keys(test_email)

        message_input.clear()
        message_input.send_keys(test_message)

        for field, field_name in (
            (name_input, "name"),
            (email_input, "email"),
            (message_input, "message"),
        ):
            assert driver.execute_script("return arguments[0].checkValidity();", field), (
                f"{field_name} input is invalid after being filled"
            )

        print("[STEP 3] Review form fields filled")
        print(f"[STEP 3] Name   : {test_name}")
        print(f"[STEP 3] Email  : {test_email}")

    def select_star_rating(self, driver, rating_index=4):
        wait = WebDriverWait(driver, 25)

        stars = wait.until(
            EC.presence_of_all_elements_located((By.XPATH, XPATH_STAR_BUTTONS))
        )
        assert len(stars) == 5, f"Expected 5 star buttons, found: {len(stars)}"

        selected_star = stars[rating_index]
        self.click_with_js(driver, selected_star)

        selected_icon = selected_star.find_element(By.XPATH, ".//i")
        wait.until(lambda _: "fa-solid" in (selected_icon.get_attribute("class") or ""))

        icon_class = selected_icon.get_attribute("class") or ""
        assert "fa-solid" in icon_class, (
            f"Expected selected star to be filled, got class: {icon_class}"
        )

        print(f"[STEP 3] Star rating selected: {rating_index + 1}")

    def test_review_form_validation_and_submission(self, driver):
        """
        Covers Test Case #134:
          Step 1 - Navigate to a course detail page
          Step 2 - Submit empty review form and verify validation errors
          Step 3 - Fill valid review data and verify successful submission
        """
        wait = WebDriverWait(driver, 25)

        self.open_first_course_detail_page(driver)
        self.wait_for_review_form(driver)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_SUBMIT_BUTTON))
        )
        self.click_with_js(driver, submit_button)
        print("[STEP 2] Empty Post Review submitted")

        self.wait_for_required_field_errors(driver)

        self.select_star_rating(driver, rating_index=4)
        self.fill_review_form(driver)

        submit_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_SUBMIT_BUTTON))
        )
        self.click_with_js(driver, submit_button)
        print("[STEP 3] Valid Post Review submitted")

        success_toast = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_SUCCESS_TOAST))
        )

        assert success_toast.is_displayed(), "Success toast is not visible"
        assert "/courses/" in driver.current_url, (
            f"Expected to stay on course detail page, got: {driver.current_url}"
        )

        print("[STEP 3] Success message displayed")
