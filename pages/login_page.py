from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from pages.base_page import BasePage
from utils.config import Config
import time
from pathlib import Path

class LoginPage(BasePage):
    USERNAME_INPUT = (By.CSS_SELECTOR, "input[placeholder='Usuário']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[placeholder='Senha']")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
    DASHBOARD_READY_ELEMENT = (By.ID, "buscaDataSolicita")

    def _handle_consent_prompt_if_present(self, wait):
        try:
            SIM_BUTTON = (By.ID, "aceitar")
            if self.driver.find_elements(*SIM_BUTTON):
                print("Detectado prompt de confirmação (button#aceitar). Clicando...")
                previous_windows = list(self.driver.window_handles)
                sim_button = wait.until(EC.element_to_be_clickable(SIM_BUTTON))
                self.driver.execute_script("arguments[0].click();", sim_button)
                wait.until(EC.invisibility_of_element_located(SIM_BUTTON))

                current_windows = self.driver.window_handles
                if len(current_windows) > len(previous_windows):
                    self.driver.switch_to.window(current_windows[-1])
        except Exception as e:
            print(f"Prompt 'Sim' não detectado ou erro: {e}")

    def login(self, username=None, password=None, destination_url=None):
        username = Config.USERNAME if username is None else username
        password = Config.PASSWORD if password is None else password
        destination_url = Config.BASE_URL if destination_url is None else destination_url

        Path(Config.REPORTS_DIR).mkdir(parents=True, exist_ok=True)
        self.driver.get(destination_url)

        if self.driver.find_elements(*self.DASHBOARD_READY_ELEMENT):
            return

        wait = WebDriverWait(self.driver, max(20, Config.TIMEOUT))

        if not Config.AUTO_LOGIN:
            if "Conta/Login" not in self.driver.current_url:
                self.driver.get(Config.LOGIN_URL)

            print("\n[INFO] Login manual habilitado: faça login no navegador (usuário/senha) e o teste continuará automaticamente.")

            end_time = time.time() + Config.MANUAL_LOGIN_TIMEOUT
            while time.time() < end_time:
                if self.driver.find_elements(*self.DASHBOARD_READY_ELEMENT):
                    return

                self._handle_consent_prompt_if_present(wait)
                time.sleep(1)

            self.driver.save_screenshot("reports/manual_login_timeout.png")
            raise TimeoutException(
                f"Timeout aguardando login manual ({Config.MANUAL_LOGIN_TIMEOUT}s). URL atual: {self.driver.current_url}"
            )

        if "Conta/Login" not in self.driver.current_url:
            self.driver.get(Config.LOGIN_URL)

        if not username or not password:
            raise ValueError(
                "AUTO_LOGIN está habilitado, mas PAINEL_USER/PAINEL_PASS não foram informados no .env. "
                "Preencha as variáveis ou desligue AUTO_LOGIN para usar login manual."
            )

        self.send_keys(self.USERNAME_INPUT, username)
        self.send_keys(self.PASSWORD_INPUT, password)

        self.driver.save_screenshot(str(Path(Config.REPORTS_DIR) / "before_login_click.png"))

        login_btn = self.wait_for_element(self.LOGIN_BUTTON)
        self.driver.execute_script("arguments[0].click();", login_btn)

        time.sleep(5)
        self._handle_consent_prompt_if_present(wait)

        try:
            wait.until(EC.presence_of_element_located(self.DASHBOARD_READY_ELEMENT))
            return
        except TimeoutException as error:
            last_error = error

        time.sleep(3)
        self.driver.get(destination_url)

        try:
            wait.until(EC.presence_of_element_located(self.DASHBOARD_READY_ELEMENT))
            return
        except TimeoutException as error:
            last_error = error

        self.driver.save_screenshot(str(Path(Config.REPORTS_DIR) / "login_redirect_failed.png"))
        raise last_error
