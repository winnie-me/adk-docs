# Part 3: run_live()를 사용한 Event 처리

## 요약

이 문서는 ADK의 `run_live()` 메서드를 사용한 streaming conversation에서 Event를 처리하는 방법을 다룹니다.
주요 내용은 다음과 같습니다:

- **`run_live()` 동작 방식**: async generator로 실시간 Event를 스트리밍하며, 내부 버퍼링 없이 즉시 전달합니다.
- **Event 타입**: Text, Audio (inline_data 및 file_data), Metadata, Transcription, Tool Call, Error 등 다양한 Event 타입을 처리합니다.
- **Event 플래그**: `partial`, `turn_complete`, `interrupted` 플래그를 사용하여 streaming UI 상태를 관리합니다.
- **Event 직렬화**: Pydantic의 `model_dump_json()`을 사용하여 WebSocket이나 SSE로 Event를 전송합니다.
- **자동 Tool 실행**: ADK가 tool call을 자동으로 감지하고 실행하며, 결과를 Event로 전달합니다.
- **InvocationContext**: 실행 상태를 담는 컨테이너로, session, run_config, invocation_id 등을 포함합니다.
- **Multi-Agent Workflows**: SequentialAgent를 사용한 순차적 워크플로우에서 Event 처리 패턴을 다룹니다.
---

`run_live()` 메서드는 ADK의 streaming conversation을 위한 주요 진입점으로, 대화가 전개됨에 따라 Event를 생성하는 async generator를 구현합니다.
이 파트는 이러한 Event를 이해하고 처리하는 것에 중점을 둡니다.
Event는 애플리케이션, 사용자, AI 모델 간의 실시간 상호작용을 가능하게 하는 핵심 통신 메커니즘입니다.
다양한 Event 타입(text, audio, transcriptions, tool calls)을 처리하는 방법, interruption 및 turn completion 신호로 대화 흐름을 관리하는 방법, 네트워크 전송을 위한 Event 직렬화, 그리고 ADK의 자동 tool 실행을 활용하는 방법을 배우게 됩니다.
Event 처리를 이해하는 것은 사용자에게 자연스럽고 실시간으로 느껴지는 반응형 streaming 애플리케이션을 구축하는 데 필수적입니다.
!!! note "Async Context Required"

    모든 `run_live()` 코드는 async context가 필요합니다.
자세한 내용과 프로덕션 예제는 [Part 1: FastAPI Application Example](part1.md#fastapi-application-example)을 참조하세요.
## run_live() 동작 방식

`run_live()`는 대화 Event를 실시간으로 스트리밍하는 async generator입니다.
Event가 생성되는 즉시 전달됩니다—버퍼링, 폴링, 콜백이 없습니다.
Event는 내부 버퍼링 없이 스트리밍됩니다.
전체 메모리는 session persistence(예: in-memory vs database)에 따라 달라지며, 빠른 교환과 장기 세션 모두에 적합합니다.
### Method Signature와 Flow

**Usage:**

```python title='Source reference: <a href="https://github.com/google/adk-python/blob/main/src/google/adk/runners.py" target="_blank">runners.py</a>'
# 메서드 시그니처는 신중한 설계를 보여줍니다
async def run_live(
    self,
    *,                                      # Keyword-only arguments
    user_id: Optional[str] = None,          # User identification (session이 제공되지 않는 경우 필수)
    session_id: Optional[str] = None,       # Session tracking (session이 제공되지 않는 경우 필수)
    live_request_queue: LiveRequestQueue,   # 양방향 통신 채널
    run_config: Optional[RunConfig] = None, # Streaming 동작 구성
    session: Optional[Session] = None,      # Deprecated: user_id와 session_id를 대신 사용하세요
) -> AsyncGenerator[Event, None]:           # 대화 Event를 생성하는 Generator
```

시그니처가 보여주듯이, 모든 streaming conversation에는 identity(user_id), continuity(session_id), communication(live_request_queue), configuration(run_config)가 필요합니다.
반환 타입인 Event의 async generator는 시스템 리소스를 과도하게 사용하지 않으면서 실시간 전달을 보장합니다.
```mermaid
sequenceDiagram
participant Client
participant Runner
participant Agent
participant LLMFlow
participant Gemini

Client->>Runner: runner.run_live(user_id, session_id, queue, config)
Runner->>Agent: agent.run_live(context)
Agent->>LLMFlow: _llm_flow.run_live(context)
LLMFlow->>Gemini: Connect and stream

loop Continuous Streaming
    Gemini-->>LLMFlow: LlmResponse
    LLMFlow-->>Agent: Event
    Agent-->>Runner: Event
    Runner-->>Client: Event (yield)
end
```

### 기본 Usage Pattern

`run_live()`에서 Event를 소비하는 가장 간단한 방법은 for-loop로 async generator를 반복하는 것입니다:

```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L182-L190" target="_blank">main.py:182-190</a>'
async for event in runner.run_live(
    user_id=user_id,
    session_id=session_id,
    live_request_queue=live_request_queue,
    run_config=run_config
):
    event_json = event.model_dump_json(exclude_none=True, by_alias=True)
    logger.debug(f"[SERVER] Event: {event_json}")
    await websocket.send_text(event_json)
```

!!! note "Session Identifiers"

    `user_id`와 `session_id` 모두 `SessionService.create_session()`을 통해 session을 생성할 때 사용한 식별자와 일치해야 합니다.
이들은 애플리케이션의 필요에 따라 임의의 문자열 값일 수 있습니다(예: UUID, 이메일 주소, 커스텀 토큰).
session 식별자에 대한 자세한 가이드는 [Part 1: Get or Create Session](part1.md#get-or-create-session)을 참조하세요.
### run_live()의 Connection Lifecycle

`run_live()` 메서드는 기본 Live API connection lifecycle을 자동으로 관리합니다:

**Connection States:**

1.
**Initialization**: `run_live()`가 호출될 때 connection이 설정됩니다
2.
**Active Streaming**: `LiveRequestQueue`(모델로의 upstream)와 `run_live()`(모델로부터의 downstream)를 통한 양방향 통신
3.
**Graceful Closure**: `LiveRequestQueue.close()`가 호출되면 connection이 닫힙니다
4.
**Error Recovery**: ADK는 투명한 session resumption을 지원합니다.
일시적인 실패를 처리하려면 `RunConfig.session_resumption`을 활성화하세요.
자세한 내용은 [Part 4: Live API Session Resumption](part4.md#live-api-session-resumption)을 참조하세요.
#### run_live()가 생성하는 것

`run_live()` 메서드는 agent가 사용자 입력을 처리하고 응답을 생성할 때 실시간으로 `Event` 객체 스트림을 생성합니다.
다양한 Event 타입을 이해하면 text, audio, transcriptions, tool calls, metadata, error를 적절히 처리하는 반응형 UI를 구축하는 데 도움이 됩니다.
각 Event 타입은 아래 섹션에서 자세히 설명됩니다.
| Event Type | Description |
|------------|-------------|
| **[Text Events](#text-events)** | `response_modalities=["TEXT"]`를 사용할 때 모델의 text 응답; streaming UI 관리를 위한 `partial`, `turn_complete`, `interrupted` 플래그 포함 |
| **[Audio Events with Inline Data](#audio-events)** | `response_modalities=["AUDIO"]`를 사용할 때 실시간으로 스트리밍되는 raw audio bytes (`inline_data`); 일시적(session에 저장되지 않음) |
| **[Audio Events with File Data](#audio-events-with-file-data)** | 파일로 집계되어 artifacts에 저장된 audio; raw bytes 대신 `file_data` 참조 포함; session history에 저장 가능 |
| **[Metadata Events](#metadata-events)** | 비용 모니터링 및 quota 추적을 위한 token 사용 정보 (`prompt_token_count`, `candidates_token_count`, `total_token_count`) |
| **[Transcription Events](#transcription-events)** | `RunConfig`에서 transcription이 활성화된 경우 사용자 입력(`input_transcription`) 및 모델 출력(`output_transcription`)의 Speech-to-text |
| **[Tool Call Events](#tool-call-events)** | 모델의 function call 요청; ADK가 자동으로 실행 처리 |
| **[Error Events](#error-events)** | `error_code` 및 `error_message` 필드가 있는 모델 오류 및 connection 문제 |

!!! note "Source Reference"

    Event 타입 처리의 전체 구현은 [`runners.py:746-775`](https://github.com/google/adk-python/blob/main/src/google/adk/runners.py#L746-L775)를 참조하세요

#### run_live() 종료 시점

`run_live()` event loop는 다양한 조건에서 종료될 수 있습니다.
이러한 종료 시나리오를 이해하는 것은 적절한 리소스 정리 및 오류 처리에 중요합니다:

| Exit Condition | Trigger | Graceful? | Description |
|---|---|---|---|
| **Manual close** | `live_request_queue.close()` | ✅ Yes | 사용자가 명시적으로 queue를 닫고 `LiveRequest(close=True)` 신호를 보냄 |
| **All agents complete** | SequentialAgent의 마지막 agent가 `task_completed()` 호출 | ✅ Yes | 모든 sequential agent가 작업을 완료한 후 |
| **Session timeout** | Live API duration limit 도달 | ⚠️ Connection closed | Session이 최대 duration을 초과함(아래 제한 참조) |
| **Early exit** | `end_invocation` 플래그 설정 | ✅ Yes | preprocessing 중 또는 tools/callbacks에 의해 조기 종료를 위해 설정 |
| **Empty event** | Queue closure 신호 | ✅ Yes | Event stream이 종료되었음을 나타내는 내부 신호 |
| **Errors** | Connection 오류, 예외 | ❌ No | 처리되지 않은 예외 또는 connection 실패 |

!!! warning "SequentialAgent Behavior"

    `SequentialAgent`를 사용할 때, `task_completed()` 함수는 애플리케이션의 `run_live()` loop를 종료하지 않습니다.
현재 agent의 작업 종료만 신호하고, 시퀀스의 다음 agent로 원활한 전환을 트리거합니다.
Event loop는 후속 agent로부터 Event를 계속 수신합니다.
Loop는 시퀀스의 **마지막** agent가 완료될 때만 종료됩니다.
!!! note "Learn More"

    Session resumption 및 connection recovery 세부 사항은 [Part 4: Live API Session Resumption](part4.md#live-api-session-resumption)을 참조하세요.
Multi-agent workflows는 [Best Practices for Multi-Agent Workflows](#best-practices-for-multi-agent-workflows)를 참조하세요.
#### ADK `Session`에 저장되는 Events

`run_live()`가 생성하는 모든 Event가 ADK `Session`에 저장되는 것은 아닙니다.
`run_live()`가 종료될 때, 특정 Event만 session에 저장되고 나머지는 일시적으로 유지됩니다.
어떤 Event가 저장되고 어떤 Event가 일시적인지 이해하는 것은 session persistence, resumption을 사용하거나 대화 기록을 검토해야 하는 애플리케이션에 중요합니다.
!!! note "Source Reference"

    Session event persistence 로직은 [`runners.py:746-775`](https://github.com/google/adk-python/blob/main/src/google/adk/runners.py#L746-L775)를 참조하세요

**ADK `Session`에 저장되는 Events:**

이러한 Event는 ADK `Session`에 저장되며 session history에서 사용할 수 있습니다:

- **Audio Events with File Data**: `RunConfig.save_live_model_audio_to_session`이 `True`인 경우에만 ADK `Session`에 저장됨; audio 데이터는 `file_data` 참조가 있는 artifacts의 파일로 집계됨
- **Usage Metadata Events**: ADK `Session` 전체에서 token 소비를 추적하기 위해 항상 저장됨
- **Non-Partial Transcription Events**: 최종 transcriptions는 저장됨; partial transcriptions는 저장되지 않음
- **Function Call and Response Events**: tool 실행 기록을 유지하기 위해 항상 저장됨
- **Other Control Events**: 대부분의 control events(예: `turn_complete`, `finish_reason`)는 저장됨

**ADK `Session`에 저장되지 않는 Events:**

이러한 Event는 일시적이며 활성 streaming 중에 호출자에게만 생성됩니다:

- **Audio Events with Inline Data**: `inline_data`의 raw audio `Blob` 데이터는 ADK `Session`에 절대 저장되지 않음(실시간 재생을 위해서만 생성됨)
- **Partial Transcription Events**: 실시간 표시를 위해서만 생성됨; 최종 transcriptions는 저장됨

!!! note "Audio Persistence"

    검토 또는 resumption을 위해 audio 대화를 ADK `Session`에 저장하려면 `RunConfig.save_live_blob = True`를 활성화하세요.
이렇게 하면 audio stream이 artifacts에 저장됩니다.
구성 세부 사항은 [Part 4: save_live_blob](part4.md#save_live_blob)를 참조하세요.
## Events 이해하기

Events는 ADK의 Bidi-streaming 시스템의 핵심 통신 메커니즘입니다.
이 섹션은 Event의 전체 lifecycle을 탐구합니다—여러 pipeline 레이어를 통해 생성되는 방식부터 진정한 실시간 상호작용을 가능하게 하는 동시 처리 패턴, interruption 및 turn completion의 실용적인 처리까지.
Event 타입(text, audio, transcriptions, tool calls), 네트워크 전송을 위한 직렬화 전략, Gemini Live API와 Vertex AI Live API 플랫폼 모두에서 streaming session을 관리하는 connection lifecycle에 대해 배우게 됩니다.
### Event Class

ADK의 `Event` class는 streaming conversation의 모든 통신을 나타내는 Pydantic model입니다.
`LlmResponse`를 확장하며 모델 응답, 사용자 입력, transcriptions, control 신호를 위한 통합 컨테이너 역할을 합니다.
!!! note "Source Reference"

    Event class 구현은 [`event.py:30-129`](https://github.com/google/adk-python/blob/main/src/google/adk/events/event.py#L30-L129) 및 [`llm_response.py:28-185`](https://github.com/google/adk-python/blob/main/src/google/adk/models/llm_response.py#L28-L185)를 참조하세요

#### 주요 필드

**모든 애플리케이션에 필수:**

- `content`: `Content.parts`로 text, audio, function calls 포함
- `author`: Event를 생성한 주체 식별(`"user"` 또는 agent 이름)
- `partial`: 증분 청크와 완전한 text를 구분
- `turn_complete`: 사용자 입력을 다시 활성화할 시점을 신호
- `interrupted`: 현재 출력 렌더링을 중지할 시점을 나타냄

**음성/오디오 애플리케이션용:**

- `input_transcription`: 사용자의 음성 단어(`RunConfig`에서 활성화된 경우)
- `output_transcription`: 모델의 음성 단어(`RunConfig`에서 활성화된 경우)
- `content.parts[].inline_data`: 재생을 위한 audio 데이터

**Tool 실행용:**

- `content.parts[].function_call`: 모델의 tool 호출 요청
- `content.parts[].function_response`: Tool 실행 결과
- `long_running_tool_ids`: 비동기 tool 실행 추적

**디버깅 및 진단용:**

- `usage_metadata`: Token 수 및 청구 정보
- `cache_metadata`: Context cache hit/miss 통계
- `finish_reason`: 모델이 생성을 중지한 이유(예: STOP, MAX_TOKENS, SAFETY)
- `error_code` / `error_message`: 실패 진단

!!! note "Author Semantics"

    Transcription events는 author가 `"user"`입니다.
모델 응답/events는 agent 이름을 `author`로 사용합니다(`"model"`이 아님).
자세한 내용은 [Event Authorship](#event-authorship)을 참조하세요.
#### Event Identity 이해하기

Events에는 두 가지 중요한 ID 필드가 있습니다:

- **`event.id`**: 이 특정 Event의 고유 식별자(형식: UUID).
각 Event는 새로운 ID를 받으며, partial text 청크도 마찬가지입니다.
- **`event.invocation_id`**: 현재 invocation의 모든 Event에 공유되는 식별자(형식: `"e-" + UUID`).
`run_live()`에서 단일 streaming session의 모든 Event는 동일한 invocation_id를 공유합니다.
(invocation에 대한 자세한 내용은 [InvocationContext](#invocationcontext-the-execution-state-container) 참조)

**Usage:**

```python
# 이 streaming session의 모든 Event는 동일한 invocation_id를 가집니다
async for event in runner.run_live(...):
    print(f"Event ID: {event.id}")              # Event마다 고유
    print(f"Invocation ID: {event.invocation_id}")  # Session의 모든 Event에 동일
```

**Use cases:**
- **event.id**: 로그에서 개별 Event 추적, Event 중복 제거
- **event.invocation_id**: 대화 session별로 Event 그룹화, session별 Event 필터링

### Event Authorship

Live streaming 모드에서 `Event.author` 필드는 대화 명확성을 유지하기 위해 특별한 의미를 따릅니다:

**Model responses**: **agent 이름**(예: `"my_agent"`)으로 작성되며, 리터럴 문자열 `"model"`이 아님

- 이는 어떤 agent가 응답을 생성했는지 추적해야 하는 multi-agent 시나리오를 가능하게 합니다
- 예: `Event(author="customer_service_agent", content=...)`

**User transcriptions**: Event에 transcribed 사용자 audio가 포함된 경우 `"user"`로 작성됨

**작동 방식**:

1.
Gemini Live API는 `content.role == 'user'`로 사용자 audio transcriptions를 반환합니다
2.
ADK의 `get_author_for_event()` 함수가 이 role 마커를 확인합니다
3.
`content.role == 'user'`인 경우, ADK는 `Event.author`를 `"user"`로 설정합니다
4.
그렇지 않으면 ADK는 `Event.author`를 agent 이름(예: `"my_agent"`)으로 설정합니다

이 변환은 모델의 응답 stream을 통해 흐르더라도 transcribed 사용자 입력이 애플리케이션의 대화 기록에서 사용자에게 올바르게 귀속되도록 보장합니다.
- 예: 입력 audio transcription → `Event(author="user", input_transcription=..., content.role="user")`

**중요한 이유**:

- Multi-agent 애플리케이션에서 agent별로 Event를 필터링할 수 있습니다: `events = [e for e in stream if e.author == "my_agent"]`
- 대화 기록을 표시할 때 `event.author`를 사용하여 누가 무엇을 말했는지 표시합니다
- Transcription events는 모델을 통해 흐르더라도 사용자에게 올바르게 귀속됩니다

!!! note "Source Reference"

    Author attribution 로직은 [`base_llm_flow.py:281-294`](https://github.com/google/adk-python/blob/main/src/google/adk/flows/llm_flows/base_llm_flow.py#L281-L294)를 참조하세요

### Event Types and Handling

ADK streams distinct event types through `runner.run_live()` to support different interaction modalities: text responses for traditional chat, audio chunks for voice output, transcriptions for accessibility and logging, and tool call notifications for function execution.
Each event includes metadata flags (`partial`, `turn_complete`, `interrupted`) that control UI state transitions and enable natural, human-like conversation flows.
Understanding how to recognize and handle these event types is essential for building responsive streaming applications.
### Text Events

The most common event type, containing the model's text responses when you specifying `response_modalities` in `RunConfig` to `["TEXT"]` mode:

**Usage:**

```python
async for event in runner.run_live(...):
    if event.content and event.content.parts:
        if event.content.parts[0].text:
            text = event.content.parts[0].text

            if not event.partial:
                # Your logic to update streaming display
                update_streaming_display(text)
```

#### Default Response Modality Behavior

When `response_modalities` is not explicitly set (i.e., `None`), ADK automatically defaults to `["AUDIO"]` mode at the start of `run_live()`.
This means:

- **If you provide no RunConfig**: Defaults to `["AUDIO"]`
- **If you provide RunConfig without response_modalities**: Defaults to `["AUDIO"]`
- **If you explicitly set response_modalities**: Uses your setting (no default applied)

**Why this default exists**: Some native audio models require the response modality to be explicitly set.
To ensure compatibility with all models, ADK defaults to `["AUDIO"]`.
**For text-only applications**: Always explicitly set `response_modalities=["TEXT"]` in your RunConfig to avoid receiving unexpected audio events.
**Example:**

```python
# Explicit text mode
run_config = RunConfig(
    response_modalities=["TEXT"],
    streaming_mode=StreamingMode.BIDI
)
```

**Key Event Flags:**

These flags help you manage streaming text display and conversation flow in your UI:

- `event.partial`: `True` for incremental text chunks during streaming; `False` for complete merged text
- `event.turn_complete`: `True` when the model has finished its complete response
- `event.interrupted`: `True` when user interrupted the model's response

!!! note "Learn More"

    For detailed guidance on using `partial` `turn_complete` and `interrupted` flags to manage conversation flow and UI state, see [Handling Text Events](#handling-text-events).
### Audio Events

When `response_modalities` is configured to `["AUDIO"]` in your `RunConfig`, the model generates audio output instead of text, and you'll receive audio data in the event stream:

**Configuration:**

```python
# Configure RunConfig for audio responses
run_config = RunConfig(
    response_modalities=["AUDIO"],
    streaming_mode=StreamingMode.BIDI
)

# Audio arrives as inline_data in event.content.parts
async for event in runner.run_live(..., run_config=run_config):
    if event.content and event.content.parts:
        part = event.content.parts[0]
        if part.inline_data:
            # Audio event structure:
            # part.inline_data.data: bytes (raw PCM audio)
            # part.inline_data.mime_type: str (e.g., "audio/pcm")
            audio_data = part.inline_data.data
            mime_type = part.inline_data.mime_type

            print(f"Received {len(audio_data)} bytes of {mime_type}")
            # Your logic to play audio
            await play_audio(audio_data)
```

!!! note "Learn More"

    - **`response_modalities` controls how the model generates output**—you must choose either `["TEXT"]` for text responses or `["AUDIO"]` for audio responses per session.
You cannot use both modalities simultaneously.
See [Part 4: Response Modalities](part4.md#response-modalities) for configuration details.
- For comprehensive coverage of audio formats, sending/receiving audio, and audio processing flow, see [Part 5: How to Use Audio, Image and Video](part5.md).
### Audio Events with File Data

When audio data is aggregated and saved as files in artifacts, ADK yields events containing `file_data` references instead of raw `inline_data`.
This is useful for persisting audio to session history.
!!! note "Source Reference"

    See audio file aggregation logic in [`runners.py:752-754`](https://github.com/google/adk-python/blob/main/src/google/adk/runners.py#L752-L754) and [`audio_cache_manager.py:192-194`](https://github.com/google/adk-python/blob/main/src/google/adk/flows/llm_flows/audio_cache_manager.py#L192-L194)

**Receiving Audio File References:**

```python
async for event in runner.run_live(
    user_id=user_id,
    session_id=session_id,
    live_request_queue=queue,
    run_config=run_config
):
    if event.content and event.content.parts:
        for part in event.content.parts:
            if part.file_data:
                # Audio aggregated into a file saved in artifacts
                file_uri = part.file_data.file_uri
                mime_type = part.file_data.mime_type

                print(f"Audio file saved: {file_uri} ({mime_type})")
                # Retrieve audio file from artifact service for playback
```

**File Data vs Inline Data:**

- **Inline Data** (`part.inline_data`): Raw audio bytes streamed in real-time; ephemeral and not saved to session
- **File Data** (`part.file_data`): Reference to audio file stored in artifacts; can be persisted to session history

Both input and output audio data are aggregated into audio files and saved in the artifact service.
The file reference is included in the event as `file_data`, allowing you to retrieve the audio later.
!!! note "Session Persistence"

    To save audio events with file data to session history, enable `RunConfig.save_live_model_audio_to_session = True`.
This allows audio conversations to be reviewed or replayed from persisted sessions.
### Metadata Events

Usage metadata events contain token usage information for monitoring costs and quota consumption.
The `run_live()` method yields these events separately from content events.
!!! note "Source Reference"

    See usage metadata structure in [`llm_response.py:105-106`](https://github.com/google/adk-python/blob/main/src/google/adk/models/llm_response.py#L105-L106)

**Accessing Token Usage:**

```python
async for event in runner.run_live(
    user_id=user_id,
    session_id=session_id,
    live_request_queue=queue,
    run_config=run_config
):
    if event.usage_metadata:
        print(f"Prompt tokens: {event.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {event.usage_metadata.candidates_token_count}")
        print(f"Total tokens: {event.usage_metadata.total_token_count}")

        # Track cumulative usage across the session
        total_tokens += event.usage_metadata.total_token_count or 0
```

**Available Metadata Fields:**

- `prompt_token_count`: Number of tokens in the input (prompt and context)
- `candidates_token_count`: Number of tokens in the model's response
- `total_token_count`: Sum of prompt and response tokens
- `cached_content_token_count`: Number of tokens served from cache (when using context caching)

!!! note "Cost Monitoring"

    Usage metadata events allow real-time cost tracking during streaming sessions.
You can implement quota limits, display usage to users, or log metrics for billing and analytics.
### Transcription Events

When transcription is enabled in `RunConfig`, you receive transcriptions as separate events:

**Configuration:**

```python
async for event in runner.run_live(...):
    # User's spoken words (when input_audio_transcription enabled)
    if event.input_transcription:
        # Your logic to display user transcription
        display_user_transcription(event.input_transcription)

    # Model's spoken words (when output_audio_transcription enabled)
    if event.output_transcription:
        # Your logic to display model transcription
        display_model_transcription(event.output_transcription)
```

These enable accessibility features and conversation logging without separate transcription services.
!!! note "Learn More"

    For details on enabling transcription in `RunConfig` and understanding transcription delivery, see [Part 5: Audio Transcription](part5.md#audio-transcription).
### Tool Call Events

When the model requests tool execution:

**Usage:**

```python
async for event in runner.run_live(...):
    if event.content and event.content.parts:
        for part in event.content.parts:
            if part.function_call:
                # Model is requesting a tool execution
                tool_name = part.function_call.name
                tool_args = part.function_call.args
                # ADK handles execution automatically
```

ADK processes tool calls automatically—you typically don't need to handle these directly unless implementing custom tool execution logic.
!!! note "Learn More"

    For details on how ADK automatically executes tools, handles function responses, and supports long-running and streaming tools, see [Automatic Tool Execution in run_live()](#automatic-tool-execution-in-run_live).
### Error Events

Production applications need robust error handling to gracefully handle model errors and connection issues.
ADK surfaces errors through the `error_code` and `error_message` fields:

**Usage:**

```python
import logging

logger = logging.getLogger(__name__)

try:
    async for event in runner.run_live(...):
        # Handle errors from the model or connection
        if event.error_code:
            logger.error(f"Model error: {event.error_code} - {event.error_message}")

            # Send error notification to client
            await websocket.send_json({
                "type": "error",
                "code": event.error_code,
                "message": event.error_message
            })

            # Decide whether to continue or break based on error severity
            if event.error_code in ["SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST"]:
                # Content policy violations - usually cannot retry
                break  # Terminal error - exit loop
            elif event.error_code == "MAX_TOKENS":
                # Token limit reached - may need to adjust configuration
                break
            # For other errors, you might continue or implement retry logic
            continue  # Transient error - keep processing

        # Normal event processing only if no error
        if event.content and event.content.parts:
            # ... handle content
            pass
finally:
    queue.close()  # Always cleanup connection
```

!!! note

    The above example shows the basic structure for checking `error_code` and `error_message`.
For production-ready error handling with user notifications, retry logic, and context logging, see the real-world scenarios below.
**When to use `break` vs `continue`:**

The key decision is: *Can the model's response continue meaningfully?*

**Scenario 1: Content Policy Violation (Use `break`)**

You're building a customer support chatbot.
A user asks an inappropriate question that triggers a SAFETY filter:

**Example:**

```python
if event.error_code in ["SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST"]:
    # Model has stopped generating - continuation is impossible
    await websocket.send_json({
        "type": "error",
        "message": "I can't help with that request. Please ask something else."
    })
    break  # Exit loop - model won't send more events for this turn
```

**Why `break`?** The model has terminated its response.
No more events will come for this turn.
Continuing would just waste resources waiting for events that won't arrive.
---

**Scenario 2: Network Hiccup During Streaming (Use `continue`)**

You're building a voice transcription service.
Midway through transcribing, there's a brief network glitch:

**Example:**

```python
if event.error_code == "UNAVAILABLE":
    # Temporary network issue
    logger.warning(f"Network hiccup: {event.error_message}")
    # Don't notify user for brief transient issues that may self-resolve
    continue  # Keep listening - model may recover and continue
```

**Why `continue`?** This is a transient error.
The connection might recover, and the model may continue streaming the transcription.
Breaking would prematurely end a potentially recoverable stream.
!!! note "User Notifications"

    For brief transient errors (lasting <1 second), don't notify the user—they won't notice the hiccup.
But if the error persists or impacts the user experience (e.g., streaming pauses for >3 seconds), notify them gracefully: "Experiencing connection issues, retrying..."

---

**Scenario 3: Token Limit Reached (Use `break`)**

You're generating a long-form article and hit the maximum token limit:

**Example:**

```python
if event.error_code == "MAX_TOKENS":
    # Model has reached output limit
    await websocket.send_json({
        "type": "complete",
        "message": "Response reached maximum length",
        "truncated": True
    })
    break  # Model has finished - no more tokens will be generated
```

**Why `break`?** The model has reached its output limit and stopped.
Continuing won't yield more tokens.
---

**Scenario 4: Rate Limit with Retry Logic (Use `continue` with backoff)**

You're running a high-traffic application that occasionally hits rate limits:

**Example:**

```python
retry_count = 0
max_retries = 3

async for event in runner.run_live(...):
    if event.error_code == "RESOURCE_EXHAUSTED":
        retry_count += 1
        if retry_count > max_retries:
            logger.error("Max retries exceeded")
            break  # Give up after multiple failures

        # Wait and retry
        await asyncio.sleep(2 ** retry_count)  # Exponential backoff
        continue  # Keep listening - rate limit may clear

    # Reset counter on successful event
    retry_count = 0
```

**Why `continue` (initially)?** Rate limits are often temporary.
With exponential backoff, the stream may recover.
But after multiple failures, `break` to avoid infinite waiting.
---

**Decision Framework:**

| Error Type | Action | Reason |
|------------|--------|--------|
| `SAFETY`, `PROHIBITED_CONTENT` | `break` | Model terminated response |
| `MAX_TOKENS` | `break` | Model finished generating |
| `UNAVAILABLE`, `DEADLINE_EXCEEDED` | `continue` | Transient network/timeout issue |
| `RESOURCE_EXHAUSTED` (rate limit) | `continue` with retry logic | May recover after brief wait |
| Unknown errors | `continue` (with logging) | Err on side of caution |

**Critical: Always use `finally` for cleanup**

**Usage:**

```python
try:
    async for event in runner.run_live(...):
        # ... error handling ...
finally:
    queue.close()  # Cleanup runs whether you break or finish normally
```

Whether you `break` or the loop finishes naturally, `finally` ensures the connection closes properly.
**Error Code Reference:**

ADK error codes come from the underlying Gemini API.
Here are the most common error codes you'll encounter:

| Error Code | Category | Description | Recommended Action |
|------------|----------|-------------|-------------------|
| `SAFETY` | Content Policy | Content violates safety policies | `break` - Inform user, log incident |
| `PROHIBITED_CONTENT` | Content Policy | Content contains prohibited material | `break` - Show policy violation message |
| `BLOCKLIST` | Content Policy | Content matches blocklist | `break` - Alert user, don't retry |
| `MAX_TOKENS` | Limits | Output reached maximum token limit | `break` - Truncate gracefully, summarize |
| `RESOURCE_EXHAUSTED` | Rate Limiting | Quota or rate limit exceeded | `continue` with backoff - Retry after delay |
| `UNAVAILABLE` | Transient | Service temporarily unavailable | `continue` - Retry, may self-resolve |
| `DEADLINE_EXCEEDED` | Transient | Request timeout exceeded | `continue` - Consider retry with backoff |
| `CANCELLED` | Client | Client cancelled the request | `break` - Clean up resources |
| `UNKNOWN` | System | Unspecified error occurred | `continue` with logging - Log for analysis |

For complete error code listings and descriptions, refer to the official documentation:

!!! note "Official Documentation"

    - **FinishReason** (when model stops generating tokens): [Google AI for Developers](https://ai.google.dev/api/python/google/ai/generativelanguage/Candidate/FinishReason) | [Vertex AI](https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/gemini)
    - **BlockedReason** (when prompts are blocked by content filters): [Google AI for Developers](https://ai.google.dev/api/python/google/ai/generativelanguage/GenerateContentResponse/PromptFeedback/BlockReason) | [Vertex AI](https://cloud.google.com/vertex-ai/generative-ai/docs/multimodal/configure-safety-attributes)
    - **ADK Implementation**: [`llm_response.py:160-184`](https://github.com/google/adk-python/blob/main/src/google/adk/models/llm_response.py#L160-L184)

**Best practices for error handling:**

- **Always check for errors first**: Process `error_code` before handling content to avoid processing invalid events
- **Log errors with context**: Include session_id and user_id in error logs for debugging
- **Categorize errors**: Distinguish between retryable errors (transient failures) and terminal errors (content policy violations)
- **Notify users gracefully**: Show user-friendly error messages instead of raw error codes
- **Implement retry logic**: For transient errors, consider automatic retry with exponential backoff
- **Monitor error rates**: Track error types and frequencies to identify systemic issues
- **Handle content policy errors**: For `SAFETY`, `PROHIBITED_CONTENT`, and `BLOCKLIST` errors, inform users that their content violates policies

## Handling Text Events

Understanding the `partial`, `interrupted`, and `turn_complete` flags is essential for building responsive streaming UIs.
These flags enable you to provide real-time feedback during streaming, handle user interruptions gracefully, and detect conversation boundaries for proper state management.
### Handling `partial`

This flag helps you distinguish between incremental text chunks and complete merged text, enabling smooth streaming displays with proper final confirmation.
**Usage:**

```python
async for event in runner.run_live(...):
    if event.content and event.content.parts:
        if event.content.parts[0].text:
            text = event.content.parts[0].text

            if event.partial:
                # Your streaming UI update logic here
                update_streaming_display(text)
            else:
                # Your complete message display logic here
                display_complete_message(text)
```

**`partial` Flag Semantics:**

- `partial=True`: The text in this event is **incremental**—it contains ONLY the new text since the last event
- `partial=False`: The text in this event is **complete**—it contains the full merged text for this response segment

!!! note

    The `partial` flag is only meaningful for text content (`event.content.parts[].text`).
For other content types:

    - **Audio events**: Each audio chunk in `inline_data` is independent (no merging occurs)
    - **Tool calls**: Function calls and responses are always complete (partial doesn't apply)
    - **Transcriptions**: Transcription events are always complete when yielded

**Example Stream:**

```text
Event 1: partial=True,  text="Hello",        turn_complete=False
Event 2: partial=True,  text=" world",       turn_complete=False
Event 3: partial=False, text="Hello world",  turn_complete=False
Event 4: partial=False, text="",             turn_complete=True  # Turn done
```

**Important timing relationships**:

- `partial=False` can occur **multiple times** in a turn (e.g., after each sentence)
- `turn_complete=True` occurs **once** at the very end of the model's complete response, in a **separate event**
- You may receive: `partial=False` (sentence 1) → `partial=False` (sentence 2) → `turn_complete=True`
- The merged text event (`partial=False` with content) is always yielded **before** the `turn_complete=True` event

!!! note

    ADK internally accumulates all text from `partial=True` events.
When you receive an event with `partial=False`, the text content equals the sum of all preceding `partial=True` chunks.
This means:

    - You can safely ignore all `partial=True` events and only process `partial=False` events if you don't need streaming display
    - If you do display `partial=True` events, the `partial=False` event provides the complete merged text for validation or storage
    - This accumulation is handled automatically by ADK's `StreamingResponseAggregator`—you don't need to manually concatenate partial text chunks

#### Handling `interrupted` Flag

This enables natural conversation flow by detecting when users interrupt the model mid-response, allowing you to stop rendering outdated content immediately.
When users send new input while the model is still generating a response (common in voice conversations), you'll receive an event with `interrupted=True`:

**Usage:**

```python
async for event in runner.run_live(...):
    if event.interrupted:
        # Your logic to stop displaying partial text and clear typing indicators
        stop_streaming_display()

        # Your logic to show interruption in UI (optional)
        show_user_interruption_indicator()
```

**Example - Interruption Scenario:**

```text
Model: "The weather in San Francisco is currently..."
User: [interrupts] "Actually, I meant San Diego"
→ event.interrupted=True received
→ Your app: stop rendering model response, clear UI
→ Model processes new input
Model: "The weather in San Diego is..."
```

**When to use interruption handling:**

- **Voice conversations**: Stop audio playback immediately when user starts speaking
- **Clear UI state**: Remove typing indicators and partial text displays
- **Conversation logging**: Mark which responses were interrupted (incomplete)
- **User feedback**: Show visual indication that interruption was recognized

#### Handling `turn_complete` Flag

This signals conversation boundaries, allowing you to update UI state (enable input controls, hide indicators) and mark proper turn boundaries in logs and analytics.
When the model finishes its complete response, you'll receive an event with `turn_complete=True`:

**Usage:**

```python
async for event in runner.run_live(...):
    if event.turn_complete:
        # Your logic to update UI to show "ready for input" state
        enable_user_input()
        # Your logic to hide typing indicator
        hide_typing_indicator()

        # Your logic to mark conversation boundary in logs
        log_turn_boundary()
```

**Event Flag Combinations:**

Understanding how `turn_complete` and `interrupted` combine helps you handle all conversation states:

| Scenario | turn_complete | interrupted | Your App Should |
|----------|---------------|-------------|-----------------|
| Normal completion | True | False | Enable input, show "ready" state |
| User interrupted mid-response | False | True | Stop display, clear partial content |
| Interrupted at end | True | True | Same as normal completion (turn is done) |
| Mid-response (partial text) | False | False | Continue displaying streaming text |

**Implementation:**

```python
async for event in runner.run_live(...):
    # Handle streaming text
    if event.content and event.content.parts and event.content.parts[0].text:
        if event.partial:
            # Your logic to show typing indicator and update partial text
            update_streaming_text(event.content.parts[0].text)
        else:
            # Your logic to display complete text chunk
            display_text(event.content.parts[0].text)

    # Handle interruption
    if event.interrupted:
        # Your logic to stop audio playback and clear indicators
        stop_audio_playback()
        clear_streaming_indicators()

    # Handle turn completion
    if event.turn_complete:
        # Your logic to enable user input
        show_input_ready_state()
        enable_microphone()
```

**Common Use Cases:**

- **UI state management**: Show/hide "ready for input" indicators, typing animations, microphone states
- **Audio playback control**: Know when to stop rendering audio chunks from the model
- **Conversation logging**: Mark clear boundaries between turns for history/analytics
- **Streaming optimization**: Stop buffering when turn is complete

**Turn completion and caching:** Audio/transcript caches are flushed automatically at specific points during streaming:

- **On turn completion** (`turn_complete=True`): Both user and model audio caches are flushed
- **On interruption** (`interrupted=True`): Model audio cache is flushed
- **On generation completion**: Model audio cache is flushed

## Serializing Events to JSON

ADK `Event` objects are Pydantic models, which means they come with powerful serialization capabilities.
The `model_dump_json()` method is particularly useful for streaming events over network protocols like WebSockets or Server-Sent Events (SSE).
### Using event.model_dump_json()

This provides a simple one-liner to convert ADK events into JSON format that can be sent over network protocols like WebSockets or SSE.
The `model_dump_json()` method serializes an `Event` object to a JSON string:

```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L178-L191" target="_blank">main.py:178-191</a>'
async def downstream_task() -> None:
    """Receives Events from run_live() and sends to WebSocket."""
    async for event in runner.run_live(
        user_id=user_id,
        session_id=session_id,
        live_request_queue=live_request_queue,
        run_config=run_config
    ):
        event_json = event.model_dump_json(exclude_none=True, by_alias=True)
        await websocket.send_text(event_json)
```

**What gets serialized:**

- Event metadata (author, server_content fields)
- Content (text, audio data, function calls)
- Event flags (partial, turn_complete, interrupted)
- Transcription data (input_transcription, output_transcription)
- Tool execution information

**When to use `model_dump_json()`:**

- ✅ Streaming events over network (WebSocket, SSE)
- ✅ Logging/persistence to JSON files
- ✅ Debugging and inspection
- ✅ Integration with JSON-based APIs

**When NOT to use it:**

- ❌ In-memory processing (use event objects directly)
- ❌ High-frequency events where serialization overhead matters
- ❌ When you only need a few fields (extract them directly instead)

!!! warning "Performance Warning"

    Binary audio data in `event.content.parts[].inline_data` will be base64-encoded when serialized to JSON, significantly increasing payload size (~133% overhead).
For production applications with audio, send binary data separately using WebSocket binary frames or multipart HTTP.
See [Optimization for Audio Transmission](#optimization-for-audio-transmission) for details.
### Serialization options

This allows you to reduce payload sizes by excluding unnecessary fields, improving network performance and client processing speed.
Pydantic's `model_dump_json()` supports several useful parameters:

**Usage:**

```python
# Exclude None values for smaller payloads (with camelCase field names)
event_json = event.model_dump_json(exclude_none=True, by_alias=True)

# Custom exclusions (e.g., skip large binary audio)
event_json = event.model_dump_json(
    exclude={'content': {'parts': {'__all__': {'inline_data'}}}},
    by_alias=True
)

# Include only specific fields
event_json = event.model_dump_json(
    include={'content', 'author', 'turn_complete', 'interrupted'},
    by_alias=True
)

# Pretty-printed JSON (for debugging)
event_json = event.model_dump_json(indent=2, by_alias=True)
```

The bidi-demo uses `exclude_none=True` to minimize payload size by omitting fields with None values.
### Deserializing on the Client

This shows how to parse and handle serialized events on the client side, enabling responsive UI updates based on event properties like turn completion and interruptions.
On the client side (JavaScript/TypeScript), parse the JSON back to objects:

```javascript title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/app.js#L297-L576" target="_blank">app.js:297-576</a>'
// Handle incoming messages
websocket.onmessage = function (event) {
    // Parse the incoming ADK Event
    const adkEvent = JSON.parse(event.data);

    // Handle turn complete event
    if (adkEvent.turnComplete === true) {
        // Remove typing indicator from current message
        if (currentBubbleElement) {
            const textElement = currentBubbleElement.querySelector(".bubble-text");
            const typingIndicator = textElement.querySelector(".typing-indicator");
            if (typingIndicator) {
                typingIndicator.remove();
            }
        }
        currentMessageId = null;
        currentBubbleElement = null;
        return;
    }

    // Handle interrupted event
    if (adkEvent.interrupted === true) {
        // Stop audio playback if it's playing
        if (audioPlayerNode) {
            audioPlayerNode.port.postMessage({ command: "endOfAudio" });
        }

        // Keep the partial message but mark it as interrupted
        if (currentBubbleElement) {
            const textElement = currentBubbleElement.querySelector(".bubble-text");

            // Remove typing indicator
            const typingIndicator = textElement.querySelector(".typing-indicator");
            if (typingIndicator) {
                typingIndicator.remove();
            }

            // Add interrupted marker
            currentBubbleElement.classList.add("interrupted");
        }

        currentMessageId = null;
        currentBubbleElement = null;
        return;
    }

    // Handle content events (text or audio)
    if (adkEvent.content && adkEvent.content.parts) {
        const parts = adkEvent.content.parts;

        for (const part of parts) {
            // Handle text
            if (part.text) {
                // Add a new message bubble for a new turn
                if (currentMessageId == null) {
                    currentMessageId = Math.random().toString(36).substring(7);
                    currentBubbleElement = createMessageBubble(part.text, false, true);
                    currentBubbleElement.id = currentMessageId;
                    messagesDiv.appendChild(currentBubbleElement);
                } else {
                    // Update the existing message bubble with accumulated text
                    const existingText = currentBubbleElement.querySelector(".bubble-text").textContent;
                    const cleanText = existingText.replace(/\.\.\.$/, '');
                    updateMessageBubble(currentBubbleElement, cleanText + part.text, true);
                }

                scrollToBottom();
            }
        }
    }
};
```

> 📖 **Demo Implementation**: See the complete WebSocket message handler in [`app.js:297-576`](https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/app.js#L297-L576)

### Optimization for Audio Transmission

Base64-encoded binary audio in JSON significantly increases payload size.
For production applications, use a single WebSocket connection with both binary frames (for audio) and text frames (for metadata):

**Usage:**

```python
async for event in runner.run_live(...):
    # Check for binary audio
    has_audio = (
        event.content and
        event.content.parts and
        any(p.inline_data for p in event.content.parts)
    )

    if has_audio:
        # Send audio via binary WebSocket frame
        for part in event.content.parts:
            if part.inline_data:
                await websocket.send_bytes(part.inline_data.data)

        # Send metadata only (much smaller)
        metadata_json = event.model_dump_json(
            exclude={'content': {'parts': {'__all__': {'inline_data'}}}},
            by_alias=True
        )
        await websocket.send_text(metadata_json)
    else:
        # Text-only events can be sent as JSON
        await websocket.send_text(event.model_dump_json(exclude_none=True, by_alias=True))
```

This approach reduces bandwidth by ~75% for audio-heavy streams while maintaining full event metadata.
## Automatic Tool Execution in run_live()

!!! note "Source Reference"

    See automatic tool execution implementation in [`functions.py`](https://github.com/google/adk-python/blob/main/src/google/adk/flows/llm_flows/functions.py)

One of the most powerful features of ADK's `run_live()` is **automatic tool execution**.
Unlike the raw Gemini Live API, which requires you to manually handle tool calls and responses, ADK abstracts this complexity entirely.
### The Challenge with Raw Live API

When using the Gemini Live API directly (without ADK), tool use requires manual orchestration:

1.
**Receive** function calls from the model
2.
**Execute** the tools yourself
3.
**Format** function responses correctly
4.
**Send** responses back to the model

This creates significant implementation overhead, especially in streaming contexts where you need to handle multiple concurrent tool calls, manage errors, and coordinate with ongoing audio/text streams.
### How ADK Simplifies Tool Use

With ADK, tool execution becomes declarative.
Simply define tools on your Agent:

```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/google_search_agent/agent.py#L11-L16" target="_blank">agent.py:11-16</a>'
import os
from google.adk.agents import Agent
from google.adk.tools import google_search

agent = Agent(
    name="google_search_agent",
    model=os.getenv("DEMO_AGENT_MODEL", "gemini-2.5-flash-native-audio-preview-09-2025"),
    tools=[google_search],
    instruction="You are a helpful assistant that can search the web."
)
```

When you call `runner.run_live()`, ADK automatically:

- **Detects** when the model returns function calls in streaming responses
- **Executes** tools in parallel for maximum performance
- **Handles** before/after tool callbacks for custom logic
- **Formats** function responses according to Live API requirements
- **Sends** responses back to the model seamlessly
- **Yields** both function call and response events to your application

### Tool Execution Events

When tools execute, you'll receive events through the `run_live()` async generator:

**Usage:**

```python
async for event in runner.run_live(...):
    # Function call event - model requesting tool execution
    if event.get_function_calls():
        print(f"Model calling: {event.get_function_calls()[0].name}")

    # Function response event - tool execution result
    if event.get_function_responses():
        print(f"Tool result: {event.get_function_responses()[0].response}")
```

You don't need to handle the execution yourself—ADK does it automatically.
You just observe the events as they flow through the conversation.
!!! note "Learn More"

    The bidi-demo sends all events (including function calls and responses) directly to the WebSocket client without server-side filtering.
This allows the client to observe tool execution in real-time through the event stream.
See the downstream task in [`main.py:178-191`](https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L178-L191)

### Long-Running and Streaming Tools

ADK supports advanced tool patterns that integrate seamlessly with `run_live()`:

**Long-Running Tools**: Tools that require human approval or take extended time to complete.
Mark them with `is_long_running=True`.
In resumable async flows, ADK can pause after long-running calls.
In live flows, streaming continues; `long_running_tool_ids` indicate pending operations and clients can display appropriate UI.
**Streaming Tools**: Tools that accept an `input_stream` parameter with type `LiveRequestQueue` can send real-time updates back to the model during execution, enabling progressive responses.
!!! note "How Streaming Tools Work"

    When you call `runner.run_live()`, ADK inspects your agent's tools at initialization (lines 828-865 in `runners.py`) to identify streaming tools by checking parameter type annotations for `LiveRequestQueue`.
**Queue creation and lifecycle**:

    1.
**Creation**: ADK creates an `ActiveStreamingTool` with a dedicated `LiveRequestQueue` for each streaming tool at the start of `run_live()` (before processing any events)
    2.
**Storage**: These queues are stored in `invocation_context.active_streaming_tools[tool_name]` for the duration of the invocation
    3.
**Injection**: When the model calls the tool, ADK automatically injects the tool's queue as the `input_stream` parameter (lines 238-253 in `function_tool.py`)
    4.
**Usage**: The tool can use this queue to send real-time updates back to the model during execution
    5.
**Lifecycle**: The queues persist for the entire `run_live()` invocation (one InvocationContext = one `run_live()` call) and are destroyed when `run_live()` exits

    **Queue distinction**:

    - **Main queue** (`live_request_queue` parameter): Created by your application, used for client-to-model communication
    - **Tool queues** (`active_streaming_tools[tool_name].stream`): Created automatically by ADK, used for tool-to-model communication during execution

    Both types of queues are `LiveRequestQueue` instances, but they serve different purposes in the streaming architecture.
This enables tools to provide incremental updates, progress notifications, or partial results during long-running operations.
**Code reference**: See `runners.py:828-865` (tool detection) and `function_tool.py:238-253` (parameter injection) for implementation details.
See the [Tools Guide](https://google.github.io/adk-docs/tools/) for implementation examples.
### Key Takeaway

The difference between raw Live API tool use and ADK is stark:

| Aspect | Raw Live API | ADK `run_live()` |
|--------|--------------|------------------|
| **Tool Declaration** | Manual schema definition | Automatic from Python functions |
| **Tool Execution** | Manual handling in app code | Automatic parallel execution |
| **Response Formatting** | Manual JSON construction | Automatic |
| **Error Handling** | Manual try/catch and formatting | Automatic capture and reporting |
| **Streaming Integration** | Manual coordination | Automatic event yielding |
| **Developer Experience** | Complex, error-prone | Declarative, simple |

This automatic handling is one of the core value propositions of ADK—it transforms the complexity of Live API tool use into a simple, declarative developer experience.
## InvocationContext: The Execution State Container

!!! note "Source Reference"

    See InvocationContext implementation in [`invocation_context.py`](https://github.com/google/adk-python/blob/main/src/google/adk/agents/invocation_context.py)

While `run_live()` returns an AsyncGenerator for consuming events, internally it creates and manages an `InvocationContext`—ADK's unified state carrier that encapsulates everything needed for a complete conversation invocation.
**One InvocationContext corresponds to one `run_live()` loop**—it's created when you call `run_live()` and persists for the entire streaming session.
Think of it as a traveling notebook that accompanies a conversation from start to finish, collecting information, tracking progress, and providing context to every component along the way.
It's ADK's runtime implementation of the Context concept, providing the execution-time state and services needed during a live conversation.
For a broader overview of context in ADK, see [Context in ADK](https://google.github.io/adk-docs/context/).
### What is an Invocation?

An **invocation** represents a complete interaction cycle:

- Starts with user input (text, audio, or control signal)
- May involve one or multiple agent calls
- Ends when a final response is generated or when explicitly terminated
- Is orchestrated by `runner.run_live()` or `runner.run_async()`

This is distinct from an **agent call** (execution of a single agent's logic) and a **step** (a single LLM call plus any resulting tool executions).
The hierarchy looks like this:

```text
   ┌─────────────────────── invocation ──────────────────────────┐
   ┌──────────── llm_agent_call_1 ────────────┐ ┌─ agent_call_2 ─┐
   ┌──── step_1 ────────┐ ┌───── step_2 ──────┐
   [call_llm] [call_tool] [call_llm] [transfer]
```

### Who Uses InvocationContext?

InvocationContext serves different audiences at different levels:

- **ADK's internal components** (primary users): Runner, Agent, LLMFlow, and GeminiLlmConnection all receive, read from, and write to the InvocationContext as it flows through the stack.
This shared context enables seamless coordination without tight coupling.
- **Application developers** (indirect beneficiaries): You don't typically create or manipulate InvocationContext directly in your application code.
Instead, you benefit from the clean, simplified APIs that InvocationContext enables behind the scenes—like the elegant `async for event in runner.run_live()` pattern.
- **Tool and callback developers** (direct access): When you implement custom tools or callbacks, you receive InvocationContext as a parameter.
This gives you direct access to conversation state, session services, and control flags (like `end_invocation`) to implement sophisticated behaviors.
#### What InvocationContext Contains

When you implement custom tools or callbacks, you receive InvocationContext as a parameter.
Here's what's available to you:

**Essential Fields for Tool/Callback Developers:**

- **`context.invocation_id`**: Current invocation identifier (unique per `run_live()` call)
- **`context.session`**:
  - **`context.session.events`**: All events in the session history (across all invocations)
  - **`context.session.state`**: Persistent key-value store for session data
  - **`context.session.user_id`**: User identity
- **`context.run_config`**: Current streaming configuration (response modalities, transcription settings, cost limits)
- **`context.end_invocation`**: Set this to `True` to immediately terminate the conversation (useful for error handling or policy enforcement)

**Example Use Cases in Tool Development:**

```python
# Example: Comprehensive tool implementation showing common InvocationContext patterns
def my_tool(context: InvocationContext, query: str):
    # Access user identity
    user_id = context.session.user_id

    # Check if this is the user's first message
    event_count = len(context.session.events)
    if event_count == 0:
        return "Welcome! This is your first message."

    # Access conversation history
    recent_events = context.session.events[-5:]  # Last 5 events

    # Access persistent session state
    # Session state persists across invocations (not just this streaming session)
    user_preferences = context.session.state.get('user_preferences', {})

    # Update session state (will be persisted)
    context.session.state['last_query_time'] = datetime.now().isoformat()

    # Access services for persistence
    if context.artifact_service:
        # Store large files/audio
        await context.artifact_service.save_artifact(
            app_name=context.session.app_name,
            user_id=context.session.user_id,
            session_id=context.session.id,
            filename="result.bin",
            artifact=types.Part(inline_data=types.Blob(mime_type="application/octet-stream", data=data)),
        )

    # Process the query with context
    result = process_query(query, context=recent_events, preferences=user_preferences)

    # Terminate conversation in specific scenarios
    if result.get('error'):
        # Processing error - stop conversation
        context.end_invocation = True

    return result
```

Understanding InvocationContext is essential for grasping how ADK maintains state, coordinates execution, and enables advanced features like multi-agent workflows and resumability.
Even if you never touch it directly, knowing what flows through your application helps you design better agents and debug issues more effectively.
## Best Practices for Multi-Agent Workflows

ADK's bidirectional streaming supports three agent architectures: **single agent** (one agent handles the entire conversation), **multi-agent with sub-agents** (a coordinator agent dynamically routes to specialist agents using `transfer_to_agent`), and **sequential workflow agents** (agents execute in a fixed pipeline using `task_completed`).
This section focuses on best practices for sequential workflows, where understanding agent transitions and state sharing is crucial for smooth BIDI communication.
!!! note "Learn More"

    For comprehensive coverage of multi-agent patterns, see [Workflow Agents as Orchestrators](https://google.github.io/adk-docs/agents/multi-agents/#workflow-agents-as-orchestrators) in the ADK documentation.
When building multi-agent systems with ADK, understanding how agents transition and share state during live streaming is crucial for smooth BIDI communication.
### SequentialAgent with BIDI Streaming

`SequentialAgent` enables workflow pipelines where agents execute one after another.
Each agent completes its task before the next one begins.
The challenge with live streaming is determining when an agent has finished processing continuous audio or video input.
!!! note "Source Reference"

    See SequentialAgent implementation in [`sequential_agent.py:119-159`](https://github.com/google/adk-python/blob/main/src/google/adk/agents/sequential_agent.py#L119-L159)

**How it works:**

ADK automatically adds a `task_completed()` function to each agent in the sequence.
When the model calls this function, it signals completion and triggers the transition to the next agent:

**Usage:**

```python
# SequentialAgent automatically adds this tool to each sub-agent
def task_completed():
    """
    Signals that the agent has successfully completed the user's question
    or task.
    """
    return 'Task completion signaled.'
```

### Recommended Pattern: Transparent Sequential Flow

The key insight is that **agent transitions happen transparently** within the same `run_live()` event stream.
Your application doesn't need to manage transitions—just consume events uniformly:

**Usage:**

```python
async def handle_sequential_workflow():
    """Recommended pattern for SequentialAgent with BIDI streaming."""

    # 1. Single queue shared across all agents in the sequence
    queue = LiveRequestQueue()

    # 2. Background task captures user input continuously
    async def capture_user_input():
        while True:
            # Your logic to read audio from microphone
            audio_chunk = await microphone.read()
            queue.send_realtime(
                blob=types.Blob(data=audio_chunk, mime_type="audio/pcm")
            )

    input_task = asyncio.create_task(capture_user_input())

    try:
        # 3. Single event loop handles ALL agents seamlessly
        async for event in runner.run_live(
            user_id="user_123",
            session_id="session_456",
            live_request_queue=queue,
        ):
            # Events flow seamlessly across agent transitions
            current_agent = event.author

            # Handle audio and text output
            if event.content and event.content.parts:
                for part in event.content.parts:
                    # Check for audio data
                    if part.inline_data and part.inline_data.mime_type.startswith("audio/"):
                        # Your logic to play audio
            await play_audio(part.inline_data.data)

                    # Check for text data
                    if part.text:
                        await display_text(f"[{current_agent}] {part.text}")

            # No special transition handling needed!

    finally:
        input_task.cancel()
        queue.close()
```

### Event Flow During Agent Transitions

Here's what your application sees when agents transition:

```text
# Agent 1 (Researcher) completes its work
Event: author="researcher", text="I've gathered all the data."
Event: author="researcher", function_call: task_completed()
Event: author="researcher", function_response: task_completed

# --- Automatic transition (invisible to your code) ---

# Agent 2 (Writer) begins
Event: author="writer", text="Let me write the report based on the research..."
Event: author="writer", text=" The findings show..."
Event: author="writer", function_call: task_completed()
Event: author="writer", function_response: task_completed

# --- Automatic transition ---

# Agent 3 (Reviewer) begins - the last agent in sequence
Event: author="reviewer", text="Let me review the report..."
Event: author="reviewer", text="The report looks good. All done!"
Event: author="reviewer", function_call: task_completed()
Event: author="reviewer", function_response: task_completed

# --- Last agent completed: run_live() exits ---
# Your async for loop ends here
```

### Design Principles

#### 1.
Single Event Loop

Use one event loop for all agents in the sequence:

**Usage:**

```python
# ✅ CORRECT: One loop handles all agents
async for event in runner.run_live(...):
    # Your event handling logic here
    await handle_event(event)  # Works for Agent1, Agent2, Agent3...

# ❌ INCORRECT: Don't break the loop or create multiple loops
for agent in agents:
    async for event in runner.run_live(...):  # WRONG!
        ...
```

#### 2.
Persistent Queue

The same `LiveRequestQueue` serves all agents:

```text
# User input flows to whichever agent is currently active
User speaks → Queue → Agent1 (researcher)
                ↓
User speaks → Queue → Agent2 (writer)
                ↓
User speaks → Queue → Agent3 (reviewer)
```

**Don't create new queues per agent:**

```python
# ❌ INCORRECT: New queue per agent
for agent in agents:
    new_queue = LiveRequestQueue()  # WRONG!

# ✅ CORRECT: Single queue for entire workflow
queue = LiveRequestQueue()
async for event in runner.run_live(live_request_queue=queue):
    ...
```

#### 3.
Agent-Aware UI (Optional)

Track which agent is active for better user experience:

**Usage:**

```python
current_agent_name = None

async for event in runner.run_live(...):
    # Detect agent transitions
    if event.author and event.author != current_agent_name:
        current_agent_name = event.author
        # Your logic to update UI indicator
        await update_ui_indicator(f"Now: {current_agent_name}")

    # Your event handling logic here
    await handle_event(event)
```

#### 4.
Transition Notifications

Optionally notify users when agents hand off:

**Usage:**

```python
async for event in runner.run_live(...):
    # Detect task completion (transition signal)
    if event.content and event.content.parts:
        for part in event.content.parts:
            if (part.function_response and
                part.function_response.name == "task_completed"):
                # Your logic to display transition notification
                await display_notification(
                    f"✓ {event.author} completed. Handing off to next agent..."
                )
                continue

    # Your event handling logic here
    await handle_event(event)
```

### Key Differences: transfer_to_agent vs task_completed

Understanding these two functions helps you choose the right multi-agent pattern:

| Function | Agent Pattern | When `run_live()` Exits | Use Case |
|----------|--------------|----------------------|----------|
| `transfer_to_agent` | Coordinator (dynamic routing) | `LiveRequestQueue.close()` | Route user to specialist based on intent |
| `task_completed` | Sequential (pipeline) | `LiveRequestQueue.close()` or `task_completed` of the last agent | Fixed workflow: research → write → review |

**transfer_to_agent example:**

```text
# Coordinator routes based on user intent
User: "I need help with billing"
Event: author="coordinator", function_call: transfer_to_agent(agent_name="billing")
# Stream continues with billing agent - same run_live() loop
Event: author="billing", text="I can help with your billing question..."
```

**task_completed example:**

```text
# Sequential workflow progresses through pipeline
Event: author="researcher", function_call: task_completed()
# Current agent exits, next agent in sequence begins
Event: author="writer", text="Based on the research..."
```

### Best Practices Summary

| Practice | Reason |
|----------|--------|
| Use single event loop | ADK handles transitions internally |
| Keep queue alive across agents | Same queue serves all sequential agents |
| Track `event.author` | Know which agent is currently responding |
| Don't reset session/context | Conversation state persists across agents |
| Handle events uniformly | All agents produce the same event types |
| Let `task_completed` signal transitions | Don't manually manage sequential flow |

The SequentialAgent design ensures smooth transitions—your application simply sees a continuous stream of events from different agents in sequence, with automatic handoffs managed by ADK.
## Summary

이 파트에서 ADK의 Bidi-streaming 아키텍처에서 Event 처리를 마스터했습니다.
Agent가 생성하는 다양한 Event 타입—text 응답, audio 청크, transcriptions, tool calls, control 신호—을 탐구하고 각 Event 타입을 효과적으로 처리하는 방법을 배웠습니다.
이제 자연스러운 대화 흐름을 위한 interruption 및 turn completion 신호 처리, Pydantic의 model serialization을 사용한 네트워크 전송을 위한 Event 직렬화, agent workflow를 단순화하기 위한 ADK의 자동 tool 실행 활용, 고급 state management 시나리오를 위한 InvocationContext 접근 방법을 이해했습니다.
이러한 Event 처리 패턴을 통해 사용자에게 실시간 피드백을 제공하는 반응형 streaming 애플리케이션을 구축할 준비가 되었습니다.
다음으로 multimodal interactions, session resumption, cost controls를 포함하여 RunConfig를 통해 정교한 streaming 동작을 구성하는 방법을 배우게 됩니다.
---

← [Previous: Part 2 - Sending Messages with LiveRequestQueue](part2.md) | [Next: Part 4 - Understanding RunConfig](part4.md) →
