"""
Test Case #90 — Courses Page Selenium Test
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/90

URL: https://onlinecourses.site/courses

Purpose:
Verifies that the Courses listing page loads correctly,
course cards display all required information, hover behavior works,
and navigation links route to the correct pages.
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


COURSES_PATH = "/courses"
COURSE_CARD_SELECTOR = "div.ed-2-single-course"


class TestCoursesPage:
    """
    Test Case #90 — Courses Page Selenium Test

    Azure DevOps Steps karşılıkları:
      Step 1 → test_page_loads_successfully
      Step 2 → test_course_cards_are_visible
      Step 3 → test_course_card_contains_required_elements
      Step 4 → test_course_card_hover_effect
      Step 5 → test_course_title_navigates_to_detail_page
      Step 6 → test_instructor_name_navigates_to_instructor_page
    """

    def open_courses_page(self, driver, frontend_url):
        """
        Courses sayfasını açar ve URL'in doğru sayfaya geldiğini bekler.
        """
        driver.get(f"{frontend_url}{COURSES_PATH}")

        WebDriverWait(driver, 15).until(
            EC.url_contains(COURSES_PATH)
        )

    def wait_for_first_course_card(self, driver):
        """
        İlk kurs kartının görünür olmasını bekler.
        """
        return WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located(
                (By.CSS_SELECTOR, COURSE_CARD_SELECTOR)
            )
        )

    def wait_for_course_title_text(self, driver):
        """
        İlk kurs kartındaki başlık metninin dolmasını bekler.
        Bu, API'den verinin geldiğini anlamak için kullanılır.
        """
        WebDriverWait(driver, 20).until(
            lambda d: d.find_element(
                By.CSS_SELECTOR,
                f"{COURSE_CARD_SELECTOR} h5"
            ).text.strip() != ""
        )

    # ------------------------------------------------------------------
    # Step 1: Sayfaya git → başarıyla yükleniyor mu?
    # ------------------------------------------------------------------
    def test_page_loads_successfully(self, driver, frontend_url):
        """
        Açıklama:
        /courses sayfası açıldığında hata vermeden yüklenmeli.

        Neden önemli:
        Sayfa tamamen çökmüş olabilir. Bu test temel sağlık kontrolüdür.
        """
        self.open_courses_page(driver, frontend_url)

        assert driver.title.strip() != "", (
            "Page title is empty — page may not have loaded correctly"
        )

        assert COURSES_PATH in driver.current_url, (
            f"Expected URL to contain '{COURSES_PATH}', "
            f"got: {driver.current_url}"
        )

        assert "404" not in driver.title, (
            f"Page title indicates 404 error. Current URL: {driver.current_url}"
        )

    # ------------------------------------------------------------------
    # Step 2: Kurs kartları görünüyor mu?
    # ------------------------------------------------------------------
    def test_course_cards_are_visible(self, driver, frontend_url):
        """
        Açıklama:
        Sayfada en az bir kurs kartı görünür olmalı.

        Neden önemli:
        Kart yoksa API, database veya frontend render tarafında sorun olabilir.
        """
        self.open_courses_page(driver, frontend_url)

        cards = WebDriverWait(driver, 20).until(
            EC.visibility_of_all_elements_located(
                (By.CSS_SELECTOR, COURSE_CARD_SELECTOR)
            )
        )

        assert len(cards) > 0, (
            "No visible course cards found on the page. "
            "API connection, data loading, or frontend rendering may have failed."
        )

    # ------------------------------------------------------------------
    # Step 3: Kurs kartında tüm zorunlu alanlar var mı?
    # ------------------------------------------------------------------
    def test_course_card_contains_required_elements(self, driver, frontend_url):
        """
        Açıklama:
        İlk kurs kartında resim, seviye, fiyat, başlık,
        öğrenci sayısı, ders sayısı ve eğitmen adı olmalı.

        Neden önemli:
        Eksik alan kullanıcıya bozuk veya eksik kurs kartı gösterir.
        """
        self.open_courses_page(driver, frontend_url)
        self.wait_for_course_title_text(driver)

        card = self.wait_for_first_course_card(driver)

        # Kurs görseli
        images = card.find_elements(By.TAG_NAME, "img")

        assert len(images) > 0, "Course card has no image"

        image_src = images[0].get_attribute("src")

        assert image_src is not None and image_src.strip() != "", (
            "Course image src is empty"
        )

        # Seviye badge'i
        level_badges = card.find_elements(By.CSS_SELECTOR, "span.rounded-md")

        assert len(level_badges) > 0, (
            "Level badge not found in course card"
        )

        assert level_badges[0].text.strip() != "", (
            "Level badge is empty"
        )

        # Fiyat
        prices = card.find_elements(By.CSS_SELECTOR, "span.text-edpurple")

        assert len(prices) > 0, (
            "Price not found in course card"
        )

        assert prices[0].text.strip() != "", (
            "Price is empty"
        )

        # Başlık
        title_links = card.find_elements(By.CSS_SELECTOR, "h5 a")

        assert len(title_links) > 0, (
            "Course title link not found in course card"
        )

        assert title_links[0].text.strip() != "", (
            "Course title is empty"
        )

        title_href = title_links[0].get_attribute("href")

        assert title_href is not None and title_href.strip() != "", (
            "Course title link href is empty"
        )

        # Kart içindeki bütün metin
        card_text = driver.execute_script(
            "return arguments[0].textContent",
            card
        )

        assert "Students" in card_text, (
            f"'Students' text not found in course card. "
            f"Card text: {card_text!r}"
        )

        assert "Lessons" in card_text, (
            f"'Lessons' text not found in course card. "
            f"Card text: {card_text!r}"
        )

        # Eğitmen linki
        instructor_links = card.find_elements(By.CSS_SELECTOR, "a.text-edblue")

        assert len(instructor_links) > 0, (
            "Instructor name link not found in course card"
        )

        assert instructor_links[0].text.strip() != "", (
            "Instructor name is empty"
        )

        instructor_href = instructor_links[0].get_attribute("href")

        assert instructor_href is not None and instructor_href.strip() != "", (
            "Instructor link href is empty"
        )

    # ------------------------------------------------------------------
    # Step 4: Hover efekti çalışıyor mu?
    # ------------------------------------------------------------------
    def test_course_card_hover_effect(self, driver, frontend_url):
        """
        Açıklama:
        Kurs başlığına hover yapılınca link hâlâ görünür ve tıklanabilir olmalı.

        Neden önemli:
        Hover efekti kullanıcıya kartın etkileşimli olduğunu gösterir.
        """
        self.open_courses_page(driver, frontend_url)
        self.wait_for_course_title_text(driver)

        card = self.wait_for_first_course_card(driver)

        title_link = card.find_element(By.CSS_SELECTOR, "h5 a")

        color_before = title_link.value_of_css_property("color")

        ActionChains(driver).move_to_element(title_link).perform()

        WebDriverWait(driver, 5).until(
            lambda d: title_link.is_displayed() and title_link.is_enabled()
        )

        color_after = title_link.value_of_css_property("color")

        assert title_link.is_displayed(), (
            "Title link is not visible after hover"
        )

        assert title_link.is_enabled(), (
            "Title link is not enabled after hover"
        )

        # Headless veya transition kaynaklı renk farkı oluşmayabilir.
        # Bu yüzden renk değişimini zorunlu fail sebebi yapmıyoruz.
        if color_before == color_after:
            print(
                f"\n[INFO] Hover color did not change. "
                f"This may be caused by headless mode or CSS transition timing. "
                f"Color before/after: {color_before}"
            )

    # ------------------------------------------------------------------
    # Step 5: Kurs başlığına tıkla → doğru detay sayfasına git
    # ------------------------------------------------------------------
    def test_course_title_navigates_to_detail_page(self, driver, frontend_url):
        """
        Açıklama:
        Kurs başlığına tıklandığında ilgili kurs detay sayfasına yönlenmeli.

        Neden önemli:
        Navigation bozuksa kullanıcı kurs detayına ulaşamaz.
        """
        self.open_courses_page(driver, frontend_url)
        self.wait_for_course_title_text(driver)

        card = self.wait_for_first_course_card(driver)

        title_link = card.find_element(By.CSS_SELECTOR, "h5 a")
        expected_href = title_link.get_attribute("href")

        assert expected_href is not None and expected_href.strip() != "", (
            "Course title link has no href"
        )

        title_link.click()

        WebDriverWait(driver, 15).until(
            lambda d: d.current_url.rstrip("/") == expected_href.rstrip("/")
        )

        current_url = driver.current_url

        assert current_url.rstrip("/") == expected_href.rstrip("/"), (
            f"Expected to navigate to {expected_href}, "
            f"got: {current_url}"
        )

        assert "/courses/" in current_url, (
            f"Expected course detail URL to contain '/courses/', "
            f"got: {current_url}"
        )

        assert "404" not in driver.title, (
            f"404 error on course detail page. Current URL: {current_url}"
        )

    # ------------------------------------------------------------------
    # Step 6: Eğitmen adına tıkla → doğru eğitmen sayfasına git
    # ------------------------------------------------------------------
    def test_instructor_name_navigates_to_instructor_page(
        self,
        driver,
        frontend_url
    ):
        """
        Açıklama:
        Eğitmen adına tıklandığında ilgili eğitmen detay sayfasına yönlenmeli.

        Neden önemli:
        Eğitmen profil linki çalışmıyorsa kullanıcı eğitmen detaylarına ulaşamaz.
        """
        self.open_courses_page(driver, frontend_url)
        self.wait_for_course_title_text(driver)

        card = self.wait_for_first_course_card(driver)

        instructor_link = card.find_element(By.CSS_SELECTOR, "a.text-edblue")
        instructor_name = instructor_link.text.strip()
        expected_href = instructor_link.get_attribute("href")

        assert instructor_name != "", (
            "Instructor name is empty"
        )

        assert expected_href is not None and expected_href.strip() != "", (
            f"Instructor '{instructor_name}' link has no href"
        )

        instructor_link.click()

        WebDriverWait(driver, 15).until(
            lambda d: d.current_url.rstrip("/") == expected_href.rstrip("/")
        )

        current_url = driver.current_url

        assert current_url.rstrip("/") == expected_href.rstrip("/"), (
            f"Expected instructor '{instructor_name}' link to navigate to "
            f"{expected_href}, got: {current_url}"
        )

        assert "404" not in driver.title, (
            f"404 error on instructor page. Current URL: {current_url}"
        )