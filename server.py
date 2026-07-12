import os
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn
import json
from dotenv import load_dotenv

load_dotenv()

from web_agent import WebAgent

app = FastAPI()

# Ensure static folder exists
os.makedirs("static", exist_ok=True)

# Mount the static directory
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def get_index():
    return FileResponse("static/index.html")

class TaskRequest(BaseModel):
    task: str

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    agent = None
    try:
        # Wait for the first message which should be the task
        data = await websocket.receive_text()
        request = json.loads(data)
        task = request.get("task")
        
        if not task:
            await websocket.send_json({"type": "error", "message": "No task provided."})
            return
            
        # We start the agent in headless mode for the GUI
        agent = WebAgent(headless=True)
        await agent.start()
        
        async def on_agent_event(event: dict):
            # Send events directly to websocket
            await websocket.send_json(event)
            
        await agent.run(task, max_steps=15, on_event=on_agent_event)
        
    except WebSocketDisconnect:
        print("Client disconnected.")
    except Exception as e:
        await websocket.send_json({"type": "error", "message": str(e)})
        print(f"Error: {e}")
    finally:
        if agent:
            await agent.stop()

if __name__ == "__main__":
    print("Starting Web Agent GUI server on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
