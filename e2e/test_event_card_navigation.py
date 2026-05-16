"""
Test Case #195 / Task #221 - Event Card Navigation to Details Page
Azure DevOps Work Item: https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/195

Flow:
1. Navigate to the Events listing page
2. Locate an event card by its title link
3. Click directly on the event title
4. Verify the URL contains the event slug
5. Verify the details page heading matches the clicked card title
"""

from urllib.parse import urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


XPATH_EVENT_CARD = "//div[.//h5/a[contains(@href,'/events/')]]"
XPATH_FIRST_EVENT_TITLE_LINK = "(" + XPATH_EVENT_CARD + "//h5/a)[1]"
XPATH_EVENT_DETAILS_HEADING = "//article//h2"


class TestEventCardNavigation:
    """
    Test Case #195 - Event card title navigates to event details page

    Azure DevOps Steps:
      Step 1 -> open_events_page
      Step 2 -> locate first event title link
      Step 3 -> click event title text
      Step 4 -> assert details URL contains slug
      Step 5 -> assert details page heading matches clicked title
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
    # Step 1: Navigate to Events listing page
    # ------------------------------------------------------------------
    def open_events_page(self, driver, frontend_url):
        wait = WebDriverWait(driver, 25)
        events_url = self.url_for(frontend_url, "/events")

        driver.get(events_url)
        print(f"\n[STEP 1] Events listing page opened: {events_url}")

        wait.until(EC.url_contains("/events"))

        assert "404" not in driver.title, (
            f"404 error on events page. URL: {driver.current_url}"
        )

        cards = wait.until(
            EC.visibility_of_all_elements_located((By.XPATH, XPATH_EVENT_CARD))
        )

        assert len(cards) > 0, "No visible event cards found on events page"

        print(f"[STEP 1] Visible event card count: {len(cards)}")

    # ------------------------------------------------------------------
    # Test Case #195 / Task #221
    # ------------------------------------------------------------------
    def test_event_card_title_navigates_to_details_page(
        self,
        driver,
        frontend_url,
    ):
        wait = WebDriverWait(driver, 25)

        self.open_events_page(driver, frontend_url)

        title_link = wait.until(
            EC.element_to_be_clickable((By.XPATH, XPATH_FIRST_EVENT_TITLE_LINK))
        )

        event_title = title_link.text.strip()
        detail_href = title_link.get_attribute("href") or ""
        detail_path = urlparse(detail_href).path
        event_slug = detail_path.rstrip("/").split("/")[-1]

        assert event_title != "", "Event card title is empty"
        assert "/events/" in detail_path, (
            f"Expected event title href to contain '/events/', got: {detail_href}"
        )
        assert event_slug != "", f"Event slug could not be read from: {detail_href}"

        print(f"[STEP 2] Event card title located: '{event_title}'")
        print(f"[STEP 2] Event details href     : {detail_href}")

        self.scroll_to_element(driver, title_link)
        title_link.click()

        print("[STEP 3] Event title clicked")

        wait.until(EC.url_contains(f"/events/{event_slug}"))

        current_url = driver.current_url
        current_path = urlparse(current_url).path

        assert f"/events/{event_slug}" in current_path, (
            "Expected browser to navigate to the event details page. "
            f"Expected slug '{event_slug}', got URL: {current_url}"
        )

        assert "404" not in driver.title, (
            f"404 error on event details page. URL: {current_url}"
        )

        print(f"[STEP 4] Navigated to details URL: {current_url}")

        details_heading = wait.until(
            EC.visibility_of_element_located((By.XPATH, XPATH_EVENT_DETAILS_HEADING))
        )
        heading_text = details_heading.text.strip()

        assert heading_text == event_title, (
            "Event details heading does not match clicked card title. "
            f"Expected: '{event_title}', got: '{heading_text}'"
        )

        print(f"[STEP 5] Details heading matches clicked title: '{heading_text}'")
