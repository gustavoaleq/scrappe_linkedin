# Contexto do Projeto (Scrappe LinkedIn)

Última atualização: 2026-01-30

## Objetivo
Automação de coleta de leads via LinkedIn, com uso de Playwright + BeautifulSoup, pipeline e CLI. GUI com ttkbootstrap criada e estilizada para a identidade visual Freedom.ai, com presets e opção (desativada por padrão) de mensagem automática.

## Estrutura existente
- Scrapers: `scrape_resource.py`, `scrape_linkedin_user_profile.py`, `scrape_linkedin_company_page.py`, `scrape_google.py`
- Ação: `connect_linkedin_user_profile.py` (envio de convite)
- DI: `usecase_container.py`
- Orquestração: `app/` (pipeline, storage CSV, config, CLI)
- Docs: `README.md`, `ARCHITECTURE.md`
- GUI guide: `GUI_GUIDE.md`

## CLI
Arquivo: `app/cli.py`
Exemplo:
`python -m app.cli --usernames johndoe --companies google --cookies-json ./cookies.json`

## Makefile
- `make install`
- `make run usernames=... companies=... cookies=...`
- `make gui`

## .gitignore
Ignora `app/output/`, venvs e arquivos temporários.

## Cookies
- Requer `li_at` e `JSESSIONID`.
- README tem seção explicando como obter cookies no navegador.

## Pendências
1) Ajustar GUI conforme feedback do time comercial (UX e fluxo).
2) (Opcional) Adicionar validação de cookies e reautenticação assistida.
3) (Opcional) Adicionar logs visuais na GUI durante a execução.
4) (Opcional) Subir logo em `app/assets/logo.png` para aparecer no header da GUI.

## Observações
- Mensagens automáticas devem vir com aviso de risco de bloqueio.
- Interface deve permitir ativar/desativar envio de convite e envio de mensagem.
- GUI em `app/gui.py` usa ttkbootstrap (tema flatly).
 - Atualizado para tema darkly com paleta Freedom.ai (preto + amarelo).
