import pytest
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

# Temel URL'ler
BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "https://onlinecourses.site")


@pytest.fixture(scope="session")
def base_url():
    """
    Tüm API testlerinde kullanılacak backend adresi.
    Örnek: BASE_URL=https://api.onlinecourses.site pytest
    """
    return BASE_URL


@pytest.fixture(scope="session")
def frontend_url():
    """
    Tüm Selenium testlerinde kullanılacak frontend adresi.
    Örnek: FRONTEND_URL=https://onlinecourses.site pytest
    """
    return FRONTEND_URL


@pytest.fixture(scope="function")
def driver():
    """
    Her Selenium testi için Chrome tarayıcısı açar ve testi bitince kapatır.
    headless=True → tarayıcı ekranda görünmeden arka planda çalışır (CI ortamı için).
    Lokal geliştirmede görsel takip için headless=False yapılabilir.
    """
    options = Options()
    options.add_argument("--start-maximized")
    #options.add_argument("--headless")          # tarayıcı görünmez (CI uyumlu)
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options,
    )
    driver.implicitly_wait(10)  # her eleman için 10 sn bekle, bulamazsa hata ver

    yield driver  # testi çalıştır

    driver.quit()  # test bitince tarayıcıyı kapat
