import os
import base64
from typing import AsyncGenerator
import warnings

from pathlib import Path
from dotenv import load_dotenv

from google.adk.events.event import Event
from google.genai.types import (
    Part,
    Content,
    Blob,
)

from google.adk.runners import InMemoryRunner

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from langfuse import get_client

from google_search_agent.agent import root_agent
from google_search_agent.langfuse import setup_langfuse
from google_search_agent.session_manager import session_manager
from google_search_agent.event_handler import EventHandler

warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
setup_langfuse()

load_dotenv()

APP_NAME = "ADK Streaming example"

async def start_agent_session(user_id: str, is_audio: bool = False) -> tuple[AsyncGenerator[Event, None], str]:
    """Starts an agent session"""
    runner = InMemoryRunner(app_name=APP_NAME, agent=root_agent)
    
    user_session, session, run_config, queue = await session_manager.create_session(
        user_id, runner, is_audio
    )
    
    live_events = runner.run_live(
        session=session,
        live_request_queue=queue,
        run_config=run_config,
    )
    return live_events, session.id

async def agent_to_client_sse(live_events: AsyncGenerator[Event, None], user_id: str, is_audio: bool, session_id: str) -> AsyncGenerator[str, None]:
    """Agent to client communication via SSE"""
    user_session = session_manager.get_session(user_id)
    if not user_session:
        return
    
    handler = EventHandler(user_id, user_session.buffer, is_audio, session_id)
    async for data in handler.process_events(live_events):
        yield data


#
# FastAPI web app
#

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = Path("static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")



@app.get("/")
async def root():
    """Serves the index.html"""
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


langfuse = get_client()
# @observe(name="sse_endpoint")
@app.get("/events/{user_id}")
async def sse_endpoint(user_id: int, is_audio: str = "false"):
    """SSE endpoint for agent to client communication"""
    user_id_str = str(user_id)
    live_events, session_id = await start_agent_session(user_id_str, is_audio == "true")
    
    print(f"Client #{user_id} connected via SSE, audio mode: {is_audio}")

    async def event_generator():
        try:
            async for data in agent_to_client_sse(live_events, user_id_str, (is_audio == "true"), session_id):
                yield data
        except Exception as e:
            print(f"Error in SSE stream: {e}")
        finally:
            session_manager.remove_session(user_id_str)
            # langfuse.flush()
            langfuse.shutdown() # 내부적으로 flush 되는것 같은데 확인 필요 
            print(f"Client #{user_id} disconnected from SSE")

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Cache-Control"
        }
    )


@app.post("/send/{user_id}")
async def send_message_endpoint(user_id: int, request: Request):
    """HTTP endpoint for client to agent communication"""
    user_id_str = str(user_id)
    user_session = session_manager.get_session(user_id_str)
    if not user_session:
        return {"error": "Session not found"}

    # Parse the message
    message = await request.json()
    mime_type = message["mime_type"]
    data = message["data"]

    # Send the message to the agent
    if mime_type == "text/plain":
        content = Content(role="user", parts=[Part.from_text(text=data)])
        user_session.queue.send_content(content=content)
        print(f"[CLIENT TO AGENT]: {data}")

        user_session.buffer.input_text += data
    
    elif mime_type == "audio/pcm":
        decoded_data = base64.b64decode(data)
        user_session.queue.send_realtime(Blob(data=decoded_data, mime_type=mime_type))
        
        # 세션 버퍼에 저장
        user_session.buffer.input.extend(decoded_data)
        print(f"[BUFFER]: user {user_id_str} input buffer size: {len(user_session.buffer.input)} bytes")
        
        # print(f"[CLIENT TO AGENT]: audio/pcm: {len(decoded_data)} bytes")
        # print(f"[CLIENT TO AGENT]: decoded_data: {decoded_data}")
    else:
        return {"error": f"Mime type not supported: {mime_type}"}

    return {"status": "sent"}
