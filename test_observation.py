import asyncio
from web_agent import Observer

async def main():
    print("Starting Web Agent Observer...")
    # Headless = False just so you can see it if running locally, but True is faster.
    observer = Observer(headless=True)
    
    await observer.start()
    
    # Example URL: Hacker News is simple but has lots of links/interactions
    url = "https://news.ycombinator.com/"
    print(f"Navigating to {url}...")
    await observer.goto(url)
    
    print("Observing page state...")
    state = await observer.observe()
    
    print("\\n--- Extracted Page State ---\\n")
    print(state)
    print("\\n----------------------------")
    
    await observer.stop()
    print("Done.")

if __name__ == "__main__":
    asyncio.run(main())
