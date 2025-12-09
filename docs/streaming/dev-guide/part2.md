---
**파일 요약**

이 파일은 ADK Bidi-streaming에서 `LiveRequestQueue`를 사용하여 agent에게 메시지를 보내는 방법을 설명하는 가이드입니다.
주요 내용은 다음과 같습니다:

1.
**LiveRequestQueue와 LiveRequest**: text, audio, control 신호를 단일 통합 인터페이스로 처리하는 `LiveRequestQueue`와 `LiveRequest` 메시지 모델을 소개합니다.
2.
**다양한 메시지 유형 전송**: `send_content()`로 text 전송, `send_realtime()`로 audio/image/video 스트리밍, activity 신호로 대화 턴 제어, control 신호로 세션 종료하는 방법을 설명합니다.
3.
**동시성 및 스레드 안전성**: async queue 관리, event loop 스레드 안전성, async 컨텍스트에서 queue 생성하는 모범 사례를 다룹니다.
4.
**메시지 순서 보장**: FIFO 순서, coalescing 없음, unbounded queue의 특성과 프로덕션 환경에서의 고려사항을 설명합니다.
이 가이드는 async event loop 내에서 multimodal 입력을 원활하게 처리하는 반응형 스트리밍 애플리케이션을 구축하는 데 필수적인 지식을 제공합니다.
---

# Part 2: LiveRequestQueue로 메시지 전송하기

Part 1에서 ADK Bidi-streaming 애플리케이션의 4단계 라이프사이클을 배웠습니다.
이 파트는 upstream 흐름에 중점을 둡니다—애플리케이션이 `LiveRequestQueue`를 사용하여 agent에게 메시지를 보내는 방법.
다른 메시지 유형에 다른 엔드포인트나 채널이 필요한 전통적인 API와 달리, ADK는 `LiveRequestQueue`와 `LiveRequest` 메시지 모델을 통해 단일 통합 인터페이스를 제공합니다.
이 파트는 다음을 다룹니다:

- **메시지 유형**: `send_content()`를 통한 text 전송, `send_realtime()`를 통한 audio/image/video 스트리밍, activity 신호로 대화 턴 제어, control 신호로 세션 우아하게 종료
- **동시성 패턴**: async queue 관리 및 event-loop 스레드 안전성 이해
- **모범 사례**: async 컨텍스트에서 queue 생성, 적절한 리소스 정리 보장, 메시지 순서 보장 이해
- **문제 해결**: 메시지가 처리되지 않음 및 queue 라이프사이클 문제와 같은 일반적인 문제 진단

`LiveRequestQueue`를 이해하는 것은 async event loop 내에서 multimodal 입력을 원활하게 처리하는 반응형 스트리밍 애플리케이션을 구축하는 데 필수적입니다.
## LiveRequestQueue와 LiveRequest

`LiveRequestQueue`는 스트리밍 대화에서 Agent에게 메시지를 보내는 주요 인터페이스입니다.
text, audio, control 신호에 대한 별도 채널을 관리하는 대신, ADK는 단일 우아한 API를 통해 모든 메시지 유형을 처리하는 통합 `LiveRequest` 컨테이너를 제공합니다:

```python title='Source reference: <a href="https://github.com/google/adk-python/blob/0b1784e0/src/google/adk/agents/live_request_queue.py" target="_blank">live_request_queue.py</a>'
class LiveRequest(BaseModel):
    content: Optional[Content] = None           # Text-based content and structured data
    blob: Optional[Blob] = None                 # Audio/video data and binary streams
    activity_start: Optional[ActivityStart] = None  # Signal start of user activity
    activity_end: Optional[ActivityEnd] = None      # Signal end of user activity
    close: bool = False                         # Graceful connection termination signal
```

이 간소화된 설계는 접하게 될 모든 스트리밍 시나리오를 처리합니다.
`content` 및 `blob` 필드는 다른 데이터 유형을 처리하고, `activity_start` 및 `activity_end` 필드는 activity 신호를 가능하게 하며, `close` 플래그는 우아한 종료 의미를 제공합니다.
`content`와 `blob` 필드는 상호 배타적입니다—LiveRequest당 하나만 설정할 수 있습니다.
ADK는 클라이언트 측에서 이를 강제하지 않으며 설정된 경우 둘 다 보내려고 시도하지만, Live API 백엔드는 검증 오류로 이를 거부합니다.
ADK의 편의 메서드 `send_content()` 및 `send_realtime()`는 하나의 필드만 설정하여 이 제약 조건을 자동으로 보장하므로, **이러한 메서드를 사용하는 것(수동으로 `LiveRequest` 객체를 생성하는 것보다)이 권장되는 접근 방식**입니다.
다음 다이어그램은 다양한 메시지 유형이 애플리케이션에서 `LiveRequestQueue` 메서드를 통해 `LiveRequest` 컨테이너로, 그리고 마지막으로 Live API로 흐르는 방법을 보여줍니다:

```mermaid
graph LR
    subgraph "Application"
        A1[User Text Input]
        A2[Audio Stream]
        A3[Activity Signals]
        A4[Close Signal]
    end

    subgraph "LiveRequestQueue Methods"
        B1[send_content<br/>Content]
        B2[send_realtime<br/>Blob]
        B3[send_activity_start<br/>ActivityStart]
        B3b[send_activity_end<br/>ActivityEnd]
        B4[close<br/>close=True]
    end

    subgraph "LiveRequest Container"
        C1[content: Content]
        C2[blob: Blob]
        C3[activity_start/end]
        C4[close: bool]
    end

    subgraph "Gemini Live API"
        D[WebSocket Connection]
    end

    A1 --> B1 --> C1 --> D
    A2 --> B2 --> C2 --> D
    A3 --> B3 --> C3 --> D
    A3 --> B3b --> C3
    A4 --> B4 --> C4 --> D
```

## 다양한 메시지 유형 전송하기

`LiveRequestQueue`는 agent에게 다양한 메시지 유형을 보내기 위한 편리한 메서드를 제공합니다.
이 섹션은 text 메시지, audio/video 스트리밍, 수동 턴 제어를 위한 activity 신호, 세션 종료에 대한 실용적인 패턴을 보여줍니다.
### send_content(): Turn-by-Turn로 Text 전송

`send_content()` 메서드는 turn-by-turn 모드로 text 메시지를 보냅니다.
여기서 각 메시지는 개별 대화 턴을 나타냅니다.
이것은 모델에 완전한 턴을 신호하여 즉각적인 응답 생성을 트리거합니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L157-L158" target="_blank">main.py:157-158</a>'
content = types.Content(parts=[types.Part(text=json_message["text"])])
live_request_queue.send_content(content)
```

**ADK Bidi-streaming에서 Content와 Part 사용:**

- **`Content`** (`google.genai.types.Content`): 대화에서 단일 메시지 또는 턴을 나타내는 컨테이너입니다.
완전한 메시지를 구성하는 `Part` 객체 배열을 보유합니다.
- **`Part`** (`google.genai.types.Part`): 메시지 내의 개별 콘텐츠 조각입니다.
Live API를 사용한 ADK Bidi-streaming의 경우 다음을 사용합니다:
  - `text`: 모델에 보내는 text 콘텐츠(코드 포함)

실제로 대부분의 메시지는 ADK Bidi-streaming에 대해 단일 text Part를 사용합니다.
다중 파트 구조는 다음과 같은 시나리오를 위해 설계되었습니다:
- function 응답과 text 혼합 (ADK가 자동으로 처리)
- 구조화된 데이터와 text 설명 결합
- 새로운 콘텐츠 유형에 대한 향후 확장성

Live API의 경우 multimodal 입력(audio/video)은 다른 메커니즘을 사용합니다(아래 `send_realtime()` 참조), 다중 파트 Content가 아닙니다.
!!! note "Content and Part usage in ADK Bidi-streaming"
    
    Gemini API `Part` 유형은 많은 필드(`inline_data`, `file_data`, `function_call`, `function_response` 등)를 지원하지만, 대부분은 ADK가 자동으로 처리하거나 Live API에서 다른 메커니즘을 사용합니다:
    
    - **Function calls**: ADK는 function calling 루프를 자동으로 처리합니다—모델에서 function 호출을 받고, 등록된 함수를 실행하고, 응답을 다시 보냅니다.
이를 수동으로 구성하지 않습니다.
- **Images/Video**: `inline_data`와 함께 `send_content()`를 사용하지 마세요.
대신 연속 스트리밍을 위해 `send_realtime(Blob(mime_type="image/jpeg", data=...))`를 사용하세요.
[Part 5: How to Use Image and Video](part5.md#how-to-use-image-and-video)를 참조하세요.
### send_realtime(): 실시간으로 Audio, Image 및 Video 전송

`send_realtime()` 메서드는 주로 audio, image 및 video인 바이너리 데이터 스트림을 보냅니다.
이것은 `Blob` 유형을 통해 흐르며 realtime 모드에서 전송을 처리합니다.
turn-by-turn 모드로 처리되는 text 콘텐츠와 달리, blob은 데이터가 청크로 도착하는 연속 스트리밍 시나리오를 위해 설계되었습니다.
원시 바이트를 제공하면 Pydantic이 JSON 직렬화 중에 base64 인코딩을 자동으로 처리하여 안전한 네트워크 전송을 보장합니다(`LiveRequest.model_config`에 구성됨).
MIME 유형은 모델이 콘텐츠 형식을 이해하는 데 도움이 됩니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L141-L145" target="_blank">main.py:141-145</a>'
audio_blob = types.Blob(
    mime_type="audio/pcm;rate=16000",
    data=audio_data
)
live_request_queue.send_realtime(audio_blob)
```

!!! note "Learn More"
    
    audio, image 및 video 사양, 형식 및 모범 사례에 대한 자세한 내용은 [Part 5: How to Use Audio, Image and Video](part5.md)를 참조하세요.
### Activity Signals

Activity 신호(`ActivityStart`/`ActivityEnd`)는 `RunConfig`에서 자동(서버 측) Voice Activity Detection이 **명시적으로 비활성화된 경우에만** 보낼 수 있습니다.
애플리케이션에 수동 voice activity 제어가 필요한 경우 사용합니다:

- **Push-to-talk 인터페이스**: 사용자가 말하는 시기를 명시적으로 제어합니다(예: 버튼을 누르고 있음)
- **시끄러운 환경**: 배경 소음으로 인해 자동 VAD가 신뢰할 수 없으므로 클라이언트 측 VAD 또는 수동 제어를 사용합니다
- **클라이언트 측 VAD**: 클라이언트에서 자체 VAD 알고리즘을 구현하여 음성이 감지될 때만 audio를 보내 네트워크 오버헤드를 줄입니다
- **사용자 정의 상호작용 패턴**: 제스처 트리거 상호작용 또는 시간 기반 audio 세그먼트와 같은 비음성 시나리오

**activity 신호가 모델에 알려주는 것:**

- `ActivityStart`: "사용자가 지금 말하고 있습니다 - 처리를 위해 audio를 누적하기 시작하세요"
- `ActivityEnd`: "사용자가 말을 마쳤습니다 - 누적된 audio를 처리하고 응답을 생성하세요"

이러한 신호 없이(VAD가 비활성화된 경우) 모델은 언제 음성 듣기를 시작/중지해야 하는지 모르므로 턴 경계를 명시적으로 표시해야 합니다.
**Activity 신호 전송:**

```python
from google.genai import types

# 수동 activity 신호 패턴 (예: push-to-talk)
live_request_queue.send_activity_start()  # 신호: 사용자가 말하기 시작함

# 사용자가 talk 버튼을 누르고 있는 동안 audio 청크 스트리밍
while user_is_holding_button:
    audio_blob = types.Blob(mime_type="audio/pcm;rate=16000", data=audio_chunk)
    live_request_queue.send_realtime(audio_blob)

live_request_queue.send_activity_end()  # 신호: 사용자가 말하기 중지함
```

**기본 동작(자동 VAD):** activity 신호를 보내지 않으면 Live API의 내장 VAD가 `send_realtime()`를 통해 보낸 audio 스트림에서 음성 경계를 자동으로 감지합니다.
이것은 대부분의 애플리케이션에 권장되는 접근 방식입니다.
!!! note "Learn More"
    
    자동 VAD와 수동 activity 신호의 자세한 비교, VAD를 비활성화해야 하는 경우 및 모범 사례를 포함하여 [Part 5: Voice Activity Detection](part5.md#voice-activity-detection-vad)을 참조하세요.
### Control Signals

`close` 신호는 스트리밍 세션에 대한 우아한 종료 의미를 제공합니다.
시스템에 모델 연결을 깔끔하게 닫고 Bidi-stream을 종료하도록 신호를 보냅니다.
ADK Bidi-streaming에서 애플리케이션은 `close` 신호를 명시적으로 보낼 책임이 있습니다:

**BIDI 모드에서 수동 종료:** `StreamingMode.BIDI`(Bidi-streaming)를 사용할 때 애플리케이션은 세션이 종료되거나 오류가 발생할 때 수동으로 `close()`를 호출해야 합니다.
이 방법은 세션 리소스 사용을 최소화합니다.
**SSE 모드에서 자동 종료:** 레거시 `StreamingMode.SSE`(Bidi-streaming 아님)를 사용할 때 ADK는 모델로부터 `turn_complete=True` 이벤트를 받으면 queue에서 자동으로 `close()`를 호출합니다(`base_llm_flow.py:754` 참조).
각 모드를 사용하는 경우에 대한 자세한 비교는 [Part 4: Understanding RunConfig](part4.md#streamingmode-bidi-or-sse)를 참조하세요.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L195-L213" target="_blank">main.py:195-213</a>'
try:
    logger.debug("Starting asyncio.gather for upstream and downstream tasks")
    await asyncio.gather(
        upstream_task(),
        downstream_task()
    )
    logger.debug("asyncio.gather completed normally")
except WebSocketDisconnect:
    logger.debug("Client disconnected normally")
except Exception as e:
    logger.error(f"Unexpected error in streaming tasks: {e}", exc_info=True)
finally:
    # Always close the queue, even if exceptions occurred
    logger.debug("Closing live_request_queue")
    live_request_queue.close()
```

**close()를 호출하지 않으면 어떻게 되나요?**

ADK가 로컬 리소스를 자동으로 정리하지만, BIDI 모드에서 `close()`를 호출하지 않으면 Live API에 우아한 종료 신호를 보낼 수 없으며, 그러면 일정 시간 후 갑작스러운 연결 끊김이 발생합니다.
이것은 애플리케이션이 완료되었음에도 불구하고 클라우드 서비스에서 열려 있는 "좀비" Live API 세션으로 이어질 수 있습니다.
이러한 고립된 세션은 최종적으로 타임아웃될 때까지 할당량 제한에 계속 계산되므로 애플리케이션이 처리할 수 있는 동시 세션 수를 크게 줄일 수 있습니다.
!!! note "Learn More"
    
    `break` vs `continue` 사용 시기 및 다양한 오류 유형 처리를 포함한 스트리밍 중 포괄적인 오류 처리 패턴은 [Part 3: Error Events](part3.md#error-events)를 참조하세요.
## 동시성 및 스레드 안전성

`LiveRequestQueue`가 동시성을 처리하는 방법을 이해하는 것은 안정적인 스트리밍 애플리케이션을 구축하는 데 필수적입니다.
queue는 `asyncio.Queue`를 기반으로 구축되어 있으며, 이는 **동일한 event loop 스레드 내에서** 동시 액세스에 안전하다는 것을 의미합니다(일반적인 경우).
그러나 **다른 스레드에서** 호출될 때는 특별한 처리가 필요합니다(고급 경우).
이 섹션은 `LiveRequestQueue`의 API 뒤에 있는 설계 선택, 추가 예방 조치 없이 안전하게 사용할 수 있는 경우, `loop.call_soon_threadsafe()`와 같은 스레드 안전 메커니즘이 필요한 경우를 설명합니다.
### Async Queue 관리

`LiveRequestQueue`는 기본 queue가 비동기적으로 소비되더라도 async 메서드 대신 동기 메서드(`send_content()`, `send_realtime()`)를 사용합니다.
이 설계 선택은 `asyncio.Queue.put_nowait()`를 사용합니다—`await`가 필요하지 않은 논블로킹 작업입니다.
**왜 동기 send 메서드인가?** 편의성과 단순성.
`await` 없이 async 코드의 어디서나 호출할 수 있습니다:

```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L129-L158" target="_blank">main.py:129-158</a>'
async def upstream_task() -> None:
    """Receives messages from WebSocket and sends to LiveRequestQueue."""
    while True:
        message = await websocket.receive()

        if "bytes" in message:
            audio_data = message["bytes"]
            audio_blob = types.Blob(
                mime_type="audio/pcm;rate=16000",
                data=audio_data
            )
            live_request_queue.send_realtime(audio_blob)

        elif "text" in message:
            text_data = message["text"]
            json_message = json.loads(text_data)

            if json_message.get("type") == "text":
                content = types.Content(parts=[types.Part(text=json_message["text"])])
                live_request_queue.send_content(content)
```

이 패턴은 async I/O 작업과 동기 CPU 작업을 자연스럽게 혼합합니다.
send 메서드는 블로킹 없이 즉시 반환되어 애플리케이션이 반응성을 유지할 수 있습니다.
#### 모범 사례: Async 컨텍스트에서 Queue 생성

올바른 event loop를 사용하도록 async 컨텍스트(async 함수 또는 coroutine) 내에서 항상 `LiveRequestQueue`를 생성하세요:

```python
# ✅ 권장 - async 컨텍스트에서 생성
async def main():
    queue = LiveRequestQueue()  # async 컨텍스트의 기존 event loop 사용
    # 이것이 선호되는 패턴입니다 - queue가 스트리밍 작업을 실행할
    # 올바른 event loop를 사용하도록 보장합니다

# ❌ 권장하지 않음 - 자동으로 event loop 생성
queue = LiveRequestQueue()  # 작동하지만 ADK가 새 loop를 자동 생성
# 이것은 ADK의 안전 메커니즘으로 인해 작동하지만, 복잡한 애플리케이션이나
# 다중 스레드 시나리오에서 loop 조정 문제를 일으킬 수 있습니다
```

**이것이 중요한 이유:** `LiveRequestQueue`는 인스턴스화될 때 event loop가 존재해야 합니다.
ADK는 존재하지 않으면 loop를 자동 생성하는 안전 메커니즘을 포함하지만, 이것에 의존하면 다중 스레드 시나리오나 사용자 정의 event loop 구성에서 예기치 않은 동작을 일으킬 수 있습니다.
## 메시지 순서 보장

`LiveRequestQueue`는 예측 가능한 메시지 전달 동작을 제공합니다:

| 보장 | 설명 | 영향 |
|-----------|-------------|--------|
| **FIFO 순서** | 전송 순서대로 메시지 처리 (기본 `asyncio.Queue`에 의해 보장됨) | 대화 컨텍스트 및 상호작용 일관성 유지 |
| **Coalescing 없음** | 각 메시지가 독립적으로 전달됨 | 자동 batching 없음—각 send 작업이 하나의 요청을 생성함 |
| **기본적으로 Unbounded** | Queue가 블로킹 없이 무제한 메시지를 수락함 | **장점**: 클라이언트 코드 단순화 (전송 시 블로킹 없음)<br>**위험**: 처리보다 빠르게 전송하면 메모리 증가<br>**완화**: 프로덕션에서 queue 깊이 모니터링 |

> **프로덕션 팁**: 높은 처리량의 audio/video 스트리밍의 경우 `live_request_queue._queue.qsize()`를 모니터링하여 백프레셔를 감지하세요.
queue 깊이가 지속적으로 증가하면 전송 속도를 늦추거나 batching을 구현하세요.
참고: `_queue`는 내부 속성이며 향후 릴리스에서 변경될 수 있습니다.
주의해서 사용하세요.
## 요약

이 파트에서 async event loop 내에서 ADK 스트리밍 agent에게 메시지를 보내기 위한 통합 인터페이스를 `LiveRequestQueue`가 제공하는 방법을 배웠습니다.
`LiveRequest` 메시지 모델을 다루었고 다양한 메시지 유형을 보내는 방법을 탐구했습니다: `send_content()`를 통한 text 콘텐츠, `send_realtime()`를 통한 audio/video blob, 수동 턴 제어를 위한 activity 신호, `close()`를 통한 우아한 종료를 위한 control 신호.
또한 async queue 관리, async 컨텍스트에서 queue 생성, 리소스 정리, 메시지 순서에 대한 모범 사례를 배웠습니다.
이제 Bidi-streaming 애플리케이션에서 upstream 통신 채널로 `LiveRequestQueue`를 사용하는 방법을 이해했으며, agent 응답을 받는 동시에 사용자가 메시지를 동시에 보낼 수 있게 됩니다.
다음으로 downstream 흐름을 처리하는 방법—이러한 메시지에 대한 응답으로 agent가 생성하는 이벤트를 처리하는 방법을 배우게 됩니다.
---

← [Previous: Part 1 - Introduction to ADK Bidi-streaming](part1.md) | [Next: Part 3 - Event Handling with run_live()](part3.md) →
