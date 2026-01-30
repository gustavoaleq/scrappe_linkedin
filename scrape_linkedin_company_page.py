from playwright.async_api import Page
from bs4 import BeautifulSoup

from .scrape_resource import ScrapeResource

LINKEDIN_COMPANY_URL = "https://www.linkedin.com/company/{slug}/about/"

MORE_BUTTON_SELECTORS = [
    "button[data-testid='expandable-text-button']",
    "button:has-text('more')",
    "button:has-text('More')",
]
MAX_EXPANSION_ROUNDS = 10
POST_CLICK_WAIT_MS = 300
POST_ROUND_WAIT_MS = 1000


class ScrapeLinkedInCompanyPage:
    """Scrapes LinkedIn company pages with expanded content."""

    def __init__(self, scrape_resource: ScrapeResource):
        self.scrape_resource = scrape_resource

    async def execute(
        self,
        *,
        company_slug: str,
        user_agent: str | None = None,
        headers: dict[str, str] | None = None,
        cookies: dict[str, str] | None = None,
    ) -> dict:
        """
        Scrape LinkedIn company page and parse sections into structured JSON.

        Args:
            company_slug: LinkedIn company slug (e.g., "google" for linkedin.com/company/google)
            user_agent: Custom User-Agent string
            headers: Custom HTTP headers
            cookies: Authentication cookies

        Returns:
            Dictionary with company information:
            {
                "logo_url": str | None,
                "sections": [
                    {
                        "title": str,
                        "content": str
                    }
                ]
            }
        """
        url = self._build_company_url(company_slug)
        html = await self.scrape_resource.execute(
            url=url,
            user_agent=user_agent,
            headers=headers,
            cookies=cookies,
            navigation_fn=self._expand_more_buttons,
        )
        return self._parse_company_data(html)

    async def _expand_more_buttons(self, page: Page) -> None:
        for _ in range(MAX_EXPANSION_ROUNDS):
            clicked = await self._click_visible_more_buttons(page)
            if clicked == 0:
                break
            await page.wait_for_timeout(POST_ROUND_WAIT_MS)

    async def _click_visible_more_buttons(self, page: Page) -> int:
        total_clicked = 0
        for selector in MORE_BUTTON_SELECTORS:
            clicked = await self._click_buttons_with_selector(page, selector)
            if clicked > 0:
                total_clicked += clicked
                break
        return total_clicked

    async def _click_buttons_with_selector(self, page: Page, selector: str) -> int:
        try:
            buttons = await page.query_selector_all(selector)
            clicked = 0
            for button in buttons:
                if await self._click_if_visible(button):
                    clicked += 1
                    await page.wait_for_timeout(POST_CLICK_WAIT_MS)
            return clicked
        except Exception:
            return 0

    async def _click_if_visible(self, button) -> bool:
        try:
            if await button.is_visible():
                await button.click()
                return True
        except Exception:
            pass
        return False

    def _build_company_url(self, slug: str) -> str:
        """Build LinkedIn company about page URL from slug."""
        return LINKEDIN_COMPANY_URL.format(slug=slug)

    def _parse_company_data(self, html: str) -> dict:
        """Parse HTML into structured company data."""
        soup = BeautifulSoup(html, "html.parser")

        # Get all sections
        all_sections = soup.find_all("section")
        
        # Skip first section (notifications)
        if len(all_sections) < 2:
            return {
                "logo_url": None,
                "sections": [],
            }

        # Second section (index 1) contains company header with logo
        company_section = all_sections[1]
        logo_url = self._extract_logo_from_section(company_section)

        # Extract all sections from index 1 onwards (including the one with logo)
        sections = []
        for section in all_sections[1:]:
            section_data = self._extract_section_data(section)
            if section_data:
                sections.append(section_data)

        return {"logo_url": logo_url, "sections": sections}

    def _extract_logo_from_section(self, section) -> str | None:
        """Extract company logo URL from company section."""
        try:
            # Look for images in the section
            for img in section.find_all("img"):
                src = img.get("src", "")
                alt = img.get("alt", "")
                
                # LinkedIn company logos are from media.licdn.com with specific patterns
                if src and "media.licdn.com" in src:
                    # Check if it's likely a company logo
                    if "company-logo" in src or "logo" in alt.lower():
                        return src
            
            return None
        except Exception:
            return None

    def _extract_section_data(self, section) -> dict | None:
        """Extract title and content from a section element."""
        try:
            # Try to find section title - search in order: h1, h2, h3
            title = ""
            for heading_tag in ["h1", "h2", "h3"]:
                heading = section.find(heading_tag)
                if heading:
                    title = heading.get_text(strip=True)
                    break

            # Get all text content from section
            content = section.get_text(separator="\n", strip=True)

            # Only return if we have meaningful content
            if content and len(content) > 10:
                return {"title": title or "Untitled Section", "content": content}

            return None
        except Exception:
            return None

