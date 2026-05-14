"""
Test Case #100 — Contact Info Card Elements and Links
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/100

URL: https://onlinecourses.site/contact

Purpose:
Verifies that the Contact page loads correctly, the info card displays
phone number, email address and location, that phone and email links
have the correct href protocols (tel: / mailto:), and that the video
play button is visible and points to a valid URL.

Task #101 — test_contact_info_card_and_links()
"""

import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


CONTACT_URL = "https://onlinecourses.site/contact"

# Expected values (from ContactData.ts)
EXPECTED_PHONE    = "+208-555-0112"
EXPECTED_EMAIL    = "eventek@gmail.com"
EXPECTED_LOCATION = "Washington"        # partial match — covers address changes

# Contact info card locators (purple background section)
XPATH_INFO_CARD   = "//div[contains(@class,'bg-edpurple')]"

# Individual info item links — scoped to info card to avoid header phone/email
XPATH_PHONE_LINK  = "//div[contains(@class,'bg-edpurple')]//a[starts-with(@href,'tel:')]"
XPATH_EMAIL_LINK  = "//div[contains(@class,'bg-edpurple')]//a[starts-with(@href,'mailto:')]"

# Location item — no href, just text
XPATH_LOCATION_TEXT = "//*[contains(text(),'Washington')]"

# Video play button (fslightbox / YouTube link inside the card)
XPATH_VIDEO_BUTTON = "//a[@data-fslightbox and contains(@class,'rounded-full')]"


class TestContactInfoCard:
    """
    Test Case #100 — Contact Info Card Elements and Links

    Azure DevOps Steps karşılıkları:
      Step 1 → test_contact_info_card_and_links — sayfa yükle, kart görünür mü?
      Step 2 → test_contact_info_card_and_links — telefon, email, adres görünür mü?
      Step 3 → test_contact_info_card_and_links — tel: protokolü doğru mu?
      Step 4 → test_contact_info_card_and_links — mailto: protokolü doğru mu?
      Step 5 → test_contact_info_card_and_links — video play butonu görünür mü?
    """

    # ------------------------------------------------------------------
    # Helper: Scroll to element
    # ------------------------------------------------------------------
    def scroll_to_element(self, driver, element):
        driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            element
        )

    # ------------------------------------------------------------------
    # Test: Contact Info Card and Links
    # Covers WI #100 Steps 1–5
    # ------------------------------------------------------------------
    def test_contact_info_card_and_links(self, driver):
        """
        Description:
        Verifies that the contact page loads, the info card is visible,
        phone/email/location values are displayed, phone and email links
        use correct protocols (tel: / mailto:), and the video play button
        is present with a valid href.
        """
        wait = WebDriverWait(driver, 20)

        # ==============================================================
        # Step 1: Navigate to contact page — yükleniyor mu?
        # ==============================================================
        driver.get(CONTACT_URL)
        print(f"\n[ADIM] Contact sayfası açıldı: {CONTACT_URL}")

        wait.until(EC.url_contains("/contact"))

        assert "404" not in driver.title, (
            f"404 error on contact page. URL: {driver.current_url}"
        )

        assert driver.title.strip() != "", (
            "Contact page title is empty — page may not have loaded."
        )

        print(f"[ADIM] Sayfa başarıyla yüklendi. Başlık: '{driver.title}'")

        # Info card yüklensin bekle
        info_card = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_INFO_CARD))
        )

        assert info_card.is_displayed(), "Contact info card (purple section) is not visible"

        print("[Step 1] ✓ Sayfa yüklendi, info card görünür")
        time.sleep(2)

        # ==============================================================
        # Step 2: Telefon, email ve lokasyon değerleri görünür mü?
        # ==============================================================
        print("\n[Step 2] Contact card içerikleri kontrol ediliyor...")

        # Tüm card metnini al
        card_text = driver.execute_script("return arguments[0].textContent", info_card)

        assert EXPECTED_PHONE in card_text, (
            f"Phone number '{EXPECTED_PHONE}' not found in contact info card."
        )

        assert EXPECTED_EMAIL in card_text, (
            f"Email '{EXPECTED_EMAIL}' not found in contact info card."
        )

        assert EXPECTED_LOCATION in card_text, (
            f"Location text containing '{EXPECTED_LOCATION}' not found in contact info card."
        )

        print(f"[Step 2] ✓ Telefon     : '{EXPECTED_PHONE}' görünür")
        print(f"[Step 2] ✓ Email       : '{EXPECTED_EMAIL}' görünür")
        print(f"[Step 2] ✓ Lokasyon    : '{EXPECTED_LOCATION}' içeriyor")
        time.sleep(2)

        # ==============================================================
        # Step 3: Telefon linki tel: protokolünü tetikliyor mu?
        # ==============================================================
        print("\n[Step 3] Telefon linki kontrol ediliyor...")

        phone_link = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_PHONE_LINK))
        )

        self.scroll_to_element(driver, phone_link)

        phone_href = phone_link.get_attribute("href") or ""
        phone_text = phone_link.text.strip()

        assert phone_href.startswith("tel:"), (
            f"Phone link href should start with 'tel:', got: '{phone_href}'"
        )

        assert EXPECTED_PHONE.replace("-", "") in phone_href.replace("-", ""), (
            f"Phone href '{phone_href}' does not contain expected number '{EXPECTED_PHONE}'"
        )

        assert phone_link.is_displayed(), "Phone link is not visible"

        print(f"[Step 3] ✓ Telefon link href  : '{phone_href}'")
        print(f"[Step 3] ✓ Telefon link metni : '{phone_text}'")
        print(f"[Step 3] ✓ tel: protokolü doğru — tıklandığında telefon uygulaması açılır")
        time.sleep(2)

        # ==============================================================
        # Step 4: Email linki mailto: protokolünü tetikliyor mu?
        # ==============================================================
        print("\n[Step 4] Email linki kontrol ediliyor...")

        email_link = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_EMAIL_LINK))
        )

        self.scroll_to_element(driver, email_link)

        email_href = email_link.get_attribute("href") or ""
        email_text = email_link.text.strip()

        assert email_href.startswith("mailto:"), (
            f"Email link href should start with 'mailto:', got: '{email_href}'"
        )

        assert EXPECTED_EMAIL in email_href, (
            f"Email href '{email_href}' does not contain expected address '{EXPECTED_EMAIL}'"
        )

        assert email_link.is_displayed(), "Email link is not visible"

        print(f"[Step 4] ✓ Email link href  : '{email_href}'")
        print(f"[Step 4] ✓ Email link metni : '{email_text}'")
        print(f"[Step 4] ✓ mailto: protokolü doğru — tıklandığında mail uygulaması açılır")
        time.sleep(2)

        # ==============================================================
        # Step 5: Video play butonu görünür ve geçerli href'e sahip mi?
        # ==============================================================
        print("\n[Step 5] Video play butonu kontrol ediliyor...")

        video_button = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_VIDEO_BUTTON))
        )

        self.scroll_to_element(driver, video_button)

        video_href = video_button.get_attribute("href") or ""

        assert video_button.is_displayed(), "Video play button is not visible"

        assert video_href.strip() != "", (
            "Video play button has no href."
        )

        assert "youtu" in video_href or "http" in video_href, (
            f"Video play button href does not look like a valid URL: '{video_href}'"
        )

        # Play ikonu içinde olmalı
        play_icon = video_button.find_elements(By.XPATH, ".//i[contains(@class,'fa-play')]")

        assert len(play_icon) > 0, (
            "Video play button does not contain a play icon (fa-play)."
        )

        print(f"[Step 5] ✓ Video play butonu görünür")
        print(f"[Step 5] ✓ Video href         : '{video_href}'")
        print(f"[Step 5] ✓ Play ikonu mevcut")

        time.sleep(2)
        print("\n[Test] Tamamlandı.")
