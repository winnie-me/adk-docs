# Runner.run_live() 메소드 호출 순서 다이어그램

## Google ADK 구현 기반 시퀀스 다이어그램

```mermaid
sequenceDiagram
    participant Client
    participant Runner
    participant SessionService
    participant InvocationContext
    participant BaseAgent
    participant LlmAgent
    participant PluginManager
    participant BaseLlmFlow
    participant BaseLlm
    participant BaseLlmConnection
    participant Session

    Client->>Runner: run_live(session, live_request_queue, run_config)
    
    Note over Runner: 세션 검증 및 가져오기
    alt session이 None인 경우
        Runner->>SessionService: get_session(app_name, user_id, session_id)
        SessionService-->>Runner: session
    end
    
    Note over Runner: InvocationContext 생성
    Runner->>Runner: _new_invocation_context_for_live(session, live_request_queue, run_config)
        Runner->>Runner: _new_invocation_context(session, live_request_queue, run_config)
            Runner->>InvocationContext: new_invocation_context_id()
            InvocationContext-->>Runner: invocation_id
            Runner->>InvocationContext: InvocationContext(...)
            InvocationContext-->>Runner: invocation_context
        Runner-->>Runner: invocation_context
    Runner-->>Runner: invocation_context
    
    Note over Runner: 실행할 Agent 찾기
    Runner->>Runner: _find_agent_to_run(session, root_agent)
        Runner->>BaseAgent: find_agent(event.author)
        BaseAgent-->>Runner: agent
        alt transferable 체크 필요시
            Runner->>Runner: _is_transferable_across_agent_tree(agent)
            Runner-->>Runner: is_transferable
        end
    Runner-->>Runner: agent_to_run
    Runner->>InvocationContext: agent = agent_to_run
    
    Note over Runner: 스트리밍 툴 사전 처리
    alt agent에 tools가 있는 경우
        loop agent.tools의 각 tool에 대해
            Runner->>Runner: inspect.signature(tool)
            alt LiveRequestQueue 타입 파라미터 발견
                Runner->>Runner: ActiveStreamingTool 생성
                Runner->>InvocationContext: active_streaming_tools[tool_name] = active_streaming_tool
            end
        end
    end
    
    Note over Runner: 플러그인 환경에서 실행
    Runner->>Runner: _exec_with_plugin(invocation_context, session, execute)
        
        Note over PluginManager: before_run 콜백 실행
        Runner->>PluginManager: run_before_run_callback(invocation_context)
        PluginManager-->>Runner: early_exit_result
        
        alt early_exit_result가 없는 경우
            Note over Runner: execute 함수 실행
            Runner->>BaseAgent: run_live(invocation_context)
                
                Note over BaseAgent: Agent 실행 시작
                BaseAgent->>BaseAgent: _create_invocation_context(parent_context)
                BaseAgent-->>BaseAgent: ctx
                
                Note over BaseAgent: before_agent 콜백 실행
                BaseAgent->>PluginManager: run_before_agent_callback(agent, callback_context)
                PluginManager-->>BaseAgent: before_agent_callback_content
                alt before_agent_callback_content이 있는 경우
                    BaseAgent->>BaseAgent: Event 생성 및 yield
                    BaseAgent-->>Runner: event
                end
                
                alt ctx.end_invocation이 False인 경우
                    Note over LlmAgent: _run_live_impl 실행
                    BaseAgent->>LlmAgent: _run_live_impl(ctx)
                        LlmAgent->>BaseLlmFlow: run_live(ctx)
                            
                            Note over BaseLlmFlow: 전처리
                            BaseLlmFlow->>BaseLlmFlow: _preprocess_async(ctx, llm_request)
                            BaseLlmFlow-->>LlmAgent: events (preprocessing)
                            
                            alt ctx.end_invocation이 False인 경우
                                Note over BaseLlmFlow: LLM 연결 및 통신
                                BaseLlmFlow->>BaseLlm: connect(llm_request)
                                BaseLlm-->>BaseLlmFlow: llm_connection
                                
                                alt llm_request.contents가 있는 경우
                                    BaseLlmFlow->>BaseLlmConnection: send_history(contents)
                                end
                                
                                Note over BaseLlmFlow: 병렬 태스크 시작
                                par send_to_model와 receive_from_model
                                    BaseLlmFlow->>BaseLlmFlow: _send_to_model(llm_connection, ctx)
                                        loop live_request_queue에서 요청 수신
                                            BaseLlmFlow->>LiveRequestQueue: get()
                                            LiveRequestQueue-->>BaseLlmFlow: live_request
                                            alt active_streaming_tools가 있는 경우
                                                loop 각 active_streaming_tool에 대해
                                                    BaseLlmFlow->>ActiveStreamingTool: stream.send(live_request)
                                                end
                                            end
                                            alt live_request.blob이 있는 경우
                                                BaseLlmFlow->>BaseLlmConnection: send_realtime(blob)
                                            end
                                            alt live_request.content가 있는 경우
                                                BaseLlmFlow->>BaseLlmConnection: send_content(content)
                                            end
                                        end
                                and
                                    BaseLlmFlow->>BaseLlmFlow: _receive_from_model(llm_connection, event_id, ctx, llm_request)
                                        loop 모델로부터 응답 수신
                                            BaseLlmConnection->>BaseLlmFlow: response chunks
                                            BaseLlmFlow->>BaseLlmFlow: Event 생성
                                            BaseLlmFlow-->>LlmAgent: event
                                        end
                                end
                                
                                BaseLlmFlow-->>LlmAgent: events
                            end
                            
                        loop 각 event에 대해
                            LlmAgent->>LlmAgent: __maybe_save_output_to_state(event)
                            LlmAgent-->>BaseAgent: event
                        end
                    BaseAgent-->>Runner: events
                end
                
                Note over BaseAgent: after_agent 콜백 실행
                BaseAgent->>PluginManager: run_after_agent_callback(agent, callback_context)
                PluginManager-->>BaseAgent: after_agent_callback_content
                alt after_agent_callback_content이 있는 경우
                    BaseAgent->>BaseAgent: Event 생성 및 yield
                    BaseAgent-->>Runner: event
                end
            BaseAgent-->>Runner: events
            
            loop 각 event에 대해
                alt event.partial이 False인 경우
                    Runner->>SessionService: append_event(session, event)
                    SessionService->>Session: events.append(event)
                end
                
                Note over PluginManager: on_event 콜백 실행
                Runner->>PluginManager: run_on_event_callback(invocation_context, event)
                PluginManager-->>Runner: modified_event
                alt modified_event이 있는 경우
                    Runner-->>Client: modified_event
                else
                    Runner-->>Client: event
                end
            end
        end
        
        Note over PluginManager: after_run 콜백 실행
        Runner->>PluginManager: run_after_run_callback(invocation_context)
        PluginManager-->>Runner: (void)
    
    Runner-->>Client: events (AsyncGenerator)
```

## 주요 호출 흐름 설명

### 1. 초기화 단계
- **세션 검증**: `session`이 제공되지 않은 경우 `SessionService`에서 가져옵니다.
- **InvocationContext 생성**: `_new_invocation_context_for_live()`를 통해 실시간 실행용 컨텍스트를 생성합니다.
- **Agent 찾기**: `_find_agent_to_run()`으로 세션 상태에 따라 실행할 에이전트를 결정합니다.

### 2. 스트리밍 툴 준비
- 에이전트의 툴들을 검사하여 `LiveRequestQueue` 타입 파라미터를 가진 툴을 찾습니다.
- 발견된 툴에 대해 `ActiveStreamingTool`을 생성하고 등록합니다.

### 3. 플러그인 래핑 실행
- `_exec_with_plugin()`으로 플러그인 콜백을 포함한 실행 환경을 구성합니다.
- `before_run`, `on_event`, `after_run` 콜백이 실행됩니다.

### 4. Agent 실행
- `BaseAgent.run_live()`가 호출되어 에이전트 실행을 시작합니다.
- `before_agent` 콜백이 실행됩니다.
- `LlmAgent._run_live_impl()`이 호출되어 실제 LLM 통신을 시작합니다.

### 5. LLM Flow 실행
- `BaseLlmFlow.run_live()`가 호출되어 LLM과의 실시간 통신을 관리합니다.
- `_preprocess_async()`로 요청을 전처리합니다.
- `BaseLlm.connect()`로 LLM 연결을 설정합니다.
- `_send_to_model()`과 `_receive_from_model()`이 병렬로 실행되어 양방향 통신을 처리합니다.

### 6. 이벤트 처리
- 생성된 이벤트는 `SessionService`에 저장됩니다.
- `PluginManager.run_on_event_callback()`으로 이벤트를 수정할 수 있습니다.
- 최종적으로 클라이언트에 이벤트가 전달됩니다.

## 참고사항

- 모든 비동기 제네레이터는 `Aclosing` 컨텍스트 매니저로 관리되어 자원이 자동으로 정리됩니다.
- `LiveRequestQueue`를 통해 실시간 오디오/텍스트 데이터가 양방향으로 전송됩니다.
- 에이전트 전환(transfer)이 발생하면 현재 연결이 종료되고 새로운 에이전트로 전환됩니다.

