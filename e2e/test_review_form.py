"""
Test Case — Review Form Selenium Test

URL Flow:
1. Go to courses page
2. Open first course detail page
3. Scroll to review form
4. Test review form on course detail page

Purpose:
Verifies that the review form is visible,
required field validations work,
star rating can be selected,
and the form can be submitted with valid data.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


COURSES_URL = "https://onlinecourses.site/courses"

# Courses page locators
XPATH_COURSE_CARD = "//div[contains(@class,'ed-2-single-course')]"
XPATH_COURSE_TITLE_LINK = ".//h5/a[contains(@class,'hover:text-edpurple')]"

# Review form locators
XPATH_REVIEW_FORM_TITLE = "//*[contains(text(),'Write a Review')]"

XPATH_NAME_INPUT = "//input[@name='name' or @placeholder='Your Name']"
XPATH_EMAIL_INPUT = "//input[@name='email' or @placeholder='Your Email']"
XPATH_MESSAGE_INPUT = "//textarea[@name='message' or @placeholder='Your Message']"

XPATH_STAR_BUTTONS = "//div[contains(@class,'mb-[14px]')]//button[@type='button']"

XPATH_SUBMIT_BUTTON = "//button[@type='submit' and contains(@class,'bg-edpurple')]"


class TestReviewForm:
    """
    Review Form Selenium E2E Tests

    Test scenarios:
      1. Review form is visible
      2. Empty form validation works
      3. Missing email validation works
      4. Star rating selection works
      5. Valid form submission works
    """

    # ------------------------------------------------------------------
    # Helper method: Scroll to element
    # ------------------------------------------------------------------
    def scroll_to_element(self, driver, element):
        """
        Element sayfanın altında kalıyorsa görünür alana getirir.
        block: 'center' elementi ekranın ortasına yakın konumlandırır.
        """
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            element
        )

    # ------------------------------------------------------------------
    # Helper method: Open first course detail page
    # ------------------------------------------------------------------
    def open_first_course_detail_page(self, driver):
        wait = WebDriverWait(driver, 20)

        driver.get(COURSES_URL)
        print(f"\n[ADIM] Kurs listesi açıldı: {COURSES_URL}")

        cards = wait.until(
            EC.visibility_of_all_elements_located(
                (By.XPATH, XPATH_COURSE_CARD)
            )
        )

        assert len(cards) > 0, "Courses page has no visible course cards"

        first_card = cards[0]

        title_link = first_card.find_element(By.XPATH, XPATH_COURSE_TITLE_LINK)

        course_title = title_link.text.strip()
        course_href = title_link.get_attribute("href")

        assert course_title != "", "First course title is empty"

        assert course_href is not None and course_href.strip() != "", (
            "First course detail link href is empty"
        )

        print(f"[ADIM] İlk kursa gidiliyor : '{course_title}' → {course_href}")

        self.scroll_to_element(driver, title_link)
        driver.execute_script("arguments[0].click();", title_link)

        wait.until(EC.url_contains("/courses/"))

        print(f"[ADIM] Detay sayfası açıldı: {driver.current_url}")

        assert "/courses/" in driver.current_url, (
            f"Expected course detail page, got: {driver.current_url}"
        )

        assert "404" not in driver.title, (
            f"404 error on course detail page. URL: {driver.current_url}"
        )

    # ------------------------------------------------------------------
    # Helper method: Get review form
    # ------------------------------------------------------------------
    def get_review_form(self, driver):
        wait = WebDriverWait(driver, 20)

        form = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_REVIEW_FORM)
            )
        )

        self.scroll_to_element(driver, form)

        return form

    # ------------------------------------------------------------------
    # Helper method: Get star buttons (StarRating bileşeni form'un DIŞINDA
    # render edildiği için sayfa genelinden aranır)
    # ------------------------------------------------------------------
    def get_review_stars(self, driver):
        wait = WebDriverWait(driver, 20)

        stars = wait.until(
            EC.presence_of_all_elements_located(
                (By.XPATH, XPATH_STAR_BUTTONS)
            )
        )

        assert len(stars) == 5, (
            f"Expected 5 rating star buttons, found: {len(stars)}"
        )

        return stars

    # ------------------------------------------------------------------
    # Test 1: Review form görünür mü?
    # ------------------------------------------------------------------
    def test_form_is_visible(self, driver):
        """
        Description:
        Review form, rating stars and submit button should be visible
        on the course detail page.
        """
        wait = WebDriverWait(driver, 20)

        self.open_first_course_detail_page(driver)

        form_title = wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, XPATH_REVIEW_FORM_TITLE)
            )
        )

        self.scroll_to_element(driver, form_title)

        stars = self.get_review_stars(driver)

        submit_button = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_SUBMIT_BUTTON)
            )
        )

        self.scroll_to_element(driver, submit_button)

        print(f"[Test 1] Form başlığı        : '{form_title.text.strip()}'")
        print(f"[Test 1] Yıldız buton sayısı : {len(stars)}")
        print(f"[Test 1] Submit buton metni  : '{submit_button.text.strip()}'")

        assert form_title.is_displayed(), "Review form title is not visible"

        assert len(stars) >= 5, (
            f"Expected at least 5 rating stars, found: {len(stars)}"
        )

        assert submit_button.is_displayed(), "Submit button is not visible"

        assert submit_button.text.strip() != "", (
            "Submit button text is empty"
        )

        input("\n[Test 1] Tamamlandı — devam için Enter'a bas...")

    # ------------------------------------------------------------------
    # Test 2: Boş form validation çalışıyor mu?
    # ------------------------------------------------------------------
    def test_empty_form_validation(self, driver):
        """
        Description:
        If the form is submitted empty, HTML5 validation should prevent submit.
        """
        wait = WebDriverWait(driver, 20)

        self.open_first_course_detail_page(driver)

        name_input = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_NAME_INPUT)
            )
        )

        self.scroll_to_element(driver, name_input)

        submit_button = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_SUBMIT_BUTTON)
            )
        )

        self.scroll_to_element(driver, submit_button)
        submit_button.click()

        is_name_valid = driver.execute_script(
            "return arguments[0].checkValidity();",
            name_input
        )

        validation_message = driver.execute_script(
            "return arguments[0].validationMessage;",
            name_input
        )

        print(f"[Test 2] Boş formda ad alanı geçerli mi? : {is_name_valid}")
        print(f"[Test 2] Validation mesajı              : '{validation_message}'")

        assert is_name_valid is False, (
            "Empty form validation did not work. "
            "Name input should be invalid when empty."
        )

        input("\n[Test 2] Tamamlandı — devam için Enter'a bas...")

    # ------------------------------------------------------------------
    # Test 3: Email boşken validation çalışıyor mu?
    # ------------------------------------------------------------------
    def test_missing_email_validation(self, driver):
        """
        Description:
        If name and message are filled but email is empty,
        HTML5 validation should prevent submit.
        """
        wait = WebDriverWait(driver, 20)

        self.open_first_course_detail_page(driver)

        name_input = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_NAME_INPUT)
            )
        )

        email_input = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_EMAIL_INPUT)
            )
        )

        message_input = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_MESSAGE_INPUT)
            )
        )

        submit_button = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_SUBMIT_BUTTON)
            )
        )

        self.scroll_to_element(driver, name_input)

        name_input.clear()
        name_input.send_keys("Test Kullanıcı")

        email_input.clear()

        message_input.clear()
        message_input.send_keys("Bu bir test yorumudur.")

        self.scroll_to_element(driver, submit_button)
        submit_button.click()

        is_email_valid = driver.execute_script(
            "return arguments[0].checkValidity();",
            email_input
        )

        validation_message = driver.execute_script(
            "return arguments[0].validationMessage;",
            email_input
        )

        print(f"[Test 3] Email alanı geçerli mi boşken? : {is_email_valid}")
        print(f"[Test 3] Validation mesajı             : '{validation_message}'")

        assert is_email_valid is False, (
            "Missing email validation did not work. "
            "Email input should be invalid when empty."
        )

        input("\n[Test 3] Tamamlandı — devam için Enter'a bas...")

    # ------------------------------------------------------------------
    # Test 4: 4. yıldız seçimi gerçekten çalışıyor mu?
    # ------------------------------------------------------------------
    def test_star_rating_selection(self, driver):
        """
        Description:
        User should be able to select the 4th star rating.

        Important:
        Print message alone is not enough.
        This test checks the class after clicking the 4th star.
        """
        wait = WebDriverWait(driver, 20)

        self.open_first_course_detail_page(driver)

        stars = self.get_review_stars(driver)

        # Python index 0'dan başlar:
        # stars[0] = 1. yıldız
        # stars[1] = 2. yıldız
        # stars[2] = 3. yıldız
        # stars[3] = 4. yıldız
        fourth_star = stars[3]

        self.scroll_to_element(driver, fourth_star)

        # Tıklamadan önce içindeki <i> elementinin class'ını oku
        star_icon_before = fourth_star.find_element(By.XPATH, ".//i")
        class_before = star_icon_before.get_attribute("class") or ""

        driver.execute_script("arguments[0].click();", fourth_star)

        # Tıklandıktan sonra <i> elementi fa-solid (dolu yıldız) olmalı
        star_icon_after = fourth_star.find_element(By.XPATH, ".//i")

        wait.until(
            lambda d: "fa-solid" in (star_icon_after.get_attribute("class") or "")
        )

        class_after = star_icon_after.get_attribute("class") or ""

        print("[Test 4] 4. yıldıza tıklandı")
        print(f"[Test 4] Tıklama öncesi icon class : '{class_before}'")
        print(f"[Test 4] Tıklama sonrası icon class: '{class_after}'")

        assert "fa-solid" in class_after, (
            f"4. yıldıza tıklanınca fa-solid (dolu yıldız) bekleniyor. "
            f"Gerçek class: '{class_after}'"
        )

        input("\n[Test 4] Tamamlandı — devam için Enter'a bas...")

    # ------------------------------------------------------------------
    # Test 5: Geçerli form gönderimi
    # ------------------------------------------------------------------
    def test_valid_form_submission(self, driver):
        """
        Description:
        User should be able to submit review form with valid name,
        email, message and rating.
        """
        wait = WebDriverWait(driver, 20)

        self.open_first_course_detail_page(driver)

        name_input = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_NAME_INPUT)
            )
        )

        email_input = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_EMAIL_INPUT)
            )
        )

        message_input = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_MESSAGE_INPUT)
            )
        )

        stars = self.get_review_stars(driver)

        submit_button = wait.until(
            EC.presence_of_element_located(
                (By.XPATH, XPATH_SUBMIT_BUTTON)
            )
        )

        # 5. yıldızı seç
        fifth_star = stars[4]

        self.scroll_to_element(driver, fifth_star)
        driver.execute_script("arguments[0].click();", fifth_star)

        # Tıklandıktan sonra <i> elementi fa-solid olmalı
        fifth_star_icon = fifth_star.find_element(By.XPATH, ".//i")
        wait.until(
            lambda d: "fa-solid" in (fifth_star_icon.get_attribute("class") or "")
        )

        fifth_star_icon_class = fifth_star_icon.get_attribute("class") or ""

        print("[Test 5] 5 yıldız seçildi")
        print(f"[Test 5] 5. yıldız icon class: '{fifth_star_icon_class}'")

        test_name = "Test Kullanıcı"
        test_email = "testkullanici@example.com"
        test_message = "Bu kurs gerçekten harika! Çok şey öğrendim."

        self.scroll_to_element(driver, name_input)

        name_input.clear()
        name_input.send_keys(test_name)

        email_input.clear()
        email_input.send_keys(test_email)

        message_input.clear()
        message_input.send_keys(test_message)


        print("[Test 5] Form alanları dolduruldu")
        print(f"[Test 5] Ad      : '{test_name}'")
        print(f"[Test 5] Email   : '{test_email}'")
        print(f"[Test 5] Mesaj   : '{test_message}'")

        assert driver.execute_script(
            "return arguments[0].checkValidity();",
            name_input
        ) is True, "Name input is invalid even though it was filled"

        assert driver.execute_script(
            "return arguments[0].checkValidity();",
            email_input
        ) is True, "Email input is invalid even though it was filled correctly"

        assert driver.execute_script(
            "return arguments[0].checkValidity();",
            message_input
        ) is True, "Message input is invalid even though it was filled"

        current_url_before_submit = driver.current_url

        self.scroll_to_element(driver, submit_button)
        submit_button.click()

        print("[Test 5] Form gönderildi, Post Review tıklandı")

        wait.until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

        current_url_after_submit = driver.current_url

        print(f"[Test 5] Gönderim öncesi URL : {current_url_before_submit}")
        print(f"[Test 5] Gönderim sonrası URL: {current_url_after_submit}")
        input("\n[Test 5] Tamamlandı — devam için Enter'a bas...")

        assert "404" not in driver.title, (
            f"404 error after form submission. URL: {current_url_after_submit}"
        )

        assert "500" not in driver.title, (
            f"Server error after form submission. Title: {driver.title}"
        )

        assert "error" not in driver.title.lower(), (
            f"Error page title found after submission: {driver.title}"
        )

        assert "/courses/" in current_url_after_submit, (
            f"After review submission, expected to stay on course detail page. "
            f"Current URL: {current_url_after_submit}"
        )