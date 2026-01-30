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
- ttkbootstrap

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

Enviar convites com nota (opcional):
```bash
python -m app.cli --usernames johndoe --cookies-json ./cookies.json --send-invites --invite-message "Olá, gostaria de me conectar."
```

Usar arquivo de URLs:
```bash
python -m app.cli --urls-file ./samples/urls.txt --cookies-json ./cookies.json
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

### 4) Interface gráfica (GUI)
Execute a interface:
```bash
python -m app.gui
```

Na GUI você consegue:
- Informar usernames/companies
- Carregar cookies via JSON ou campos
- Salvar presets
- (Opcional) enviar convites com nota
- Usar arquivo de URLs (`.txt`) com uma URL por linha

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

Executar GUI:
```bash
python -m app.gui
```

Ou via Makefile:
```bash
make gui
```

Guia completo da GUI:
- `GUI_GUIDE.md`

## Configuração
Variáveis de ambiente disponíveis (opcionais):
- `SCRAPER_USER_AGENT`
- `PAGE_LOAD_TIMEOUT_MS`
- `POST_LOAD_WAIT_MS`
- `OUTPUT_DIR`

## Como obter cookies do LinkedIn

1) Abra o LinkedIn e faça login.
2) Pressione `F12` para abrir as DevTools.
3) Vá em `Application` (ou “Aplicativo”).
4) No menu à esquerda: `Storage` → `Cookies` → `https://www.linkedin.com`.
5) Copie os valores de `li_at` e `JSESSIONID`.

Crie um arquivo `cookies.json` com este formato:
```json
{
  "li_at": "SEU_VALOR_AQUI",
  "JSESSIONID": "SEU_VALOR_AQUI"
}
```

## Observações importantes
- O scraping do LinkedIn **depende de cookies válidos**.
- Em grandes volumes, pode haver bloqueios/captchas.
- Verifique termos de uso e legislação local antes de automatizar em escala.
- Envios automáticos de convite/mensagem podem aumentar risco de bloqueio.

---
