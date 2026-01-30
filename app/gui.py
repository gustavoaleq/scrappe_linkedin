import json
import os
import threading
from dataclasses import dataclass, asdict

import ttkbootstrap as ttk
from ttkbootstrap.constants import BOTH, LEFT, RIGHT, X, Y

from app.orchestrator.pipeline import run_pipeline


CONFIG_PATH = os.path.join("app", "output", "config.json")


@dataclass
class GuiConfig:
    usernames: str = ""
    companies: str = ""
    cookies_json: str = ""
    li_at: str = ""
    jsessionid: str = ""
    send_invites: bool = False
    invite_message: str = ""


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
        super().__init__(themename="flatly")
        self.title("Scrappe LinkedIn")
        self.geometry("900x620")

        self.config_data = load_config()
        self._build_ui()

    def _build_ui(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill=BOTH, expand=True, padx=16, pady=12)

        self.tab_leads = ttk.Frame(notebook)
        self.tab_cookies = ttk.Frame(notebook)
        self.tab_actions = ttk.Frame(notebook)
        self.tab_config = ttk.Frame(notebook)

        notebook.add(self.tab_leads, text="Leads")
        notebook.add(self.tab_cookies, text="Cookies")
        notebook.add(self.tab_actions, text="Ações")
        notebook.add(self.tab_config, text="Config")

        self._build_leads_tab()
        self._build_cookies_tab()
        self._build_actions_tab()
        self._build_config_tab()

        self.status = ttk.Label(self, text="Pronto para executar.", bootstyle="secondary")
        self.status.pack(fill=X, padx=16, pady=(0, 12))

    def _build_leads_tab(self) -> None:
        frame = self.tab_leads
        ttk.Label(frame, text="Usernames (separados por vírgula):").pack(anchor="w", padx=12, pady=(12, 4))
        self.usernames_var = ttk.StringVar(value=self.config_data.usernames)
        ttk.Entry(frame, textvariable=self.usernames_var).pack(fill=X, padx=12)

        ttk.Label(frame, text="Companies (slugs separados por vírgula):").pack(anchor="w", padx=12, pady=(12, 4))
        self.companies_var = ttk.StringVar(value=self.config_data.companies)
        ttk.Entry(frame, textvariable=self.companies_var).pack(fill=X, padx=12)

        note = (
            "Use usernames como aparecem em https://www.linkedin.com/in/<username>/\n"
            "e companies como https://www.linkedin.com/company/<slug>/about/"
        )
        ttk.Label(frame, text=note, bootstyle="secondary").pack(anchor="w", padx=12, pady=(8, 0))

    def _build_cookies_tab(self) -> None:
        frame = self.tab_cookies
        ttk.Label(frame, text="Cookies JSON (opcional):").pack(anchor="w", padx=12, pady=(12, 4))
        self.cookies_json_var = ttk.StringVar(value=self.config_data.cookies_json)
        ttk.Entry(frame, textvariable=self.cookies_json_var).pack(fill=X, padx=12)

        ttk.Label(frame, text="li_at:").pack(anchor="w", padx=12, pady=(12, 4))
        self.li_at_var = ttk.StringVar(value=self.config_data.li_at)
        ttk.Entry(frame, textvariable=self.li_at_var, show="*").pack(fill=X, padx=12)

        ttk.Label(frame, text="JSESSIONID:").pack(anchor="w", padx=12, pady=(12, 4))
        self.jsessionid_var = ttk.StringVar(value=self.config_data.jsessionid)
        ttk.Entry(frame, textvariable=self.jsessionid_var, show="*").pack(fill=X, padx=12)

        help_text = (
            "Você pode informar cookies pelo JSON ou pelos campos acima.\n"
            "Cookies expiram com frequência; valide se estiver falhando."
        )
        ttk.Label(frame, text=help_text, bootstyle="secondary").pack(anchor="w", padx=12, pady=(8, 0))

    def _build_actions_tab(self) -> None:
        frame = self.tab_actions
        self.send_invites_var = ttk.BooleanVar(value=self.config_data.send_invites)
        ttk.Checkbutton(
            frame,
            text="Enviar convite com nota (opção de risco; desativado por padrão)",
            variable=self.send_invites_var,
            bootstyle="warning",
        ).pack(anchor="w", padx=12, pady=(12, 4))

        ttk.Label(frame, text="Mensagem do convite (opcional):").pack(anchor="w", padx=12, pady=(8, 4))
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

        ttk.Button(frame, text="Executar pipeline", bootstyle="success", command=self._run).pack(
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
        self._set_status("Preset carregado.", "info")

    def _run(self) -> None:
        config = self._collect_config()
        if not config.usernames and not config.companies:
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
                run_pipeline(
                    [u.strip() for u in config.usernames.split(",") if u.strip()],
                    [c.strip() for c in config.companies.split(",") if c.strip()],
                    cookies,
                    send_invites=config.send_invites,
                    invite_message=config.invite_message or None,
                )
                self._set_status("Finalizado com sucesso.", "success")
            except Exception as exc:
                self._set_status(f"Erro: {exc}", "danger")

        threading.Thread(target=_worker, daemon=True).start()

    def _set_status(self, text: str, style: str) -> None:
        def _update() -> None:
            self.status.configure(text=text, bootstyle=style)

        self.after(0, _update)


def main() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
