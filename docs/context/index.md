# Context

## 요약

ADK의 **Context**는 특정 작업 중에 agent와 도구가 사용할 수 있는 중요한 정보 묶음입니다. 현재 작업이나 대화 턴을 효과적으로 처리하는 데 필요한 필수 배경 지식과 리소스로 생각하면 됩니다.

**주요 역할:**
- **상태 유지:** 대화의 여러 단계에 걸쳐 세부사항 기억 (사용자 선호도, 이전 계산, 쇼핑 카트 항목 등)
- **데이터 전달:** 한 단계에서 발견되거나 생성된 정보를 후속 단계와 공유
- **서비스 접근:** 프레임워크 기능과 상호작용 (Artifact Storage, Memory, Authentication)
- **식별 및 추적:** 현재 실행 중인 agent와 요청-응답 주기 고유 식별
- **도구별 액션:** 인증 요청, 메모리 검색 등 특수 작업 지원

**Context 유형:**
- `InvocationContext`: 전체 호출 상태에 대한 포괄적 접근
- `ReadonlyContext`: 읽기 전용 기본 정보 접근
- `CallbackContext`: 콜백에서 상태 수정 및 artifact 상호작용
- `ToolContext`: 도구 실행을 위한 특수 메서드 (인증, 메모리 검색 등)

**핵심 기능:**
- Session state 관리 (`context.state`)
- Artifact 저장/로드 (`save_artifact`, `load_artifact`)
- 도구 인증 처리 (`request_credential`, `get_auth_response`)
- 메모리 검색 (`search_memory`)
- 이벤트 액션 신호 (`actions` 속성)

---

## Context란 무엇인가

Agent Development Kit (ADK)에서 "context"는 특정 작업 중에 agent와 도구가 사용할 수 있는 중요한 정보 묶음을 의미합니다. 현재 작업이나 대화 턴을 효과적으로 처리하는 데 필요한 필수 배경 지식과 리소스로 생각하면 됩니다.

Agent는 종종 최신 사용자 메시지 외에도 더 많은 것이 필요합니다. Context는 다음과 같은 기능을 가능하게 하기 때문에 필수적입니다:

1. **상태 유지:** 대화의 여러 단계에 걸쳐 세부사항을 기억하는 것 (예: 사용자 선호도, 이전 계산, 쇼핑 카트의 항목). 이는 주로 **session state**를 통해 관리됩니다.
2. **데이터 전달:** 한 단계(LLM 호출이나 도구 실행과 같은)에서 발견되거나 생성된 정보를 후속 단계와 공유하는 것. 여기서도 session state가 핵심입니다.
3. **서비스 접근:** 다음과 같은 프레임워크 기능과 상호작용:
    * **Artifact Storage:** 세션과 연관된 파일이나 데이터 blob(PDF, 이미지, 설정 파일과 같은)을 저장하거나 로드.
    * **Memory:** 과거 상호작용이나 사용자와 연결된 외부 지식 소스에서 관련 정보를 검색.
    * **Authentication:** 도구가 외부 API에 안전하게 접근하는 데 필요한 자격 증명을 요청하고 검색.
4. **식별 및 추적:** 현재 실행 중인 agent(`agent.name`)를 알고 현재 요청-응답 주기(`invocation_id`)를 고유하게 식별하여 로깅과 디버깅에 사용.
5. **도구별 액션:** 인증 요청이나 메모리 검색과 같은 도구 내에서의 특수 작업을 가능하게 하는 것. 이는 현재 상호작용의 세부사항에 대한 접근이 필요합니다.


단일하고 완전한 사용자-요청-최종-응답 주기(호출)에 대한 모든 이 정보를 함께 보관하는 중심 부분은 `InvocationContext`입니다. 그러나 일반적으로 이 객체를 직접 생성하거나 관리하지는 않습니다. ADK 프레임워크는 호출이 시작될 때(예: `runner.run_async`를 통해) 이를 생성하고 관련 컨텍스트 정보를 agent 코드, 콜백, 도구에 암시적으로 전달합니다.

    ```python
    # 개념적 의사코드: 프레임워크가 context를 제공하는 방법 (내부 로직)
    
    # runner = Runner(agent=my_root_agent, session_service=..., artifact_service=...)
    # user_message = types.Content(...)
    # session = session_service.get_session(...) # 또는 새로 생성
    
    # --- runner.run_async(...) 내부 ---
    # 1. 프레임워크가 이 특정 실행을 위한 메인 context 생성
    # invocation_context = InvocationContext(
    #     invocation_id="unique-id-for-this-run",
    #     session=session,
    #     user_content=user_message,
    #     agent=my_root_agent, # 시작 agent
    #     session_service=session_service,
    #     artifact_service=artifact_service,
    #     memory_service=memory_service,
    #     # ... 기타 필요한 필드들 ...
    # )
    #
    # 2. 프레임워크가 agent의 run 메서드를 호출하여 context를 암시적으로 전달
    #    (agent의 메서드 시그니처가 이를 받을 것입니다, 예: runAsyncImpl(InvocationContext invocationContext))
    # await my_root_agent.run_async(invocation_context)
    #   --- 내부 로직 끝 ---
    #
    # 개발자로서, 메서드 인수에서 제공되는 context 객체들과 작업합니다.
    ```

=== "Java"

    ```java
    /* 개념적 의사코드: 프레임워크가 context를 제공하는 방법 (내부 로직) */
    InMemoryRunner runner = new InMemoryRunner(agent);
    Session session = runner
        .sessionService()
        .createSession(runner.appName(), USER_ID, initialState, SESSION_ID )
        .blockingGet();

    try (Scanner scanner = new Scanner(System.in, StandardCharsets.UTF_8)) {
      while (true) {
        System.out.print("\nYou > ");
      }
      String userInput = scanner.nextLine();
      if ("quit".equalsIgnoreCase(userInput)) {
        break;
      }
      Content userMsg = Content.fromParts(Part.fromText(userInput));
      Flowable<Event> events = runner.runAsync(session.userId(), session.id(), userMsg);
      System.out.print("\nAgent > ");
      events.blockingForEach(event -> System.out.print(event.stringifyContent()));
    }
    ```

## 다양한 Context 유형

`InvocationContext`가 포괄적인 내부 컨테이너 역할을 하는 동안, ADK는 특정 상황에 맞춤화된 특수화된 context 객체들을 제공합니다. 이는 어디서나 내부 context의 전체 복잡성을 처리할 필요 없이 현재 작업에 적합한 도구와 권한을 갖도록 보장합니다. 다음과 같은 다양한 "맛"들을 만나게 될 것입니다:

1.  **`InvocationContext`**
    *   **사용 위치:** agent의 핵심 구현 메서드(`_run_async_impl`, `_run_live_impl`) 내에서 `ctx` 인수로 직접 수신됩니다.
    *   **목적:** 현재 호출의 *전체* 상태에 대한 접근을 제공합니다. 이것이 가장 포괄적인 context 객체입니다.
    *   **핵심 내용:** `session`(상태와 이벤트 포함), 현재 `agent` 인스턴스, `invocation_id`, 초기 `user_content`, 구성된 서비스들(`artifact_service`, `memory_service`, `session_service`)에 대한 참조, 그리고 live/streaming 모드와 관련된 필드들에 대한 직접 접근.
    *   **사용 사례:** 주로 agent의 핵심 로직이 전체 세션이나 서비스에 직접 접근해야 할 때 사용되지만, 종종 상태와 artifact 상호작용은 자체 context를 사용하는 콜백/도구에 위임됩니다. 또한 호출 자체를 제어하는 데도 사용됩니다 (예: `ctx.end_invocation = True` 설정).

            ```python
        # 의사코드: InvocationContext를 수신하는 Agent 구현
        from google.adk.agents import BaseAgent
        from google.adk.agents.invocation_context import InvocationContext
        from google.adk.events import Event
        from typing import AsyncGenerator
    
        class MyAgent(BaseAgent):
            async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
                # 직접 접근 예시
                agent_name = ctx.agent.name
                session_id = ctx.session.id
                print(f"Agent {agent_name} running in session {session_id} for invocation {ctx.invocation_id}")
                # ... ctx를 사용한 agent 로직 ...
                yield # ... event ...
        ```
    
    === "Java"
    
        ```java
        // 의사코드: InvocationContext를 수신하는 Agent 구현
        import com.google.adk.agents.BaseAgent;
        import com.google.adk.agents.InvocationContext;
        
            LlmAgent root_agent =
                LlmAgent.builder()
                    .model("gemini-***")
                    .name("sample_agent")
                    .description("Answers user questions.")
                    .instruction(
                        """
                        provide instruction for the agent here.
                        """
                    )
                    .tools(sampleTool)
                    .outputKey("YOUR_KEY")
                    .build();
    
            ConcurrentMap<String, Object> initialState = new ConcurrentHashMap<>();
            initialState.put("YOUR_KEY", "");
          
            InMemoryRunner runner = new InMemoryRunner(agent);
            Session session =
                  runner
                      .sessionService()
                      .createSession(runner.appName(), USER_ID, initialState, SESSION_ID )
                      .blockingGet();
    
           try (Scanner scanner = new Scanner(System.in, StandardCharsets.UTF_8)) {
                while (true) {
                  System.out.print("\nYou > ");
                  String userInput = scanner.nextLine();
        
                  if ("quit".equalsIgnoreCase(userInput)) {
                    break;
                  }
                  
                  Content userMsg = Content.fromParts(Part.fromText(userInput));
                  Flowable<Event> events = 
                          runner.runAsync(session.userId(), session.id(), userMsg);
        
                  System.out.print("\nAgent > ");
                  events.blockingForEach(event -> 
                          System.out.print(event.stringifyContent()));
              }
        
            protected Flowable<Event> runAsyncImpl(InvocationContext invocationContext) {
                // 직접 접근 예시
                String agentName = invocationContext.agent.name
                String sessionId = invocationContext.session.id
                String invocationId = invocationContext.invocationId
                System.out.println("Agent " + agent_name + " running in session " + session_id + " for invocation " + invocationId)
                // ... ctx를 사용한 agent 로직 ...
            }
        ```

2.  **`ReadonlyContext`**
    *   **사용 위치:** 기본 정보에 대한 읽기 전용 접근만 필요하고 변경이 금지된 시나리오에서 제공됩니다 (예: `InstructionProvider` 함수). 또한 다른 context들의 기본 클래스이기도 합니다.
    *   **목적:** 기본적인 컨텍스트 세부사항의 안전하고 읽기 전용 뷰를 제공합니다.
    *   **핵심 내용:** `invocation_id`, `agent_name`, 그리고 현재 `state`의 읽기 전용 *뷰*.

    === "Python"
    
        ```python
        # 의사코드: ReadonlyContext를 수신하는 Instruction provider
        from google.adk.agents.readonly_context import ReadonlyContext
    
        def my_instruction_provider(context: ReadonlyContext) -> str:
            # 읽기 전용 접근 예시
            user_tier = context.state().get("user_tier", "standard") # 상태를 읽을 수 있음
            # context.state['new_key'] = 'value' # 이것은 일반적으로 오류를 발생시키거나 효과가 없을 것입니다
            return f"Process the request for a {user_tier} user."
        ```
    
    === "Java"
    
        ```java
        // 의사코드: ReadonlyContext를 수신하는 Instruction provider
        import com.google.adk.agents.ReadonlyContext;
    
        public String myInstructionProvider(ReadonlyContext context){
            // 읽기 전용 접근 예시
            String userTier = context.state().get("user_tier", "standard");
            context.state().put('new_key', 'value'); // 이것은 일반적으로 오류를 발생시킬 것입니다
            return "Process the request for a " + userTier + " user."
        }
        ```
    
3.  **`CallbackContext`**
    *   **사용 위치:** agent 생명주기 콜백(`before_agent_callback`, `after_agent_callback`)과 모델 상호작용 콜백(`before_model_callback`, `after_model_callback`)에 `callback_context`로 전달됩니다.
    *   **목적:** 상태 검사 및 수정, artifact와 상호작용, 호출 세부사항에 접근하는 것을 *특히 콜백 내에서* 용이하게 합니다.
    *   **핵심 기능 (`ReadonlyContext`에 추가):**
        *   **가변 `state` 속성:** 세션 상태를 읽고 쓸 수 있게 합니다. 여기서 만든 변경사항(`callback_context.state['key'] = value`)은 추적되고 콜백 후 프레임워크에 의해 생성된 이벤트와 연관됩니다.
        *   **Artifact 메서드:** 구성된 `artifact_service`와 상호작용하기 위한 `load_artifact(filename)` 및 `save_artifact(filename, part)` 메서드.
        *   직접 `user_content` 접근.

            ```python
        # 의사코드: CallbackContext를 수신하는 콜백
        from google.adk.agents.callback_context import CallbackContext
        from google.adk.models import LlmRequest
        from google.genai import types
        from typing import Optional
    
        def my_before_model_cb(callback_context: CallbackContext, request: LlmRequest) -> Optional[types.Content]:
            # 읽기/쓰기 상태 예시
            call_count = callback_context.state.get("model_calls", 0)
            callback_context.state["model_calls"] = call_count + 1 # 상태 수정
    
            # 선택적으로 artifact 로드
            # config_part = callback_context.load_artifact("model_config.json")
            print(f"Preparing model call #{call_count + 1} for invocation {callback_context.invocation_id}")
            return None # 모델 호출 진행 허용
        ```
    
    === "Java"
    
        ```java
        // 의사코드: CallbackContext를 수신하는 콜백
        import com.google.adk.agents.CallbackContext;
        import com.google.adk.models.LlmRequest;
        import com.google.genai.types.Content;
        import java.util.Optional;
    
        public Maybe<LlmResponse> myBeforeModelCb(CallbackContext callbackContext, LlmRequest request){
            // 읽기/쓰기 상태 예시
            callCount = callbackContext.state().get("model_calls", 0)
            callbackContext.state().put("model_calls") = callCount + 1 # 상태 수정
    
            // 선택적으로 artifact 로드
            // Maybe<Part> configPart = callbackContext.loadArtifact("model_config.json");
            System.out.println("Preparing model call " + callCount + 1);
            return Maybe.empty(); // 모델 호출 진행 허용
        }
        ```

4.  **`ToolContext`**
    *   **사용 위치:** `FunctionTool`을 지원하는 함수들과 도구 실행 콜백(`before_tool_callback`, `after_tool_callback`)에 `tool_context`로 전달됩니다.
    *   **목적:** `CallbackContext`가 하는 모든 것을 제공하고, 인증 처리, 메모리 검색, artifact 나열과 같은 도구 실행에 필수적인 특수 메서드들을 추가로 제공합니다.
    *   **핵심 기능 (`CallbackContext`에 추가):**
        *   **인증 메서드:** 인증 플로우를 트리거하는 `request_credential(auth_config)`와 사용자/시스템이 제공한 자격 증명을 검색하는 `get_auth_response(auth_config)`.
        *   **Artifact 나열:** 세션에서 사용 가능한 artifact를 발견하는 `list_artifacts()`.
        *   **메모리 검색:** 구성된 `memory_service`를 쿼리하는 `search_memory(query)`.
        *   **`function_call_id` 속성:** 이 도구 실행을 트리거한 LLM의 특정 function call을 식별하며, 인증 요청이나 응답을 올바르게 다시 연결하는 데 중요합니다.
        *   **`actions` 속성:** 이 단계에 대한 `EventActions` 객체에 직접 접근하여 도구가 상태 변경, 인증 요청 등을 신호할 수 있게 합니다.

            ```python
        # 의사코드: ToolContext를 수신하는 도구 함수
        from google.adk.tools import ToolContext
        from typing import Dict, Any
    
        # 이 함수가 FunctionTool로 래핑된다고 가정
        def search_external_api(query: str, tool_context: ToolContext) -> Dict[str, Any]:
            api_key = tool_context.state.get("api_key")
            if not api_key:
                # 필요한 인증 설정 정의
                # auth_config = AuthConfig(...)
                # tool_context.request_credential(auth_config) # 자격 증명 요청
                # 'actions' 속성을 사용하여 인증 요청이 이루어졌음을 신호
                # tool_context.actions.requested_auth_configs[tool_context.function_call_id] = auth_config
                return {"status": "Auth Required"}
    
            # API 키 사용...
            print(f"Tool executing for query '{query}' using API key. Invocation: {tool_context.invocation_id}")
    
            # 선택적으로 메모리 검색이나 artifact 나열
            # relevant_docs = tool_context.search_memory(f"info related to {query}")
            # available_files = tool_context.list_artifacts()
    
            return {"result": f"Data for {query} fetched."}
        ```
    
    === "Java"
    
        ```java
        // 의사코드: ToolContext를 수신하는 도구 함수
        import com.google.adk.tools.ToolContext;
        import java.util.HashMap;
        import java.util.Map;
    
        // 이 함수가 FunctionTool로 래핑된다고 가정
        public Map<String, Object> searchExternalApi(String query, ToolContext toolContext){
            String apiKey = toolContext.state.get("api_key");
            if(apiKey.isEmpty()){
                // 필요한 인증 설정 정의
                // authConfig = AuthConfig(...);
                // toolContext.requestCredential(authConfig); # 자격 증명 요청
                // 'actions' 속성을 사용하여 인증 요청이 이루어졌음을 신호
                ...
                return Map.of("status", "Auth Required");
    
            // API 키 사용...
            System.out.println("Tool executing for query " + query + " using API key. ");
    
            // 선택적으로 artifact 나열
            // Single<List<String>> availableFiles = toolContext.listArtifacts();
    
            return Map.of("result", "Data for " + query + " fetched");
        }
        ```

이러한 다양한 context 객체들과 언제 사용해야 하는지 이해하는 것이 상태 관리, 서비스 접근, ADK 애플리케이션의 흐름 제어를 효과적으로 수행하는 핵심입니다. 다음 섹션에서는 이러한 context들을 사용하여 수행할 수 있는 일반적인 작업들에 대해 자세히 설명합니다.


## Context를 사용한 일반적인 작업

이제 다양한 context 객체들을 이해했으니, agent와 도구를 구축할 때 이를 사용하여 일반적인 작업을 수행하는 방법에 집중해보겠습니다.

### 정보 접근

context 내에 저장된 정보를 읽는 것이 자주 필요할 것입니다.

*   **세션 상태 읽기:** 이전 단계에서 저장된 데이터나 사용자/앱 수준 설정에 접근합니다. `state` 속성에 딕셔너리와 같은 접근을 사용하세요.

    === "Python"
    
        ```python
        # 의사코드: 도구 함수에서
        from google.adk.tools import ToolContext
    
        def my_tool(tool_context: ToolContext, **kwargs):
            user_pref = tool_context.state.get("user_display_preference", "default_mode")
            api_endpoint = tool_context.state.get("app:api_endpoint") # 앱 수준 상태 읽기
    
            if user_pref == "dark_mode":
                # ... 다크 모드 로직 적용 ...
                pass
            print(f"Using API endpoint: {api_endpoint}")
            # ... 나머지 도구 로직 ...
    
        # 의사코드: 콜백 함수에서
        from google.adk.agents.callback_context import CallbackContext
    
        def my_callback(callback_context: CallbackContext, **kwargs):
            last_tool_result = callback_context.state.get("temp:last_api_result") # 임시 상태 읽기
            if last_tool_result:
                print(f"Found temporary result from last tool: {last_tool_result}")
            # ... 콜백 로직 ...
        ```
    
    === "Java"
    
        ```java
        // Pseudocode: In a Tool function
        import com.google.adk.tools.ToolContext;
    
        public void myTool(ToolContext toolContext){
           String userPref = toolContext.state().get("user_display_preference");
           String apiEndpoint = toolContext.state().get("app:api_endpoint"); // Read app-level state
           if(userPref.equals("dark_mode")){
                // ... apply dark mode logic ...
                pass
            }
           System.out.println("Using API endpoint: " + api_endpoint);
           // ... rest of tool logic ...
        }
    
    
        // Pseudocode: In a Callback function
        import com.google.adk.agents.CallbackContext;
    
            public void myCallback(CallbackContext callbackContext){
                String lastToolResult = (String) callbackContext.state().get("temp:last_api_result"); // Read temporary state
            }
            if(!(lastToolResult.isEmpty())){
                System.out.println("Found temporary result from last tool: " + lastToolResult);
            }
            // ... callback logic ...
        ```

*   **현재 식별자 가져오기:** 현재 작업을 기반으로 한 로깅이나 사용자 정의 로직에 유용합니다.

    === "Python"
    
        ```python
        # 의사코드: 모든 context에서 (ToolContext 표시)
        from google.adk.tools import ToolContext
    
        def log_tool_usage(tool_context: ToolContext, **kwargs):
            agent_name = tool_context.agent_name
            inv_id = tool_context.invocation_id
            func_call_id = getattr(tool_context, 'function_call_id', 'N/A') # ToolContext에 특화됨
    
            print(f"Log: Invocation={inv_id}, Agent={agent_name}, FunctionCallID={func_call_id} - Tool Executed.")
        ```
    
    === "Java"
    
        ```java
        // 의사코드: 모든 context에서 (ToolContext 표시)
         import com.google.adk.tools.ToolContext;
    
         public void logToolUsage(ToolContext toolContext){
                    String agentName = toolContext.agentName;
                    String invId = toolContext.invocationId;
                    String functionCallId = toolContext.functionCallId().get(); // ToolContext에 특화됨
                    System.out.println("Log: Invocation= " + invId &+ " Agent= " + agentName);
                }
        ```

*   **초기 사용자 입력에 접근:** 현재 호출을 시작한 메시지를 다시 참조합니다.

    === "Python"
    
        ```python
        # 의사코드: 콜백에서
        from google.adk.agents.callback_context import CallbackContext
    
        def check_initial_intent(callback_context: CallbackContext, **kwargs):
            initial_text = "N/A"
            if callback_context.user_content and callback_context.user_content.parts:
                initial_text = callback_context.user_content.parts[0].text or "Non-text input"
    
            print(f"This invocation started with user input: '{initial_text}'")
    
        # 의사코드: Agent의 _run_async_impl에서
        # async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        #     if ctx.user_content and ctx.user_content.parts:
        #         initial_text = ctx.user_content.parts[0].text
        #         print(f"Agent logic remembering initial query: {initial_text}")
        #     ...
        ```
    
    === "Java"
    
        ```java
        // 의사코드: 콜백에서
        import com.google.adk.agents.CallbackContext;
    
        public void checkInitialIntent(CallbackContext callbackContext){
            String initialText = "N/A";
            if((!(callbackContext.userContent().isEmpty())) && (!(callbackContext.userContent().parts.isEmpty()))){
                initialText = cbx.userContent().get().parts().get().get(0).text().get();
                ...
                System.out.println("This invocation started with user input: " + initialText)
            }
        }
        ```
    
### 상태 관리

상태는 메모리와 데이터 흐름에 중요합니다. `CallbackContext`나 `ToolContext`를 사용하여 상태를 수정할 때, 변경사항은 프레임워크에 의해 자동으로 추적되고 지속됩니다.

*   **작동 방식:** `callback_context.state['my_key'] = my_value` 또는 `tool_context.state['my_key'] = my_value`에 쓰는 것은 이 변경사항을 현재 단계의 이벤트와 연관된 `EventActions.state_delta`에 추가합니다. 그런 다음 `SessionService`가 이벤트를 지속할 때 이러한 델타를 적용합니다.

*  **도구 간 데이터 전달**

        ```python
        # 의사코드: 도구 1 - 사용자 ID 가져오기
        from google.adk.tools import ToolContext
        import uuid
    
        def get_user_profile(tool_context: ToolContext) -> dict:
            user_id = str(uuid.uuid4()) # ID 가져오기 시뮬레이션
            # 다음 도구를 위해 ID를 상태에 저장
            tool_context.state["temp:current_user_id"] = user_id
            return {"profile_status": "ID generated"}
    
        # 의사코드: 도구 2 - 상태에서 사용자 ID 사용
        def get_user_orders(tool_context: ToolContext) -> dict:
            user_id = tool_context.state.get("temp:current_user_id")
            if not user_id:
                return {"error": "User ID not found in state"}
    
            print(f"Fetching orders for user ID: {user_id}")
            # ... user_id를 사용하여 주문을 가져오는 로직 ...
            return {"orders": ["order123", "order456"]}
        ```

    === "Java"

        ```java
        // 의사코드: 도구 1 - 사용자 ID 가져오기
        import com.google.adk.tools.ToolContext;
        import java.util.UUID;
    
        public Map<String, String> getUserProfile(ToolContext toolContext){
            String userId = UUID.randomUUID().toString();
            // 다음 도구를 위해 ID를 상태에 저장
            toolContext.state().put("temp:current_user_id", user_id);
            return Map.of("profile_status", "ID generated");
        }
    
        // 의사코드: 도구 2 - 상태에서 사용자 ID 사용
        public  Map<String, String> getUserOrders(ToolContext toolContext){
            String userId = toolContext.state().get("temp:current_user_id");
            if(userId.isEmpty()){
                return Map.of("error", "User ID not found in state");
            }
            System.out.println("Fetching orders for user id: " + userId);
             // ... user_id를 사용하여 주문을 가져오는 로직 ...
            return Map.of("orders", "order123");
        }
        ```

*   **사용자 선호도 업데이트:**

    === "Python"
    
        ```python
        # 의사코드: 도구나 콜백이 선호도 식별
        from google.adk.tools import ToolContext # 또는 CallbackContext
    
        def set_user_preference(tool_context: ToolContext, preference: str, value: str) -> dict:
            # 사용자 수준 상태에 'user:' 접두사 사용 (지속적인 SessionService 사용 시)
            state_key = f"user:{preference}"
            tool_context.state[state_key] = value
            print(f"Set user preference '{preference}' to '{value}'")
            return {"status": "Preference updated"}
        ```
    
    === "Java"
    
        ```java
        // 의사코드: 도구나 콜백이 선호도 식별
        import com.google.adk.tools.ToolContext; // 또는 CallbackContext
    
        public Map<String, String> setUserPreference(ToolContext toolContext, String preference, String value){
            // 사용자 수준 상태에 'user:' 접두사 사용 (지속적인 SessionService 사용 시)
            String stateKey = "user:" + preference;
            toolContext.state().put(stateKey, value);
            System.out.println("Set user preference '" + preference + "' to '" + value + "'");
            return Map.of("status", "Preference updated");
        }
        ```

*   **상태 접두사:** 기본 상태는 세션별이지만, `app:`과 `user:`와 같은 접두사는 지속적인 `SessionService` 구현(`DatabaseSessionService`나 `VertexAiSessionService`와 같은)과 함께 사용하여 더 넓은 범위(앱 전체 또는 세션에 걸친 사용자 전체)를 나타낼 수 있습니다. `temp:`는 현재 호출 내에서만 관련된 데이터를 나타낼 수 있습니다.

### Artifact 작업

세션과 연관된 파일이나 큰 데이터 blob을 처리하기 위해 artifact를 사용하세요. 일반적인 사용 사례: 업로드된 문서 처리.

*   **문서 요약기 예시 플로우:**

    1.  **참조 수집 (예: 설정 도구나 콜백에서):** 문서의 *전체 내용*이 아닌 *경로나 URI*를 artifact로 저장합니다.

        === "Python"
    
               ```python
               # 의사코드: 콜백이나 초기 도구에서
               from google.adk.agents.callback_context import CallbackContext # 또는 ToolContext
               from google.genai import types
                
               def save_document_reference(context: CallbackContext, file_path: str) -> None:
                   # file_path가 "gs://my-bucket/docs/report.pdf" 또는 "/local/path/to/report.pdf"와 같은 것이라고 가정
                   try:
                       # 경로/URI 텍스트를 포함하는 Part 생성
                       artifact_part = types.Part(text=file_path)
                       version = context.save_artifact("document_to_summarize.txt", artifact_part)
                       print(f"Saved document reference '{file_path}' as artifact version {version}")
                       # 다른 도구에서 필요할 경우 상태에 파일명 저장
                       context.state["temp:doc_artifact_name"] = "document_to_summarize.txt"
                   except ValueError as e:
                       print(f"Error saving artifact: {e}") # 예: Artifact 서비스가 구성되지 않음
                   except Exception as e:
                       print(f"Unexpected error saving artifact reference: {e}")
                
               # 사용 예시:
               # save_document_reference(callback_context, "gs://my-bucket/docs/report.pdf")
               ```
    
        === "Java"
    
               ```java
               // 의사코드: 콜백이나 초기 도구에서
               import com.google.adk.agents.CallbackContext;
               import com.google.genai.types.Content;
               import com.google.genai.types.Part;
                
                
               pubic void saveDocumentReference(CallbackContext context, String filePath){
                   // file_path가 "gs://my-bucket/docs/report.pdf" 또는 "/local/path/to/report.pdf"와 같은 것이라고 가정
                   try{
                       // 경로/URI 텍스트를 포함하는 Part 생성
                       Part artifactPart = types.Part(filePath)
                       Optional<Integer> version = context.saveArtifact("document_to_summarize.txt", artifactPart)
                       System.out.println("Saved document reference" + filePath + " as artifact version " + version);
                       // 다른 도구에서 필요할 경우 상태에 파일명 저장
                       context.state().put("temp:doc_artifact_name", "document_to_summarize.txt");
                   } catch(Exception e){
                       System.out.println("Unexpected error saving artifact reference: " + e);
                   }
               }
                    
               // 사용 예시:
               // saveDocumentReference(context, "gs://my-bucket/docs/report.pdf")
               ```

    2.  **요약기 도구:** artifact를 로드하여 경로/URI를 가져오고, 적절한 라이브러리를 사용하여 실제 문서 내용을 읽고, 요약하고, 결과를 반환합니다.

        === "Python"

            ```python
            # 의사코드: 요약기 도구 함수에서
            from google.adk.tools import ToolContext
            from google.genai import types
            # google.cloud.storage나 내장 open과 같은 라이브러리가 사용 가능하다고 가정
            # 'summarize_text' 함수가 존재한다고 가정
            # from my_summarizer_lib import summarize_text

            def summarize_document_tool(tool_context: ToolContext) -> dict:
                artifact_name = tool_context.state.get("temp:doc_artifact_name")
                if not artifact_name:
                    return {"error": "Document artifact name not found in state."}

                try:
                    # 1. 경로/URI를 포함하는 artifact part 로드
                    artifact_part = tool_context.load_artifact(artifact_name)
                    if not artifact_part or not artifact_part.text:
                        return {"error": f"Could not load artifact or artifact has no text path: {artifact_name}"}

                    file_path = artifact_part.text
                    print(f"Loaded document reference: {file_path}")

                    # 2. 실제 문서 내용 읽기 (ADK context 외부)
                    document_content = ""
                    if file_path.startswith("gs://"):
                        # 예시: GCS 클라이언트 라이브러리를 사용하여 다운로드/읽기
                        # from google.cloud import storage
                        # client = storage.Client()
                        # blob = storage.Blob.from_string(file_path, client=client)
                        # document_content = blob.download_as_text() # 또는 형식에 따라 bytes
                        pass # 실제 GCS 읽기 로직으로 교체
                    elif file_path.startswith("/"):
                         # 예시: 로컬 파일 시스템 사용
                         with open(file_path, 'r', encoding='utf-8') as f:
                             document_content = f.read()
                    else:
                        return {"error": f"Unsupported file path scheme: {file_path}"}

                    # 3. 내용 요약
                    if not document_content:
                         return {"error": "Failed to read document content."}

                    # summary = summarize_text(document_content) # 요약 로직 호출
                    summary = f"Summary of content from {file_path}" # 플레이스홀더

                    return {"summary": summary}

                except ValueError as e:
                     return {"error": f"Artifact service error: {e}"}
                except FileNotFoundError:
                     return {"error": f"Local file not found: {file_path}"}
                # except Exception as e: # GCS 등에 대한 특정 예외 포착
                #      return {"error": f"Error reading document {file_path}: {e}"}
            ```

        === "Java"

            ```java
            // 의사코드: 요약기 도구 함수에서
            import com.google.adk.tools.ToolContext;
            import com.google.genai.types.Content;
            import com.google.genai.types.Part;

            public Map<String, String> summarizeDocumentTool(ToolContext toolContext){
                String artifactName = toolContext.state().get("temp:doc_artifact_name");
                if(artifactName.isEmpty()){
                    return Map.of("error", "Document artifact name not found in state.");
                }
                try{
                    // 1. 경로/URI를 포함하는 artifact part 로드
                    Maybe<Part> artifactPart = toolContext.loadArtifact(artifactName);
                    if((artifactPart == null) || (artifactPart.text().isEmpty())){
                        return Map.of("error", "Could not load artifact or artifact has no text path: " + artifactName);
                    }
                    filePath = artifactPart.text();
                    System.out.println("Loaded document reference: " + filePath);

                    // 2. 실제 문서 내용 읽기 (ADK context 외부)
                    String documentContent = "";
                    if(filePath.startsWith("gs://")){
                        // 예시: GCS 클라이언트 라이브러리를 사용하여 다운로드/읽기하여 documentContent에 저장
                        pass; // 실제 GCS 읽기 로직으로 교체
                    } else if(){
                        // 예시: 로컬 파일 시스템을 사용하여 다운로드/읽기하여 documentContent에 저장
                    } else{
                        return Map.of("error", "Unsupported file path scheme: " + filePath); 
                    }

                    // 3. 내용 요약
                    if(documentContent.isEmpty()){
                        return Map.of("error", "Failed to read document content."); 
                    }

                    // summary = summarizeText(documentContent) // 요약 로직 호출
                    summary = "Summary of content from " + filePath; // 플레이스홀더

                    return Map.of("summary", summary);
                } catch(IllegalArgumentException e){
                    return Map.of("error", "Artifact service error " + filePath + e);
                } catch(FileNotFoundException e){
                    return Map.of("error", "Local file not found " + filePath + e);
                } catch(Exception e){
                    return Map.of("error", "Error reading document " + filePath + e);
                }
            }
            ```
    
*   **Artifact 나열:** 사용 가능한 파일들을 발견합니다.
    
    === "Python"
        
        ```python
        # 의사코드: 도구 함수에서
        from google.adk.tools import ToolContext
        
        def check_available_docs(tool_context: ToolContext) -> dict:
            try:
                artifact_keys = tool_context.list_artifacts()
                print(f"Available artifacts: {artifact_keys}")
                return {"available_docs": artifact_keys}
            except ValueError as e:
                return {"error": f"Artifact service error: {e}"}
        ```
        
    === "Java"
        
        ```java
        // 의사코드: 도구 함수에서
        import com.google.adk.tools.ToolContext;
        
        public Map<String, String> checkAvailableDocs(ToolContext toolContext){
            try{
                Single<List<String>> artifactKeys = toolContext.listArtifacts();
                System.out.println("Available artifacts" + artifactKeys.tostring());
                return Map.of("availableDocs", "artifactKeys");
            } catch(IllegalArgumentException e){
                return Map.of("error", "Artifact service error: " + e);
            }
        }
        ```

### 도구 인증 처리 

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="This feature is currently available for Python. Java support is planned/ coming soon."}

도구에 필요한 API 키나 기타 자격 증명을 안전하게 관리합니다.

```python
# 의사코드: 인증이 필요한 도구
from google.adk.tools import ToolContext
from google.adk.auth import AuthConfig # 적절한 AuthConfig가 정의되어 있다고 가정

# 필요한 인증 설정 정의 (예: OAuth, API Key)
MY_API_AUTH_CONFIG = AuthConfig(...)
AUTH_STATE_KEY = "user:my_api_credential" # 검색된 자격 증명을 저장할 키

def call_secure_api(tool_context: ToolContext, request_data: str) -> dict:
    # 1. 상태에 자격 증명이 이미 존재하는지 확인
    credential = tool_context.state.get(AUTH_STATE_KEY)

    if not credential:
        # 2. 존재하지 않으면 요청
        print("Credential not found, requesting...")
        try:
            tool_context.request_credential(MY_API_AUTH_CONFIG)
            # 프레임워크가 이벤트를 생성합니다. 이 턴에 대한 도구 실행이 여기서 중지됩니다.
            return {"status": "Authentication required. Please provide credentials."}
        except ValueError as e:
            return {"error": f"Auth error: {e}"} # 예: function_call_id 누락
        except Exception as e:
            return {"error": f"Failed to request credential: {e}"}

    # 3. 자격 증명이 존재하는 경우 (이전 턴의 요청 후일 수 있음)
    #    또는 외부에서 인증 플로우가 완료된 후의 후속 호출인 경우
    try:
        # 필요시 재검증/재검색하거나 직접 사용
        # 외부 플로우가 방금 완료된 경우 자격 증명을 검색할 수 있습니다
        auth_credential_obj = tool_context.get_auth_response(MY_API_AUTH_CONFIG)
        api_key = auth_credential_obj.api_key # 또는 access_token 등

        # 세션 내의 향후 호출을 위해 상태에 다시 저장
        tool_context.state[AUTH_STATE_KEY] = auth_credential_obj.model_dump() # 검색된 자격 증명 지속

        print(f"Using retrieved credential to call API with data: {request_data}")
        # ... api_key를 사용하여 실제 API 호출 ...
        api_result = f"API result for {request_data}"

        return {"result": api_result}
    except Exception as e:
        # 자격 증명 검색/사용 중 오류 처리
        print(f"Error using credential: {e}")
        # 자격 증명이 유효하지 않은 경우 상태 키를 지울 수도 있습니다?
        # tool_context.state[AUTH_STATE_KEY] = None
        return {"error": "Failed to use credential"}

```
*기억하세요: `request_credential`은 도구를 일시 중지하고 인증이 필요함을 신호합니다. 사용자/시스템이 자격 증명을 제공하고, 후속 호출에서 `get_auth_response`(또는 상태를 다시 확인)가 도구가 진행할 수 있게 합니다.* 프레임워크는 요청과 응답을 연결하기 위해 `tool_context.function_call_id`를 암시적으로 사용합니다.

### 메모리 활용 

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="This feature is currently available for Python. Java support is planned/ coming soon."}

과거나 외부 소스에서 관련 정보에 접근합니다.

```python
# 의사코드: 메모리 검색을 사용하는 도구
from google.adk.tools import ToolContext

def find_related_info(tool_context: ToolContext, topic: str) -> dict:
    try:
        search_results = tool_context.search_memory(f"Information about {topic}")
        if search_results.results:
            print(f"Found {len(search_results.results)} memory results for '{topic}'")
            # search_results.results 처리 (SearchMemoryResponseEntry)
            top_result_text = search_results.results[0].text
            return {"memory_snippet": top_result_text}
        else:
            return {"message": "No relevant memories found."}
    except ValueError as e:
        return {"error": f"Memory service error: {e}"} # 예: 서비스가 구성되지 않음
    except Exception as e:
        return {"error": f"Unexpected error searching memory: {e}"}
```

### 고급: 직접 `InvocationContext` 사용 

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="This feature is currently available for Python. Java support is planned/ coming soon."}

대부분의 상호작용은 `CallbackContext`나 `ToolContext`를 통해 발생하지만, 때로는 agent의 핵심 로직(`_run_async_impl`/`_run_live_impl`)이 직접 접근이 필요합니다.

```python
# 의사코드: agent의 _run_async_impl 내부
from google.adk.agents import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event
from typing import AsyncGenerator

class MyControllingAgent(BaseAgent):
    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        # 예시: 특정 서비스가 사용 가능한지 확인
        if not ctx.memory_service:
            print("Memory service is not available for this invocation.")
            # 잠재적으로 agent 동작 변경

        # 예시: 어떤 조건에 기반한 조기 종료
        if ctx.session.state.get("critical_error_flag"):
            print("Critical error detected, ending invocation.")
            ctx.end_invocation = True # 프레임워크에 처리 중지 신호
            yield Event(author=self.name, invocation_id=ctx.invocation_id, content="Stopping due to critical error.")
            return # 이 agent의 실행 중지

        # ... 일반적인 agent 처리 ...
        yield # ... event ...
```

`ctx.end_invocation = True` 설정은 agent나 그 콜백/도구(기본 `InvocationContext`의 플래그를 수정할 수 있는 접근 권한이 있는 각각의 context 객체를 통해) 내에서 전체 요청-응답 주기를 우아하게 중지하는 방법입니다.

## 핵심 요약 및 모범 사례

*   **올바른 Context 사용:** 항상 제공된 가장 특수한 context 객체를 사용하세요 (`ToolContext`는 도구/도구-콜백에서, `CallbackContext`는 agent/모델-콜백에서, `ReadonlyContext`는 해당하는 경우에). 전체 `InvocationContext`(`ctx`)를 `_run_async_impl` / `_run_live_impl`에서 직접 사용하는 것은 필요할 때만 하세요.
*   **데이터 흐름을 위한 상태:** `context.state`는 호출 *내에서* 데이터를 공유하고, 선호도를 기억하고, 대화 메모리를 관리하는 주요 방법입니다. 지속적 저장소를 사용할 때 접두사(`app:`, `user:`, `temp:`)를 신중하게 사용하세요.
*   **파일을 위한 Artifact:** 파일 참조(경로나 URI와 같은)나 더 큰 데이터 blob을 관리하기 위해 `context.save_artifact`와 `context.load_artifact`를 사용하세요. 참조를 저장하고, 필요에 따라 내용을 로드하세요.
*   **추적된 변경사항:** context 메서드를 통해 상태나 artifact에 대한 수정사항은 현재 단계의 `EventActions`에 자동으로 연결되고 `SessionService`에 의해 처리됩니다.
*   **간단하게 시작:** 먼저 `state`와 기본 artifact 사용에 집중하세요. 인증, 메모리, 고급 `InvocationContext` 필드들(live streaming을 위한 것들과 같은)은 필요가 더 복잡해질 때 탐색하세요.

이러한 context 객체들을 이해하고 효과적으로 사용함으로써, ADK로 더 정교하고 상태를 가진 능력 있는 agent를 구축할 수 있습니다.
