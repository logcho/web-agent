from web_agent.browser import BrowserManager
from web_agent.dom_parser import DOMParser
from typing import Optional

class Observer:
    """
    The Observer is the "eyes" of the web agent. 
    It captures the current state of a webpage as text, focusing on interactable elements.
    """
    def __init__(self, headless: bool = True):
        self.browser_manager = BrowserManager(headless=headless)
        self.page = None
        self.context = None

    async def start(self):
        self.context, self.page = await self.browser_manager.start()

    async def stop(self):
        await self.browser_manager.close()

    async def goto(self, url: str):
        """Navigates to a URL and waits for the network to be idle."""
        if not self.page:
            raise RuntimeError("Observer must be started before calling goto.")
        await self.page.goto(url, wait_until='networkidle')

    async def observe(self) -> str:
        """
        Extracts the semantic/interactive tree from the page.
        Returns a simplified Markdown-like string.
        """
        if not self.page:
            raise RuntimeError("Observer must be started before calling observe.")
        
        # We can also wait for a bit just in case JS is still rendering
        await self.page.wait_for_timeout(500)
        
        markdown_state = await DOMParser.parse(self.page)
        return markdown_state
