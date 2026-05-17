"""
Test Case #147 - Successful Checkout Payment
Task #252 - Write Selenium Test for Successful Checkout Flow

Flow:
1. Log in with a registered user
2. Add a course to the cart from the course detail page
3. Open the cart drawer and click "Proceed to checkout"
4. Verify Order Review details
5. Continue to Payment and click Pay
6. Verify payment success and navigate to My Courses
"""

from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


TEST_EMAIL = "ozrdursun@gmail.com"
TEST_PASSWORD = "Dursun123."

XPATH_EMAIL_INPUT = "//input[@id='email']"
XPATH_PASSWORD_INPUT = "//input[@id='password']"
XPATH_LOGIN_SUBMIT = "//main//button[@type='submit']"
XPATH_LOGIN_ERROR = "//*[contains(@class,'text-red') or @role='alert']"
XPATH_LOGIN_SUCCESS_HEADING = "//*[normalize-space()='Welcome back!']"

XPATH_COURSE_CARD = "//div[contains(@class,'ed-2-single-course')]"
XPATH_COURSE_TITLE_LINKS = (
    XPATH_COURSE_CARD + "//h5/a[contains(@class,'hover:text-edpurple')]"
)
XPATH_ADD_TO_CART_BUTTON = (
    "//button[contains("
    "translate(normalize-space(.), "
    "'abcdefghijklmnopqrstuvwxyz', "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), "
    "'ADD TO CART'"
    ")]"
)

XPATH_CART_OPEN_BUTTON = (
    "//button[contains(@class,'ed-cart-opener-btn') "
    "or contains(@class,'ed-cart-opener')]"
)
XPATH_CART_DRAWER_TITLE = "//*[normalize-space()='My Cart List']"
XPATH_CART_OVERLAY = "//div[contains(@class,'bg-black/50')]"
XPATH_PROCEED_TO_CHECKOUT = (
    "//button[contains(translate(normalize-space(.), "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
    "'proceed to checkout')]"
)

XPATH_ORDER_REVIEW_TITLE = "//*[normalize-space()='Order Review']"
XPATH_ORDER_SUMMARY_LABELS = (
    "//*[normalize-space()='Subtotal' or normalize-space()='Shipping' "
    "or normalize-space()='Total' or contains(normalize-space(), 'Tax')]"
)
XPATH_CONTINUE_TO_PAYMENT = (
    "//button[contains(normalize-space(), 'Continue to Payment')]"
)
XPATH_PAYMENT_TITLE = "//*[normalize-space()='Payment']"
XPATH_PAY_BUTTON = (
    "//button[starts-with(normalize-space(), 'Pay $') "
    "or normalize-space()='Pay']"
)
XPATH_PAYMENT_SUCCESS = "//*[normalize-space()='Payment Successful!']"
XPATH_VIEW_COURSES = "//button[normalize-space()='View Courses']"
XPATH_MY_COURSES_HEADING = (
    "//*[normalize-space()='My Courses' or contains(normalize-space(), 'My Courses')]"
)


class TestSuccessfulCheckoutFlow:
    """
    Test Case #147 / Task #252 - Successful checkout flow.
    """

    def url_for(self, frontend_url, path):
        return frontend_url.rstrip("/") + path

    def scroll_to_element(self, driver, element):
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            element,
        )

    def click(self, driver, element):
        self.scroll_to_element(driver, element)
        driver.execute_script("arguments[0].click();", element)

    def fill_field(self, driver, xpath, value):
        field = driver.find_element(By.XPATH, xpath)
        self.scroll_to_element(driver, field)
        field.clear()
        field.send_keys(value)

    def login(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        login_url = self.url_for(frontend_url, "/login")

        driver.get(login_url)
        wait.until(
            lambda d: "/login" not in d.current_url
            or d.find_elements(By.XPATH, XPATH_EMAIL_INPUT)
        )

        if "/login" not in driver.current_url:
            print(f"[SETUP] User already logged in: {driver.current_url}")
            return

        self.fill_field(driver, XPATH_EMAIL_INPUT, TEST_EMAIL)
        self.fill_field(driver, XPATH_PASSWORD_INPUT, TEST_PASSWORD)

        submit_button = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_LOGIN_SUBMIT))
        )
        self.click(driver, submit_button)

        wait.until(
            lambda d: "/login" not in d.current_url
            or d.find_elements(By.XPATH, XPATH_LOGIN_SUCCESS_HEADING)
            or d.find_elements(By.XPATH, XPATH_LOGIN_ERROR)
        )

        visible_errors = [
            el.text.strip()
            for el in driver.find_elements(By.XPATH, XPATH_LOGIN_ERROR)
            if el.is_displayed() and el.text.strip()
        ]
        assert not visible_errors, (
            f"Login failed before checkout flow. Errors: {visible_errors}"
        )

        print(f"[STEP 1] Logged in with test user: {TEST_EMAIL}")

    def get_course_links(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        courses_url = self.url_for(frontend_url, "/courses")

        driver.get(courses_url)
        wait.until(EC.url_contains("/courses"))
        wait.until(EC.visibility_of_all_elements_located((By.XPATH, XPATH_COURSE_CARD)))

        course_links = []
        for title_link in driver.find_elements(By.XPATH, XPATH_COURSE_TITLE_LINKS):
            title = title_link.text.strip()
            href = title_link.get_attribute("href")
            if title and href:
                course_links.append((title, href))

        assert course_links, "No course links found on courses page"
        return course_links

    def add_course_to_cart(self, driver, course_title, course_href):
        wait = WebDriverWait(driver, 25)

        driver.get(course_href)
        wait.until(EC.url_contains("/courses/"))
        assert "404" not in driver.title, (
            f"404 error on course detail page. URL: {driver.current_url}"
        )

        add_to_cart = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_ADD_TO_CART_BUTTON))
        )
        assert add_to_cart.is_enabled(), "Add to cart button is disabled"
        self.click(driver, add_to_cart)

        print(f"[STEP 2] Add to cart clicked for: {course_title}")

    def close_cart_drawer(self, driver):
        overlays = driver.find_elements(By.XPATH, XPATH_CART_OVERLAY)
        visible_overlays = [overlay for overlay in overlays if overlay.is_displayed()]
        if visible_overlays:
            self.click(driver, visible_overlays[0])

    def open_cart_and_find_checkout_button(self, driver, course_title, timeout=15):
        wait = WebDriverWait(driver, timeout)

        cart_button = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_CART_OPEN_BUTTON))
        )
        self.click(driver, cart_button)

        wait.until(EC.visibility_of_element_located((By.XPATH, XPATH_CART_DRAWER_TITLE)))

        def checkout_button_ready(current_driver):
            buttons = current_driver.find_elements(By.XPATH, XPATH_PROCEED_TO_CHECKOUT)
            if not buttons:
                return False

            button = buttons[0]
            drawer_text = current_driver.find_element(By.TAG_NAME, "body").text
            if (
                button.is_displayed()
                and button.is_enabled()
                and course_title in drawer_text
            ):
                return button

            return False

        return wait.until(
            checkout_button_ready,
            message=(
                "Cart drawer did not show the added course with an enabled "
                "Proceed to checkout button."
            ),
        )

    def add_available_course_and_proceed_to_checkout(self, driver, frontend_url):
        course_links = self.get_course_links(driver, frontend_url)
        attempted_titles = []

        for course_title, course_href in course_links:
            attempted_titles.append(course_title)
            self.add_course_to_cart(driver, course_title, course_href)

            try:
                proceed_button = self.open_cart_and_find_checkout_button(
                    driver,
                    course_title,
                )
            except TimeoutException:
                print(
                    "[INFO] Course was not available in cart, trying next: "
                    f"{course_title}"
                )
                self.close_cart_drawer(driver)
                continue

            self.click(driver, proceed_button)
            wait = WebDriverWait(driver, 25)
            wait.until(EC.url_contains("/checkout"))
            print(f"[STEP 3] Proceeded to checkout: {driver.current_url}")
            return course_title

        raise AssertionError(
            "Could not add any listed course to the cart. "
            f"Attempted courses: {attempted_titles}"
        )

    def assert_order_review(self, driver, course_title):
        wait = WebDriverWait(driver, 25)

        wait.until(EC.visibility_of_element_located((By.XPATH, XPATH_ORDER_REVIEW_TITLE)))

        page_text = driver.find_element(By.TAG_NAME, "body").text
        assert course_title in page_text, (
            f"Expected course title '{course_title}' on Order Review page. "
            f"Page text: {page_text}"
        )

        summary_labels = driver.find_elements(By.XPATH, XPATH_ORDER_SUMMARY_LABELS)
        visible_labels = [
            label.text.strip()
            for label in summary_labels
            if label.is_displayed() and label.text.strip()
        ]

        assert {"Subtotal", "Shipping", "Total"}.issubset(set(visible_labels)), (
            f"Missing order summary labels. Visible labels: {visible_labels}"
        )
        assert any("Tax" in label for label in visible_labels), (
            f"Tax label is missing from order summary. Visible labels: {visible_labels}"
        )

        print("[STEP 4] Order Review shows course and price summary")

    def continue_to_payment(self, driver):
        wait = WebDriverWait(driver, 25)

        continue_button = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_CONTINUE_TO_PAYMENT))
        )
        self.click(driver, continue_button)

        wait.until(EC.visibility_of_element_located((By.XPATH, XPATH_PAYMENT_TITLE)))
        print("[STEP 5] Payment step is displayed")

    def pay_and_open_my_courses(self, driver):
        wait = WebDriverWait(driver, 30)

        pay_button = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_PAY_BUTTON))
        )
        assert pay_button.is_enabled(), "Pay button is disabled"
        self.click(driver, pay_button)

        wait.until(EC.visibility_of_element_located((By.XPATH, XPATH_PAYMENT_SUCCESS)))
        print("[STEP 6] Payment Successful confirmation is displayed")

        view_courses = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_VIEW_COURSES))
        )
        self.click(driver, view_courses)

        wait.until(EC.url_contains("/my-courses"))
        wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_MY_COURSES_HEADING))
        )

        assert "/login" not in driver.current_url, (
            f"User was redirected to login instead of My Courses: {driver.current_url}"
        )
        assert "404" not in driver.title, (
            f"404 error on My Courses page. URL: {driver.current_url}"
        )

        print(f"[STEP 7] User is redirected to My Courses: {driver.current_url}")

    def test_successful_checkout_flow(self, driver, frontend_url):
        """
        Verifies the full successful checkout journey.

        Note: The current UI shows a Payment Successful confirmation first.
        The View Courses button then completes the redirect to /my-courses.
        """
        self.login(driver, frontend_url)
        course_title = self.add_available_course_and_proceed_to_checkout(
            driver,
            frontend_url,
        )
        self.assert_order_review(driver, course_title)
        self.continue_to_payment(driver)
        self.pay_and_open_my_courses(driver)
