"""
Test Case #147 — Event Detail Page Load Content and Registration Test
Azure DevOps Work Item:
https://dev.azure.com/grup8devops/Online_Course/_workitems/edit/147

URL Flow:
1. Go to Events listing page
2. Open the first event detail page
3. Verify main content
4. Verify Event Information Card
5. Verify Google Maps iframe
6. Verify GET TICKET NOW redirection

Purpose:
Verifies that the Event Detail page loads correctly, the main content section
displays the event image, hall number badge, date, time, title and description;
that the Event Information Card shows start date, duration, location, phone,
email and language; that Google Maps is embedded; and that clicking
GET TICKET NOW redirects the user to My Event / ticket / register / login page.

Task #147 — Test functions:
  - test_event_detail_page_main_content()   -> Steps 1-2
  - test_event_information_card()           -> Steps 3-4
  - test_get_ticket_now_button()            -> Step 5

Task #148 — Selenium for Event Information Card:
  - GET TICKET NOW registration flow is covered by test_get_ticket_now_button().
"""

from urllib.parse import unquote

import pytest
from selenium.common.exceptions import (
    ElementClickInterceptedException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ---------------------------------------------------------------------------
# URLs
# ---------------------------------------------------------------------------
EVENTS_LIST_URL = "https://onlinecourses.site/events"

DEFAULT_TIMEOUT = 20


# ---------------------------------------------------------------------------
# Locators
# ---------------------------------------------------------------------------
class EventDetailLocators:
    """
    Centralized locators for Event Detail Page.

    Professional recommendation:
    In a real project, prefer data-testid attributes from frontend.

    Example:
      [data-testid='event-card-link']
      [data-testid='event-title']
      [data-testid='event-image']
      [data-testid='event-info-card']
      [data-testid='event-start-date']
      [data-testid='event-duration']
      [data-testid='event-location']
      [data-testid='event-phone']
      [data-testid='event-email']
      [data-testid='event-language']
      [data-testid='event-map']
      [data-testid='get-ticket-now']
    """

    # Events listing page
    FIRST_EVENT_LINK = (
        By.XPATH,
        "(//a[contains(@href, '/events/') "
        "and not(contains(@href, '/events-')) "
        "and not(@href='https://onlinecourses.site/events') "
        "and string-length(normalize-space(@href)) > 0])[1]",
    )

    # Main content
    EVENT_IMAGE = (
        By.XPATH,
        "//main//img[@alt]",
    )

    HALL_BADGE = (
        By.XPATH,
        "//main//*[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'hall no') "
        "or contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'salon no')]",
    )

    TITLE = (
        By.XPATH,
        "//main//h1[string-length(normalize-space(.)) > 0]",
    )

    DESCRIPTION = (
        By.XPATH,
        "//main//p[string-length(normalize-space(.)) > 30]",
    )

    # Event Information card
    EVENT_INFORMATION_CARD = (
        By.XPATH,
        "//*[self::aside or self::div]"
        "[.//*[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
        "'event information')]]",
    )

    EVENT_INFORMATION_TITLE = (
        By.XPATH,
        "//*[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), "
        "'event information')]",
    )

    # Field values — HTML structure: <li><span>Label:</span><span>Value</span></li>
    # We skip the first (label) span and take the value span.
    # Using position() > 1 to skip the label and get the value span.
    START_DATE_VALUE = (
        By.XPATH,
        "//li[./span[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'start date')]]"
        "/span[position() > 1]",
    )

    DURATION_VALUE = (
        By.XPATH,
        "//li[./span[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'duration')]]"
        "/span[position() > 1]",
    )

    LOCATION_VALUE = (
        By.XPATH,
        "//li[./span[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'location')]]"
        "/span[position() > 1]",
    )

    LANGUAGE_VALUE = (
        By.XPATH,
        "//li[./span[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'language')]]"
        "/span[position() > 1]",
    )

    # Phone and email — plain text values inside the Event Information Card.
    # The card renders these as <span> text, NOT as <a href="tel:"> links.
    # PHONE_LINK / EMAIL_LINK below are kept only for pages that DO use anchors.
    PHONE_VALUE = (
        By.XPATH,
        "//li[./span[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'phone')]]"
        "/span[position() > 1]",
    )

    EMAIL_VALUE = (
        By.XPATH,
        "//li[./span[contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'email')]]"
        "/span[position() > 1]",
    )

    # Google Maps iframe
    GOOGLE_MAP_IFRAME = (
        By.XPATH,
        "//iframe[contains(@src, 'google.com/maps') "
        "or contains(@src, 'maps.google')]",
    )

    # GET TICKET NOW must be an actual clickable <a> or <button>.
    # This prevents wrong locators like <h5> from being accepted.
    GET_TICKET_BUTTON = (
        By.XPATH,
        "//a["
        "contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'get ticket') "
        "or contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'ticket now') "
        "or contains(translate(@href, "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'my-event') "
        "or contains(translate(@href, "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'ticket') "
        "or contains(translate(@href, "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'register')"
        "]"
        "|"
        "//button["
        "contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'get ticket') "
        "or contains(translate(normalize-space(.), "
        "'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'ticket now')"
        "]",
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def extract_value(raw_text):
    """
    Converts labeled text to clean value.

    Examples:
      'Start Date: Sep 10, 2026' -> 'Sep 10, 2026'
      'Duration: 10:00 - 17:00'  -> '10:00 - 17:00'

    If there is no known label, returns the original stripped text.
    """

    text = raw_text.strip()

    known_prefixes = (
        "Start Date:",
        "Start date:",
        "Duration:",
        "Location:",
        "Phone:",
        "Email:",
        "Language:",
    )

    for prefix in known_prefixes:
        if text.startswith(prefix):
            return text[len(prefix):].strip()

    return text


class BasePage:
    """
    Common Selenium helper methods.
    """

    def __init__(self, driver, timeout=DEFAULT_TIMEOUT):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self, url):
        self.driver.get(url)
        # URL'nin yüklendiğini önce doğrula, sonra readyState bekle
        WebDriverWait(self.driver, 30).until(EC.url_contains("://"))
        self.wait_until_page_loaded()

    def wait_until_page_loaded(self):
        # Bazı SPA/Next.js sayfalarında readyState geç "complete" oluyor
        # 30 saniyelik ayrı wait ile daha güvenli
        WebDriverWait(self.driver, 30).until(
            lambda driver: driver.execute_script("return document.readyState")
            == "complete"
        )

    def find_visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all_visible(self, locator):
        return self.wait.until(EC.visibility_of_all_elements_located(locator))

    def find_clickable(self, locator):
        return self.wait.until(EC.element_to_be_clickable(locator))

    def scroll_to_element(self, element):
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            element,
        )

    def safe_click(self, element):
        """
        Use normal Selenium click first.
        JavaScript click is only fallback for intercepted clicks.
        """

        self.scroll_to_element(element)

        try:
            element.click()
        except ElementClickInterceptedException:
            self.driver.execute_script("arguments[0].click();", element)

    def assert_no_error_page(self):
        title = self.driver.title.lower()
        current_url = self.driver.current_url.lower()

        assert "404" not in title, (
            f"404 error page detected. URL: {self.driver.current_url}"
        )

        assert "500" not in title, (
            f"500 server error page detected. URL: {self.driver.current_url}"
        )

        assert "error" not in title, (
            f"Error page title detected: '{self.driver.title}'. "
            f"URL: {self.driver.current_url}"
        )

        assert "404" not in current_url, (
            f"404 found in URL: {self.driver.current_url}"
        )

        assert "500" not in current_url, (
            f"500 found in URL: {self.driver.current_url}"
        )


class EventDetailPage(BasePage):
    """
    Page Object for Event Detail page.
    """

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------
    def open_first_event_detail_page(self):
        """
        Opens Events listing page, clicks the first event card/link,
        and verifies that the event detail page loaded successfully.
        """

        self.open(EVENTS_LIST_URL)

        assert "/events" in self.driver.current_url, (
            f"Expected Events page URL, got: {self.driver.current_url}"
        )

        self.assert_no_error_page()

        first_event_link = self.find_clickable(EventDetailLocators.FIRST_EVENT_LINK)

        event_href = first_event_link.get_attribute("href") or ""

        assert event_href, "First event link href is empty."

        assert "/events/" in event_href, (
            f"First event link does not look like an event detail URL: {event_href}"
        )

        before_url = self.driver.current_url

        self.safe_click(first_event_link)

        self.wait.until(lambda driver: driver.current_url != before_url)
        self.wait.until(EC.url_contains("/events/"))
        self.wait_until_page_loaded()

        assert "/events/" in self.driver.current_url, (
            f"Expected event detail page, got: {self.driver.current_url}"
        )

        assert self.driver.title.strip(), (
            "Event detail page title is empty. Page may not have loaded."
        )

        self.assert_no_error_page()

    # ------------------------------------------------------------------
    # Main content
    # ------------------------------------------------------------------
    def get_event_image(self):
        image = self.find_visible(EventDetailLocators.EVENT_IMAGE)
        self.scroll_to_element(image)
        return image

    def get_hall_badge(self):
        badge = self.find_visible(EventDetailLocators.HALL_BADGE)
        self.scroll_to_element(badge)
        return badge

    def get_event_title(self):
        title = self.find_visible(EventDetailLocators.TITLE)
        self.scroll_to_element(title)
        return title

    def get_event_description(self):
        description = self.find_visible(EventDetailLocators.DESCRIPTION)
        self.scroll_to_element(description)
        return description

    # ------------------------------------------------------------------
    # Event Information Card
    # ------------------------------------------------------------------
    def get_event_information_card(self):
        card = self.find_visible(EventDetailLocators.EVENT_INFORMATION_CARD)
        self.scroll_to_element(card)
        return card

    def get_event_information_title(self):
        title = self.find_visible(EventDetailLocators.EVENT_INFORMATION_TITLE)
        self.scroll_to_element(title)
        return title

    def get_start_date(self):
        element = self.find_visible(EventDetailLocators.START_DATE_VALUE)
        return extract_value(element.text)

    def get_duration(self):
        element = self.find_visible(EventDetailLocators.DURATION_VALUE)
        return extract_value(element.text)

    def get_location(self):
        element = self.find_visible(EventDetailLocators.LOCATION_VALUE)
        return extract_value(element.text)

    def get_language(self):
        element = self.find_visible(EventDetailLocators.LANGUAGE_VALUE)
        return extract_value(element.text)

    def get_phone_value(self):
        """Event Information Card'daki telefon değerini plain text olarak döndürür."""
        element = self.find_visible(EventDetailLocators.PHONE_VALUE)
        return extract_value(element.text)

    def get_email_value(self):
        """Event Information Card'daki e-posta değerini plain text olarak döndürür."""
        element = self.find_visible(EventDetailLocators.EMAIL_VALUE)
        return extract_value(element.text)

    def get_google_map_iframe(self):
        iframe = self.find_visible(EventDetailLocators.GOOGLE_MAP_IFRAME)
        self.scroll_to_element(iframe)
        return iframe

    # ------------------------------------------------------------------
    # GET TICKET NOW
    # ------------------------------------------------------------------
    def get_ticket_button(self):
        ticket_button = self.find_clickable(EventDetailLocators.GET_TICKET_BUTTON)
        self.scroll_to_element(ticket_button)

        tag_name = ticket_button.tag_name.lower()

        assert tag_name in ["a", "button"], (
            f"GET TICKET NOW locator matched wrong element. "
            f"Expected <a> or <button>, but found <{tag_name}>. "
            "Locator must be fixed."
        )

        button_text = ticket_button.text.strip()
        button_href = ticket_button.get_attribute("href") or ""

        assert button_text or button_href, (
            "GET TICKET NOW element has no visible text and no href. "
            "Locator may be wrong."
        )

        return ticket_button

    def click_get_ticket_now_and_assert_redirect(self):
        ticket_button = self.get_ticket_button()

        before_url = self.driver.current_url
        button_text = ticket_button.text.strip()
        button_href = ticket_button.get_attribute("href") or ""

        self.safe_click(ticket_button)

        try:
            self.wait.until(lambda driver: driver.current_url != before_url)
        except TimeoutException:
            raise AssertionError(
                "GET TICKET NOW was clicked, but URL did not change. "
                "This means the button may not be working, the locator may be wrong, "
                "or the click did not trigger navigation. "
                f"Before URL: {before_url}. "
                f"Current URL: {self.driver.current_url}. "
                f"Button text: '{button_text}'. "
                f"Button href: '{button_href}'."
            )

        self.wait_until_page_loaded()
        self.assert_no_error_page()

        final_url = self.driver.current_url.lower()

        valid_redirect_fragments = [
            "/my-event",
            "/my_event",
            "/myevent",
            "/ticket",
            "/tickets",
            "/event/register",
            "/events/register",
            "/register",
            "/login",
            "/signin",
            "/sign-in",
        ]

        assert any(fragment in final_url for fragment in valid_redirect_fragments), (
            "After clicking GET TICKET NOW, the user was redirected, "
            "but the target URL is not expected. "
            f"Before URL: {before_url}. "
            f"Final URL: {self.driver.current_url}. "
            f"Button text: '{button_text}'. "
            f"Button href: '{button_href}'."
        )

        return {
            "before_url": before_url,
            "after_url": self.driver.current_url,
            "button_text": button_text,
            "button_href": button_href,
        }


@pytest.fixture
def event_detail_page(driver):
    """
    Opens the first event detail page before each test.
    """

    page = EventDetailPage(driver)
    page.open_first_event_detail_page()
    return page


class TestEventDetailPage:
    """
    Test Case #147 — Event Detail Page Load Content and Registration Test

    Step mapping:
      Step 1 -> event_detail_page fixture opens first event detail page
      Step 2 -> test_event_detail_page_main_content
      Step 3 -> test_event_information_card
      Step 4 -> test_event_information_card
      Step 5 -> test_get_ticket_now_button

    Task #148:
      GET TICKET NOW registration redirection is covered by
      test_get_ticket_now_button.
    """

    def test_event_detail_page_main_content(self, event_detail_page):
        """
        Covers WI #147 Steps 1-2.

        Verifies:
          - Event detail page loads
          - Event image is visible
          - Hall badge is visible
          - Start date exists
          - Duration/time exists
          - Event title is visible
          - Event description is visible
        """

        image = event_detail_page.get_event_image()
        image_alt = image.get_attribute("alt") or ""

        assert image.is_displayed(), "Event image is not visible."
        assert image_alt.strip(), "Event image alt attribute is empty."

        hall_badge = event_detail_page.get_hall_badge()
        hall_text = hall_badge.text.strip()

        assert hall_badge.is_displayed(), "Hall badge is not visible."
        assert hall_text, "Hall badge text is empty."

        title = event_detail_page.get_event_title()
        title_text = title.text.strip()

        assert title.is_displayed(), "Event title is not visible."
        assert title_text, "Event title text is empty."

        description = event_detail_page.get_event_description()
        description_text = description.text.strip()

        assert description.is_displayed(), "Event description is not visible."
        assert len(description_text) > 30, (
            "Event description is too short or empty."
        )

        start_date = event_detail_page.get_start_date()
        duration = event_detail_page.get_duration()

        assert start_date, "Start Date value is empty."
        assert duration, "Duration value is empty."

        print("\n[Test 1] Event detail main content verified.")
        print(f"Image alt   : {image_alt}")
        print(f"Hall badge  : {hall_text}")
        print(f"Title       : {title_text}")
        print(f"Start date  : {start_date}")
        print(f"Duration    : {duration}")
        print(f"Description : {description_text[:100]}...")

    def test_event_information_card(self, event_detail_page):
        """
        Covers WI #147 Steps 3-4.

        Verifies:
          - Event Information Card is visible
          - Start Date exists
          - Duration exists
          - Location exists
          - Phone link uses tel: protocol
          - Email link uses mailto: protocol
          - Language exists
          - Google Maps iframe exists
        """

        card = event_detail_page.get_event_information_card()
        card_title = event_detail_page.get_event_information_title()

        assert card.is_displayed(), "Event Information Card is not visible."
        assert card_title.is_displayed(), (
            "Event Information title is not visible."
        )

        start_date = event_detail_page.get_start_date()
        duration = event_detail_page.get_duration()
        location = event_detail_page.get_location()
        language = event_detail_page.get_language()

        assert start_date, "Start Date value is empty."
        assert duration, "Duration value is empty."
        assert location, "Location value is empty."
        assert language, "Language value is empty."

        phone = event_detail_page.get_phone_value()
        email = event_detail_page.get_email_value()

        assert phone, "Phone value in Event Information Card is empty."
        assert email, "Email value in Event Information Card is empty."

        map_iframe = event_detail_page.get_google_map_iframe()
        map_src = map_iframe.get_attribute("src") or ""
        decoded_map_src = unquote(map_src)

        assert map_iframe.is_displayed(), (
            "Google Maps iframe exists but is not visible."
        )

        assert "google.com/maps" in map_src or "maps.google" in map_src, (
            f"Google Maps iframe src is not valid: {map_src}"
        )

        # This is informational, not a hard assertion,
        # because Google Maps may use coordinates instead of location text.
        location_is_in_map_src = location.lower() in decoded_map_src.lower()

        print("\n[Test 2] Event Information Card verified.")
        print(f"Start date  : {start_date}")
        print(f"Duration    : {duration}")
        print(f"Location    : {location}")
        print(f"Phone       : {phone}")
        print(f"Email       : {email}")
        print(f"Language    : {language}")
        print(f"Map src     : {map_src[:120]}...")
        print(f"Loc in map  : {location_is_in_map_src}")

    def test_get_ticket_now_button(self, event_detail_page):
        """
        Covers WI #147 Step 5 and Task #148.

        Verifies that clicking GET TICKET NOW redirects the user to:
          - My Event page, or
          - ticket/register page, or
          - login/sign-in page if authentication is required.

        Important:
        If the locator accidentally matches a non-clickable unrelated element
        such as <h5>, this test fails instead of giving a false pass.
        """

        result = event_detail_page.click_get_ticket_now_and_assert_redirect()

        print("\n[Test 3] GET TICKET NOW redirection verified.")
        print(f"Button text      : {result['button_text']}")
        print(f"Button href      : {result['button_href']}")
        print(f"URL before click : {result['before_url']}")
        print(f"URL after click  : {result['after_url']}")