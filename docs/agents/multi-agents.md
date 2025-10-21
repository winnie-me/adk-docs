# Multi-Agent Systems in ADK

## 요약

이 문서는 ADK에서 Multi-Agent System(MAS) 구축에 대해 설명합니다. Agent 애플리케이션이 복잡해질수록 단일 모놀리식 Agent로 구조화하는 것은 개발, 유지보수, 추론이 어려워집니다. ADK는 여러 개의 고유한 `BaseAgent` 인스턴스를 **Multi-Agent System(MAS)**로 구성하여 정교한 애플리케이션을 구축할 수 있도록 지원합니다.

주요 구성 요소:
- **Agent 계층구조**: 부모-자식 관계를 통한 Agent 구조화
- **Workflow Agents**: SequentialAgent, ParallelAgent, LoopAgent를 통한 실행 흐름 관리
- **상호작용 메커니즘**: 공유 세션 상태, LLM 기반 위임, 명시적 호출

일반적인 패턴: Coordinator/Dispatcher, Sequential Pipeline, Parallel Fan-Out/Gather, 계층적 작업 분해, Review/Critique, 반복적 정제, Human-in-the-Loop 등

---

Agent 애플리케이션이 복잡해질수록 단일 모놀리식 Agent로 구조화하는 것은 개발, 유지보수, 추론이 어려워집니다. Agent Development Kit (ADK)는 여러 개의 고유한 `BaseAgent` 인스턴스를 **Multi-Agent System (MAS)**로 구성하여 정교한 애플리케이션을 구축할 수 있도록 지원합니다.

ADK에서 Multi-Agent System은 서로 다른 Agent들이 종종 계층구조를 형성하며 협력하거나 조정하여 더 큰 목표를 달성하는 애플리케이션입니다. 애플리케이션을 이렇게 구조화하면 향상된 모듈성, 전문화, 재사용성, 유지보수성, 그리고 전용 Workflow Agent를 사용한 구조화된 제어 흐름 정의 기능을 포함한 상당한 이점을 제공합니다.

이러한 시스템을 구축하기 위해 `BaseAgent`에서 파생된 다양한 유형의 Agent들을 구성할 수 있습니다:

* **LLM Agents:** Large Language Model로 구동되는 Agent들. ([LLM Agents](llm-agents.md) 참조)
* **Workflow Agents:** 하위 Agent들의 실행 흐름을 관리하도록 설계된 특수화된 Agent들(`SequentialAgent`, `ParallelAgent`, `LoopAgent`). ([Workflow Agents](workflow-agents/index.md) 참조)
* **Custom agents:** 특수화된 비-LLM 로직을 가진 `BaseAgent`를 상속하는 사용자 정의 Agent들. ([Custom Agents](custom-agents.md) 참조)

다음 섹션들은 이러한 Multi-Agent System을 효과적으로 구성하고 관리할 수 있게 하는 Agent 계층구조, Workflow Agent, 상호작용 메커니즘과 같은 핵심 ADK 원시 요소들을 자세히 설명합니다.

## 1. Agent 구성을 위한 ADK 원시 요소 { #adk-primitives-for-agent-composition }

ADK는 Multi-Agent System 내에서 상호작용을 구조화하고 관리할 수 있게 하는 핵심 빌딩 블록인 원시 요소들을 제공합니다.

!!! Note
    원시 요소들의 특정 매개변수나 메서드 이름은 SDK 언어에 따라 약간 다를 수 있습니다(예: Python의 `sub_agents`, Java의 `subAgents`). 자세한 내용은 언어별 API 문서를 참조하세요.

### 1.1. Agent 계층구조 (부모 Agent, 하위 Agent) { #agent-hierarchy-parent-agent-sub-agents }

Multi-Agent System을 구조화하는 기반은 `BaseAgent`에 정의된 부모-자식 관계입니다.

* **계층구조 설정:** 부모 Agent를 초기화할 때 Agent 인스턴스 목록을 `sub_agents` 인수에 전달하여 트리 구조를 생성합니다. ADK는 초기화 중에 각 자식 Agent의 `parent_agent` 속성을 자동으로 설정합니다.
* **단일 부모 규칙:** Agent 인스턴스는 한 번만 하위 Agent로 추가될 수 있습니다. 두 번째 부모를 할당하려고 하면 `ValueError`가 발생합니다.
* **중요성:** 이 계층구조는 [Workflow Agents](#12-workflow-agents-as-orchestrators)의 범위를 정의하고 LLM 기반 위임의 잠재적 대상에 영향을 미칩니다. `agent.parent_agent`를 사용하여 계층구조를 탐색하거나 `agent.find_agent(name)`을 사용하여 하위 항목을 찾을 수 있습니다.

=== "Python"

    ```python
    # Conceptual Example: Defining Hierarchy
    from google.adk.agents import LlmAgent, BaseAgent
    
    # Define individual agents
    greeter = LlmAgent(name="Greeter", model="gemini-2.0-flash")
    task_doer = BaseAgent(name="TaskExecutor") # Custom non-LLM agent
    
    # Create parent agent and assign children via sub_agents
    coordinator = LlmAgent(
        name="Coordinator",
        model="gemini-2.0-flash",
        description="I coordinate greetings and tasks.",
        sub_agents=[ # Assign sub_agents here
            greeter,
            task_doer
        ]
    )
    
    # Framework automatically sets:
    # assert greeter.parent_agent == coordinator
    # assert task_doer.parent_agent == coordinator
    ```

=== "Java"

    ```java
    // Conceptual Example: Defining Hierarchy
    import com.google.adk.agents.SequentialAgent;
    import com.google.adk.agents.LlmAgent;
    
    // Define individual agents
    LlmAgent greeter = LlmAgent.builder().name("Greeter").model("gemini-2.0-flash").build();
    SequentialAgent taskDoer = SequentialAgent.builder().name("TaskExecutor").subAgents(...).build(); // Sequential Agent
    
    // Create parent agent and assign sub_agents
    LlmAgent coordinator = LlmAgent.builder()
        .name("Coordinator")
        .model("gemini-2.0-flash")
        .description("I coordinate greetings and tasks")
        .subAgents(greeter, taskDoer) // Assign sub_agents here
        .build();
    
    // Framework automatically sets:
    // assert greeter.parentAgent().equals(coordinator);
    // assert taskDoer.parentAgent().equals(coordinator);
    ```

### 1.2. 오케스트레이터로서의 Workflow Agents { #workflow-agents-as-orchestrators }

ADK는 작업을 직접 수행하지 않고 `sub_agents`의 실행 흐름을 오케스트레이션하는 `BaseAgent`에서 파생된 특수화된 Agent들을 포함합니다.

* **[`SequentialAgent`](workflow-agents/sequential-agents.md):** 나열된 순서대로 `sub_agents`를 하나씩 실행합니다.
    * **컨텍스트:** 동일한 [`InvocationContext`](../runtime/index.md)를 순차적으로 전달하여 Agent들이 공유 상태를 통해 결과를 쉽게 전달할 수 있게 합니다.

=== "Python"

    ```python
    # Conceptual Example: Sequential Pipeline
    from google.adk.agents import SequentialAgent, LlmAgent

    step1 = LlmAgent(name="Step1_Fetch", output_key="data") # Saves output to state['data']
    step2 = LlmAgent(name="Step2_Process", instruction="Process data from {data}.")

    pipeline = SequentialAgent(name="MyPipeline", sub_agents=[step1, step2])
    # When pipeline runs, Step2 can access the state['data'] set by Step1.
    ```

=== "Java"

    ```java
    // Conceptual Example: Sequential Pipeline
    import com.google.adk.agents.SequentialAgent;
    import com.google.adk.agents.LlmAgent;

    LlmAgent step1 = LlmAgent.builder().name("Step1_Fetch").outputKey("data").build(); // Saves output to state.get("data")
    LlmAgent step2 = LlmAgent.builder().name("Step2_Process").instruction("Process data from {data}.").build();

    SequentialAgent pipeline = SequentialAgent.builder().name("MyPipeline").subAgents(step1, step2).build();
    // When pipeline runs, Step2 can access the state.get("data") set by Step1.
    ```

* **[`ParallelAgent`](workflow-agents/parallel-agents.md):** `sub_agents`를 병렬로 실행합니다. 하위 Agent들의 이벤트가 교차될 수 있습니다.
    * **컨텍스트:** 각 자식 Agent에 대해 `InvocationContext.branch`를 수정합니다(예: `ParentBranch.ChildName`). 이는 일부 메모리 구현에서 기록을 격리하는 데 유용할 수 있는 고유한 컨텍스트 경로를 제공합니다.
    * **상태:** 다른 브랜치에도 불구하고 모든 병렬 자식들은 동일한 공유 `session.state`에 액세스하여 초기 상태를 읽고 결과를 쓸 수 있습니다(경쟁 조건을 피하기 위해 고유한 키 사용).

=== "Python"

    ```python
    # Conceptual Example: Parallel Execution
    from google.adk.agents import ParallelAgent, LlmAgent

    fetch_weather = LlmAgent(name="WeatherFetcher", output_key="weather")
    fetch_news = LlmAgent(name="NewsFetcher", output_key="news")

    gatherer = ParallelAgent(name="InfoGatherer", sub_agents=[fetch_weather, fetch_news])
    # When gatherer runs, WeatherFetcher and NewsFetcher run concurrently.
    # A subsequent agent could read state['weather'] and state['news'].
    ```
  
=== "Java"

    ```java
    // Conceptual Example: Parallel Execution
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.agents.ParallelAgent;
   
    LlmAgent fetchWeather = LlmAgent.builder()
        .name("WeatherFetcher")
        .outputKey("weather")
        .build();
    
    LlmAgent fetchNews = LlmAgent.builder()
        .name("NewsFetcher")
        .instruction("news")
        .build();
    
    ParallelAgent gatherer = ParallelAgent.builder()
        .name("InfoGatherer")
        .subAgents(fetchWeather, fetchNews)
        .build();
    
    // When gatherer runs, WeatherFetcher and NewsFetcher run concurrently.
    // A subsequent agent could read state['weather'] and state['news'].
    ```

  * **[`LoopAgent`](workflow-agents/loop-agents.md):** 루프에서 `sub_agents`를 순차적으로 실행합니다.
      * **종료:** 선택적 `max_iterations`에 도달하거나, 하위 Agent가 Event Actions에서 `escalate=True`를 가진 [`Event`](../events/index.md)를 반환하면 루프가 중지됩니다.
      * **컨텍스트 및 상태:** 각 반복에서 동일한 `InvocationContext`를 전달하여 상태 변경(예: 카운터, 플래그)이 루프 간에 지속되도록 합니다.

=== "Python"

      ```python
      # Conceptual Example: Loop with Condition
      from google.adk.agents import LoopAgent, LlmAgent, BaseAgent
      from google.adk.events import Event, EventActions
      from google.adk.agents.invocation_context import InvocationContext
      from typing import AsyncGenerator

      class CheckCondition(BaseAgent): # Custom agent to check state
          async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
              status = ctx.session.state.get("status", "pending")
              is_done = (status == "completed")
              yield Event(author=self.name, actions=EventActions(escalate=is_done)) # Escalate if done

      process_step = LlmAgent(name="ProcessingStep") # Agent that might update state['status']

      poller = LoopAgent(
          name="StatusPoller",
          max_iterations=10,
          sub_agents=[process_step, CheckCondition(name="Checker")]
      )
      # When poller runs, it executes process_step then Checker repeatedly
      # until Checker escalates (state['status'] == 'completed') or 10 iterations pass.
      ```
    
=== "Java"

    ```java
    // Conceptual Example: Loop with Condition
    // Custom agent to check state and potentially escalate
    public static class CheckConditionAgent extends BaseAgent {
      public CheckConditionAgent(String name, String description) {
        super(name, description, List.of(), null, null);
      }
  
      @Override
      protected Flowable<Event> runAsyncImpl(InvocationContext ctx) {
        String status = (String) ctx.session().state().getOrDefault("status", "pending");
        boolean isDone = "completed".equalsIgnoreCase(status);

        // Emit an event that signals to escalate (exit the loop) if the condition is met.
        // If not done, the escalate flag will be false or absent, and the loop continues.
        Event checkEvent = Event.builder()
                .author(name())
                .id(Event.generateEventId()) // Important to give events unique IDs
                .actions(EventActions.builder().escalate(isDone).build()) // Escalate if done
                .build();
        return Flowable.just(checkEvent);
      }
    }
  
    // Agent that might update state.put("status")
    LlmAgent processingStepAgent = LlmAgent.builder().name("ProcessingStep").build();
    // Custom agent instance for checking the condition
    CheckConditionAgent conditionCheckerAgent = new CheckConditionAgent(
        "ConditionChecker",
        "Checks if the status is 'completed'."
    );
    LoopAgent poller = LoopAgent.builder().name("StatusPoller").maxIterations(10).subAgents(processingStepAgent, conditionCheckerAgent).build();
    // When poller runs, it executes processingStepAgent then conditionCheckerAgent repeatedly
    // until Checker escalates (state.get("status") == "completed") or 10 iterations pass.
    ```

### 1.3. 상호작용 및 통신 메커니즘 { #interaction-communication-mechanisms }

시스템 내의 Agent들은 종종 데이터를 교환하거나 서로의 작업을 트리거해야 합니다. ADK는 다음을 통해 이를 촉진합니다:

#### a) 공유 세션 상태 (`session.state`)

동일한 호출 내에서 작동하는 Agent들(따라서 `InvocationContext`를 통해 동일한 [`Session`](../sessions/session.md) 객체를 공유)이 수동적으로 통신하는 가장 기본적인 방법입니다.

* **메커니즘:** 하나의 Agent(또는 그 도구/콜백)가 값을 쓰고(`context.state['data_key'] = processed_data`), 후속 Agent가 이를 읽습니다(`data = context.state.get('data_key')`). 상태 변경은 [`CallbackContext`](../callbacks/index.md)를 통해 추적됩니다.
* **편의성:** [`LlmAgent`](llm-agents.md)의 `output_key` 속성은 Agent의 최종 응답 텍스트(또는 구조화된 출력)를 지정된 상태 키에 자동으로 저장합니다.
* **성격:** 비동기적, 수동적 통신. `SequentialAgent`에 의해 오케스트레이션된 파이프라인이나 `LoopAgent` 반복 간에 데이터를 전달하는 데 이상적입니다.
* **참조:** [상태 관리](../sessions/state.md)

!!! note "Invocation Context and `temp:` State"
    When a parent agent invokes a sub-agent, it passes the same `InvocationContext`. This means they share the same temporary (`temp:`) state, which is ideal for passing data that is only relevant for the current turn.

=== "Python"

    ```python
    # Conceptual Example: Using output_key and reading state
    from google.adk.agents import LlmAgent, SequentialAgent
    
    agent_A = LlmAgent(name="AgentA", instruction="Find the capital of France.", output_key="capital_city")
    agent_B = LlmAgent(name="AgentB", instruction="Tell me about the city stored in {capital_city}.")
    
    pipeline = SequentialAgent(name="CityInfo", sub_agents=[agent_A, agent_B])
    # AgentA runs, saves "Paris" to state['capital_city'].
    # AgentB runs, its instruction processor reads state['capital_city'] to get "Paris".
    ```

=== "Java"

    ```java
    // Conceptual Example: Using outputKey and reading state
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.agents.SequentialAgent;
    
    LlmAgent agentA = LlmAgent.builder()
        .name("AgentA")
        .instruction("Find the capital of France.")
        .outputKey("capital_city")
        .build();
    
    LlmAgent agentB = LlmAgent.builder()
        .name("AgentB")
        .instruction("Tell me about the city stored in {capital_city}.")
        .outputKey("capital_city")
        .build();
    
    SequentialAgent pipeline = SequentialAgent.builder().name("CityInfo").subAgents(agentA, agentB).build();
    // AgentA runs, saves "Paris" to state('capital_city').
    // AgentB runs, its instruction processor reads state.get("capital_city") to get "Paris".
    ```

#### b) LLM 기반 위임 (Agent 전송)

[`LlmAgent`](llm-agents.md)의 이해를 활용하여 계층구조 내의 다른 적절한 Agent들에게 작업을 동적으로 라우팅합니다.

* **메커니즘:** Agent의 LLM이 특정 함수 호출을 생성합니다: `transfer_to_agent(agent_name='target_agent_name')`.
* **처리:** 하위 Agent가 존재하거나 전송이 금지되지 않을 때 기본적으로 사용되는 `AutoFlow`가 이 호출을 가로챕니다. `root_agent.find_agent()`를 사용하여 대상 Agent를 식별하고 실행 포커스를 전환하기 위해 `InvocationContext`를 업데이트합니다.
* **요구사항:** 호출하는 `LlmAgent`는 언제 전송할지에 대한 명확한 `instructions`가 필요하고, 잠재적 대상 Agent들은 LLM이 정보에 입각한 결정을 내릴 수 있도록 고유한 `description`이 필요합니다. 전송 범위(부모, 하위 Agent, 형제)는 `LlmAgent`에서 구성할 수 있습니다.
* **성격:** LLM 해석을 기반으로 한 동적이고 유연한 라우팅.

=== "Python"

    ```python
    # Conceptual Setup: LLM Transfer
    from google.adk.agents import LlmAgent
    
    booking_agent = LlmAgent(name="Booker", description="Handles flight and hotel bookings.")
    info_agent = LlmAgent(name="Info", description="Provides general information and answers questions.")
    
    coordinator = LlmAgent(
        name="Coordinator",
        model="gemini-2.0-flash",
        instruction="You are an assistant. Delegate booking tasks to Booker and info requests to Info.",
        description="Main coordinator.",
        # AutoFlow is typically used implicitly here
        sub_agents=[booking_agent, info_agent]
    )
    # If coordinator receives "Book a flight", its LLM should generate:
    # FunctionCall(name='transfer_to_agent', args={'agent_name': 'Booker'})
    # ADK framework then routes execution to booking_agent.
    ```

=== "Java"

    ```java
    // Conceptual Setup: LLM Transfer
    import com.google.adk.agents.LlmAgent;
    
    LlmAgent bookingAgent = LlmAgent.builder()
        .name("Booker")
        .description("Handles flight and hotel bookings.")
        .build();
    
    LlmAgent infoAgent = LlmAgent.builder()
        .name("Info")
        .description("Provides general information and answers questions.")
        .build();
    
    // Define the coordinator agent
    LlmAgent coordinator = LlmAgent.builder()
        .name("Coordinator")
        .model("gemini-2.0-flash") // Or your desired model
        .instruction("You are an assistant. Delegate booking tasks to Booker and info requests to Info.")
        .description("Main coordinator.")
        // AutoFlow will be used by default (implicitly) because subAgents are present
        // and transfer is not disallowed.
        .subAgents(bookingAgent, infoAgent)
        .build();

    // If coordinator receives "Book a flight", its LLM should generate:
    // FunctionCall.builder.name("transferToAgent").args(ImmutableMap.of("agent_name", "Booker")).build()
    // ADK framework then routes execution to bookingAgent.
    ```

#### c) 명시적 호출 (`AgentTool`)

[`LlmAgent`](llm-agents.md)가 다른 `BaseAgent` 인스턴스를 호출 가능한 함수나 [Tool](../tools/index.md)로 취급할 수 있게 합니다.

* **메커니즘:** 대상 Agent 인스턴스를 `AgentTool`로 래핑하고 부모 `LlmAgent`의 `tools` 목록에 포함합니다. `AgentTool`은 LLM을 위한 해당 함수 선언을 생성합니다.
* **처리:** 부모 LLM이 `AgentTool`을 대상으로 하는 함수 호출을 생성하면 프레임워크가 `AgentTool.run_async`를 실행합니다. 이 메서드는 대상 Agent를 실행하고, 최종 응답을 캡처하고, 모든 상태/아티팩트 변경을 부모의 컨텍스트로 다시 전달하고, 응답을 도구의 결과로 반환합니다.
* **성격:** 부모의 흐름 내에서 동기적이고 명시적이며 제어된 호출(다른 도구와 마찬가지).
* **(참고:** `AgentTool`은 명시적으로 가져와서 사용해야 합니다).

=== "Python"

    ```python
    # Conceptual Setup: Agent as a Tool
    from google.adk.agents import LlmAgent, BaseAgent
    from google.adk.tools import agent_tool
    from pydantic import BaseModel
    
    # Define a target agent (could be LlmAgent or custom BaseAgent)
    class ImageGeneratorAgent(BaseAgent): # Example custom agent
        name: str = "ImageGen"
        description: str = "Generates an image based on a prompt."
        # ... internal logic ...
        async def _run_async_impl(self, ctx): # Simplified run logic
            prompt = ctx.session.state.get("image_prompt", "default prompt")
            # ... generate image bytes ...
            image_bytes = b"..."
            yield Event(author=self.name, content=types.Content(parts=[types.Part.from_bytes(image_bytes, "image/png")]))
    
    image_agent = ImageGeneratorAgent()
    image_tool = agent_tool.AgentTool(agent=image_agent) # Wrap the agent
    
    # Parent agent uses the AgentTool
    artist_agent = LlmAgent(
        name="Artist",
        model="gemini-2.0-flash",
        instruction="Create a prompt and use the ImageGen tool to generate the image.",
        tools=[image_tool] # Include the AgentTool
    )
    # Artist LLM generates a prompt, then calls:
    # FunctionCall(name='ImageGen', args={'image_prompt': 'a cat wearing a hat'})
    # Framework calls image_tool.run_async(...), which runs ImageGeneratorAgent.
    # The resulting image Part is returned to the Artist agent as the tool result.
    ```

=== "Java"

    ```java
    // Conceptual Setup: Agent as a Tool
    import com.google.adk.agents.BaseAgent;
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.tools.AgentTool;

    // Example custom agent (could be LlmAgent or custom BaseAgent)
    public class ImageGeneratorAgent extends BaseAgent  {
    
      public ImageGeneratorAgent(String name, String description) {
        super(name, description, List.of(), null, null);
      }
    
      // ... internal logic ...
      @Override
      protected Flowable<Event> runAsyncImpl(InvocationContext invocationContext) { // Simplified run logic
        invocationContext.session().state().get("image_prompt");
        // Generate image bytes
        // ...
    
        Event responseEvent = Event.builder()
            .author(this.name())
            .content(Content.fromParts(Part.fromText("\b...")))
            .build();
    
        return Flowable.just(responseEvent);
      }
    
      @Override
      protected Flowable<Event> runLiveImpl(InvocationContext invocationContext) {
        return null;
      }
    }

    // Wrap the agent using AgentTool
    ImageGeneratorAgent imageAgent = new ImageGeneratorAgent("image_agent", "generates images");
    AgentTool imageTool = AgentTool.create(imageAgent);
    
    // Parent agent uses the AgentTool
    LlmAgent artistAgent = LlmAgent.builder()
            .name("Artist")
            .model("gemini-2.0-flash")
            .instruction(
                    "You are an artist. Create a detailed prompt for an image and then " +
                            "use the 'ImageGen' tool to generate the image. " +
                            "The 'ImageGen' tool expects a single string argument named 'request' " +
                            "containing the image prompt. The tool will return a JSON string in its " +
                            "'result' field, containing 'image_base64', 'mime_type', and 'status'."
            )
            .description("An agent that can create images using a generation tool.")
            .tools(imageTool) // Include the AgentTool
            .build();
    
    // Artist LLM generates a prompt, then calls:
    // FunctionCall(name='ImageGen', args={'imagePrompt': 'a cat wearing a hat'})
    // Framework calls imageTool.runAsync(...), which runs ImageGeneratorAgent.
    // The resulting image Part is returned to the Artist agent as the tool result.
    ```

이러한 원시 요소들은 밀접하게 결합된 순차 워크플로우부터 동적이고 LLM 기반 위임 네트워크까지 다양한 Multi-Agent 상호작용을 설계할 수 있는 유연성을 제공합니다.

## 2. ADK 원시 요소를 사용한 일반적인 Multi-Agent 패턴 { #common-multi-agent-patterns-using-adk-primitives }

ADK의 구성 원시 요소들을 결합하여 Multi-Agent 협력을 위한 다양한 확립된 패턴을 구현할 수 있습니다.

### Coordinator/Dispatcher 패턴

* **구조:** 중앙 [`LlmAgent`](llm-agents.md)(Coordinator)가 여러 특수화된 `sub_agents`를 관리합니다.
* **목표:** 들어오는 요청을 적절한 전문 Agent에게 라우팅합니다.
* **사용된 ADK 원시 요소:**
    * **계층구조:** Coordinator가 `sub_agents`에 전문가들을 나열합니다.
    * **상호작용:** 주로 **LLM 기반 위임**을 사용합니다(하위 Agent들에 대한 명확한 `description`과 Coordinator에 대한 적절한 `instruction` 필요) 또는 **명시적 호출(`AgentTool`)**을 사용합니다(Coordinator가 `tools`에 `AgentTool`로 래핑된 전문가들을 포함).

=== "Python"

    ```python
    # Conceptual Code: Coordinator using LLM Transfer
    from google.adk.agents import LlmAgent
    
    billing_agent = LlmAgent(name="Billing", description="Handles billing inquiries.")
    support_agent = LlmAgent(name="Support", description="Handles technical support requests.")
    
    coordinator = LlmAgent(
        name="HelpDeskCoordinator",
        model="gemini-2.0-flash",
        instruction="Route user requests: Use Billing agent for payment issues, Support agent for technical problems.",
        description="Main help desk router.",
        # allow_transfer=True is often implicit with sub_agents in AutoFlow
        sub_agents=[billing_agent, support_agent]
    )
    # User asks "My payment failed" -> Coordinator's LLM should call transfer_to_agent(agent_name='Billing')
    # User asks "I can't log in" -> Coordinator's LLM should call transfer_to_agent(agent_name='Support')
    ```

=== "Java"

    ```java
    // Conceptual Code: Coordinator using LLM Transfer
    import com.google.adk.agents.LlmAgent;

    LlmAgent billingAgent = LlmAgent.builder()
        .name("Billing")
        .description("Handles billing inquiries and payment issues.")
        .build();

    LlmAgent supportAgent = LlmAgent.builder()
        .name("Support")
        .description("Handles technical support requests and login problems.")
        .build();

    LlmAgent coordinator = LlmAgent.builder()
        .name("HelpDeskCoordinator")
        .model("gemini-2.0-flash")
        .instruction("Route user requests: Use Billing agent for payment issues, Support agent for technical problems.")
        .description("Main help desk router.")
        .subAgents(billingAgent, supportAgent)
        // Agent transfer is implicit with sub agents in the Autoflow, unless specified
        // using .disallowTransferToParent or disallowTransferToPeers
        .build();

    // User asks "My payment failed" -> Coordinator's LLM should call
    // transferToAgent(agentName='Billing')
    // User asks "I can't log in" -> Coordinator's LLM should call
    // transferToAgent(agentName='Support')
    ```

### Sequential Pipeline 패턴

* **구조:** 고정된 순서로 실행되는 `sub_agents`를 포함하는 [`SequentialAgent`](workflow-agents/sequential-agents.md)입니다.
* **목표:** 한 단계의 출력이 다음 단계로 공급되는 다단계 프로세스를 구현합니다.
* **사용된 ADK 원시 요소:**
    * **워크플로우:** `SequentialAgent`가 순서를 정의합니다.
    * **통신:** 주로 **공유 세션 상태**를 사용합니다. 이전 Agent들이 결과를 쓰고(종종 `output_key`를 통해), 후속 Agent들이 `context.state`에서 해당 결과를 읽습니다.

=== "Python"

    ```python
    # Conceptual Code: Sequential Data Pipeline
    from google.adk.agents import SequentialAgent, LlmAgent
    
    validator = LlmAgent(name="ValidateInput", instruction="Validate the input.", output_key="validation_status")
    processor = LlmAgent(name="ProcessData", instruction="Process data if {validation_status} is 'valid'.", output_key="result")
    reporter = LlmAgent(name="ReportResult", instruction="Report the result from {result}.")
    
    data_pipeline = SequentialAgent(
        name="DataPipeline",
        sub_agents=[validator, processor, reporter]
    )
    # validator runs -> saves to state['validation_status']
    # processor runs -> reads state['validation_status'], saves to state['result']
    # reporter runs -> reads state['result']
    ```

=== "Java"

    ```java
    // Conceptual Code: Sequential Data Pipeline
    import com.google.adk.agents.SequentialAgent;
    
    LlmAgent validator = LlmAgent.builder()
        .name("ValidateInput")
        .instruction("Validate the input")
        .outputKey("validation_status") // Saves its main text output to session.state["validation_status"]
        .build();
    
    LlmAgent processor = LlmAgent.builder()
        .name("ProcessData")
        .instruction("Process data if {validation_status} is 'valid'")
        .outputKey("result") // Saves its main text output to session.state["result"]
        .build();
    
    LlmAgent reporter = LlmAgent.builder()
        .name("ReportResult")
        .instruction("Report the result from {result}")
        .build();
    
    SequentialAgent dataPipeline = SequentialAgent.builder()
        .name("DataPipeline")
        .subAgents(validator, processor, reporter)
        .build();
    
    // validator runs -> saves to state['validation_status']
    // processor runs -> reads state['validation_status'], saves to state['result']
    // reporter runs -> reads state['result']
    ```

### Parallel Fan-Out/Gather 패턴

* **구조:** 여러 `sub_agents`를 동시에 실행하는 [`ParallelAgent`](workflow-agents/parallel-agents.md)로, 종종 결과를 집계하는 후속 Agent(SequentialAgent 내)가 뒤따릅니다.
* **목표:** 지연 시간을 줄이기 위해 독립적인 작업을 동시에 실행한 다음 출력을 결합합니다.
* **사용된 ADK 원시 요소:**
    * **워크플로우:** 동시 실행을 위한 `ParallelAgent`(Fan-Out). 종종 후속 집계 단계(Gather)를 처리하기 위해 `SequentialAgent` 내에 중첩됩니다.
    * **통신:** 하위 Agent들이 **공유 세션 상태**의 고유한 키에 결과를 씁니다. 후속 "Gather" Agent가 여러 상태 키를 읽습니다.

=== "Python"

    ```python
    # Conceptual Code: Parallel Information Gathering
    from google.adk.agents import SequentialAgent, ParallelAgent, LlmAgent
    
    fetch_api1 = LlmAgent(name="API1Fetcher", instruction="Fetch data from API 1.", output_key="api1_data")
    fetch_api2 = LlmAgent(name="API2Fetcher", instruction="Fetch data from API 2.", output_key="api2_data")
    
    gather_concurrently = ParallelAgent(
        name="ConcurrentFetch",
        sub_agents=[fetch_api1, fetch_api2]
    )
    
    synthesizer = LlmAgent(
        name="Synthesizer",
        instruction="Combine results from {api1_data} and {api2_data}."
    )
    
    overall_workflow = SequentialAgent(
        name="FetchAndSynthesize",
        sub_agents=[gather_concurrently, synthesizer] # Run parallel fetch, then synthesize
    )
    # fetch_api1 and fetch_api2 run concurrently, saving to state.
    # synthesizer runs afterwards, reading state['api1_data'] and state['api2_data'].
    ```
=== "Java"

    ```java
    // Conceptual Code: Parallel Information Gathering
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.agents.ParallelAgent;
    import com.google.adk.agents.SequentialAgent;

    LlmAgent fetchApi1 = LlmAgent.builder()
        .name("API1Fetcher")
        .instruction("Fetch data from API 1.")
        .outputKey("api1_data")
        .build();

    LlmAgent fetchApi2 = LlmAgent.builder()
        .name("API2Fetcher")
        .instruction("Fetch data from API 2.")
        .outputKey("api2_data")
        .build();

    ParallelAgent gatherConcurrently = ParallelAgent.builder()
        .name("ConcurrentFetcher")
        .subAgents(fetchApi2, fetchApi1)
        .build();

    LlmAgent synthesizer = LlmAgent.builder()
        .name("Synthesizer")
        .instruction("Combine results from {api1_data} and {api2_data}.")
        .build();

    SequentialAgent overallWorfklow = SequentialAgent.builder()
        .name("FetchAndSynthesize") // Run parallel fetch, then synthesize
        .subAgents(gatherConcurrently, synthesizer)
        .build();

    // fetch_api1 and fetch_api2 run concurrently, saving to state.
    // synthesizer runs afterwards, reading state['api1_data'] and state['api2_data'].
    ```


### 계층적 작업 분해

* **구조:** 상위 레벨 Agent들이 복잡한 목표를 분해하고 하위 작업을 하위 레벨 Agent들에게 위임하는 다단계 Agent 트리입니다.
* **목표:** 복잡한 문제를 더 간단하고 실행 가능한 단계로 재귀적으로 분해하여 해결합니다.
* **사용된 ADK 원시 요소:**
    * **계층구조:** 다단계 `parent_agent`/`sub_agents` 구조.
    * **상호작용:** 주로 부모 Agent들이 하위 Agent들에게 작업을 할당하기 위해 사용하는 **LLM 기반 위임** 또는 **명시적 호출(`AgentTool`)**. 결과는 계층구조를 따라 위로 반환됩니다(도구 응답 또는 상태를 통해).

=== "Python"

    ```python
    # Conceptual Code: Hierarchical Research Task
    from google.adk.agents import LlmAgent
    from google.adk.tools import agent_tool
    
    # Low-level tool-like agents
    web_searcher = LlmAgent(name="WebSearch", description="Performs web searches for facts.")
    summarizer = LlmAgent(name="Summarizer", description="Summarizes text.")
    
    # Mid-level agent combining tools
    research_assistant = LlmAgent(
        name="ResearchAssistant",
        model="gemini-2.0-flash",
        description="Finds and summarizes information on a topic.",
        tools=[agent_tool.AgentTool(agent=web_searcher), agent_tool.AgentTool(agent=summarizer)]
    )
    
    # High-level agent delegating research
    report_writer = LlmAgent(
        name="ReportWriter",
        model="gemini-2.0-flash",
        instruction="Write a report on topic X. Use the ResearchAssistant to gather information.",
        tools=[agent_tool.AgentTool(agent=research_assistant)]
        # Alternatively, could use LLM Transfer if research_assistant is a sub_agent
    )
    # User interacts with ReportWriter.
    # ReportWriter calls ResearchAssistant tool.
    # ResearchAssistant calls WebSearch and Summarizer tools.
    # Results flow back up.
    ```

=== "Java"

    ```java
    // Conceptual Code: Hierarchical Research Task
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.tools.AgentTool;
    
    // Low-level tool-like agents
    LlmAgent webSearcher = LlmAgent.builder()
        .name("WebSearch")
        .description("Performs web searches for facts.")
        .build();
    
    LlmAgent summarizer = LlmAgent.builder()
        .name("Summarizer")
        .description("Summarizes text.")
        .build();
    
    // Mid-level agent combining tools
    LlmAgent researchAssistant = LlmAgent.builder()
        .name("ResearchAssistant")
        .model("gemini-2.0-flash")
        .description("Finds and summarizes information on a topic.")
        .tools(AgentTool.create(webSearcher), AgentTool.create(summarizer))
        .build();
    
    // High-level agent delegating research
    LlmAgent reportWriter = LlmAgent.builder()
        .name("ReportWriter")
        .model("gemini-2.0-flash")
        .instruction("Write a report on topic X. Use the ResearchAssistant to gather information.")
        .tools(AgentTool.create(researchAssistant))
        // Alternatively, could use LLM Transfer if research_assistant is a subAgent
        .build();
    
    // User interacts with ReportWriter.
    // ReportWriter calls ResearchAssistant tool.
    // ResearchAssistant calls WebSearch and Summarizer tools.
    // Results flow back up.
    ```

### Review/Critique 패턴 (Generator-Critic)

* **구조:** 일반적으로 [`SequentialAgent`](workflow-agents/sequential-agents.md) 내의 두 Agent를 포함합니다: Generator와 Critic/Reviewer.
* **목표:** 전용 Agent가 검토하도록 하여 생성된 출력의 품질이나 유효성을 향상시킵니다.
* **사용된 ADK 원시 요소:**
    * **워크플로우:** `SequentialAgent`가 검토 전에 생성이 일어나도록 보장합니다.
    * **통신:** **공유 세션 상태** (Generator가 `output_key`를 사용하여 출력을 저장; Reviewer가 해당 상태 키를 읽음). Reviewer가 후속 단계를 위해 피드백을 다른 상태 키에 저장할 수 있습니다.

=== "Python"

    ```python
    # Conceptual Code: Generator-Critic
    from google.adk.agents import SequentialAgent, LlmAgent
    
    generator = LlmAgent(
        name="DraftWriter",
        instruction="Write a short paragraph about subject X.",
        output_key="draft_text"
    )
    
    reviewer = LlmAgent(
        name="FactChecker",
        instruction="Review the text in {draft_text} for factual accuracy. Output 'valid' or 'invalid' with reasons.",
        output_key="review_status"
    )
    
    # Optional: Further steps based on review_status
    
    review_pipeline = SequentialAgent(
        name="WriteAndReview",
        sub_agents=[generator, reviewer]
    )
    # generator runs -> saves draft to state['draft_text']
    # reviewer runs -> reads state['draft_text'], saves status to state['review_status']
    ```

=== "Java"

    ```java
    // Conceptual Code: Generator-Critic
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.agents.SequentialAgent;
    
    LlmAgent generator = LlmAgent.builder()
        .name("DraftWriter")
        .instruction("Write a short paragraph about subject X.")
        .outputKey("draft_text")
        .build();
    
    LlmAgent reviewer = LlmAgent.builder()
        .name("FactChecker")
        .instruction("Review the text in {draft_text} for factual accuracy. Output 'valid' or 'invalid' with reasons.")
        .outputKey("review_status")
        .build();
    
    // Optional: Further steps based on review_status
    
    SequentialAgent reviewPipeline = SequentialAgent.builder()
        .name("WriteAndReview")
        .subAgents(generator, reviewer)
        .build();
    
    // generator runs -> saves draft to state['draft_text']
    // reviewer runs -> reads state['draft_text'], saves status to state['review_status']
    ```

### 반복적 정제 패턴

* **구조:** 여러 반복에 걸쳐 작업을 수행하는 하나 이상의 Agent를 포함하는 [`LoopAgent`](workflow-agents/loop-agents.md)를 사용합니다.
* **목표:** 품질 임계값이 충족되거나 최대 반복 횟수에 도달할 때까지 세션 상태에 저장된 결과(예: 코드, 텍스트, 계획)를 점진적으로 개선합니다.
* **사용된 ADK 원시 요소:**
    * **워크플로우:** `LoopAgent`가 반복을 관리합니다.
    * **통신:** Agent들이 이전 반복의 출력을 읽고 정제된 버전을 저장하기 위해 **공유 세션 상태**가 필수적입니다.
    * **종료:** 루프는 일반적으로 `max_iterations`를 기반으로 하거나 결과가 만족스러울 때 전용 검사 Agent가 `Event Actions`에서 `escalate=True`를 설정하여 종료됩니다.

=== "Python"

    ```python
    # Conceptual Code: Iterative Code Refinement
    from google.adk.agents import LoopAgent, LlmAgent, BaseAgent
    from google.adk.events import Event, EventActions
    from google.adk.agents.invocation_context import InvocationContext
    from typing import AsyncGenerator
    
    # Agent to generate/refine code based on state['current_code'] and state['requirements']
    code_refiner = LlmAgent(
        name="CodeRefiner",
        instruction="Read state['current_code'] (if exists) and state['requirements']. Generate/refine Python code to meet requirements. Save to state['current_code'].",
        output_key="current_code" # Overwrites previous code in state
    )
    
    # Agent to check if the code meets quality standards
    quality_checker = LlmAgent(
        name="QualityChecker",
        instruction="Evaluate the code in state['current_code'] against state['requirements']. Output 'pass' or 'fail'.",
        output_key="quality_status"
    )
    
    # Custom agent to check the status and escalate if 'pass'
    class CheckStatusAndEscalate(BaseAgent):
        async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
            status = ctx.session.state.get("quality_status", "fail")
            should_stop = (status == "pass")
            yield Event(author=self.name, actions=EventActions(escalate=should_stop))
    
    refinement_loop = LoopAgent(
        name="CodeRefinementLoop",
        max_iterations=5,
        sub_agents=[code_refiner, quality_checker, CheckStatusAndEscalate(name="StopChecker")]
    )
    # Loop runs: Refiner -> Checker -> StopChecker
    # State['current_code'] is updated each iteration.
    # Loop stops if QualityChecker outputs 'pass' (leading to StopChecker escalating) or after 5 iterations.
    ```

=== "Java"

    ```java
    // Conceptual Code: Iterative Code Refinement
    import com.google.adk.agents.BaseAgent;
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.agents.LoopAgent;
    import com.google.adk.events.Event;
    import com.google.adk.events.EventActions;
    import com.google.adk.agents.InvocationContext;
    import io.reactivex.rxjava3.core.Flowable;
    import java.util.List;
    
    // Agent to generate/refine code based on state['current_code'] and state['requirements']
    LlmAgent codeRefiner = LlmAgent.builder()
        .name("CodeRefiner")
        .instruction("Read state['current_code'] (if exists) and state['requirements']. Generate/refine Java code to meet requirements. Save to state['current_code'].")
        .outputKey("current_code") // Overwrites previous code in state
        .build();
    
    // Agent to check if the code meets quality standards
    LlmAgent qualityChecker = LlmAgent.builder()
        .name("QualityChecker")
        .instruction("Evaluate the code in state['current_code'] against state['requirements']. Output 'pass' or 'fail'.")
        .outputKey("quality_status")
        .build();
    
    BaseAgent checkStatusAndEscalate = new BaseAgent(
        "StopChecker","Checks quality_status and escalates if 'pass'.", List.of(), null, null) {
    
      @Override
      protected Flowable<Event> runAsyncImpl(InvocationContext invocationContext) {
        String status = (String) invocationContext.session().state().getOrDefault("quality_status", "fail");
        boolean shouldStop = "pass".equals(status);
    
        EventActions actions = EventActions.builder().escalate(shouldStop).build();
        Event event = Event.builder()
            .author(this.name())
            .actions(actions)
            .build();
        return Flowable.just(event);
      }
    };
    
    LoopAgent refinementLoop = LoopAgent.builder()
        .name("CodeRefinementLoop")
        .maxIterations(5)
        .subAgents(codeRefiner, qualityChecker, checkStatusAndEscalate)
        .build();
    
    // Loop runs: Refiner -> Checker -> StopChecker
    // State['current_code'] is updated each iteration.
    // Loop stops if QualityChecker outputs 'pass' (leading to StopChecker escalating) or after 5
    // iterations.
    ```

### Human-in-the-Loop 패턴

* **구조:** Agent 워크플로우 내에 인간 개입 지점을 통합합니다.
* **목표:** 인간의 감독, 승인, 수정 또는 AI가 수행할 수 없는 작업을 허용합니다.
* **사용된 ADK 원시 요소 (개념적):**
    * **상호작용:** 실행을 일시 중지하고 인간 입력을 기다리는 외부 시스템(예: UI, 티켓팅 시스템)에 요청을 보내는 사용자 정의 **Tool**을 사용하여 구현할 수 있습니다. 그런 다음 도구가 인간의 응답을 Agent에게 반환합니다.
    * **워크플로우:** 외부 워크플로우를 트리거하는 개념적 "Human Agent"를 대상으로 하는 **LLM 기반 위임**(`transfer_to_agent`)을 사용하거나, `LlmAgent` 내에서 사용자 정의 도구를 사용할 수 있습니다.
    * **상태/콜백:** 상태는 인간을 위한 작업 세부사항을 보유할 수 있고, 콜백은 상호작용 흐름을 관리할 수 있습니다.
    * **참고:** ADK에는 내장된 "Human Agent" 유형이 없으므로 사용자 정의 통합이 필요합니다.

=== "Python"

    ```python
    # Conceptual Code: Using a Tool for Human Approval
    from google.adk.agents import LlmAgent, SequentialAgent
    from google.adk.tools import FunctionTool
    
    # --- Assume external_approval_tool exists ---
    # This tool would:
    # 1. Take details (e.g., request_id, amount, reason).
    # 2. Send these details to a human review system (e.g., via API).
    # 3. Poll or wait for the human response (approved/rejected).
    # 4. Return the human's decision.
    # async def external_approval_tool(amount: float, reason: str) -> str: ...
    approval_tool = FunctionTool(func=external_approval_tool)
    
    # Agent that prepares the request
    prepare_request = LlmAgent(
        name="PrepareApproval",
        instruction="Prepare the approval request details based on user input. Store amount and reason in state.",
        # ... likely sets state['approval_amount'] and state['approval_reason'] ...
    )
    
    # Agent that calls the human approval tool
    request_approval = LlmAgent(
        name="RequestHumanApproval",
        instruction="Use the external_approval_tool with amount from state['approval_amount'] and reason from state['approval_reason'].",
        tools=[approval_tool],
        output_key="human_decision"
    )
    
    # Agent that proceeds based on human decision
    process_decision = LlmAgent(
        name="ProcessDecision",
        instruction="Check {human_decision}. If 'approved', proceed. If 'rejected', inform user."
    )
    
    approval_workflow = SequentialAgent(
        name="HumanApprovalWorkflow",
        sub_agents=[prepare_request, request_approval, process_decision]
    )
    ```

=== "Java"

    ```java
    // Conceptual Code: Using a Tool for Human Approval
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.agents.SequentialAgent;
    import com.google.adk.tools.FunctionTool;
    
    // --- Assume external_approval_tool exists ---
    // This tool would:
    // 1. Take details (e.g., request_id, amount, reason).
    // 2. Send these details to a human review system (e.g., via API).
    // 3. Poll or wait for the human response (approved/rejected).
    // 4. Return the human's decision.
    // public boolean externalApprovalTool(float amount, String reason) { ... }
    FunctionTool approvalTool = FunctionTool.create(externalApprovalTool);
    
    // Agent that prepares the request
    LlmAgent prepareRequest = LlmAgent.builder()
        .name("PrepareApproval")
        .instruction("Prepare the approval request details based on user input. Store amount and reason in state.")
        // ... likely sets state['approval_amount'] and state['approval_reason'] ...
        .build();
    
    // Agent that calls the human approval tool
    LlmAgent requestApproval = LlmAgent.builder()
        .name("RequestHumanApproval")
        .instruction("Use the external_approval_tool with amount from state['approval_amount'] and reason from state['approval_reason'].")
        .tools(approvalTool)
        .outputKey("human_decision")
        .build();
    
    // Agent that proceeds based on human decision
    LlmAgent processDecision = LlmAgent.builder()
        .name("ProcessDecision")
        .instruction("Check {human_decision}. If 'approved', proceed. If 'rejected', inform user.")
        .build();
    
    SequentialAgent approvalWorkflow = SequentialAgent.builder()
        .name("HumanApprovalWorkflow")
        .subAgents(prepareRequest, requestApproval, processDecision)
        .build();
    ```

이러한 패턴들은 Multi-Agent System을 구조화하기 위한 시작점을 제공합니다. 특정 애플리케이션에 가장 효과적인 아키텍처를 만들기 위해 필요에 따라 이들을 조합하고 매칭할 수 있습니다.
