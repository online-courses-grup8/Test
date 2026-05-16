"""
Test Case #200 / Task #217 - Join This Course redirects guest user to login
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/200

Flow:
1. Clear browser session cookies and storage
2. Navigate to a course detail page
3. Locate and click the "Join this Course" button
4. Verify unauthenticated user is redirected to login/sign-in
5. Verify the user does not reach checkout/payment
"""

from urllib.parse import parse_qs, urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


XPATH_COURSE_CARD = "//div[contains(@class,'ed-2-single-course')]"
XPATH_FIRST_COURSE_TITLE_LINK = (
    "("
    + XPATH_COURSE_CARD
    + "//h5/a[contains(@class,'hover:text-edpurple')]"
    + ")[1]"
)
XPATH_JOIN_THIS_COURSE_BUTTON = (
    "//button[contains("
    "translate(normalize-space(.), "
    "'abcdefghijklmnopqrstuvwxyz', "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), "
    "'JOIN THIS COURSE'"
    ")]"
)
XPATH_LOGIN_FORM_EMAIL_INPUT = "//input[@id='email']"


class TestJoinThisCourseUnauthenticated:
    """
    Test Case #200 - guest user clicks Join This Course

    Azure DevOps Steps:
      Step 1 -> clear_browser_session
      Step 2 -> open_first_course_detail_page
      Step 3 -> XPATH_JOIN_THIS_COURSE_BUTTON locator and click()
      Step 4 -> assert_login_redirect
      Step 5 -> log_redirect_back_parameter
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
    # Step 1: Open incognito-like clean state by clearing cookies/storage
    # ------------------------------------------------------------------
    def clear_browser_session(self, driver, frontend_url):
        base_url = frontend_url.rstrip("/")

        driver.get(base_url)
        driver.delete_all_cookies()
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")
        driver.get(base_url)

        cookies = driver.get_cookies()
        session_cookies = [
            cookie
            for cookie in cookies
            if "session-token" in cookie.get("name", "").lower()
        ]

        assert session_cookies == [], (
            "Expected no authenticated session cookie before guest flow, "
            f"but found: {session_cookies}"
        )

        print("[STEP 1] Browser storage cleared and no session cookie found")

    # ------------------------------------------------------------------
    # Step 2: Navigate to a course detail page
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

        title_link = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_FIRST_COURSE_TITLE_LINK))
        )
        course_title = title_link.text.strip()
        course_href = title_link.get_attribute("href")

        assert course_title != "", "Course title is empty"
        assert course_href is not None and course_href.strip() != "", (
            "Course detail link href is empty"
        )

        self.scroll_to_element(driver, title_link)
        title_link.click()

        wait.until(EC.url_contains("/courses/"))

        assert "404" not in driver.title, (
            f"404 error on course detail page. URL: {driver.current_url}"
        )

        print(f"[STEP 2] Course detail page opened: '{course_title}'")

        return course_title, driver.current_url

    # ------------------------------------------------------------------
    # Step 4: Verify redirect to login/sign-in and not checkout/payment
    # ------------------------------------------------------------------
    def assert_login_redirect(self, driver):
        wait = WebDriverWait(driver, 25)

        wait.until(
            lambda d: "/login" in d.current_url or "/sign-in" in d.current_url
        )

        current_url = driver.current_url

        assert "/login" in current_url or "/sign-in" in current_url, (
            "Expected guest user to be redirected to login/sign-in, "
            f"got: {current_url}"
        )

        assert "/checkout" not in urlparse(current_url).path, (
            "Guest user reached checkout route instead of login. "
            f"Current URL: {current_url}"
        )

        assert "/payment" not in urlparse(current_url).path, (
            "Guest user reached payment route instead of login. "
            f"Current URL: {current_url}"
        )

        login_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_LOGIN_FORM_EMAIL_INPUT))
        )

        assert login_input.is_displayed(), "Login page email input is not visible"

        print(f"[STEP 4] Guest user redirected to login: {current_url}")

    # ------------------------------------------------------------------
    # Step 5: Optional redirect-back parameter check
    # ------------------------------------------------------------------
    def log_redirect_back_parameter(self, driver):
        parsed_url = urlparse(driver.current_url)
        query = parse_qs(parsed_url.query)
        redirect_keys = ["callbackUrl", "redirect", "returnUrl", "next"]
        redirect_values = [
            value
            for key in redirect_keys
            for value in query.get(key, [])
            if value
        ]

        if redirect_values:
            print(f"[STEP 5] Redirect-back parameter found: {redirect_values[0]}")
        else:
            print("[STEP 5] Redirect-back parameter not present")

    # ------------------------------------------------------------------
    # Test Case #200 / Task #217
    # ------------------------------------------------------------------
    def test_join_this_course_redirects_guest_user_to_login(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)

        self.clear_browser_session(driver, frontend_url)
        course_title, detail_url = self.open_first_course_detail_page(
            driver,
            frontend_url,
        )

        join_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_JOIN_THIS_COURSE_BUTTON))
        )

        assert join_button.is_enabled(), "Join This Course button is not clickable"

        self.scroll_to_element(driver, join_button)
        print(f"[STEP 3] Join This Course button located for '{course_title}'")

        join_button.click()
        print(f"[STEP 3] Join This Course clicked from: {detail_url}")

        self.assert_login_redirect(driver)
        self.log_redirect_back_parameter(driver)
