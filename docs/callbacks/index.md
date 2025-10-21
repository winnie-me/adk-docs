# Callbacks: Agent 동작 관찰, 사용자 정의 및 제어

## 요약

이 문서는 ADK의 Callbacks 기능에 대해 설명합니다. Callbacks는 agent의 실행 과정에 연결하여 동작을 관찰, 사용자 정의, 제어할 수 있는 강력한 메커니즘을 제공합니다.

주요 내용:
- **Callback 개념**: agent 실행의 특정 지점에서 자동으로 호출되는 함수들
- **Callback 유형**: Before/After Agent, Before/After Model, Before/After Tool
- **제어 메커니즘**: `None` 반환으로 기본 동작 허용, 특정 객체 반환으로 동작 오버라이드
- **사용 사례**: 관찰 및 디버깅, 가드레일 구현, 상태 관리, 외부 시스템 통합
- **Context 객체**: CallbackContext와 ToolContext를 통한 실행 상태 정보 접근

Callbacks는 ADK의 핵심 기능으로, 프레임워크 코드를 수정하지 않고도 agent의 동작을 세밀하게 제어할 수 있게 해줍니다.

---

## 소개: Callbacks란 무엇이고 왜 사용하는가?

Callbacks는 ADK의 핵심 기능으로, agent의 실행 과정에 연결할 수 있는 강력한 메커니즘을 제공합니다. 핵심 ADK 프레임워크 코드를 수정하지 않고도 agent의 동작을 특정, 미리 정의된 지점에서 관찰하고 사용자 정의하며 심지어 제어할 수 있게 해줍니다.

**그것들은 무엇인가?** 본질적으로 callbacks는 사용자가 정의하는 표준 함수입니다. 그런 다음 agent를 생성할 때 이러한 함수들을 agent와 연결합니다. ADK 프레임워크가 주요 단계에서 사용자의 함수를 자동으로 호출하여 관찰하거나 개입할 수 있게 합니다. agent의 과정에서 체크포인트와 같다고 생각하세요:

* **agent가 요청에 대한 주요 작업을 시작하기 전과 완료한 후:** agent에게 무언가를 하도록 요청할 때 (예: 질문에 답하기), 응답을 파악하기 위해 내부 로직을 실행합니다.
  * `Before Agent` callback은 해당 특정 요청에 대한 이 주요 작업이 시작되기 *바로 전에* 실행됩니다.
  * `After Agent` callback은 agent가 해당 요청에 대한 모든 단계를 완료하고 최종 결과를 준비한 후, 결과가 반환되기 *바로 전에* 실행됩니다.
  * 이 "주요 작업"은 해당 단일 요청을 처리하기 위한 agent의 *전체* 과정을 포함합니다. 이는 LLM을 호출하기로 결정하고, 실제로 LLM을 호출하고, 도구를 사용하기로 결정하고, 도구를 사용하고, 결과를 처리하고, 마지막으로 답을 구성하는 것을 포함할 수 있습니다. 이러한 callbacks는 본질적으로 해당 상호작용에 대한 입력을 받는 것부터 최종 출력을 생성하는 것까지 전체 시퀀스를 감쌉니다.
* **Large Language Model (LLM)에 요청을 보내기 전이나 응답을 받은 후:** 이러한 callbacks (`Before Model`, `After Model`)은 LLM으로 가고 오는 데이터를 특히 검사하거나 수정할 수 있게 해줍니다.
* **도구(Python 함수나 다른 agent와 같은)를 실행하기 전이나 완료한 후:** 마찬가지로 `Before Tool`과 `After Tool` callbacks는 agent가 호출한 도구의 실행 주변에서 특히 제어 지점을 제공합니다.


![intro_components.png](../assets/callback_flow.png)

**왜 사용하는가?** Callbacks는 상당한 유연성을 제공하고 고급 agent 기능을 가능하게 합니다:

* **관찰 및 디버깅:** 모니터링 및 문제 해결을 위해 중요한 단계에서 상세한 정보를 로깅합니다.  
* **사용자 정의 및 제어:** agent를 통해 흐르는 데이터(LLM 요청이나 도구 결과와 같은)를 수정하거나 로직에 따라 특정 단계를 완전히 우회합니다.  
* **가드레일 구현:** 안전 규칙을 강제하고, 입력/출력을 검증하거나, 허용되지 않는 작업을 방지합니다.  
* **상태 관리:** 실행 중에 agent의 세션 상태를 읽거나 동적으로 업데이트합니다.  
* **통합 및 향상:** 외부 작업(API 호출, 알림)을 트리거하거나 캐싱과 같은 기능을 추가합니다.

!!! tip
    보안 가드레일과 정책을 구현할 때는 Callbacks보다 더 나은 모듈성과 유연성을 위해 ADK Plugins를 사용하세요. 자세한 내용은 [보안 가드레일을 위한 Callbacks와 Plugins](/adk-docs/safety/#callbacks-and-plugins-for-security-guardrails)를 참조하세요.

**추가 방법:**

??? "코드"
    === "Python"
    
        ```python
        --8<-- "examples/python/snippets/callbacks/callback_basic.py:callback_basic"
        ```
    
    === "Java"
    
        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/AgentWithBeforeModelCallback.java:init"
        ```

## Callback 메커니즘: 가로채기 및 제어

ADK 프레임워크가 callback이 실행될 수 있는 지점(예: LLM을 호출하기 바로 전)을 만나면, 해당 agent에 대해 해당하는 callback 함수를 제공했는지 확인합니다. 제공했다면 프레임워크가 사용자의 함수를 실행합니다.

**컨텍스트가 핵심:** 사용자의 callback 함수가 고립되어 호출되지 않습니다. 프레임워크가 인수로 특별한 **컨텍스트 객체** (`CallbackContext` 또는 `ToolContext`)를 제공합니다. 이러한 객체는 호출 세부사항, 세션 상태, 그리고 잠재적으로 artifacts나 memory와 같은 서비스에 대한 참조를 포함하여 agent 실행의 현재 상태에 대한 중요한 정보를 포함합니다. 이러한 컨텍스트 객체를 사용하여 상황을 이해하고 프레임워크와 상호작용합니다. (전체 세부사항은 전용 "Context Objects" 섹션 참조).

**흐름 제어 (핵심 메커니즘):** Callbacks의 가장 강력한 측면은 **반환 값**이 agent의 후속 작업에 영향을 미치는 방식에 있습니다. 이것이 실행 흐름을 가로채고 제어하는 방법입니다:

1. **`return None` (기본 동작 허용):**  

    * 특정 반환 타입은 언어에 따라 다를 수 있습니다. Java에서는 해당하는 반환 타입이 `Optional.empty()`입니다. 언어별 가이드는 API 문서를 참조하세요.
    * 이것은 callback이 작업을 완료했고 (예: 로깅, 검사, `llm_request`와 같은 *변경 가능한* 입력 인수에 대한 사소한 수정) ADK agent가 **정상적인 작업을 계속해야 함**을 신호하는 표준 방법입니다.  
    * `before_*` callbacks (`before_agent`, `before_model`, `before_tool`)의 경우, `None`을 반환하면 시퀀스의 다음 단계(agent 로직 실행, LLM 호출, 도구 실행)가 발생합니다.  
    * `after_*` callbacks (`after_agent`, `after_model`, `after_tool`)의 경우, `None`을 반환하면 이전 단계에서 방금 생성된 결과(agent의 출력, LLM의 응답, 도구의 결과)가 있는 그대로 사용됩니다.

2. **`return <Specific Object>` (기본 동작 오버라이드):**  

    * *특정 타입의 객체*를 반환하는 것(대신 `None`)은 ADK agent의 기본 동작을 **오버라이드**하는 방법입니다. 프레임워크가 사용자가 반환한 객체를 사용하고 일반적으로 따라야 할 단계를 *건너뛰거나* 방금 생성된 결과를 *대체*합니다.  
    * **`before_agent_callback` → `types.Content`**: agent의 주요 실행 로직(`_run_async_impl` / `_run_live_impl`)을 건너뜁니다. 반환된 `Content` 객체가 이 턴에 대한 agent의 최종 출력으로 즉시 처리됩니다. 간단한 요청을 직접 처리하거나 액세스 제어를 강제하는 데 유용합니다.  
    * **`before_model_callback` → `LlmResponse`**: 외부 Large Language Model에 대한 호출을 건너뜁니다. 반환된 `LlmResponse` 객체가 LLM의 실제 응답인 것처럼 처리됩니다. 입력 가드레일, 프롬프트 검증, 또는 캐시된 응답 제공을 구현하는 데 이상적입니다.  
    * **`before_tool_callback` → `dict` 또는 `Map`**: 실제 도구 함수(또는 하위 agent)의 실행을 건너뜁니다. 반환된 `dict`가 도구 호출의 결과로 사용되며, 일반적으로 LLM으로 다시 전달됩니다. 도구 인수 검증, 정책 제한 적용, 또는 모킹/캐시된 도구 결과 반환에 완벽합니다.  
    * **`after_agent_callback` → `types.Content`**: agent의 실행 로직이 방금 생성한 `Content`를 *대체*합니다.  
    * **`after_model_callback` → `LlmResponse`**: LLM에서 받은 `LlmResponse`를 *대체*합니다. 출력 정화, 표준 면책 조항 추가, 또는 LLM의 응답 구조 수정에 유용합니다.  
    * **`after_tool_callback` → `dict` 또는 `Map`**: 도구가 반환한 `dict` 결과를 *대체*합니다. LLM으로 다시 전송되기 전에 도구 출력의 후처리 또는 표준화를 허용합니다.

**개념적 코드 예제 (가드레일):**

이 예제는 `before_model_callback`을 사용한 가드레일의 일반적인 패턴을 보여줍니다.

<!-- ```py
--8<-- "examples/python/snippets/callbacks/before_model_callback.py"
``` -->
??? "코드"
    === "Python"
    
        ```python
        --8<-- "examples/python/snippets/callbacks/before_model_callback.py"
        ```
    
    === "Java"
        ```java
        --8<-- "examples/java/snippets/src/main/java/callbacks/BeforeModelGuardrailExample.java:init"
        ```

`None`을 반환하는 것과 특정 객체를 반환하는 것의 이 메커니즘을 이해함으로써, agent의 실행 경로를 정확하게 제어할 수 있어 callbacks가 ADK로 정교하고 신뢰할 수 있는 agent를 구축하는 필수 도구가 됩니다.
