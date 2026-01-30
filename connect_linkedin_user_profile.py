import logging

from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError

from .scrape_resource import ScrapeResource

logger = logging.getLogger(__name__)

LINKEDIN_CONNECT_URL = "https://www.linkedin.com/preload/custom-invite/?vanityName={vanity_name}"

SEND_BUTTON_SELECTOR = "button.artdeco-button--primary"
PAGE_LOAD_WAIT_MS = 2000
POST_CLICK_WAIT_MS = 1000


class ConnectLinkedInUserProfile:
    """Sends LinkedIn connection request to a user profile."""

    def __init__(self, scrape_resource: ScrapeResource):
        self.scrape_resource = scrape_resource

    async def execute(
        self,
        *,
        vanity_name: str,
        message: str | None = None,
        user_agent: str | None = None,
        headers: dict[str, str] | None = None,
        cookies: dict[str, str] | None = None,
    ) -> dict:
        """
        Send LinkedIn connection request to a user profile.

        Args:
            vanity_name: LinkedIn vanity name (e.g., "gabriel-molin-0252661b6" from /in/gabriel-molin-0252661b6/)
            user_agent: Custom User-Agent string
            headers: Custom HTTP headers
            cookies: Authentication cookies (required)

        Returns:
            Dictionary with result:
            {
                "success": bool,
                "message": str
            }

        Raises:
            Exception: If authentication fails or button not found
        """
        url = self._build_connect_url(vanity_name)
        
        try:
            async def _nav(page: Page) -> None:
                await self._click_send_button(page, message)

            await self.scrape_resource.execute(
                url=url,
                user_agent=user_agent,
                headers=headers,
                cookies=cookies,
                navigation_fn=_nav,
            )
            return {
                "success": True,
                "message": f"Connection request sent to {vanity_name}",
            }
        except Exception as e:
            logger.error(f"Failed to send connection request: {e}")
            return {
                "success": False,
                "message": f"Failed to send connection request: {str(e)}",
            }

    async def _click_send_button(self, page: Page, message: str | None) -> None:
        """Click the send button, optionally with a note."""
        # Wait for page to load
        await page.wait_for_timeout(PAGE_LOAD_WAIT_MS)

        if message:
            await self._add_note_if_available(page, message)

        # Find all primary buttons
        buttons = await page.query_selector_all(SEND_BUTTON_SELECTOR)
        
        if len(buttons) == 0:
            raise Exception("No primary button found. Connection dialog may not have loaded.")
        
        if len(buttons) > 1:
            button = await self._pick_send_button(buttons)
            if button is None:
                raise Exception(
                    f"Found {len(buttons)} primary buttons. Expected exactly one send button."
                )
        else:
            button = buttons[0]

        # Click the button
        try:
            await button.click()
            await page.wait_for_timeout(POST_CLICK_WAIT_MS)
            logger.info("Connection request sent successfully")
        except PlaywrightTimeoutError:
            raise Exception("Timeout while clicking send button")
        except Exception as e:
            raise Exception(f"Failed to click send button: {str(e)}")

    async def _add_note_if_available(self, page: Page, message: str) -> None:
        add_note_selectors = [
            "button:has-text('Add a note')",
            "button:has-text('Adicionar nota')",
            "button:has-text('Adicionar uma nota')",
        ]
        for selector in add_note_selectors:
            button = await page.query_selector(selector)
            if button:
                await button.click()
                break

        textarea = await page.query_selector("textarea[name='message']")
        if not textarea:
            textarea = await page.query_selector("textarea")
        if not textarea:
            raise Exception("Message box not found after clicking 'Add a note'.")

        await textarea.fill(message)

    async def _pick_send_button(self, buttons) -> object | None:
        for button in buttons:
            try:
                text = (await button.inner_text()).strip().lower()
                if "send" in text or "enviar" in text:
                    return button
            except Exception:
                continue
        return None

    def _build_connect_url(self, vanity_name: str) -> str:
        """Build LinkedIn connection invite URL from vanity name."""
        return LINKEDIN_CONNECT_URL.format(vanity_name=vanity_name)
