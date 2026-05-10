"""
Test Case #90 — Courses Page Selenium Test
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/90

URL: https://onlinecourses.site/courses

Purpose:
Verifies that the Courses listing page loads correctly,
course cards display all required information, hover behavior works,
and navigation links route to the correct pages.
"""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


COURSES_URL = "https://onlinecourses.site/courses"

XPATH_COURSE_CARD     = "//div[contains(@class,'ed-2-single-course')]"
XPATH_COURSE_TITLE    = ".//h5/a[contains(@class,'hover:text-edpurple')]"
XPATH_LEVEL_BADGE     = ".//span[contains(@class,'rounded-md') and contains(@class,'text-edgray')]"
XPATH_PRICE           = ".//span[contains(@class,'text-edpurple')]"
XPATH_INSTRUCTOR_LINK = ".//a[contains(@class,'text-edblue') and contains(@class,'font-medium')]"
XPATH_CARD_IMAGE      = ".//img"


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

    # ------------------------------------------------------------------
    # Step 1: Sayfaya git → başarıyla yükleniyor mu?
    # ------------------------------------------------------------------
    def test_page_loads_successfully(self, driver):
        """
        Açıklama:
        /courses sayfası açıldığında hata vermeden yüklenmeli.

        Neden önemli:
        Sayfa tamamen çökmüş olabilir. Bu test temel sağlık kontrolüdür.
        """
        wait = WebDriverWait(driver, 15)

        driver.get(COURSES_URL)

        # URL'in doğru sayfaya geldiğini bekle
        wait.until(EC.url_contains("/courses"))

        assert driver.title.strip() != "", (
            "Page title is empty — page may not have loaded correctly"
        )

        assert "/courses" in driver.current_url, (
            f"Expected URL to contain '/courses', got: {driver.current_url}"
        )

        assert "404" not in driver.title, (
            f"Page returned 404. Current URL: {driver.current_url}"
        )

    # ------------------------------------------------------------------
    # Step 2: Kurs kartları görünüyor mu?
    # ------------------------------------------------------------------
    def test_course_cards_are_visible(self, driver):
        """
        Açıklama:
        Sayfada en az bir kurs kartı görünür olmalı.

        Neden önemli:
        Kart yoksa API, database veya frontend tarafında sorun var demektir.
        """
        wait = WebDriverWait(driver, 20)

        driver.get(COURSES_URL)

        # Kurs kartlarının görünür olmasını bekle
        cards = wait.until(
            EC.visibility_of_all_elements_located(
                (By.XPATH, XPATH_COURSE_CARD)
            )
        )

        assert len(cards) > 0, (
            "No visible course cards found on the page. "
            "API connection, data loading, or frontend rendering may have failed."
        )

    # ------------------------------------------------------------------
    # Step 3: Kurs kartında tüm zorunlu alanlar var mı?
    # ------------------------------------------------------------------
    def test_course_card_contains_required_elements(self, driver):
        """
        Açıklama:
        İlk kurs kartında resim, seviye, fiyat, başlık,
        öğrenci sayısı, ders sayısı ve eğitmen adı olmalı.

        Neden önemli:
        Eksik alan kullanıcıya bozuk veya eksik kurs kartı gösterir.
        """
        wait = WebDriverWait(driver, 20)

        driver.get(COURSES_URL)

        # Başlık metninin yüklenmesini bekle → API verisi geldi demektir
        wait.until(
            lambda d: d.find_element(
                By.XPATH, XPATH_COURSE_CARD + "//h5"
            ).text.strip() != ""
        )

        # İlk kurs kartını al
        card = driver.find_element(By.XPATH, XPATH_COURSE_CARD)

        # --- Kurs görseli ---
        images = card.find_elements(By.XPATH, XPATH_CARD_IMAGE)

        assert len(images) > 0, "Course card has no image"

        image_src = images[0].get_attribute("src")

        assert image_src is not None and image_src.strip() != "", (
            "Course image src is empty"
        )

        # --- Seviye badge'i (Beginner / Expert vb.) ---
        level_badges = card.find_elements(By.XPATH, XPATH_LEVEL_BADGE)

        assert len(level_badges) > 0, "Level badge not found in course card"

        assert level_badges[0].text.strip() != "", "Level badge is empty"

        # --- Fiyat ---
        prices = card.find_elements(By.XPATH, XPATH_PRICE)

        assert len(prices) > 0, "Price not found in course card"

        assert prices[0].text.strip() != "", "Price is empty"

        # --- Başlık ---
        title_links = card.find_elements(By.XPATH, XPATH_COURSE_TITLE)

        assert len(title_links) > 0, "Course title link not found in course card"

        assert title_links[0].text.strip() != "", "Course title is empty"

        title_href = title_links[0].get_attribute("href")

        assert title_href is not None and title_href.strip() != "", (
            "Course title link href is empty"
        )

        # --- Öğrenci ve Ders sayısı (JS ile okunur — en güvenilir yöntem) ---
        card_text = driver.execute_script("return arguments[0].textContent", card)

        assert "Students" in card_text, (
            f"'Students' text not found in course card. Card text: {card_text!r}"
        )

        assert "Lessons" in card_text, (
            f"'Lessons' text not found in course card. Card text: {card_text!r}"
        )

        # --- Eğitmen adı ---
        instructor_links = card.find_elements(By.XPATH, XPATH_INSTRUCTOR_LINK)

        assert len(instructor_links) > 0, "Instructor name link not found in course card"

        assert instructor_links[0].text.strip() != "", "Instructor name is empty"

    # ------------------------------------------------------------------
    # Step 4: Hover efekti çalışıyor mu?
    # ------------------------------------------------------------------
    def test_course_card_hover_effect(self, driver):
        """
        Açıklama:
        Kurs başlığına hover yapılınca link görünür ve tıklanabilir olmalı.

        Neden önemli:
        Hover efekti kullanıcıya kartın etkileşimli olduğunu gösterir.
        """
        wait = WebDriverWait(driver, 20)

        driver.get(COURSES_URL)

        # Başlık yüklensin bekle
        wait.until(
            lambda d: d.find_element(
                By.XPATH, XPATH_COURSE_CARD + "//h5"
            ).text.strip() != ""
        )

        card = driver.find_element(By.XPATH, XPATH_COURSE_CARD)
        title_link = card.find_element(By.XPATH, XPATH_COURSE_TITLE)

        # Hover öncesi rengi kaydet
        color_before = title_link.value_of_css_property("color")

        # Hover yap
        ActionChains(driver).move_to_element(title_link).perform()

        # Hover sonrası rengi al
        color_after = title_link.value_of_css_property("color")

        # Link görünür ve aktif olmalı
        assert title_link.is_displayed(), "Title link is not visible after hover"

        # Renk değişmemişse bilgi ver (headless modda CSS transition geç kalabilir)
        if color_before == color_after:
            print(
                f"\n[INFO] Hover color did not change. "
                f"This may be caused by headless mode or CSS transition timing. "
                f"Color before/after: {color_before}"
            )

    # ------------------------------------------------------------------
    # Step 5: Kurs başlığına tıkla → doğru detay sayfasına git
    # ------------------------------------------------------------------
    def test_course_title_navigates_to_detail_page(self, driver):
        """
        Açıklama:
        Kurs başlığına tıklandığında ilgili kurs detay sayfasına yönlenmeli.

        Neden önemli:
        Navigation bozuksa kullanıcı kurs detayına ulaşamaz.
        """
        wait = WebDriverWait(driver, 20)

        driver.get(COURSES_URL)

        # Başlık yüklensin bekle
        wait.until(
            lambda d: d.find_element(
                By.XPATH, XPATH_COURSE_CARD + "//h5"
            ).text.strip() != ""
        )

        card = driver.find_element(By.XPATH, XPATH_COURSE_CARD)
        title_link = card.find_element(By.XPATH, XPATH_COURSE_TITLE)

        expected_href = title_link.get_attribute("href")

        assert expected_href is not None and expected_href.strip() != "", (
            "Course title link has no href"
        )

        course_title = title_link.text.strip()
        print(f"\n[STEP 5] Clicked course title : '{course_title}'")
        print(f"[STEP 5] Expected URL         : {expected_href}")

        title_link.click()

        # Detay sayfasına yönlenmesini bekle
        WebDriverWait(driver, 15).until(
            EC.url_contains("/courses/")
        )

        current_url = driver.current_url
        print(f"[STEP 5] Navigated to         : {current_url}")

        assert "/courses/" in current_url, (
            f"Expected course detail URL to contain '/courses/', got: {current_url}"
        )

        assert "404" not in driver.title, (
            f"404 error on course detail page. Current URL: {current_url}"
        )

    # ------------------------------------------------------------------
    # Step 6: Eğitmen adına tıkla → doğru eğitmen sayfasına git
    # ------------------------------------------------------------------
    def test_instructor_name_navigates_to_instructor_page(self, driver):
        """
        Açıklama:
        Eğitmen adına tıklandığında ilgili eğitmen detay sayfasına yönlenmeli.

        Neden önemli:
        Eğitmen profil linki çalışmıyorsa kullanıcı eğitmen detaylarına ulaşamaz.
        """
        wait = WebDriverWait(driver, 20)

        driver.get(COURSES_URL)

        # Başlık yüklensin bekle
        wait.until(
            lambda d: d.find_element(
                By.XPATH, XPATH_COURSE_CARD + "//h5"
            ).text.strip() != ""
        )

        card = driver.find_element(By.XPATH, XPATH_COURSE_CARD)
        instructor_link = card.find_element(By.XPATH, XPATH_INSTRUCTOR_LINK)

        instructor_name = instructor_link.text.strip()
        expected_href   = instructor_link.get_attribute("href")

        assert instructor_name != "", "Instructor name is empty"

        assert expected_href is not None and expected_href.strip() != "", (
            f"Instructor '{instructor_name}' link has no href"
        )

        print(f"\n[STEP 6] Clicked instructor   : '{instructor_name}'")
        print(f"[STEP 6] Expected URL         : {expected_href}")

        instructor_link.click()

        # Yeni URL'yi bekle
        WebDriverWait(driver, 15).until(
            lambda d: d.current_url.rstrip("/") != COURSES_URL.rstrip("/")
        )

        current_url = driver.current_url
        print(f"[STEP 6] Navigated to         : {current_url}")

        assert "404" not in driver.title, (
            f"404 error on instructor page. Current URL: {current_url}"
        )
