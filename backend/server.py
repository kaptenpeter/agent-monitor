
import os
import json
import asyncio
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.agents import create_chat_client, create_project_manager, create_developer
from backend.tts import get_pm_audio, get_dev_audio
from backend.tts import generate_audio # Changed from get_pm_audio, get_dev_audio

app = FastAPI()

# Ensure dev directory exists (needed on fresh deploy)
os.makedirs("dev", exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()
conversation_running = False
conversation_task = None
audio_done_event = asyncio.Event()


async def watch_files():
    """Background task to watch dev/ directory for changes."""
    last_files = set()
    while True:
        try:
            if os.path.exists("dev"):
                current_files = set(os.listdir("dev"))
                if current_files != last_files:
                    last_files = current_files
                    # Broadcast file list
                    files_list = sorted(list(current_files))
                    await manager.broadcast(json.dumps({
                        "type": "file_list",
                        "files": files_list
                    }))
            await asyncio.sleep(1)
        except Exception as e:
            print(f"Error watching files: {e}")
            await asyncio.sleep(1)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    global conversation_running, conversation_task
    await manager.connect(websocket)
    
    # Start file watcher if not already running (simplified for this demo, 
    # ideally we'd have a startup event or specific manager)
    # For now, we'll just send the current list immediately upon connection
    if os.path.exists("dev"):
         files_list = sorted(os.listdir("dev"))
         await websocket.send_text(json.dumps({
             "type": "file_list",
             "files": files_list
         }))

    # We also need a way to run watch_files. 
    # Since we can't easily spawn a global background task from here without it being tied to the connection
    # or using app.on_event("startup"), let's try to run it concurrently with the websocket loop 
    # or just rely on the agents triggering updates?
    # actually, `watch_files` is better. Let's start it as a task if it's not running.
    # But for simplicity, let's just create a task that is cancelled when connection closes?
    # No, we want it global. 
    
    # Let's use FastAPI startup event for the global watcher, but since we are modifying this file partially,
    # let's just verify if we can add it or just run it alongside the conversation.
    
    # BETTER APPROACH for this tool usage:
    # We will start the watcher task when the first websocket connects, or just add it to the startup.
    # But I can't easily edit the top of file to add startup event without reading it all.
    # So I will add it to the `start` command logic OR just run it as a background task here.
    
    watcher_task = asyncio.create_task(watch_files())

    try:
        while True:
            data = await websocket.receive_text()
            if data == "start":
                if not conversation_running:
                    conversation_running = True
                    print("Starting conversation...")
                    conversation_task = asyncio.create_task(run_conversation())
            elif data == "audio_done":
                # Frontend finished playing audio, signal to continue
                audio_done_event.set()
            elif data == "stop":
                print("Stopping conversation...")
                if conversation_task:
                    conversation_task.cancel()
                    try:
                        await conversation_task
                    except asyncio.CancelledError:
                        pass
                conversation_running = False
                audio_done_event.set()  # Unblock any waiting
                # Do not clear files on stop
            elif data == "reset":
                print("Resetting project...")
                # Cancel current task
                if conversation_task:
                    conversation_task.cancel()
                    try:
                        await conversation_task
                    except asyncio.CancelledError:
                        pass
                conversation_running = False
                
                # Clear dev folder but keep project_plan.md
                dev_dir = "dev"
                if os.path.exists(dev_dir):
                    for file in os.listdir(dev_dir):
                        if file == "project_plan.md":
                            continue 
                        file_path = os.path.join(dev_dir, file)
                        try:
                            if os.path.isfile(file_path):
                                os.unlink(file_path)
                        except Exception as e:
                            print(f"Error checking file {file_path}: {e}")

                # Restart conversation
                conversation_running = True
                conversation_task = asyncio.create_task(run_conversation())
                # Reset should just clear, let user click start again

    except WebSocketDisconnect:
        manager.disconnect(websocket)
        watcher_task.cancel() # Cancel watcher for this connection
        print("Client disconnected")

async def get_pm_audio(text):
    return await generate_audio(text, "en-US-AriaNeural")

async def get_dev_audio(text):
    return await generate_audio(text, "en-US-GuyNeural")


async def run_conversation():
    global conversation_running
    try:
        client = create_chat_client()
        pm_agent = create_project_manager(client)
        dev_agent = create_developer(client)
        
        # Initial trigger for PM to start leading
        initial_trigger = "Please start leading the team. check the project plan and assign the first task."
        
        # Conversation loop
        last_sender = "System"
        last_message = initial_trigger
        
        # We'll run a fixed number of turns for this demo to avoid infinite loops
        for i in range(30):  # Enough turns for 4 tasks + validation
            # Check if conversation was stopped
            if not conversation_running:
                print("Conversation stopped via flag check.")
                break

            try:
                if last_sender == "System" or last_sender == "Developer":
                    # PM's turn
                    print("PM is thinking...")
                    response = await pm_agent.run(last_message)
                    text = response.text
                    print(f"PM: {text}")
                    
                    # Check if PM has marked the plan as complete
                    if "[[PLAN_COMPLETE]]" in text:
                        # Remove the marker from the displayed text
                        display_text = text.replace("[[PLAN_COMPLETE]]", "").strip()
                        if display_text:
                            await broadcast_message("Project Manager", display_text, await get_pm_audio(display_text))
                        await manager.broadcast(json.dumps({"type": "conversation_complete"}))
                        print("Project plan completed! Ending conversation.")
                        conversation_running = False
                        break
                    
                    if not conversation_running: break
                    await broadcast_message("Project Manager", text, await get_pm_audio(text))
                    last_sender = "Project Manager"
                    last_message = text
                elif last_sender == "Project Manager":
                    # Developer's turn
                    print("Dev is thinking...")
                    dev_input = f"Project Manager says: {last_message}"
                    response = await dev_agent.run(dev_input)
                    text = response.text
                    print(f"Dev: {text}")
                    if not conversation_running: break
                    await broadcast_message("Developer", text, await get_dev_audio(text))
                    last_sender = "Developer"
                    last_message = text
                    
                    # Check if index.html was created to notify frontend
                    if os.path.exists("dev/index.html"):
                         await manager.broadcast(json.dumps({"type": "site_ready"}))
            except asyncio.CancelledError:
                print("Conversation task cancelled.")
                raise
            except Exception as e:
                print(f"Error in turn: {e}")
                
    except asyncio.CancelledError:
        print("Conversation loop cancelled.")
    except Exception as e:
        print(f"Error in conversation: {e}")
        import traceback
        traceback.print_exc()

async def broadcast_message(sender: str, text: str, audio_base64: str = None):
    global audio_done_event
    # Reset the event before sending
    audio_done_event.clear()
    
    await manager.broadcast(json.dumps({
        "sender": sender,
        "text": text,
        "audio": audio_base64
    }))
    
    # Wait for frontend to signal audio is done (with timeout)
    if audio_base64:
        try:
            await asyncio.wait_for(audio_done_event.wait(), timeout=60.0)
        except asyncio.TimeoutError:
            print("Warning: Audio done timeout, continuing anyway")


# Serve static files LAST to avoid shadowing other routes
app.mount("/dev", StaticFiles(directory="dev", html=True), name="dev")
app.mount("/", StaticFiles(directory="frontend", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
