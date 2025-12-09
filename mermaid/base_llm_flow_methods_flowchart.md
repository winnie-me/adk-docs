# BaseLlmFlow 메소드 내부 로직 Flowchart

## 1. run_live() 메소드 Flowchart

```mermaid
flowchart TD
    Start([run_live 시작]) --> InitVars[llm_request = LlmRequest<br/>event_id = Event.new_id]
    
    InitVars --> Preprocess[전처리 실행]
    Preprocess --> PreprocessLoop{_preprocess_async<br/>이벤트 생성}
    PreprocessLoop -->|이벤트 있음| YieldPreEvent[yield event]
    YieldPreEvent --> PreprocessLoop
    PreprocessLoop -->|완료| CheckEndInvocation{end_invocation<br/>== True?}
    
    CheckEndInvocation -->|Yes| End1([종료])
    CheckEndInvocation -->|No| GetLLM[llm = __get_llm<br/>invocation_context]
    
    GetLLM --> InitAttempt[attempt = 1]
    InitAttempt --> WhileLoop{while True<br/>재연결 루프}
    
    WhileLoop --> TryBlock[try 블록 시작]
    TryBlock --> CheckResumeHandle{live_session_resumption_handle<br/>존재?}
    
    CheckResumeHandle -->|Yes| LogReconnect[로그: 재연결 시도<br/>attempt++]
    LogReconnect --> SetResumeConfig[llm_request.live_connect_config<br/>session_resumption 설정]
    SetResumeConfig --> LogConnect[로그: 연결 설정]
    
    CheckResumeHandle -->|No| LogConnect
    LogConnect --> ConnectLLM[async with llm.connect<br/>llm_request as llm_connection]
    
    ConnectLLM --> CheckContents{llm_request.contents<br/>존재?}
    CheckContents -->|Yes| CheckTranscriptionCache{transcription_cache<br/>존재?}
    
    CheckTranscriptionCache -->|Yes| CreateTranscriber[AudioTranscriber 생성]
    CreateTranscriber --> TranscribeFile[audio_transcriber.transcribe_file]
    TranscribeFile --> SendHistory1[llm_connection.send_history<br/>contents]
    SendHistory1 --> ClearTranscriptionCache[transcription_cache = None]
    ClearTranscriptionCache --> TraceSend1[trace_send_data]
    
    CheckTranscriptionCache -->|No| SendHistory2[llm_connection.send_history<br/>llm_request.contents]
    SendHistory2 --> TraceSend2[trace_send_data]
    
    TraceSend1 --> CreateSendTask
    TraceSend2 --> CreateSendTask
    CheckContents -->|No| CreateSendTask[create_task<br/>_send_to_model]
    
    CreateSendTask --> TryReceive[try 블록 시작]
    TryReceive --> ReceiveLoop{_receive_from_model<br/>이벤트 수신 루프}
    
    ReceiveLoop -->|이벤트 있음| CheckEmptyEvent{event == None?}
    CheckEmptyEvent -->|Yes| BreakLoop[break]
    CheckEmptyEvent -->|No| LogEvent[로그: 이벤트 수신]
    LogEvent --> YieldEvent[yield event]
    
    YieldEvent --> CheckFunctionResponse{get_function_responses<br/>존재?}
    CheckFunctionResponse -->|Yes| SendFunctionResponse[live_request_queue<br/>.send_content<br/>event.content]
    SendFunctionResponse --> CheckTransferAgent
    
    CheckFunctionResponse -->|No| CheckTransferAgent{function_response.name<br/>== 'transfer_to_agent'?}
    
    CheckTransferAgent -->|Yes| SleepTransfer[asyncio.sleep<br/>DEFAULT_TRANSFER_AGENT_DELAY]
    SleepTransfer --> CancelSendTask[send_task.cancel]
    CancelSendTask --> CloseConnection1[llm_connection.close]
    CloseConnection1 --> WhileLoop
    
    CheckTransferAgent -->|No| CheckTaskCompleted{function_response.name<br/>== 'task_completed'?}
    
    CheckTaskCompleted -->|Yes| SleepTask[asyncio.sleep<br/>DEFAULT_TASK_COMPLETION_DELAY]
    SleepTask --> CancelSendTask2[send_task.cancel]
    CancelSendTask2 --> End2([종료])
    
    CheckTaskCompleted -->|No| ReceiveLoop
    
    BreakLoop --> FinallyBlock[finally 블록]
    FinallyBlock --> CheckSendTaskDone{send_task.done?}
    CheckSendTaskDone -->|No| CancelSendTask3[send_task.cancel]
    CancelSendTask3 --> AwaitSendTask[await send_task<br/>CancelledError 처리]
    CheckSendTaskDone -->|Yes| AwaitSendTask
    AwaitSendTask --> WhileLoop
    
    TryBlock --> CatchConnectionClosed{ConnectionClosed<br/>또는<br/>ConnectionClosedOK?}
    CatchConnectionClosed -->|Yes| LogError1[로그: 연결 종료]
    LogError1 --> RaiseError1[raise]
    RaiseError1 --> End3([종료])
    
    CatchConnectionClosed -->|No| CatchException{Exception?}
    CatchException -->|Yes| LogError2[로그: 예상치 못한 오류]
    LogError2 --> RaiseError2[raise]
    RaiseError2 --> End4([종료])
    
    CatchException -->|No| WhileLoop
    
    style Start fill:#e1f5ff
    style End1 fill:#ffebee
    style End2 fill:#ffebee
    style End3 fill:#ffebee
    style End4 fill:#ffebee
    style WhileLoop fill:#fff4e1
    style ReceiveLoop fill:#e8f5e9
    style TryBlock fill:#fce4ec
```

## 2. run_async() 메소드 Flowchart

```mermaid
flowchart TD
    Start([run_async 시작]) --> WhileLoop{while True<br/>루프}
    
    WhileLoop --> InitLastEvent[last_event = None]
    InitLastEvent --> RunOneStep[_run_one_step_async<br/>invocation_context]
    
    RunOneStep --> StepFlowchart[Step 실행 플로우]
    
    StepFlowchart --> StepStart([_run_one_step_async 시작]) --> CreateRequest[llm_request = LlmRequest]
    
    CreateRequest --> PreprocessStep[전처리 실행]
    PreprocessStep --> PreprocessLoop{_preprocess_async<br/>이벤트 생성}
    PreprocessLoop -->|이벤트 있음| YieldPreEvent[yield event]
    YieldPreEvent --> PreprocessLoop
    PreprocessLoop -->|완료| CheckEndInvocation{end_invocation<br/>== True?}
    
    CheckEndInvocation -->|Yes| StepReturn([return])
    CheckEndInvocation -->|No| CreateModelEvent[model_response_event = Event<br/>id, invocation_id, author, branch]
    
    CreateModelEvent --> CallLLM[_call_llm_async<br/>invocation_context, llm_request,<br/>model_response_event]
    
    CallLLM --> CallLLMFlowchart[LLM 호출 플로우]
    
    CallLLMFlowchart --> CallStart([_call_llm_async 시작]) --> BeforeModelCallback[_handle_before_model_callback]
    BeforeModelCallback --> CheckBeforeCallback{callback<br/>응답 있음?}
    
    CheckBeforeCallback -->|Yes| YieldCallback[yield response<br/>return]
    CheckBeforeCallback -->|No| SetupConfig[llm_request.config 설정<br/>labels에 agent name 추가]
    
    SetupConfig --> GetLLM[llm = __get_llm<br/>invocation_context]
    GetLLM --> CallLLMWithTracing[_call_llm_with_tracing]
    
    CallLLMWithTracing --> CheckCFC{support_cfc<br/>== True?}
    
    CheckCFC -->|Yes| CreateLiveQueue[live_request_queue =<br/>LiveRequestQueue]
    CreateLiveQueue --> RunLive[self.run_live<br/>invocation_context]
    RunLive --> HandleError1[_run_and_handle_error]
    HandleError1 --> ResponseLoop1{llm_response<br/>수신 루프}
    
    ResponseLoop1 -->|응답 있음| AfterModelCallback1[_handle_after_model_callback]
    AfterModelCallback1 --> CheckStreamingMode{streaming_mode<br/>== SSE<br/>또는<br/>not partial?}
    
    CheckStreamingMode -->|Yes| YieldResponse1[yield llm_response]
    CheckStreamingMode -->|No| CheckTurnComplete1{turn_complete?}
    CheckTurnComplete1 -->|Yes| CloseQueue[live_request_queue.close]
    CloseQueue --> ResponseLoop1
    CheckTurnComplete1 -->|No| ResponseLoop1
    
    CheckCFC -->|No| IncrementCallCount[increment_llm_call_count]
    IncrementCallCount --> GenerateContent[llm.generate_content_async<br/>llm_request, stream]
    GenerateContent --> HandleError2[_run_and_handle_error]
    HandleError2 --> ResponseLoop2{llm_response<br/>수신 루프}
    
    ResponseLoop2 -->|응답 있음| TraceCallLLM[trace_call_llm]
    TraceCallLLM --> AfterModelCallback2[_handle_after_model_callback]
    AfterModelCallback2 --> YieldResponse2[yield llm_response]
    YieldResponse2 --> ResponseLoop2
    
    ResponseLoop1 -->|완료| CallLLMEnd([_call_llm_async 종료])
    ResponseLoop2 -->|완료| CallLLMEnd
    
    CallLLMEnd --> PostprocessStep[_postprocess_async<br/>invocation_context, llm_request,<br/>llm_response, model_response_event]
    
    PostprocessStep --> PostprocessFlowchart[후처리 플로우]
    
    PostprocessFlowchart --> PostStart([_postprocess_async 시작]) --> RunProcessors[_postprocess_run_processors_async]
    RunProcessors --> ProcessorLoop{response_processors<br/>이벤트 생성}
    ProcessorLoop -->|이벤트 있음| YieldProcessorEvent[yield event]
    YieldProcessorEvent --> ProcessorLoop
    ProcessorLoop -->|완료| CheckSkipEvent{content 없음 AND<br/>error_code 없음 AND<br/>interrupted 없음?}
    
    CheckSkipEvent -->|Yes| PostReturn([return])
    CheckSkipEvent -->|No| FinalizeEvent[_finalize_model_response_event<br/>llm_request, llm_response,<br/>model_response_event]
    
    FinalizeEvent --> YieldModelEvent[yield model_response_event]
    YieldModelEvent --> CheckFunctionCalls{get_function_calls<br/>존재?}
    
    CheckFunctionCalls -->|Yes| HandleFunctionCalls[_postprocess_handle_function_calls_async]
    HandleFunctionCalls --> FunctionCallFlowchart[함수 호출 처리 플로우]
    
    FunctionCallFlowchart --> FuncStart([함수 호출 처리 시작]) --> HandleCalls[handle_function_calls_async]
    HandleCalls --> CheckFuncResponse{function_response_event<br/>존재?}
    
    CheckFuncResponse -->|Yes| GenerateAuthEvent[generate_auth_event]
    GenerateAuthEvent --> CheckAuthEvent{auth_event<br/>존재?}
    CheckAuthEvent -->|Yes| YieldAuthEvent[yield auth_event]
    CheckAuthEvent -->|No| YieldFuncResponse[yield function_response_event]
    YieldAuthEvent --> YieldFuncResponse
    
    YieldFuncResponse --> CheckStructuredResponse{get_structured_model_response<br/>존재?}
    CheckStructuredResponse -->|Yes| CreateFinalEvent[create_final_model_response_event]
    CreateFinalEvent --> YieldFinalEvent[yield final_event]
    YieldFinalEvent --> CheckTransfer
    
    CheckStructuredResponse -->|No| CheckTransfer{transfer_to_agent<br/>존재?}
    
    CheckTransfer -->|Yes| GetAgentToRun[_get_agent_to_run]
    GetAgentToRun --> RunAgent[agent_to_run.run_async<br/>invocation_context]
    RunAgent --> AgentEventLoop{에이전트 이벤트<br/>수신 루프}
    AgentEventLoop -->|이벤트 있음| YieldAgentEvent[yield event]
    YieldAgentEvent --> AgentEventLoop
    AgentEventLoop -->|완료| FuncEnd([함수 호출 처리 종료])
    
    CheckTransfer -->|No| FuncEnd
    
    CheckFunctionCalls -->|No| PostEnd([_postprocess_async 종료])
    FuncEnd --> PostEnd
    
    PostEnd --> UpdateEventID[model_response_event.id =<br/>Event.new_id<br/>timestamp 업데이트]
    UpdateEventID --> YieldEvent[yield event]
    YieldEvent --> StepEnd([_run_one_step_async 종료])
    
    StepEnd --> UpdateLastEvent[last_event = event]
    UpdateLastEvent --> CheckFinalResponse{last_event 없음 OR<br/>is_final_response OR<br/>partial?}
    
    CheckFinalResponse -->|Yes| CheckPartial{last_event AND<br/>partial?}
    CheckPartial -->|Yes| LogWarning[경고: partial 이벤트]
    CheckPartial -->|No| BreakLoop[break]
    LogWarning --> BreakLoop
    
    CheckFinalResponse -->|No| WhileLoop
    
    BreakLoop --> End([종료])
    
    style Start fill:#e1f5ff
    style End fill:#ffebee
    style WhileLoop fill:#fff4e1
    style StepFlowchart fill:#e8f5e9
    style CallLLMFlowchart fill:#fce4ec
    style PostprocessFlowchart fill:#f3e5f5
    style FunctionCallFlowchart fill:#e0f2f1
```

## 주요 차이점 요약

### run_live() 특징
- **실시간 양방향 통신**: `_send_to_model()`과 `_receive_from_model()`이 병렬로 실행
- **재연결 로직**: `while True` 루프로 세션 재개 지원
- **특수 이벤트 처리**: `transfer_to_agent`, `task_completed` 함수 응답 처리
- **오디오 캐싱**: 전사 캐시 및 오디오 데이터 캐싱
- **연결 관리**: ConnectionClosed 예외 처리

### run_async() 특징
- **단계별 실행**: `_run_one_step_async()`로 한 번의 LLM 호출 처리
- **루프 제어**: `is_final_response()` 또는 `partial`로 루프 종료
- **함수 호출 처리**: 함수 호출 → 함수 응답 → 에이전트 전환 순서
- **이벤트 ID 업데이트**: 각 이벤트마다 새로운 ID 생성
- **CFC 지원**: `support_cfc`가 True이면 내부적으로 `run_live()` 호출

## 공통 플로우

두 메소드 모두 다음 단계를 공유합니다:
1. **전처리** (`_preprocess_async`): 요청 프로세서 및 툴 처리
2. **LLM 호출** (`_call_llm_async`): before/after 콜백 및 실제 LLM 호출
3. **후처리** (`_postprocess_async` / `_postprocess_live`): 응답 프로세서, 이벤트 최종화, 함수 호출 처리

