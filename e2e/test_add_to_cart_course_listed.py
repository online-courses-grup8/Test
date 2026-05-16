"""
Test Case #198 / Task #215 - Added course is listed in the cart
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/198

Flow:
1. Navigate to a course detail page
2. Locate the "Add to cart" button
3. Click the button
4. Open the cart drawer
5. Verify the added course is listed in the cart
"""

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
XPATH_ADD_TO_CART_BUTTON = (
    "//button[contains("
    "translate(normalize-space(.), "
    "'abcdefghijklmnopqrstuvwxyz', "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'), "
    "'ADD TO CART'"
    ")]"
)
XPATH_CART_OPEN_BUTTON = "//button[contains(@class,'ed-cart-opener-btn')]"
XPATH_CART_DRAWER_PANEL = (
    "//*[normalize-space()='My Cart List']"
    "/ancestor::div[contains(@class,'right-0') and contains(@class,'top-0')]"
)


class TestAddToCartCourseListed:
    """
    Test Case #198 - Add to Cart added course is listed in the cart

    Azure DevOps Steps:
      Step 1 -> open_first_course_detail_page
      Step 2 -> XPATH_ADD_TO_CART_BUTTON locator
      Step 3 -> add_button.click()
      Step 4 -> assert_course_listed_in_cart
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
    # Helper: Start with a clean guest cart
    # ------------------------------------------------------------------
    def clear_cart_state(self, driver, frontend_url):
        base_url = frontend_url.rstrip("/")

        driver.get(base_url)
        driver.delete_all_cookies()
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")

        local_cart = driver.execute_script(
            "return window.localStorage.getItem('ed_cart_items');"
        )

        assert local_cart is None, (
            "Expected local cart storage to be empty before test, "
            f"but found: {local_cart}"
        )

        print("[SETUP] Browser storage cleared for a clean cart")

    # ------------------------------------------------------------------
    # Step 1: Navigate to the course detail page
    # ------------------------------------------------------------------
    def open_first_course_detail_page(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        courses_url = self.url_for(frontend_url, "/courses")

        driver.get(courses_url)
        print(f"[STEP 1] Courses page opened: {courses_url}")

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

        print(f"[STEP 1] Course detail page opened: '{course_title}'")

        return course_title

    # ------------------------------------------------------------------
    # Step 4: Verify the course is listed in the cart drawer
    # ------------------------------------------------------------------
    def assert_course_listed_in_cart(self, driver, course_title):
        wait = WebDriverWait(driver, 25)

        wait.until(
            lambda d: course_title
            in (d.execute_script("return window.localStorage.getItem('ed_cart_items');") or "")
        )

        cart_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_CART_OPEN_BUTTON))
        )
        self.scroll_to_element(driver, cart_button)
        cart_button.click()

        drawer = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_CART_DRAWER_PANEL))
        )

        wait.until(lambda d: course_title in drawer.text)

        assert course_title in drawer.text, (
            f"Expected course '{course_title}' to be listed in cart drawer. "
            f"Drawer text: {drawer.text}"
        )

        assert "proceed to checkout" in drawer.text.lower(), (
            "Cart drawer did not show checkout action after adding a course."
        )

        print(f"[STEP 4] Added course is listed in cart: '{course_title}'")

    # ------------------------------------------------------------------
    # Test Case #198 / Task #215
    # ------------------------------------------------------------------
    def test_add_to_cart_added_course_is_listed_in_cart(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)

        self.clear_cart_state(driver, frontend_url)
        course_title = self.open_first_course_detail_page(driver, frontend_url)

        add_to_cart_button = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_ADD_TO_CART_BUTTON))
        )

        assert add_to_cart_button.is_enabled(), "Add to Cart button is not clickable"

        self.scroll_to_element(driver, add_to_cart_button)
        print(f"[STEP 2] Add to Cart button located for '{course_title}'")

        add_to_cart_button.click()
        print("[STEP 3] Add to Cart button clicked")

        self.assert_course_listed_in_cart(driver, course_title)
