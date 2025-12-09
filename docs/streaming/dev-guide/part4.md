# Part 4: Understanding RunConfig

## 요약

이 문서는 ADK의 `RunConfig`를 통해 스트리밍 세션을 구성하는 방법을 포괄적으로 다룹니다.
프로덕션 수준의 스트리밍 애플리케이션을 구축하는 데 필요한 모든 구성 옵션과 모범 사례를 제공합니다.
### 주요 내용

**Response Modalities (응답 모달리티)**
- TEXT 또는 AUDIO 중 하나만 선택 가능 (세션당 단일 모달리티)
- 기본 동작: `response_modalities`가 지정되지 않으면 ADK가 자동으로 `["AUDIO"]`로 설정
- Native Audio 모델은 AUDIO 모달리티 필수
- 응답 모달리티는 모델 출력만 영향을 미침 (입력은 항상 텍스트, 음성, 비디오 전송 가능)

**StreamingMode: BIDI vs SSE**
- **BIDI**: WebSocket 기반 양방향 통신, Live API 사용, 실시간 오디오/비디오 기능 지원
- **SSE**: HTTP 스트리밍 기반 단방향 통신, 표준 Gemini API 사용, 텍스트 기반 상호작용에 적합
- BIDI는 인터럽션, 실시간 오디오 스트리밍, 즉각적인 턴 제어 지원
- SSE는 더 큰 컨텍스트 윈도우(최대 2M 토큰)와 표준 API 속도 제한 제공

**ADK Session vs Live API Session**
- **ADK Session**: SessionService가 관리하는 영구 대화 저장소, 여러 `run_live()` 호출과 앱 재시작을 통해 지속됨
- **Live API Session**: Live API 백엔드가 관리하는 일시적 스트리밍 컨텍스트, `run_live()` 이벤트 루프 실행 중에만 유지됨
- ADK Session은 대화 연속성을 보장하고, Live API Session은 실제 스트리밍을 처리

**Session Resumption (세션 재개)**
- Live API의 ~10분 연결 타임아웃을 극복하기 위한 기능
- ADK가 자동으로 재연결 로직 처리 (재연결 코드 작성 불필요)
- 여러 WebSocket 연결에 걸쳐 세션 컨텍스트 유지
- 프로덕션 애플리케이션에서 기본적으로 활성화 권장

**Context Window Compression (컨텍스트 윈도우 압축)**
- 세션 지속 시간 제한과 토큰 제한을 동시에 해결
- 활성화 시 세션 지속 시간이 무제한으로 확장 (15분/2분/10분 제한 제거)
- 슬라이딩 윈도우 접근 방식으로 이전 대화 기록 압축/요약
- 최근 컨텍스트는 전체 세부사항 유지, 오래된 부분은 요약됨

**Concurrent Session Quotas (동시 세션 할당량)**
- **Gemini Live API**: Tier 기반 (Tier 1: 50개, Tier 2+: 1,000개 동시 세션)
- **Vertex AI Live API**: 프로젝트 기반 (최대 1,000개 동시 세션, 분당 10개 연결 생성 제한)
- 할당량 관리 아키텍처 패턴: Direct Mapping (간단한 1:1 매핑) 또는 Session Pooling with Queueing (대기열 기반)

**기타 제어 옵션**
- `max_llm_calls`: LLM 호출 수 제한 (BIDI 스트리밍에는 적용되지 않음)
- `save_live_blob`: 오디오/비디오 스트림 영구 저장 (디버깅, 규정 준수용)
- `custom_metadata`: 이벤트에 메타데이터 첨부 (분석, 디버깅, 라우팅용)
- `support_cfc`: Compositional Function Calling 활성화 (실험적, Gemini 2.x 모델만)

### 학습 목표

이 파트를 완료하면 다음을 수행할 수 있습니다:
- Response modalities의 제약사항을 이해하고 적절히 구성
- BIDI와 SSE 스트리밍 모드의 차이를 이해하고 사용 사례에 맞게 선택
- ADK Session과 Live API Session의 관계를 이해하고 대화 연속성 관리
- Session resumption을 활성화하여 연결 타임아웃 자동 처리
- Context window compression을 구성하여 무제한 세션 지속 시간 활성화
- 플랫폼별 동시 세션 할당량을 이해하고 아키텍처 패턴 구현
- 비용 제어 및 오디오 영구 저장 옵션 구성
- 프로덕션 모니터링을 위한 메타데이터 활용

---

Part 3에서는 `run_live()`의 이벤트를 처리하여 모델 응답, 도구 호출 및 스트리밍 업데이트를 처리하는 방법을 배웠습니다.
이 파트에서는 `RunConfig`를 통해 이러한 스트리밍 세션을 구성하는 방법을 보여줍니다—응답 형식 제어, 세션 생명주기 관리, 프로덕션 제약 조건 적용.
**학습 내용**: 이 파트는 response modalities와 그 제약사항을 다루고, BIDI와 SSE 스트리밍 모드의 차이를 탐구하며, ADK Session과 Live API session의 관계를 검토하고, session resumption과 context window compression으로 세션 지속 시간을 관리하는 방법을 보여줍니다.
동시 세션 할당량 처리, 할당량 관리를 위한 아키텍처 패턴 구현, `max_llm_calls` 및 오디오 영구 저장 옵션을 통한 비용 제어 구성, 프로덕션 모니터링을 위한 실시간 토큰 사용량 추적(v1.18.0의 새로운 기능)을 이해하게 됩니다.
RunConfig를 숙달하면 기능의 풍부함과 운영 제약 조건의 균형을 맞춘 프로덕션 준비 스트리밍 애플리케이션을 구축할 수 있습니다.
!!! note "더 알아보기"

    오디오/비디오 관련 `RunConfig` 구성에 대한 자세한 정보는 [Part 5: Audio, Image and Video in Live API](part5.md)를 참조하세요.
## RunConfig 매개변수 빠른 참조

이 표는 이 파트에서 다루는 모든 RunConfig 매개변수에 대한 빠른 참조를 제공합니다:

| Parameter | Type | Purpose | Platform Support | Reference |
|-----------|------|---------|------------------|-----------|
| **response_modalities** | list[str] | Control output format (TEXT or AUDIO) | Both | [Details](#response-modalities) |
| **streaming_mode** | StreamingMode | Choose BIDI or SSE mode | Both | [Details](#streamingmode-bidi-or-sse) |
| **session_resumption** | SessionResumptionConfig | Enable automatic reconnection | Both | [Details](#live-api-session-resumption) |
| **context_window_compression** | ContextWindowCompressionConfig | Unlimited session duration | Both | [Details](#live-api-context-window-compression) |
| **max_llm_calls** | int | Limit total LLM calls per session | Both | [Details](#max_llm_calls) |
| **save_live_blob** | bool | Persist audio/video streams | Both | [Details](#save_live_blob) |
| **custom_metadata** | dict[str, Any] | Attach metadata to invocation events | Both | [Details](#custom_metadata) |
| **support_cfc** | bool | Enable compositional function calling | Gemini (2.x models only) | [Details](#support_cfc-experimental) |
| **speech_config** | SpeechConfig | Voice and language configuration | Both | [Part 5: Voice Configuration](part5.md#voice-configuration-speech-config) |
| **input_audio_transcription** | AudioTranscriptionConfig | Transcribe user speech | Both | [Part 5: Audio Transcription](part5.md#audio-transcription) |
| **output_audio_transcription** | AudioTranscriptionConfig | Transcribe model speech | Both | [Part 5: Audio Transcription](part5.md#audio-transcription) |
| **realtime_input_config** | RealtimeInputConfig | VAD configuration | Both | [Part 5: Voice Activity Detection](part5.md#voice-activity-detection-vad) |
| **proactivity** | ProactivityConfig | Enable proactive audio | Gemini (native audio only) | [Part 5: Proactivity and Affective Dialog](part5.md#proactivity-and-affective-dialog) |
| **enable_affective_dialog** | bool | Emotional adaptation | Gemini (native audio only) | [Part 5: Proactivity and Affective Dialog](part5.md#proactivity-and-affective-dialog) |

!!! note "출처 참조"

    [`run_config.py`](https://github.com/google/adk-python/blob/main/src/google/adk/agents/run_config.py)

**플랫폼 지원 범례:**

- **Both**: Gemini Live API와 Vertex AI Live API 모두에서 지원됨
- **Gemini**: Gemini Live API에서만 지원됨
- **Model-specific**: 특정 모델 아키텍처 필요 (예: native audio)

**Import 경로:**

위 표에서 참조하는 모든 구성 타입 클래스는 `google.genai.types`에서 import됩니다:

```python
from google.genai import types
from google.adk.agents.run_config import RunConfig, StreamingMode

# Configuration types are accessed via types module
run_config = RunConfig(
    session_resumption=types.SessionResumptionConfig(),
    context_window_compression=types.ContextWindowCompressionConfig(...),
    speech_config=types.SpeechConfig(...),
    # etc.
)
```

`RunConfig` 클래스 자체와 `StreamingMode` enum은 `google.adk.agents.run_config`에서 import됩니다.
## Response Modalities

Response modalities는 모델이 출력을 생성하는 방식을 제어합니다—텍스트 또는 오디오로.
Gemini Live API와 Vertex AI Live API 모두 동일한 제한이 있습니다: 세션당 하나의 response modality만 사용 가능합니다.
**Configuration:**

```python
# Phase 2: Session initialization - RunConfig determines streaming behavior

# Default behavior: ADK automatically sets response_modalities to ["AUDIO"]
# when not specified (required by native audio models)
run_config = RunConfig(
    streaming_mode=StreamingMode.BIDI  # Bidirectional WebSocket communication
)

# The above is equivalent to:
run_config = RunConfig(
    response_modalities=["AUDIO"],  # Automatically set by ADK in run_live()
    streaming_mode=StreamingMode.BIDI  # Bidirectional WebSocket communication
)

# ✅ CORRECT: Text-only responses
run_config = RunConfig(
    response_modalities=["TEXT"],  # Model responds with text only
    streaming_mode=StreamingMode.BIDI  # Still uses bidirectional streaming
)

# ✅ CORRECT: Audio-only responses (explicit)
run_config = RunConfig(
    response_modalities=["AUDIO"],  # Model responds with audio only
    streaming_mode=StreamingMode.BIDI  # Bidirectional WebSocket communication
)
```

Gemini Live API와 Vertex AI Live API 모두 세션을 단일 response modality로 제한합니다.
둘 다 사용하려고 하면 API 오류가 발생합니다:

```python
# ❌ 잘못됨: 두 모달리티 모두 지원되지 않음
run_config = RunConfig(
    response_modalities=["TEXT", "AUDIO"],  # 오류: 둘 다 사용할 수 없음
    streaming_mode=StreamingMode.BIDI
)
# Live API 오류: "Only one response modality is supported per session"
```

**기본 동작:**

`response_modalities`가 지정되지 않으면, ADK의 `run_live()` 메서드는 native audio 모델이 명시적인 response modality를 요구하기 때문에 자동으로 `["AUDIO"]`로 설정합니다.
필요한 경우 `response_modalities=["TEXT"]`를 명시적으로 설정하여 이를 재정의할 수 있습니다.
**주요 제약사항:**

- You must choose either `TEXT` or `AUDIO` at session start.
**Cannot switch between modalities mid-session**
- You must choose `AUDIO` for [Native Audio models](part5.md#understanding-audio-model-architectures).
If you want to receive both audio and text responses from native audio models, use the Audio Transcript feature which provides text transcripts of the audio output.
See [Audio Transcription](part5.md#audio-transcription) for details
- Response modality only affects model output—**you can always send text, voice, or video input (if the model supports those input modalities)** regardless of the chosen response modality

## StreamingMode: BIDI 또는 SSE

ADK는 서로 다른 API 엔드포인트와 프로토콜을 사용하는 두 가지 스트리밍 모드를 지원합니다:

- `StreamingMode.BIDI`: ADK가 WebSocket을 사용하여 **Live API**에 연결 (`live.connect()`를 통한 양방향 스트리밍 엔드포인트)
- `StreamingMode.SSE`: ADK가 HTTP 스트리밍을 사용하여 **표준 Gemini API**에 연결 (`generate_content_async()`를 통한 단일/스트리밍 엔드포인트)

"Live API"는 특히 양방향 WebSocket 엔드포인트(`live.connect()`)를 의미하며, "Gemini API" 또는 "standard Gemini API"는 전통적인 HTTP 기반 엔드포인트(`generate_content()` / `generate_content_async()`)를 의미합니다.
둘 다 더 넓은 Gemini API 플랫폼의 일부이지만 서로 다른 프로토콜과 기능을 사용합니다.
**참고:** 이러한 모드는 **ADK-to-Gemini API 통신 프로토콜**을 의미하며, 애플리케이션의 클라이언트 대면 아키텍처를 의미하지 않습니다.
두 모드 모두로 클라이언트를 위한 WebSocket 서버, REST API, SSE 엔드포인트 또는 기타 아키텍처를 구축할 수 있습니다.
이 가이드는 실시간 오디오/비디오 상호작용 및 Live API 기능에 필요한 `StreamingMode.BIDI`에 중점을 둡니다.
그러나 사용 사례에 맞는 접근 방식을 선택하기 위해 BIDI와 SSE 모드의 차이를 이해하는 것이 좋습니다.
**Configuration:**

```python
from google.adk.agents.run_config import RunConfig, StreamingMode

# BIDI streaming for real-time audio/video
run_config = RunConfig(
    streaming_mode=StreamingMode.BIDI,
    response_modalities=["AUDIO"]  # Supports audio/video modalities
)

# SSE streaming for text-based interactions
run_config = RunConfig(
    streaming_mode=StreamingMode.SSE,
    response_modalities=["TEXT"]  # Text-only modality
)
```

### 프로토콜 및 구현 차이

두 스트리밍 모드는 통신 패턴과 기능에서 근본적으로 다릅니다.
BIDI 모드는 모델 응답을 받는 동안 새로운 입력을 보낼 수 있는 진정한 양방향 통신을 가능하게 하는 반면, SSE 모드는 완전한 요청을 보내고 응답을 스트림으로 받는 전통적인 요청-응답 패턴을 따릅니다.
**StreamingMode.BIDI - Bidirectional WebSocket Communication:**

BIDI mode establishes a persistent WebSocket connection that allows simultaneous sending and receiving.
This enables real-time features like interruptions, live audio streaming, and immediate turn-taking:

```mermaid
sequenceDiagram
    participant App as Your Application
    participant ADK as ADK
    participant Queue as LiveRequestQueue
    participant Gemini as Gemini Live API

    Note over ADK,Gemini: Protocol: WebSocket

    App->>ADK: runner.run_live(run_config)
    ADK->>Gemini: live.connect() - WebSocket
    activate Gemini

    Note over ADK,Queue: Can send while receiving

    App->>Queue: send_content(text)
    Queue->>Gemini: → Content (via WebSocket)
    App->>Queue: send_realtime(audio)
    Queue->>Gemini: → Audio blob (via WebSocket)

    Gemini-->>ADK: ← Partial response (partial=True)
    ADK-->>App: ← Event: partial text/audio
    Gemini-->>ADK: ← Partial response (partial=True)
    ADK-->>App: ← Event: partial text/audio

    App->>Queue: send_content(interrupt)
    Queue->>Gemini: → New content

    Gemini-->>ADK: ← turn_complete=True
    ADK-->>App: ← Event: turn complete

    deactivate Gemini

    Note over ADK,Gemini: Turn Detection: turn_complete flag
```

**StreamingMode.SSE - Unidirectional HTTP Streaming:**

SSE (Server-Sent Events) mode uses HTTP streaming where you send a complete request upfront, then receive the response as a stream of chunks.
This is a simpler, more traditional pattern suitable for text-based chat applications:

```mermaid
sequenceDiagram
    participant App as Your Application
    participant ADK as ADK
    participant Gemini as Gemini API

    Note over ADK,Gemini: Protocol: HTTP

    App->>ADK: runner.run(run_config)
    ADK->>Gemini: generate_content_stream() - HTTP
    activate Gemini

    Note over ADK,Gemini: Request sent completely, then stream response

    Gemini-->>ADK: ← Partial chunk (partial=True)
    ADK-->>App: ← Event: partial text
    Gemini-->>ADK: ← Partial chunk (partial=True)
    ADK-->>App: ← Event: partial text
    Gemini-->>ADK: ← Partial chunk (partial=True)
    ADK-->>App: ← Event: partial text

    Gemini-->>ADK: ← Final chunk (finish_reason=STOP)
    ADK-->>App: ← Event: complete response

    deactivate Gemini

    Note over ADK,Gemini: Turn Detection: finish_reason
```

### 각 모드를 사용해야 하는 경우

BIDI와 SSE 중 선택은 애플리케이션 요구사항과 지원해야 하는 상호작용 패턴에 따라 다릅니다.
선택에 도움이 되는 실용적인 가이드입니다:

**BIDI를 사용해야 하는 경우:**

- 실시간 상호작용이 있는 음성/비디오 애플리케이션 구축
- 양방향 통신 필요 (수신 중 전송)
- Live API 기능 필요 (오디오 전사, VAD, proactivity, affective dialog)
- 인터럽션 및 자연스러운 턴 제어 지원 (참조: [Part 3: Handling Interrupted Flag](part3.md#handling-interrupted-flag))
- 라이브 스트리밍 도구 또는 실시간 데이터 피드 구현
- 동시 세션 할당량 계획 가능 (플랫폼/tier에 따라 50-1,000개 세션)

**SSE를 사용해야 하는 경우:**

- 텍스트 기반 채팅 애플리케이션 구축
- 표준 요청/응답 상호작용 패턴
- Live API 지원이 없는 모델 사용 (예: Gemini 1.5 Pro, Gemini 1.5 Flash)
- WebSocket 요구사항 없이 더 간단한 배포
- 더 큰 컨텍스트 윈도우 필요 (Gemini 1.5는 최대 2M 토큰 지원)
- 동시 세션 할당량보다 표준 API 속도 제한(RPM/TPM) 선호

!!! note "스트리밍 모드 및 모델 호환성"
    SSE 모드는 HTTP 스트리밍을 통해 표준 Gemini API(`generate_content_async`)를 사용하는 반면, BIDI 모드는 WebSocket을 통해 Live API(`live.connect()`)를 사용합니다.
Gemini 1.5 모델(Pro, Flash)은 Live API 프로토콜을 지원하지 않으므로 SSE 모드와 함께 사용해야 합니다.
Gemini 2.0/2.5 Live 모델은 두 프로토콜을 모두 지원하지만 실시간 오디오/비디오 기능에 액세스하기 위해 일반적으로 BIDI 모드와 함께 사용됩니다.
### SSE를 통해 액세스하는 표준 Gemini 모델 (1.5 시리즈)

이 가이드는 Gemini 2.0 Live 모델을 사용한 Bidi-streaming에 중점을 두지만, ADK는 SSE 스트리밍을 통해 Gemini 1.5 모델 제품군도 지원합니다.
이러한 모델은 다른 트레이드오프를 제공합니다—더 큰 컨텍스트 윈도우와 검증된 안정성, 하지만 실시간 오디오/비디오 기능은 없습니다.
SSE를 통해 액세스할 때 1.5 시리즈가 지원하는 내용은 다음과 같습니다:

**Models:**

- `gemini-1.5-pro`
- `gemini-1.5-flash`

**Supported:**

- ✅ Text input/output (`response_modalities=["TEXT"]`)
- ✅ SSE streaming (`StreamingMode.SSE`)
- ✅ Function calling with automatic execution
- ✅ Large context windows (up to 2M tokens for 1.5-pro)

**Not Supported:**

- ❌ Live audio features (audio I/O, transcription, VAD)
- ❌ Bidi-streaming via `run_live()`
- ❌ Proactivity and affective dialog
- ❌ Video input

## Live API 연결 및 세션 이해

ADK Bidi-streaming 애플리케이션을 구축할 때, ADK가 자체와 Live API 백엔드 간의 통신 계층을 관리하는 방식을 이해하는 것이 필수적입니다.
이 섹션은 **connections** (ADK가 Live API에 설정하는 WebSocket 전송 링크)와 **sessions** (Live API가 유지하는 논리적 대화 컨텍스트) 간의 근본적인 차이를 탐구합니다.
전통적인 요청-응답 API와 달리, Bidi-streaming 아키텍처는 고유한 제약 조건을 도입합니다: 연결 타임아웃, 모달리티에 따라 다른 세션 지속 시간 제한(오디오 전용 vs 오디오+비디오), 유한한 컨텍스트 윈도우, 그리고 Gemini Live API와 Vertex AI Live API 간에 다른 동시 세션 할당량.
### ADK `Session` vs Live API Session

**ADK `Session`**과 **Live API session**의 차이를 이해하는 것은 ADK Bidi-streaming으로 안정적인 스트리밍 애플리케이션을 구축하는 데 중요합니다.
**ADK `Session`** (SessionService가 관리):
- 대화 기록, 이벤트 및 상태를 위한 영구 대화 저장소, `SessionService.create_session()`을 통해 생성됨
- 저장소 옵션: 메모리 내, 데이터베이스(PostgreSQL/MySQL/SQLite) 또는 Vertex AI
- 여러 `run_live()` 호출과 애플리케이션 재시작을 통해 지속됨 (영구 `SessionService` 사용 시)

**Live API session** (Live API 백엔드가 관리):
- `run_live()` 이벤트 루프가 실행되는 동안 Live API가 유지하며, `LiveRequestQueue.close()`를 호출하여 스트리밍이 종료되면 소멸됨
- 플랫폼 지속 시간 제한의 대상이며, session resumption 핸들을 사용하여 여러 연결에 걸쳐 재개될 수 있음 (아래 [How ADK Manages Session Resumption](#how-adk-manages-session-resumption) 참조)

**함께 작동하는 방식:**

1.
**When `run_live()` is called:**
   - Retrieves the ADK `Session` from `SessionService`
   - Initializes the Live API session with conversation history from `session.events`
   - Streams events bidirectionally with the Live API backend
   - Updates the ADK `Session` with new events as they occur
2.
**When `run_live()` ends**
   - The Live API session terminates
   - The ADK `Session` persists
3.
**When `run_live()` is called again** or **the application is restarted**:
    - ADK loads the history from the ADK `Session`
    - Creates a new Live API session with that context

요약하면, ADK `Session`은 영구적이고 장기적인 대화 저장소를 제공하는 반면, Live API session은 일시적인 스트리밍 컨텍스트입니다.
이 분리는 프로덕션 애플리케이션이 네트워크 중단, 애플리케이션 재시작 및 여러 스트리밍 세션에 걸쳐 대화 연속성을 유지할 수 있게 합니다.
다음 다이어그램은 ADK Session 지속성과 일시적인 Live API session 컨텍스트 간의 관계를 보여주며, 여러 `run_live()` 호출에 걸쳐 대화 기록이 유지되는 방식을 보여줍니다:

```mermaid
sequenceDiagram
    participant App as Your Application
    participant SS as SessionService
    participant ADK_Session as ADK Session<br/>(Persistent Storage)
    participant ADK as ADK (run_live)
    participant LiveSession as Live API Session<br/>(Ephemeral)

    Note over App,LiveSession: First run_live() call

    App->>SS: get_session(user_id, session_id)
    SS->>ADK_Session: Load session data
    ADK_Session-->>SS: Session with events history
    SS-->>App: Session object

    App->>ADK: runner.run_live(...)
    ADK->>LiveSession: Initialize with history from ADK Session
    activate LiveSession

    Note over ADK,LiveSession: Bidirectional streaming...

    ADK->>ADK_Session: Update with new events

    App->>ADK: queue.close()
    ADK->>LiveSession: Terminate
    deactivate LiveSession
    Note over LiveSession: Live API session destroyed
    Note over ADK_Session: ADK Session persists

    Note over App,LiveSession: Second run_live() call (or after restart)

    App->>SS: get_session(user_id, session_id)
    SS->>ADK_Session: Load session data
    ADK_Session-->>SS: Session with events history
    SS-->>App: Session object (with previous history)

    App->>ADK: runner.run_live(...)
    ADK->>LiveSession: Initialize new session with full history
    activate LiveSession

    Note over ADK,LiveSession: Bidirectional streaming continues...
```

**핵심 인사이트:**

- ADK Session은 여러 `run_live()` 호출과 앱 재시작을 통해 지속됨
- Live API session은 일시적임 - 스트리밍 세션마다 생성되고 소멸됨
- 대화 연속성은 ADK Session의 영구 저장소를 통해 유지됨
- SessionService가 지속성 계층을 관리함 (메모리 내, 데이터베이스 또는 Vertex AI)

이제 ADK `Session` 객체와 Live API session의 차이를 이해했으므로, 실시간 양방향 스트리밍을 지원하는 백엔드 인프라인 Live API 연결 및 세션에 집중하겠습니다.
### Live API 연결 및 세션

Live API 수준에서 **connections**와 **sessions**의 차이를 이해하는 것은 안정적인 ADK Bidi-streaming 애플리케이션을 구축하는 데 중요합니다.
**Connection**: ADK와 Live API 서버 간의 물리적 WebSocket 링크입니다.
이것은 양방향 스트리밍 데이터를 전달하는 네트워크 전송 계층입니다.
**Session**: Live API가 유지하는 논리적 대화 컨텍스트로, 대화 기록, 도구 호출 상태 및 모델 컨텍스트를 포함합니다.
세션은 여러 연결에 걸쳐 있을 수 있습니다.
| **Aspect** | **Connection** | **Session** |
|--------|-----------|---------|
| **What is it?** | WebSocket network connection | Logical conversation context |
| **Scope** | Transport layer | Application layer |
| **Can span?** | Single network link | Multiple connections via resumption |
| **Failure impact** | Network error or timeout | Lost conversation history |

#### 플랫폼별 Live API 연결 및 세션 제한

각 플랫폼의 제약 조건을 이해하는 것은 프로덕션 계획에 중요합니다.
Gemini Live API와 Vertex AI Live API는 대화가 얼마나 오래 실행될 수 있고 동시에 얼마나 많은 사용자가 연결할 수 있는지에 영향을 미치는 서로 다른 제한이 있습니다.
가장 중요한 구분은 **connection duration** (단일 WebSocket 연결이 열려 있는 시간)과 **session duration** (논리적 대화가 계속될 수 있는 시간) 사이입니다.
| Constraint Type | Gemini Live API<br>(Google AI Studio) | Vertex AI Live API<br>(Google Cloud) | Notes |
|----------------|---------------------------------------|--------------------------------------|-------|
| **Connection duration** | ~10 minutes | Not documented separately | Each Gemini WebSocket connection auto-terminates; ADK reconnects transparently with session resumption |
| **Session Duration (Audio-only)** | 15 minutes | 10 minutes | Maximum session duration without context window compression.
Both platforms: unlimited with context window compression enabled |
| **Session Duration (Audio + video)** | 2 minutes | 10 minutes | Gemini has shorter limit for video; Vertex treats all sessions equally.
Both platforms: unlimited with context window compression enabled |
| **Concurrent sessions** | 50 (Tier 1)<br>1,000 (Tier 2+) | Up to 1,000 | Gemini limits vary by API tier; Vertex limit is per Google Cloud project |

!!! note "출처 참조"

    - [Gemini Live API Capabilities Guide](https://ai.google.dev/gemini-api/docs/live-guide)
    - [Gemini API Quotas](https://ai.google.dev/gemini-api/docs/quota)
    - [Vertex AI Streamed Conversations](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api/streamed-conversations)

## Live API Session Resumption

기본적으로 Live API는 연결 지속 시간을 약 10분으로 제한합니다—각 WebSocket 연결은 이 시간 후 자동으로 닫힙니다.
이 제한을 극복하고 더 긴 대화를 가능하게 하기 위해, **Live API는 [Session Resumption](https://ai.google.dev/gemini-api/docs/live#session-resumption)**을 제공하며, 이는 여러 연결에 걸쳐 세션을 투명하게 마이그레이션하는 기능입니다.
활성화되면 Live API는 동일한 세션 컨텍스트에 재연결할 수 있게 하는 resumption 핸들을 생성하여 전체 대화 기록과 상태를 보존합니다.
**ADK는 이를 완전히 자동화합니다**: RunConfig에서 session resumption을 활성화하면, ADK는 모든 재연결 로직을 자동으로 처리합니다—연결 종료 감지, resumption 핸들 캐싱, 백그라운드에서 원활한 재연결.
재연결 코드를 작성할 필요가 없습니다.
세션은 10분 연결 제한을 넘어 원활하게 계속되며, 연결 타임아웃, 네트워크 중단 및 계획된 재연결을 자동으로 처리합니다.
### ADK 재연결 관리 범위

ADK는 **ADK-to-Live API 연결** (ADK와 Gemini/Vertex Live API 백엔드 간의 WebSocket)을 관리합니다.
이것은 애플리케이션 코드에 투명합니다.
**애플리케이션은 다음을 계속 담당합니다:**

- 애플리케이션에 대한 클라이언트 연결 관리 (예: 사용자의 WebSocket에서 FastAPI 서버로)
- 필요한 경우 클라이언트 측 재연결 로직 구현
- 클라이언트와 애플리케이션 간의 네트워크 장애 처리

ADK가 Live API에 재연결할 때, 애플리케이션의 이벤트 루프는 정상적으로 계속됩니다—중단 없이 `run_live()`에서 이벤트를 계속 받습니다.
애플리케이션 관점에서 Live API session은 원활하게 계속됩니다.
**Configuration:**

```python
from google.genai import types

run_config = RunConfig(
    session_resumption=types.SessionResumptionConfig()
)
```

**Session Resumption을 활성화하지 않아야 하는 경우:**

Session resumption은 대부분의 프로덕션 애플리케이션에 권장되지만, 필요하지 않을 수 있는 다음 시나리오를 고려하세요:

- **짧은 세션 (<10분)**: 세션이 일반적으로 ~10분 연결 타임아웃 내에 완료되는 경우, resumption은 불필요한 오버헤드를 추가합니다
- **상태 없는 상호작용**: 각 턴이 독립적인 요청-응답 스타일 상호작용은 세션 연속성의 이점을 얻지 못합니다
- **개발/테스트**: 각 세션이 상태를 이어받지 않고 새로 시작할 때 디버깅이 더 간단합니다
- **비용에 민감한 배포**: Session resumption은 추가 플랫폼 비용이나 리소스 사용을 초래할 수 있습니다 (플랫폼에서 확인)

**모범 사례**: 프로덕션의 경우 기본적으로 session resumption을 활성화하고, 사용하지 않을 특별한 이유가 있을 때만 비활성화하세요.
### ADK가 Session Resumption을 관리하는 방법

Session resumption은 Gemini Live API와 Vertex AI Live API 모두에서 지원되지만, 직접 사용하려면 resumption 핸들 관리, 연결 종료 감지 및 재연결 로직 구현이 필요합니다.
ADK는 이 복잡성을 완전히 담당하여 개발자가 재연결 코드를 작성할 필요 없이 백그라운드에서 session resumption을 자동으로 활용합니다.
RunConfig에서 활성화하기만 하면 ADK가 모든 것을 투명하게 처리합니다.
**ADK의 자동 관리:**

1.
**초기 연결**: ADK가 Live API에 WebSocket 연결 설정
2.
**핸들 업데이트**: 세션 전체에 걸쳐 Live API가 업데이트된 핸들을 포함하는 `session_resumption_update` 메시지를 전송합니다.
ADK는 최신 핸들을 `InvocationContext.live_session_resumption_handle`에 자동으로 캐시합니다
3.
**우아한 연결 종료**: ~10분 연결 제한에 도달하면 WebSocket이 우아하게 닫힙니다 (예외 없음)
4.
**자동 재연결**: ADK의 내부 루프가 종료를 감지하고 가장 최근에 캐시된 핸들을 사용하여 자동으로 재연결합니다
5.
**세션 계속**: 동일한 세션이 전체 컨텍스트가 보존된 상태로 원활하게 계속됩니다

!!! note "구현 세부사항"

    재연결 중에 ADK는 `InvocationContext.live_session_resumption_handle`에서 캐시된 핸들을 검색하고 `live.connect()` 호출을 위한 새 `LiveConnectConfig`에 포함합니다.
이것은 완전히 ADK의 내부 재연결 루프에 의해 처리됩니다—개발자는 이러한 핸들에 직접 액세스하거나 관리할 필요가 없습니다.
### 시퀀스 다이어그램: 자동 재연결

다음 시퀀스 다이어그램은 ~10분 연결 타임아웃에 도달했을 때 ADK가 Live API session resumption을 자동으로 관리하는 방식을 보여줍니다.
ADK는 우아한 종료를 감지하고, 캐시된 resumption 핸들을 검색하며, 애플리케이션 코드 변경 없이 투명하게 재연결합니다:

```mermaid
sequenceDiagram
    participant App as Your Application
    participant ADK as ADK (run_live)
    participant WS as WebSocket Connection
    participant API as Live API (Gemini/Vertex AI)
    participant LiveSession as Live Session Context

    Note over App,LiveSession: Initial Connection (with session resumption enabled)

    App->>ADK: runner.run_live(run_config=RunConfig(session_resumption=...))
    ADK->>API: WebSocket connect()
    activate WS
    API->>LiveSession: Create new session
    activate LiveSession

    Note over ADK,API: Bidirectional Streaming (0-10 minutes)

    App->>ADK: send_content(text) / send_realtime(audio)
    ADK->>API: → Content via WebSocket
    API->>LiveSession: Update conversation history
    API-->>ADK: ← Streaming response
    ADK-->>App: ← yield event

    Note over API,LiveSession: Live API sends resumption handle updates
    API-->>ADK: session_resumption_update { new_handle: "abc123" }
    ADK->>ADK: Cache handle in InvocationContext

    Note over WS,API: ~10 minutes elapsed - Connection timeout

    API->>WS: Close WebSocket (graceful close)
    deactivate WS
    Note over LiveSession: Session context preserved

    Note over ADK: Graceful close detected - No exception raised
    ADK->>ADK: while True loop continues

    Note over ADK,API: Automatic Reconnection

    ADK->>API: WebSocket connect(session_resumption.handle="abc123")
    activate WS
    API->>LiveSession: Attach to existing session
    API-->>ADK: Session resumed with full context

    Note over ADK,API: Bidirectional Streaming Continues

    App->>ADK: send_content(text) / send_realtime(audio)
    ADK->>API: → Content via WebSocket
    API->>LiveSession: Update conversation history
    API-->>ADK: ← Streaming response
    ADK-->>App: ← yield event

    Note over App,LiveSession: Session continues until duration limit or explicit close

    deactivate WS
    deactivate LiveSession
```

!!! note "이벤트 및 세션 지속성"

    ADK `Session`에 저장되는 이벤트와 스트리밍 중에만 생성되는 이벤트에 대한 자세한 내용은 [Part 3: Events Saved to ADK Session](part3.md#events-saved-to-adk-session)을 참조하세요.
## Live API Context Window Compression

**문제:** Live API session은 대화 지속 시간을 제한하는 두 가지 중요한 제약 조건에 직면합니다.
첫째, **session duration limits**는 하드 타임 캡을 부과합니다: 압축 없이 Gemini Live API는 오디오 전용 세션을 15분으로, 오디오+비디오 세션을 단 2분으로 제한하는 반면, Vertex AI는 모든 세션을 10분으로 제한합니다.
둘째, **context window limits**는 대화 길이를 제한합니다: 모델은 유한한 토큰 용량을 가집니다 (`gemini-2.5-flash-native-audio-preview-09-2025`의 경우 128k 토큰, Vertex AI 모델의 경우 32k-128k).
긴 대화—특히 확장된 고객 지원 세션, 튜터링 상호작용 또는 여러 시간 동안의 음성 대화—는 시간 제한 또는 토큰 제한에 도달하여 세션이 종료되거나 중요한 대화 기록이 손실됩니다.
**해결책:** [Context window compression](https://ai.google.dev/gemini-api/docs/live-session#context-window-compression)은 두 제약 조건을 동시에 해결합니다.
토큰 수가 구성된 임계값에 도달하면 슬라이딩 윈도우 접근 방식을 사용하여 이전 대화 기록을 자동으로 압축하거나 요약합니다.
Live API는 최근 컨텍스트를 전체 세부사항으로 보존하면서 오래된 부분을 압축합니다.
**중요하게도, context window compression을 활성화하면 세션 지속 시간이 무제한으로 확장됩니다**, 세션 지속 시간 제한을 제거합니다 (Gemini Live API의 경우 오디오 전용 15분 / 오디오+비디오 2분; Vertex AI의 경우 모든 세션 10분) 동시에 토큰 제한 고갈을 방지합니다.
그러나 트레이드오프가 있습니다: 기능이 모든 것을 유지하는 대신 이전 대화 기록을 요약하므로, 과거 컨텍스트의 세부사항은 시간이 지나면서 점진적으로 손실됩니다.
모델은 오래된 교환의 압축된 요약에 액세스할 수 있지만, 전체 문자 그대로의 기록은 아닙니다.
### 플랫폼 동작 및 공식 제한

세션 지속 시간 관리 및 context window compression은 **Live API 플랫폼 기능**입니다.
ADK는 RunConfig를 통해 이러한 기능을 구성하고 구성을 Live API에 전달하지만, 실제 시행 및 구현은 Gemini/Vertex AI Live API 백엔드에서 처리됩니다.
**중요**: 이 가이드에서 언급한 지속 시간 제한 및 "무제한" 세션 동작은 현재 Live API 동작을 기반으로 합니다.
이러한 제한은 Google에 의해 변경될 수 있습니다.
공식 문서에서 현재 세션 지속 시간 제한 및 압축 동작을 항상 확인하세요:

- [Gemini Live API Documentation](https://ai.google.dev/gemini-api/docs/live)
- [Vertex AI Live API Documentation](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api)

ADK는 RunConfig를 통해 context window compression을 구성하는 쉬운 방법을 제공합니다.
그러나 개발자는 특정 요구사항—모델 컨텍스트 윈도우 크기, 예상 대화 패턴 및 품질 요구사항—에 따라 압축 매개변수(`trigger_tokens` 및 `target_tokens`)를 적절히 구성할 책임이 있습니다:

```python
from google.genai import types
from google.adk.agents.run_config import RunConfig

# For gemini-2.5-flash-native-audio-preview-09-2025 (128k context window)
run_config = RunConfig(
    context_window_compression=types.ContextWindowCompressionConfig(
        trigger_tokens=100000,  # Start compression at ~78% of 128k context
        sliding_window=types.SlidingWindow(
            target_tokens=80000  # Compress to ~62% of context, preserving recent turns
        )
    )
)

# For gemini-live-2.5-flash (32k context window on Vertex AI)
run_config = RunConfig(
    context_window_compression=types.ContextWindowCompressionConfig(
        trigger_tokens=25000,  # Start compression at ~78% of 32k context
        sliding_window=types.SlidingWindow(
            target_tokens=20000  # Compress to ~62% of context
        )
    )
)
```

**작동 방식:**

Context window compression이 활성화되면:

1.
Live API가 대화 컨텍스트의 총 토큰 수를 모니터링합니다
2.
컨텍스트가 `trigger_tokens` 임계값에 도달하면 압축이 활성화됩니다
3.
이전 대화 기록은 슬라이딩 윈도우 접근 방식을 사용하여 압축되거나 요약됩니다
4.
최근 컨텍스트(마지막 `target_tokens` 분량)는 전체 세부사항으로 보존됩니다
5.
**두 가지 중요한 효과가 동시에 발생합니다:**
   - 세션 지속 시간 제한이 제거됩니다 (Gemini Live API의 경우 더 이상 15분/2분 캡이 없고, Vertex AI의 경우 10분 캡이 없음)
   - 토큰 제한이 관리됩니다 (대화 길이에 관계없이 세션이 무기한 계속될 수 있음)

**적절한 임계값 선택:**

- 여유 공간을 허용하기 위해 `trigger_tokens`를 모델의 컨텍스트 윈도우의 70-80%로 설정
- 충분한 압축을 제공하기 위해 `target_tokens`를 60-70%로 설정
- 이러한 값을 최적화하기 위해 실제 대화 패턴으로 테스트

**매개변수 선택 전략:**

위 예제는 `trigger_tokens`에 78%, `target_tokens`에 62%를 사용합니다.
이유는 다음과 같습니다:

1.
**trigger_tokens 78%**: 하드 제한에 도달하기 전에 버퍼 제공
   - 현재 턴이 완료될 수 있는 공간 허용
   - 응답 중간 압축 중단 방지
   - 일반적인 대화가 여러 턴 더 계속될 수 있음

2.
**target_tokens 62%**: 압축 후 상당한 공간 남김
   - 압축당 16% 포인트(78% - 62%) 해제
   - 다음 압축 전에 여러 턴 허용
   - 컨텍스트 보존과 압축 빈도 간의 균형

3.
**사용 사례에 맞게 조정**:
   - **긴 턴** (상세한 기술 토론): 버퍼 증가 → 70% trigger, 50% target
   - **짧은 턴** (빠른 Q&A): 더 타이트한 마진 → 85% trigger, 70% target
   - **컨텍스트 중요** (역사적 세부사항 필요): 더 높은 target → 80% trigger, 70% target
   - **성능에 민감** (압축 오버헤드 최소화): 더 낮은 trigger → 70% trigger, 50% target

최적의 값을 찾기 위해 항상 실제 대화 패턴으로 테스트하세요.
### Context Window Compression을 사용하지 않아야 하는 경우

압축이 무제한 세션 지속 시간을 가능하게 하지만, 다음 트레이드오프를 고려하세요:

**Context Window Compression 트레이드오프:**

| 측면 | 압축 사용 | 압축 미사용 | 최적 용도 |
|--------|------------------|---------------------|----------|
| **세션 지속 시간** | 무제한 | 15분 (오디오)<br>2분 (비디오) Gemini<br>10분 Vertex | 압축: 긴 세션<br>압축 없음: 짧은 세션 |
| **컨텍스트 품질** | 오래된 컨텍스트 요약됨 | 전체 문자 그대로 기록 | 압축: 일반 대화<br>압축 없음: 정밀도 중요 |
| **지연 시간** | 압축 오버헤드 | 오버헤드 없음 | 압축: 비동기 시나리오<br>압축 없음: 실시간 |
| **메모리 사용량** | 제한됨 | 세션과 함께 증가 | 압축: 긴 세션<br>압축 없음: 짧은 세션 |
| **구현** | 임계값 구성 | 구성 없음 | 압축: 프로덕션<br>압축 없음: 프로토타입 |

**일반적인 사용 사례:**

✅ **압축을 활성화해야 하는 경우:**

- 세션이 플랫폼 지속 시간 제한(15/2/10분)을 초과해야 함
- 확장된 대화가 토큰 제한(2.5-flash의 경우 128k)에 도달할 수 있음
- 몇 시간 동안 지속될 수 있는 고객 지원 세션
- 긴 상호작용이 있는 교육 튜터링

❌ **압축을 비활성화해야 하는 경우:**

- 모든 세션이 지속 시간 제한 내에 완료됨
- 초기 대화의 정밀한 회상이 중요함
- 개발/테스트 단계 (전체 기록이 디버깅에 도움)
- 요약으로 인한 품질 저하가 허용되지 않음

**모범 사례**: 플랫폼 지속 시간 제한보다 긴 세션이 필요하거나 대화가 컨텍스트 윈도우 토큰 제한을 초과할 수 있는 경우에만 압축을 활성화하세요.
## Live API 연결 및 세션 관리 모범 사례

### 필수: Session Resumption 활성화

- ✅ 프로덕션 애플리케이션의 경우 RunConfig에서 **항상 session resumption을 활성화**하세요
- ✅ 이를 통해 ADK가 Gemini의 ~10분 연결 타임아웃을 투명하게 자동 처리할 수 있습니다
- ✅ 세션이 사용자 중단 없이 여러 WebSocket 연결에 걸쳐 원활하게 계속됩니다
- ✅ Session resumption 핸들 캐싱 및 관리

```python
from google.genai import types

run_config = RunConfig(
    response_modalities=["AUDIO"],
    session_resumption=types.SessionResumptionConfig()
)
```

### 권장: 무제한 세션을 위한 Context Window Compression 활성화

- ✅ 15분(오디오 전용) 또는 2분(오디오+비디오)보다 긴 세션이 필요한 경우 **context window compression을 활성화**하세요
- ✅ 활성화되면 세션 지속 시간이 무제한이 됩니다—시간 기반 제한을 모니터링할 필요가 없습니다
- ✅ 모델의 컨텍스트 윈도우를 기반으로 `trigger_tokens` 및 `target_tokens` 구성
- ✅ 현실적인 대화 패턴으로 압축 설정 테스트
- ⚠️ **신중하게 사용**: 압축은 요약 중 지연 시간을 추가하고 대화의 뉘앙스를 잃을 수 있습니다—확장된 세션이 사용 사례에 정말 필요한 경우에만 활성화하세요

```python
from google.genai import types
from google.adk.agents.run_config import RunConfig

run_config = RunConfig(
    response_modalities=["AUDIO"],
    session_resumption=types.SessionResumptionConfig(),
    context_window_compression=types.ContextWindowCompressionConfig(
        trigger_tokens=100000,
        sliding_window=types.SlidingWindow(target_tokens=80000)
    )
)
```

### 선택 사항: 세션 지속 시간 모니터링

**Context window compression을 사용하지 않는 경우에만 적용됩니다:**

- ✅ 연결 타임아웃이 아닌 **세션 지속 시간 제한**에 집중 (ADK가 자동으로 처리)
- ✅ **Gemini Live API**: 15분 제한(오디오 전용) 또는 2분 제한(오디오+비디오) 모니터링
- ✅ **Vertex AI Live API**: 10분 세션 제한 모니터링
- ✅ 세션 지속 시간 제한 1-2분 전에 사용자에게 경고
- ✅ 세션 제한을 초과하는 대화를 위한 우아한 세션 전환 구현

## 동시 Live API 세션 및 할당량 관리

**문제:** 프로덕션 음성 애플리케이션은 일반적으로 여러 사용자를 동시에 서비스하며, 각 사용자는 자체 Live API session이 필요합니다.
그러나 Gemini Live API와 Vertex AI Live API 모두 플랫폼 및 가격 책정 tier에 따라 다른 엄격한 동시 세션 제한을 부과합니다.
적절한 할당량 계획 및 세션 관리 없이는 애플리케이션이 이러한 제한에 빠르게 도달하여 새 사용자의 연결 실패나 피크 사용 중 서비스 품질 저하를 초래할 수 있습니다.
**해결책:** 플랫폼별 할당량을 이해하고, 동시 세션 제한 내에서 아키텍처를 설계하며, 필요할 때 세션 풀링 또는 대기열 전략을 구현하고, 할당량 사용을 사전에 모니터링하세요.
ADK는 개별 세션 생명주기를 자동으로 처리하지만, 개발자는 할당량 제약 내에서 여러 동시 사용자를 관리하도록 애플리케이션을 설계해야 합니다.
### 동시 Live API 세션 할당량 이해

두 플랫폼 모두 동시에 실행할 수 있는 Live API session 수를 제한하지만, 제한 및 메커니즘이 크게 다릅니다:

**Gemini Live API (Google AI Studio) - Tier 기반 할당량:**

| **Tier** | **Concurrent Sessions** | **TPM (Tokens Per Minute)** | **Access** |
|----------|------------------------:|----------------------------:|------------|
| **Free Tier** | Limited* | 1,000,000 | Free API key |
| **Tier 1** | 50 | 4,000,000 | Pay-as-you-go |
| **Tier 2** | 1,000 | 10,000,000 | Higher usage tier |
| **Tier 3** | 1,000 | 10,000,000 | Higher usage tier |

*무료 tier 동시 세션 제한은 명시적으로 문서화되지 않았지만 유료 tier보다 훨씬 낮습니다.
!!! note "출처"

    [Gemini API Quotas](https://ai.google.dev/gemini-api/docs/quota)

**Vertex AI Live API (Google Cloud) - 프로젝트 기반 할당량:**

| **Resource Type** | **Limit** | **Scope** |
|---------------|------:|-------|
| **Concurrent live bidirectional connections** | 10 per minute | Per project, per region |
| **Maximum concurrent sessions** | Up to 1,000 | Per project |
| **Session creation/deletion/update** | 100 per minute | Per project, per region |

!!! note "출처"

    [Vertex AI Live API Streamed Conversations](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api/streamed-conversations) | [Vertex AI Quotas](https://cloud.google.com/vertex-ai/generative-ai/docs/quotas)

**할당량 증가 요청:**

Live API 동시 세션에 대한 증가를 요청하려면 Google Cloud Console의 [Quotas 페이지](https://console.cloud.google.com/iam-admin/quotas)로 이동하세요.
**"Bidi generate content concurrent requests"**라는 이름의 할당량을 필터링하여 각 프로젝트, 리전 및 기본 모델에 대한 할당량 값을 찾고 할당량 증가 요청을 제출하세요.
요청하려면 Quota Administrator 역할(`roles/servicemanagement.quotaAdmin`)이 필요합니다.
자세한 지침은 [View and manage quotas](https://cloud.google.com/docs/quotas/view-manage)를 참조하세요.
![Quota value on Cloud Console](assets/adk-streaming-guide-quota-console.png)

**주요 차이점:**

1.
**Gemini Live API**: 동시 세션 제한이 API tier에 따라 크게 확장됩니다 (50 → 1,000개 세션).
더 높은 tier에 비용을 지불할 의사가 있는 예측 불가능하거나 빠르게 확장되는 사용자 기반의 애플리케이션에 최적입니다.
2.
**Vertex AI Live API**: 연결 설정 속도(10/분)로 속도 제한되지만 최대 1,000개의 총 동시 세션을 지원합니다.
점진적인 확장 패턴과 기존 Google Cloud 인프라를 가진 엔터프라이즈 애플리케이션에 최적입니다.
또한 더 높은 동시성 요구사항이 있는 프로덕션 배포를 준비하기 위해 할당량 증가를 요청할 수 있습니다.
### 할당량 관리를 위한 아키텍처 패턴

동시 세션 할당량을 이해한 후, 다음 과제는 이러한 제한 내에서 효과적으로 작동하도록 애플리케이션을 설계하는 것입니다.
올바른 접근 방식은 예상 사용자 동시성, 확장 요구사항 및 대기열 허용 오차에 따라 다릅니다.
이 섹션은 두 가지 아키텍처 패턴을 제시합니다—낮은 동시성 애플리케이션을 위한 간단한 직접 매핑부터 피크 사용 중 할당량 제한을 초과할 수 있는 애플리케이션을 위한 대기열이 있는 세션 풀링까지.
현재 규모에 맞는 패턴을 선택하고 사용자 기반이 성장함에 따라 발전하도록 설계하세요.
**Choosing the Right Architecture:**

```text
                Start: Designing Quota Management
                              |
                              v
                   Expected Concurrent Users?
                     /                    \
            < Quota Limit           > Quota Limit or Unpredictable
                   |                              |
                   v                              v
          Pattern 1: Direct Mapping    Pattern 2: Session Pooling
          - Simple 1:1 mapping         - Queue waiting users
          - No quota logic             - Graceful degradation
          - Fast development           - Peak handling
                   |                              |
                   v                              v
              Good for:                      Good for:
              - Prototypes                   - Production at scale
              - Small teams                  - Unpredictable load
              - Controlled users             - Public applications
```

**Quick Decision Guide:**

| Factor | Direct Mapping | Session Pooling |
|--------|----------------|-----------------|
| **Expected users** | Always < quota | May exceed quota |
| **User experience** | Always instant | May wait during peaks |
| **Implementation complexity** | Low | Medium |
| **Operational overhead** | None | Monitor queue depth |
| **Best for** | Prototypes, internal tools | Production, public apps |

#### 패턴 1: Direct Mapping (간단한 애플리케이션)

동시 사용자가 할당량 제한을 절대 초과하지 않는 소규모 애플리케이션의 경우, 간단한 1:1 매핑으로 각 연결된 사용자에 대해 전용 Live API session을 생성합니다:

1.
**사용자가 연결될 때:** 즉시 `run_live()` 세션 시작
2.
**연결이 끊어질 때:** 세션 종료
3.
**할당량 관리 로직 없음:** 총 동시 사용자가 항상 할당량 제한 아래에 유지된다고 가정

이것은 가능한 가장 간단한 아키텍처이며 프로토타입, 개발 환경 및 예측 가능한 사용자 로드가 있는 소규모 애플리케이션에 잘 작동합니다.
#### 패턴 2: 대기열이 있는 세션 풀링

피크 사용 중 동시 세션 제한을 초과할 수 있는 애플리케이션의 경우, 활성 Live API session 수를 추적하고 애플리케이션 수준에서 할당량 제한을 적용합니다:

1.
**새 사용자가 연결될 때:** 사용 가능한 세션 슬롯이 있는지 확인
2.
**슬롯이 사용 가능한 경우:** 즉시 세션 시작
3.
**할당량 제한에 도달한 경우:**
   - 사용자를 대기 대기열에 배치
   - 사용 가능한 슬롯을 기다리고 있다고 알림
4.
**세션이 종료될 때:** 대기 중인 사용자를 위한 세션을 시작하기 위해 대기열을 자동으로 처리

이것은 우아한 성능 저하를 제공합니다—사용자가 하드 연결 실패를 경험하는 대신 피크 시간에 잠시 대기합니다.
## 기타 제어

ADK는 세션 동작 제어, 비용 관리 및 디버깅 및 규정 준수 목적을 위한 오디오 데이터 영구 저장을 위한 추가 RunConfig 옵션을 제공합니다.
```python
run_config = RunConfig(
    # Limit total LLM calls per invocation
    max_llm_calls=500,  # Default: 500 (prevents runaway loops)
                        # 0 or negative = unlimited (use with caution)

    # Save audio/video artifacts for debugging/compliance
    save_live_blob=True,  # Default: False

    # Attach custom metadata to events
    custom_metadata={"user_tier": "premium", "session_type": "support"},  # Default: None

    # Enable compositional function calling (experimental)
    support_cfc=True  # Default: False (Gemini 2.x models only)
)
```

### max_llm_calls

이 매개변수는 호출 컨텍스트당 허용되는 LLM 호출의 총 수를 제한하여 비용 폭주 및 무한 에이전트 루프에 대한 보호를 제공합니다.
**BIDI 스트리밍에 대한 제한:**

**`max_llm_calls` 제한은 `StreamingMode.BIDI`를 사용한 `run_live()`에 적용되지 않습니다.** 이 매개변수는 SSE 스트리밍 모드와 `run_async()` 흐름만 보호합니다.
양방향 스트리밍 애플리케이션을 구축하는 경우(이 가이드의 초점), 이 매개변수로부터 자동 비용 보호를 받지 못합니다.
**Live 스트리밍 세션의 경우**, 자체 보호 장치를 구현하세요:

- 세션 지속 시간 제한
- 턴 수 추적
- 모델 턴 이벤트에서 토큰 사용량을 추적하여 사용자 정의 비용 모니터링 (참조: [Part 3: Event Types and Handling](part3.md#event-types-and-handling))
- 애플리케이션 수준 회로 차단기

### save_live_blob

이 매개변수는 디버깅, 규정 준수 및 품질 보증 목적으로 오디오 및 비디오 스트림이 ADK의 session 및 artifact 서비스에 영구 저장되는지 제어합니다.
현재 ADK 구현에서는 **오디오만 영구 저장**됩니다.
활성화되면 ADK는 오디오 스트림을 다음에 영구 저장합니다:

- **[Session service](https://google.github.io/adk-docs/sessions/)**: 대화 기록에 오디오 참조 포함
- **[Artifact service](https://google.github.io/adk-docs/artifacts/)**: 고유 ID로 저장된 오디오 파일

**사용 사례:**

- **디버깅**: 음성 상호작용 문제, 어시스턴트 동작 분석
- **규정 준수**: 규제 산업(의료, 금융 서비스)을 위한 감사 추적
- **품질 보증**: 대화 품질 모니터링, 문제 식별
- **훈련 데이터**: 모델 개선을 위한 데이터 수집
- **개발/테스트**: 테스트 환경 및 비용에 민감한 배포

**저장소 고려사항:**

`save_live_blob=True`를 활성화하면 상당한 저장소 영향이 있습니다:

- **오디오 파일 크기**: 16kHz PCM에서 오디오 입력은 분당 ~1.92 MB 생성
- **세션 저장소**: 오디오는 session service와 artifact service 모두에 저장됨
- **보존 정책**: artifact service 구성에서 보존 기간 확인
- **비용 영향**: 대량 음성 애플리케이션의 경우 저장소 비용이 빠르게 누적될 수 있음

**모범 사례:**

- 필요한 경우에만 활성화 (디버깅, 규정 준수, 훈련)
- 오래된 오디오 아티팩트를 자동 삭제하는 보존 정책 구현
- 샘플링 고려 (예: 품질 모니터링을 위해 세션의 10% 저장)
- artifact service에서 지원하는 경우 압축 사용

### custom_metadata

이 매개변수를 사용하면 현재 호출 중에 생성된 이벤트에 임의의 키-값 메타데이터를 첨부할 수 있습니다.
메타데이터는 `Event.custom_metadata` 필드에 저장되고 세션 저장소에 영구 저장되어 분석, 디버깅, 라우팅 또는 규정 준수 추적을 위해 애플리케이션별 컨텍스트로 이벤트에 태그를 지정할 수 있습니다.
**Configuration:**

```python
from google.adk.agents.run_config import RunConfig

# Attach metadata to all events in this invocation
run_config = RunConfig(
    custom_metadata={
        "user_tier": "premium",
        "session_type": "customer_support",
        "campaign_id": "promo_2025",
        "ab_test_variant": "variant_b"
    }
)
```

**작동 방식:**

RunConfig에서 `custom_metadata`를 제공하면:

1.
**메타데이터 첨부**: 호출 중 생성된 모든 `Event`에 딕셔너리가 첨부됩니다
2.
**세션 지속성**: 메타데이터가 있는 이벤트는 session service(데이터베이스, Vertex AI 또는 메모리 내)에 저장됩니다
3.
**이벤트 액세스**: `event.custom_metadata`를 통해 모든 이벤트에서 메타데이터 검색
4.
**A2A 통합**: Agent-to-Agent (A2A) 통신의 경우, ADK가 A2A 요청 메타데이터를 이 필드로 자동 전파합니다

**Type specification:**

```python
custom_metadata: Optional[dict[str, Any]] = None
```

The metadata is a flexible dictionary accepting any JSON-serializable values (strings, numbers, booleans, nested objects, arrays).
**Use cases:**

- **User segmentation**: Tag events with user tier, subscription level, or cohort information
- **Session classification**: Label sessions by type (support, sales, onboarding) for analytics
- **Campaign tracking**: Associate events with marketing campaigns or experiments
- **A/B testing**: Track which variant of your application generated the event
- **Compliance**: Attach jurisdiction, consent flags, or data retention policies
- **Debugging**: Add trace IDs, feature flags, or environment identifiers
- **Analytics**: Store custom dimensions for downstream analysis

**Example - Retrieving metadata from events:**

```python
async for event in runner.run_live(
    session=session,
    live_request_queue=queue,
    run_config=RunConfig(
        custom_metadata={"user_id": "user_123", "experiment": "new_ui"}
    )
):
    if event.custom_metadata:
        print(f"User: {event.custom_metadata.get('user_id')}")
        print(f"Experiment: {event.custom_metadata.get('experiment')}")
```

**Agent-to-Agent (A2A) 통합:**

`RemoteA2AAgent`를 사용할 때, ADK는 A2A 요청에서 메타데이터를 자동으로 추출하고 `custom_metadata`를 채웁니다:

```python
# A2A 요청 메타데이터가 custom_metadata로 자동 매핑됨
# 출처: a2a/converters/request_converter.py
custom_metadata = {
    "a2a_metadata": {
        # 원본 A2A 요청 메타데이터가 여기에 표시됨
    }
}
```

이것은 멀티 에이전트 아키텍처에서 에이전트 경계를 넘어 원활한 메타데이터 전파를 가능하게 합니다.
**모범 사례:**

- 애플리케이션 전반에 걸쳐 일관된 키 명명 규칙 사용
- 메타데이터에 민감한 데이터(PII, 자격 증명) 저장 방지—필요한 경우 암호화 사용
- 저장소 오버헤드를 최소화하기 위해 메타데이터 크기를 합리적으로 유지
- 팀 일관성을 위해 메타데이터 스키마 문서화
- 프로덕션 디버깅에서 세션 필터링 및 검색을 위해 메타데이터 사용 고려

### support_cfc (실험적)

이 매개변수는 Compositional Function Calling (CFC)을 활성화하여 모델이 정교한 패턴으로 여러 도구를 조정할 수 있게 합니다—도구를 병렬로 호출하거나, 출력을 다른 도구의 입력으로 연결하거나, 중간 결과를 기반으로 조건부로 도구를 실행합니다.
**⚠️ 실험적 기능:** CFC 지원은 실험적이며 변경될 수 있습니다.
**중요한 동작:** `support_cfc=True`일 때, ADK는 `streaming_mode` 설정에 관계없이 내부적으로 **항상 Live API** (WebSocket)를 사용합니다.
이것은 Live API 백엔드만 CFC 기능을 지원하기 때문입니다.
```python
# Even with SSE mode, ADK routes through Live API when CFC is enabled
run_config = RunConfig(
    support_cfc=True,
    streaming_mode=StreamingMode.SSE  # ADK uses Live API internally
)
```

**모델 요구사항:**

ADK는 세션 초기화 시 CFC 호환성을 검증하며 모델이 지원되지 않으면 오류를 발생시킵니다:

- ✅ **지원됨**: `gemini-2.x` 모델 (예: `gemini-2.5-flash-native-audio-preview-09-2025`, `gemini-2.0-flash-live-001`)
- ❌ **지원되지 않음**: `gemini-1.5-x` 모델
- **검증**: ADK는 `support_cfc=True`일 때 모델 이름이 `gemini-2`로 시작하는지 확인합니다 ([`runners.py:1200-1203`](https://github.com/google/adk-python/blob/main/src/google/adk/runners.py#L1200-L1203))
- **코드 실행기**: CFC가 활성화되면 ADK가 안전한 병렬 도구 실행을 위해 `BuiltInCodeExecutor`를 자동으로 주입합니다

**CFC 기능:**

- **병렬 실행**: 여러 독립적인 도구를 동시에 호출 (예: 여러 도시의 날씨를 한 번에 가져오기)
- **함수 체이닝**: 한 도구의 출력을 다른 도구의 입력으로 사용 (예: `get_location()` → `get_weather(location)`)
- **조건부 실행**: 이전 도구 호출의 중간 결과를 기반으로 도구 실행

**사용 사례:**

CFC는 지능형 도구 조정의 이점을 얻는 복잡한 다단계 워크플로우를 위해 설계되었습니다:

- 여러 API에서 동시에 데이터 집계
- 도구가 서로 피드하는 다단계 분석 파이프라인
- 조건부 탐색이 필요한 복잡한 연구 작업
- 순차 실행을 넘어 정교한 도구 조정이 필요한 모든 시나리오

**양방향 스트리밍 애플리케이션의 경우:** CFC는 BIDI 모드에서 작동하지만, 주로 텍스트 기반 도구 조정에 최적화되어 있습니다.
실시간 오디오/비디오 상호작용(이 가이드의 초점)의 경우, 표준 function calling이 일반적으로 더 나은 성능과 더 간단한 구현을 제공합니다.
**Learn more:**

- [Gemini Function Calling Guide](https://ai.google.dev/gemini-api/docs/function-calling) - Official documentation on compositional and parallel function calling
- [ADK Parallel Functions Example](https://github.com/google/adk-python/blob/main/contributing/samples/parallel_functions/agent.py) - Working example with async tools
- [ADK Performance Guide](https://google.github.io/adk-docs/tools/performance/) - Best practices for parallel-ready tools

## 요약

이 파트에서는 RunConfig가 선언적 구성을 통해 ADK Bidi-streaming 세션에 대한 정교한 제어를 가능하게 하는 방법을 배웠습니다.
Response modalities와 그 제약사항을 다루었고, BIDI와 SSE 스트리밍 모드의 차이를 탐구했으며, ADK Session과 Live API session의 관계를 검토했고, session resumption과 context window compression으로 세션 지속 시간을 관리하는 방법을 배웠습니다.
이제 동시 세션 할당량 처리, 할당량 관리를 위한 아키텍처 패턴 구현, `max_llm_calls` 및 오디오 영구 저장 옵션을 통한 비용 제어 구성 방법을 이해했습니다.
RunConfig를 숙달하면 기능의 풍부함과 운영 제약 조건의 균형을 맞춘 프로덕션 준비 스트리밍 애플리케이션을 구축할 수 있습니다—확장된 대화를 가능하게 하고, 플랫폼 제한을 관리하며, 비용을 효과적으로 제어하고, 리소스 사용량을 모니터링합니다.
---

← [Previous: Part 3 - Event Handling with run_live()](part3.md) | [Next: Part 5 - How to Use Audio, Image and Video](part5.md) →
