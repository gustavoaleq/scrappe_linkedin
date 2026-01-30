# Arquitetura do Sistema de Automação LinkedIn (Scrape de Leads)

## 1) Visão geral
O projeto atual é um conjunto de “use cases” assíncronos que usam Playwright para navegar e capturar HTML, e BeautifulSoup para extrair dados. A base comum é o `ScrapeResource`, que encapsula a navegação (headless), injeção de script anti-detecção, cookies, headers e pós-processamento de HTML (links absolutos).

Objetivo do sistema: automatizar a obtenção de leads via LinkedIn (perfis e empresas), com apoio opcional de busca no Google, e com capacidade adicional de enviar convite de conexão.

## 2) Componentes atuais (módulos)

### 2.1. `scrape_resource.py` — Núcleo de navegação
**Responsabilidade:**
- Abrir navegador Playwright em modo headless.
- Criar contexto com headers, cookies, user-agent e locale.
- Executar navegação (URL) e “navigation_fn” personalizada.
- Retornar HTML final com links absolutos.

**Pontos-chave:**
- Anti-detecção via `page.add_init_script`.
- Cookies são adicionados por domínio.
- Funciona como “infraestrutura” para todos os outros scrapers.

### 2.2. `scrape_linkedin_user_profile.py` — Scrape de perfil de usuário
**Responsabilidade:**
- Acessar `https://www.linkedin.com/in/{username}/`.
- Expandir botões de “more” para conteúdo completo.
- Extrair foto de perfil e seções de texto.

**Saída (JSON):**
```json
{
  "photo_url": "...",
  "sections": [
    {"title": "...", "content": "..."}
  ]
}
```

### 2.3. `scrape_linkedin_company_page.py` — Scrape de página de empresa
**Responsabilidade:**
- Acessar `https://www.linkedin.com/company/{slug}/about/`.
- Expandir conteúdo usando múltiplos seletores de “more”.
- Extrair logo e seções de texto.

**Saída (JSON):**
```json
{
  "logo_url": "...",
  "sections": [
    {"title": "...", "content": "..."}
  ]
}
```

### 2.4. `scrape_google.py` — Scrape de busca Google
**Responsabilidade:**
- Montar URL de busca e parsear resultados com título, URL, snippet e posição.

**Saída (JSON):**
```json
{
  "query": "...",
  "results": [
    {"title": "...", "url": "...", "snippet": "...", "position": 1}
  ]
}
```

### 2.5. `connect_linkedin_user_profile.py` — Envio de conexão
**Responsabilidade:**
- Acessar URL de convite do LinkedIn e clicar no botão principal (“Send”).
- Retornar status de sucesso/erro.

**Saída (JSON):**
```json
{
  "success": true,
  "message": "..."
}
```

### 2.6. `usecase_container.py` — Injeção de dependências
**Responsabilidade:**
- Fornecer instâncias dos use cases via `dependency_injector`.
- Centralizar construção do `ScrapeResource`.

## 3) Fluxo arquitetural proposto (macro)

1. **Fonte de leads**
   - Via busca Google por operadores (“site:linkedin.com/in …”).
   - Via listas internas (planilha/CRM) ou páginas de empresas.

2. **Coleta de dados**
   - Scrape de perfil individual (`ScrapeLinkedInUserProfile`).
   - Scrape de empresa (`ScrapeLinkedInCompanyPage`).

3. **Enriquecimento**
   - Normalização de campos e extração de dados relevantes (cargo, setor, descrição, etc.).
   - (Futuro) integração com APIs de enriquecimento/CRM.

4. **Ação automatizada (opcional)**
   - Envio de convite (`ConnectLinkedInUserProfile`).
   - (Futuro) sequência de mensagens ou follow-up.

5. **Armazenamento**
   - Banco/CSV/planilha para persistência dos leads e status.

6. **Observabilidade**
   - Logs por execução, erros, tempo de resposta, bloqueios.

## 4) Pontos de integração (inputs/outputs)

**Entradas principais:**
- `username` (LinkedIn user profile)
- `company_slug` (LinkedIn company profile)
- `search_query` (Google)
- `cookies` de autenticação

**Saídas principais:**
- Perfis/empresas extraídos em JSON estruturado.
- Resultado de envio de conexão.

## 5) Restrições e riscos técnicos

- **Dependência de autenticação**: sem cookies válidos, os scrapers podem falhar.
- **Mudanças de DOM**: seletores do LinkedIn/Google podem quebrar.
- **Rate limiting / bloqueios**: execução em massa pode gerar bloqueio temporário ou captcha.
- **Conformidade**: verificar termos de uso e legislação local antes de automações em massa.

## 6) Melhorias arquiteturais recomendadas

1. **Camada de Orquestração**
   - Serviço/CLI que coordene: busca → scrape → enriquecer → persistir.

2. **Persistência**
   - Adapter para salvar em CSV, SQLite ou PostgreSQL.

3. **Controle de execução**
   - Fila assíncrona (Celery/RQ) ou scheduler.

4. **Resiliência**
   - Retry com backoff, detecção de captchas, rotação de user-agent.

5. **Configuração centralizada**
   - `.env` para cookies, timeouts, headers e limites.

6. **Testes**
   - Testes unitários para parsing de HTML salvo.
   - Testes de integração com mock de Playwright.

## 7) Proposta de organização futura do sistema

```
app/
  usecases/
  scrapers/
  storage/
  orchestrator/
  config/
  logs/
```

- **scrapers/**: implementações Playwright + parsing.
- **usecases/**: fluxos de negócio (ex: “coletar leads por nicho”).
- **storage/**: adaptadores de banco/planilha.
- **orchestrator/**: pipeline principal e filas.
- **config/**: variáveis de ambiente e políticas.

## 8) Decisões arquiteturais (ADR resumidas)

- **Playwright** como motor de navegação (robusto para JS).
- **BeautifulSoup** para extração de dados (simplicidade e flexibilidade).
- **DI Container** para modularidade e testabilidade.

---

Se quiser, posso detalhar um fluxo completo com tarefas, estado, persistência e escalabilidade, ou já implementar a camada de orquestração.
