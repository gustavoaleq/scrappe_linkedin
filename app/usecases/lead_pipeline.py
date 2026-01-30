from typing import Iterable
from datetime import datetime

from ..config.settings import Settings
from ..storage.base import LeadStorage
from ..storage.csv_storage import CsvLeadStorage

from .. import __init__  # noqa: F401

from usecase_container import UsecaseContainer
from app.utils.linkedin_urls import parse_urls


class LeadPipeline:
    """Pipeline principal de coleta de leads."""

    def __init__(self, settings: Settings, storage: LeadStorage | None = None) -> None:
        self.settings = settings
        self.storage = storage or CsvLeadStorage(f"{settings.output_dir}/leads.csv")
        self.container = UsecaseContainer()

    async def run_user_profiles(self, usernames: Iterable[str], *, cookies: dict[str, str]) -> dict:
        scraper = self.container.scrape_linkedin_user_profile()
        collected = []
        errors = []
        success = 0

        for username in usernames:
            try:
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
                success += 1
            except Exception as exc:
                errors.append({"type": "linkedin_user", "username": username, "error": str(exc)})

        self.storage.save(collected)
        return {"success": success, "errors": errors}

    async def send_connection_requests(
        self,
        vanity_names: Iterable[str],
        *,
        cookies: dict[str, str],
        message: str | None = None,
    ) -> dict:
        connector = self.container.connect_linkedin_user_profile()
        errors = []
        success = 0

        for vanity_name in vanity_names:
            try:
                result = await connector.execute(
                    vanity_name=vanity_name,
                    message=message,
                    user_agent=self.settings.user_agent,
                    cookies=cookies,
                )
                if result.get("success"):
                    success += 1
                else:
                    errors.append(
                        {"type": "invite", "vanity_name": vanity_name, "error": result.get("message")}
                    )
            except Exception as exc:
                errors.append({"type": "invite", "vanity_name": vanity_name, "error": str(exc)})

        return {"success": success, "errors": errors}

    async def run_company_pages(self, company_slugs: Iterable[str], *, cookies: dict[str, str]) -> dict:
        scraper = self.container.scrape_linkedin_company_page()
        collected = []
        errors = []
        success = 0

        for slug in company_slugs:
            try:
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
                success += 1
            except Exception as exc:
                errors.append({"type": "linkedin_company", "company_slug": slug, "error": str(exc)})

        self.storage.save(collected)
        return {"success": success, "errors": errors}

    def parse_urls(self, urls: Iterable[str]) -> tuple[list[str], list[str]]:
        return parse_urls(list(urls))

    def summary(
        self,
        *,
        profiles: dict | None = None,
        companies: dict | None = None,
        invites: dict | None = None,
        attempted_invites: int = 0,
    ) -> dict:
        profiles = profiles or {"success": 0, "errors": []}
        companies = companies or {"success": 0, "errors": []}
        invites = invites or {"success": 0, "errors": []}

        error_count = len(profiles.get("errors", [])) + len(companies.get("errors", [])) + len(
            invites.get("errors", [])
        )

        invite_success = invites.get("success", 0)
        success_rate = 0.0
        if attempted_invites:
            success_rate = invite_success / attempted_invites

        return {
            "leads_total": profiles.get("success", 0) + companies.get("success", 0),
            "invites_sent": invite_success,
            "invite_success_rate": success_rate,
            "last_execution": datetime.utcnow().isoformat(),
            "errors": error_count,
        }
