# Custom Audio Streaming app (SSE) {#custom-streaming}

## 📋 요약

이 문서는 ADK Streaming과 FastAPI를 사용하여 구축된 커스텀 비동기 웹 앱의 서버 및 클라이언트 코드에 대한 개요를 제공합니다. Server-Sent Events (SSE)를 통한 실시간 양방향 오디오 및 텍스트 통신을 가능하게 합니다.

### 주요 기능:

**서버 측 (Python/FastAPI)**:
- FastAPI + ADK 통합
- 실시간 스트리밍을 위한 Server-Sent Events
- 격리된 사용자 컨텍스트를 가진 세션 관리
- 텍스트 및 오디오 통신 모드 지원
- 근거 있는 응답을 위한 Google Search 도구 통합

**클라이언트 측 (JavaScript/Web Audio API)**:
- SSE 및 HTTP POST를 통한 실시간 양방향 통신
- AudioWorklet 프로세서를 사용한 전문적인 오디오 처리
- 텍스트와 오디오 간의 원활한 모드 전환
- 자동 재연결 및 오류 처리
- 오디오 데이터 전송을 위한 Base64 인코딩

이 샘플의 [WebSocket](custom-streaming-ws.md) 버전도 사용할 수 있습니다.


## 1. ADK 설치 {#1.-setup-installation}

가상환경 생성 및 활성화 (권장):

```bash
# 생성
python -m venv .venv
# 활성화 (새로운 terminal마다)
# macOS/Linux: source .venv/bin/activate
# Windows CMD: .venv\Scripts\activate.bat
# Windows PowerShell: .venv\Scripts\Activate.ps1
```

ADK 설치:

```bash
pip install --upgrade google-adk==1.10.0
```

다음 명령어로 `SSL_CERT_FILE` 변수를 설정하세요.

```shell
export SSL_CERT_FILE=$(python -m certifi)
```

샘플 코드 다운로드:

```bash
git clone --no-checkout https://github.com/google/adk-docs.git
cd adk-docs
git sparse-checkout init --cone
git sparse-checkout set examples/python/snippets/streaming/adk-streaming
git checkout main
cd examples/python/snippets/streaming/adk-streaming/app
```

이 샘플 코드는 다음 파일과 폴더를 가지고 있습니다:

```console
adk-streaming/
└── app/ # 웹 앱 폴더
    ├── .env # Gemini API key / Google Cloud Project ID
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
    1. [Google AI Studio](https://aistudio.google.com/apikey)에서 API key를 받으세요.
    2. (`app/`) 내부에 있는 **`.env`** 파일을 열고 다음 코드를 복사하여 붙여넣으세요.

        ```env title=".env"
        GOOGLE_GENAI_USE_VERTEXAI=FALSE
        GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_API_KEY_HERE
        ```

    3. `PASTE_YOUR_ACTUAL_API_KEY_HERE`를 실제 `API KEY`로 교체하세요.

=== "Gemini - Google Cloud Vertex AI"
    1. 기존 [Google Cloud](https://cloud.google.com/?e=48754805&hl=en) 계정과 프로젝트가 필요합니다.
        * [Google Cloud 프로젝트](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-gcp)를 설정하세요
        * [gcloud CLI](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-local)를 설정하세요
        * terminal에서 `gcloud auth login`을 실행하여 Google Cloud에 인증하세요.
        * [Vertex AI API를 활성화](https://console.cloud.google.com/flows/enableapi?apiid=aiplatform.googleapis.com)하세요.
    2. (`app/`) 내부에 있는 **`.env`** 파일을 열고 다음 코드를 복사하여 붙여넣고 프로젝트 ID와 위치를 업데이트하세요.

        ```env title=".env"
        GOOGLE_GENAI_USE_VERTEXAI=TRUE
        GOOGLE_CLOUD_PROJECT=PASTE_YOUR_ACTUAL_PROJECT_ID
        GOOGLE_CLOUD_LOCATION=us-central1
        ```


## 3. Streaming 앱과 상호작용 {#3.-interact-with-your-streaming-app}

1. **올바른 디렉토리로 이동:**

   agent를 효과적으로 실행하려면 **app 폴더 (`adk-streaming/app`)**에 있는지 확인하세요

2. **Fast API 시작**: 다음 명령어로 CLI 인터페이스를 시작하세요

```console
uvicorn main:app --reload
```

3. **텍스트 모드로 앱 접근:** 앱이 시작되면 terminal에 로컬 URL (예: [http://localhost:8000](http://localhost:8000))이 표시됩니다. 이 링크를 클릭하여 브라우저에서 UI를 열세요.

이제 다음과 같은 UI가 보일 것입니다:

![ADK Streaming app](../assets/adk-streaming-text.png)

`What time is it now?`와 같은 질문을 해보세요. agent는 Google Search를 사용하여 질문에 응답합니다. UI가 agent의 응답을 스트리밍 텍스트로 표시하는 것을 알 수 있습니다. agent가 아직 응답하고 있는 동안에도 언제든지 agent에게 메시지를 보낼 수 있습니다. 이는 ADK Streaming의 양방향 통신 기능을 보여줍니다.

4. **오디오 모드로 앱 접근:** 이제 `Start Audio` 버튼을 클릭하세요. 앱이 오디오 모드로 서버와 재연결되고, UI는 처음에 다음과 같은 대화상자를 보여줍니다:

![ADK Streaming app](../assets/adk-streaming-audio-dialog.png)

`Allow while visiting the site`를 클릭하면 브라우저 상단에 마이크 아이콘이 표시됩니다:

![ADK Streaming app](../assets/adk-streaming-mic.png)

이제 음성으로 agent와 대화할 수 있습니다. `What time is it now?`와 같은 질문을 음성으로 하면 agent도 음성으로 응답하는 것을 들을 수 있습니다. ADK Streaming은 [여러 언어](https://ai.google.dev/gemini-api/docs/live#supported-languages)를 지원하므로 지원되는 언어로도 질문에 응답할 수 있습니다.

5. **콘솔 로그 확인**

Chrome 브라우저를 사용하는 경우 마우스 오른쪽 버튼을 클릭하고 `Inspect`를 선택하여 DevTools를 열세요. `Console`에서 `[CLIENT TO AGENT]`와 `[AGENT TO CLIENT]`와 같은 들어오고 나가는 오디오 데이터를 볼 수 있으며, 이는 브라우저와 서버 간의 오디오 데이터 스트리밍을 나타냅니다.

동시에 앱 서버 콘솔에서 다음과 같은 내용을 볼 수 있습니다:

```
Client #90766266 connected via SSE, audio mode: false
INFO:     127.0.0.1:52692 - "GET /events/90766266?is_audio=false HTTP/1.1" 200 OK
[CLIENT TO AGENT]: hi
INFO:     127.0.0.1:52696 - "POST /send/90766266 HTTP/1.1" 200 OK
[AGENT TO CLIENT]: text/plain: {'mime_type': 'text/plain', 'data': 'Hi'}
[AGENT TO CLIENT]: text/plain: {'mime_type': 'text/plain', 'data': ' there! How can I help you today?\n'}
[AGENT TO CLIENT]: {'turn_complete': True, 'interrupted': None}
```

이러한 콘솔 로그는 자체 스트리밍 애플리케이션을 개발할 때 중요합니다. 많은 경우 브라우저와 서버 간의 통신 실패가 스트리밍 애플리케이션 버그의 주요 원인이 됩니다.

6. **문제 해결 팁**

- **브라우저가 SSH 프록시를 통해 서버에 연결할 수 없는 경우:** 다양한 클라우드 서비스에서 사용되는 SSH 프록시는 SSE와 작동하지 않을 수 있습니다. SSH 프록시 없이 시도해보세요 (예: 로컬 랩톱 사용) 또는 [WebSocket](custom-streaming-ws.md) 버전을 시도해보세요.
- **`gemini-2.0-flash-exp` 모델이 작동하지 않는 경우:** `gemini-2.0-flash-exp` 모델 가용성과 관련하여 앱 서버 콘솔에서 오류가 발생하면 `app/google_search_agent/agent.py`의 6번째 줄에서 `gemini-2.0-flash-live-001`로 교체해보세요.

## 4. Agent 정의

`google_search_agent` 폴더의 agent 정의 코드 `agent.py`는 agent의 로직이 작성되는 곳입니다:


```py
from google.adk.agents import Agent
from google.adk.tools import google_search  # 도구 import

root_agent = Agent(
   name="google_search_agent",
   model="gemini-2.0-flash-exp", # 이 모델이 작동하지 않으면 아래를 시도하세요
   #model="gemini-2.0-flash-live-001",
   description="Google Search를 사용하여 질문에 답하는 Agent입니다.",
   instruction="Google Search 도구를 사용하여 질문에 답하세요.",
   tools=[google_search],
)
```

[Google Search와의 grounding](https://ai.google.dev/gemini-api/docs/grounding?lang=python#configure-search) 기능을 얼마나 쉽게 통합했는지 주목하세요. `Agent` 클래스와 `google_search` 도구는 LLM과의 복잡한 상호작용과 검색 API와의 grounding을 처리하여 agent의 *목적*과 *행동*에 집중할 수 있게 해줍니다.

![intro_components.png](../assets/quickstart-streaming-tool.png)


서버와 클라이언트 아키텍처는 적절한 세션 격리와 리소스 관리로 웹 클라이언트와 AI agent 간의 실시간 양방향 통신을 가능하게 합니다.

## 5. 서버 측 코드 개요 {#5.-server-side-code-overview}

FastAPI 서버는 웹 클라이언트와 AI agent 간의 실시간 통신을 제공합니다.

### 양방향 통신 개요 {#4.-bidi-comm-overview}

#### 클라이언트-에이전트 플로우:
1. **연결 설정** - 클라이언트가 `/events/{user_id}`에 SSE 연결을 열어 세션 생성 및 `active_sessions`에 요청 큐 저장을 트리거
2. **메시지 전송** - 클라이언트가 `mime_type`과 `data`를 포함한 JSON 페이로드로 `/send/{user_id}`에 POST 전송
3. **큐 처리** - 서버가 세션의 `live_request_queue`를 검색하고 `send_content()` 또는 `send_realtime()`을 통해 메시지를 agent에 전달

#### 에이전트-클라이언트 플로우:
1. **이벤트 생성** - Agent가 요청을 처리하고 `live_events` 비동기 생성기를 통해 이벤트 생성
2. **스트림 처리** - `agent_to_client_sse()`가 이벤트를 필터링하고 SSE 호환 JSON으로 포맷
3. **실시간 전달** - 이벤트가 적절한 SSE 헤더와 함께 지속적인 HTTP 연결을 통해 클라이언트로 스트림

#### 세션 관리:
- **사용자별 격리** - 각 사용자는 `active_sessions` 딕셔너리에 저장된 고유 세션을 가짐
- **생명주기 관리** - 세션은 연결 해제 시 적절한 리소스 처분과 함께 자동 정리
- **동시 지원** - 여러 사용자가 동시에 활성 세션을 가질 수 있음

#### 오류 처리:
- **세션 검증** - POST 요청은 처리 전에 세션 존재를 검증
- **스트림 복원력** - SSE 스트림은 예외를 처리하고 자동으로 정리 수행
- **연결 복구** - 클라이언트는 SSE 연결을 재설정하여 재연결 가능

#### 세션 재개:
- **라이브 세션 재개** - 중단된 라이브 대화에 대한 투명한 재연결 활성화
- **핸들 캐싱** - 시스템이 복구를 위해 세션 핸들을 자동으로 캐시
- **신뢰성 향상** - 스트리밍 중 네트워크 불안정에 대한 복원력 개선


### Agent Session Management

The `start_agent_session()` function creates isolated AI agent sessions:

```py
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
    run_config = RunConfig(response_modalities=[modality])
    
    # Optional: Enable session resumption for improved reliability
    # run_config = RunConfig(
    #     response_modalities=[modality],
    #     session_resumption=types.SessionResumptionConfig()
    # )

    # Create a LiveRequestQueue for this session
    live_request_queue = LiveRequestQueue()

    # Start agent session
    live_events = runner.run_live(
        session=session,
        live_request_queue=live_request_queue,
        run_config=run_config,
    )
    return live_events, live_request_queue
```

- **InMemoryRunner Setup** - Creates a runner instance that manages the agent lifecycle in memory, with the app name "ADK Streaming example" and the Google Search agent.

- **Session Creation** - Uses `runner.session_service.create_session()` to establish a unique session per user ID, enabling multiple concurrent users.

- **Response Modality Configuration** - Sets `RunConfig` with either "AUDIO" or "TEXT" modality based on the `is_audio` parameter, determining output format.

- **LiveRequestQueue** - Creates a bidirectional communication channel that queues incoming requests and enables real-time message passing between client and agent.

- **Live Events Stream** - `runner.run_live()` returns an async generator that yields real-time events from the agent, including partial responses, turn completions, and interruptions.

### Server-Sent Events (SSE) Streaming

The `agent_to_client_sse()` function handles real-time streaming from agent to client:

```py
async def agent_to_client_sse(live_events):
    """Agent to client communication via SSE"""
    async for event in live_events:
        # If the turn complete or interrupted, send it
        if event.turn_complete or event.interrupted:
            message = {
                "turn_complete": event.turn_complete,
                "interrupted": event.interrupted,
            }
            yield f"data: {json.dumps(message)}\n\n"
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
                yield f"data: {json.dumps(message)}\n\n"
                print(f"[AGENT TO CLIENT]: audio/pcm: {len(audio_data)} bytes.")
                continue

        # If it's text and a parial text, send it
        if part.text and event.partial:
            message = {
                "mime_type": "text/plain",
                "data": part.text
            }
            yield f"data: {json.dumps(message)}\n\n"
            print(f"[AGENT TO CLIENT]: text/plain: {message}")
```

- **Event Processing Loop** - Iterates through `live_events` async generator, processing each event as it arrives from the agent.

- **Turn Management**  - Detects conversation turn completion or interruption events and sends JSON messages with `turn_complete` and `interrupted` flags to signal conversation state changes.

- **Content Part Extraction** - Extracts the first `Part` from event content, which contains either text or audio data.

- **Audio Streaming**  - Handles PCM audio data by:
  - Detecting `audio/pcm` MIME type in `inline_data`
  - Base64 encoding raw audio bytes for JSON transmission
  - Sending with `mime_type` and `data` fields

- **Text Streaming**  - Processes partial text responses by sending incremental text updates as they're generated, enabling real-time typing effects.

- **SSE Format** - All data is formatted as `data: {json}\n\n` following SSE specification for browser EventSource API compatibility.

### HTTP Endpoints and Routing

#### Root Endpoint
**GET /** - Serves `static/index.html` as the main application interface using FastAPI's `FileResponse`.

#### SSE Events Endpoint

```py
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
        print(f"Client #{user_id} disconnected from SSE")

    async def event_generator():
        try:
            async for data in agent_to_client_sse(live_events):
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
```

**GET /events/{user_id}** - Establishes persistent SSE connection:

- **Parameters** - Takes `user_id` (int) and optional `is_audio` query parameter (defaults to "false")

- **Session Initialization** - Calls `start_agent_session()` and stores the `live_request_queue` in `active_sessions` dict using `user_id` as key

- **StreamingResponse** - Returns `StreamingResponse` with:
  - `event_generator()` async function that wraps `agent_to_client_sse()`
  - MIME type: `text/event-stream` 
  - CORS headers for cross-origin access
  - Cache-control headers to prevent caching

- **Cleanup Logic** - Handles connection termination by closing the request queue and removing from active sessions, with error handling for stream interruptions.

### Session Resumption Configuration

ADK supports live session resumption to improve reliability during streaming conversations. This feature enables automatic reconnection when live connections are interrupted due to network issues.

#### Enabling Session Resumption

To enable session resumption, you need to:

1. **Import the required types**:
```py
from google.genai import types
```

2. **Configure session resumption in RunConfig**:
```py
run_config = RunConfig(
    response_modalities=[modality],
    session_resumption=types.SessionResumptionConfig()
)
```

#### Session Resumption Features

- **Automatic Handle Caching** - The system automatically caches session resumption handles during live conversations
- **Transparent Reconnection** - When connections are interrupted, the system attempts to resume using cached handles
- **Context Preservation** - Conversation context and state are maintained across reconnections
- **Network Resilience** - Provides better user experience during unstable network conditions

#### Implementation Notes

- Session resumption handles are managed internally by the ADK framework
- No additional client-side code changes are required
- The feature is particularly beneficial for long-running streaming conversations
- Connection interruptions become less disruptive to the user experience

#### Troubleshooting

If you encounter errors with session resumption:

1. **Check model compatibility** - Ensure you're using a model that supports session resumption
2. **API limitations** - Some session resumption features may not be available in all API versions
3. **Remove session resumption** - If issues persist, you can disable session resumption by removing the `session_resumption` parameter from `RunConfig`

#### Message Sending Endpoint

```py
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
        print(f"[CLIENT TO AGENT]: audio/pcm: {len(decoded_data)} bytes")
    else:
        return {"error": f"Mime type not supported: {mime_type}"}

    return {"status": "sent"}
```

**POST /send/{user_id}** - Receives client messages:

- **Session Lookup** - Retrieves `live_request_queue` from `active_sessions` or returns error if session doesn't exist

- **Message Processing** - Parses JSON with `mime_type` and `data` fields:
  - **Text Messages** - Creates `Content` with `Part.from_text()` and sends via `send_content()`
  - **Audio Messages** - Base64 decodes PCM data and sends via `send_realtime()` with `Blob`

- **Error Handling** - Returns appropriate error responses for unsupported MIME types or missing sessions.


## 6. Client side code overview {#6.-client-side-code-overview}

The client-side consists of a web interface with real-time communication and audio capabilities:

### HTML Interface (`static/index.html`)

```html
<!doctype html>
<html>
  <head>
    <title>ADK Streaming Test (Audio)</title>
    <script src="/static/js/app.js" type="module"></script>
  </head>

  <body>
    <h1>ADK Streaming Test</h1>
    <div
      id="messages"
      style="height: 300px; overflow-y: auto; border: 1px solid black"></div>
    <br />

    <form id="messageForm">
      <label for="message">Message:</label>
      <input type="text" id="message" name="message" />
      <button type="submit" id="sendButton" disabled>Send</button>
      <button type="button" id="startAudioButton">Start Audio</button>
    </form>
  </body>

</html>
```

Simple web interface with:
- **Messages Display** - Scrollable div for conversation history
- **Text Input Form** - Input field and send button for text messages
- **Audio Control** - Button to enable audio mode and microphone access

### Main Application Logic (`static/js/app.js`)

#### Session Management (`app.js`)

```js
const sessionId = Math.random().toString().substring(10);
const sse_url =
  "http://" + window.location.host + "/events/" + sessionId;
const send_url =
  "http://" + window.location.host + "/send/" + sessionId;
let is_audio = false;
```

- **Random Session ID** - Generates unique session ID for each browser instance
- **URL Construction** - Builds SSE and send endpoints with session ID
- **Audio Mode Flag** - Tracks whether audio mode is enabled

#### Server-Sent Events Connection (`app.js`)
**connectSSE()** function handles real-time server communication:

```js
// SSE handlers
function connectSSE() {
  // Connect to SSE endpoint
  eventSource = new EventSource(sse_url + "?is_audio=" + is_audio);

  // Handle connection open
  eventSource.onopen = function () {
    // Connection opened messages
    console.log("SSE connection opened.");
    document.getElementById("messages").textContent = "Connection opened";

    // Enable the Send button
    document.getElementById("sendButton").disabled = false;
    addSubmitHandler();
  };

  // Handle incoming messages
  eventSource.onmessage = function (event) {
    ...
  };

  // Handle connection close
  eventSource.onerror = function (event) {
    console.log("SSE connection error or closed.");
    document.getElementById("sendButton").disabled = true;
    document.getElementById("messages").textContent = "Connection closed";
    eventSource.close();
    setTimeout(function () {
      console.log("Reconnecting...");
      connectSSE();
    }, 5000);
  };
}
```

- **EventSource Setup** - Creates SSE connection with audio mode parameter
- **Connection Handlers**:
  - **onopen** - Enables send button and form submission when connected
  - **onmessage** - Processes incoming messages from agent
  - **onerror** - Handles disconnections with auto-reconnect after 5 seconds

#### Message Processing (`app.js`)
Handles different message types from server:

```js
  // Handle incoming messages
  eventSource.onmessage = function (event) {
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
```

- **Turn Management** - Detects `turn_complete` to reset message state
- **Audio Playback** - Decodes Base64 PCM data and sends to audio worklet
- **Text Display** - Creates new message elements and appends partial text updates for real-time typing effect

#### Message Sending (`app.js`)
**sendMessage()** function sends data to server:

```js
async function sendMessage(message) {
  try {
    const response = await fetch(send_url, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(message)
    });
    
    if (!response.ok) {
      console.error('Failed to send message:', response.statusText);
    }
  } catch (error) {
    console.error('Error sending message:', error);
  }
}
```

- **HTTP POST** - Sends JSON payload to `/send/{session_id}` endpoint
- **Error Handling** - Logs failed requests and network errors
- **Message Format** - Standardized `{mime_type, data}` structure

### Audio Player (`static/js/audio-player.js`)

**startAudioPlayerWorklet()** function:

- **AudioContext Setup** - Creates context with 24kHz sample rate for playback
- **Worklet Loading** - Loads PCM player processor for audio handling
- **Audio Pipeline** - Connects worklet node to audio destination (speakers)

### Audio Recorder (`static/js/audio-recorder.js`)

**startAudioRecorderWorklet()** function:

- **AudioContext Setup** - Creates context with 16kHz sample rate for recording
- **Microphone Access** - Requests user media permissions for audio input
- **Audio Processing** - Connects microphone to recorder worklet
- **Data Conversion** - Converts Float32 samples to 16-bit PCM format

### Audio Worklet Processors

#### PCM Player Processor (`static/js/pcm-player-processor.js`)
**PCMPlayerProcessor** class handles audio playback:

- **Ring Buffer** - Circular buffer for 180 seconds of 24kHz audio
- **Data Ingestion** - Converts Int16 to Float32 and stores in buffer
- **Playback Loop** - Continuously reads from buffer to output channels
- **Overflow Handling** - Overwrites oldest samples when buffer is full

#### PCM Recorder Processor (`static/js/pcm-recorder-processor.js`)
**PCMProcessor** class captures microphone input:

- **Audio Input** - Processes incoming audio frames
- **Data Transfer** - Copies Float32 samples and posts to main thread via message port

#### Mode Switching:
- **Audio Activation** - "Start Audio" button enables microphone and reconnects SSE with audio flag
- **Seamless Transition** - Closes existing connection and establishes new audio-enabled session

The client architecture enables seamless real-time communication with both text and audio modalities, using modern web APIs for professional-grade audio processing.

## 요약

이 애플리케이션은 다음 주요 기능을 가진 완전한 실시간 AI agent 시스템을 보여줍니다:

**아키텍처 하이라이트**:
- **실시간**: 부분 텍스트 업데이트와 연속 오디오를 통한 스트리밍 응답
- **견고함**: 포괄적인 오류 처리 및 자동 복구 메커니즘
- **현대적**: 최신 웹 표준 사용 (AudioWorklet, SSE, ES6 모듈)

이 시스템은 실시간 상호작용, 웹 검색 기능 및 멀티미디어 통신이 필요한 정교한 AI 애플리케이션을 구축하기 위한 기반을 제공합니다.

### 프로덕션을 위한 다음 단계

이 시스템을 프로덕션 환경에 배포하려면 다음 개선사항을 구현하는 것을 고려하세요:

#### 보안
- **인증**: 랜덤 세션 ID를 적절한 사용자 인증으로 교체
- **API Key 보안**: 환경 변수 또는 비밀 관리 서비스 사용
- **HTTPS**: 모든 통신에 TLS 암호화 강제
- **속도 제한**: 남용 방지 및 API 비용 제어

#### 확장성
- **영구 저장소**: 메모리 내 세션을 영구 세션으로 교체
- **로드 밸런싱**: 공유 세션 상태로 여러 서버 인스턴스 지원
- **오디오 최적화**: 대역폭 사용량 감소를 위한 압축 구현

#### 모니터링
- **오류 추적**: 시스템 장애에 대한 모니터링 및 알림
- **API 비용 모니터링**: 예산 초과 방지를 위한 Google Search 및 Gemini 사용량 추적
- **성능 메트릭**: 응답 시간 및 오디오 지연 시간 모니터링

#### 인프라
- **컨테이너화**: Cloud Run 또는 Agent Engine과 함께 일관된 배포를 위한 Docker로 패키징
- **헬스 체크**: 가동 시간 추적을 위한 엔드포인트 모니터링 구현
