from selenium import webdriver
import os, time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

def create_driver(headless=True):
    options = Options()
    if headless:
        options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 10)
    return driver, wait

def login(driver, wait, base_url, username, password):
    driver.get(base_url)

    # Esperar login button
    button = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(@class,'login-button')]"))
    )

    # Username
    username_input = wait.until(
        EC.presence_of_element_located((By.ID, "normal_login_username"))
    )
    username_input.clear()
    username_input.send_keys(username)

    # Password
    password_input = driver.find_element(By.ID, "normal_login_password")
    password_input.clear()
    password_input.send_keys(password)

    # Click login
    button.click()
    wait.until(EC.url_changes(base_url))

    # Validar login (ejemplo: avatar visible)
    try:
        wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//span[contains(@class,'ant-avatar navbar__item--config-avatar')]")
            )
        )
        return True
    except:
        return False

def go_to_campaign_view(driver, wait, base_url, campaign_name=None):
    """
    Navega a la vista de campañas y espera elementos según el caso:
    - Si campaign_name está provisto: espera el TD de la tabla con ese texto.
    - Si no: valida por el header 'Nombre Campaña'.
    """
    username = os.getenv("UI_TEST_USER")
    password = os.getenv("UI_TEST_PASS")
    if not username or not password:
        print("[ERROR] Credenciales no configuradas en variables de entorno UI_TEST_USER/UI_TEST_PASS")
        return False
    if not login(driver, wait, base_url, username, password):
        print("[ERROR] Falló el login, no se puede continuar hacia Campañas")
        return False

    try:
        navbar_link = wait.until(
            EC.element_to_be_clickable(
                (By.CSS_SELECTOR, "a.navbar__label[href='/campaigns']")
            )
        )
        navbar_link.click()
        print("[INFO] Clicked navbar 'Campañas' link")
    except Exception as e:
        print("[ERROR] No se pudo hacer click en el navbar 'Campañas'", e)
        return False
    try:
        if campaign_name:
            # Construir literal XPath seguro para textos con comillas
            def _xpath_text_literal(s: str) -> str:
                if "'" not in s:
                    return f"'{s}'"
                if '"' not in s:
                    return f'"{s}"'
                parts = s.split("'")
                pieces = []
                for i, part in enumerate(parts):
                    if i > 0:
                        # insertar comilla simple como literal XPath
                        pieces.append("\"'\"")
                    # agregar segmento (puede ser vacío)
                    pieces.append(f"'{part}'" if part != "" else "''")
                return "concat(" + ", ".join(pieces) + ")"

            name_literal = _xpath_text_literal(campaign_name.strip())
            td = wait.until(
                EC.presence_of_element_located(
                    (
                        By.XPATH,
                        f"//td[contains(@class,'ant-table-cell')][normalize-space()={name_literal}]",
                    )
                )
            )
            print(f"[INFO] Found campaign row TD with text: {td.text}")
            return True
        else:
            span = wait.until(
                EC.presence_of_element_located(
                    (
                        By.XPATH,
                        "//div[contains(@class,'ant-table-column-sorters')]//span[normalize-space()='Nombre Campaña']",
                    )
                )
            )
            print(f"[INFO] Found campaign header span: {span.text}")
            return True
    except Exception as e:
        if campaign_name:
            print(f"[WARN] No se encontró TD con el nombre de campaña '{campaign_name}'", e)
        else:
            print("[WARN] No se encontró el span 'Nombre Campaña'", e)
        return False

def go_to_audios_textos_view(driver, wait, base_url, retries=3, retry_delay=1):
    """
    Navega a la vista "Audios Textos" por el navbar y valida que exista
    la cabecera de la tabla con el span 'Campaña' dentro de
    `div.ant-table-column-sorters`.

    Parámetros:
        driver: instancia de Selenium WebDriver
        wait: WebDriverWait
        base_url: URL base del sitio
        retries: cantidad de reintentos para encontrar el header
        retry_delay: segundos a esperar entre reintentos
    """
    # 1) Login
    username = os.getenv("UI_TEST_USER")
    password = os.getenv("UI_TEST_PASS")
    if not username or not password:
        print("[ERROR] Credenciales no configuradas en variables de entorno UI_TEST_USER/UI_TEST_PASS")
        return False

    if not login(driver, wait, base_url, username, password):
        print("[ERROR] Falló el login, no se puede continuar hacia Audios Textos")
        return False

    # 2) Click navbar "Audios Textos"
    try:
        nav_link = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//a[contains(@class,'navbar__label')][normalize-space()='Audios Textos']")
            )
        )
        nav_link.click()
        print("[INFO] Clicked navbar 'Audios Textos' link")
    except Exception as e:
        print("[ERROR] No se pudo hacer click en el navbar 'Audios Textos'", e)
        return False

    # 3) Validar cabecera "Campaña" con retry
    for attempt in range(1, retries + 1):
        try:
            header_span = wait.until(
                EC.visibility_of_element_located(
                    (By.XPATH, "//div[contains(@class,'ant-table-column-sorters')]//span[normalize-space()='Campaña']")
                )
            )
            print(f"[INFO] Found Audios Textos header span: {header_span.text}")
            return True
        except TimeoutException:
            print(f"[INFO] Intento {attempt}/{retries}: header aún no visible, reintentando en {retry_delay}s...")
            time.sleep(retry_delay)
        except Exception as e:
            print(f"[WARN] Error inesperado al buscar header 'Campaña': {e}")
            break

    # Si llega aquí, no se encontró el header
    print("[WARN] No se encontró el header span 'Campaña' en Audios Textos después de varios intentos")
    print(driver.page_source[:1000])  # primeros 1000 caracteres del DOM para debug
    return False
