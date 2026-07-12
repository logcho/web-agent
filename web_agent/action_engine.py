from playwright.async_api import Page
import asyncio

class ActionEngine:
    """
    Executes high-level agent actions on the Playwright page.
    It relies on elements having the `data-agent-id` attribute injected by DOMParser.
    """
    def __init__(self, page: Page):
        self.page = page

    async def execute_action(self, action_name: str, **kwargs) -> str:
        """
        Executes an action by name and keyword arguments.
        Returns a status message.
        """
        try:
            if action_name == "goto":
                url = kwargs.get("url")
                if not url:
                    return "Error: Missing 'url' parameter."
                await self.page.goto(url, wait_until="networkidle")
                return f"Navigated to {url}"

            elif action_name == "click":
                element_id = kwargs.get("element_id")
                if element_id is None:
                    return "Error: Missing 'element_id'."
                locator = self.page.locator(f'[data-agent-id="{element_id}"]')
                
                # Check if it exists
                if await locator.count() == 0:
                    return f"Error: Element with ID {element_id} not found."
                
                # We target the first one just in case
                await locator.first.click()
                await self.page.wait_for_load_state("networkidle", timeout=3000)
                return f"Clicked element {element_id}"

            elif action_name == "type":
                element_id = kwargs.get("element_id")
                text = kwargs.get("text")
                if element_id is None or text is None:
                    return "Error: Missing 'element_id' or 'text'."
                
                locator = self.page.locator(f'[data-agent-id="{element_id}"]')
                if await locator.count() == 0:
                    return f"Error: Element with ID {element_id} not found."
                
                await locator.first.fill(text)
                return f"Typed '{text}' into element {element_id}"

            elif action_name == "press":
                element_id = kwargs.get("element_id")
                key = kwargs.get("key")
                if element_id is None or key is None:
                    return "Error: Missing 'element_id' or 'key'."
                
                locator = self.page.locator(f'[data-agent-id="{element_id}"]')
                if await locator.count() == 0:
                    return f"Error: Element with ID {element_id} not found."
                
                await locator.first.press(key)
                await self.page.wait_for_load_state("networkidle", timeout=3000)
                return f"Pressed '{key}' on element {element_id}"
            
            elif action_name == "go_back":
                await self.page.go_back(wait_until="networkidle")
                return "Navigated back."
                
            elif action_name == "done":
                return "Task marked as done by agent."

            else:
                return f"Error: Unknown action '{action_name}'"

        except Exception as e:
            return f"Error executing {action_name}: {str(e)}"
