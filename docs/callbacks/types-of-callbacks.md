# Callback 유형

## 요약

이 문서는 ADK에서 제공하는 다양한 Callback 유형에 대해 설명합니다. 각 Callback이 언제 실행되고 어떤 컨텍스트를 받는지 이해하는 것이 효과적으로 사용하는 핵심입니다.

주요 내용:
- **Agent Lifecycle Callbacks**: `before_agent_callback`, `after_agent_callback` - agent 실행 전후 제어
- **LLM Interaction Callbacks**: `before_model_callback`, `after_model_callback` - LLM 상호작용 전후 제어
- **Tool Execution Callbacks**: `before_tool_callback`, `after_tool_callback` - 도구 실행 전후 제어
- **제어 메커니즘**: `None` 반환으로 기본 동작 허용, 특정 객체 반환으로 동작 오버라이드
- **실제 예제**: 각 Callback 유형별 구체적인 사용 사례와 코드 예제

이 Callback들은 agent의 실행 과정을 세밀하게 제어하고 사용자 정의할 수 있게 해주는 강력한 도구입니다.

---

프레임워크는 agent 실행의 다양한 단계에서 트리거되는 서로 다른 유형의 callbacks를 제공합니다. 각 callback이 언제 실행되고 어떤 컨텍스트를 받는지 이해하는 것이 효과적으로 사용하는 핵심입니다.

## Agent Lifecycle Callbacks

이러한 callbacks는 `BaseAgent`를 상속하는 *모든* agent에서 사용할 수 있습니다 (`LlmAgent`, `SequentialAgent`, `ParallelAgent`, `LoopAgent` 등 포함).

!!! Note
    특정 메서드 이름이나 반환 타입은 SDK 언어에 따라 약간 다를 수 있습니다 (예: Python에서 `None` 반환, Java에서 `Optional.empty()` 또는 `Maybe.empty()` 반환). 자세한 내용은 언어별 API 문서를 참조하세요.

### Before Agent Callback

**언제:** agent의 `_run_async_impl` (또는 `_run_live_impl`) 메서드가 실행되기 *바로 전에* 호출됩니다. agent의 `InvocationContext`가 생성된 후이지만 핵심 로직이 시작되기 *전에* 실행됩니다.

**목적:** 이 특정 agent 실행에만 필요한 리소스나 상태 설정, 실행이 시작되기 전에 세션 상태(`callback_context.state`)에 대한 검증 검사 수행, agent 활동의 진입점 로깅, 또는 핵심 로직이 사용하기 전에 호출 컨텍스트를 잠재적으로 수정하는 데 이상적입니다.


??? "코드"
    === "Python"
    
        ```python
        --8<-- "examples/python/snippets/callbacks/before_agent_callback.py"
        ```
    
    === "Java"
    
        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/BeforeAgentCallbackExample.java:init"
        ```


**`before_agent_callback` 예제에 대한 참고사항:**

* **보여주는 것:** 이 예제는 `before_agent_callback`을 보여줍니다. 이 callback은 주어진 요청에 대한 agent의 주요 처리 로직이 시작되기 *바로 전에* 실행됩니다.
* **작동 방식:** callback 함수(`check_if_agent_should_run`)는 세션 상태의 플래그(`skip_llm_agent`)를 확인합니다.
    * 플래그가 `True`이면, callback이 `types.Content` 객체를 반환합니다. 이는 ADK 프레임워크에게 agent의 주요 실행을 완전히 **건너뛰고** callback의 반환된 콘텐츠를 최종 응답으로 사용하라고 알려줍니다.
    * 플래그가 `False`이거나 (설정되지 않았으면), callback이 `None` 또는 빈 객체를 반환합니다. 이는 ADK 프레임워크에게 agent의 정상적인 실행을 **계속하라고** 알려줍니다 (이 경우 LLM 호출).
* **예상 결과:** 두 가지 시나리오를 볼 수 있습니다:
    1. `skip_llm_agent: True` 상태가 *있는* 세션에서, agent의 LLM 호출이 우회되고 출력이 callback에서 직접 나옵니다 ("Agent... skipped...").
    2. 해당 상태 플래그가 *없는* 세션에서, callback이 agent가 실행되도록 허용하고 LLM의 실제 응답을 볼 수 있습니다 (예: "Hello!").
* **Callbacks 이해:** 이것은 `before_` callbacks가 **게이트키퍼** 역할을 하는 방식을 강조하며, 주요 단계 *전에* 실행을 가로채고 검사(상태, 입력 검증, 권한과 같은)를 기반으로 잠재적으로 방지할 수 있게 해줍니다.


### After Agent Callback

**언제:** agent의 `_run_async_impl` (또는 `_run_live_impl`) 메서드가 성공적으로 완료된 *바로 후에* 호출됩니다. `before_agent_callback`이 콘텐츠를 반환하여 agent가 건너뛰어졌거나 agent 실행 중에 `end_invocation`이 설정된 경우에는 실행되지 *않습니다*.

**목적:** 정리 작업, 실행 후 검증, agent 활동 완료 로깅, 최종 상태 수정, 또는 agent의 최종 출력을 보강/대체하는 데 유용합니다.

??? "코드"
    === "Python"
    
        ```python
        --8<-- "examples/python/snippets/callbacks/after_agent_callback.py"
        ```
    
    === "Java"
    
        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/AfterAgentCallbackExample.java:init"
        ```


**`after_agent_callback` 예제에 대한 참고사항:**

* **보여주는 것:** 이 예제는 `after_agent_callback`을 보여줍니다. 이 callback은 agent의 주요 처리 로직이 완료되고 결과를 생성한 후, 결과가 최종화되고 반환되기 *바로 전에* 실행됩니다.
* **작동 방식:** callback 함수(`modify_output_after_agent`)는 세션 상태의 플래그(`add_concluding_note`)를 확인합니다.
    * 플래그가 `True`이면, callback이 *새로운* `types.Content` 객체를 반환합니다. 이는 ADK 프레임워크에게 agent의 원래 출력을 callback이 반환한 콘텐츠로 **대체하라고** 알려줍니다.
    * 플래그가 `False`이거나 (설정되지 않았으면), callback이 `None` 또는 빈 객체를 반환합니다. 이는 ADK 프레임워크에게 agent가 생성한 원래 출력을 **사용하라고** 알려줍니다.
*   **예상 결과:** 두 가지 시나리오를 볼 수 있습니다:
    1. `add_concluding_note: True` 상태가 *없는* 세션에서, callback이 agent의 원래 출력("Processing complete!")이 사용되도록 허용합니다.
    2. 해당 상태 플래그가 *있는* 세션에서, callback이 agent의 원래 출력을 가로채고 자체 메시지("Concluding note added...")로 대체합니다.
* **Callbacks 이해:** 이것은 `after_` callbacks가 **후처리** 또는 **수정**을 허용하는 방식을 강조합니다. 단계의 결과(agent의 실행)를 검사하고 로직에 따라 통과시키거나, 변경하거나, 완전히 대체할지 결정할 수 있습니다.

## LLM Interaction Callbacks

이러한 callbacks는 `LlmAgent`에 특화되어 있으며 Large Language Model과의 상호작용 주변에 훅을 제공합니다.

### Before Model Callback

**언제:** `LlmAgent`의 흐름 내에서 LLM에 `generate_content_async` (또는 해당하는) 요청이 전송되기 바로 전에 호출됩니다.

**목적:** LLM으로 가는 요청의 검사와 수정을 허용합니다. 사용 사례에는 동적 지시사항 추가, 상태를 기반으로 한 few-shot 예제 주입, 모델 구성 수정, 가드레일 구현 (욕설 필터와 같은), 또는 요청 수준 캐싱 구현이 포함됩니다.

**반환 값 효과:**  
Callback이 `None` (또는 Java에서 `Maybe.empty()` 객체)을 반환하면 LLM이 정상적인 워크플로우를 계속합니다. Callback이 `LlmResponse` 객체를 반환하면 LLM에 대한 호출이 **건너뛰어집니다**. 반환된 `LlmResponse`가 모델에서 온 것처럼 직접 사용됩니다. 이것은 가드레일이나 캐싱을 구현하는 데 강력합니다.

??? "코드"
    === "Python"
    
        ```python
        --8<-- "examples/python/snippets/callbacks/before_model_callback.py"
        ```
    
    === "Java"
    
        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/BeforeModelCallbackExample.java:init"
        ```

### After Model Callback

**언제:** LLM에서 응답(`LlmResponse`)을 받은 후, 호출하는 agent에 의해 더 처리되기 전에 호출됩니다.

**목적:** 원시 LLM 응답의 검사나 수정을 허용합니다. 사용 사례에는 다음이 포함됩니다:

* 모델 출력 로깅,
* 응답 재포맷팅,
* 모델이 생성한 민감한 정보 검열,
* LLM 응답에서 구조화된 데이터를 파싱하고 `callback_context.state`에 저장
* 또는 특정 오류 코드 처리.

??? "코드"
    === "Python"
    
        ```python
        --8<-- "examples/python/snippets/callbacks/after_model_callback.py"
        ```
    
    === "Java"
    
        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/AfterModelCallbackExample.java:init"
        ```

## Tool Execution Callbacks

이러한 callbacks도 `LlmAgent`에 특화되어 있으며 LLM이 요청할 수 있는 도구(`FunctionTool`, `AgentTool` 등 포함)의 실행 주변에서 트리거됩니다.

### Before Tool Callback

**언제:** LLM이 도구에 대한 함수 호출을 생성한 후, 특정 도구의 `run_async` 메서드가 호출되기 바로 전에 호출됩니다.

**목적:** 도구 인수의 검사와 수정, 실행 전 권한 검사 수행, 도구 사용 시도 로깅, 또는 도구 수준 캐싱 구현을 허용합니다.

**반환 값 효과:**

1. Callback이 `None` (또는 Java에서 `Maybe.empty()` 객체)을 반환하면, 도구의 `run_async` 메서드가 (잠재적으로 수정된) `args`로 실행됩니다.  
2. 딕셔너리 (또는 Java에서 `Map`)가 반환되면, 도구의 `run_async` 메서드가 **건너뛰어집니다**. 반환된 딕셔너리가 도구 호출의 결과로 직접 사용됩니다. 이것은 캐싱이나 도구 동작 오버라이드에 유용합니다.  


??? "코드"
    === "Python"
    
        ```python
        --8<-- "examples/python/snippets/callbacks/before_tool_callback.py"
        ```
    
    === "Java"
    
        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/BeforeToolCallbackExample.java:init"
        ```



### After Tool Callback

**언제:** 도구의 `run_async` 메서드가 성공적으로 완료된 후 호출됩니다.

**목적:** 도구의 결과가 LLM으로 다시 전송되기 전에 (잠재적으로 요약 후) 검사하고 수정할 수 있게 해줍니다. 도구 결과 로깅, 결과 후처리 또는 포맷팅, 또는 결과의 특정 부분을 세션 상태에 저장하는 데 유용합니다.

**반환 값 효과:**

1. Callback이 `None` (또는 Java에서 `Maybe.empty()` 객체)을 반환하면 원래 `tool_response`가 사용됩니다.  
2. 새로운 딕셔너리가 반환되면 원래 `tool_response`를 **대체**합니다. 이것은 LLM이 보는 결과를 수정하거나 필터링할 수 있게 해줍니다.

??? "코드"
    === "Python"
    
        ```python
        --8<-- "examples/python/snippets/callbacks/after_tool_callback.py"
        ```
    
    === "Java"
    
        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/AfterToolCallbackExample.java:init"
        ```
