import pytest
from pages.login_page import LoginPage
from pages.dashboard_page import DashboardPage
from utils.config import Config
import time
from pathlib import Path

def test_hospital_dashboard_january_filter(driver):
    # 1. Login
    print("\nIniciando login...")
    login_page = LoginPage(driver)
    login_page.login()
    
    print("Aguardando carregamento do dashboard...")
    dashboard_page = DashboardPage(driver)
    
    # Ensure we are on the dashboard
    reports_dir = Path(Config.REPORTS_DIR)
    reports_dir.mkdir(parents=True, exist_ok=True)

    driver.save_screenshot(str(reports_dir / "after_login.png"))
    
    def run_flow_once():
        print("Configurando datas para 09/01/2024 até 31/01/2024...")
        dashboard_page.set_dates("09/01/2024", "31/01/2024")
        driver.save_screenshot(str(reports_dir / "dates_set.png"))

        print("Abrindo filtro de unidades e selecionando 'Todas'...")
        dashboard_page.filter_by_all_units()
        driver.save_screenshot(str(reports_dir / "modal_applied.png"))

        print("Clicando no botão de busca principal...")
        dashboard_page.apply_main_filter()

        print("Validando resultados e injetando feedback visual...")
        found = dashboard_page.has_results()
        dashboard_page.inject_feedback(found)
        driver.save_screenshot(str(reports_dir / "final_results.png"))
        if not found:
            print("Aviso: O filtro não retornou dados para o período selecionado.")

        assert dashboard_page.is_visible(DashboardPage.MAIN_FILTER_BUTTON)

    while True:
        run_flow_once()
        print("Teste finalizado com sucesso!")

        if not Config.RESTART_BUTTON:
            return

        dashboard_page.inject_restart_button()
        print("Aguardando clique no botão vermelho 'REFAZER TESTE'...")

        if not dashboard_page.wait_for_restart_click(timeout_seconds=Config.RESTART_WAIT_SECONDS):
            return

        print("Botão clicado: retomando o teste...\n")
        time.sleep(1)
