import asyncio
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
from typing import Optional, Tuple

class BrowserManager:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None

    async def start(self) -> Tuple[BrowserContext, Page]:
        """Starts the browser and returns a new context and page."""
        self._playwright = await async_playwright().start()
        
        # Launch chromium. In real scenarios, you might want to add stealth args here.
        self._browser = await self._playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-infobars',
                '--no-sandbox',
            ]
        )
        
        self._context = await self._browser.new_context(
            viewport={'width': 1280, 'height': 800},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        page = await self._context.new_page()
        return self._context, page

    async def close(self):
        """Closes the browser resources."""
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
