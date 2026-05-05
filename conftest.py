import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from pathlib import Path
from utils.config import Config


def _safe_nodeid(nodeid: str) -> str:
    return (
        nodeid.replace("/", "_")
        .replace("\\", "_")
        .replace(":", "_")
        .replace(" ", "_")
    )


def _capture_failure_artifacts(driver: webdriver.Chrome, nodeid: str):
    reports_dir = Path(Config.REPORTS_DIR)
    reports_dir.mkdir(parents=True, exist_ok=True)

    safe_test_name = _safe_nodeid(nodeid)
    screenshot_path = reports_dir / f"FAILED_{safe_test_name}.png"
    html_path = reports_dir / f"FAILED_{safe_test_name}.html"

    try:
        driver.save_screenshot(str(screenshot_path))
    except Exception:
        pass

    try:
        html_path.write_text(driver.page_source, encoding="utf-8")
    except Exception:
        pass

    return screenshot_path, html_path


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)

    if rep.when != "call" or not rep.failed:
        return

    if "driver" not in item.fixturenames:
        return

    driver = item.funcargs.get("driver")
    if driver is None:
        return

    screenshot_path, html_path = _capture_failure_artifacts(driver, item.nodeid)

    pytest_html = item.config.pluginmanager.getplugin("html")
    if not pytest_html:
        return

    extra = getattr(rep, "extra", [])

    # report.html is configured under reports/, so keep links relative.
    img_name = screenshot_path.name
    html_name = html_path.name

    extra.append(
        pytest_html.extras.html(
            f"""
            <div style='margin-top:8px'>
              <div><strong>Evidence</strong></div>
              <div>
                <a href='{html_name}' target='_blank' rel='noopener noreferrer'>Page source (HTML)</a>
              </div>
              <div style='margin-top:6px'>
                <img src='{img_name}' alt='screenshot' style='max-width: 100%; border: 1px solid #ddd;' />
              </div>
            </div>
            """
        )
    )
    rep.extra = extra

@pytest.fixture(scope="function")
def driver(request):
    """Fixture to initialize and quit the WebDriver."""
    Path(Config.REPORTS_DIR).mkdir(parents=True, exist_ok=True)

    if Config.BROWSER != "chrome":
        raise ValueError(f"BROWSER suportado no momento: 'chrome'. Recebido: {Config.BROWSER!r}")

    chrome_options = Options()
    if Config.HEADLESS:
        # Selenium >= 4.8: prefer new headless.
        chrome_options.add_argument("--headless=new")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-notifications")
    
    # Selenium 4 includes Selenium Manager, which resolves the correct driver.
    driver = webdriver.Chrome(options=chrome_options)
    
    yield driver

    rep_call = getattr(request.node, "rep_call", None)
    if rep_call and rep_call.failed and Config.KEEP_BROWSER_OPEN_ON_FAIL:
        print("\n[INFO] Teste falhou: navegador mantido aberto para análise (KEEP_BROWSER_OPEN_ON_FAIL=1).")
        try:
            print(f"[INFO] URL atual: {driver.current_url}")
        except Exception:
            pass
        return

    driver.quit()
