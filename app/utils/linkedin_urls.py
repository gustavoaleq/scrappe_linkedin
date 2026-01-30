from urllib.parse import urlparse


def parse_linkedin_profile_url(url: str) -> str | None:
    """Extract username from a LinkedIn profile URL."""
    try:
        path = urlparse(url).path.strip("/")
        if not path.startswith("in/"):
            return None
        parts = path.split("/")
        return parts[1] if len(parts) > 1 else None
    except Exception:
        return None


def parse_linkedin_company_url(url: str) -> str | None:
    """Extract company slug from a LinkedIn company URL."""
    try:
        path = urlparse(url).path.strip("/")
        if not path.startswith("company/"):
            return None
        parts = path.split("/")
        return parts[1] if len(parts) > 1 else None
    except Exception:
        return None


def parse_urls(urls: list[str]) -> tuple[list[str], list[str]]:
    """Return (usernames, company_slugs) from a list of LinkedIn URLs."""
    usernames: list[str] = []
    companies: list[str] = []
    for url in urls:
        url = url.strip()
        if not url:
            continue
        username = parse_linkedin_profile_url(url)
        if username:
            usernames.append(username)
            continue
        company = parse_linkedin_company_url(url)
        if company:
            companies.append(company)
    return usernames, companies
