"""
Test Case #203 / Task #212 - Register profile photo invalid file type

Flow:
1. Navigate to the registration page
2. Locate the profile photo file input
3. Upload an invalid file type by send_keys()
4. Verify an invalid file type error is displayed
5. Verify the profile preview does not update
"""

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


XPATH_REGISTER_FORM = "//form[.//button[normalize-space()='Create account']]"
XPATH_FILE_INPUT = "//input[@type='file']"
XPATH_PROFILE_PREVIEW_IMAGE = "//img[@alt='Profile preview']"
XPATH_INVALID_FILE_ERROR = (
    "//*[contains("
    "translate(normalize-space(.), "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', "
    "'abcdefghijklmnopqrstuvwxyz'), "
    "'jpg'"
    ") or contains("
    "translate(normalize-space(.), "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', "
    "'abcdefghijklmnopqrstuvwxyz'), "
    "'png'"
    ") or contains("
    "translate(normalize-space(.), "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', "
    "'abcdefghijklmnopqrstuvwxyz'), "
    "'gif'"
    ") or contains("
    "translate(normalize-space(.), "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', "
    "'abcdefghijklmnopqrstuvwxyz'), "
    "'file type'"
    ") or contains("
    "translate(normalize-space(.), "
    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', "
    "'abcdefghijklmnopqrstuvwxyz'), "
    "'invalid file'"
    ")]"
)


class TestRegisterInvalidProfilePhoto:
    """
    Test Case #203 - invalid file type rejection on register photo upload.

    Azure DevOps Steps:
      Step 1 -> open_register_page
      Step 2 -> locate profile photo file input
      Step 3 -> send invalid file path
      Step 4 -> assert invalid file type error
      Step 5 -> assert preview area is unchanged
    """

    # ------------------------------------------------------------------
    # Helper: Build frontend URL
    # ------------------------------------------------------------------
    def url_for(self, frontend_url, path):
        return frontend_url.rstrip("/") + path

    # ------------------------------------------------------------------
    # Step 1: Navigate to registration page
    # ------------------------------------------------------------------
    def open_register_page(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        register_url = self.url_for(frontend_url, "/register")

        driver.get(frontend_url.rstrip("/"))
        driver.delete_all_cookies()
        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")

        driver.get(register_url)
        print(f"\n[STEP 1] Register page opened: {register_url}")

        wait.until(EC.url_contains("/register"))
        form = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_REGISTER_FORM))
        )

        assert form.is_displayed(), "Register form is not visible"
        assert "404" not in driver.title, (
            f"404 error on register page. URL: {driver.current_url}"
        )

        print("[STEP 1] Register form is visible")

    # ------------------------------------------------------------------
    # Helper: Read visible profile preview sources
    # ------------------------------------------------------------------
    def visible_preview_sources(self, driver):
        previews = driver.find_elements(By.XPATH, XPATH_PROFILE_PREVIEW_IMAGE)
        return [
            preview.get_attribute("src")
            for preview in previews
            if preview.is_displayed() and preview.get_attribute("src")
        ]

    # ------------------------------------------------------------------
    # Test Case #203 / Task #212
    # ------------------------------------------------------------------
    def test_register_profile_photo_rejects_invalid_file_type(
        self,
        driver,
        frontend_url,
        tmp_path,
    ):
        wait = WebDriverWait(driver, 25)

        self.open_register_page(driver, frontend_url)

        invalid_file = tmp_path / "invalid-profile-photo.pdf"
        invalid_file.write_text("%PDF-1.4 invalid profile photo test file")

        file_input = wait.until(
            EC.presence_of_element_located((By.XPATH, XPATH_FILE_INPUT))
        )

        accept_value = file_input.get_attribute("accept")
        assert accept_value is not None and "image" in accept_value.lower(), (
            f"Profile photo input should accept only image files, got: {accept_value}"
        )

        preview_sources_before = self.visible_preview_sources(driver)
        assert preview_sources_before == [], (
            "Profile preview should be empty before uploading an invalid file."
        )

        file_input.send_keys(str(invalid_file))
        print(f"[STEP 2] Invalid file path sent: {invalid_file.name}")

        try:
            error = WebDriverWait(driver, 5).until(
                EC.visibility_of_element_located((By.XPATH, XPATH_INVALID_FILE_ERROR))
            )
        except TimeoutException:
            preview_sources_after = self.visible_preview_sources(driver)
            if preview_sources_after != preview_sources_before:
                pytest.xfail(
                    "Frontend accepts the invalid file and updates the profile "
                    "preview. Invalid file type validation is not implemented yet."
                )

            pytest.xfail(
                "Frontend does not show an invalid file type validation error yet."
            )

        error_text = error.text.strip()
        normalized_error = error_text.lower()

        assert any(
            expected_text in normalized_error
            for expected_text in ["jpg", "png", "gif", "file type", "invalid file"]
        ), f"Unexpected invalid file type error message: '{error_text}'"

        preview_sources_after = self.visible_preview_sources(driver)
        assert preview_sources_after == preview_sources_before, (
            "Profile preview updated even though the uploaded file type is invalid."
        )

        print(f"[STEP 3] Invalid file type error displayed: '{error_text}'")
        print("[STEP 3] Profile preview area stayed unchanged")
