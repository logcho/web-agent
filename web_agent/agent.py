import os
import asyncio
from pydantic import BaseModel, Field
from typing import Optional
from google import genai
from google.genai import types

from web_agent.observer import Observer
from web_agent.action_engine import ActionEngine
from web_agent.prompts import AGENT_SYSTEM_PROMPT

class AgentAction(BaseModel):
    action_name: str = Field(description="The action to perform: goto, click, type, press, go_back, done")
    element_id: Optional[int] = Field(default=None, description="The ID of the element to interact with")
    url: Optional[str] = Field(default=None, description="The URL to navigate to (for goto)")
    text: Optional[str] = Field(default=None, description="The text to type (for type)")
    key: Optional[str] = Field(default=None, description="The key to press (for press, e.g., 'Enter')")
    thought: str = Field(description="Your step-by-step reasoning for choosing this action")

class WebAgent:
    def __init__(self, headless: bool = True, model_name: str = "gemini-3.5-flash"):
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is missing.")
            
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name
        self.observer = Observer(headless=headless)
        self.action_engine = None

    async def start(self):
        await self.observer.start()
        self.action_engine = ActionEngine(self.observer.page)

    async def stop(self):
        await self.observer.stop()

    async def run(self, task: str, max_steps: int = 15):
        print(f"Starting task: {task}")
        
        # We need a starting point if we aren't anywhere
        current_url = self.observer.page.url if self.observer.page else "about:blank"
        if current_url == "about:blank":
            await self.action_engine.execute_action("goto", url="https://google.com")

        history = []

        for step in range(max_steps):
            print(f"\\n--- Step {step + 1} ---")
            
            # 1. Observe
            page_state = await self.observer.observe()
            current_url = self.observer.page.url
            
            history_str = "\\n".join([f"Step {i+1}: {h}" for i, h in enumerate(history)])
            prompt = f"Task: {task}\\nCurrent URL: {current_url}\\n\\nAction History:\\n{history_str}\\n\\nPage State:\\n{page_state}\\n\\nWhat is the next action? Do not repeat the same action if it was already completed successfully."
            
            # 2. Think (Call LLM)
            print("Thinking...")
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=AGENT_SYSTEM_PROMPT,
                    response_mime_type="application/json",
                    response_schema=AgentAction,
                    temperature=0.0
                ),
            )
            
            action: AgentAction = response.parsed
            
            print(f"Thought: {action.thought}")
            print(f"Action: {action.action_name} | ID: {action.element_id} | URL: {action.url} | Text: {action.text}")
            
            if action.action_name == "done":
                print("Task complete!")
                break
                
            # 3. Act
            kwargs = {
                "element_id": action.element_id,
                "url": action.url,
                "text": action.text,
                "key": action.key
            }
            result = await self.action_engine.execute_action(action.action_name, **kwargs)
            print(f"Result: {result}")
            
            # Record in history
            history.append(f"Action: {action.action_name}, ID: {action.element_id}, Text: {action.text}, Key: {action.key} -> Result: {result}")
            
            # Give page time to settle
            await asyncio.sleep(1)
            
        else:
            print(f"Task stopped after reaching max steps ({max_steps}).")
