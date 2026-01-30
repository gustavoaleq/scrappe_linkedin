import json
import os
import threading
from dataclasses import dataclass, asdict

import ttkbootstrap as ttk
from ttkbootstrap.constants import BOTH, LEFT, X

from app.orchestrator.pipeline import run_pipeline
from app.utils.linkedin_urls import parse_urls


CONFIG_PATH = os.path.join("app", "output", "config.json")
LOGO_PATH = os.path.join("app", "assets", "logo.png")

COLOR_BG = "#0b0b0b"
COLOR_PANEL = "#121212"
COLOR_TEXT = "#f5f5f5"
COLOR_MUTED = "#bdbdbd"
COLOR_ACCENT = "#f5d547"
COLOR_BORDER = "#242424"


@dataclass
class GuiConfig:
    usernames: str = ""
    companies: str = ""
    cookies_json: str = ""
    li_at: str = ""
    jsessionid: str = ""
    send_invites: bool = False
    invite_message: str = ""
    urls_file: str = ""


def _ensure_output_dir() -> None:
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)


def load_config() -> GuiConfig:
    if not os.path.exists(CONFIG_PATH):
        return GuiConfig()
    with open(CONFIG_PATH, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        return GuiConfig()
    return GuiConfig(**{k: data.get(k, v) for k, v in asdict(GuiConfig()).items()})


def save_config(config: GuiConfig) -> None:
    _ensure_output_dir()
    with open(CONFIG_PATH, "w", encoding="utf-8") as handle:
        json.dump(asdict(config), handle, ensure_ascii=False, indent=2)


class App(ttk.Window):
    def __init__(self) -> None:
        super().__init__(themename="darkly")
        self.title("Scrappe LinkedIn")
        self.geometry("900x620")
        self._apply_theme()

        self.config_data = load_config()
        self._build_ui()

    def _apply_theme(self) -> None:
        self.configure(bg=COLOR_BG)
        style = self.style
        style.configure("App.TFrame", background=COLOR_BG)
        style.configure("Panel.TFrame", background=COLOR_PANEL)
        style.configure("App.TLabel", background=COLOR_BG, foreground=COLOR_TEXT)
        style.configure("Muted.TLabel", background=COLOR_BG, foreground=COLOR_MUTED)
        style.configure("Panel.TLabel", background=COLOR_PANEL, foreground=COLOR_TEXT)
        style.configure("PanelMuted.TLabel", background=COLOR_PANEL, foreground=COLOR_MUTED)
        style.configure("TNotebook", background=COLOR_BG, bordercolor=COLOR_BORDER)
        style.configure("TNotebook.Tab", padding=(12, 6), background=COLOR_PANEL)
        style.map(
            "TNotebook.Tab",
            background=[("selected", COLOR_BG)],
            foreground=[("selected", COLOR_TEXT)],
        )

    def _build_ui(self) -> None:
        root = ttk.Frame(self, style="App.TFrame")
        root.pack(fill=BOTH, expand=True, padx=16, pady=12)

        header = ttk.Frame(root, style="App.TFrame")
        header.pack(fill=X, pady=(0, 12))
        if os.path.exists(LOGO_PATH):
            try:
                self.logo_img = ttk.PhotoImage(file=LOGO_PATH)
                ttk.Label(header, image=self.logo_img, style="App.TLabel").pack(side=LEFT, padx=(0, 8))
            except Exception:
                self.logo_img = None

        ttk.Label(header, text="Freedom.ai", font=("Segoe UI", 20, "bold"), style="App.TLabel").pack(
            side=LEFT
        )
        ttk.Label(
            header,
            text="LinkedIn Leads Automation",
            font=("Segoe UI", 11),
            style="Muted.TLabel",
        ).pack(side=LEFT, padx=(12, 0))

        metrics = ttk.Frame(root, style="App.TFrame")
        metrics.pack(fill=X, pady=(0, 12))

        self.metric_labels = {}
        for title in [
            "Leads coletados",
            "Convites enviados",
            "Taxa de sucesso",
            "Ultima execucao",
            "Erros",
        ]:
            card = ttk.Frame(metrics, style="Panel.TFrame")
            card.pack(side=LEFT, expand=True, fill=X, padx=6)
            ttk.Label(card, text=title, style="PanelMuted.TLabel").pack(anchor="w", padx=10, pady=(8, 0))
            value = ttk.Label(card, text="—", font=("Segoe UI", 14, "bold"), style="Panel.TLabel")
            value.pack(anchor="w", padx=10, pady=(2, 8))
            self.metric_labels[title] = value

        notebook = ttk.Notebook(root)
        notebook.pack(fill=BOTH, expand=True)

        self.tab_leads = ttk.Frame(notebook, style="Panel.TFrame")
        self.tab_cookies = ttk.Frame(notebook, style="Panel.TFrame")
        self.tab_actions = ttk.Frame(notebook, style="Panel.TFrame")
        self.tab_config = ttk.Frame(notebook, style="Panel.TFrame")

        notebook.add(self.tab_leads, text="Leads")
        notebook.add(self.tab_cookies, text="Cookies")
        notebook.add(self.tab_actions, text="Ações")
        notebook.add(self.tab_config, text="Config")

        self._build_leads_tab()
        self._build_cookies_tab()
        self._build_actions_tab()
        self._build_config_tab()

        self.status = ttk.Label(root, text="Pronto para executar.", bootstyle="secondary")
        self.status.pack(fill=X, pady=(12, 0))

    def _build_leads_tab(self) -> None:
        frame = self.tab_leads
        ttk.Label(frame, text="Usernames (separados por vírgula):", style="Panel.TLabel").pack(
            anchor="w", padx=12, pady=(12, 4)
        )
        self.usernames_var = ttk.StringVar(value=self.config_data.usernames)
        ttk.Entry(frame, textvariable=self.usernames_var).pack(fill=X, padx=12)

        ttk.Label(frame, text="Companies (slugs separados por vírgula):", style="Panel.TLabel").pack(
            anchor="w", padx=12, pady=(12, 4)
        )
        self.companies_var = ttk.StringVar(value=self.config_data.companies)
        ttk.Entry(frame, textvariable=self.companies_var).pack(fill=X, padx=12)

        ttk.Label(frame, text="Arquivo de URLs (opcional):", style="Panel.TLabel").pack(
            anchor="w", padx=12, pady=(12, 4)
        )
        self.urls_file_var = ttk.StringVar(value=self.config_data.urls_file)
        ttk.Entry(frame, textvariable=self.urls_file_var).pack(fill=X, padx=12)

        note = (
            "Use usernames como aparecem em https://www.linkedin.com/in/<username>/\n"
            "e companies como https://www.linkedin.com/company/<slug>/about/"
        )
        ttk.Label(frame, text=note, style="PanelMuted.TLabel").pack(anchor="w", padx=12, pady=(8, 0))

    def _build_cookies_tab(self) -> None:
        frame = self.tab_cookies
        ttk.Label(frame, text="Cookies JSON (opcional):", style="Panel.TLabel").pack(
            anchor="w", padx=12, pady=(12, 4)
        )
        self.cookies_json_var = ttk.StringVar(value=self.config_data.cookies_json)
        ttk.Entry(frame, textvariable=self.cookies_json_var).pack(fill=X, padx=12)

        ttk.Label(frame, text="li_at:", style="Panel.TLabel").pack(anchor="w", padx=12, pady=(12, 4))
        self.li_at_var = ttk.StringVar(value=self.config_data.li_at)
        ttk.Entry(frame, textvariable=self.li_at_var, show="*").pack(fill=X, padx=12)

        ttk.Label(frame, text="JSESSIONID:", style="Panel.TLabel").pack(anchor="w", padx=12, pady=(12, 4))
        self.jsessionid_var = ttk.StringVar(value=self.config_data.jsessionid)
        ttk.Entry(frame, textvariable=self.jsessionid_var, show="*").pack(fill=X, padx=12)

        help_text = (
            "Você pode informar cookies pelo JSON ou pelos campos acima.\n"
            "Cookies expiram com frequência; valide se estiver falhando."
        )
        ttk.Label(frame, text=help_text, style="PanelMuted.TLabel").pack(anchor="w", padx=12, pady=(8, 0))

    def _build_actions_tab(self) -> None:
        frame = self.tab_actions
        self.send_invites_var = ttk.BooleanVar(value=self.config_data.send_invites)
        ttk.Checkbutton(
            frame,
            text="Enviar convite com nota (opção de risco; desativado por padrão)",
            variable=self.send_invites_var,
            bootstyle="warning",
        ).pack(anchor="w", padx=12, pady=(12, 4))

        ttk.Label(frame, text="Mensagem do convite (opcional):", style="Panel.TLabel").pack(
            anchor="w", padx=12, pady=(8, 4)
        )
        self.invite_message_var = ttk.StringVar(value=self.config_data.invite_message)
        ttk.Entry(frame, textvariable=self.invite_message_var).pack(fill=X, padx=12)

        ttk.Label(
            frame,
            text="Aviso: envios automáticos podem gerar bloqueios ou captcha.",
            bootstyle="danger",
        ).pack(anchor="w", padx=12, pady=(8, 0))

    def _build_config_tab(self) -> None:
        frame = self.tab_config

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=X, padx=12, pady=(12, 4))

        ttk.Button(btn_frame, text="Salvar preset", command=self._save_preset).pack(side=LEFT)
        ttk.Button(btn_frame, text="Carregar preset", command=self._load_preset).pack(side=LEFT, padx=8)

        ttk.Separator(frame).pack(fill=X, padx=12, pady=12)

        ttk.Button(frame, text="Executar pipeline", bootstyle="warning", command=self._run).pack(
            anchor="center", pady=16
        )

    def _collect_config(self) -> GuiConfig:
        return GuiConfig(
            usernames=self.usernames_var.get().strip(),
            companies=self.companies_var.get().strip(),
            cookies_json=self.cookies_json_var.get().strip(),
            li_at=self.li_at_var.get().strip(),
            jsessionid=self.jsessionid_var.get().strip(),
            send_invites=self.send_invites_var.get(),
            invite_message=self.invite_message_var.get().strip(),
            urls_file=self.urls_file_var.get().strip(),
        )

    def _save_preset(self) -> None:
        config = self._collect_config()
        save_config(config)
        self._set_status("Preset salvo em app/output/config.json", "success")

    def _load_preset(self) -> None:
        self.config_data = load_config()
        self.usernames_var.set(self.config_data.usernames)
        self.companies_var.set(self.config_data.companies)
        self.cookies_json_var.set(self.config_data.cookies_json)
        self.li_at_var.set(self.config_data.li_at)
        self.jsessionid_var.set(self.config_data.jsessionid)
        self.send_invites_var.set(self.config_data.send_invites)
        self.invite_message_var.set(self.config_data.invite_message)
        self.urls_file_var.set(self.config_data.urls_file)
        self._set_status("Preset carregado.", "info")

    def _run(self) -> None:
        config = self._collect_config()
        if not config.usernames and not config.companies and not config.urls_file:
            self._set_status("Informe usernames e/ou companies.", "danger")
            return

        cookies = {}
        if config.cookies_json:
            try:
                with open(config.cookies_json, "r", encoding="utf-8") as handle:
                    data = json.load(handle)
                if isinstance(data, dict):
                    cookies.update({str(k): str(v) for k, v in data.items()})
            except Exception as exc:
                self._set_status(f"Falha ao ler cookies JSON: {exc}", "danger")
                return

        if config.li_at:
            cookies["li_at"] = config.li_at
        if config.jsessionid:
            cookies["JSESSIONID"] = config.jsessionid

        if not cookies:
            self._set_status("Cookies ausentes. Informe JSON ou li_at/JSESSIONID.", "danger")
            return

        self._set_status("Executando pipeline...", "warning")
        save_config(config)

        def _worker() -> None:
            try:
                usernames = [u.strip() for u in config.usernames.split(",") if u.strip()]
                companies = [c.strip() for c in config.companies.split(",") if c.strip()]

                if config.urls_file:
                    try:
                        with open(config.urls_file, "r", encoding="utf-8") as handle:
                            urls = [line.strip() for line in handle.readlines() if line.strip()]
                        file_usernames, file_companies = parse_urls(urls)
                        usernames.extend(file_usernames)
                        companies.extend(file_companies)
                    except Exception as exc:
                        self._set_status(f"Falha ao ler arquivo de URLs: {exc}", "danger")
                        return

                result = run_pipeline(
                    usernames,
                    companies,
                    cookies,
                    send_invites=config.send_invites,
                    invite_message=config.invite_message or None,
                )
                self._set_status("Finalizado com sucesso.", "success")
                self._update_metrics(result)
            except Exception as exc:
                self._set_status(f"Erro: {exc}", "danger")

        threading.Thread(target=_worker, daemon=True).start()

    def _set_status(self, text: str, style: str) -> None:
        def _update() -> None:
            self.status.configure(text=text, bootstyle=style)

        self.after(0, _update)

    def _update_metrics(self, summary: dict) -> None:
        def _update() -> None:
            leads = summary.get("leads_total", "—")
            invites = summary.get("invites_sent", "—")
            rate = summary.get("invite_success_rate", 0.0)
            last = summary.get("last_execution", "—")
            errors = summary.get("errors", "—")

            if isinstance(rate, float):
                rate_text = f"{rate * 100:.0f}%"
            else:
                rate_text = str(rate)

            self.metric_labels["Leads coletados"].configure(text=str(leads))
            self.metric_labels["Convites enviados"].configure(text=str(invites))
            self.metric_labels["Taxa de sucesso"].configure(text=rate_text)
            self.metric_labels["Ultima execucao"].configure(text=str(last))
            self.metric_labels["Erros"].configure(text=str(errors))

        self.after(0, _update)


def main() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
