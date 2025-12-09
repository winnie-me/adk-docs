# Event 객체 생명주기 및 데이터 구조 다이어그램

## Runner.run_live() 실행 시 Event 객체의 상태 변화

```mermaid
stateDiagram-v2
    [*] --> Created: Event 생성
    
    Created --> Initialized: 기본 필드 설정
    note right of Initialized
        id: Event.new_id()
        invocation_id: invocation_context.invocation_id
        author: agent.name 또는 'user'
        branch: invocation_context.branch (optional)
        timestamp: datetime.now().timestamp()
    end note
    
    Initialized --> Preprocessing: 전처리 단계
    note right of Preprocessing
        _preprocess_async()에서 생성되는 이벤트들
        - content: None 또는 전처리 결과
        - partial: None
    end note
    
    Preprocessing --> ModelResponse: 모델 응답 이벤트 생성
    note right of ModelResponse
        BaseLlmFlow._receive_from_model()에서 생성
        - id: Event.new_id()
        - invocation_id: 설정됨
        - author: get_author_for_event() 결과
        - content: None (초기)
    end note
    
    ModelResponse --> Postprocessing: 후처리 단계
    note right of Postprocessing
        _postprocess_live()에서 처리
        - LlmResponse 데이터 병합
        - _finalize_model_response_event() 호출
    end note
    
    Postprocessing --> Finalized: 최종화
    note right of Finalized
        _finalize_model_response_event()에서
        - LlmResponse의 모든 필드 병합
        - function_calls 처리
        - long_running_tool_ids 설정
    end note
    
    Finalized --> FunctionCall: 함수 호출 이벤트
    note right of FunctionCall
        get_function_calls()가 있는 경우
        - content.parts[].function_call 설정
        - long_running_tool_ids 설정 (optional)
    end note
    
    FunctionCall --> FunctionResponse: 함수 응답 이벤트
    note right of FunctionResponse
        handle_function_calls_live()에서 생성
        - content.parts[].function_response 설정
        - actions.transfer_to_agent (optional)
        - actions.state_delta (optional)
    end note
    
    Finalized --> Callback: 콜백 이벤트
    note right of Callback
        before_agent_callback 또는
        after_agent_callback에서 생성
        - content: callback에서 제공
        - actions: callback_context._event_actions
    end note
    
    Finalized --> PluginModified: 플러그인 수정
    note right of PluginModified
        run_on_event_callback()에서 수정
        - 기존 이벤트 필드 수정 가능
        - 새로운 이벤트 반환 가능
    end note
    
    FunctionResponse --> AgentTransfer: 에이전트 전환
    note right of AgentTransfer
        actions.transfer_to_agent가 설정된 경우
        - 새로운 에이전트로 실행 전환
    end note
    
    FunctionResponse --> SessionStored: 세션 저장
    PluginModified --> SessionStored: 세션 저장
    Callback --> SessionStored: 세션 저장
    AgentTransfer --> SessionStored: 세션 저장
    
    SessionStored --> ClientDelivered: 클라이언트 전달
    note right of ClientDelivered
        event.partial이 False인 경우만 저장
        모든 이벤트는 클라이언트에 전달
    end note
    
    ClientDelivered --> [*]
```

## Event 필드 채움 시점 및 값

```mermaid
flowchart TD
    Start([Event 생성 시작]) --> Create[Event 객체 생성]
    
    Create --> BasicFields[기본 필드 설정]
    BasicFields --> BasicFields1["id: Event.new_id()<br/>uuid4() 문자열"]
    BasicFields --> BasicFields2["invocation_id: invocation_context.invocation_id<br/>'e-' + uuid4()"]
    BasicFields --> BasicFields3["author: agent.name 또는 'user'<br/>get_author_for_event() 결과"]
    BasicFields --> BasicFields4["branch: invocation_context.branch<br/>'agent1.agent2' 형식 또는 None"]
    BasicFields --> BasicFields5["timestamp: datetime.now().timestamp()<br/>자동 생성"]
    
    BasicFields1 --> LlmResponseMerge[LlmResponse 데이터 병합]
    BasicFields2 --> LlmResponseMerge
    BasicFields3 --> LlmResponseMerge
    BasicFields4 --> LlmResponseMerge
    BasicFields5 --> LlmResponseMerge
    
    LlmResponseMerge --> LlmFields[LlmResponse 필드 채움]
    LlmFields --> LlmFields1["content: types.Content<br/>- role: 'model' 또는 'user'<br/>- parts: list[Part]"]
    LlmFields --> LlmFields2["partial: bool<br/>스트리밍 중인지 여부"]
    LlmFields --> LlmFields3["turn_complete: bool<br/>턴 완료 여부"]
    LlmFields --> LlmFields4["interrupted: bool<br/>중단 여부"]
    LlmFields --> LlmFields5["finish_reason: FinishReason<br/>완료 이유"]
    LlmFields --> LlmFields6["error_code: str<br/>에러 코드 (optional)"]
    LlmFields --> LlmFields7["error_message: str<br/>에러 메시지 (optional)"]
    LlmFields --> LlmFields8["grounding_metadata: GroundingMetadata<br/>grounding 메타데이터 (optional)"]
    LlmFields --> LlmFields9["usage_metadata: GenerateContentResponseUsageMetadata<br/>사용량 메타데이터 (optional)"]
    LlmFields --> LlmFields10["input_transcription: Transcription<br/>입력 오디오 전사 (optional)"]
    LlmFields --> LlmFields11["output_transcription: Transcription<br/>출력 오디오 전사 (optional)"]
    
    LlmFields1 --> ContentParts[Content.parts 채움]
    ContentParts --> PartTypes{Part 타입}
    
    PartTypes -->|텍스트| TextPart["Part.text: str<br/>모델 응답 텍스트"]
    PartTypes -->|함수 호출| FuncCallPart["Part.function_call: FunctionCall<br/>- name: 함수 이름<br/>- args: 함수 인자"]
    PartTypes -->|함수 응답| FuncRespPart["Part.function_response: FunctionResponse<br/>- name: 함수 이름<br/>- response: 응답 데이터"]
    PartTypes -->|오디오| AudioPart["Part.inline_data: Blob<br/>- mime_type: 'audio/pcm'<br/>- data: bytes"]
    PartTypes -->|코드 실행| CodeExecPart["Part.code_execution_result: CodeExecutionResult<br/>코드 실행 결과"]
    
    TextPart --> ActionsField[EventActions 필드]
    FuncCallPart --> ActionsField
    FuncRespPart --> ActionsField
    AudioPart --> ActionsField
    CodeExecPart --> ActionsField
    
    ActionsField --> ActionsFields[EventActions 필드 채움]
    ActionsFields --> ActionsFields1["state_delta: dict[str, object]<br/>세션 상태 변경사항"]
    ActionsFields --> ActionsFields2["artifact_delta: dict[str, int]<br/>아티팩트 버전 정보"]
    ActionsFields --> ActionsFields3["transfer_to_agent: str<br/>전환할 에이전트 이름"]
    ActionsFields --> ActionsFields4["escalate: bool<br/>에스컬레이션 여부"]
    ActionsFields --> ActionsFields5["skip_summarization: bool<br/>요약 생략 여부"]
    ActionsFields --> ActionsFields6["requested_auth_configs: dict[str, AuthConfig]<br/>인증 설정 요청"]
    
    ActionsFields1 --> LongRunning[Long Running Tools]
    ActionsFields2 --> LongRunning
    ActionsFields3 --> LongRunning
    ActionsFields4 --> LongRunning
    ActionsFields5 --> LongRunning
    ActionsFields6 --> LongRunning
    
    LongRunning --> LongRunningField["long_running_tool_ids: set[str]<br/>장기 실행 함수 호출 ID들<br/>(function_call이 있는 경우만)"]
    
    LongRunningField --> Final[최종 Event 객체]
    Final --> End([Event 완성])
    
    style BasicFields fill:#e1f5ff
    style LlmFields fill:#fff4e1
    style ContentParts fill:#e8f5e9
    style ActionsFields fill:#fce4ec
    style LongRunning fill:#f3e5f5
```

## Event 데이터 표현 구조

```mermaid
classDiagram
    class Event {
        +str id
        +str invocation_id
        +str author
        +Optional[str] branch
        +float timestamp
        +Optional[Content] content
        +Optional[bool] partial
        +Optional[bool] turn_complete
        +Optional[bool] interrupted
        +Optional[FinishReason] finish_reason
        +Optional[str] error_code
        +Optional[str] error_message
        +Optional[GroundingMetadata] grounding_metadata
        +Optional[UsageMetadata] usage_metadata
        +Optional[Transcription] input_transcription
        +Optional[Transcription] output_transcription
        +EventActions actions
        +Optional[set[str]] long_running_tool_ids
        +is_final_response() bool
        +get_function_calls() list[FunctionCall]
        +get_function_responses() list[FunctionResponse]
    }
    
    class Content {
        +str role
        +list[Part] parts
    }
    
    class Part {
        +Optional[str] text
        +Optional[FunctionCall] function_call
        +Optional[FunctionResponse] function_response
        +Optional[Blob] inline_data
        +Optional[CodeExecutionResult] code_execution_result
    }
    
    class Blob {
        +str mime_type
        +bytes data
    }
    
    class FunctionCall {
        +str name
        +dict args
        +Optional[str] id
    }
    
    class FunctionResponse {
        +str name
        +dict response
        +Optional[str] id
    }
    
    class EventActions {
        +dict[str, object] state_delta
        +dict[str, int] artifact_delta
        +Optional[str] transfer_to_agent
        +Optional[bool] escalate
        +Optional[bool] skip_summarization
        +dict[str, AuthConfig] requested_auth_configs
    }
    
    class Transcription {
        +str text
        +Optional[float] start_time
        +Optional[float] end_time
    }
    
    Event "1" --> "0..1" Content
    Event "1" --> "1" EventActions
    Content "1" --> "*" Part
    Part "0..1" --> "0..1" FunctionCall
    Part "0..1" --> "0..1" FunctionResponse
    Part "0..1" --> "0..1" Blob
    Event "0..1" --> "0..1" Transcription : input_transcription
    Event "0..1" --> "0..1" Transcription : output_transcription
```

## Event 생성 및 필드 채움 시퀀스

```mermaid
sequenceDiagram
    participant BaseLlmFlow
    participant Event
    participant LlmResponse
    participant EventActions
    participant Content
    participant Part
    
    Note over BaseLlmFlow: _receive_from_model()에서 Event 생성 시작
    
    BaseLlmFlow->>Event: Event(id=new_id(), invocation_id, author)
    Note right of Event: 초기 상태<br/>- id: uuid4()<br/>- invocation_id: 설정됨<br/>- author: agent.name 또는 'user'<br/>- timestamp: 자동 생성<br/>- content: None<br/>- actions: EventActions() (빈 객체)
    
    BaseLlmFlow->>LlmResponse: receive() from llm_connection
    LlmResponse-->>BaseLlmFlow: llm_response
    
    BaseLlmFlow->>BaseLlmFlow: _postprocess_live()
    
    BaseLlmFlow->>BaseLlmFlow: _finalize_model_response_event()
    
    Note over BaseLlmFlow,Event: LlmResponse 데이터 병합
    BaseLlmFlow->>Event: model_validate({event_data, llm_response_data})
    
    Note right of Event: LlmResponse 필드 병합<br/>- content: types.Content<br/>- partial: bool<br/>- turn_complete: bool<br/>- interrupted: bool<br/>- finish_reason: FinishReason<br/>- error_code/error_message (optional)<br/>- grounding_metadata (optional)<br/>- usage_metadata (optional)<br/>- input_transcription (optional)<br/>- output_transcription (optional)
    
    alt content가 있고 function_call이 있는 경우
        BaseLlmFlow->>Event: populate_client_function_call_id()
        BaseLlmFlow->>Event: long_running_tool_ids = get_long_running_function_calls()
        Note right of Event: long_running_tool_ids: set[str] 설정
    end
    
    alt content.parts에 function_call이 있는 경우
        Event->>Part: function_call 설정
        Note right of Part: FunctionCall<br/>- name: 함수 이름<br/>- args: 함수 인자<br/>- id: 클라이언트 ID
    end
    
    alt content.parts에 function_response가 있는 경우
        BaseLlmFlow->>Event: handle_function_calls_live()
        Event->>Part: function_response 설정
        Note right of Part: FunctionResponse<br/>- name: 함수 이름<br/>- response: 응답 데이터<br/>- id: 함수 호출 ID
        Event->>EventActions: transfer_to_agent 설정 (optional)
        Event->>EventActions: state_delta 설정 (optional)
    end
    
    alt callback에서 이벤트 생성
        BaseAgent->>Event: Event(invocation_id, author, content, actions)
        Note right of Event: before_agent_callback 또는<br/>after_agent_callback에서 생성<br/>- content: callback에서 제공<br/>- actions: callback_context._event_actions
    end
    
    alt 플러그인에서 이벤트 수정
        PluginManager->>Event: run_on_event_callback()
        PluginManager-->>Event: modified_event (optional)
        Note right of Event: 기존 이벤트 필드 수정 또는<br/>새로운 이벤트 반환
    end
    
    alt output_key가 설정된 경우
        LlmAgent->>Event: __maybe_save_output_to_state()
        Event->>EventActions: state_delta[output_key] = result
        Note right of EventActions: output_key에 결과 저장
    end
    
    BaseLlmFlow-->>BaseAgent: Event (완성된 이벤트)
    BaseAgent-->>Runner: Event
    Runner->>SessionService: append_event(session, event)
    Note right of SessionService: event.partial이 False인 경우만 저장
    Runner-->>Client: Event (최종 전달)
```

## Event 타입별 데이터 구조 예시

### 1. 텍스트 응답 이벤트
```json
{
  "id": "uuid-4",
  "invocationId": "e-uuid-4",
  "author": "agent_name",
  "branch": "agent1.agent2",
  "timestamp": 1234567890.123,
  "content": {
    "role": "model",
    "parts": [
      {
        "text": "안녕하세요, 무엇을 도와드릴까요?"
      }
    ]
  },
  "partial": false,
  "turnComplete": true,
  "actions": {}
}
```

### 2. 함수 호출 이벤트
```json
{
  "id": "uuid-5",
  "invocationId": "e-uuid-4",
  "author": "agent_name",
  "content": {
    "role": "model",
    "parts": [
      {
        "functionCall": {
          "name": "search_playlist",
          "args": {
            "query": "겨울 감성"
          },
          "id": "client-function-call-id"
        }
      }
    ]
  },
  "partial": false,
  "longRunningToolIds": ["call-id-1"],
  "actions": {}
}
```

### 3. 함수 응답 이벤트
```json
{
  "id": "uuid-6",
  "invocationId": "e-uuid-4",
  "author": "agent_name",
  "content": {
    "role": "function",
    "parts": [
      {
        "functionResponse": {
          "name": "search_playlist",
          "response": {
            "playlists": [...]
          },
          "id": "client-function-call-id"
        }
      }
    ]
  },
  "actions": {
    "stateDelta": {
      "last_search_result": {...}
    },
    "transferToAgent": null
  }
}
```

### 4. 오디오 응답 이벤트
```json
{
  "id": "uuid-7",
  "invocationId": "e-uuid-4",
  "author": "agent_name",
  "content": {
    "role": "model",
    "parts": [
      {
        "inlineData": {
          "mimeType": "audio/pcm",
          "data": "base64-encoded-audio-data"
        }
      }
    ]
  },
  "partial": true,
  "turnComplete": false,
  "actions": {}
}
```

### 5. 에이전트 전환 이벤트
```json
{
  "id": "uuid-8",
  "invocationId": "e-uuid-4",
  "author": "agent_name",
  "content": {
    "role": "function",
    "parts": [
      {
        "functionResponse": {
          "name": "transfer_to_agent",
          "response": {
            "agent_name": "specialist_agent"
          }
        }
      }
    ]
  },
  "actions": {
    "transferToAgent": "specialist_agent"
  }
}
```

### 6. 전사(Transcription) 이벤트
```json
{
  "id": "uuid-9",
  "invocationId": "e-uuid-4",
  "author": "user",
  "content": {
    "role": "user",
    "parts": [
      {
        "text": "전사된 텍스트"
      }
    ]
  },
  "inputTranscription": {
    "text": "전사된 텍스트",
    "startTime": 0.0,
    "endTime": 2.5
  },
  "actions": {}
}
```

## 주요 필드 채움 시점 요약

| 필드 | 채움 시점 | 값의 출처 |
|------|----------|----------|
| `id` | Event 생성 시 | `Event.new_id()` (uuid4) |
| `invocation_id` | Event 생성 시 | `invocation_context.invocation_id` |
| `author` | Event 생성 시 | `agent.name` 또는 `'user'` |
| `branch` | Event 생성 시 | `invocation_context.branch` |
| `timestamp` | Event 생성 시 | `datetime.now().timestamp()` |
| `content` | `_finalize_model_response_event()` | `LlmResponse.content` |
| `partial` | `_finalize_model_response_event()` | `LlmResponse.partial` |
| `turn_complete` | `_finalize_model_response_event()` | `LlmResponse.turn_complete` |
| `interrupted` | `_finalize_model_response_event()` | `LlmResponse.interrupted` |
| `finish_reason` | `_finalize_model_response_event()` | `LlmResponse.finish_reason` |
| `long_running_tool_ids` | `_finalize_model_response_event()` | `get_long_running_function_calls()` |
| `actions.state_delta` | 함수 응답 처리 시 | `function_response` 또는 `output_key` |
| `actions.transfer_to_agent` | 함수 응답 처리 시 | `transfer_to_agent` 함수 호출 결과 |

