import asyncio
from typing import Iterable

from app.config.settings import settings
from app.usecases.lead_pipeline import LeadPipeline


def run_pipeline(
    usernames: Iterable[str],
    company_slugs: Iterable[str],
    cookies: dict[str, str],
    *,
    send_invites: bool = False,
    invite_message: str | None = None,
) -> None:
    pipeline = LeadPipeline(settings=settings)

    async def _runner() -> None:
        if usernames:
            await pipeline.run_user_profiles(usernames, cookies=cookies)
        if company_slugs:
            await pipeline.run_company_pages(company_slugs, cookies=cookies)
        if send_invites:
            await pipeline.send_connection_requests(
                vanity_names=usernames,
                cookies=cookies,
                message=invite_message,
            )

    asyncio.run(_runner())
