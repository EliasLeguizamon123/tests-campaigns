import os
from dotenv import load_dotenv
from helpers.app_helpers import create_driver, go_to_campaign_view

load_dotenv()

def test_go_to_campaign_view():
    driver, wait = create_driver()
    try:
        result = go_to_campaign_view(
            driver,
            wait,
            os.getenv("BASE_URL"),
            campaign_name=os.getenv("CAMPAIGN_NAME")
        )
        assert result is True
    finally:
        driver.quit()
