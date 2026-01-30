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
) -> dict:
    pipeline = LeadPipeline(settings=settings)
    usernames_list = list(usernames)
    companies_list = list(company_slugs)

    async def _runner() -> None:
        nonlocal result
        profiles_result = None
        companies_result = None
        invites_result = None

        if usernames_list:
            profiles_result = await pipeline.run_user_profiles(usernames_list, cookies=cookies)
        if companies_list:
            companies_result = await pipeline.run_company_pages(companies_list, cookies=cookies)
        if send_invites:
            invites_result = await pipeline.send_connection_requests(
                vanity_names=usernames_list,
                cookies=cookies,
                message=invite_message,
            )
        result = pipeline.summary(
            profiles=profiles_result,
            companies=companies_result,
            invites=invites_result,
            attempted_invites=len(usernames_list) if send_invites else 0,
        )

    result: dict = {}
    asyncio.run(_runner())
    return result
