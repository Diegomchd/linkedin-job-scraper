import asyncio
import random
import logging
from typing import List
from urllib.parse import urlencode
from playwright.async_api import async_playwright, Browser, BrowserContext

from config.settings import (
    LINKEDIN_BASE_URL,
    HEADLESS,
    MAX_RETRIES,
    BASE_DELAY,
    MAX_DELAY,
    PROXY_SERVER,
    get_headers,
)
from src.parser import JobParser, JobModel

logger = logging.getLogger(__name__)

class LinkedInScraper:
    """Asynchronous Scraper for public LinkedIn Job search endpoints."""

    def __init__(self, keyword: str, location: str, limit: int = 25):
        self.keyword = keyword
        self.location = location
        self.limit = limit
        self.collected_jobs: List[JobModel] = []

    async def _get_random_delay(self):
        """Applies jitter delay between requests to mimic human interaction."""
        delay = random.uniform(BASE_DELAY, MAX_DELAY)
        await asyncio.sleep(delay)

    def _build_url(self, start: int) -> str:
        """Constructs target URL targeting theGuest Job Search API."""
        params = {
            "keywords": self.keyword,
            "location": self.location,
            "start": start,
            "pageNum": 0
        }
        return f"{LINKEDIN_BASE_URL}?{urlencode(params)}"

    async def _fetch_page(self, context: BrowserContext, url: str) -> str:
        """Fetches page content with retry logic and exponential backoff."""
        page = await context.new_page()
        
        # Override headers
        await page.set_extra_http_headers(get_headers())

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                logger.info(f"Fetching URL: {url} (Attempt {attempt}/{MAX_RETRIES})")
                response = await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                
                if response and response.status == 200:
                    content = await page.content()
                    await page.close()
                    return content
                
                logger.warning(f"Unexpected status code {response.status if response else 'None'} for {url}")
            
            except Exception as e:
                logger.error(f"Error fetching page {url}: {str(e)}")

            # Exponential backoff: base_delay * 2^(attempt - 1)
            backoff = BASE_DELAY * (2 ** (attempt - 1))
            await asyncio.sleep(backoff)

        await page.close()
        return ""

    async def run(self) -> List[JobModel]:
        """Main async loop executing paginated extraction."""
        async with async_playwright() as p:
            launch_options = {"headless": HEADLESS}
            if PROXY_SERVER:
                launch_options["proxy"] = {"server": PROXY_SERVER}

            browser: Browser = await p.chromium.launch(**launch_options)
            context: BrowserContext = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent=get_headers()["User-Agent"]
            )

            start = 0
            while len(self.collected_jobs) < self.limit:
                url = self._build_url(start)
                html_content = await self._fetch_page(context, url)

                if not html_content:
                    logger.warning("No HTML returned or max retries reached. Stopping extraction.")
                    break

                jobs = JobParser.parse_job_cards(html_content)
                if not jobs:
                    logger.info("No more job listings found on page. Ending search.")
                    break

                for job in jobs:
                    if len(self.collected_jobs) < self.limit:
                        self.collected_jobs.append(job)

                logger.info(f"Extracted total {len(self.collected_jobs)} / {self.limit} jobs.")
                
                start += 25
                await self._get_random_delay()

            await context.close()
            await browser.close()

        return self.collected_jobs