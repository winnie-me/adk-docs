!!! warning "고급 개념"

    `_run_async_impl`(또는 다른 언어의 동등한 메서드)을 직접 구현하여 Custom Agent를 구축하는 것은 강력한 제어를 제공하지만, 미리 정의된 `LlmAgent`나 표준 `WorkflowAgent` 유형을 사용하는 것보다 더 복잡합니다. Custom 오케스트레이션 로직에 도전하기 전에 먼저 이러한 기본 Agent 유형을 이해하는 것을 권장합니다.

# Custom agents

## 요약

이 문서는 ADK에서 최고의 유연성을 제공하는 Custom Agents에 대해 설명합니다. `BaseAgent`를 직접 상속하고 고유한 제어 흐름을 구현하여 **임의의 오케스트레이션 로직**을 정의할 수 있습니다.

주요 특징:
- **완전한 제어**: `_run_async_impl` 메서드에서 고유한 비동기 동작 정의
- **조건부 로직**: 런타임 조건에 따른 다른 하위 Agent 실행
- **복잡한 상태 관리**: 워크플로우 전체에서 정교한 상태 관리 로직
- **외부 통합**: 오케스트레이션 흐름 제어 내에서 외부 API, 데이터베이스 호출
- **동적 Agent 선택**: 상황 평가를 통한 하위 Agent 선택

사용 사례: 표준 Sequential, Parallel, Loop 구조에 맞지 않는 고유한 워크플로우 패턴 구현에 적합합니다.

---

Custom Agents는 ADK에서 최고의 유연성을 제공하며, `BaseAgent`를 직접 상속하고 고유한 제어 흐름을 구현하여 **임의의 오케스트레이션 로직**을 정의할 수 있게 합니다. 이는 `SequentialAgent`, `LoopAgent`, `ParallelAgent`의 미리 정의된 패턴을 넘어서서 매우 구체적이고 복잡한 Agent 워크플로우를 구축할 수 있게 합니다.

## 소개: 미리 정의된 워크플로우를 넘어서

### Custom Agent란 무엇인가?

Custom Agent는 본질적으로 `google.adk.agents.BaseAgent`를 상속하고 `_run_async_impl` 비동기 메서드 내에서 핵심 실행 로직을 구현하는 클래스입니다. 이 메서드가 다른 Agent들(하위 Agent들)을 호출하고, 상태를 관리하고, 이벤트를 처리하는 방식에 대해 완전한 제어권을 가집니다.

!!! Note
    Agent의 핵심 비동기 로직을 구현하는 특정 메서드 이름은 SDK 언어에 따라 약간 다를 수 있습니다(예: Java의 `runAsyncImpl`, Python의 `_run_async_impl`). 자세한 내용은 언어별 API 문서를 참조하세요.

### 왜 사용하는가?

표준 [Workflow Agents](workflow-agents/index.md)(`SequentialAgent`, `LoopAgent`, `ParallelAgent`)가 일반적인 오케스트레이션 패턴을 다루지만, 요구사항에 다음이 포함될 때 Custom Agent가 필요합니다:

* **조건부 로직:** 런타임 조건이나 이전 단계의 결과에 따라 다른 하위 Agent를 실행하거나 다른 경로를 취합니다.
* **복잡한 상태 관리:** 단순한 순차적 전달을 넘어서는 워크플로우 전체에서 상태를 유지하고 업데이트하는 정교한 로직을 구현합니다.
* **외부 통합:** 오케스트레이션 흐름 제어 내에서 외부 API, 데이터베이스 또는 사용자 정의 라이브러리에 대한 호출을 통합합니다.
* **동적 Agent 선택:** 상황이나 입력의 동적 평가를 기반으로 다음에 실행할 하위 Agent를 선택합니다.
* **고유한 워크플로우 패턴:** 표준 순차, 병렬 또는 루프 구조에 맞지 않는 오케스트레이션 로직을 구현합니다.


![intro_components.png](../assets/custom-agent-flow.png)


## Custom Logic 구현하기:

모든 Custom Agent의 핵심은 고유한 비동기 동작을 정의하는 메서드입니다. 이 메서드를 통해 하위 Agent들을 오케스트레이션하고 실행 흐름을 관리할 수 있습니다.

=== "Python"

      모든 Custom Agent의 핵심은 `_run_async_impl` 메서드입니다. 여기서 고유한 동작을 정의합니다.
      
      * **시그니처:** `async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:`
      * **비동기 생성자:** `async def` 함수여야 하고 `AsyncGenerator`를 반환해야 합니다. 이를 통해 하위 Agent들이나 자체 로직에서 생성된 이벤트를 runner에게 `yield`할 수 있습니다.
      * **`ctx` (InvocationContext):** 중요한 런타임 정보에 대한 액세스를 제공하며, 가장 중요한 것은 `ctx.session.state`로, Custom Agent가 오케스트레이션하는 단계 간에 데이터를 공유하는 주요 방법입니다.

=== "Java"

    모든 Custom Agent의 핵심은 `BaseAgent`에서 오버라이드하는 `runAsyncImpl` 메서드입니다.

    *   **시그니처:** `protected Flowable<Event> runAsyncImpl(InvocationContext ctx)`
    *   **반응형 스트림 (`Flowable`):** `io.reactivex.rxjava3.core.Flowable<Event>`를 반환해야 합니다. 이 `Flowable`은 Custom Agent의 로직에 의해 생성될 이벤트 스트림을 나타내며, 종종 하위 Agent들의 여러 `Flowable`을 결합하거나 변환하여 생성됩니다.
    *   **`ctx` (InvocationContext):** 중요한 런타임 정보에 대한 액세스를 제공하며, 가장 중요한 것은 `ctx.session().state()`로, `java.util.concurrent.ConcurrentMap<String, Object>`입니다. 이는 Custom Agent가 오케스트레이션하는 단계 간에 데이터를 공유하는 주요 방법입니다.

**핵심 비동기 메서드 내의 주요 기능:**

=== "Python"

    1. **하위 Agent 호출:** 하위 Agent들(일반적으로 `self.my_llm_agent`와 같은 인스턴스 속성으로 저장됨)을 `run_async` 메서드를 사용하여 호출하고 이벤트를 yield합니다:

          ```python
          async for event in self.some_sub_agent.run_async(ctx):
              # 선택적으로 이벤트를 검사하거나 로그
              yield event # 이벤트를 위로 전달
          ```

    2. **상태 관리:** 하위 Agent 호출 간에 데이터를 전달하거나 결정을 내리기 위해 세션 상태 딕셔너리(`ctx.session.state`)에서 읽고 씁니다:
          ```python
          # 이전 Agent에 의해 설정된 데이터 읽기
          previous_result = ctx.session.state.get("some_key")
      
          # 상태를 기반으로 결정 내리기
          if previous_result == "some_value":
              # ... 특정 하위 Agent 호출 ...
          else:
              # ... 다른 하위 Agent 호출 ...
      
          # 나중 단계를 위한 결과 저장 (종종 하위 Agent의 output_key를 통해 수행됨)
          # ctx.session.state["my_custom_result"] = "calculated_value"
          ```

    3. **제어 흐름 구현:** 표준 Python 구문(`if`/`elif`/`else`, `for`/`while` 루프, `try`/`except`)을 사용하여 하위 Agent들을 포함하는 정교하고 조건부이거나 반복적인 워크플로우를 생성합니다.

=== "Java"

    1. **하위 Agent 호출:** 하위 Agent들(일반적으로 인스턴스 속성이나 객체로 저장됨)을 비동기 실행 메서드를 사용하여 호출하고 이벤트 스트림을 반환합니다:

           일반적으로 `concatWith`, `flatMapPublisher`, `concatArray`와 같은 RxJava 연산자를 사용하여 하위 Agent들의 `Flowable`을 체인합니다.

           ```java
           // 예제: 하나의 하위 Agent 실행
           // return someSubAgent.runAsync(ctx);
      
           // 예제: 하위 Agent들을 순차적으로 실행
           Flowable<Event> firstAgentEvents = someSubAgent1.runAsync(ctx)
               .doOnNext(event -> System.out.println("Event from agent 1: " + event.id()));
      
           Flowable<Event> secondAgentEvents = Flowable.defer(() ->
               someSubAgent2.runAsync(ctx)
                   .doOnNext(event -> System.out.println("Event from agent 2: " + event.id()))
           );
      
           return firstAgentEvents.concatWith(secondAgentEvents);
           ```
           `Flowable.defer()`는 후속 단계의 실행이 이전 단계의 완료나 상태에 의존하는 경우 종종 사용됩니다.

    2. **상태 관리:** 하위 Agent 호출 간에 데이터를 전달하거나 결정을 내리기 위해 세션 상태에서 읽고 씁니다. 세션 상태는 `ctx.session().state()`를 통해 얻은 `java.util.concurrent.ConcurrentMap<String, Object>`입니다.
        
        ```java
        // 이전 Agent에 의해 설정된 데이터 읽기
        Object previousResult = ctx.session().state().get("some_key");

        // 상태를 기반으로 결정 내리기
        if ("some_value".equals(previousResult)) {
            // ... 특정 하위 Agent의 Flowable을 포함하는 로직 ...
        } else {
            // ... 다른 하위 Agent의 Flowable을 포함하는 로직 ...
        }

        // 나중 단계를 위한 결과 저장 (종종 하위 Agent의 output_key를 통해 수행됨)
        // ctx.session().state().put("my_custom_result", "calculated_value");
        ```

    3. **제어 흐름 구현:** 반응형 연산자(RxJava)와 결합된 표준 언어 구문(`if`/`else`, 루프, `try`/`catch`)을 사용하여 정교한 워크플로우를 생성합니다.

          *   **조건부:** 조건에 따라 구독할 `Flowable`을 선택하기 위해 `Flowable.defer()`를 사용하거나, 스트림 내의 이벤트를 필터링하는 경우 `filter()`를 사용합니다.
          *   **반복적:** `repeat()`, `retry()`와 같은 연산자나 조건에 따라 자체의 일부를 재귀적으로 호출하도록 `Flowable` 체인을 구조화합니다(종종 `flatMapPublisher`나 `concatMap`으로 관리됨).

## 하위 Agent와 상태 관리

일반적으로 Custom Agent는 다른 Agent들(`LlmAgent`, `LoopAgent` 등)을 오케스트레이션합니다.

* **초기화:** 일반적으로 이러한 하위 Agent들의 인스턴스를 Custom Agent의 생성자에 전달하고 인스턴스 필드/속성으로 저장합니다(예: `this.story_generator = story_generator_instance` 또는 `self.story_generator = story_generator_instance`). 이렇게 하면 Custom Agent의 핵심 비동기 실행 로직(예: `_run_async_impl` 메서드) 내에서 액세스할 수 있습니다.
* **하위 Agent 목록:** `super()` 생성자를 사용하여 `BaseAgent`를 초기화할 때 `sub agents` 목록을 전달해야 합니다. 이 목록은 이 Custom Agent의 직접적인 계층 구조의 일부인 Agent들에 대해 ADK 프레임워크에 알려줍니다. 이는 라이프사이클 관리, 인트로스펙션, 잠재적으로 미래의 라우팅 기능과 같은 프레임워크 기능에 중요합니다. 핵심 실행 로직(`_run_async_impl`)이 `self.xxx_agent`를 통해 Agent들을 직접 호출하더라도 마찬가지입니다. Custom 로직이 최상위 레벨에서 직접 호출하는 Agent들을 포함하세요.
* **상태:** 언급했듯이 `ctx.session.state`는 하위 Agent들(특히 `output key`를 사용하는 `LlmAgent`들)이 오케스트레이터에게 결과를 다시 전달하고 오케스트레이터가 필요한 입력을 아래로 전달하는 표준 방법입니다.

## 디자인 패턴 예제: `StoryFlowAgent`

조건부 로직을 가진 다단계 콘텐츠 생성 워크플로우 예제 패턴으로 Custom Agent의 힘을 설명해보겠습니다.

**목표:** 스토리를 생성하고, 비판과 수정을 통해 반복적으로 정제하며, 최종 검사를 수행하고, 중요한 것은 *최종 톤 검사가 실패하면 스토리를 재생성*하는 시스템을 만듭니다.

**왜 Custom인가?** 여기서 Custom Agent가 필요한 핵심 요구사항은 **톤 검사를 기반으로 한 조건부 재생성**입니다. 표준 Workflow Agent들은 하위 Agent 작업의 결과를 기반으로 한 내장 조건부 분기가 없습니다. 오케스트레이터 내에서 Custom 로직(`if tone == "negative": ...`)이 필요합니다.

---

### Part 1: 간소화된 Custom Agent 초기화 { #part-1-simplified-custom-agent-initialization }

=== "Python"

    `BaseAgent`를 상속하는 `StoryFlowAgent`를 정의합니다. `__init__`에서 필요한 하위 Agent들(전달받은)을 인스턴스 속성으로 저장하고, 이 Custom Agent가 직접 오케스트레이션할 최상위 Agent들에 대해 `BaseAgent` 프레임워크에 알립니다.
    
    ```python
    --8<-- "examples/python/snippets/agents/custom-agent/storyflow_agent.py:init"
    ```

=== "Java"

    `BaseAgent`를 확장하여 `StoryFlowAgentExample`을 정의합니다. **생성자**에서 필요한 하위 Agent 인스턴들(매개변수로 전달됨)을 인스턴스 필드로 저장합니다. 이 Custom Agent가 직접 오케스트레이션할 이러한 최상위 하위 Agent들도 목록으로 `BaseAgent`의 `super` 생성자에 전달됩니다.

    ```java
    --8<-- "examples/java/snippets/src/main/java/agents/StoryFlowAgentExample.java:init"
    ```
---

### Part 2: Custom 실행 로직 정의하기 { #part-2-defining-the-custom-execution-logic }

=== "Python"

    이 메서드는 표준 Python async/await와 제어 흐름을 사용하여 하위 Agent들을 오케스트레이션합니다.
    
    ```python
    --8<-- "examples/python/snippets/agents/custom-agent/storyflow_agent.py:executionlogic"
    ```
    **로직 설명:**

    1. 초기 `story_generator`가 실행됩니다. 출력은 `ctx.session.state["current_story"]`에 있을 것으로 예상됩니다.
    2. `loop_agent`가 실행되며, 내부적으로 `critic`과 `reviser`를 `max_iterations` 횟수만큼 순차적으로 호출합니다. 이들은 상태에서 `current_story`와 `criticism`을 읽고 씁니다.
    3. `sequential_agent`가 실행되어 `grammar_check`를 호출한 다음 `tone_check`를 호출하며, `current_story`를 읽고 `grammar_suggestions`와 `tone_check_result`를 상태에 씁니다.
    4. **Custom 부분:** `if` 문이 상태에서 `tone_check_result`를 확인합니다. "negative"이면 `story_generator`가 *다시* 호출되어 상태의 `current_story`를 덮어씁니다. 그렇지 않으면 흐름이 끝납니다.


=== "Java"
    
    `runAsyncImpl` 메서드는 비동기 제어 흐름을 위해 RxJava의 Flowable 스트림과 연산자를 사용하여 하위 Agent들을 오케스트레이션합니다.

    ```java
    --8<-- "examples/java/snippets/src/main/java/agents/StoryFlowAgentExample.java:executionlogic"
    ```
    **로직 설명:**

    1. 초기 `storyGenerator.runAsync(invocationContext)` Flowable이 실행됩니다. 출력은 `invocationContext.session().state().get("current_story")`에 있을 것으로 예상됩니다.
    2. `loopAgent`의 Flowable이 다음에 실행됩니다(`Flowable.concatArray`와 `Flowable.defer` 때문). LoopAgent는 내부적으로 최대 `maxIterations`까지 `critic`과 `reviser` 하위 Agent들을 순차적으로 호출합니다. 이들은 상태에서 `current_story`와 `criticism`을 읽고 씁니다.
    3. 그런 다음 `sequentialAgent`의 Flowable이 실행됩니다. `grammar_check`를 호출한 다음 `tone_check`를 호출하며, `current_story`를 읽고 `grammar_suggestions`와 `tone_check_result`를 상태에 씁니다.
    4. **Custom 부분:** sequentialAgent가 완료된 후, `Flowable.defer` 내의 로직이 `invocationContext.session().state()`에서 "tone_check_result"를 확인합니다. "negative"이면 `storyGenerator` Flowable이 *조건부로 연결*되어 다시 실행되어 "current_story"를 덮어씁니다. 그렇지 않으면 빈 Flowable이 사용되고 전체 워크플로우가 완료로 진행됩니다.

---

### Part 3: LLM 하위 Agent 정의하기 { #part-3-defining-the-llm-sub-agents }

이들은 특정 작업을 담당하는 표준 `LlmAgent` 정의입니다. `output key` 매개변수는 결과를 다른 Agent들이나 Custom 오케스트레이터가 액세스할 수 있는 `session.state`에 배치하는 데 중요합니다.

!!! tip "지시사항에서 직접 상태 주입"
    `story_generator`의 지시사항을 주목하세요. `{var}` 구문은 플레이스홀더입니다. 지시사항이 LLM에 전송되기 전에 ADK 프레임워크가 자동으로 (예: `{topic}`)를 `session.state['topic']`의 값으로 교체합니다. 이는 지시사항에서 템플릿을 사용하여 Agent에게 컨텍스트를 제공하는 권장 방법입니다. 자세한 내용은 [State 문서](../sessions/state.md#accessing-session-state-in-agent-instructions)를 참조하세요.

=== "Python"

    ```python
    GEMINI_2_FLASH = "gemini-2.0-flash" # Define model constant
    --8<-- "examples/python/snippets/agents/custom-agent/storyflow_agent.py:llmagents"
    ```
=== "Java"

    ```java
    --8<-- "examples/java/snippets/src/main/java/agents/StoryFlowAgentExample.java:llmagents"
    ```

---

### Part 4: Custom Agent 인스턴스화 및 실행 { #part-4-instantiating-and-running-the-custom-agent }

마지막으로 `StoryFlowAgent`를 인스턴스화하고 평소처럼 `Runner`를 사용합니다.

=== "Python"

    ```python
    --8<-- "examples/python/snippets/agents/custom-agent/storyflow_agent.py:story_flow_agent"
    ```

=== "Java"

    ```java
    --8<-- "examples/java/snippets/src/main/java/agents/StoryFlowAgentExample.java:story_flow_agent"
    ```

*(참고: import와 실행 로직을 포함한 전체 실행 가능한 코드는 아래 링크에서 찾을 수 있습니다.)*

---

## 전체 코드 예제

???+ "Storyflow Agent"

    === "Python"
    
        ```python
        # StoryFlowAgent 예제의 전체 실행 가능한 코드
        --8<-- "examples/python/snippets/agents/custom-agent/storyflow_agent.py"
        ```
    
    === "Java"
    
        ```java
        # StoryFlowAgent 예제의 전체 실행 가능한 코드
        --8<-- "examples/java/snippets/src/main/java/agents/StoryFlowAgentExample.java:full_code"
        ```
