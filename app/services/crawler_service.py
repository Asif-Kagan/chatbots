from typing import Dict, Any, Optional
import json

from app.core.config import settings


class CrawlerService:
    def __init__(self):
        self.firecrawl_api_key = settings.FIRECRAWL_API_KEY

    async def crawl_website(self, url: str) -> Dict[str, Any]:
        if self.firecrawl_api_key:
            return await self._crawl_with_firecrawl(url)
        else:
            return await self._crawl_with_playwright(url)

    async def _crawl_with_firecrawl(self, url: str) -> Dict[str, Any]:
        try:
            from firecrawl import FirecrawlApp
            app = FirecrawlApp(api_key=self.firecrawl_api_key)
            result = app.scrape_url(url)
            return {
                "success": True,
                "content": result.get("markdown", ""),
                "metadata": result.get("metadata", {}),
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "content": "",
                "metadata": {},
            }

    async def _crawl_with_playwright(self, url: str) -> Dict[str, Any]:
        try:
            from playwright.async_api import async_playwright
            async with async_playwright() as p:
                browser = await p.chromium.launch()
                page = await browser.new_page()
                await page.goto(url)
                content = await page.content()
                text_content = await page.inner_text("body")
                metadata = {
                    "title": await page.title(),
                    "url": url,
                }
                await browser.close()
                return {
                    "success": True,
                    "content": text_content,
                    "metadata": metadata,
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "content": "",
                "metadata": {},
            }

    async def extract_business_info(self, crawled_data: Dict[str, Any]) -> Dict[str, Any]:
        content = crawled_data.get("content", "")
        metadata = crawled_data.get("metadata", {})
        
        return {
            "business_name": metadata.get("title", ""),
            "description": content[:500] if content else "",
            "website_url": metadata.get("url", ""),
            "raw_content": content,
        }

