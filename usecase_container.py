from dependency_injector.containers import DeclarativeContainer
from dependency_injector.providers import Factory

from .connect_linkedin_user_profile import ConnectLinkedInUserProfile
from .scrape_google import ScrapeGoogle
from .scrape_linkedin_company_page import ScrapeLinkedInCompanyPage
from .scrape_linkedin_user_profile import ScrapeLinkedInUserProfile
from .scrape_resource import ScrapeResource


class UsecaseContainer(DeclarativeContainer):
    """Container for use case dependencies."""

    scrape_resource: Factory[ScrapeResource] = Factory(
        ScrapeResource,
    )

    scrape_linkedin_user_profile: Factory[ScrapeLinkedInUserProfile] = Factory(
        ScrapeLinkedInUserProfile,
        scrape_resource=scrape_resource,
    )

    scrape_linkedin_company_page: Factory[ScrapeLinkedInCompanyPage] = Factory(
        ScrapeLinkedInCompanyPage,
        scrape_resource=scrape_resource,
    )

    scrape_google: Factory[ScrapeGoogle] = Factory(
        ScrapeGoogle,
        scrape_resource=scrape_resource,
    )

    connect_linkedin_user_profile: Factory[ConnectLinkedInUserProfile] = Factory(
        ConnectLinkedInUserProfile,
        scrape_resource=scrape_resource,
    )
