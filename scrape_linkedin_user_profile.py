import logging

from playwright.async_api import Page
from bs4 import BeautifulSoup

from .scrape_resource import ScrapeResource

logger = logging.getLogger(__name__)

LINKEDIN_PROFILE_URL = "https://www.linkedin.com/in/{username}/"

MORE_BUTTON_SELECTOR = "button[data-testid='expandable-text-button']"
CONTENT_LOAD_WAIT_MS = 3500


class ScrapeLinkedInUserProfile:
    """Scrapes LinkedIn user profiles with expanded content."""

    def __init__(self, scrape_resource: ScrapeResource):
        self.scrape_resource = scrape_resource

    async def execute(
        self,
        *,
        username: str,
        user_agent: str | None = None,
        headers: dict[str, str] | None = None,
        cookies: dict[str, str] | None = None,
    ) -> dict:
        """
        Scrape LinkedIn user profile and parse into structured JSON.

        Args:
            username: LinkedIn username (e.g., "johndoe" for linkedin.com/in/johndoe)
            user_agent: Custom User-Agent string
            headers: Custom HTTP headers
            cookies: Authentication cookies (required for full content)

        Returns:
            Dictionary with user profile information:
            {
                "photo_url": str | None,
                "sections": [
                    {
                        "title": str,
                        "content": str
                    }
                ]
            }

        Raises:
            Exception: If no expandable buttons found (auth may have failed)
        """
        url = self._build_profile_url(username)
        html = await self.scrape_resource.execute(
            url=url,
            user_agent=user_agent,
            headers=headers,
            cookies=cookies,
            navigation_fn=self._expand_more_buttons,
        )
        return self._parse_profile_data(html)

    async def _expand_more_buttons(self, page: Page) -> None:
        buttons = await page.query_selector_all(MORE_BUTTON_SELECTOR)

        if not buttons:
            raise Exception(f"No expandable buttons found. Authentication may have failed.")

        clicked = 0
        for button in buttons:
            if await self._click_button(button):
                clicked += 1

        if clicked > 0:
            await page.wait_for_timeout(CONTENT_LOAD_WAIT_MS)

    async def _click_button(self, button) -> bool:
        try:
            span = await button.query_selector("span[style*='pointer-events: auto']")
            if span:
                await span.click()
            else:
                await button.evaluate("el => el.click()")
            return True
        except Exception:
            return False

    def _build_profile_url(self, username: str) -> str:
        """Build LinkedIn profile URL from username."""
        return LINKEDIN_PROFILE_URL.format(username=username)

    def _parse_profile_data(self, html: str) -> dict:
        """Parse HTML into structured profile data."""
        soup = BeautifulSoup(html, "html.parser")

        # Get all sections
        all_sections = soup.find_all("section")
        
        # Skip first section (notifications)
        if len(all_sections) < 2:
            return {
                "photo_url": None,
                "sections": [],
            }

        # Second section (index 1) contains profile header with photo
        profile_section = all_sections[1]
        photo_url = self._extract_photo_from_section(profile_section)

        # Extract all sections from index 1 onwards (including the one with photo)
        sections = []
        for section in all_sections[1:]:
            section_data = self._extract_section_data(section)
            if section_data:
                sections.append(section_data)

        return {
            "photo_url": photo_url,
            "sections": sections,
        }

    def _extract_photo_from_section(self, section) -> str | None:
        """Extract user profile photo URL from profile section."""
        try:
            # Look for images in the section
            for img in section.find_all("img"):
                src = img.get("src", "")
                alt = img.get("alt", "")
                
                # LinkedIn profile photos are from media.licdn.com with specific patterns
                if src and "media.licdn.com" in src:
                    # Check if it's likely a profile photo
                    if "profile-displayphoto" in src or "photo" in alt.lower() or "profile" in alt.lower():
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
