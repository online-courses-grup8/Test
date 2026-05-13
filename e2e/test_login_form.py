"""
Test Case #131 — Login Form Validation & Successful Submission Test
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/131

URL: https://onlinecourses.site/login

Purpose:
Verifies that the Login form displays validation errors correctly,
handles invalid credentials gracefully, and successfully logs in
a registered user with valid credentials.

Task #132 — Two test functions:
  - test_login_form_validation()
  - test_login_form_successful_submission()

Validation notes:
  - Form uses noValidate — all validation is handled server-side via loginAction.
  - Empty email or invalid format  → inline error: "Enter a valid email address"
  - Empty password                 → inline error: "Password is required"
  - Non-empty but wrong password   → global alert: "Invalid email or password."
    (validateLoginForm has no minimum length check; short passwords are
     forwarded to NextAuth which returns CredentialsSignin error)
"""

import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


LOGIN_URL = "https://onlinecourses.site/login"

# Test credentials (registered user)
TEST_EMAIL    = "ozrdursun@gmail.com"
TEST_PASSWORD = "Dursun123."

# Form field locators
XPATH_EMAIL_INPUT    = "//input[@id='email']"
XPATH_PASSWORD_INPUT = "//input[@id='password']"
XPATH_SUBMIT_BUTTON  = "//main//button[@type='submit']"

# Error locators
# Inline field errors — rendered by Field component as <p class="text-[11px] text-red-500">
XPATH_EMAIL_ERROR    = "//label[normalize-space()='Email address']/following-sibling::p[contains(@class,'text-red')]"
XPATH_PASSWORD_ERROR = "//label[normalize-space()='Password']/following-sibling::p[contains(@class,'text-red')]"

# Global error banner — <p role="alert"> inside the form
XPATH_GLOBAL_ERROR   = "//p[@role='alert']"

# Any visible error on the page (inline OR global)
XPATH_ANY_ERROR      = "//*[contains(@class,'text-red') or @role='alert']"

# Success state — shown after successful login
XPATH_SUCCESS_HEADING = "//*[normalize-space()='Welcome back!']"


class TestLoginForm:
    """
    Test Case #131 — Login Form Validation & Successful Submission

    Azure DevOps Steps karşılıkları:
      Step 1 → navigate_to_login_page (her iki testte helper olarak kullanılır)
      Step 2 → test_login_form_validation  — boş form
      Step 3 → test_login_form_validation  — geçersiz email formatı
      Step 4 → test_login_form_validation  — kısa şifre (server-side hata)
      Step 5 → test_login_form_successful_submission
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
    # Helper: Navigate to login page
    # ------------------------------------------------------------------
    def navigate_to_login_page(self, driver):
        wait = WebDriverWait(driver, 20)

        driver.get(LOGIN_URL)
        print(f"\n[ADIM] Login sayfası açıldı: {LOGIN_URL}")

        wait.until(EC.url_contains("/login"))

        assert "404" not in driver.title, (
            f"404 error on login page. URL: {driver.current_url}"
        )

        email_input = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT))
        )

        assert email_input.is_displayed(), "Email input is not visible on login page"

        print(f"[ADIM] Login formu yüklendi: {driver.current_url}")

    # ------------------------------------------------------------------
    # Helper: Clear and fill a field
    # ------------------------------------------------------------------
    def fill_field(self, driver, xpath, value):
        field = driver.find_element(By.XPATH, xpath)
        self.scroll_to_element(driver, field)
        field.clear()
        if value:
            field.send_keys(value)

    # ------------------------------------------------------------------
    # Helper: Wait for any error to appear (inline or global)
    # ------------------------------------------------------------------
    def wait_for_error(self, driver, timeout=15):
        wait = WebDriverWait(driver, timeout)
        wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_ANY_ERROR))
        )

    # ------------------------------------------------------------------
    # Test 1: Login Form Validation
    # Covers WI #131 Steps 2, 3, 4
    # ------------------------------------------------------------------
    def test_login_form_validation(self, driver):
        """
        Description:
        Verifies that the login form correctly shows validation errors for:
          - Empty form submission (Step 2)
          - Invalid email format (Step 3)
          - Short/wrong password with valid email (Step 4)
        """
        wait = WebDriverWait(driver, 20)

        self.navigate_to_login_page(driver)

        submit_button = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_SUBMIT_BUTTON))
        )

        # ==============================================================
        # Step 2: Boş form gönder → validation hataları görünmeli
        # ==============================================================
        print("\n[Test 1 - Adım 2] Boş form gönderiliyor...")

        self.scroll_to_element(driver, submit_button)
        driver.execute_script("arguments[0].click();", submit_button)

        self.wait_for_error(driver)

        # Email inline error
        email_errors = driver.find_elements(By.XPATH, XPATH_EMAIL_ERROR)

        assert len(email_errors) > 0, (
            "Expected email validation error after empty form submit, but none found."
        )

        assert email_errors[0].text.strip() != "", (
            "Email validation error element is empty."
        )

        print(f"[Test 1 - Adım 2] Email hatası     : '{email_errors[0].text.strip()}'")

        # Password inline error
        password_errors = driver.find_elements(By.XPATH, XPATH_PASSWORD_ERROR)

        assert len(password_errors) > 0, (
            "Expected password validation error after empty form submit, but none found."
        )

        assert password_errors[0].text.strip() != "", (
            "Password validation error element is empty."
        )

        print(f"[Test 1 - Adım 2] Şifre hatası     : '{password_errors[0].text.strip()}'")

        assert "email" in email_errors[0].text.lower() or "valid" in email_errors[0].text.lower(), (
            f"Email error message is unexpected: '{email_errors[0].text.strip()}'"
        )

        assert "password" in password_errors[0].text.lower() or "required" in password_errors[0].text.lower(), (
            f"Password error message is unexpected: '{password_errors[0].text.strip()}'"
        )

        print("[Test 1 - Adım 2] ✓ Boş form validation çalışıyor")

        # ==============================================================
        # Step 3: Geçersiz email formatı → email hata mesajı görünmeli
        # ==============================================================
        print("\n[Test 1 - Adım 3] Geçersiz email formatı giriliyor...")

        driver.get(LOGIN_URL)
        wait.until(EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT)))

        self.fill_field(driver, XPATH_EMAIL_INPUT, "gecersiz-email")
        self.fill_field(driver, XPATH_PASSWORD_INPUT, "herhangi123")

        submit_button = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_SUBMIT_BUTTON))
        )
        self.scroll_to_element(driver, submit_button)
        driver.execute_script("arguments[0].click();", submit_button)

        self.wait_for_error(driver)

        email_errors_step3 = driver.find_elements(By.XPATH, XPATH_EMAIL_ERROR)

        assert len(email_errors_step3) > 0, (
            "Expected email format error after entering invalid email, but none found."
        )

        print(f"[Test 1 - Adım 3] Email format hatası: '{email_errors_step3[0].text.strip()}'")

        assert "valid" in email_errors_step3[0].text.lower() or "email" in email_errors_step3[0].text.lower(), (
            f"Expected email format error, got: '{email_errors_step3[0].text.strip()}'"
        )

        print("[Test 1 - Adım 3] ✓ Geçersiz email format validation çalışıyor")

        # ==============================================================
        # Step 4: Kısa şifre (5 karakterden az) → hata mesajı görünmeli
        # Not: validateLoginForm sadece boş kontrolü yapıyor.
        # Kısa şifre NextAuth'a iletilip "Invalid email or password." döner.
        # ==============================================================
        print("\n[Test 1 - Adım 4] Kısa şifre (3 karakter) giriliyor...")

        driver.get(LOGIN_URL)
        wait.until(EC.visibility_of_element_located((By.XPATH, XPATH_EMAIL_INPUT)))

        self.fill_field(driver, XPATH_EMAIL_INPUT, "test@example.com")
        self.fill_field(driver, XPATH_PASSWORD_INPUT, "abc")

        submit_button = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_SUBMIT_BUTTON))
        )
        self.scroll_to_element(driver, submit_button)
        driver.execute_script("arguments[0].click();", submit_button)

        # Kısa şifre → server'a gider → hata döner (inline veya global)
        self.wait_for_error(driver)

        # Global alert veya inline hata beklenir
        global_errors  = driver.find_elements(By.XPATH, XPATH_GLOBAL_ERROR)
        inline_errors  = driver.find_elements(By.XPATH, XPATH_PASSWORD_ERROR)
        any_errors     = driver.find_elements(By.XPATH, XPATH_ANY_ERROR)

        visible_errors = [
            el for el in any_errors
            if el.is_displayed() and el.text.strip() != ""
        ]

        assert len(visible_errors) > 0, (
            "Expected some error after entering a short password, but no error found. "
            "The form may have submitted successfully, which should not happen."
        )

        # Sayfa /login'de kalmalı (başarılı giriş yapılmamalı)
        assert "/login" in driver.current_url or driver.current_url.rstrip("/") == LOGIN_URL.rstrip("/"), (
            f"Expected to stay on login page after short password, but navigated to: {driver.current_url}"
        )

        error_texts = [el.text.strip() for el in visible_errors if el.text.strip()]
        print(f"[Test 1 - Adım 4] Kısa şifre hata mesajı(ları): {error_texts}")
        print("[Test 1 - Adım 4] ✓ Kısa şifre ile giriş engellendi")

        print("\n[Test 1] Tamamlandı.")

    # ------------------------------------------------------------------
    # Test 2: Login Form Successful Submission
    # Covers WI #131 Step 5
    # ------------------------------------------------------------------
    def test_login_form_successful_submission(self, driver):
        """
        Description:
        Verifies that a registered user can log in with valid credentials
        and is redirected to the home or dashboard page.

        Test credentials:
          Email    : ozrdursun@gmail.com
          Password : Dursun123.
        """
        wait = WebDriverWait(driver, 20)

        self.navigate_to_login_page(driver)

        print(f"\n[Test 2] Geçerli bilgilerle giriş yapılıyor...")
        print(f"[Test 2] Email   : '{TEST_EMAIL}'")

        self.fill_field(driver, XPATH_EMAIL_INPUT, TEST_EMAIL)
        self.fill_field(driver, XPATH_PASSWORD_INPUT, TEST_PASSWORD)

        submit_button = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_SUBMIT_BUTTON))
        )

        self.scroll_to_element(driver, submit_button)
        driver.execute_script("arguments[0].click();", submit_button)

        print("[Test 2] Sign in butonuna tıklandı, bekleniyor...")

        # Başarılı login → anasayfaya yönlenme VEYA success ekranı
        try:
            # Seçenek A: URL / adresine yönlenir
            wait.until(
                lambda d: d.current_url.rstrip("/") != LOGIN_URL.rstrip("/")
            )
            final_url = driver.current_url
            print(f"[Test 2] Yönlendirilen URL: {final_url}")

            assert "404" not in driver.title, (
                f"404 error after login. URL: {final_url}"
            )

            assert "/login" not in final_url, (
                f"Expected redirect away from /login after successful login, "
                f"but still on: {final_url}"
            )

            print(f"[Test 2] ✓ Başarıyla giriş yapıldı → {final_url}")

        except Exception:
            # Seçenek B: URL değişmeyip sayfada "Welcome back!" success ekranı çıkar
            success_heading = driver.find_elements(By.XPATH, XPATH_SUCCESS_HEADING)

            assert len(success_heading) > 0, (
                "Login did not redirect and no success message found. "
                f"Current URL: {driver.current_url}, Title: {driver.title}"
            )

            print(f"[Test 2] ✓ Başarıyla giriş yapıldı → success ekranı görüntülendi")

        # Hata mesajı olmamalı
        global_errors = driver.find_elements(By.XPATH, XPATH_GLOBAL_ERROR)
        visible_global_errors = [
            el for el in global_errors
            if el.is_displayed() and el.text.strip() != ""
        ]

        assert len(visible_global_errors) == 0, (
            f"Unexpected error after successful login: "
            f"{[el.text.strip() for el in visible_global_errors]}"
        )

        print("\n[Test 2] Tamamlandı.")
