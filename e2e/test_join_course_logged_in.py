"""
Test Case #199 — Join This Course redirects logged-in user to checkout
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/199

Flow:
1. Log in with a registered test user
2. Navigate to a course detail page
3. Locate and click the "Join this Course" button
4. Assert that the user is redirected to checkout/payment
5. Verify the selected course details are displayed in the checkout form
"""

import os

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


TEST_EMAIL = os.environ.get("TEST_EMAIL", "ozrdursun@gmail.com")
TEST_PASSWORD = os.environ.get("TEST_PASSWORD", "Dursun123.")

XPATH_EMAIL_INPUT = "//input[@id='email']"
XPATH_PASSWORD_INPUT = "//input[@id='password']"
XPATH_LOGIN_SUBMIT_BUTTON = "//main//button[@type='submit']"

XPATH_COURSE_CARD = "//div[contains(@class,'ed-2-single-course')]"
XPATH_COURSE_TITLE = ".//h5/a[contains(@class,'hover:text-edpurple')]"
XPATH_COURSE_PRICE = ".//span[contains(@class,'text-edpurple')]"
XPATH_JOIN_THIS_COURSE_BUTTON = (
    "//button[contains("
    "translate(normalize-space(.), "
    "'abcdefghijklmnopqrstuvwxyz', "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), "
    "'JOIN THIS COURSE'"
    ")]"
)

XPATH_CHECKOUT_HEADING = (
    "//*[normalize-space()='Checkout' or normalize-space()='Order Review' "
    "or normalize-space()='Payment']"
)


class TestJoinThisCourseLoggedIn:
    """
    Test Case #199 — logged-in user clicks Join This Course

    Azure DevOps Steps karşılıkları:
      Step 1 → login_with_test_user
      Step 2 → open_first_course_detail_page
      Step 3 → XPATH_JOIN_THIS_COURSE_BUTTON locator
      Step 4 → button.click()
      Step 5 → assert_checkout_url
      Step 6 → assert_course_details_on_checkout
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
    # Helper: Validate authenticated session through protected route
    # ------------------------------------------------------------------
    def assert_authenticated_session(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        checkout_url = self.url_for(frontend_url, "/checkout")

        driver.get(checkout_url)

        wait.until(lambda d: "/login" in d.current_url or "/checkout" in d.current_url)

        assert "/login" not in driver.current_url, (
            "Authenticated session was expected, but protected checkout route "
            f"redirected to login. Current URL: {driver.current_url}"
        )

        print(f"[STEP 1] Session validated via protected route: {driver.current_url}")

    # ------------------------------------------------------------------
    # Step 1: Log in with a test user account
    # ------------------------------------------------------------------
    def login_with_test_user(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        login_url = self.url_for(frontend_url, "/login")

        driver.get(login_url)
        print(f"\n[STEP 1] Login page opened: {login_url}")

        # If a previous session is already authenticated, middleware redirects
        # away from /login. In that case, the session is already valid.
        if "/login" not in driver.current_url:
            self.assert_authenticated_session(driver, frontend_url)
            return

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

        wait.until(lambda d: "/login" not in d.current_url)

        self.assert_authenticated_session(driver, frontend_url)

    # ------------------------------------------------------------------
    # Step 2: Navigate to the course detail page
    # ------------------------------------------------------------------
    def open_first_course_detail_page(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        courses_url = self.url_for(frontend_url, "/courses")

        driver.get(courses_url)
        print(f"[STEP 2] Courses page opened: {courses_url}")

        cards = wait.until(
            EC.visibility_of_all_elements_located((By.XPATH, XPATH_COURSE_CARD))
        )

        assert len(cards) > 0, "No visible course cards found on courses page"

        first_card = cards[0]
        title_link = first_card.find_element(By.XPATH, XPATH_COURSE_TITLE)
        price = first_card.find_element(By.XPATH, XPATH_COURSE_PRICE).text.strip()
        course_title = title_link.text.strip()
        course_href = title_link.get_attribute("href")

        assert course_title != "", "Course title is empty"
        assert price != "", "Course price is empty"
        assert course_href is not None and course_href.strip() != "", (
            "Course detail link href is empty"
        )

        print(f"[STEP 2] Course selected: '{course_title}' ({price})")
        print(f"[STEP 2] Detail URL     : {course_href}")

        self.scroll_to_element(driver, title_link)
        title_link.click()

        wait.until(EC.url_contains("/courses/"))

        assert "404" not in driver.title, (
            f"404 error on course detail page. URL: {driver.current_url}"
        )

        return course_title, price

    # ------------------------------------------------------------------
    # Step 5: Assert the current URL
    # ------------------------------------------------------------------
    def assert_checkout_url(self, driver):
        current_url = driver.current_url

        assert "/checkout" in current_url or "/payment" in current_url, (
            "Expected URL to contain '/checkout' or '/payment' after clicking "
            f"Join This Course, got: {current_url}"
        )

        assert "/login" not in current_url, (
            "User was redirected to login instead of checkout; session may not "
            f"be authenticated. Current URL: {current_url}"
        )

        print(f"[STEP 5] Redirected to checkout/payment URL: {current_url}")

    # ------------------------------------------------------------------
    # Step 6: Verify course details are displayed on checkout/payment page
    # ------------------------------------------------------------------
    def assert_course_details_on_checkout(self, driver, course_title, price):
        wait = WebDriverWait(driver, 25)

        wait.until(EC.visibility_of_element_located((By.XPATH, XPATH_CHECKOUT_HEADING)))
        wait.until(lambda d: course_title in d.find_element(By.TAG_NAME, "body").text)

        body_text = driver.find_element(By.TAG_NAME, "body").text
        normalized_price = price.replace("$", "").strip()

        assert course_title in body_text, (
            f"Expected course title '{course_title}' on checkout page."
        )

        assert price in body_text or normalized_price in body_text, (
            f"Expected course price '{price}' on checkout page."
        )

        print("[STEP 6] Course title and price are visible on checkout page")

    # ------------------------------------------------------------------
    # Test Case #199
    # ------------------------------------------------------------------
    def test_join_this_course_redirects_logged_in_user_to_checkout(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)

        self.login_with_test_user(driver, frontend_url)
        course_title, price = self.open_first_course_detail_page(driver, frontend_url)

        join_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_JOIN_THIS_COURSE_BUTTON))
        )

        assert join_button.is_enabled(), "Join This Course button is not clickable"

        self.scroll_to_element(driver, join_button)
        print("[STEP 3] Join This Course button located and clickable")

        join_button.click()
        print("[STEP 4] Join This Course button clicked")

        wait.until(
            lambda d: "/checkout" in d.current_url or "/payment" in d.current_url
        )

        self.assert_checkout_url(driver)
        self.assert_course_details_on_checkout(driver, course_title, price)
