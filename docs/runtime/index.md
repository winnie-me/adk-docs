# Runtime

## 요약

ADK Runtime은 사용자 상호작용 중에 에이전트 애플리케이션을 구동하는 핵심 엔진입니다. 
정의된 에이전트, 도구, 콜백을 조율하여 사용자 입력에 대한 응답을 실행하고, 정보 흐름, 상태 변경, LLM이나 스토리지와 같은 외부 서비스와의 상호작용을 관리합니다.

**핵심 개념:**
- **Event Loop**: Runner와 Execution Logic 간의 양방향 통신을 촉진하는 핵심 패턴
- **Yield/Pause/Resume**: 에이전트가 이벤트를 생성하면 일시정지하고, Runner가 처리 완료 후 재개
- **State Commitment**: 상태 변경은 이벤트가 yield되고 Runner가 처리한 후에만 확실히 저장됨
- **Asynchronous**: 비동기 라이브러리 기반으로 동시 작업을 효율적으로 처리

**주요 구성요소:**
- Runner: 전체 Event Loop를 관리하는 오케스트레이터
- Execution Logic: 에이전트, 도구, 콜백으로 구성된 실제 로직
- Event: Runner와 Execution Logic 간의 메시지
- Services: 영구 저장소 관리 (SessionService, ArtifactService, MemoryService)
- Session: 특정 대화의 상태와 히스토리를 담는 컨테이너

## Runtime이란 무엇인가?

ADK Runtime은 사용자 상호작용 중에 에이전트 애플리케이션을 구동하는 기본 엔진입니다. 
정의된 에이전트, 도구, 콜백을 가져와서 
사용자 입력에 대한 응답으로 실행을 조율하고, 
정보 흐름, 상태 변경, LLM이나 스토리지와 같은 외부 서비스와의 상호작용을 관리하는 시스템입니다.

Runtime을 에이전트 애플리케이션의 **"엔진"**으로 생각해보세요. 
여러분이 부품들(에이전트, 도구)을 정의하면, Runtime이 그것들이 어떻게 연결되고 함께 실행되어 사용자의 요청을 충족시키는지 처리합니다.

## 핵심 아이디어: Event Loop

ADK Runtime의 핵심은 **Event Loop**에서 작동합니다. 
이 루프는 `Runner` 컴포넌트와 정의된 "Execution Logic"(에이전트, LLM 호출, 콜백, 도구를 포함) 간의 양방향 통신을 촉진합니다.

![intro_components.png](../assets/event-loop.png)

간단히 말하면:

1. `Runner`가 사용자 쿼리를 받고 메인 `Agent`에게 처리를 시작하도록 요청합니다.

2. `Agent`(및 관련 로직)는 보고할 것이 있을 때까지 실행됩니다(응답, 도구 사용 요청, 상태 변경 등) – 그런 다음 `Event`를 **yield**하거나 **emit**합니다.

3. `Runner`가 이 `Event`를 받고, 관련된 액션들(서비스를 통한 상태 변경 저장 등)을 처리한 후, 이벤트를 앞으로 전달합니다(예: 사용자 인터페이스로).

4. `Runner`가 이벤트를 처리한 **후에만** `Agent`의 로직이 일시정지된 지점에서 **재개**되며, 이제 Runner가 커밋한 변경사항의 효과를 볼 수 있습니다.

5. 에이전트가 현재 사용자 쿼리에 대해 더 이상 yield할 이벤트가 없을 때까지 이 사이클이 반복됩니다.

이 이벤트 기반 루프는 ADK가 에이전트 코드를 실행하는 방식을 지배하는 기본 패턴입니다.

## 핵심: Event Loop - 내부 작동 방식

Event Loop는 `Runner`와 사용자 정의 코드(에이전트, 도구, 콜백, 설계 문서에서는 "Execution Logic" 또는 "Logic Components"로 통칭) 간의 상호작용을 정의하는 핵심 운영 패턴입니다. 
(Python의 `agent_to_run.run_async(...)`)

명확한 책임 분할을 설정합니다:

!!! Note
    특정 메서드 이름과 매개변수 이름은 SDK 언어에 따라 약간씩 다를 수 있습니다(예: Java의 `agent_to_run.runAsync(...)`, Python의 `agent_to_run.run_async(...)`). 자세한 내용은 언어별 API 문서를 참조하세요.

### Runner의 역할 (오케스트레이터)

`Runner`는 단일 사용자 호출에 대한 중앙 조정자 역할을 합니다. 

루프에서의 책임은 다음과 같습니다:
1. **시작:** 최종 사용자의 쿼리(`new_message`)를 받고 
일반적으로 `SessionService`를 통해 세션 히스토리에 추가합니다.

2. **시작:** 메인 에이전트의 실행 메서드(예: `agent_to_run.run_async(...)`)를 호출하여 이벤트 생성 프로세스를 시작합니다.

3. **수신 및 처리:** 에이전트 로직이 `Event`를 `yield`하거나 `emit`할 때까지 기다립니다. 
이벤트를 받으면 Runner가 **즉시 처리**합니다. 
여기에는 다음이 포함됩니다:
      * 구성된 `Services`(`SessionService`, `ArtifactService`, `MemoryService`)를 사용하여 `event.actions`에 표시된 변경사항(예: `state_delta`, `artifact_delta`)을 커밋합니다.
      * 기타 내부 정리 작업을 수행합니다.

4. **상위로 전달:** 처리된 이벤트를 앞으로 전달합니다(예: 호출 애플리케이션이나 렌더링을 위한 UI로).

5. **반복:** 에이전트 로직에 대해 yield된 이벤트의 처리가 완료되었음을 신호하여 재개하고 *다음* 이벤트를 생성할 수 있도록 합니다.

*개념적 Runner 루프:*

=== "Python"

    ```py
    # Runner의 메인 루프 로직의 단순화된 뷰
    def run(new_query, ...) -> Generator[Event]:
        # 1. new_query를 세션 이벤트 히스토리에 추가 (SessionService를 통해)
        session_service.append_event(session, Event(author='user', content=new_query))
    
        # 2. 에이전트를 호출하여 이벤트 루프 시작
        agent_event_generator = agent_to_run.run_async(context)
    
        async for event in agent_event_generator:
            # 3. 생성된 이벤트를 처리하고 변경사항 커밋
            session_service.append_event(session, event) # 상태/아티팩트 델타 등을 커밋
            # memory_service.update_memory(...) # 해당하는 경우
            # artifact_service는 에이전트 실행 중 컨텍스트를 통해 이미 호출되었을 수 있음
    
            # 4. 상위 처리(예: UI 렌더링)를 위해 이벤트 yield
            yield event
            # Runner가 암시적으로 에이전트 생성기가 yield 후 계속할 수 있음을 신호
    ```

### Execution Logic의 역할 (Agent, Tool, Callback)

에이전트, 도구, 콜백 내의 코드는 실제 계산과 의사결정을 담당합니다. 

루프와의 상호작용에는 다음이 포함됩니다:
1. **실행:** 실행이 재개되었을 때의 세션 상태를 포함하여 현재 `InvocationContext`를 기반으로 로직을 실행합니다.

2. **Yield:** 로직이 통신이 필요할 때(메시지 전송, 도구 호출, 상태 변경 보고), 관련 내용과 액션을 포함한 `Event`를 구성한 다음 이 이벤트를 `Runner`에게 `yield`합니다.

3. **일시정지:** 중요한 것은 에이전트 로직의 실행이 `yield` 문 **직후에 즉시 일시정지**된다는 것입니다. 
`Runner`가 3단계(처리 및 커밋)를 완료할 때까지 기다립니다.

4. **재개:** `Runner`가 yield된 이벤트를 처리한 **후에만** 에이전트 로직이 `yield` 바로 다음 문장에서 실행을 재개합니다.

5. **업데이트된 상태 보기:** 재개 시, 에이전트 로직은 이제 `Runner`가 *이전에 yield된* 이벤트에서 커밋한 변경사항을 반영하는 세션 상태(`ctx.session.state`)에 안정적으로 접근할 수 있습니다.

*개념적 Execution Logic:*

=== "Python"

    ```py
    # Agent.run_async, callback, tool 내부 로직의 단순 예시

    # ... 이전 코드가 현재 state에 기반해 실행됨 ...

    # 1. 변화 또는 출력을 해야 하는 시점에서 event를 만듦
    # 예시: state 업데이트
    update_data = {'field_1': 'value_2'}
    event_with_state_change = Event(
        author=self.name,
        actions=EventActions(state_delta=update_data),
        content=types.Content(parts=[types.Part(text="State updated.")])
        # ... 기타 event 필드 ...
    )

    # 2. Runner가 처리 및 commit하도록 event를 yield
    yield event_with_state_change
    # <<<<<<<<<<<< 이 지점에서 실행(Python)이 일시정지됨 >>>>>>>>>>>>

    # <<<<<<<<<<<< RUNNER가 event를 처리 및 commit함 >>>>>>>>>>>>

    # 3. 위 event 처리가 끝난 후에만 실행이 재개됨
    # 이제 Runner가 commit한 state가 코드에서 신뢰할 수 있게 반영됨
    # 이후 코드는 yield된 event 결과로 변화된 state를 전제로 안전하게 동작
    val = ctx.session.state['field_1']
    # 여기서 `val`은 항상 "value_2"(Runner가 정상적으로 commit했다고 가정할 때)
    print(f"Resumed execution. Value of field_1 is now: {val}")

    # ... 계속해서 추가 코드 실행 가능 ...
    # 필요하다면 이후에 또 다른 event yield 가능
    ```

`Runner`와 Execution Logic 간의 `Event` 객체에 의해 중재되는 
이 협력적인 yield/pause/resume 사이클이 ADK Runtime의 핵심을 형성합니다.

## Runtime의 주요 구성요소

에이전트 호출을 실행하기 위해 ADK Runtime 내에서 여러 구성요소가 함께 작동합니다. 

이들의 역할을 이해하면 이벤트 루프가 어떻게 작동하는지 명확해집니다:
1. ### `Runner`

      * **역할:** 단일 사용자 쿼리의 메인 진입점이자 오케스트레이터(`run_async`).
      
      * **기능:** 전체 Event Loop를 관리하고, Execution Logic에서 yield된 이벤트를 받으며, 
      Services와 조율하여 이벤트 액션(상태/아티팩트 변경)을 처리하고 커밋하며, 
      처리된 이벤트를 상위로 전달합니다(예: UI로). 
      
      본질적으로 yield된 이벤트를 기반으로 대화를 차례대로 진행시킵니다. 
      (`google.adk.runners.runner`에 정의됨).

2. ### Execution Logic 구성요소

      * **역할:** 사용자 정의 코드와 핵심 에이전트 기능을 포함하는 부분들.
      
      * **구성요소:**
      * `Agent` (`BaseAgent`, `LlmAgent` 등): 
      정보를 처리하고 액션을 결정하는 주요 로직 단위들. 
      이벤트를 yield하는 `_run_async_impl` 메서드를 구현합니다.
      
      * `Tools` (`BaseTool`, `FunctionTool`, `AgentTool` 등): 
      에이전트(종종 `LlmAgent`)가 외부 세계와 상호작용하거나 특정 작업을 수행하는 데 사용하는 외부 함수나 기능들. 
      실행하고 결과를 반환하며, 그 결과는 이벤트로 래핑됩니다.
      
      * `Callbacks` (함수들): 
      에이전트에 연결된 사용자 정의 함수들(예: `before_agent_callback`, `after_model_callback`)로, 
      실행 흐름의 특정 지점에 연결되어 동작이나 상태를 수정할 수 있으며, 그 효과는 이벤트에 캡처됩니다.
      
      * **기능:** 실제 사고, 계산, 또는 외부 상호작용을 수행합니다. 
      결과나 필요사항을 **`Event` 객체를 yield**하여 전달하고 Runner가 처리할 때까지 일시정지합니다.

3. ### `Event`

      * **역할:** `Runner`와 Execution Logic 간에 주고받는 메시지.
      
      * **기능:** 원자적 발생(사용자 입력, 에이전트 텍스트, 도구 호출/결과, 상태 변경 요청, 제어 신호)을 나타냅니다. 
      발생의 내용과 의도된 부작용(`state_delta`와 같은 `actions`)을 모두 포함합니다.

4. ### `Services`

      * **역할:** 영구적이거나 공유되는 리소스를 관리하는 백엔드 구성요소들. 
      주로 이벤트 처리 중 `Runner`에 의해 사용됩니다.
      
      * **구성요소:**
      * `SessionService` (`BaseSessionService`, `InMemorySessionService` 등): 
      `Session` 객체를 관리하며, 저장/로드, 세션 상태에 `state_delta` 적용, `event history`에 이벤트 추가를 포함합니다.
      
      * `ArtifactService` (`BaseArtifactService`, `InMemoryArtifactService`, `GcsArtifactService` 등): 
      바이너리 아티팩트 데이터의 저장 및 검색을 관리합니다. 
      `save_artifact`는 실행 로직 중 컨텍스트를 통해 호출되지만, 이벤트의 `artifact_delta`는 Runner/SessionService에 대한 액션을 확인합니다.
      
      * `MemoryService` (`BaseMemoryService` 등): (선택사항) 사용자에 대한 세션 간 장기 시맨틱 메모리를 관리합니다.
      
      * **기능:** 영구 저장소 계층을 제공합니다. 
      `Runner`가 `event.actions`에 의해 신호된 변경사항이 Execution Logic이 재개되기 **전에** 안정적으로 저장되도록 상호작용합니다.

5. ### `Session`

      * **역할:** 사용자와 애플리케이션 간의 *특정 대화*에 대한 상태와 히스토리를 담는 데이터 컨테이너.
      
      * **기능:** 현재 `state` 딕셔너리, 모든 과거 `events` 목록(`event history`), 관련 아티팩트에 대한 참조를 저장합니다. 
      `SessionService`에 의해 관리되는 상호작용의 주요 기록입니다.

6. ### `Invocation`

      * **역할:** `Runner`가 받는 순간부터 
      에이전트 로직이 해당 쿼리에 대한 이벤트 yield를 마칠 때까지 
      *단일* 사용자 쿼리에 대한 응답으로 발생하는 모든 것을 나타내는 개념적 용어.
      
      * **기능:** 호출은 여러 에이전트 실행(에이전트 전송이나 `AgentTool` 사용 시), 여러 LLM 호출, 도구 실행, 콜백 실행을 포함할 수 있으며, 
      모두 `InvocationContext` 내의 단일 `invocation_id`로 연결됩니다. 
      `temp:`로 접두사가 붙은 상태 변수는 단일 호출에 엄격하게 범위가 제한되며 이후 폐기됩니다.

이러한 구성요소들이 Event Loop를 통해 지속적으로 상호작용하여 사용자의 요청을 처리합니다.

## 작동 방식: 단순화된 호출

도구를 호출하는 LLM 에이전트를 포함하는 일반적인 사용자 쿼리에 대한 단순화된 흐름을 추적해보겠습니다:

![intro_components.png](../assets/invocation-flow.png)

### 단계별 분석

1. **사용자 입력:** 사용자가 쿼리를 전송합니다(예: "프랑스의 수도는 무엇인가요?").

2. **Runner 시작:** `Runner.run_async`가 시작됩니다. 
관련 `Session`을 로드하고 사용자 쿼리를 세션 히스토리의 첫 번째 `Event`로 추가하기 위해 `SessionService`와 상호작용합니다. 
`InvocationContext` (`ctx`)가 준비됩니다.

3. **에이전트 실행:** `Runner`가 지정된 루트 에이전트(예: `LlmAgent`)에서 `agent.run_async(ctx)`를 호출합니다.

4. **LLM 호출 (예시):** `Agent_Llm`이 도구를 호출하여 정보가 필요하다고 판단합니다. 
`LLM`에 대한 요청을 준비합니다. LLM이 `MyTool`을 호출하기로 결정했다고 가정해보겠습니다.

5. **FunctionCall 이벤트 Yield:** `Agent_Llm`이 LLM으로부터 `FunctionCall` 응답을 받고, 
이를 `Event(author='Agent_Llm', content=Content(parts=[Part(function_call=...)]))`로 래핑한 다음 
이 이벤트를 `yield`하거나 `emit`합니다.

6. **에이전트 일시정지:** `Agent_Llm`의 실행이 `yield` 직후 즉시 일시정지됩니다.

7. **Runner 처리:** `Runner`가 FunctionCall 이벤트를 받습니다. 
이를 히스토리에 기록하기 위해 `SessionService`에 전달합니다. 
그런 다음 `Runner`가 이벤트를 사용자(또는 애플리케이션)에게 상위로 yield합니다.

8. **에이전트 재개:** `Runner`가 이벤트가 처리되었음을 신호하고, `Agent_Llm`이 실행을 재개합니다.

9. **도구 실행:** `Agent_Llm`의 내부 흐름이 이제 요청된 `MyTool`을 실행하도록 진행합니다. 
`tool.run_async(...)`를 호출합니다.

10. **도구 결과 반환:** `MyTool`이 실행되고 결과를 반환합니다(예: `{'result': 'Paris'}`).

11. **FunctionResponse 이벤트 Yield:** 에이전트(`Agent_Llm`)가 도구 결과를 `FunctionResponse` 부분을 포함한 `Event`로 래핑합니다
(예: `Event(author='Agent_Llm', content=Content(role='user', parts=[Part(function_response=...)]))`). 
도구가 상태(`state_delta`)를 수정하거나 아티팩트(`artifact_delta`)를 저장한 경우 이 이벤트는 `actions`도 포함할 수 있습니다. 
에이전트가 이 이벤트를 `yield`합니다.

12. **에이전트 일시정지:** `Agent_Llm`이 다시 일시정지됩니다.

13. **Runner 처리:** `Runner`가 FunctionResponse 이벤트를 받습니다. 이를 `SessionService`에 전달하여 `state_delta`/`artifact_delta`를 적용하고 이벤트를 히스토리에 추가합니다. `Runner`가 이벤트를 상위로 yield합니다.

14. **에이전트 재개:** `Agent_Llm`이 재개되며, 이제 도구 결과와 모든 상태 변경사항이 커밋되었음을 알 수 있습니다.

15. **최종 LLM 호출 (예시):** `Agent_Llm`이 자연어 응답을 생성하기 위해 도구 결과를 `LLM`에 다시 전송합니다.

16. **최종 텍스트 이벤트 Yield:** `Agent_Llm`이 `LLM`으로부터 최종 텍스트를 받고, 이를 `Event(author='Agent_Llm', content=Content(parts=[Part(text=...)]))`로 래핑한 다음 `yield`합니다.

17. **에이전트 일시정지:** `Agent_Llm`이 일시정지됩니다.

18. **Runner 처리:** `Runner`가 최종 텍스트 이벤트를 받고, 히스토리를 위해 `SessionService`에 전달한 다음 사용자에게 상위로 yield합니다. 이것은 아마도 `is_final_response()`로 표시될 것입니다.

19. **에이전트 재개 및 완료:** `Agent_Llm`이 재개됩니다. 이 호출에 대한 작업을 완료했으므로 `run_async` 생성기가 종료됩니다.

20. **Runner 완료:** `Runner`가 에이전트의 생성기가 소진되었음을 보고 이 호출에 대한 루프를 완료합니다.

이 yield/pause/process/resume 사이클은 상태 변경사항이 일관되게 적용되고 실행 로직이 이벤트를 yield한 후 항상 가장 최근에 커밋된 상태에서 작동하도록 보장합니다.

## 중요한 Runtime 동작

ADK Runtime이 
상태, 스트리밍, 비동기 작업을 처리하는 몇 가지 핵심 측면을 이해하는 것은 
예측 가능하고 효율적인 에이전트를 구축하는 데 중요합니다.

### 상태 업데이트 및 커밋 타이밍

* **규칙:** 코드(에이전트, 도구, 콜백 내)가 세션 상태를 수정할 때(예: `context.state['my_key'] = 'new_value'`), 
이 변경사항은 처음에 현재 `InvocationContext` 내에서 로컬로 기록됩니다. 
변경사항은 코드에 의해 `yield`되고 
`Runner`에 의해 처리된 `actions`에 해당하는 `state_delta`를 포함하는 `Event`가 전달된 **후에만** 
영구적으로 저장(`SessionService`에 의해 저장)됩니다.

* **함의:** `yield`에서 재개한 **후에** 실행되는 코드는 
*yield된 이벤트*에서 신호된 상태 변경사항이 커밋되었다고 안정적으로 가정할 수 있습니다.

=== "Python"

    ```py
    # 에이전트 로직 내부 (개념적)
    
    # 1. 상태 수정
    ctx.session.state['status'] = 'processing'
    event1 = Event(..., actions=EventActions(state_delta={'status': 'processing'}))
    
    # 2. 델타와 함께 이벤트 yield
    yield event1
    # --- 일시정지 --- Runner가 event1을 처리하고, SessionService가 'status' = 'processing'을 커밋 ---
    
    # 3. 실행 재개
    # 이제 커밋된 상태에 의존하는 것이 안전함
    current_status = ctx.session.state['status'] # 'processing'임이 보장됨
    print(f"재개 후 상태: {current_status}")
    ```


### 세션 상태의 "Dirty Reads"

* **정의:** 커밋이 yield **후에** 발생하지만, 
동일한 호출 내에서 **나중에** 실행되지만 상태 변경 이벤트가 실제로 yield되고 처리되기 **전에** 실행되는 코드는 **종종 로컬의 커밋되지 않은 변경사항을 볼 수 있습니다**. 
이를 때때로 "dirty read"라고 합니다.

* **예시:**

=== "Python"

    ```py
    # before_agent_callback의 코드
    callback_context.state['field_1'] = 'value_1'
    # 상태가 로컬로 'value_1'로 설정되었지만 아직 Runner에 의해 커밋되지 않음
    
    # ... 에이전트가 실행됨 ...
    
    # 동일한 호출 내에서 나중에 호출된 도구의 코드
    # 읽기 가능함 (dirty read), 하지만 'value_1'이 아직 영구적임이 보장되지 않음.
    val = tool_context.state['field_1'] # 'val'은 여기서 'value_1'일 가능성이 높음
    print(f"도구에서 dirty read 값: {val}")
    
    # state_delta={'field_1': 'value_1'}을 포함하는 이벤트가
    # 이 도구가 실행된 *후에* yield되고 Runner에 의해 처리된다고 가정.
    ```


* **함의:**
  * **이점:** 단일 복잡한 단계 내의 로직의 다른 부분들(예: 다음 LLM 턴 전의 여러 콜백이나 도구 호출)이 전체 yield/커밋 사이클을 기다리지 않고 상태를 사용하여 조율할 수 있게 합니다.

  * **주의사항:** 중요한 로직에 대해 dirty read에 크게 의존하는 것은 위험할 수 있습니다. 
  `state_delta`를 포함하는 이벤트가 yield되고 `Runner`에 의해 처리되기 **전에** 호출이 실패하면, 커밋되지 않은 상태 변경사항이 손실됩니다. 
  중요한 상태 전환의 경우, 성공적으로 처리되는 이벤트와 연결되어 있는지 확인하세요.

### 스트리밍 vs. 비스트리밍 출력 (`partial=True`)

이것은 주로 LLM의 응답이 처리되는 방식과 관련이 있으며, 
특히 스트리밍 생성 API를 사용할 때 중요합니다.

* **스트리밍:** LLM이 토큰별로 또는 작은 청크로 응답을 생성합니다.

  * 프레임워크(종종 `BaseLlmFlow` 내에서)가 단일 개념적 응답에 대해 여러 `Event` 객체를 yield합니다. 
  이러한 이벤트 대부분은 `partial=True`를 가집니다.

  * `Runner`는 `partial=True`인 이벤트를 받으면 일반적으로 **즉시 상위로 전달**합니다(UI 표시용) 
  하지만 **`actions` 처리(예: `state_delta`)를 건너뜁니다**.

  * 결국 프레임워크가 해당 응답에 대한 최종 이벤트를 yield하며, 
  이는 비부분적(`partial=False` 또는 `turn_complete=True`를 통해 암시적으로)으로 표시됩니다.

  * `Runner`는 **이 최종 이벤트만 완전히 처리**하여 관련된 `state_delta` 또는 `artifact_delta`를 커밋합니다.

* **비스트리밍:** LLM이 전체 응답을 한 번에 생성합니다. 
프레임워크가 비부분적으로 표시된 단일 이벤트를 yield하며, `Runner`가 이를 완전히 처리합니다.

* **중요한 이유:** LLM의 *완전한* 응답을 기반으로 상태 변경사항이 원자적으로 한 번만 적용되도록 보장하면서, 
여전히 UI가 생성되는 대로 텍스트를 점진적으로 표시할 수 있도록 합니다.

## 비동기가 주요 (`run_async`)

* **핵심 설계:** ADK Runtime은 동시 작업(LLM 응답이나 도구 실행 대기 등)을 블로킹 없이 효율적으로 처리하기 위해 
비동기 라이브러리(Python의 `asyncio`)를 기반으로 근본적으로 구축되었습니다.

* **메인 진입점:** `Runner.run_async`는 에이전트 호출을 실행하는 주요 메서드입니다. 
모든 핵심 실행 가능한 구성요소(에이전트, 특정 플로우)는 내부적으로 `비동기` 메서드를 사용합니다.

* **동기 편의성 (`run`):
** 동기 `Runner.run` 메서드는 주로 편의를 위해 존재합니다(예: 간단한 스크립트나 테스트 환경에서). 
그러나 내부적으로 `Runner.run`은 일반적으로 `Runner.run_async`를 호출하고 비동기 이벤트 루프 실행을 관리합니다.

* **개발자 경험:** 
최고의 성능을 위해 애플리케이션(예: ADK를 사용하는 웹 서버)을 비동기로 설계하는 것을 권장합니다. 
Python에서는 `asyncio`를 사용합니다.

* **동기 콜백/도구:** ADK 프레임워크는 도구와 콜백에 대해 비동기 및 동기 함수를 모두 지원합니다.
    * **블로킹 I/O:** 장기 실행 동기 I/O 작업의 경우, 프레임워크는 정체를 방지하려고 시도합니다. 
    Python ADK는 `asyncio.to_thread`를 사용할 수 있습니다.

    * **CPU 집약적 작업:** 순수하게 CPU 집약적인 동기 작업은 두 환경 모두에서 여전히 실행 스레드를 블로킹합니다.

이러한 동작을 이해하면 더 강력한 ADK 애플리케이션을 작성하고 
상태 일관성, 스트리밍 업데이트, 비동기 실행과 관련된 문제를 디버깅하는 데 도움이 됩니다.
