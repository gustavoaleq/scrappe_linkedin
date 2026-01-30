import logging
from collections.abc import Awaitable, Callable
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup
from playwright.async_api import Browser, BrowserContext, Page, Response, async_playwright

logger = logging.getLogger(__name__)

NavigationFn = Callable[[Page], Awaitable[None]]

DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


class ScrapeResource:
    """Scrapes web resources and returns HTML with absolute URLs."""

    async def execute(
        self,
        *,
        url: str,
        user_agent: str | None = None,
        headers: dict[str, str] | None = None,
        cookies: dict[str, str] | None = None,
        navigation_fn: NavigationFn | None = None,
        page_load_timeout_ms: int = 60000,
        post_load_wait_ms: int = 2000,
    ) -> str:
        """
        Scrape a URL and return HTML with absolute URLs.

        Args:
            url: Target URL to scrape
            user_agent: Custom User-Agent (defaults to Chrome)
            headers: Custom HTTP headers
            cookies: Authentication cookies as name-value pairs
            navigation_fn: Custom async function for page interactions
            page_load_timeout_ms: Page load timeout in milliseconds (default: 60000)
            post_load_wait_ms: Wait time after page load for dynamic content in milliseconds (default: 2000)

        Returns:
            HTML content with all links converted to absolute URLs

        Raises:
            Exception: If page fails to load
        """
        logger.info(f"Scraping {url}")

        async with async_playwright() as playwright:
            browser = await self._launch_browser(playwright)
            context = await self._create_context(browser, url, user_agent, headers, cookies)
            page = await self._create_page(context)

            try:
                await self._load_page(page, url, page_load_timeout_ms)
                await page.wait_for_timeout(post_load_wait_ms)

                if navigation_fn:
                    await navigation_fn(page)

                html = await page.content()
                return self._make_links_absolute(html, url)
            finally:
                await browser.close()

    async def _launch_browser(self, playwright) -> Browser:
        return await playwright.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox",
                "--disable-web-security",
                "--disable-features=IsolateOrigins,site-per-process",
            ],
        )

    async def _create_context(
        self,
        browser: Browser,
        url: str,
        user_agent: str | None,
        headers: dict[str, str] | None,
        cookies: dict[str, str] | None,
    ) -> BrowserContext:
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent=user_agent or DEFAULT_USER_AGENT,
            locale="pt-BR",
            timezone_id="America/Sao_Paulo",
            extra_http_headers=self._build_headers(headers),
        )

        if cookies:
            await self._add_cookies(context, url, cookies)

        return context

    async def _create_page(self, context: BrowserContext) -> Page:
        page = await context.new_page()
        await self._inject_anti_detection_script(page)
        return page

    async def _inject_anti_detection_script(self, page: Page) -> None:
        await page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
            Object.defineProperty(navigator, 'languages', { get: () => ['pt-BR', 'pt', 'en-US', 'en'] });
            window.chrome = { runtime: {} };
        """)

    async def _load_page(self, page: Page, url: str, timeout_ms: int) -> None:
        response: Response | None = await page.goto(url, wait_until="load", timeout=timeout_ms)

        if not response or not response.ok:
            status = response.status if response else "No response"
            raise Exception(f"Failed to load page: {status}")

    async def _add_cookies(self, context: BrowserContext, url: str, cookies: dict[str, str]) -> None:
        domain = self._extract_domain(url)
        cookie_list = [
            {
                "name": name,
                "value": value,
                "domain": f".{domain}",
                "path": "/",
                "httpOnly": True,
                "secure": True,
                "sameSite": "None",
            }
            for name, value in cookies.items()
        ]
        await context.add_cookies(cookie_list)  # type: ignore[arg-type]

    def _extract_domain(self, url: str) -> str:
        domain = urlparse(url).netloc
        return domain.removeprefix("www.")

    def _build_headers(self, custom_headers: dict[str, str] | None) -> dict[str, str]:
        headers = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
            "Accept-Encoding": "gzip, deflate, br",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
        if custom_headers:
            headers.update(custom_headers)
        return headers

    def _make_links_absolute(self, html: str, base_url: str) -> str:
        soup = BeautifulSoup(html, "html.parser")

        for element in soup.find_all("a", href=True):
            href = element.get("href")
            if isinstance(href, str):
                element["href"] = urljoin(base_url, href)

        for element in soup.find_all(["img", "script"], src=True):
            src = element.get("src")
            if isinstance(src, str):
                element["src"] = urljoin(base_url, src)

        return str(soup)
