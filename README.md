# Test UI (Selenium) – Guía de instalación y uso

Este proyecto contiene pruebas automatizadas con Selenium WebDriver para validar flujos en la aplicación (login, navegación por navbar a Campañas y Audios Textos, y validaciones de tabla).

## Requisitos

- Python 3.12+ (recomendado)
- Google Chrome instalado en el entorno donde se ejecutarán las pruebas
- pip (gestor de paquetes de Python)

### Sobre Chrome y el driver
- Desde Selenium 4.6+, Selenium Manager descarga y gestiona automáticamente el driver adecuado cuando usas `webdriver.Chrome()` (como en `helpers/app_helpers.py`).
- Aun así, es importante tener Google Chrome instalado y actualizado. Puedes verificar la versión con:
  - Linux/WSL: `google-chrome --version` o `chromium --version`
  - Windows: abrir Chrome → Ayuda → Información de Google Chrome

Si tu entorno no tiene Chrome instalado (por ejemplo, WSL puro), instálalo o ejecuta las pruebas en el SO que sí tenga Chrome. En Ubuntu puedes instalar Google Chrome estable así (opcional):

```bash
wget -qO - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list
sudo apt update && sudo apt install -y google-chrome-stable
```

## Versiones probadas

- ChromeDriver: `140.0.7339.207`
- Recomendación: Chrome `140.x` para compatibilidad 1:1 con ese driver.

Notas:
- Si tienes `chromedriver` en el PATH (como en tu entorno), Selenium puede usarlo directamente.
- Si no tienes `chromedriver` local, Selenium Manager descargará automáticamente una versión compatible con tu Chrome.
- Procura alinear las versiones Chrome/ChromeDriver para reducir errores de compatibilidad.

## Estructura del proyecto

- `helpers/app_helpers.py`: utilidades de Selenium (crear driver, login, navegación a vistas).
  - `create_driver()`
  - `login()`
  - `go_to_campaign_view()`
  - `go_to_audios_textos_view()`
- `tests/`: pruebas con Pytest.
  - `test_login.py`
  - `test_campaings.py`
  - `test_audios_textos.py`
- `.env`: variables de entorno (no se versiona por seguridad; ver `.gitignore`).

## Variables de entorno (.env)

Ejemplo de `.env` (verifica y ajusta valores reales):

```env
BASE_URL=https://tusitio.dev
UI_TEST_USER=usuario@dominio.com
UI_TEST_PASS=tu_password
HEADLESS=false
CAMPAIGN_NAME=NOMBRE_CAMPAÑA
```

- `BASE_URL`: URL base de la app.
- `UI_TEST_USER` / `UI_TEST_PASS`: credenciales para login.
- `HEADLESS`: `true`/`false` para ejecutar Chrome sin UI.
- `CAMPAIGN_NAME`: nombre de campaña a buscar en la tabla de Campañas.

> Nota: el archivo `.env` está listado en `.gitignore` y no se sube al repo.

## Instalación

1) Crear y activar un entorno virtual (opcional pero recomendado):

```bash
python3 -m venv venv
source venv/bin/activate   # Linux/WSL/macOS
# En Windows PowerShell: .\\venv\\Scripts\\Activate.ps1
```

2) Instalar dependencias:

```bash
pip install --upgrade pip
pip install selenium python-dotenv pytest
```

3) Crear el archivo `.env` en la raíz del proyecto con tus valores.

## Ejecución de pruebas

Desde la raíz del proyecto:

```bash
pytest -q
```

Ejecutar un test específico:

pytest tests/test_login.py -q
pytest tests/test_campaings.py -q
pytest tests/test_audios_textos.py -q

## Configuración del driver/Chrome

 - El helper `create_driver(headless=True|False)` usa Selenium Manager (no necesitas descargar chromedriver manualmente).
 - Si Chrome no está en el PATH del sistema o hay múltiples instalaciones, asegúrate de que el binario sea accesible.
 - Para headless en entornos CI/WSL, `HEADLESS=true` suele ser más estable.

### Agregar Chrome/ChromeDriver al PATH

En general no es necesario poner `chromedriver` en el PATH (Selenium Manager lo gestiona). Pero si tu entorno no detecta Chrome o quieres forzar rutas manuales, puedes agregar Chrome (y opcionalmente ChromeDriver) al PATH.

#### Windows (PowerShell)

- Rutas típicas:
  - Chrome: `C:\\Program Files\\Google\\Chrome\\Application`
  - Chrome (x86): `C:\\Program Files (x86)\\Google\\Chrome\\Application`
  - ChromeDriver (opcional): por ejemplo `C:\\tools\\chromedriver`

- Sesión actual (temporal):

```powershell
$env:PATH += ";C:\\Program Files\\Google\\Chrome\\Application;C:\\tools\\chromedriver"
```

- Persistente para el usuario:

```powershell
setx PATH "$env:PATH;C:\\Program Files\\Google\\Chrome\\Application;C:\\tools\\chromedriver"
```

Reinicia PowerShell para que el cambio persistente tome efecto.

#### Linux/WSL

- Verificar binario de Chrome/Chromium:

```bash
which google-chrome || which google-chrome-stable || which chromium || which chromium-browser
```

- Si no está en el PATH, agrega la carpeta correspondiente:

```bash
# Temporal en la sesión actual
export PATH="$PATH:/opt/google/chrome:/usr/bin"

# Persistente (bash)
echo 'export PATH="$PATH:/opt/google/chrome:/usr/bin"' >> ~/.bashrc
source ~/.bashrc
```

#### Especificar binario de Chrome (opcional)

Puedes definir `CHROME_BIN` en tu `.env` si Chrome no está en una ruta estándar:

```env
CHROME_BIN=/usr/bin/google-chrome
```

Y en código (ejemplo, si decides usarlo):

```python
# helpers/app_helpers.py (snippet opcional)
from selenium.webdriver.chrome.options import Options
import os

options = Options()
chrome_bin = os.getenv("CHROME_BIN")
if chrome_bin:
    options.binary_location = chrome_bin
```
 
 ## Solución de problemas

- Driver/Chrome no arranca:
  - Verifica que Google Chrome esté instalado y accesible en el entorno actual.
  - Reintenta con `HEADLESS=true` si hay problemas de display.
  - Actualiza Selenium: `pip install -U selenium`.
- Timeout al buscar elementos:
  - Revisa selectores en `helpers/app_helpers.py`.
  - Aumenta el timeout del `WebDriverWait` si la app tarda en renderizar.

- Diferencias entre Windows/WSL/Linux:
  - Si ejecutas en WSL y Chrome está instalado en Windows, considera correr las pruebas directamente en Windows, o instala Chrome en WSL siguiendo los pasos de arriba.

## Mantenimiento

- Mantén Chrome y Selenium actualizados para evitar incompatibilidades.
- Revisa regularmente los selectores (XPaths/CSS) si la UI cambia.
- Evita exponer credenciales en el código; usa `.env` o secretos del CI.
