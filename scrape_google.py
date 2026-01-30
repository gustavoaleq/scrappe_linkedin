from urllib.parse import quote_plus

from bs4 import BeautifulSoup

from .scrape_resource import ScrapeResource

GOOGLE_SEARCH_URL = "https://www.google.com/search?q={query}"


class ScrapeGoogle:
    """Scrapes Google search results and parses to JSON."""

    def __init__(self, scrape_resource: ScrapeResource):
        self.scrape_resource = scrape_resource

    async def execute(self, *, search_query: str) -> dict:
        """
        Search Google and return structured results.

        Args:
            search_query: Search query string

        Returns:
            Dictionary with search results:
            {
                "query": str,
                "results": [
                    {
                        "title": str,
                        "url": str,
                        "snippet": str,
                        "position": int
                    }
                ]
            }
        """
        url = self._build_search_url(search_query)
        html = await self.scrape_resource.execute(url=url)
        return self._parse_results(html, search_query)

    def _build_search_url(self, query: str) -> str:
        encoded_query = quote_plus(query)
        return GOOGLE_SEARCH_URL.format(query=encoded_query)

    def _parse_results(self, html: str, query: str) -> dict:
        soup = BeautifulSoup(html, "html.parser")
        results = []
        position = 1

        for link in soup.find_all("a"):
            result = self._extract_result(link, position)
            if result:
                results.append(result)
                position += 1

        return {"query": query, "results": results}

    def _extract_result(self, link, position: int) -> dict | None:
        try:
            h3 = link.find("h3")
            if not h3:
                return None

            href = link.get("href", "")
            if not href or not href.startswith("http"):
                return None

            title = h3.get_text(strip=True)
            snippet = ""

            parent = link.find_parent()
            if parent:
                # Look for span containing em tags (highlighted search terms)
                # This is more resilient than looking for specific CSS classes
                for element in parent.find_all_next(["span", "div"]):
                    # Check if this element contains em tags
                    if element.find("em"):
                        text = element.get_text(strip=True)
                        # Make sure it's a reasonable snippet length
                        if len(text) > 20:
                            snippet = text
                            break

            return {
                "title": title,
                "url": href,
                "snippet": snippet,
                "position": position,
            }
        except Exception:
            return None
