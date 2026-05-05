from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from pages.base_page import BasePage
import time

class DashboardPage(BasePage):
    # Main page selectors
    INITIAL_DATE = (By.ID, "dataInicial")
    FINAL_DATE = (By.ID, "dataFinal")
    OPEN_UNIT_FILTER_BUTTON = (By.ID, "btnFiltroUnidade")
    MAIN_FILTER_BUTTON = (By.ID, "buscaDataSolicita")

    # Modal selectors
    MODAL_TODAS_CHECKBOX = (By.ID, "todasUI")
    MODAL_FILTER_BUTTON = (By.ID, "filtroUnidade")

    # Results selectors
    TABLE_ROWS = (By.CSS_SELECTOR, "table tbody tr")
    LOADING_SPINNER = (By.CSS_SELECTOR, ".loading, #loading, .processing") # Heuristic for spinner

    def set_dates(self, initial_date, final_date):
        """Sets the date range in dd/mm/yyyy format."""
        self.send_keys(self.INITIAL_DATE, initial_date)
        self.send_keys(self.FINAL_DATE, final_date)

    def filter_by_all_units(self):
        """Opens the unit filter modal, selects 'Todas' and clicks 'Filtrar'."""
        self.click(self.OPEN_UNIT_FILTER_BUTTON)
        time.sleep(1) # Wait for modal animation
        self.click(self.MODAL_TODAS_CHECKBOX)
        self.click(self.MODAL_FILTER_BUTTON)
        time.sleep(1) # Wait for modal to close

    def apply_main_filter(self):
        """Clicks the main 'Filtrar' button to apply all filters."""
        self.click(self.MAIN_FILTER_BUTTON)
        time.sleep(2) # Initial wait for request

    def has_results(self):
        """Checks if the table has results (excluding header and empty messages)."""
        try:
            # Wait for spinner to disappear if it exists
            time.sleep(3) 
            rows = self.driver.find_elements(*self.TABLE_ROWS)
            # Filter out rows that are just 'Nenhum registro' or empty
            valid_rows = [r for r in rows if r.is_displayed() and "Nenhum" not in r.text and r.text.strip()]
            return len(valid_rows) > 0
        except Exception:
            return False

    def inject_feedback(self, success):
        """Injects a visual indicator on the screen."""
        color = "#007bff" if success else "#dc3545"
        text = "🔵 RESULTADO ENCONTRADO" if success else "🔴 ERRO: NENHUM RESULTADO"
        
        script = f"""
        var div = document.createElement('div');
        div.id = 'automation-feedback';
        div.innerHTML = '{text}';
        div.style.position = 'fixed';
        div.style.top = '20px';
        div.style.right = '20px';
        div.style.padding = '15px 25px';
        div.style.backgroundColor = '{color}';
        div.style.color = 'white';
        div.style.fontWeight = 'bold';
        div.style.borderRadius = '50px';
        div.style.zIndex = '9999';
        div.style.boxShadow = '0 4px 15px rgba(0,0,0,0.3)';
        div.style.fontSize = '16px';
        div.style.fontFamily = 'Arial, sans-serif';
        div.style.border = '2px solid white';
        document.body.appendChild(div);
        """
        self.driver.execute_script(script)

    def inject_restart_button(self):
        """Injects a red 'REFAZER TESTE' button that signals Selenium when clicked."""
        script = """
        (function() {
            window.__automation_restart = false;

            // Ensure Bootstrap CSS is available (best-effort). If the target app already includes it,
            // this is a no-op.
            try {
                var hasBootstrap = Array.from(document.querySelectorAll('link[rel="stylesheet"]'))
                    .some(function(l) { return (l.href || '').toLowerCase().includes('bootstrap'); });
                if (!hasBootstrap && !document.getElementById('automation-bootstrap-css')) {
                    var link = document.createElement('link');
                    link.id = 'automation-bootstrap-css';
                    link.rel = 'stylesheet';
                    link.href = 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css';
                    document.head.appendChild(link);
                }
            } catch (e) {}

            if (!document.getElementById('automation-restart-style')) {
                var style = document.createElement('style');
                style.id = 'automation-restart-style';
                style.innerHTML = '#automation-restart-container{z-index:99999;}';
                document.head.appendChild(style);
            }

            var existing = document.getElementById('automation-restart-container');
            if (existing) {
                existing.style.display = 'block';
                return;
            }

            var container = document.createElement('div');
            container.id = 'automation-restart-container';
            container.className = 'position-fixed bottom-0 end-0 p-3';

            var btn = document.createElement('button');
            btn.id = 'automation-restart';
            btn.type = 'button';
            btn.className = 'btn btn-danger fw-bold shadow';
            btn.innerText = 'REFAZER TESTE';

            btn.addEventListener('click', function() {
                window.__automation_restart = true;
                container.style.display = 'none';

                var feedback = document.getElementById('automation-feedback');
                if (feedback) feedback.remove();
            });

            container.appendChild(btn);
            document.body.appendChild(container);
        })();
        """
        self.driver.execute_script(script)

    def wait_for_restart_click(self, timeout_seconds=300):
        """Waits for the injected restart button click. Returns True if clicked, else False."""
        if timeout_seconds is None or timeout_seconds <= 0:
            return False

        try:
            WebDriverWait(self.driver, timeout_seconds).until(
                lambda driver: driver.execute_script("return window.__automation_restart === true")
            )
            return True
        except Exception:
            return False
