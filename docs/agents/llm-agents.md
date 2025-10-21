# LLM Agent

## 요약

이 문서는 ADK의 핵심 구성 요소인 `LlmAgent`에 대해 설명합니다. `LlmAgent`는 애플리케이션의 "사고" 부분을 담당하며, Large Language Model(LLM)의 힘을 활용하여 추론, 자연어 이해, 의사결정, 응답 생성, 도구와의 상호작용을 수행합니다.

주요 구성 요소:
- **Identity 정의**: `name`, `description`, `model` 설정
- **Instruction**: Agent의 행동을 가이드하는 지시사항
- **Tools**: Agent가 사용할 수 있는 외부 도구들
- **고급 설정**: LLM 생성 설정, 데이터 구조화, 컨텍스트 관리, Planner, 코드 실행 등

`LlmAgent`는 비결정론적이며 동적으로 의사결정을 내리며, 효과적인 Agent 구축을 위해서는 명확한 정체성 정의, 구체적인 지시사항, 적절한 도구 제공이 필요합니다.

---

`LlmAgent`(종종 단순히 `Agent`로 별칭됨)는 ADK의 핵심 구성 요소로, 애플리케이션의 "사고" 부분을 담당합니다. 이는 Large Language Model(LLM)의 힘을 활용하여 추론, 자연어 이해, 의사결정, 응답 생성, 도구와의 상호작용을 수행합니다.

미리 정의된 실행 경로를 따르는 결정론적 [Workflow Agents](workflow-agents/index.md)와 달리, `LlmAgent`의 행동은 비결정론적입니다. LLM을 사용하여 지시사항과 컨텍스트를 해석하고, 어떻게 진행할지, 어떤 도구를 사용할지(있는 경우), 또는 다른 Agent에게 제어권을 이양할지 동적으로 결정합니다.

효과적인 `LlmAgent` 구축에는 정체성 정의, 지시사항을 통한 명확한 행동 가이드, 필요한 도구와 기능 제공이 포함됩니다.

## Agent의 정체성과 목적 정의하기

먼저 Agent가 *무엇인지* 그리고 *무엇을 위한 것인지*를 설정해야 합니다.

* **`name` (필수):** 모든 Agent는 고유한 문자열 식별자가 필요합니다. 이 `name`은 내부 작업, 특히 Agent들이 서로를 참조하거나 작업을 위임해야 하는 multi-agent 시스템에서 중요합니다. Agent의 기능을 반영하는 설명적인 이름을 선택하세요 (예: `customer_support_router`, `billing_inquiry_agent`). `user`와 같은 예약된 이름은 피하세요.

* **`description` (선택사항, Multi-Agent에 권장):** Agent의 기능에 대한 간결한 요약을 제공하세요. 이 설명은 주로 *다른* LLM Agent들이 이 Agent에게 작업을 라우팅해야 하는지 결정하는 데 사용됩니다. 동료들과 구별할 수 있을 정도로 구체적으로 만드세요 (예: "현재 청구서 문의를 처리합니다"가 아니라 단순히 "Billing agent"가 아닌).

* **`model` (필수):** 이 Agent의 추론을 구동할 기본 LLM을 지정하세요. 이는 `"gemini-2.0-flash"`와 같은 문자열 식별자입니다. 모델 선택은 Agent의 기능, 비용, 성능에 영향을 미칩니다. 사용 가능한 옵션과 고려사항은 [Models](models.md) 페이지를 참조하세요.

=== "Python"

    ```python
    # Example: Defining the basic identity
    capital_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="capital_agent",
        description="Answers user questions about the capital city of a given country."
        # instruction and tools will be added next
    )
    ```

=== "Java"

    ```java
    // Example: Defining the basic identity
    LlmAgent capitalAgent =
        LlmAgent.builder()
            .model("gemini-2.0-flash")
            .name("capital_agent")
            .description("Answers user questions about the capital city of a given country.")
            // instruction and tools will be added next
            .build();
    ```


## Agent 가이드하기: Instructions (`instruction`)

`instruction` 매개변수는 `LlmAgent`의 행동을 형성하는 데 가장 중요한 요소입니다. 이는 Agent에게 다음을 알려주는 문자열(또는 문자열을 반환하는 함수)입니다:

* 핵심 작업이나 목표
* 성격이나 페르소나 (예: "당신은 도움이 되는 어시스턴트입니다", "당신은 재치 있는 해적입니다")
* 행동에 대한 제약사항 (예: "X에 대한 질문만 답하세요", "Y를 절대 공개하지 마세요")
* `tools`를 어떻게, 언제 사용할지. 각 도구의 목적과 호출되어야 하는 상황을 설명해야 하며, 도구 자체 내의 설명을 보완해야 합니다.
* 출력에 대한 원하는 형식 (예: "JSON으로 응답하세요", "불릿 포인트 목록을 제공하세요")

**효과적인 Instructions를 위한 팁:**

* **명확하고 구체적으로:** 모호함을 피하세요. 원하는 행동과 결과를 명확히 명시하세요.
* **Markdown 사용:** 제목, 목록 등을 사용하여 복잡한 지시사항의 가독성을 향상시키세요.
* **예제 제공 (Few-Shot):** 복잡한 작업이나 특정 출력 형식의 경우, 지시사항에 직접 예제를 포함하세요.
* **도구 사용 가이드:** 단순히 도구를 나열하지 말고, Agent가 *언제*, *왜* 사용해야 하는지 설명하세요.

**State:**

* instruction은 문자열 템플릿이며, `{var}` 구문을 사용하여 동적 값을 instruction에 삽입할 수 있습니다.
* `{var}`는 var라는 이름의 state 변수 값을 삽입하는 데 사용됩니다.
* `{artifact.var}`는 var라는 이름의 artifact의 텍스트 내용을 삽입하는 데 사용됩니다.
* state 변수나 artifact가 존재하지 않으면 Agent가 오류를 발생시킵니다. 오류를 무시하고 싶다면 `{var?}`와 같이 변수 이름에 `?`를 추가할 수 있습니다.

=== "Python"

    ```python
    # Example: Adding instructions
    capital_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="capital_agent",
        description="Answers user questions about the capital city of a given country.",
        instruction="""You are an agent that provides the capital city of a country.
    When a user asks for the capital of a country:
    1. Identify the country name from the user's query.
    2. Use the `get_capital_city` tool to find the capital.
    3. Respond clearly to the user, stating the capital city.
    Example Query: "What's the capital of {country}?"
    Example Response: "The capital of France is Paris."
    """,
        # tools will be added next
    )
    ```

=== "Java"

    ```java
    // Example: Adding instructions
    LlmAgent capitalAgent =
        LlmAgent.builder()
            .model("gemini-2.0-flash")
            .name("capital_agent")
            .description("Answers user questions about the capital city of a given country.")
            .instruction(
                """
                You are an agent that provides the capital city of a country.
                When a user asks for the capital of a country:
                1. Identify the country name from the user's query.
                2. Use the `get_capital_city` tool to find the capital.
                3. Respond clearly to the user, stating the capital city.
                Example Query: "What's the capital of {country}?"
                Example Response: "The capital of France is Paris."
                """)
            // tools will be added next
            .build();
    ```

*(참고: 시스템의 *모든* Agent에 적용되는 지시사항의 경우, [Multi-Agents](multi-agents.md) 섹션에서 자세히 설명하는 root agent에서 `global_instruction` 사용을 고려하세요.)*

## Agent 장비하기: Tools (`tools`)

Tools는 `LlmAgent`에게 LLM의 내장 지식이나 추론을 넘어서는 기능을 제공합니다. Agent가 외부 세계와 상호작용하고, 계산을 수행하고, 실시간 데이터를 가져오거나, 특정 작업을 실행할 수 있게 합니다.

* **`tools` (선택사항):** Agent가 사용할 수 있는 도구 목록을 제공하세요. 목록의 각 항목은 다음 중 하나일 수 있습니다:
    * 네이티브 함수나 메서드 (`FunctionTool`로 래핑됨). Python ADK는 네이티브 함수를 자동으로 `FunctionTool`로 래핑하는 반면, Java에서는 `FunctionTool.create(...)`를 사용하여 메서드를 명시적으로 래핑해야 합니다.
    * `BaseTool`을 상속하는 클래스의 인스턴스.
    * 다른 Agent의 인스턴스 (`AgentTool`, Agent 간 위임 활성화 - [Multi-Agents](multi-agents.md) 참조).

LLM은 함수/도구 이름, 설명(docstring 또는 `description` 필드에서), 매개변수 스키마를 사용하여 대화와 지시사항을 기반으로 어떤 도구를 호출할지 결정합니다.

=== "Python"

    ```python
    # Define a tool function
    def get_capital_city(country: str) -> str:
      """Retrieves the capital city for a given country."""
      # Replace with actual logic (e.g., API call, database lookup)
      capitals = {"france": "Paris", "japan": "Tokyo", "canada": "Ottawa"}
      return capitals.get(country.lower(), f"Sorry, I don't know the capital of {country}.")
    
    # Add the tool to the agent
    capital_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="capital_agent",
        description="Answers user questions about the capital city of a given country.",
        instruction="""You are an agent that provides the capital city of a country... (previous instruction text)""",
        tools=[get_capital_city] # Provide the function directly
    )
    ```

=== "Java"

    ```java
    
    // Define a tool function
    // Retrieves the capital city of a given country.
    public static Map<String, Object> getCapitalCity(
            @Schema(name = "country", description = "The country to get capital for")
            String country) {
      // Replace with actual logic (e.g., API call, database lookup)
      Map<String, String> countryCapitals = new HashMap<>();
      countryCapitals.put("canada", "Ottawa");
      countryCapitals.put("france", "Paris");
      countryCapitals.put("japan", "Tokyo");
    
      String result =
              countryCapitals.getOrDefault(
                      country.toLowerCase(), "Sorry, I couldn't find the capital for " + country + ".");
      return Map.of("result", result); // Tools must return a Map
    }
    
    // Add the tool to the agent
    FunctionTool capitalTool = FunctionTool.create(experiment.getClass(), "getCapitalCity");
    LlmAgent capitalAgent =
        LlmAgent.builder()
            .model("gemini-2.0-flash")
            .name("capital_agent")
            .description("Answers user questions about the capital city of a given country.")
            .instruction("You are an agent that provides the capital city of a country... (previous instruction text)")
            .tools(capitalTool) // Provide the function wrapped as a FunctionTool
            .build();
    ```

Tools에 대한 자세한 내용은 [Tools](../tools/index.md) 섹션을 참조하세요.

## 고급 설정 및 제어

핵심 매개변수 외에도 `LlmAgent`는 더 세밀한 제어를 위한 여러 옵션을 제공합니다:

### LLM 생성 설정 (`generate_content_config`) {#fine-tuning-llm-generation-generate_content_config}

`generate_content_config`를 사용하여 기본 LLM이 응답을 생성하는 방식을 조정할 수 있습니다.

* **`generate_content_config` (선택사항):** [`google.genai.types.GenerateContentConfig`](https://googleapis.github.io/python-genai/genai.html#genai.types.GenerateContentConfig) 인스턴스를 전달하여 `temperature` (무작위성), `max_output_tokens` (응답 길이), `top_p`, `top_k`, 안전 설정과 같은 매개변수를 제어하세요.

=== "Python"

    ```python
    from google.genai import types

    agent = LlmAgent(
        # ... other params
        generate_content_config=types.GenerateContentConfig(
            temperature=0.2, # More deterministic output
            max_output_tokens=250,
            safety_settings=[
                types.SafetySetting(
                    category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                    threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
                )
            ]
        )
    )
    ```

=== "Java"

    ```java
    import com.google.genai.types.GenerateContentConfig;

    LlmAgent agent =
        LlmAgent.builder()
            // ... other params
            .generateContentConfig(GenerateContentConfig.builder()
                .temperature(0.2F) // More deterministic output
                .maxOutputTokens(250)
                .build())
            .build();
    ```

### 데이터 구조화 (`input_schema`, `output_schema`, `output_key`)

`LLM Agent`와의 구조화된 데이터 교환이 필요한 시나리오를 위해, ADK는 스키마 정의를 사용하여 예상 입력과 원하는 출력 형식을 정의하는 메커니즘을 제공합니다.

* **`input_schema` (선택사항):** 예상 입력 구조를 나타내는 스키마를 정의하세요. 설정된 경우, 이 Agent에 전달되는 사용자 메시지 내용은 이 스키마에 부합하는 JSON 문자열이어야 합니다. 지시사항에서 사용자나 이전 Agent를 그에 맞게 안내해야 합니다.

* **`output_schema` (선택사항):** 원하는 출력 구조를 나타내는 스키마를 정의하세요. 설정된 경우, Agent의 최종 응답은 이 스키마에 부합하는 JSON 문자열이어야 합니다.

* **`output_key` (선택사항):** 문자열 키를 제공하세요. 설정된 경우, Agent의 *최종* 응답의 텍스트 내용이 이 키 아래의 세션 state 딕셔너리에 자동으로 저장됩니다. 이는 Agent 간 또는 워크플로우의 단계 간에 결과를 전달하는 데 유용합니다.
    * Python에서는 다음과 같이 보일 수 있습니다: `session.state[output_key] = agent_response_text`
    * Java에서는: `session.state().put(outputKey, agentResponseText)`

=== "Python"

    The input and output schema is typically a `Pydantic` BaseModel.

    ```python
    from pydantic import BaseModel, Field
    
    class CapitalOutput(BaseModel):
        capital: str = Field(description="The capital of the country.")
    
    structured_capital_agent = LlmAgent(
        # ... name, model, description
        instruction="""You are a Capital Information Agent. Given a country, respond ONLY with a JSON object containing the capital. Format: {"capital": "capital_name"}""",
        output_schema=CapitalOutput, # Enforce JSON output
        output_key="found_capital"  # Store result in state['found_capital']
        # Cannot use tools=[get_capital_city] effectively here
    )
    ```

=== "Java"

     The input and output schema is a `google.genai.types.Schema` object.

    ```java
    private static final Schema CAPITAL_OUTPUT =
        Schema.builder()
            .type("OBJECT")
            .description("Schema for capital city information.")
            .properties(
                Map.of(
                    "capital",
                    Schema.builder()
                        .type("STRING")
                        .description("The capital city of the country.")
                        .build()))
            .build();
    
    LlmAgent structuredCapitalAgent =
        LlmAgent.builder()
            // ... name, model, description
            .instruction(
                    "You are a Capital Information Agent. Given a country, respond ONLY with a JSON object containing the capital. Format: {\"capital\": \"capital_name\"}")
            .outputSchema(capitalOutput) // Enforce JSON output
            .outputKey("found_capital") // Store result in state.get("found_capital")
            // Cannot use tools(getCapitalCity) effectively here
            .build();
    ```

### 컨텍스트 관리 (`include_contents`)

Agent가 이전 대화 기록을 받을지 제어합니다.

* **`include_contents` (선택사항, 기본값: `'default'`):** `contents` (기록)가 LLM에 전송되는지 결정합니다.
    * `'default'`: Agent가 관련 대화 기록을 받습니다.
    * `'none'`: Agent가 이전 `contents`를 받지 않습니다. 현재 지시사항과 *현재* 턴에서 제공된 입력만을 기반으로 작동합니다 (상태 없는 작업이나 특정 컨텍스트 강제에 유용).

=== "Python"

    ```python
    stateless_agent = LlmAgent(
        # ... other params
        include_contents='none'
    )
    ```

=== "Java"

    ```java
    import com.google.adk.agents.LlmAgent.IncludeContents;
    
    LlmAgent statelessAgent =
        LlmAgent.builder()
            // ... other params
            .includeContents(IncludeContents.NONE)
            .build();
    ```

### Planner

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="This feature is currently available for Python. Java support is planned/ coming soon."}

**`planner` (선택사항):** 실행 전에 다단계 추론과 계획을 활성화하기 위해 `BasePlanner` 인스턴스를 할당하세요. 두 가지 주요 planner가 있습니다:

* **`BuiltInPlanner`:** 모델의 내장 계획 기능을 활용합니다 (예: Gemini의 thinking 기능). 자세한 내용과 예제는 [Gemini Thinking](https://ai.google.dev/gemini-api/docs/thinking)을 참조하세요.

    여기서 `thinking_budget` 매개변수는 응답을 생성할 때 사용할 thinking 토큰 수에 대해 모델을 안내합니다. `include_thoughts` 매개변수는 모델이 응답에 원시 생각과 내부 추론 과정을 포함해야 하는지 제어합니다.

    ```python
    from google.adk import Agent
    from google.adk.planners import BuiltInPlanner
    from google.genai import types

    my_agent = Agent(
        model="gemini-2.5-flash",
        planner=BuiltInPlanner(
            thinking_config=types.ThinkingConfig(
                include_thoughts=True,
                thinking_budget=1024,
            )
        ),
        # ... your tools here
    )
    ```
    
* **`PlanReActPlanner`:** 이 planner는 모델이 출력에서 특정 구조를 따르도록 지시합니다: 먼저 계획을 생성하고, 그 다음 작업을 실행하고(도구 호출 등), 단계에 대한 추론을 제공합니다. *내장된 "thinking" 기능이 없는 모델에 특히 유용합니다*.

    ```python
    from google.adk import Agent
    from google.adk.planners import PlanReActPlanner

    my_agent = Agent(
        model="gemini-2.0-flash",
        planner=PlanReActPlanner(),
        # ... your tools here
    )
    ```

    Agent의 응답은 구조화된 형식을 따릅니다:

    ```
    [user]: ai news
    [google_search_agent]: /*PLANNING*/
    1. Perform a Google search for "latest AI news" to get current updates and headlines related to artificial intelligence.
    2. Synthesize the information from the search results to provide a summary of recent AI news.

    /*ACTION*/
    /*REASONING*/
    The search results provide a comprehensive overview of recent AI news, covering various aspects like company developments, research breakthroughs, and applications. I have enough information to answer the user's request.

    /*FINAL_ANSWER*/
    Here's a summary of recent AI news:
    ....
    ```

### 코드 실행

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="This feature is currently available for Python. Java support is planned/ coming soon."}

* **`code_executor` (선택사항):** Agent가 LLM 응답에서 발견된 코드 블록을 실행할 수 있도록 `BaseCodeExecutor` 인스턴스를 제공하세요. ([Tools/Built-in tools](../tools/built-in-tools.md) 참조).

built-in-planner 사용 예제:
```python




from dotenv import load_dotenv


import asyncio
import os

from google.genai import types
from google.adk.agents.llm_agent import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.artifacts.in_memory_artifact_service import InMemoryArtifactService # Optional
from google.adk.planners import BasePlanner, BuiltInPlanner, PlanReActPlanner
from google.adk.models import LlmRequest

from google.genai.types import ThinkingConfig
from google.genai.types import GenerateContentConfig

import datetime
from zoneinfo import ZoneInfo

APP_NAME = "weather_app"
USER_ID = "1234"
SESSION_ID = "session1234"

def get_weather(city: str) -> dict:
    """Retrieves the current weather report for a specified city.

    Args:
        city (str): The name of the city for which to retrieve the weather report.

    Returns:
        dict: status and result or error msg.
    """
    if city.lower() == "new york":
        return {
            "status": "success",
            "report": (
                "The weather in New York is sunny with a temperature of 25 degrees"
                " Celsius (77 degrees Fahrenheit)."
            ),
        }
    else:
        return {
            "status": "error",
            "error_message": f"Weather information for '{city}' is not available.",
        }


def get_current_time(city: str) -> dict:
    """Returns the current time in a specified city.

    Args:
        city (str): The name of the city for which to retrieve the current time.

    Returns:
        dict: status and result or error msg.
    """

    if city.lower() == "new york":
        tz_identifier = "America/New_York"
    else:
        return {
            "status": "error",
            "error_message": (
                f"Sorry, I don't have timezone information for {city}."
            ),
        }

    tz = ZoneInfo(tz_identifier)
    now = datetime.datetime.now(tz)
    report = (
        f'The current time in {city} is {now.strftime("%Y-%m-%d %H:%M:%S %Z%z")}'
    )
    return {"status": "success", "report": report}

# Step 1: Create a ThinkingConfig
thinking_config = ThinkingConfig(
    include_thoughts=True,   # Ask the model to include its thoughts in the response
    thinking_budget=256      # Limit the 'thinking' to 256 tokens (adjust as needed)
)
print("ThinkingConfig:", thinking_config)

# Step 2: Instantiate BuiltInPlanner
planner = BuiltInPlanner(
    thinking_config=thinking_config
)
print("BuiltInPlanner created.")

# Step 3: Wrap the planner in an LlmAgent
agent = LlmAgent(
    model="gemini-2.5-pro-preview-03-25",  # Set your model name
    name="weather_and_time_agent",
    instruction="You are an agent that returns time and weather",
    planner=planner,
    tools=[get_weather, get_current_time]
)

# Session and Runner
session_service = InMemorySessionService()
session = session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID)
runner = Runner(agent=agent, app_name=APP_NAME, session_service=session_service)

# Agent Interaction
def call_agent(query):
    content = types.Content(role='user', parts=[types.Part(text=query)])
    events = runner.run(user_id=USER_ID, session_id=SESSION_ID, new_message=content)

    for event in events:
        print(f"\nDEBUG EVENT: {event}\n")
        if event.is_final_response() and event.content:
            final_answer = event.content.parts[0].text.strip()
            print("\n🟢 FINAL ANSWER\n", final_answer, "\n")

call_agent("If it's raining in New York right now, what is the current temperature?")

```

## 통합하기: 예제

??? "Code"
    다음은 완전한 기본 `capital_agent`입니다:

    === "Python"
    
        ```python
        --8<-- "examples/python/snippets/agents/llm-agent/capital_agent.py"
        ```
    
    === "Java"
    
        ```java
        --8<-- "examples/java/snippets/src/main/java/agents/LlmAgentExample.java:full_code"
        ```

_(이 예제는 핵심 개념을 보여줍니다. 더 복잡한 Agent는 스키마, 컨텍스트 제어, 계획 등을 포함할 수 있습니다.)_

## 관련 개념 (연기된 주제)

이 페이지는 `LlmAgent`의 핵심 설정을 다루지만, 더 고급 제어를 제공하는 여러 관련 개념이 다른 곳에서 자세히 설명됩니다:

* **Callbacks:** `before_model_callback`, `after_model_callback` 등을 사용하여 실행 지점을 가로채기 (모델 호출 전/후, 도구 호출 전/후). [Callbacks](../callbacks/types-of-callbacks.md) 참조.
* **Multi-Agent 제어:** 계획(`planner`), Agent 전송 제어(`disallow_transfer_to_parent`, `disallow_transfer_to_peers`), 시스템 전체 지시사항(`global_instruction`)을 포함한 Agent 상호작용을 위한 고급 전략. [Multi-Agents](multi-agents.md) 참조.
