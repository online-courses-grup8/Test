from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Kurs listesi sayfası — buradan ilk kursa geçilir
COURSES_LIST_URL = "https://onlinecourses.site/courses"

# --- XPath sabitleri ---
# Listede ilk kurs kartının başlık linki
XPATH_FIRST_COURSE_LINK = "(//div[contains(@class,'ed-2-single-course')]//h5/a)[1]"

# Review formu alanları
XPATH_FORM_TITLE     = "//h5[contains(text(),'Write a Review')]"
XPATH_NAME_INPUT     = "//input[@id='user-name']"
XPATH_EMAIL_INPUT    = "//input[@id='user-email']"
XPATH_MESSAGE_INPUT  = "//textarea[@id='user-message']"
XPATH_SUBMIT_BUTTON  = "//button[@type='submit' and contains(@class,'bg-edpurple')]"
# Yıldızlar: StarRating bileşenindeki 5 buton (type="button", isInteractive=true)
XPATH_STAR_BUTTONS   = "//div[contains(@class,'mb-[14px]')]//button[@type='button']"


class TestReviewForm:

    def open_course_page(self, driver):
        """Kurs listesinden ilk kursa giderek detay sayfasını açar."""
        driver.get(COURSES_LIST_URL)

        # İlk kurs kartının görünmesini bekle
        first_link = WebDriverWait(driver, 20).until(
            EC.element_to_be_clickable((By.XPATH, XPATH_FIRST_COURSE_LINK))
        )
        course_title = first_link.text.strip()
        course_url   = first_link.get_attribute("href")
        print(f"\n[ADIM] Kurs listesi açıldı: {COURSES_LIST_URL}")
        print(f"[ADIM] İlk kursa gidiliyor : '{course_title}'  →  {course_url}")

        first_link.click()

        # Detay sayfasında form başlığı görünene kadar bekle
        WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((By.XPATH, XPATH_FORM_TITLE))
        )
        print(f"[ADIM] Detay sayfası açıldı: {driver.current_url}")

    def scroll_to_form(self, driver):
        """Review formunu ekrana kaydırır."""
        form_title = driver.find_element(By.XPATH, XPATH_FORM_TITLE)
        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", form_title)
        WebDriverWait(driver, 5).until(
            EC.visibility_of_element_located((By.XPATH, XPATH_NAME_INPUT))
        )

    # ------------------------------------------------------------------ #
    # Test 1: Form başlığı ve alanlar sayfada görünüyor mu?
    # ------------------------------------------------------------------ #
    def test_form_is_visible(self, driver):
        self.open_course_page(driver)
        self.scroll_to_form(driver)

        form_title   = driver.find_element(By.XPATH, XPATH_FORM_TITLE)
        name_input   = driver.find_element(By.XPATH, XPATH_NAME_INPUT)
        email_input  = driver.find_element(By.XPATH, XPATH_EMAIL_INPUT)
        message_area = driver.find_element(By.XPATH, XPATH_MESSAGE_INPUT)
        submit_btn   = driver.find_element(By.XPATH, XPATH_SUBMIT_BUTTON)
        star_buttons = driver.find_elements(By.XPATH, XPATH_STAR_BUTTONS)

        print(f"[Test 1] Form başlığı : '{form_title.text}'")
        print(f"[Test 1] Yıldız buton sayısı : {len(star_buttons)}")
        print(f"[Test 1] Submit buton metni : '{submit_btn.text.strip()}'")

        assert form_title.is_displayed(),   "Form başlığı görünmüyor"
        assert name_input.is_displayed(),   "Ad alanı görünmüyor"
        assert email_input.is_displayed(),  "Email alanı görünmüyor"
        assert message_area.is_displayed(), "Mesaj alanı görünmüyor"
        assert submit_btn.is_displayed(),   "Submit butonu görünmüyor"
        assert len(star_buttons) == 5,      "5 yıldız butonu bekleniyor"

    # ------------------------------------------------------------------ #
    # Test 2: Boş form gönderildiğinde HTML5 zorunlu alan doğrulaması
    # ------------------------------------------------------------------ #
    def test_empty_form_validation(self, driver):
        self.open_course_page(driver)
        self.scroll_to_form(driver)

        submit_btn = driver.find_element(By.XPATH, XPATH_SUBMIT_BUTTON)
        submit_btn.click()

        name_input = driver.find_element(By.XPATH, XPATH_NAME_INPUT)
        is_valid = driver.execute_script("return arguments[0].checkValidity();", name_input)

        print(f"[Test 2] Boş formda ad alanı geçerli mi? : {is_valid}")

        assert not is_valid, "Boş ad alanıyla form gönderilmemeli (required doğrulaması çalışmalı)"

    # ------------------------------------------------------------------ #
    # Test 3: Sadece isim doldurulup gönderilirse email zorunlu doğrulaması
    # ------------------------------------------------------------------ #
    def test_missing_email_validation(self, driver):
        self.open_course_page(driver)
        self.scroll_to_form(driver)

        name_input = driver.find_element(By.XPATH, XPATH_NAME_INPUT)
        name_input.clear()
        name_input.send_keys("Test Kullanıcı")

        submit_btn = driver.find_element(By.XPATH, XPATH_SUBMIT_BUTTON)
        submit_btn.click()

        email_input = driver.find_element(By.XPATH, XPATH_EMAIL_INPUT)
        is_valid = driver.execute_script("return arguments[0].checkValidity();", email_input)

        print(f"[Test 3] Email alanı geçerli mi (boşken)? : {is_valid}")

        assert not is_valid, "Boş email alanıyla form gönderilmemeli"

    # ------------------------------------------------------------------ #
    # Test 4: Yıldız seçimi çalışıyor mu?
    # ------------------------------------------------------------------ #
    def test_star_rating_selection(self, driver):
        self.open_course_page(driver)
        self.scroll_to_form(driver)

        star_buttons = driver.find_elements(By.XPATH, XPATH_STAR_BUTTONS)

        # 4. yıldıza tıkla (index 3)
        target_star = star_buttons[3]
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", target_star)
        target_star.click()

        print(f"[Test 4] 4. yıldıza tıklandı")

        # Seçilen yıldızın içindeki i elementi fa-solid (dolu yıldız) olmalı
        star_icon = target_star.find_element(By.XPATH, ".//i")
        star_class = star_icon.get_attribute("class")

        print(f"[Test 4] 4. yıldız icon class: '{star_class}'")

        assert "fa-solid" in star_class, "4. yıldıza tıklanınca dolu yıldız (fa-solid) görünmeli"

    # ------------------------------------------------------------------ #
    # Test 5: Formu doldur ve gönder (submit sonrası sayfa bozulmamalı)
    # ------------------------------------------------------------------ #
    def test_valid_form_submission(self, driver):
        self.open_course_page(driver)
        self.scroll_to_form(driver)

        # 5 yıldız seç
        star_buttons = driver.find_elements(By.XPATH, XPATH_STAR_BUTTONS)
        star_buttons[4].click()
        print("[Test 5] 5 yıldız seçildi")

        # Alanları doldur
        name_input = driver.find_element(By.XPATH, XPATH_NAME_INPUT)
        name_input.clear()
        name_input.send_keys("Test Kullanıcı")

        email_input = driver.find_element(By.XPATH, XPATH_EMAIL_INPUT)
        email_input.clear()
        email_input.send_keys("testkullanici@example.com")

        message_area = driver.find_element(By.XPATH, XPATH_MESSAGE_INPUT)
        message_area.clear()
        message_area.send_keys("Bu kurs gerçekten harika! Çok şey öğrendim.")

        print("[Test 5] Form alanları dolduruldu")
        print(f"[Test 5] Ad      : '{name_input.get_attribute('value')}'")
        print(f"[Test 5] Email   : '{email_input.get_attribute('value')}'")
        print(f"[Test 5] Mesaj   : '{message_area.get_attribute('value')}'")

        # Submit et
        submit_btn = driver.find_element(By.XPATH, XPATH_SUBMIT_BUTTON)
        submit_btn.click()
        print("[Test 5] Form gönderildi (Post Review tıklandı)")

        # Sayfa çökmemeli; form başlığı hâlâ sayfada olmalı
        WebDriverWait(driver, 10).until(
            EC.visibility_of_element_located((By.XPATH, XPATH_FORM_TITLE))
        )
        print(f"[Test 5] Gönderim sonrası sayfa URL'si: {driver.current_url}")

        assert "onlinecourses.site" in driver.current_url, "Submit sonrası sayfa bozulmamalı"
