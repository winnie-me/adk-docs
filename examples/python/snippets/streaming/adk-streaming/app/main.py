import os
import json
import base64
import warnings
import io

from pathlib import Path
from dotenv import load_dotenv
from pydub import AudioSegment

from google.genai.types import (
    Part,
    Content,
    Blob,
)

from google.adk.runners import InMemoryRunner
from google.adk.agents import LiveRequestQueue
from google.adk.agents.run_config import RunConfig
from google.genai import types

from langfuse import get_client
from langfuse.media import LangfuseMedia

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

from google_search_agent.agent import root_agent
from google_search_agent.langfuse import setup_langfuse

warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
setup_langfuse()

load_dotenv()

APP_NAME = "ADK Streaming example"


async def start_agent_session(user_id, is_audio=False):
    """Starts an agent session"""

    # Create a Runner
    runner = InMemoryRunner(
        app_name=APP_NAME,
        agent=root_agent,
    )

    # Create a Session
    session = await runner.session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,  # Replace with actual user ID
    )

    # Set response modality
    modality = "AUDIO" if is_audio else "TEXT"
    run_config = RunConfig(
        response_modalities=[modality],
        session_resumption=types.SessionResumptionConfig()
    )

    # Create a LiveRequestQueue for this session
    live_request_queue = LiveRequestQueue()

    # 버퍼 초기화
    audio_buffers[user_id] = {
        "input": bytearray(),
        "output": bytearray(),
        "output_text": "",
        "input_text": ""
    }

    # Start agent session
    live_events = runner.run_live(
        session=session,
        live_request_queue=live_request_queue,
        run_config=run_config,
    )
    return live_events, live_request_queue

def pcm_to_mp3(pcm_data: bytes, is_input: bool = False) -> bytes:
    """PCM을 MP3로 변환"""
    frame_rate = 16000 if is_input else 24000  # 입력은 48kHz, 출력은 24kHz
    
    audio = AudioSegment(
        data=pcm_data,
        sample_width=2,
        frame_rate=frame_rate,
        channels=1
    )
    buffer = io.BytesIO()
    audio.export(buffer, format="mp3", bitrate="128k")
    return buffer.getvalue()

# @observe(name="agent_to_client_sse")
async def agent_to_client_sse(live_events, user_id):
    """Agent to client communication via SSE"""
    langfuse = get_client()
    
    async for event in live_events:
        input_text = getattr(event, "input_transcription", None)
        if input_text:
            print(f"[AGENT TO CLIENT]: input_text: {input_text}")
            audio_buffers[user_id]["input_text"] += input_text.text
        
        output_text = getattr(event, "output_transcription", None)
        if output_text and hasattr(output_text, "text"):
            audio_buffers[user_id]["output_text"] += output_text.text
        if event.turn_complete or event.interrupted:
            message = {
                "turn_complete": event.turn_complete,
                "interrupted": event.interrupted,
            }
            yield f"data: {json.dumps(message)}\n\n"

            # 입력 텍스트 전송
            if user_id in audio_buffers and audio_buffers[user_id]["input_text"]:
                input_text = audio_buffers[user_id]["input_text"]
                print(f"[AGENT TO CLIENT]: input_text: {input_text}")
                with langfuse.start_as_current_span(name="text-input") as span:
                    # audio_media = LangfuseMedia(content_bytes=mp3_data, content_type="audio/mp3")
                    span.update(metadata={
                        "input_text": input_text,
                        "size": len(input_text),
                    })
                audio_buffers[user_id]["input_text"] = ""

            # 출력 텍스트 전송
            if user_id in audio_buffers and audio_buffers[user_id]["output_text"]:
                output_text = audio_buffers[user_id]["output_text"]
                print(f"[AGENT TO CLIENT]: output_text: {output_text}")
                with langfuse.start_as_current_span(name="text-output") as span:
                    span.update(metadata={
                        "output_text": output_text,
                        "size": len(output_text),
                    })
                audio_buffers[user_id]["output_text"] = ""
            
            # 버퍼에 오디오가 있으면 먼저 전송
            if user_id in audio_buffers and audio_buffers[user_id]["output"]:
                output_buffer = audio_buffers[user_id]["output"]
                mp3_data = pcm_to_mp3(bytes(output_buffer), is_input=False)
                
                with langfuse.start_as_current_span(name="audio-output") as span:
                    audio_media = LangfuseMedia(content_bytes=mp3_data, content_type="audio/mp3")
                    span.update(metadata={
                        "output_audio": audio_media,
                        "size": len(output_buffer),
                    })
                
                print(f"[AGENT TO CLIENT]: output buffered audio: {len(output_buffer)} bytes")
                output_buffer.clear()

            # 입력 오디오 전송 
            if user_id in audio_buffers:
                buffer = audio_buffers[user_id]["input"]
                mp3_data = pcm_to_mp3(bytes(buffer), is_input=True)
                
                with langfuse.start_as_current_span(name="audio-input") as span:
                    audio_media = LangfuseMedia(content_bytes=mp3_data, content_type="audio/mp3")
                    span.update(metadata={"input_audio": audio_media, "size": len(buffer)})
                
                print(f"[AGENT TO CLIENT]: input buffered audio: {len(buffer)} bytes")
                buffer.clear()

            continue

        # Read the Content and its first Part
        part: Part = (
            event.content and event.content.parts and event.content.parts[0]
        )
        if not part:
            continue

        # If it's audio, send Base64 encoded audio data
        is_audio = part.inline_data and part.inline_data.mime_type.startswith("audio/pcm")
        if is_audio:
            audio_data = part.inline_data and part.inline_data.data
            if audio_data:
                # mp3_data = pcm_to_mp3(audio_data)
                message = {
                    "mime_type": "audio/pcm",
                    "data": base64.b64encode(audio_data).decode("ascii")
                }
 
                yield f"data: {json.dumps(message)}\n\n"
                # print(f"[AGENT TO CLIENT]: audio/pcm: {len(audio_data)} bytes.")

                # 전역 버퍼에 저장
                if user_id in audio_buffers:
                    audio_buffers[user_id]["output"].extend(audio_data)
                    # print(f"[BUFFER]: user {user_id} output buffer size: {len(audio_buffers[user_id]['output'])} bytes")
                continue

        # If it's text and a parial text, send it
        if part.text and event.partial:
            message = {
                "mime_type": "text/plain",
                "data": part.text
            }
            yield f"data: {json.dumps(message)}\n\n"
            print(f"[AGENT TO CLIENT]: text/plain: {message}")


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

# Store active sessions
active_sessions = {}
audio_buffers = {}  # user_id -> {"input": bytearray(), "output": bytearray()}


@app.get("/")
async def root():
    """Serves the index.html"""
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


# @observe(name="sse_endpoint")
@app.get("/events/{user_id}")
async def sse_endpoint(user_id: int, is_audio: str = "false"):
    """SSE endpoint for agent to client communication"""

    # Start agent session
    user_id_str = str(user_id)
    live_events, live_request_queue = await start_agent_session(user_id_str, is_audio == "true")

    # Store the request queue for this user
    active_sessions[user_id_str] = live_request_queue

    print(f"Client #{user_id} connected via SSE, audio mode: {is_audio}")

    def cleanup():
        live_request_queue.close()
        if user_id_str in active_sessions:
            del active_sessions[user_id_str]
        if user_id_str in audio_buffers:
            del audio_buffers[user_id_str]  # 버퍼도 정리
        print(f"Client #{user_id} disconnected from SSE")

    # @observe(name="event_generator")
    async def event_generator():
        try:
            async for data in agent_to_client_sse(live_events, user_id_str):
                yield data
        except Exception as e:
            print(f"Error in SSE stream: {e}")
        finally:
            cleanup()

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

    # Get the live request queue for this user
    live_request_queue = active_sessions.get(user_id_str)
    if not live_request_queue:
        return {"error": "Session not found"}

    # Parse the message
    message = await request.json()
    mime_type = message["mime_type"]
    data = message["data"]

    # Send the message to the agent
    if mime_type == "text/plain":
        content = Content(role="user", parts=[Part.from_text(text=data)])
        live_request_queue.send_content(content=content)
        print(f"[CLIENT TO AGENT]: {data}")
    
    elif mime_type == "audio/pcm":
        decoded_data = base64.b64decode(data)
        live_request_queue.send_realtime(Blob(data=decoded_data, mime_type=mime_type))
        
        # 전역 버퍼에 저장
        if user_id_str in audio_buffers:
            audio_buffers[user_id_str]["input"].extend(decoded_data)
            print(f"[BUFFER]: user {user_id_str} input buffer size: {len(audio_buffers[user_id_str]['input'])} bytes")
        
        # print(f"[CLIENT TO AGENT]: audio/pcm: {len(decoded_data)} bytes")
        # print(f"[CLIENT TO AGENT]: decoded_data: {decoded_data}")
    else:
        return {"error": f"Mime type not supported: {mime_type}"}

    return {"status": "sent"}
