import asyncio
import os
from dotenv import load_dotenv
from web_agent import WebAgent

load_dotenv()

async def main():
    if not os.environ.get("GEMINI_API_KEY"):
        print("Please set your GEMINI_API_KEY environment variable.")
        print("Example: export GEMINI_API_KEY='your_key'")
        return

    # Headless = False so you can watch the agent operate!
    agent = WebAgent(headless=False)
    
    try:
        await agent.start()
        
        task = "Go to news.ycombinator.com, search for 'python', and then print done when the results page loads."
        await agent.run(task, max_steps=10)
        
    finally:
        await agent.stop()

if __name__ == "__main__":
    asyncio.run(main())
