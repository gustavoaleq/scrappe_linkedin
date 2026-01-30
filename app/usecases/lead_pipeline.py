from typing import Iterable

from ..config.settings import Settings
from ..storage.base import LeadStorage
from ..storage.csv_storage import CsvLeadStorage

from .. import __init__  # noqa: F401

from usecase_container import UsecaseContainer


class LeadPipeline:
    """Pipeline principal de coleta de leads."""

    def __init__(self, settings: Settings, storage: LeadStorage | None = None) -> None:
        self.settings = settings
        self.storage = storage or CsvLeadStorage(f"{settings.output_dir}/leads.csv")
        self.container = UsecaseContainer()

    async def run_user_profiles(self, usernames: Iterable[str], *, cookies: dict[str, str]) -> None:
        scraper = self.container.scrape_linkedin_user_profile()
        collected = []

        for username in usernames:
            profile = await scraper.execute(
                username=username,
                user_agent=self.settings.user_agent,
                cookies=cookies,
            )
            collected.append(
                {
                    "type": "linkedin_user",
                    "username": username,
                    "photo_url": profile.get("photo_url"),
                    "sections": profile.get("sections"),
                }
            )

        self.storage.save(collected)

    async def send_connection_requests(
        self,
        vanity_names: Iterable[str],
        *,
        cookies: dict[str, str],
        message: str | None = None,
    ) -> None:
        connector = self.container.connect_linkedin_user_profile()

        for vanity_name in vanity_names:
            await connector.execute(
                vanity_name=vanity_name,
                message=message,
                user_agent=self.settings.user_agent,
                cookies=cookies,
            )

    async def run_company_pages(self, company_slugs: Iterable[str], *, cookies: dict[str, str]) -> None:
        scraper = self.container.scrape_linkedin_company_page()
        collected = []

        for slug in company_slugs:
            company = await scraper.execute(
                company_slug=slug,
                user_agent=self.settings.user_agent,
                cookies=cookies,
            )
            collected.append(
                {
                    "type": "linkedin_company",
                    "company_slug": slug,
                    "logo_url": company.get("logo_url"),
                    "sections": company.get("sections"),
                }
            )

        self.storage.save(collected)
