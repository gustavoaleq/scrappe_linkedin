# Scrappe LinkedIn

Projeto em Python para automação de coleta de leads via LinkedIn usando Playwright + BeautifulSoup.

## O que este projeto faz
- Faz scrape de **perfis de usuários** do LinkedIn.
- Faz scrape de **páginas de empresas** do LinkedIn.
- Faz scrape de **resultados do Google** (útil para encontrar perfis/empresas).
- (Opcional) Envia **convite de conexão** no LinkedIn.

## Estrutura principal
- `scrape_resource.py`: motor de navegação (Playwright) e base de scraping.
- `scrape_linkedin_user_profile.py`: coleta de perfil de usuário.
- `scrape_linkedin_company_page.py`: coleta de página de empresa.
- `scrape_google.py`: coleta de resultados do Google.
- `connect_linkedin_user_profile.py`: envio de conexão.
- `app/`: camada de orquestração (pipeline e storage em CSV).

## Requisitos
- Python 3.11+
- Playwright
- BeautifulSoup4
- dependency-injector

Instalação (exemplo):
```bash
pip install -r requirements.txt
playwright install chromium
```

## Como usar

### 1) CLI oficial (argparse)

Exemplo com cookies via parâmetros:
```bash
python -m app.cli --usernames johndoe,janedoe --companies google,microsoft --cookie li_at=SEU_COOKIE --cookie JSESSIONID=SEU_COOKIE
```

Exemplo com cookies via JSON:
```bash
python -m app.cli --usernames johndoe --cookies-json ./cookies.json
```

### 2) Pipeline de coleta (via script)
Crie um script simples (ex.: `run_pipeline.py`):
```python
from app.orchestrator.pipeline import run_pipeline

usernames = ["johndoe", "janedoe"]
company_slugs = ["google", "microsoft"]

# cookies do LinkedIn (obrigatório)
cookies = {
    "li_at": "SEU_COOKIE_AQUI",
    "JSESSIONID": "SEU_COOKIE_AQUI",
}

run_pipeline(usernames, company_slugs, cookies)
```

Execute:
```bash
python run_pipeline.py
```

Os dados serão salvos em `app/output/leads.csv`.

### 3) Uso direto dos scrapers
```python
import asyncio
from usecase_container import UsecaseContainer

async def main():
    container = UsecaseContainer()
    scraper = container.scrape_linkedin_user_profile()
    data = await scraper.execute(
        username="johndoe",
        cookies={"li_at": "...", "JSESSIONID": "..."},
    )
    print(data)

asyncio.run(main())
```

## Makefile (execução rápida)

Instala dependências e o Chromium do Playwright:
```bash
make install
```

Executa pipeline com cookies em JSON:
```bash
make run usernames=johndoe,janedoe companies=google cookies=./cookies.json
```

Somente perfis:
```bash
make run-usernames usernames=johndoe cookies=./cookies.json
```

Somente empresas:
```bash
make run-companies companies=google,microsoft cookies=./cookies.json
```

## Configuração
Variáveis de ambiente disponíveis (opcionais):
- `SCRAPER_USER_AGENT`
- `PAGE_LOAD_TIMEOUT_MS`
- `POST_LOAD_WAIT_MS`
- `OUTPUT_DIR`

## Observações importantes
- O scraping do LinkedIn **depende de cookies válidos**.
- Em grandes volumes, pode haver bloqueios/captchas.
- Verifique termos de uso e legislação local antes de automatizar em escala.

## Roadmap sugerido
- CLI de execução com parâmetros
- Persistência em SQLite/Postgres
- Normalização e enriquecimento de dados
- Scheduler e fila de execução

---

Se quiser, posso adicionar validação de cookies, detecção de captcha e um modo de reautenticação assistida.
