import os
from dotenv import load_dotenv

load_dotenv()


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "y", "on"}


class Config:
    BASE_URL = os.getenv("BASE_URL", "http://painelmvhomolog.phcnet.usp.br/GerencialFugulin")
    LOGIN_URL = os.getenv("LOGIN_URL", "http://sistemashchomolog.phcnet.usp.br/Conta/Login")
    USERNAME = os.getenv("PAINEL_USER", "")
    PASSWORD = os.getenv("PAINEL_PASS", "")
    TIMEOUT = int(os.getenv("TIMEOUT", "10"))

    BROWSER = os.getenv("BROWSER", "chrome").strip().lower()
    HEADLESS = _env_bool("HEADLESS", False)
    REPORTS_DIR = os.getenv("REPORTS_DIR", "reports")
    KEEP_BROWSER_OPEN_ON_FAIL = _env_bool("KEEP_BROWSER_OPEN_ON_FAIL", False)

    AUTO_LOGIN = _env_bool("AUTO_LOGIN", False)
    MANUAL_LOGIN_TIMEOUT = int(os.getenv("MANUAL_LOGIN_TIMEOUT", "300"))

    RESTART_BUTTON = _env_bool("RESTART_BUTTON", True)
    RESTART_WAIT_SECONDS = int(os.getenv("RESTART_WAIT_SECONDS", "300"))
