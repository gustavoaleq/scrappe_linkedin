import asyncio
from typing import Iterable

from app.config.settings import settings
from app.usecases.lead_pipeline import LeadPipeline


def run_pipeline(usernames: Iterable[str], company_slugs: Iterable[str], cookies: dict[str, str]) -> None:
    pipeline = LeadPipeline(settings=settings)

    async def _runner() -> None:
        if usernames:
            await pipeline.run_user_profiles(usernames, cookies=cookies)
        if company_slugs:
            await pipeline.run_company_pages(company_slugs, cookies=cookies)

    asyncio.run(_runner())
