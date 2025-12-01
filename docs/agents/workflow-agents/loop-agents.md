# Loop agents

## 요약

이 문서는 `LoopAgent`에 대해 설명합니다. `LoopAgent`는 하위 Agent들을 루프(즉, 반복적으로) 실행하는 workflow agent입니다. 지정된 반복 횟수나 종료 조건이 충족될 때까지 **Agent 시퀀스를 반복적으로 실행**합니다.

주요 특징:
- **반복 실행**: 하위 Agent들을 반복적으로 실행
- **종료 조건**: 최대 반복 횟수나 조건 기반 종료 지원
- **결정론적**: LLM에 의해 구동되지 않아 실행 방식이 예측 가능

사용 사례: 이미지 생성 검증, 문서 개선 등 반복적 정제가 필요한 작업에 적합합니다.

---

## The `LoopAgent`

`LoopAgent`는 하위 Agent들을 루프(즉, 반복적으로) 실행하는 workflow agent입니다. 
지정된 반복 횟수나 종료 조건이 충족될 때까지 **Agent 시퀀스를 반복적으로 실행**합니다.

워크플로우에 반복이나 반복적 정제(예: 코드 수정)가 포함될 때 `LoopAgent`를 사용하세요.

### 예제

* 음식 이미지를 생성할 수 있는 Agent를 구축하고 싶지만, 때때로 특정 수의 항목(예: 바나나 5개)을 생성하고 싶을 때 이미지에서 다른 수의 항목(예: 바나나 7개의 이미지)을 생성합니다. 
두 가지 도구가 있습니다: `Generate Image`, `Count Food Items`. 
지정된 수의 항목을 올바르게 생성하거나 특정 반복 횟수 후에 이미지 생성을 중단할 때까지 계속 생성하고 싶으므로, `LoopAgent`를 사용하여 Agent를 구축해야 합니다.

다른 [workflow agents](index.md)와 마찬가지로, `LoopAgent`는 LLM에 의해 구동되지 않으며, 따라서 실행 방식이 결정론적입니다. 
그렇다고 해서 workflow agents는 실행(즉, 루프에서)에만 관심이 있고 내부 로직에는 관심이 없습니다. 
workflow agent의 도구나 하위 Agent들은 LLM을 활용할 수도 있고 그렇지 않을 수도 있습니다.

### 작동 방식

`LoopAgent`의 `Run Async` 메서드가 호출되면 다음 작업을 수행합니다:

1. **하위 Agent 실행:** 하위 Agent 리스트를 *순서대로* 반복합니다. *각* 하위 Agent에 대해 Agent의 `Run Async` 메서드를 호출합니다.

2. **종료 확인:**

    *중요하게도*, `LoopAgent` 자체는 언제 루프를 중단할지 본질적으로 결정하지 않습니다. 
    무한 루프를 방지하기 위해 종료 메커니즘을 *반드시* 구현해야 합니다. 
    일반적인 전략은 다음과 같습니다:

    * **최대 반복 횟수**: `LoopAgent`에서 최대 반복 횟수를 설정합니다. **루프는 해당 횟수만큼 반복 후 종료됩니다**.
    
    * **하위 Agent로부터의 에스컬레이션**: 하나 이상의 하위 Agent를 설계하여 조건을 평가합니다(예: "문서 품질이 충분히 좋은가?", "합의가 도달되었는가?"). 
    조건이 충족되면 하위 Agent가 종료를 신호할 수 있습니다(예: 사용자 정의 이벤트 발생, 공유 컨텍스트에 플래그 설정, 특정 값 반환).

![Loop Agent](../../assets/loop-agent.png)

### 전체 예제: 반복적 문서 개선

문서를 반복적으로 개선하고 싶은 시나리오를 상상해보세요:

* **Writer Agent:** 주제에 대해 초안을 생성하거나 정제하는 `LlmAgent`입니다.
* **Critic Agent:** 초안을 비판하고 개선 영역을 식별하는 `LlmAgent`입니다.

    ```py
    LoopAgent(sub_agents=[WriterAgent, CriticAgent], max_iterations=5)
    ```

이 설정에서 `LoopAgent`는 반복적 프로세스를 관리합니다. 
`CriticAgent`는 **문서가 만족스러운 품질 수준에 도달했을 때 "STOP" 신호를 반환하도록 설계**되어 추가 반복을 방지할 수 있습니다. 
또는 `max iterations` 매개변수를 사용하여 프로세스를 고정된 수의 사이클로 제한하거나, 중단 결정을 내리기 위한 외부 로직을 구현할 수 있습니다. 
**루프는 최대 5번 실행**되어 반복적 정제가 무한히 계속되지 않도록 보장합니다.

???+ "Full Code"

    === "Python"
        ```py
        --8<-- "examples/python/snippets/agents/workflow-agents/loop_agent_doc_improv_agent.py:init"
        ```
    === "Java"
        ```java
        --8<-- "examples/java/snippets/src/main/java/agents/workflow/LoopAgentExample.java:init"
        ```

```python
# Interaction function (agent 이름과 flow를 보여주도록 수정)
async def call_pipeline_async(initial_topic: str, user_id: str, session_id: str):

    try:
        async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=initial_message):
            is_final = event.is_final_response() # ??? 어떤 조건에서 이게 True가 되는지?

            # exit_loop tool의 escalation에 의해 loop가 종료되었는지 확인
            # 참고: escalation action은 *tool response* event나
            # summarization이 발생하는 경우 *subsequent model response*에 연결될 수 있음
            # RefinerAgent가 tool을 호출하는지( tool의 print 문으로 표시) 또는 max iterations에 도달했는지로
            # loop 종료를 감지함
            if event.actions and event.actions.escalate:
                 break

            elif event.error_message:
                 print(f"  -> Error from {author_name}: {event.error_message}")
                 break # 에러 시 중단

    except Exception as e: print(f"\n❌ An error occurred during agent execution: {e}")

    # exit_loop가 (추정으로) 호출되었는지에 따라 최종 상태 결정
    if pipeline_finished_via_exit:
        print(f"\n--- Pipeline Finished (Terminated by exit_loop) ---")
    else:
        print(f"\n--- Pipeline Finished (Max iterations {refinement_loop.max_iterations} reached or error) ---")

    print(f"Final Document Output:\n{last_known_doc}")

    # 최종 state 조회
    final_session_object = runner.session_service.get_session(app_name=APP_NAME,user_id=user_id, session_id=session_id)
    print("\n--- Final Session State ---")
    if final_session_object: print(final_session_object.state)
    else: print("State not found (Final session object could not be retrieved).")
    print("-" * 30)
```