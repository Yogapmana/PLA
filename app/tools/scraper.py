"""
Web Scraper Module using Playwright.

Provides async-capable web scraping with headless browser for extracting
full content from learning resource pages.

Features:
- Full page content extraction
- JavaScript-rendered content support
- Automatic content cleaning
- Screenshot capability for verification
- Rate limiting and error handling
"""

import asyncio
import logging
import re
from typing import Optional, Dict, List, Any
from urllib.parse import urlparse, urljoin

logger = logging.getLogger(__name__)


class PlaywrightScraper:
    """
    Headless browser scraper for learning resources.

    Uses Playwright to extract full content from web pages,
    including JavaScript-rendered content that simple HTTP requests
    cannot access.
    """

    def __init__(
        self,
        headless: bool = True,
        timeout: int = 30000,
        viewport: Dict[str, int] = None,
        user_agent: str = None,
    ):
        """
        Initialize the Playwright scraper.

        Args:
            headless: Run browser in headless mode (no GUI)
            timeout: Page load timeout in milliseconds
            viewport: Browser viewport size
            user_agent: Custom user agent string
        """
        self.headless = headless
        self.timeout = timeout
        self.viewport = viewport or {"width": 1280, "height": 720}
        self.user_agent = user_agent or (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
        self._browser = None
        self._context = None
        self._initialized = False

    async def _ensure_browser(self):
        """Lazy initialize browser and context."""
        if self._initialized and self._browser:
            return

        try:
            from playwright.async_api import async_playwright

            playwright = await async_playwright().start()
            self._browser = await playwright.chromium.launch(
                headless=self.headless,
                args=[
                    "--disable-blink-features=Automation",
                    "--disable-dev-shm-usage",
                    "--no-sandbox",
                ],
            )
            self._context = await self._browser.new_context(
                viewport=self.viewport,
                user_agent=self.user_agent,
            )
            self._initialized = True
            logger.info("Playwright browser initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Playwright: {e}")
            raise

    async def _cleanup(self):
        """Clean up browser resources."""
        if self._browser:
            try:
                await self._browser.close()
            except Exception:
                pass
        self._browser = None
        self._context = None
        self._initialized = False
        logger.info("Playwright browser closed")

    async def scrape_page(
        self,
        url: str,
        extract_links: bool = True,
        extract_images: bool = False,
        wait_for_selector: Optional[str] = None,
        screenshot: bool = False,
    ) -> Dict[str, Any]:
        """
        Scrape a single page and extract content.

        Args:
            url: URL to scrape
            extract_links: Extract all links from the page
            extract_images: Extract image URLs
            wait_for_selector: CSS selector to wait for before extracting
            screenshot: Take a screenshot of the page

        Returns:
            Dict containing: url, title, content, links, images, screenshot_path, metadata
        """
        await self._ensure_browser()

        page = await self._context.new_page()

        try:
            # Navigate to page
            logger.info(f"Scraping: {url}")
            response = await page.goto(url, wait_until="networkidle", timeout=self.timeout)

            # Wait for specific selector if provided
            if wait_for_selector:
                await page.wait_for_selector(wait_for_selector, timeout=10000)

            # Extract basic info
            result = {
                "url": url,
                "status": response.status if response else None,
                "success": response.ok if response else False,
            }

            # Get title
            result["title"] = await page.title()

            # Get main content
            result["content"] = await self._extract_content(page)

            # Get metadata
            result["metadata"] = await self._extract_metadata(page)

            # Extract links if requested
            if extract_links:
                result["links"] = await self._extract_links(page, url)

            # Extract images if requested
            if extract_images:
                result["images"] = await self._extract_images(page)

            # Take screenshot if requested
            if screenshot:
                result["screenshot_path"] = await page.screenshot(
                    full_page=True,
                    type="png",
                )

            return result

        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return {
                "url": url,
                "success": False,
                "error": str(e),
                "content": "",
                "title": "",
                "links": [],
            }
        finally:
            await page.close()

    async def _extract_content(self, page) -> str:
        """Extract cleaned text content from the page."""
        try:
            # Try to get article content first
            selectors_to_try = [
                "article",
                "main",
                '[role="main"]',
                ".content",
                "#content",
                ".post-content",
                ".article-content",
                ".markdown-body",
                ".documentation",
                ".docs-content",
            ]

            for selector in selectors_to_try:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        text = await element.inner_text()
                        if text and len(text) > 200:
                            return self._clean_text(text)
                except Exception:
                    continue

            # Fall back to body content
            body = await page.query_selector("body")
            if body:
                text = await body.inner_text()
                return self._clean_text(text)

            return ""
        except Exception as e:
            logger.warning(f"Content extraction error: {e}")
            return ""

    async def _extract_metadata(self, page) -> Dict[str, str]:
        """Extract page metadata (description, keywords, etc.)."""
        metadata = {}

        # Meta tags
        for attr in ["description", "keywords", "author"]:
            try:
                tag = await page.query_selector(f'meta[name="{attr}"]')
                if tag:
                    content = await tag.get_attribute("content")
                    if content:
                        metadata[attr] = content
            except Exception:
                pass

        # Open Graph tags
        og_tags = ["og:title", "og:description", "og:image", "og:url"]
        for tag in og_tags:
            try:
                element = await page.query_selector(f'meta[property="{tag}"]')
                if element:
                    content = await element.get_attribute("content")
                    if content:
                        metadata[tag] = content
            except Exception:
                pass

        return metadata

    async def _extract_links(self, page, base_url: str) -> List[Dict[str, str]]:
        """Extract all links from the page."""
        links = []

        try:
            anchor_tags = await page.query_selector_all("a")
            base_domain = urlparse(base_url).netloc

            for tag in anchor_tags:
                try:
                    href = await tag.get_attribute("href")
                    text = await tag.inner_text()

                    if href:
                        # Skip empty links, javascript, and anchors
                        if href.startswith(("javascript:", "#", "mailto:")):
                            continue

                        full_url = urljoin(base_url, href)
                        parsed = urlparse(full_url)

                        links.append({
                            "url": full_url,
                            "text": self._clean_text(text or "")[:100],
                            "domain": parsed.netloc,
                            "is_internal": parsed.netloc == base_domain or not parsed.netloc,
                        })
                except Exception:
                    continue

        except Exception as e:
            logger.warning(f"Link extraction error: {e}")

        return links[:50]  # Limit to 50 links

    async def _extract_images(self, page) -> List[Dict[str, str]]:
        """Extract image URLs from the page."""
        images = []

        try:
            img_tags = await page.query_selector_all("img")

            for tag in img_tags:
                try:
                    src = await tag.get_attribute("src")
                    alt = await tag.get_attribute("alt")

                    if src:
                        images.append({
                            "url": src,
                            "alt": alt or "",
                        })
                except Exception:
                    continue

        except Exception as e:
            logger.warning(f"Image extraction error: {e}")

        return images[:30]  # Limit to 30 images

    def _clean_text(self, text: str) -> str:
        """Clean extracted text by removing extra whitespace and formatting."""
        if not text:
            return ""

        # Remove excessive whitespace
        text = re.sub(r"\s+", " ", text)

        # Remove special characters but keep basic punctuation
        text = re.sub(r"[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]", "", text)

        return text.strip()

    async def scrape_multiple(
        self,
        urls: List[str],
        max_concurrent: int = 3,
        delay_between_batches: float = 1.0,
    ) -> List[Dict[str, Any]]:
        """
        Scrape multiple URLs with concurrency control.

        Args:
            urls: List of URLs to scrape
            max_concurrent: Maximum concurrent scrapes
            delay_between_batches: Delay between batches in seconds

        Returns:
            List of scraped results
        """
        results = []

        for i in range(0, len(urls), max_concurrent):
            batch = urls[i:i + max_concurrent]

            # Process batch concurrently
            batch_results = await asyncio.gather(
                *[self.scrape_page(url) for url in batch],
                return_exceptions=True,
            )

            for result in batch_results:
                if isinstance(result, Exception):
                    results.append({
                        "success": False,
                        "error": str(result),
                        "content": "",
                    })
                else:
                    results.append(result)

            # Delay between batches to avoid rate limiting
            if i + max_concurrent < len(urls):
                await asyncio.sleep(delay_between_batches)

        return results

    async def get_page_summary(self, url: str) -> Dict[str, Any]:
        """
        Get a quick summary of a page without full content extraction.

        Useful for quick URL analysis and metadata gathering.
        """
        await self._ensure_browser()

        page = await self._context.new_page()

        try:
            response = await page.goto(url, wait_until="domcontentloaded", timeout=15000)

            return {
                "url": url,
                "status": response.status if response else None,
                "title": await page.title(),
                "description": await page.query_selector('meta[name="description"]').get_attribute("content") if await page.query_selector('meta[name="description"]') else None,
                "has_content": await page.query_selector("article, main, .content") is not None,
            }
        except Exception as e:
            return {
                "url": url,
                "success": False,
                "error": str(e),
            }
        finally:
            await page.close()


# Module-level singleton for lazy initialization
_scraper: Optional[PlaywrightScraper] = None


def get_scraper() -> PlaywrightScraper:
    """Get or create the singleton scraper instance."""
    global _scraper
    if _scraper is None:
        _scraper = PlaywrightScraper(headless=True, timeout=30000)
    return _scraper


async def scrape_url_async(url: str, **kwargs) -> Dict[str, Any]:
    """
    Async helper to scrape a URL.

    Usage:
        result = await scrape_url_async("https://example.com")
    """
    scraper = get_scraper()
    return await scraper.scrape_page(url, **kwargs)


def scrape_url_sync(url: str, **kwargs) -> Dict[str, Any]:
    """
    Sync wrapper for async scraping.

    Usage:
        result = scrape_url_sync("https://example.com")
    """
    try:
        # Use nest_asyncio to allow nested event loops
        try:
            import nest_asyncio
            nest_asyncio.apply()
        except ImportError:
            pass

        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If we're already in an async loop, use a thread to run
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                def run_in_executor():
                    return loop.run_until_complete(scrape_url_async(url, **kwargs))
                future = executor.submit(run_in_executor)
                return future.result(timeout=60)
        else:
            return loop.run_until_complete(scrape_url_async(url, **kwargs))
    except Exception as e:
        logger.error(f"Sync scrape error: {e}")
        return {"url": url, "success": False, "error": str(e), "content": ""}


# Alias for convenience
scrape_page = scrape_url_sync