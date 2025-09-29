import os
from dotenv import load_dotenv
from helpers.app_helpers import create_driver, login

load_dotenv()

def test_login_success():
    driver, wait = create_driver()
    try:
        result = login(
            driver,
            wait,
            os.getenv("BASE_URL"),
            os.getenv("UI_TEST_USER"),
            os.getenv("UI_TEST_PASS"),
        )
        assert result is True
    finally:
        driver.quit()
