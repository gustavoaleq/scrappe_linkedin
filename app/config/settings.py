from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Configuração centralizada da aplicação."""

    user_agent: str = os.getenv(
        "SCRAPER_USER_AGENT",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    )
    page_load_timeout_ms: int = int(os.getenv("PAGE_LOAD_TIMEOUT_MS", "60000"))
    post_load_wait_ms: int = int(os.getenv("POST_LOAD_WAIT_MS", "2000"))
    output_dir: str = os.getenv("OUTPUT_DIR", "./app/output")


settings = Settings()
