# Tools

## 요약

이 문서는 ADK(Agent Development Kit)의 Tools에 대한 포괄적인 가이드입니다. 주요 내용은 다음과 같습니다:

- **Tool의 정의**: AI agent가 텍스트 생성과 추론 능력 외에 외부 세계와 상호작용할 수 있게 해주는 모듈화된 코드 컴포넌트
- **Agent의 Tool 사용 과정**: 추론 → 선택 → 호출 → 관찰 → 최종화의 5단계 프로세스
- **Tool 유형**: Function Tools, Built-in Tools, Third-Party Tools로 분류
- **Tool Context**: State 관리, Agent Flow 제어, Authentication, Context-Aware Data Access 등 고급 기능
- **효과적인 Tool 함수 정의**: 명확한 함수명, 매개변수, 반환 타입, docstring 작성 가이드라인
- **Toolsets**: 관련 Tool들을 그룹화하고 동적으로 제공하는 메커니즘

이 문서는 개발자가 ADK에서 효과적이고 강력한 Tool을 개발하고 활용하는 데 필요한 모든 정보를 제공합니다.

---

## Tool이란 무엇인가?

ADK 맥락에서 Tool은 AI agent에게 제공되는 특정한 능력을 나타내며, agent가 핵심 텍스트 생성과 추론 능력 외에 행동을 수행하고 외부 세계와 상호작용할 수 있게 해줍니다. 능력 있는 agent와 기본적인 language model을 구분하는 것은 종종 Tool의 효과적인 사용입니다.

기술적으로 Tool은 일반적으로 모듈화된 코드 컴포넌트—**Python/Java function**, class method, 또는 다른 특화된 agent와 같은—로, 구별되는 미리 정의된 작업을 실행하도록 설계됩니다. 이러한 작업들은 종종 외부 시스템이나 데이터와의 상호작용을 포함합니다.

<img src="../assets/agent-tool-call.png" alt="Agent tool call">

### 주요 특징

**Action-Oriented:** Tool은 다음과 같은 특정 행동을 수행합니다:

* 데이터베이스 쿼리
* API 요청 (예: 날씨 데이터 가져오기, 예약 시스템)
* 웹 검색
* 코드 스니펫 실행
* 문서에서 정보 검색 (RAG)
* 다른 소프트웨어나 서비스와의 상호작용

**Agent 능력 확장:** Tool은 agent가 실시간 정보에 접근하고, 외부 시스템에 영향을 미치며, training data에 내재된 지식의 한계를 극복할 수 있게 해줍니다.

**미리 정의된 로직 실행:** 중요한 것은 Tool이 특정한 개발자 정의 로직을 실행한다는 것입니다. Tool은 agent의 핵심 Large Language Model (LLM)과 같은 독립적인 추론 능력을 갖지 않습니다. LLM은 어떤 Tool을 사용할지, 언제 사용할지, 어떤 입력으로 사용할지에 대해 추론하지만, Tool 자체는 단지 지정된 function을 실행할 뿐입니다.

## Agent가 Tool을 사용하는 방법

Agent는 종종 function calling을 포함하는 메커니즘을 통해 Tool을 동적으로 활용합니다. 이 과정은 일반적으로 다음 단계를 따릅니다:

1. **추론:** Agent의 LLM이 system instruction, 대화 기록, 사용자 요청을 분석합니다.
2. **선택:** 분석을 바탕으로 LLM은 agent가 사용할 수 있는 Tool과 각 Tool을 설명하는 docstring을 기반으로 어떤 Tool을 실행할지 결정합니다.
3. **호출:** LLM은 선택된 Tool에 필요한 arguments (입력)을 생성하고 실행을 트리거합니다.
4. **관찰:** Agent는 Tool이 반환한 output (결과)을 받습니다.
5. **최종화:** Agent는 Tool의 output을 진행 중인 추론 과정에 통합하여 다음 응답을 공식화하거나, 후속 단계를 결정하거나, 목표가 달성되었는지 판단합니다.

Tool을 agent의 지능적인 핵심(LLM)이 필요에 따라 접근하고 활용할 수 있는 특화된 도구 모음으로 생각해보세요.

## ADK의 Tool 유형

ADK는 여러 유형의 Tool을 지원하여 유연성을 제공합니다:

1. **[Function Tools](../tools/function-tools.md):** 특정 애플리케이션의 요구사항에 맞춰 사용자가 생성한 Tool입니다.
    * **[Functions/Methods](../tools/function-tools.md#1-function-tool):** 코드에서 표준 동기 function 또는 method를 정의합니다 (예: Python def).
    * **[Agents-as-Tools](../tools/function-tools.md#3-agent-as-a-tool):** 다른 특화된 agent를 부모 agent의 Tool로 사용합니다.
    * **[Long Running Function Tools](../tools/function-tools.md#2-long-running-function-tool):** 비동기 작업을 수행하거나 완료하는 데 상당한 시간이 걸리는 Tool을 지원합니다.
2. **[Built-in Tools](../tools/built-in-tools.md):** 일반적인 작업을 위해 framework에서 제공하는 즉시 사용 가능한 Tool입니다.
        예시: Google Search, Code Execution, Retrieval-Augmented Generation (RAG).
3. **[Third-Party Tools](../tools/third-party-tools.md):** 인기 있는 외부 라이브러리에서 Tool을 원활하게 통합합니다.
        예시: LangChain Tools, CrewAI Tools.

각 Tool 유형에 대한 자세한 정보와 예시는 위에 링크된 해당 문서 페이지를 참조하세요.

## Agent의 Instructions에서 Tool 참조하기

Agent의 instructions 내에서 Tool의 **function name**을 사용하여 직접 참조할 수 있습니다. Tool의 **function name**과 **docstring**이 충분히 설명적이라면, instructions는 주로 **Large Language Model (LLM)이 언제 Tool을 활용해야 하는지**에 집중할 수 있습니다. 이는 명확성을 촉진하고 모델이 각 Tool의 의도된 사용법을 이해하는 데 도움이 됩니다.

Tool이 생성할 수 있는 **다양한 반환 값을 agent가 어떻게 처리해야 하는지 명확히 지시하는 것이 중요합니다**. 예를 들어, Tool이 error message를 반환하는 경우, instructions는 agent가 작업을 재시도해야 하는지, 작업을 포기해야 하는지, 또는 사용자에게 추가 정보를 요청해야 하는지를 명시해야 합니다.

또한 ADK는 Tool의 순차적 사용을 지원하며, 하나의 Tool의 output이 다른 Tool의 input으로 사용될 수 있습니다. 이러한 workflow를 구현할 때는 모델이 필요한 단계를 거치도록 안내하기 위해 agent의 instructions 내에서 **의도된 Tool 사용 순서를 설명하는 것이 중요합니다**.

### 예시

다음 예시는 agent가 **instructions에서 function name을 참조하여** Tool을 사용하는 방법을 보여줍니다. 또한 success 또는 error message와 같은 **Tool의 다양한 반환 값을 처리하도록 agent를 안내하는 방법**과 작업을 완료하기 위해 **여러 Tool의 순차적 사용을 조율하는 방법**을 보여줍니다.

=== "Python"

    ```py
    --8<-- "examples/python/snippets/tools/overview/weather_sentiment.py"
    ```

=== "Java"

    ```java
    --8<-- "examples/java/snippets/src/main/java/tools/WeatherSentimentAgentApp.java:full_code"
    ```

## Tool Context

더 고급 시나리오를 위해 ADK는 특별한 매개변수 `tool_context: ToolContext`를 포함하여 Tool function 내에서 추가적인 컨텍스트 정보에 접근할 수 있게 해줍니다. function signature에 이를 포함하면, agent 실행 중 Tool이 호출될 때 ADK가 **자동으로** **ToolContext 클래스의 인스턴스를 제공**합니다.

**ToolContext**는 여러 핵심 정보와 제어 레버에 대한 접근을 제공합니다:

* `state: State`: 현재 session의 state를 읽고 수정합니다. 여기서 수행된 변경사항은 추적되고 지속됩니다.

* `actions: EventActions`: Tool 실행 후 agent의 후속 행동에 영향을 미칩니다 (예: 요약 건너뛰기, 다른 agent로 전송).

* `function_call_id: str`: 이 특정 Tool 호출에 framework가 할당한 고유 식별자입니다. 인증 응답과의 상관관계 및 추적에 유용합니다. 이는 단일 모델 응답 내에서 여러 Tool이 호출될 때도 도움이 될 수 있습니다.

* `function_call_event_id: str`: 이 속성은 현재 Tool 호출을 트리거한 **event**의 고유 식별자를 제공합니다. 추적 및 로깅 목적으로 유용합니다.

* `auth_response: Any`: 이 Tool 호출 전에 인증 flow가 완료된 경우 인증 응답/자격 증명을 포함합니다.

* Services 접근: Artifacts 및 Memory와 같은 구성된 서비스와 상호작용하는 메서드들.

`tool_context` 매개변수를 Tool function docstring에 포함하지 않아야 합니다. `ToolContext`는 LLM이 Tool function을 호출하기로 결정한 *후에* ADK framework에 의해 자동으로 주입되므로, LLM의 의사결정과 관련이 없으며 포함하면 LLM을 혼란스럽게 할 수 있습니다.

### **State 관리**

`tool_context.state` 속성은 현재 session과 연결된 state에 대한 직접적인 읽기 및 쓰기 접근을 제공합니다. 이는 dictionary처럼 동작하지만 모든 수정사항이 deltas로 추적되고 session service에 의해 지속되도록 보장합니다. 이를 통해 Tool이 다양한 상호작용과 agent 단계에 걸쳐 정보를 유지하고 공유할 수 있습니다.

* **State 읽기**: 표준 dictionary 접근 (`tool_context.state['my_key']`) 또는 `.get()` 메서드 (`tool_context.state.get('my_key', default_value)`)를 사용합니다.

* **State 쓰기**: 값을 직접 할당합니다 (`tool_context.state['new_key'] = 'new_value'`). 이러한 변경사항은 결과 event의 state_delta에 기록됩니다.

* **State 접두사**: 표준 state 접두사를 기억하세요:

    * `app:*`: 애플리케이션의 모든 사용자 간에 공유됩니다.

    * `user:*`: 사용자의 모든 session에 걸쳐 현재 사용자에게 특정합니다.

    * (접두사 없음): 현재 session에 특정합니다.

    * `temp:*`: 임시적이며 호출 간에 지속되지 않습니다 (단일 run 호출 내에서 데이터를 전달하는 데 유용하지만 일반적으로 LLM 호출 간에 작동하는 Tool context 내에서는 덜 유용합니다).

=== "Python"

    ```py
    --8<-- "examples/python/snippets/tools/overview/user_preference.py"
    ```

=== "Java"

    ```java
    import com.google.adk.tools.FunctionTool;
    import com.google.adk.tools.ToolContext;

    // Updates a user-specific preference.
    public Map<String, String> updateUserThemePreference(String value, ToolContext toolContext) {
      String userPrefsKey = "user:preferences:theme";
  
      // Get current preferences or initialize if none exist
      String preference = toolContext.state().getOrDefault(userPrefsKey, "").toString();
      if (preference.isEmpty()) {
        preference = value;
      }
  
      // Write the updated dictionary back to the state
      toolContext.state().put("user:preferences", preference);
      System.out.printf("Tool: Updated user preference %s to %s", userPrefsKey, preference);
  
      return Map.of("status", "success", "updated_preference", toolContext.state().get(userPrefsKey).toString());
      // When the LLM calls updateUserThemePreference("dark"):
      // The toolContext.state will be updated, and the change will be part of the
      // resulting tool response event's actions.stateDelta.
    }
    ```

### **Agent Flow 제어**

`tool_context.actions` 속성 (Java에서는 `ToolContext.actions()`)은 **EventActions** 객체를 보유합니다. 이 객체의 속성을 수정하면 Tool이 실행을 완료한 후 agent 또는 framework가 수행할 작업에 영향을 미칠 수 있습니다.

* **`skip_summarization: bool`**: (기본값: False) True로 설정하면 ADK가 일반적으로 Tool의 output을 요약하는 LLM 호출을 건너뛰도록 지시합니다. Tool의 반환 값이 이미 사용자 준비된 message인 경우 유용합니다.

* **`transfer_to_agent: str`**: 다른 agent의 이름으로 설정합니다. framework는 현재 agent의 실행을 중단하고 **대화의 제어를 지정된 agent로 전송**합니다. 이를 통해 Tool이 더 특화된 agent에게 작업을 동적으로 넘겨줄 수 있습니다.

* **`escalate: bool`**: (기본값: False) True로 설정하면 현재 agent가 요청을 처리할 수 없으며 상위 agent(계층 구조에 있는 경우)에게 제어를 넘겨야 함을 신호합니다. LoopAgent에서 하위 agent의 Tool에서 **escalate=True**를 설정하면 loop가 종료됩니다.

#### 예시

=== "Python"

    ```py
    --8<-- "examples/python/snippets/tools/overview/customer_support_agent.py"
    ```

=== "Java"

    ```java
    --8<-- "examples/java/snippets/src/main/java/tools/CustomerSupportAgentApp.java:full_code"
    ```

##### 설명

* 두 개의 agent를 정의합니다: `main_agent`와 `support_agent`. `main_agent`는 초기 접점으로 설계되었습니다.
* `main_agent`에 의해 호출될 때 `check_and_transfer` Tool은 사용자의 쿼리를 검사합니다.
* 쿼리에 "urgent"라는 단어가 포함되어 있으면, Tool은 `tool_context`에 접근하여, 특히 **`tool_context.actions`**에 접근하고 transfer\_to\_agent 속성을 `support_agent`로 설정합니다.
* 이 행동은 framework에게 **대화의 제어를 `support_agent`라는 이름의 agent로 전송**하도록 신호를 보냅니다.
* `main_agent`가 긴급한 쿼리를 처리할 때, `check_and_transfer` Tool이 전송을 트리거합니다. 후속 응답은 이상적으로 `support_agent`에서 나올 것입니다.
* 긴급성이 없는 일반적인 쿼리의 경우, Tool은 전송을 트리거하지 않고 단순히 처리합니다.

이 예시는 Tool이 ToolContext의 EventActions를 통해 다른 특화된 agent에게 제어를 전송하여 대화의 흐름을 동적으로 영향을 미칠 수 있는 방법을 보여줍니다.

### **인증**

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="이 기능은 현재 Python에서 사용 가능합니다. Java 지원은 계획되어 있습니다/ 곧 출시 예정입니다."}

ToolContext는 인증된 API와 상호작용하는 Tool을 위한 메커니즘을 제공합니다. Tool이 인증을 처리해야 하는 경우 다음을 사용할 수 있습니다:

* **`auth_response`**: Tool이 호출되기 전에 framework에 의해 인증이 이미 처리된 경우 자격 증명(예: token)을 포함합니다 (RestApiTool 및 OpenAPI 보안 스키마에서 일반적).

* **`request_credential(auth_config: dict)`**: Tool이 인증이 필요하지만 자격 증명을 사용할 수 없다고 판단하는 경우 이 메서드를 호출합니다. 이는 제공된 auth_config를 기반으로 framework가 인증 flow를 시작하도록 신호를 보냅니다.

* **`get_auth_response()`**: 후속 호출에서 (request_credential이 성공적으로 처리된 후) 사용자가 제공한 자격 증명을 검색하기 위해 이를 호출합니다.

인증 flow, 구성 및 예시에 대한 자세한 설명은 전용 Tool Authentication 문서 페이지를 참조하세요.

### **Context-Aware Data Access 메서드**

이러한 메서드는 구성된 서비스에 의해 관리되는 session 또는 사용자와 연결된 지속적인 데이터와 상호작용하기 위한 편리한 방법을 제공합니다.

* **`list_artifacts()`** (또는 Java에서 **`listArtifacts()`**): artifact_service를 통해 현재 session에 저장된 모든 artifact의 파일명(또는 키) 목록을 반환합니다. Artifact는 일반적으로 사용자가 업로드하거나 Tool/agent가 생성한 파일(이미지, 문서 등)입니다.

* **`load_artifact(filename: str)`**: **artifact_service**에서 파일명으로 특정 artifact를 검색합니다. 선택적으로 버전을 지정할 수 있습니다. 생략하면 최신 버전이 반환됩니다. artifact 데이터와 mime type을 포함하는 `google.genai.types.Part` 객체를 반환하거나, 찾을 수 없으면 None을 반환합니다.

* **`save_artifact(filename: str, artifact: types.Part)`**: artifact_service에 artifact의 새 버전을 저장합니다. 새 버전 번호(0부터 시작)를 반환합니다.

* **`search_memory(query: str)`** ![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="이 기능은 현재 Python에서 사용 가능합니다. Java 지원은 계획되어 있습니다/ 곧 출시 예정입니다."}

       구성된 `memory_service`를 사용하여 사용자의 장기 기억을 쿼리합니다. 이는 과거 상호작용이나 저장된 지식에서 관련 정보를 검색하는 데 유용합니다. **SearchMemoryResponse**의 구조는 특정 memory service 구현에 따라 다르지만 일반적으로 관련 텍스트 스니펫이나 대화 발췌를 포함합니다.

#### 예시

=== "Python"

    ```py
    --8<-- "examples/python/snippets/tools/overview/doc_analysis.py"
    ```

=== "Java"

    ```java
    // Analyzes a document using context from memory.
    // You can also list, load and save artifacts using Callback Context or LoadArtifacts tool.
    public static @NonNull Maybe<ImmutableMap<String, Object>> processDocument(
        @Annotations.Schema(description = "The name of the document to analyze.") String documentName,
        @Annotations.Schema(description = "The query for the analysis.") String analysisQuery,
        ToolContext toolContext) {
  
      // 1. List all available artifacts
      System.out.printf(
          "Listing all available artifacts %s:", toolContext.listArtifacts().blockingGet());
  
      // 2. Load an artifact to memory
      System.out.println("Tool: Attempting to load artifact: " + documentName);
      Part documentPart = toolContext.loadArtifact(documentName, Optional.empty()).blockingGet();
      if (documentPart == null) {
        System.out.println("Tool: Document '" + documentName + "' not found.");
        return Maybe.just(
            ImmutableMap.<String, Object>of(
                "status", "error", "message", "Document '" + documentName + "' not found."));
      }
      String documentText = documentPart.text().orElse("");
      System.out.println(
          "Tool: Loaded document '" + documentName + "' (" + documentText.length() + " chars).");
  
      // 3. Perform analysis (placeholder)
      String analysisResult =
          "Analysis of '"
              + documentName
              + "' regarding '"
              + analysisQuery
              + " [Placeholder Analysis Result]";
      System.out.println("Tool: Performed analysis.");
  
      // 4. Save the analysis result as a new artifact
      Part analysisPart = Part.fromText(analysisResult);
      String newArtifactName = "analysis_" + documentName;
  
      toolContext.saveArtifact(newArtifactName, analysisPart);
  
      return Maybe.just(
          ImmutableMap.<String, Object>builder()
              .put("status", "success")
              .put("analysis_artifact", newArtifactName)
              .build());
    }
    // FunctionTool processDocumentTool =
    //      FunctionTool.create(ToolContextArtifactExample.class, "processDocument");
    // In the Agent, include this function tool.
    // LlmAgent agent = LlmAgent().builder().tools(processDocumentTool).build();
    ```

**ToolContext**를 활용함으로써 개발자는 ADK의 아키텍처와 원활하게 통합되고 agent의 전체적인 능력을 향상시키는 더 정교하고 context-aware한 사용자 정의 Tool을 만들 수 있습니다.

## 효과적인 Tool 함수 정의하기

method 또는 function을 ADK Tool로 사용할 때, 정의하는 방식이 agent가 올바르게 사용할 수 있는 능력에 큰 영향을 미칩니다. Agent의 Large Language Model (LLM)은 목적을 이해하고 올바른 호출을 생성하기 위해 function의 **name**, **parameters (arguments)**, **type hints**, **docstring** / **source code comments**에 크게 의존합니다.

효과적인 Tool 함수를 정의하기 위한 주요 가이드라인은 다음과 같습니다:

* **Function Name:**
    * 행동을 명확히 나타내는 설명적이고 동사-명사 기반의 이름을 사용합니다 (예: `get_weather`, `searchDocuments`, `schedule_meeting`).
    * `run`, `process`, `handle_data`와 같은 일반적인 이름이나 `doStuff`와 같은 지나치게 모호한 이름을 피하세요. 좋은 설명이 있어도 `do_stuff`와 같은 이름은 모델이 언제 이 Tool을 사용해야 하는지, 예를 들어 `cancelFlight`와 비교했을 때 혼란스럽게 할 수 있습니다.
    * LLM은 Tool 선택 중에 function name을 주요 식별자로 사용합니다.

* **Parameters (Arguments):**
    * function은 임의의 수의 매개변수를 가질 수 있습니다.
    * 명확하고 설명적인 이름을 사용합니다 (예: `c` 대신 `city`, `q` 대신 `search_query`).
    * **Python에서 모든 매개변수에 대해 type hints를 제공합니다** (예: `city: str`, `user_id: int`, `items: list[str]`). 이는 ADK가 LLM을 위해 올바른 schema를 생성하는 데 필수적입니다.
    * 모든 매개변수 타입이 **JSON serializable**인지 확인하세요. 모든 Java primitive와 `str`, `int`, `float`, `bool`, `list`, `dict` 및 그 조합과 같은 표준 Python 타입은 일반적으로 안전합니다. 명확한 JSON 표현이 없는 한 복잡한 사용자 정의 class 인스턴스를 직접 매개변수로 사용하는 것을 피하세요.
    * **매개변수에 기본값을 설정하지 마세요**. 예: `def my_func(param1: str = "default")`. 기본값은 function call 생성 중에 기본 모델에 의해 안정적으로 지원되거나 사용되지 않습니다. 모든 필요한 정보는 LLM이 컨텍스트에서 파생하거나 누락된 경우 명시적으로 요청해야 합니다.
    * **`self` / `cls` 자동 처리:** `self` (인스턴스 메서드용) 또는 `cls` (클래스 메서드용)와 같은 암시적 매개변수는 ADK에 의해 자동으로 처리되고 LLM에게 표시되는 schema에서 제외됩니다. LLM이 제공해야 하는 논리적 매개변수에 대해서만 type hints와 설명을 정의하면 됩니다.

* **Return Type:**
    * function의 반환 값은 Python에서는 **dictionary (`dict`)**이어야 하고 Java에서는 **Map**이어야 합니다.
    * function이 non-dictionary 타입(예: string, number, list)을 반환하는 경우, ADK framework는 결과를 모델에 다시 전달하기 전에 `{'result': your_original_return_value}`와 같은 dictionary/Map으로 자동 래핑합니다.
    * dictionary/Map 키와 값을 **LLM이 이해하기 쉽고 설명적으로** 설계하세요. 모델이 다음 단계를 결정하기 위해 이 output을 읽는다는 것을 기억하세요.
    * 의미 있는 키를 포함하세요. 예를 들어, 단순히 `500`과 같은 error code를 반환하는 대신 `{'status': 'error', 'error_message': 'Database connection failed'}`를 반환하세요.
    * 모델을 위해 Tool 실행의 결과를 명확히 나타내기 위해 `status` 키(예: `'success'`, `'error'`, `'pending'`, `'ambiguous'`)를 포함하는 것이 **매우 권장되는 관행**입니다.

* **Docstring / Source Code Comments:**
    * **이것이 중요합니다.** Docstring은 LLM을 위한 설명 정보의 주요 소스입니다.
    * **Tool이 무엇을 *하는지* 명확히 설명하세요.** 목적과 제한사항에 대해 구체적으로 설명하세요.
    * **Tool을 *언제* 사용해야 하는지 설명하세요.** LLM의 의사결정을 안내하기 위해 컨텍스트나 예시 시나리오를 제공하세요.
    * **각 매개변수를 명확히 설명하세요.** LLM이 해당 argument에 대해 제공해야 하는 정보를 설명하세요.
    * 예상되는 `dict` 반환 값의 **구조와 의미**, 특히 다양한 `status` 값과 관련된 데이터 키를 설명하세요.
    * **주입된 ToolContext 매개변수를 설명하지 마세요.** Tool function docstring 설명 내에서 선택적 `tool_context: ToolContext` 매개변수를 언급하는 것을 피하세요. 이는 LLM이 알아야 하는 매개변수가 아니기 때문입니다. ToolContext는 LLM이 호출하기로 결정한 *후에* ADK에 의해 주입됩니다. 

    **좋은 정의의 예시:**

=== "Python"
    
    ```python
    def lookup_order_status(order_id: str) -> dict:
      """고객 주문의 ID를 사용하여 현재 상태를 가져옵니다.

      사용자가 특정 주문의 상태를 명시적으로 요청하고 주문 ID를 제공할 때만
      이 Tool을 사용하세요. 일반적인 문의에는 사용하지 마세요.

      Args:
          order_id: 조회할 주문의 고유 식별자입니다.

      Returns:
          결과를 나타내는 dictionary입니다.
          성공 시, status는 'success'이고 'order' dictionary를 포함합니다.
          실패 시, status는 'error'이고 'error_message'를 포함합니다.
          성공 예시: {'status': 'success', 'order': {'state': 'shipped', 'tracking_number': '1Z9...'}}
          실패 예시: {'status': 'error', 'error_message': 'Order ID not found.'}
      """
      # ... 상태를 가져오는 function 구현 ...
      if status_details := fetch_status_from_backend(order_id):
        return {
            "status": "success",
            "order": {
                "state": status_details.state,
                "tracking_number": status_details.tracking,
            },
        }
      else:
        return {"status": "error", "error_message": f"Order ID {order_id} not found."}

    ```

=== "Java"

    ```java
    /**
     * 지정된 도시의 현재 날씨 보고서를 검색합니다.
     *
     * @param city 날씨 보고서를 검색할 도시입니다.
     * @param toolContext Tool의 컨텍스트입니다.
     * @return 날씨 정보를 포함하는 dictionary입니다.
     */
    public static Map<String, Object> getWeatherReport(String city, ToolContext toolContext) {
        Map<String, Object> response = new HashMap<>();
        if (city.toLowerCase(Locale.ROOT).equals("london")) {
            response.put("status", "success");
            response.put(
                    "report",
                    "The current weather in London is cloudy with a temperature of 18 degrees Celsius and a"
                            + " chance of rain.");
        } else if (city.toLowerCase(Locale.ROOT).equals("paris")) {
            response.put("status", "success");
            response.put("report", "The weather in Paris is sunny with a temperature of 25 degrees Celsius.");
        } else {
            response.put("status", "error");
            response.put("error_message", String.format("Weather information for '%s' is not available.", city));
        }
        return response;
    }
    ```

* **단순성과 집중:**
    * **Tool을 집중적으로 유지하세요:** 각 Tool은 이상적으로 하나의 잘 정의된 작업을 수행해야 합니다.
    * **적은 매개변수가 더 좋습니다:** 모델은 일반적으로 많은 선택적이거나 복잡한 매개변수보다는 적고 명확하게 정의된 매개변수를 가진 Tool을 더 안정적으로 처리합니다.
    * **단순한 데이터 타입을 사용하세요:** 가능한 경우 복잡한 사용자 정의 클래스나 깊게 중첩된 구조보다는 기본 타입(**Python**에서는 `str`, `int`, `bool`, `float`, `List[str]`, **Java**에서는 `int`, `byte`, `short`, `long`, `float`, `double`, `boolean`, `char`)을 매개변수로 선호하세요.
    * **복잡한 작업을 분해하세요:** 여러 개의 구별되는 논리적 단계를 수행하는 function을 더 작고 집중된 Tool로 분해하세요. 예를 들어, 단일 `update_user_profile(profile: ProfileObject)` Tool 대신 `update_user_name(name: str)`, `update_user_address(address: str)`, `update_user_preferences(preferences: list[str])`와 같은 별도의 Tool을 고려하세요. 이렇게 하면 LLM이 올바른 기능을 선택하고 사용하기가 더 쉬워집니다.

이러한 가이드라인을 준수함으로써 LLM이 사용자 정의 function Tool을 효과적으로 활용하는 데 필요한 명확성과 구조를 제공하여 더 능력 있고 안정적인 agent 동작을 이끌어낼 수 있습니다.

## Toolsets: Tool 그룹화 및 동적 제공 ![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="이 기능은 현재 Python에서 사용 가능합니다. Java 지원은 계획되어 있습니다/ 곧 출시 예정입니다."}

개별 Tool을 넘어서, ADK는 `BaseToolset` 인터페이스(`google.adk.tools.base_toolset`에 정의됨)를 통해 **Toolset** 개념을 도입합니다. Toolset을 통해 `BaseTool` 인스턴스의 컬렉션을 관리하고 종종 동적으로 agent에게 제공할 수 있습니다.

이 접근법은 다음과 같은 경우에 유용합니다:

*   **관련 Tool 구성:** 공통 목적을 제공하는 Tool들을 그룹화합니다 (예: 모든 수학 연산용 Tool, 또는 특정 API와 상호작용하는 모든 Tool).
*   **동적 Tool 가용성:** 현재 컨텍스트(예: 사용자 권한, session state, 또는 기타 런타임 조건)에 따라 agent가 다른 Tool을 사용할 수 있도록 합니다. Toolset의 `get_tools` 메서드는 어떤 Tool을 노출할지 결정할 수 있습니다.
*   **외부 Tool 제공자 통합:** Toolset은 OpenAPI 사양이나 MCP 서버와 같은 외부 시스템에서 오는 Tool을 ADK 호환 `BaseTool` 객체로 변환하는 어댑터 역할을 할 수 있습니다.

### `BaseToolset` 인터페이스

ADK에서 Toolset 역할을 하는 모든 클래스는 `BaseToolset` 추상 기본 클래스를 구현해야 합니다. 이 인터페이스는 주로 두 가지 메서드를 정의합니다:

*   **`async def get_tools(...) -> list[BaseTool]:`**
    이것이 Toolset의 핵심 메서드입니다. ADK agent가 사용 가능한 Tool을 알아야 할 때, `tools` 목록에 제공된 각 `BaseToolset` 인스턴스에서 `get_tools()`를 호출합니다.
    *   선택적 `readonly_context` (`ReadonlyContext`의 인스턴스)를 받습니다. 이 컨텍스트는 현재 session state (`readonly_context.state`), agent 이름, 호출 ID와 같은 정보에 대한 읽기 전용 접근을 제공합니다. Toolset은 이 컨텍스트를 사용하여 동적으로 어떤 Tool을 반환할지 결정할 수 있습니다.
    *   `BaseTool` 인스턴스(예: `FunctionTool`, `RestApiTool`)의 `list`를 **반환해야 합니다**.

*   **`async def close(self) -> None:`**
    이 비동기 메서드는 Toolset이 더 이상 필요하지 않을 때 ADK framework에 의해 호출됩니다. 예를 들어, agent 서버가 종료되거나 `Runner`가 닫힐 때입니다. 네트워크 연결 닫기, 파일 핸들 해제, 또는 Toolset이 관리하는 기타 리소스 정리와 같은 필요한 정리를 수행하기 위해 이 메서드를 구현하세요.

### Agent와 함께 Toolsets 사용하기

개별 `BaseTool` 인스턴스와 함께 `LlmAgent`의 `tools` 목록에 `BaseToolset` 구현의 인스턴스를 직접 포함할 수 있습니다.

Agent가 초기화되거나 사용 가능한 기능을 결정해야 할 때, ADK framework는 `tools` 목록을 반복합니다:

*   항목이 `BaseTool` 인스턴스인 경우, 직접 사용됩니다.
*   항목이 `BaseToolset` 인스턴스인 경우, `get_tools()` 메서드가 호출되고(현재 `ReadonlyContext`와 함께), 반환된 `BaseTool` 목록이 agent의 사용 가능한 Tool에 추가됩니다.

### 예시: 간단한 수학 Toolset

간단한 산술 연산을 제공하는 Toolset의 기본 예시를 만들어보겠습니다.

```py
--8<-- "examples/python/snippets/tools/overview/toolset_example.py:init"
```

이 예시에서:

*   `SimpleMathToolset`은 `BaseToolset`을 구현하고 `get_tools()` 메서드가 `add_numbers`와 `subtract_numbers`에 대한 `FunctionTool` 인스턴스를 반환합니다. 또한 접두사를 사용하여 이름을 사용자 정의합니다.
*   `calculator_agent`는 개별 `greet_tool`과 `SimpleMathToolset`의 인스턴스 모두로 구성됩니다.
*   `calculator_agent`가 실행될 때, ADK는 `math_toolset_instance.get_tools()`를 호출합니다. 그러면 agent의 LLM이 사용자 요청을 처리하기 위해 `greet_user`, `calculator_add_numbers`, `calculator_subtract_numbers`에 접근할 수 있게 됩니다.
*   `add_numbers` Tool은 `tool_context.state`에 쓰는 것을 보여주며, agent의 instruction은 이 state를 읽는 것을 언급합니다.
*   `close()` 메서드는 Toolset이 보유한 모든 리소스가 해제되도록 호출됩니다.

Toolsets는 ADK agent에게 Tool 컬렉션을 구성하고, 관리하고, 동적으로 제공하는 강력한 방법을 제공하여 더 모듈화되고 유지보수 가능하며 적응 가능한 agentic 애플리케이션으로 이끕니다.
