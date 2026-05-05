# Automação (pytest + Selenium)

Projeto de automação de testes web usando **pytest** + **Selenium** com Page Objects.

## Requisitos

- Python 3.10+
- Google Chrome instalado

## Instalação

```bash
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuração

1. Copie o arquivo de exemplo:

```bash
copy .env.example .env
```

2. Ajuste as variáveis no `.env`.

Observação: **não commite** o `.env` (ele contém credenciais). O repositório já ignora esse arquivo via `.gitignore`.

## Rodando os testes

```bash
pytest
```

O relatório HTML é gerado em `reports/report.html` (configurado em `pytest.ini`).

### Headless

No `.env`:

```text
HEADLESS=true
```

### Manter navegador aberto ao falhar (debug local)

No `.env`:

```text
KEEP_BROWSER_OPEN_ON_FAIL=true
```

## Estrutura

- `pages/`: Page Objects
- `tests/`: testes
- `utils/`: configuração
- `reports/`: artefatos e relatório HTML
