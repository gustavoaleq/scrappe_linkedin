# Guia da Interface (GUI)

Este documento explica como usar a interface gráfica do Scrappe LinkedIn, quais campos são obrigatórios e o que cada opção faz.

## 1) Como abrir a GUI
```bash
python -m app.gui
```
Ou via Makefile:
```bash
make gui
```

## 2) Campos obrigatórios
Para executar o pipeline, você precisa informar:
- **Usernames** (LinkedIn) **ou** **Companies** **ou** um **Arquivo de URLs**
- **Cookies válidos** (`li_at` e `JSESSIONID`) via JSON ou campos diretos

Sem esses itens, o sistema não consegue acessar o LinkedIn.

## 3) Mapeamento dos campos (aba por aba)

### Aba: Leads
- **Usernames (separados por vírgula)**
  - Ex: `johndoe, janedoe`
  - Usado para acessar `https://www.linkedin.com/in/<username>/`

- **Companies (slugs separados por vírgula)**
  - Ex: `google, microsoft`
  - Usado para acessar `https://www.linkedin.com/company/<slug>/about/`

- **Arquivo de URLs (opcional)**
  - Caminho para um arquivo `.txt` com uma URL por linha.
  - Exemplo de arquivo: `samples/urls.txt`
  - O sistema extrai automaticamente usernames e companies das URLs.

### Aba: Cookies
- **Cookies JSON (opcional)**
  - Caminho para um arquivo `cookies.json` com:
    ```json
    {"li_at": "...", "JSESSIONID": "..."}
    ```

- **li_at** e **JSESSIONID**
  - Cookies de sessão logada no LinkedIn.
  - Podem ser usados diretamente se você não quiser JSON.

### Aba: Ações
- **Enviar convite com nota**
  - Desativado por padrão.
  - Se ativado, envia convite para os usernames informados.

- **Mensagem do convite (opcional)**
  - Nota enviada junto ao convite.
  - Se vazio, envia convite sem mensagem.

> Aviso: convites automáticos podem gerar bloqueios ou captcha.

### Aba: Config
- **Salvar preset**
  - Salva os campos preenchidos em `app/output/config.json`.
- **Carregar preset**
  - Recupera os dados salvos.
- **Executar pipeline**
  - Inicia a coleta e atualiza as métricas.

## 4) Métricas no topo
- **Leads coletados**: total de perfis/empresas processados com sucesso.
- **Convites enviados**: número de convites enviados (se ativado).
- **Taxa de sucesso**: convites enviados / convites tentados.
- **Última execução**: timestamp da última execução.
- **Erros**: número de falhas na execução.

## 5) Onde ficam os resultados
- Arquivo CSV: `app/output/leads.csv`
- Presets: `app/output/config.json`

## 6) Logo
Para exibir a logo da Freedom, coloque o arquivo em:
```
app/assets/logo.png
```

## 7) Teste rápido
Use o arquivo de exemplo `samples/urls.txt`, informe seus cookies e rode.
