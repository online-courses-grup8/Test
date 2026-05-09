import pytest
import os

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8000")


@pytest.fixture(scope="session")
def base_url():
    """
    Tüm testlerde kullanılacak temel API adresi.
    Terminalden BASE_URL=http://... pytest şeklinde override edilebilir.
    """
    return BASE_URL
