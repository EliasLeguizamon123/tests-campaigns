import os
from dotenv import load_dotenv
from helpers.app_helpers import create_driver, go_to_audios_textos_view

load_dotenv()


def test_go_to_audios_textos_view():
    driver, wait = create_driver()
    try:
        print("[TEST] Navegar a 'Audios Textos' y validar cabecera 'Campaña'")
        result = go_to_audios_textos_view(
            driver,
            wait,
            os.getenv("BASE_URL"),
        )
        print(f"[TEST] Resultado de go_to_audios_textos_view: {result}")
        assert result is True
    finally:
        print("[TEST] Cerrando el driver")
        driver.quit()
