# Custom Audio Streaming app (WebSocket) {#custom-streaming-websocket}

## 요약

이 문서는 ADK Streaming과 FastAPI를 사용하여 구축된 사용자 정의 비동기 웹 애플리케이션의 서버 및 클라이언트 코드에 대한 포괄적인 가이드입니다. WebSocket을 통한 실시간 양방향 오디오 및 텍스트 통신을 가능하게 합니다. 문서에서는 Gemini Live API를 지원하는 모델 사용법, ADK 설치 및 설정, 플랫폼 구성(Google AI Studio 또는 Vertex AI), 샘플 애플리케이션 실행 방법을 다룹니다. 또한 서버 측 코드(ADK Streaming 설정, 세션 관리, WebSocket 처리)와 클라이언트 측 JavaScript 코드(WebSocket 연결, 오디오 처리, UI 관리)에 대한 상세한 설명을 제공하며, 프로덕션 환경을 위한 고려사항도 포함합니다.

이 문서는 ADK Streaming과 [FastAPI](https://fastapi.tiangolo.com/)를 사용하여 구축된 사용자 정의 비동기 웹 애플리케이션의 서버 및 클라이언트 코드에 대한 개요를 제공하며, WebSocket을 통한 실시간 양방향 오디오 및 텍스트 통신을 가능하게 합니다.

**참고:** 이 가이드는 JavaScript와 Python `asyncio` 프로그래밍 경험이 있다고 가정합니다.

## 음성/비디오 스트리밍을 위한 지원 모델 {#supported-models}

ADK에서 음성/비디오 스트리밍을 사용하려면 Live API를 지원하는 Gemini 모델을 사용해야 합니다. Gemini Live API를 지원하는 **모델 ID**는 다음 문서에서 찾을 수 있습니다:

- [Google AI Studio: Gemini Live API](https://ai.google.dev/gemini-api/docs/models#live-api)
- [Vertex AI: Gemini Live API](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api)

이 샘플의 [SSE](custom-streaming.md) 버전도 사용 가능합니다.

## 1. ADK 설치 {#1.-setup-installation}

가상 환경 생성 및 활성화 (권장):

```bash
# 생성
python -m venv .venv
# 활성화 (각 새로운 터미널마다)
# macOS/Linux: source .venv/bin/activate
# Windows CMD: .venv\Scripts\activate.bat
# Windows PowerShell: .venv\Scripts\Activate.ps1
```

ADK 설치:

```bash
pip install --upgrade google-adk==1.10.0
```

다음 명령으로 `SSL_CERT_FILE` 변수를 설정하세요.

```shell
export SSL_CERT_FILE=$(python -m certifi)
```

샘플 코드 다운로드:

```bash
git clone --no-checkout https://github.com/google/adk-docs.git
cd adk-docs
git sparse-checkout init --cone
git sparse-checkout set examples/python/snippets/streaming/adk-streaming-ws
git checkout main
cd examples/python/snippets/streaming/adk-streaming-ws/app
```

이 샘플 코드는 다음 파일과 폴더를 가지고 있습니다:

```console
adk-streaming-ws/
└── app/ # 웹 앱 폴더
    ├── .env # Gemini API 키 / Google Cloud 프로젝트 ID
    ├── main.py # FastAPI 웹 앱
    ├── static/ # 정적 콘텐츠 폴더
    |   ├── js # JavaScript 파일 폴더 (app.js 포함)
    |   └── index.html # 웹 클라이언트 페이지
    └── google_search_agent/ # Agent 폴더
        ├── __init__.py # Python 패키지
        └── agent.py # Agent 정의
```

## 2. 플랫폼 설정 {#2.-set-up-the-platform}

샘플 앱을 실행하려면 Google AI Studio 또는 Google Cloud Vertex AI 중에서 플랫폼을 선택하세요:

=== "Gemini - Google AI Studio"
    1. [Google AI Studio](https://aistudio.google.com/apikey)에서 API 키를 받으세요.
    2. (`app/`) 내부에 있는 **`.env`** 파일을 열고 다음 코드를 복사-붙여넣기하세요.

        ```env title=".env"
        GOOGLE_GENAI_USE_VERTEXAI=FALSE
        GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_API_KEY_HERE
        ```

    3. `PASTE_YOUR_ACTUAL_API_KEY_HERE`를 실제 `API KEY`로 교체하세요.

=== "Gemini - Google Cloud Vertex AI"
    1. 기존 [Google Cloud](https://cloud.google.com/?e=48754805&hl=en) 계정과 프로젝트가 필요합니다.
        * [Google Cloud 프로젝트 설정](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-gcp)
        * [gcloud CLI 설정](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-local)
        * 터미널에서 `gcloud auth login`을 실행하여 Google Cloud에 인증하세요.
        * [Vertex AI API 활성화](https://console.cloud.google.com/flows/enableapi?apiid=aiplatform.googleapis.com)
    2. (`app/`) 내부에 있는 **`.env`** 파일을 열고 다음 코드를 복사-붙여넣기하고 프로젝트 ID와 위치를 업데이트하세요.

        ```env title=".env"
        GOOGLE_GENAI_USE_VERTEXAI=TRUE
        GOOGLE_CLOUD_PROJECT=PASTE_YOUR_ACTUAL_PROJECT_ID
        GOOGLE_CLOUD_LOCATION=us-central1
        ```


### agent.py

`google_search_agent` 폴더의 agent 정의 코드 `agent.py`는 agent의 로직이 작성되는 곳입니다:


```py
from google.adk.agents import Agent
from google.adk.tools import google_search  # 도구 가져오기

root_agent = Agent(
   name="google_search_agent",
   model="gemini-2.0-flash-exp", # 이 모델이 작동하지 않으면 아래를 시도하세요
   #model="gemini-2.0-flash-live-001",
   description="Google Search를 사용하여 질문에 답하는 Agent입니다.",
   instruction="Google Search 도구를 사용하여 질문에 답하세요.",
   tools=[google_search],
)
```

**참고:** 텍스트와 오디오/비디오 입력을 모두 활성화하려면 모델이 generateContent(텍스트용)와 bidiGenerateContent 메서드를 지원해야 합니다. 이러한 기능을 확인하려면 [모델 목록 문서](https://ai.google.dev/api/models#method:-models.list)를 참조하세요. 이 quickstart는 데모 목적으로 gemini-2.0-flash-exp 모델을 사용합니다.

[Google Search와의 grounding](https://ai.google.dev/gemini-api/docs/grounding?lang=python#configure-search) 기능을 얼마나 쉽게 통합했는지 주목하세요. `Agent` 클래스와 `google_search` 도구가 LLM과의 복잡한 상호작용과 검색 API와의 grounding을 처리하므로, agent의 *목적*과 *행동*에 집중할 수 있습니다.

![intro_components.png](../assets/quickstart-streaming-tool.png)

## 3. 스트리밍 앱과 상호작용 {#3.-interact-with-your-streaming-app}

1\. **올바른 디렉토리로 이동:**

   agent를 효과적으로 실행하려면 **앱 폴더 (`adk-streaming-ws/app`)**에 있는지 확인하세요

2\. **Fast API 시작**: 다음 명령으로 CLI 인터페이스 시작

```console
uvicorn main:app --reload
```

3\. **텍스트 모드로 앱 액세스:** 앱이 시작되면 터미널에 로컬 URL(예: [http://localhost:8000](http://localhost:8000))이 표시됩니다. 이 링크를 클릭하여 브라우저에서 UI를 열세요.

이제 다음과 같은 UI가 보일 것입니다:

![ADK Streaming app](../assets/adk-streaming-text.png)

`What time is it now?`와 같은 질문을 해보세요. agent가 Google Search를 사용하여 쿼리에 응답할 것입니다. UI가 agent의 응답을 스트리밍 텍스트로 표시하는 것을 알 수 있습니다. agent가 아직 응답하는 중일 때도 언제든지 agent에게 메시지를 보낼 수 있습니다. 이는 ADK Streaming의 양방향 통신 기능을 보여줍니다.

4\. **오디오 모드로 앱 액세스:** 이제 `Start Audio` 버튼을 클릭하세요. 앱이 오디오 모드로 서버와 재연결되고, UI가 처음에 다음과 같은 대화상자를 표시할 것입니다:

![ADK Streaming app](../assets/adk-streaming-audio-dialog.png)

`Allow while visiting the site`를 클릭하면 브라우저 상단에 마이크 아이콘이 표시됩니다:

![ADK Streaming app](../assets/adk-streaming-mic.png)

이제 음성으로 agent와 대화할 수 있습니다. `What time is it now?`와 같은 질문을 음성으로 하면 agent도 음성으로 응답하는 것을 들을 수 있습니다. ADK용 Streaming이 [여러 언어](https://ai.google.dev/gemini-api/docs/live#supported-languages)를 지원하므로 지원되는 언어로 질문에 응답할 수도 있습니다.

5\. **콘솔 로그 확인**

Chrome 브라우저를 사용하는 경우, 마우스 오른쪽 버튼을 클릭하고 `Inspect`를 선택하여 DevTools를 열세요. `Console`에서 `[CLIENT TO AGENT]`와 `[AGENT TO CLIENT]`와 같은 들어오고 나가는 오디오 데이터를 볼 수 있으며, 이는 브라우저와 서버 간의 오디오 데이터 스트리밍을 나타냅니다.

동시에 앱 서버 콘솔에서 다음과 같은 내용이 표시되어야 합니다:

```
INFO:     ('127.0.0.1', 50068) - "WebSocket /ws/70070018?is_audio=true" [accepted]
Client #70070018 connected, audio mode: true
INFO:     connection open
INFO:     127.0.0.1:50061 - "GET /static/js/pcm-player-processor.js HTTP/1.1" 200 OK
INFO:     127.0.0.1:50060 - "GET /static/js/pcm-recorder-processor.js HTTP/1.1" 200 OK
[AGENT TO CLIENT]: audio/pcm: 9600 bytes.
INFO:     127.0.0.1:50082 - "GET /favicon.ico HTTP/1.1" 404 Not Found
[AGENT TO CLIENT]: audio/pcm: 11520 bytes.
[AGENT TO CLIENT]: audio/pcm: 11520 bytes.
```

이러한 콘솔 로그는 자체 스트리밍 애플리케이션을 개발할 때 중요합니다. 많은 경우 브라우저와 서버 간의 통신 실패가 스트리밍 애플리케이션 버그의 주요 원인이 됩니다.

6\. **문제 해결 팁**

- **`ws://`가 작동하지 않을 때:** Chrome DevTools에서 `ws://` 연결과 관련된 오류가 보이면 `app/static/js/app.js`의 28번째 줄에서 `ws://`를 `wss://`로 교체해보세요. 이는 클라우드 환경에서 샘플을 실행하고 브라우저에서 연결하기 위해 프록시 연결을 사용할 때 발생할 수 있습니다.
- **`gemini-2.0-flash-exp` 모델이 작동하지 않을 때:** 앱 서버 콘솔에서 `gemini-2.0-flash-exp` 모델 가용성과 관련된 오류가 보이면 `app/google_search_agent/agent.py`의 6번째 줄에서 `gemini-2.0-flash-live-001`로 교체해보세요.

## 4. 서버 코드 개요 {#4.-server-side-code-overview}

이 서버 앱은 WebSocket을 통해 ADK agent와의 실시간 스트리밍 상호작용을 가능하게 합니다. 클라이언트가 ADK agent에게 텍스트/오디오를 보내고 스트리밍된 텍스트/오디오 응답을 받습니다.

핵심 기능:
1. ADK agent 세션 초기화/관리
2. 클라이언트 WebSocket 연결 처리
3. 클라이언트 메시지를 ADK agent로 전달
4. ADK agent 응답(텍스트/오디오)을 클라이언트로 스트리밍

### ADK Streaming 설정

```py
import os
import json
import asyncio
import base64

from pathlib import Path
from dotenv import load_dotenv

from google.genai.types import (
    Part,
    Content,
    Blob,
)

from google.adk.runners import Runner
from google.adk.agents import LiveRequestQueue
from google.adk.agents.run_config import RunConfig
from google.adk.sessions.in_memory_session_service import InMemorySessionService

from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from google_search_agent.agent import root_agent
```

*   **가져오기:** 표준 Python 라이브러리, 환경 변수용 `dotenv`, Google ADK, FastAPI를 포함합니다.
*   **`load_dotenv()`:** 환경 변수를 로드합니다.
*   **`APP_NAME`**: ADK용 애플리케이션 식별자입니다.
*   **`session_service = InMemorySessionService()`**: 단일 인스턴스 또는 개발용에 적합한 메모리 내 ADK 세션 서비스를 초기화합니다. 프로덕션에서는 지속적인 저장소를 사용할 수 있습니다.

### `start_agent_session(session_id, is_audio=False)`

```py
async def start_agent_session(user_id, is_audio=False):
    """agent 세션을 시작합니다"""

    # Runner 생성
    runner = InMemoryRunner(
        app_name=APP_NAME,
        agent=root_agent,
    )

    # 세션 생성
    session = await runner.session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,  # 실제 사용자 ID로 교체
    )

    # 응답 모달리티 설정
    modality = "AUDIO" if is_audio else "TEXT"
    run_config = RunConfig(response_modalities=[modality])
    
    # 선택사항: 향상된 안정성을 위한 세션 재개 활성화
    # run_config = RunConfig(
    #     response_modalities=[modality],
    #     session_resumption=types.SessionResumptionConfig()
    # )

    # 이 세션을 위한 LiveRequestQueue 생성
    live_request_queue = LiveRequestQueue()

    # agent 세션 시작
    live_events = runner.run_live(
        session=session,
        live_request_queue=live_request_queue,
        run_config=run_config,
    )
    return live_events, live_request_queue
```

이 함수는 ADK agent 라이브 세션을 초기화합니다.

| 매개변수    | 타입    | 설명                                             |
|--------------|---------|---------------------------------------------------------|
| `user_id` | `str`   | 고유한 클라이언트 식별자입니다.                       |
| `is_audio`   | `bool`  | 오디오 응답의 경우 `True`, 텍스트의 경우 `False`(기본값). |

**주요 단계:**
1\.  **Runner 생성:** `root_agent`에 대한 ADK runner를 인스턴스화합니다.
2\.  **세션 생성:** ADK 세션을 설정합니다.
3\.  **응답 모달리티 설정:** agent 응답을 "AUDIO" 또는 "TEXT"로 구성합니다.
4\.  **LiveRequestQueue 생성:** 클라이언트 입력을 agent로 보내는 큐를 생성합니다.
5\.  **agent 세션 시작:** `runner.run_live(...)`가 agent를 시작하고 다음을 반환합니다:
    *   `live_events`: agent 이벤트(텍스트, 오디오, 완료)에 대한 비동기 반복 가능 객체입니다.
    *   `live_request_queue`: agent로 데이터를 보내는 큐입니다.

**반환값:** `(live_events, live_request_queue)`.

### 세션 재개 구성

ADK는 스트리밍 대화 중 안정성을 향상시키기 위한 라이브 세션 재개를 지원합니다. 이 기능은 네트워크 문제로 인해 라이브 연결이 중단될 때 자동 재연결을 가능하게 합니다.

#### 세션 재개 활성화

세션 재개를 활성화하려면 다음이 필요합니다:

1. **필요한 타입 가져오기**:
```py
from google.genai import types
```

2. **RunConfig에서 세션 재개 구성**:
```py
run_config = RunConfig(
    response_modalities=[modality],
    session_resumption=types.SessionResumptionConfig()
)
```

#### 세션 재개 기능

- **자동 핸들 캐싱** - 시스템이 라이브 대화 중에 세션 재개 핸들을 자동으로 캐시합니다
- **투명한 재연결** - 연결이 중단되면 시스템이 캐시된 핸들을 사용하여 재개를 시도합니다
- **컨텍스트 보존** - 대화 컨텍스트와 상태가 재연결 간에 유지됩니다
- **네트워크 복원력** - 불안정한 네트워크 조건에서 더 나은 사용자 경험을 제공합니다

#### 구현 참고사항

- 세션 재개 핸들은 ADK 프레임워크에 의해 내부적으로 관리됩니다
- 추가 클라이언트 측 코드 변경이 필요하지 않습니다
- 이 기능은 장기 실행 스트리밍 대화에 특히 유용합니다
- 연결 중단이 사용자 경험에 미치는 영향이 줄어듭니다

#### 문제 해결

세션 재개와 관련된 오류가 발생하면:

1. **모델 호환성 확인** - 세션 재개를 지원하는 모델을 사용하고 있는지 확인하세요
2. **API 제한사항** - 일부 세션 재개 기능이 모든 API 버전에서 사용 가능하지 않을 수 있습니다
3. **세션 재개 제거** - 문제가 지속되면 `RunConfig`에서 `session_resumption` 매개변수를 제거하여 세션 재개를 비활성화할 수 있습니다

### `agent_to_client_messaging(websocket, live_events)`

```py

async def agent_to_client_messaging(websocket, live_events):
    """Agent to client communication"""
    while True:
        async for event in live_events:

            # If the turn complete or interrupted, send it
            if event.turn_complete or event.interrupted:
                message = {
                    "turn_complete": event.turn_complete,
                    "interrupted": event.interrupted,
                }
                await websocket.send_text(json.dumps(message))
                print(f"[AGENT TO CLIENT]: {message}")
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
                    message = {
                        "mime_type": "audio/pcm",
                        "data": base64.b64encode(audio_data).decode("ascii")
                    }
                    await websocket.send_text(json.dumps(message))
                    print(f"[AGENT TO CLIENT]: audio/pcm: {len(audio_data)} bytes.")
                    continue

            # If it's text and a parial text, send it
            if part.text and event.partial:
                message = {
                    "mime_type": "text/plain",
                    "data": part.text
                }
                await websocket.send_text(json.dumps(message))
                print(f"[AGENT TO CLIENT]: text/plain: {message}")
```

This asynchronous function streams ADK agent events to the WebSocket client.

**Logic:**
1.  Iterates through `live_events` from the agent.
2.  **Turn Completion/Interruption:** Sends status flags to the client.
3.  **Content Processing:**
    *   Extracts the first `Part` from event content.
    *   **Audio Data:** If audio (PCM), Base64 encodes and sends it as JSON: `{ "mime_type": "audio/pcm", "data": "<base64_audio>" }`.
    *   **Text Data:** If partial text, sends it as JSON: `{ "mime_type": "text/plain", "data": "<partial_text>" }`.
4.  Logs messages.

### `client_to_agent_messaging(websocket, live_request_queue)`

```py

async def client_to_agent_messaging(websocket, live_request_queue):
    """Client to agent communication"""
    while True:
        # Decode JSON message
        message_json = await websocket.receive_text()
        message = json.loads(message_json)
        mime_type = message["mime_type"]
        data = message["data"]

        # Send the message to the agent
        if mime_type == "text/plain":
            # Send a text message
            content = Content(role="user", parts=[Part.from_text(text=data)])
            live_request_queue.send_content(content=content)
            print(f"[CLIENT TO AGENT]: {data}")
        elif mime_type == "audio/pcm":
            # Send an audio data
            decoded_data = base64.b64decode(data)
            live_request_queue.send_realtime(Blob(data=decoded_data, mime_type=mime_type))
        else:
            raise ValueError(f"Mime type not supported: {mime_type}")
```

This asynchronous function relays messages from the WebSocket client to the ADK agent.

**Logic:**
1.  Receives and parses JSON messages from the WebSocket, expecting: `{ "mime_type": "text/plain" | "audio/pcm", "data": "<data>" }`.
2.  **Text Input:** For "text/plain", sends `Content` to agent via `live_request_queue.send_content()`.
3.  **Audio Input:** For "audio/pcm", decodes Base64 data, wraps in `Blob`, and sends via `live_request_queue.send_realtime()`.
4.  Raises `ValueError` for unsupported MIME types.
5.  Logs messages.

### FastAPI Web Application

```py

app = FastAPI()

STATIC_DIR = Path("static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
async def root():
    """Serves the index.html"""
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int, is_audio: str):
    """Client websocket endpoint"""

    # Wait for client connection
    await websocket.accept()
    print(f"Client #{user_id} connected, audio mode: {is_audio}")

    # Start agent session
    user_id_str = str(user_id)
    live_events, live_request_queue = await start_agent_session(user_id_str, is_audio == "true")

    # Start tasks
    agent_to_client_task = asyncio.create_task(
        agent_to_client_messaging(websocket, live_events)
    )
    client_to_agent_task = asyncio.create_task(
        client_to_agent_messaging(websocket, live_request_queue)
    )

    # Wait until the websocket is disconnected or an error occurs
    tasks = [agent_to_client_task, client_to_agent_task]
    await asyncio.wait(tasks, return_when=asyncio.FIRST_EXCEPTION)

    # Close LiveRequestQueue
    live_request_queue.close()

    # Disconnected
    print(f"Client #{user_id} disconnected")

```

*   **`app = FastAPI()`**: Initializes the application.
*   **Static Files:** Serves files from the `static` directory under `/static`.
*   **`@app.get("/")` (Root Endpoint):** Serves `index.html`.
*   **`@app.websocket("/ws/{user_id}")` (WebSocket Endpoint):**
    *   **Path Parameters:** `user_id` (int) and `is_audio` (str: "true"/"false").
    *   **Connection Handling:**
        1.  Accepts WebSocket connection.
        2.  Calls `start_agent_session()` using `user_id` and `is_audio`.
        3.  **Concurrent Messaging Tasks:** Creates and runs `agent_to_client_messaging` and `client_to_agent_messaging` concurrently using `asyncio.gather`. These tasks handle bidirectional message flow.
        4.  Logs client connection and disconnection.

### How It Works (Overall Flow)

1.  Client connects to `ws://<server>/ws/<user_id>?is_audio=<true_or_false>`.
2.  Server's `websocket_endpoint` accepts, starts ADK session (`start_agent_session`).
3.  Two `asyncio` tasks manage communication:
    *   `client_to_agent_messaging`: Client WebSocket messages -> ADK `live_request_queue`.
    *   `agent_to_client_messaging`: ADK `live_events` -> Client WebSocket.
4.  Bidirectional streaming continues until disconnection or error.

## 5. Client code overview {#5.-client-side-code-overview}

The JavaScript `app.js` (in `app/static/js`) manages client-side interaction with the ADK Streaming WebSocket backend. It handles sending text/audio and receiving/displaying streamed responses.

Key functionalities:
1.  Manage WebSocket connection.
2.  Handle text input.
3.  Capture microphone audio (Web Audio API, AudioWorklets).
4.  Send text/audio to backend.
5.  Receive and render text/audio agent responses.
6.  Manage UI.

### Prerequisites

*   **HTML Structure:** Requires specific element IDs (e.g., `messageForm`, `message`, `messages`, `sendButton`, `startAudioButton`).
*   **Backend Server:** The Python FastAPI server must be running.
*   **Audio Worklet Files:** `audio-player.js` and `audio-recorder.js` for audio processing.

### WebSocket Handling

```JavaScript

// Connect the server with a WebSocket connection
const sessionId = Math.random().toString().substring(10);
const ws_url =
  "ws://" + window.location.host + "/ws/" + sessionId;
let websocket = null;
let is_audio = false;

// Get DOM elements
const messageForm = document.getElementById("messageForm");
const messageInput = document.getElementById("message");
const messagesDiv = document.getElementById("messages");
let currentMessageId = null;

// WebSocket handlers
function connectWebsocket() {
  // Connect websocket
  websocket = new WebSocket(ws_url + "?is_audio=" + is_audio);

  // Handle connection open
  websocket.onopen = function () {
    // Connection opened messages
    console.log("WebSocket connection opened.");
    document.getElementById("messages").textContent = "Connection opened";

    // Enable the Send button
    document.getElementById("sendButton").disabled = false;
    addSubmitHandler();
  };

  // Handle incoming messages
  websocket.onmessage = function (event) {
    // Parse the incoming message
    const message_from_server = JSON.parse(event.data);
    console.log("[AGENT TO CLIENT] ", message_from_server);

    // Check if the turn is complete
    // if turn complete, add new message
    if (
      message_from_server.turn_complete &&
      message_from_server.turn_complete == true
    ) {
      currentMessageId = null;
      return;
    }

    // If it's audio, play it
    if (message_from_server.mime_type == "audio/pcm" && audioPlayerNode) {
      audioPlayerNode.port.postMessage(base64ToArray(message_from_server.data));
    }

    // If it's a text, print it
    if (message_from_server.mime_type == "text/plain") {
      // add a new message for a new turn
      if (currentMessageId == null) {
        currentMessageId = Math.random().toString(36).substring(7);
        const message = document.createElement("p");
        message.id = currentMessageId;
        // Append the message element to the messagesDiv
        messagesDiv.appendChild(message);
      }

      // Add message text to the existing message element
      const message = document.getElementById(currentMessageId);
      message.textContent += message_from_server.data;

      // Scroll down to the bottom of the messagesDiv
      messagesDiv.scrollTop = messagesDiv.scrollHeight;
    }
  };

  // Handle connection close
  websocket.onclose = function () {
    console.log("WebSocket connection closed.");
    document.getElementById("sendButton").disabled = true;
    document.getElementById("messages").textContent = "Connection closed";
    setTimeout(function () {
      console.log("Reconnecting...");
      connectWebsocket();
    }, 5000);
  };

  websocket.onerror = function (e) {
    console.log("WebSocket error: ", e);
  };
}
connectWebsocket();

// Add submit handler to the form
function addSubmitHandler() {
  messageForm.onsubmit = function (e) {
    e.preventDefault();
    const message = messageInput.value;
    if (message) {
      const p = document.createElement("p");
      p.textContent = "> " + message;
      messagesDiv.appendChild(p);
      messageInput.value = "";
      sendMessage({
        mime_type: "text/plain",
        data: message,
      });
      console.log("[CLIENT TO AGENT] " + message);
    }
    return false;
  };
}

// Send a message to the server as a JSON string
function sendMessage(message) {
  if (websocket && websocket.readyState == WebSocket.OPEN) {
    const messageJson = JSON.stringify(message);
    websocket.send(messageJson);
  }
}

// Decode Base64 data to Array
function base64ToArray(base64) {
  const binaryString = window.atob(base64);
  const len = binaryString.length;
  const bytes = new Uint8Array(len);
  for (let i = 0; i < len; i++) {
    bytes[i] = binaryString.charCodeAt(i);
  }
  return bytes.buffer;
}
```

*   **Connection Setup:** Generates `sessionId`, constructs `ws_url`. `is_audio` flag (initially `false`) appends `?is_audio=true` to URL when active. `connectWebsocket()` initializes the connection.
*   **`websocket.onopen`**: Enables send button, updates UI, calls `addSubmitHandler()`.
*   **`websocket.onmessage`**: Parses incoming JSON from server.
    *   **Turn Completion:** Resets `currentMessageId` if agent turn is complete.
    *   **Audio Data (`audio/pcm`):** Decodes Base64 audio (`base64ToArray()`) and sends to `audioPlayerNode` for playback.
    *   **Text Data (`text/plain`):** If new turn (`currentMessageId` is null), creates new `<p>`. Appends received text to the current message paragraph for streaming effect. Scrolls `messagesDiv`.
*   **`websocket.onclose`**: Disables send button, updates UI, attempts auto-reconnection after 5s.
*   **`websocket.onerror`**: Logs errors.
*   **Initial Connection:** `connectWebsocket()` is called on script load.

#### DOM Interaction & Message Submission

*   **Element Retrieval:** Fetches required DOM elements.
*   **`addSubmitHandler()`**: Attached to `messageForm`'s submit. Prevents default submission, gets text from `messageInput`, displays user message, clears input, and calls `sendMessage()` with `{ mime_type: "text/plain", data: messageText }`.
*   **`sendMessage(messagePayload)`**: Sends JSON stringified `messagePayload` if WebSocket is open.

### Audio Handling

```JavaScript

let audioPlayerNode;
let audioPlayerContext;
let audioRecorderNode;
let audioRecorderContext;
let micStream;

// Import the audio worklets
import { startAudioPlayerWorklet } from "./audio-player.js";
import { startAudioRecorderWorklet } from "./audio-recorder.js";

// Start audio
function startAudio() {
  // Start audio output
  startAudioPlayerWorklet().then(([node, ctx]) => {
    audioPlayerNode = node;
    audioPlayerContext = ctx;
  });
  // Start audio input
  startAudioRecorderWorklet(audioRecorderHandler).then(
    ([node, ctx, stream]) => {
      audioRecorderNode = node;
      audioRecorderContext = ctx;
      micStream = stream;
    }
  );
}

// Start the audio only when the user clicked the button
// (due to the gesture requirement for the Web Audio API)
const startAudioButton = document.getElementById("startAudioButton");
startAudioButton.addEventListener("click", () => {
  startAudioButton.disabled = true;
  startAudio();
  is_audio = true;
  connectWebsocket(); // reconnect with the audio mode
});

// Audio recorder handler
function audioRecorderHandler(pcmData) {
  // Send the pcm data as base64
  sendMessage({
    mime_type: "audio/pcm",
    data: arrayBufferToBase64(pcmData),
  });
  console.log("[CLIENT TO AGENT] sent %s bytes", pcmData.byteLength);
}

// Encode an array buffer with Base64
function arrayBufferToBase64(buffer) {
  let binary = "";
  const bytes = new Uint8Array(buffer);
  const len = bytes.byteLength;
  for (let i = 0; i < len; i++) {
    binary += String.fromCharCode(bytes[i]);
  }
  return window.btoa(binary);
}
```

*   **Audio Worklets:** Uses `AudioWorkletNode` via `audio-player.js` (for playback) and `audio-recorder.js` (for capture).
*   **State Variables:** Store AudioContexts and WorkletNodes (e.g., `audioPlayerNode`).
*   **`startAudio()`**: Initializes player and recorder worklets. Passes `audioRecorderHandler` as callback to recorder.
*   **"Start Audio" Button (`startAudioButton`):**
    *   Requires user gesture for Web Audio API.
    *   On click: disables button, calls `startAudio()`, sets `is_audio = true`, then calls `connectWebsocket()` to reconnect in audio mode (URL includes `?is_audio=true`).
*   **`audioRecorderHandler(pcmData)`**: Callback from recorder worklet with PCM audio chunks. Encodes `pcmData` to Base64 (`arrayBufferToBase64()`) and sends to server via `sendMessage()` with `mime_type: "audio/pcm"`.
*   **Helper Functions:** `base64ToArray()` (server audio -> client player) and `arrayBufferToBase64()` (client mic audio -> server).

### How It Works (Client-Side Flow)

1.  **Page Load:** Establishes WebSocket in text mode.
2.  **Text Interaction:** User types/submits text; sent to server. Server text responses displayed, streamed.
3.  **Switching to Audio Mode:** "Start Audio" button click initializes audio worklets, sets `is_audio=true`, and reconnects WebSocket in audio mode.
4.  **Audio Interaction:** Recorder sends mic audio (Base64 PCM) to server. Server audio/text responses handled by `websocket.onmessage` for playback/display.
5.  **Connection Management:** Auto-reconnect on WebSocket close.


## 요약

이 문서는 ADK Streaming과 FastAPI를 사용하여 구축된 사용자 정의 비동기 웹 애플리케이션의 서버 및 클라이언트 코드에 대한 개요를 제공하며, 실시간 양방향 음성 및 텍스트 통신을 가능하게 합니다.

Python FastAPI 서버 코드는 텍스트 또는 오디오 응답용으로 구성된 ADK agent 세션을 초기화합니다. 클라이언트 연결을 처리하기 위해 WebSocket 엔드포인트를 사용합니다. 비동기 작업이 양방향 메시징을 관리합니다: 클라이언트 텍스트 또는 Base64 인코딩된 PCM 오디오를 ADK agent로 전달하고, agent로부터 텍스트 또는 Base64 인코딩된 PCM 오디오 응답을 클라이언트로 다시 스트리밍합니다.

클라이언트 측 JavaScript 코드는 텍스트와 오디오 모드 간에 전환하기 위해 재설정될 수 있는 WebSocket 연결을 관리합니다. 사용자 입력(텍스트 또는 Web Audio API와 AudioWorklet을 통해 캡처된 마이크 오디오)을 서버로 보냅니다. 서버로부터 들어오는 메시지는 처리됩니다: 텍스트는 표시되고(스트리밍됨), Base64 인코딩된 PCM 오디오는 AudioWorklet을 사용하여 디코딩되고 재생됩니다.

### 프로덕션을 위한 다음 단계

ADK용 Streaming을 프로덕션 앱에서 사용할 때는 다음 사항을 고려할 수 있습니다:

*   **여러 인스턴스 배포:** 단일 인스턴스 대신 FastAPI 애플리케이션의 여러 인스턴스를 실행하세요.
*   **로드 밸런싱 구현:** 들어오는 WebSocket 연결을 분산하기 위해 애플리케이션 인스턴스 앞에 로드 밸런서를 배치하세요.
    *   **WebSocket용 구성:** 로드 밸런서가 장기 실행 WebSocket 연결을 지원하고 "sticky sessions"(세션 선호도)를 고려하여 클라이언트를 동일한 백엔드 인스턴스로 라우팅하거나, 상태 비저장 인스턴스(다음 항목 참조)를 위해 설계하세요.
*   **세션 상태 외부화:** ADK용 `InMemorySessionService`를 분산된 지속적인 세션 저장소로 교체하세요. 이를 통해 모든 서버 인스턴스가 모든 사용자의 세션을 처리할 수 있어 애플리케이션 서버 수준에서 진정한 상태 비저장을 가능하게 하고 내결함성을 향상시킵니다.
*   **헬스 체크 구현:** 로드 밸런서가 비정상적인 인스턴스를 자동으로 로테이션에서 제거할 수 있도록 WebSocket 서버 인스턴스에 대한 강력한 헬스 체크를 설정하세요.
*   **오케스트레이션 활용:** WebSocket 서버 인스턴스의 자동 배포, 확장, 자가 복구 및 관리를 위해 Kubernetes와 같은 오케스트레이션 플랫폼 사용을 고려하세요.
