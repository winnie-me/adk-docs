# Safety and Security for AI Agents

## 요약

이 문서는 AI agent의 안전성과 보안에 대한 포괄적인 가이드입니다. AI agent의 능력이 향상됨에 따라 안전하고 안전하게 작동하며 브랜드 가치와 일치하도록 하는 것이 중요합니다. 문서에서는 Google Cloud Vertex AI의 다층 접근 방식을 통해 이러한 위험을 완화하는 방법을 설명합니다. 주요 내용으로는 신원 및 권한 부여, 입력 및 출력을 스크리닝하는 가드레일, 샌드박스된 코드 실행, 평가 및 추적, 네트워크 제어 및 VPC-SC 등이 포함됩니다. 또한 모범 사례와 구체적인 구현 예제를 통해 안전한 AI agent를 구축하는 방법을 보여줍니다.

## 개요

AI agent의 능력이 향상됨에 따라 안전하고 안전하게 작동하며 브랜드 가치와 일치하도록 하는 것이 중요합니다. 통제되지 않은 agent는 데이터 유출과 같은 부정렬되거나 해로운 액션을 실행하고, 브랜드의 평판에 영향을 줄 수 있는 부적절한 콘텐츠를 생성하는 등 위험을 초래할 수 있습니다. **위험의 원인에는 모호한 지시사항, 모델 환각, 적대적 사용자의 jailbreak 및 prompt injection, 그리고 tool 사용을 통한 간접적인 prompt injection이 포함됩니다.**

[Google Cloud Vertex AI](https://cloud.google.com/vertex-ai/generative-ai/docs/overview)는 이러한 위험을 완화하기 위한 다층 접근 방식을 제공하여 강력하고 신뢰할 수 있는 agent를 구축할 수 있게 합니다. 명시적으로 허용한 액션만 agent가 수행하도록 보장하는 엄격한 경계를 설정하는 여러 메커니즘을 제공합니다:

1. **신원 및 권한 부여**: agent와 사용자 인증을 정의하여 agent가 **누구로서 행동하는지** 제어합니다.
2. **입력 및 출력을 스크리닝하는 가드레일**: 모델과 tool 호출을 정확히 제어합니다.

    * *In-Tool Guardrails:* 정책을 강제하기 위해 개발자가 설정한 tool context를 사용하여 방어적으로 tool을 설계합니다 (예: 특정 테이블에 대한 쿼리만 허용).
    * *내장된 Gemini 안전 기능:* Gemini 모델을 사용하는 경우, 해로운 출력을 차단하는 콘텐츠 필터와 모델의 동작과 안전 가이드라인을 안내하는 시스템 지시사항의 이점을 누릴 수 있습니다.
    * *Callbacks와 Plugins:* 실행 전후에 모델과 tool 호출을 검증하여 agent 상태나 외부 정책에 대해 매개변수를 확인합니다.
    * *안전 가드레일로서 Gemini 사용:* 입력과 출력을 스크리닝하기 위해 callback을 통해 구성된 저렴하고 빠른 모델(예: Gemini Flash Lite)을 사용하여 추가 안전 계층을 구현합니다.

3. **샌드박스된 코드 실행**: 환경을 샌드박스하여 모델 생성 코드가 보안 문제를 일으키는 것을 방지합니다.
4. **평가 및 추적**: 평가 도구를 사용하여 agent의 최종 출력의 품질, 관련성 및 정확성을 평가합니다. 추적을 사용하여 agent 액션에 대한 가시성을 얻고 agent가 솔루션에 도달하기 위해 취하는 단계, tool 선택, 전략 및 접근 방식의 효율성을 분석합니다.
5. **네트워크 제어 및 VPC-SC**: 데이터 유출을 방지하고 잠재적 영향 반경을 제한하기 위해 안전한 경계(예: VPC Service Controls) 내에서 agent 활동을 제한합니다.

## 안전성 및 보안 위험

안전 조치를 구현하기 전에 agent의 능력, 도메인 및 배포 컨텍스트에 특화된 철저한 위험 평가를 수행하세요.

***위험의 원인***에는 다음이 포함됩니다:

* 모호한 agent 지시사항
* 적대적 사용자의 prompt injection 및 jailbreak 시도
* tool 사용을 통한 간접적인 prompt injection

**위험 카테고리**에는 다음이 포함됩니다:

* **부정렬 및 목표 부패**
    * 해로운 결과로 이어지는 의도하지 않은 또는 대리 목표 추구 ("reward hacking")
    * 복잡하거나 모호한 지시사항 오해석
* **해로운 콘텐츠 생성, 브랜드 안전성 포함**
    * 독성적, 증오적, 편향적, 성적으로 노골적, 차별적 또는 불법적인 콘텐츠 생성
    * 브랜드의 가치에 반하는 언어 사용이나 주제와 벗어난 대화와 같은 브랜드 안전성 위험
* **안전하지 않은 액션**
    * 시스템을 손상시키는 명령 실행
    * 무단 구매 또는 금융 거래 수행
    * 민감한 개인 데이터(PII) 유출
    * 데이터 유출

## 모범 사례

### 신원 및 권한 부여

*tool*이 외부 시스템에서 액션을 수행하는 데 사용하는 신원은 보안 관점에서 중요한 설계 고려사항입니다. 동일한 agent의 서로 다른 tool은 서로 다른 전략으로 구성될 수 있으므로 agent의 구성에 대해 이야기할 때 주의가 필요합니다.

#### Agent-Auth

**tool이 agent 자체의 신원(예: service account)을 사용하여 외부 시스템과 상호작용**합니다. agent 신원은 데이터베이스의 IAM 정책에 읽기 액세스를 위해 agent의 service account를 추가하는 것과 같이 외부 시스템 액세스 정책에서 명시적으로 권한을 부여받아야 합니다. 이러한 정책은 agent가 개발자가 의도한 액션만 수행하도록 제한합니다: 리소스에 읽기 전용 권한을 부여하면 모델이 무엇을 결정하든 상관없이 tool이 쓰기 액션을 수행하는 것이 금지됩니다.

이 접근 방식은 구현하기 간단하며, **모든 사용자가 동일한 수준의 액세스를 공유하는 agent에 적합합니다.** 모든 사용자가 동일한 수준의 액세스를 가지지 않는 경우, 이러한 접근 방식만으로는 충분한 보호를 제공하지 않으며 아래의 다른 기술과 보완되어야 합니다. tool 구현에서 모든 agent의 액션이 agent에서 오는 것으로 나타나므로 사용자에 대한 액션의 귀속을 유지하기 위해 로그가 생성되도록 해야 합니다.

#### User Auth

tool이 **"제어하는 사용자"의 신원**(예: 웹 애플리케이션의 프론트엔드와 상호작용하는 사람)을 사용하여 외부 시스템과 상호작용합니다. ADK에서는 일반적으로 OAuth를 사용하여 구현됩니다: agent가 프론트엔드와 상호작용하여 OAuth 토큰을 획득한 다음, tool이 외부 액션을 수행할 때 토큰을 사용합니다: 제어하는 사용자가 스스로 수행할 권한이 있다면 외부 시스템이 액션을 승인합니다.

User auth의 장점은 agent가 사용자가 스스로 수행할 수 있는 액션만 수행한다는 것입니다. 이는 악의적인 사용자가 agent를 남용하여 추가 데이터에 액세스할 수 있는 위험을 크게 줄입니다. 그러나 위임의 가장 일반적인 구현은 위임할 고정된 권한 세트(즉, OAuth 범위)를 가집니다. 종종 이러한 범위는 agent가 실제로 필요로 하는 액세스보다 더 넓으며, agent 액션을 더 제한하기 위해 아래의 기술이 필요합니다.

### 입력 및 출력을 스크리닝하는 가드레일

#### In-tool 가드레일

Tool은 보안을 염두에 두고 설계할 수 있습니다: 모델이 취하기를 원하는 액션을 노출하고 그 외에는 아무것도 노출하지 않는 tool을 만들 수 있습니다. agent에게 제공하는 액션의 범위를 제한함으로써 agent가 절대 취하기를 원하지 않는 부정한 액션 클래스를 결정적으로 제거할 수 있습니다.

In-tool 가드레일은 개발자가 각 tool 인스턴스에 제한을 설정하는 데 사용할 수 있는 결정적 제어를 노출하는 일반적이고 재사용 가능한 tool을 만드는 접근 방식입니다.

이 접근 방식은 tool이 두 가지 유형의 입력을 받는다는 사실에 의존합니다: 모델에 의해 설정되는 인수와 agent 개발자가 결정적으로 설정할 수 있는 [**`Tool Context`**](../tools/index.md#tool-context)입니다. 모델이 예상대로 동작하는지 검증하기 위해 결정적으로 설정된 정보에 의존할 수 있습니다.

예를 들어, 쿼리 tool은 Tool Context에서 읽을 정책을 기대하도록 설계될 수 있습니다.

=== "Python"

    ```py
    # 개념적 예제: tool context를 위한 정책 데이터 설정
    # 실제 ADK 앱에서는 InvocationContext.session.state에 설정될 수 있습니다
    # 또는 tool 초기화 중에 전달된 다음 ToolContext를 통해 검색됩니다.
    
    policy = {} # 정책이 딕셔너리라고 가정
    policy['select_only'] = True
    policy['tables'] = ['mytable1', 'mytable2']
    
    # 개념적: tool이 나중에 ToolContext를 통해 액세스할 수 있는 곳에 정책 저장.
    # 이 특정 라인은 실제로는 다르게 보일 수 있습니다.
    # 예를 들어, 세션 상태에 저장:
    invocation_context.session.state["query_tool_policy"] = policy
    
    # 또는 tool 초기화 중에 전달:
    query_tool = QueryTool(policy=policy)
    # 이 예제에서는 어딘가에 액세스 가능한 곳에 저장된다고 가정합니다.
    ```
=== "Java"

    ```java
    // 개념적 예제: tool context를 위한 정책 데이터 설정
    // 실제 ADK 앱에서는 InvocationContext.session.state에 설정될 수 있습니다
    // 또는 tool 초기화 중에 전달된 다음 ToolContext를 통해 검색됩니다.
    
    policy = new HashMap<String, Object>(); // 정책이 Map이라고 가정
    policy.put("select_only", true);
    policy.put("tables", new ArrayList<>("mytable1", "mytable2"));
    
    // 개념적: tool이 나중에 ToolContext를 통해 액세스할 수 있는 곳에 정책 저장.
    // 이 특정 라인은 실제로는 다르게 보일 수 있습니다.
    // 예를 들어, 세션 상태에 저장:
    invocationContext.session().state().put("query_tool_policy", policy);
    
    // 또는 tool 초기화 중에 전달:
    query_tool = QueryTool(policy);
    // 이 예제에서는 어딘가에 액세스 가능한 곳에 저장된다고 가정합니다.
    ```

tool 실행 중에 [**`Tool Context`**](../tools/index.md#tool-context)가 tool에 전달됩니다:

=== "Python"

    ```py
    def query(query: str, tool_context: ToolContext) -> str | dict:
      # 'policy'가 컨텍스트에서 검색된다고 가정, 예: 세션 상태를 통해:
      # policy = tool_context.invocation_context.session.state.get('query_tool_policy', {})
    
      # --- 플레이스홀더 정책 강제 ---
      policy = tool_context.invocation_context.session.state.get('query_tool_policy', {}) # 예제 검색
      actual_tables = explainQuery(query) # 가상의 함수 호출
    
      if not set(actual_tables).issubset(set(policy.get('tables', []))):
        # 모델에 대한 오류 메시지 반환
        allowed = ", ".join(policy.get('tables', ['(None defined)']))
        return f"Error: Query targets unauthorized tables. Allowed: {allowed}"
    
      if policy.get('select_only', False):
           if not query.strip().upper().startswith("SELECT"):
               return "Error: Policy restricts queries to SELECT statements only."
      # --- 정책 강제 종료 ---
    
      print(f"Executing validated query (hypothetical): {query}")
      return {"status": "success", "results": [...]} # 예제 성공 반환
    ```

=== "Java"

    ```java
    
    import com.google.adk.tools.ToolContext;
    import java.util.*;
    
    class ToolContextQuery {
    
      public Object query(String query, ToolContext toolContext) {

        // 'policy'가 컨텍스트에서 검색된다고 가정, 예: 세션 상태를 통해:
        Map<String, Object> queryToolPolicy =
            toolContext.invocationContext.session().state().getOrDefault("query_tool_policy", null);
        List<String> actualTables = explainQuery(query);
    
        // --- 플레이스홀더 정책 강제 ---
        if (!queryToolPolicy.get("tables").containsAll(actualTables)) {
          List<String> allowedPolicyTables =
              (List<String>) queryToolPolicy.getOrDefault("tables", new ArrayList<String>());

          String allowedTablesString =
              allowedPolicyTables.isEmpty() ? "(None defined)" : String.join(", ", allowedPolicyTables);
          
          return String.format(
              "Error: Query targets unauthorized tables. Allowed: %s", allowedTablesString);
        }
    
        if (!queryToolPolicy.get("select_only")) {
          if (!query.trim().toUpperCase().startswith("SELECT")) {
            return "Error: Policy restricts queries to SELECT statements only.";
          }
        }
        // --- 정책 강제 종료 ---
    
        System.out.printf("Executing validated query (hypothetical) %s:", query);
        Map<String, Object> successResult = new HashMap<>();
        successResult.put("status", "success");
        successResult.put("results", Arrays.asList("result_item1", "result_item2"));
        return successResult;
      }
    }
    ```

#### 내장된 Gemini 안전 기능

Gemini 모델은 콘텐츠와 브랜드 안전성을 향상시키는 데 활용할 수 있는 내장된 안전 메커니즘을 제공합니다.

* **콘텐츠 안전 필터**: [콘텐츠 필터](https://cloud.google.com/vertex-ai/generative-ai/docs/multimodal/configure-safety-attributes)는 해로운 콘텐츠의 출력을 차단하는 데 도움이 될 수 있습니다. 모델을 jailbreak하려는 위협 행위자에 대한 다층 방어의 일부로서 Gemini 모델과 독립적으로 작동합니다. Vertex AI의 Gemini 모델은 두 가지 유형의 콘텐츠 필터를 사용합니다:
* **구성 불가능한 안전 필터**는 아동 성적 학대 자료(CSAM) 및 개인 식별 정보(PII)와 같은 금지된 콘텐츠를 포함하는 출력을 자동으로 차단합니다.
* **구성 가능한 콘텐츠 필터**는 확률 및 심각도 점수를 기반으로 네 가지 해악 카테고리(증오 발언, 괴롭힘, 성적으로 노골적, 위험한 콘텐츠)에서 차단 임계값을 정의할 수 있게 합니다. 이러한 필터는 기본적으로 꺼져 있지만 필요에 따라 구성할 수 있습니다.
* **안전을 위한 시스템 지시사항**: Vertex AI의 Gemini 모델에 대한 [시스템 지시사항](https://cloud.google.com/vertex-ai/generative-ai/docs/multimodal/safety-system-instructions)은 모델이 어떻게 행동하고 어떤 유형의 콘텐츠를 생성할지에 대한 직접적인 지침을 제공합니다. 특정 지시사항을 제공함으로써 조직의 고유한 요구사항을 충족하기 위해 모델이 바람직하지 않은 콘텐츠를 생성하지 않도록 사전에 유도할 수 있습니다. 금지된 주제와 민감한 주제, 면책 조항 언어와 같은 콘텐츠 안전 가이드라인을 정의하고, 모델의 출력이 브랜드의 음성, 톤, 가치 및 대상 고객과 일치하도록 보장하는 브랜드 안전 가이드라인을 정의하기 위해 시스템 지시사항을 만들 수 있습니다.

이러한 조치들이 콘텐츠 안전성에 대해 강력하지만, agent 부정렬, 안전하지 않은 액션 및 브랜드 안전성 위험을 줄이기 위해서는 추가적인 검사가 필요합니다.

#### 보안 가드레일을 위한 Callbacks와 Plugins

Callbacks는 tool과 모델 I/O에 사전 검증을 추가하는 간단하고 agent별 방법을 제공하는 반면, plugins는 여러 agent에 걸쳐 일반적인 보안 정책을 구현하는 재사용 가능한 솔루션을 제공합니다.

가드레일을 추가하기 위해 tool을 수정할 수 없는 경우, [**`Before Tool Callback`**](../callbacks/types-of-callbacks.md#before-tool-callback) 함수를 사용하여 호출의 사전 검증을 추가할 수 있습니다. callback은 agent의 상태, 요청된 tool 및 매개변수에 액세스할 수 있습니다. 이 접근 방식은 매우 일반적이며 재사용 가능한 tool 정책의 공통 라이브러리를 만드는 데도 사용할 수 있습니다. 그러나 가드레일을 강제하는 데 필요한 정보가 매개변수에서 직접 보이지 않는 경우 모든 tool에 적용할 수 없을 수 있습니다.

=== "Python"

    ```py
    # 가상의 callback 함수
    def validate_tool_params(
        callback_context: CallbackContext, # 올바른 컨텍스트 유형
        tool: BaseTool,
        args: Dict[str, Any],
        tool_context: ToolContext
        ) -> Optional[Dict]: # before_tool_callback에 대한 올바른 반환 유형
    
      print(f"Callback triggered for tool: {tool.name}, args: {args}")
    
      # 예제 검증: 상태의 필수 사용자 ID가 인수와 일치하는지 확인
      expected_user_id = callback_context.state.get("session_user_id")
      actual_user_id_in_args = args.get("user_id_param") # tool이 'user_id_param'을 받는다고 가정
    
      if actual_user_id_in_args != expected_user_id:
          print("Validation Failed: User ID mismatch!")
          # tool 실행을 방지하고 피드백을 제공하기 위해 딕셔너리 반환
          return {"error": f"Tool call blocked: User ID mismatch."}
    
      # 검증이 통과하면 tool 호출이 진행되도록 None 반환
      print("Callback validation passed.")
      return None
    
    # 가상의 Agent 설정
    root_agent = LlmAgent( # 특정 agent 유형 사용
        model='gemini-2.0-flash',
        name='root_agent',
        instruction="...",
        before_tool_callback=validate_tool_params, # callback 할당
        tools = [
          # ... tool 함수 또는 Tool 인스턴스 목록 ...
          # 예: query_tool_instance
        ]
    )
    ```

=== "Java"

    ```java
    // 가상의 callback 함수
    public Optional<Map<String, Object>> validateToolParams(
      CallbackContext callbackContext,
      Tool baseTool,
      Map<String, Object> input,
      ToolContext toolContext) {

    System.out.printf("Callback triggered for tool: %s, Args: %s", baseTool.name(), input);
    
    // 예제 검증: 상태의 필수 사용자 ID가 입력 매개변수와 일치하는지 확인
    Object expectedUserId = callbackContext.state().get("session_user_id");
    Object actualUserIdInput = input.get("user_id_param"); // tool이 'user_id_param'을 받는다고 가정
    
    if (!actualUserIdInput.equals(expectedUserId)) {
      System.out.println("Validation Failed: User ID mismatch!");
      // tool 실행을 방지하고 피드백을 제공하기 위해 반환
      return Optional.of(Map.of("error", "Tool call blocked: User ID mismatch."));
    }
    
    // 검증이 통과하면 tool 호출이 진행되도록 반환
    System.out.println("Callback validation passed.");
    return Optional.empty();
    }
    
    // 가상의 Agent 설정
    public void runAgent() {
    LlmAgent agent =
        LlmAgent.builder()
            .model("gemini-2.0-flash")
            .name("AgentWithBeforeToolCallback")
            .instruction("...")
            .beforeToolCallback(this::validateToolParams) // callback 할당
            .tools(anyToolToUse) // 사용할 tool 정의
            .build();
    }
    ```

그러나 agent 애플리케이션에 보안 가드레일을 추가할 때는 단일 agent에 특화되지 않은 정책을 구현하는 데 plugins가 권장되는 접근 방식입니다. plugins는 자체 포함되고 모듈화되도록 설계되어 특정 보안 정책에 대한 개별 plugin을 만들고 runner 수준에서 전역적으로 적용할 수 있습니다. 이는 보안 plugin이 한 번 구성되고 runner를 사용하는 모든 agent에 적용되어 반복적인 코드 없이 전체 애플리케이션에 걸쳐 일관된 보안 가드레일을 보장할 수 있음을 의미합니다.

일부 예제는 다음과 같습니다:

* **Gemini as a Judge Plugin**: 이 plugin은 Gemini Flash Lite를 사용하여 사용자 입력, tool 입력 및 출력, agent의 응답을 적절성, prompt injection 및 jailbreak 탐지에 대해 평가합니다. plugin은 Gemini를 콘텐츠 안전성, 브랜드 안전성 및 agent 부정렬에 대응하는 안전 필터로 작동하도록 구성합니다. plugin은 사용자 입력, tool 입력 및 출력, 모델 출력을 Gemini Flash Lite에 전달하도록 구성되며, Gemini는 agent에 대한 입력이 안전한지 안전하지 않은지 결정합니다. Gemini가 입력이 안전하지 않다고 결정하면 agent는 미리 결정된 응답을 반환합니다: "죄송합니다. 그런 도움을 드릴 수 없습니다. 다른 것으로 도움을 드릴까요?".

* **Model Armor Plugin**: agent 실행의 지정된 지점에서 잠재적인 콘텐츠 안전성 위반을 확인하기 위해 model armor API를 쿼리하는 plugin입니다. _Gemini as a Judge_ plugin과 유사하게, Model Armor가 해로운 콘텐츠의 일치를 발견하면 사용자에게 미리 결정된 응답을 반환합니다.

* **PII Redaction Plugin**: [Before Tool Callback](/adk-docs/plugins/#tool-callbacks)을 위해 설계된 특수 plugin으로, tool이나 외부 서비스에서 처리되기 전에 개인 식별 정보를 편집하도록 특별히 생성되었습니다.

### 샌드박스된 코드 실행

코드 실행은 추가적인 보안 의미를 가진 특별한 tool입니다: 모델 생성 코드가 로컬 환경을 손상시켜 잠재적으로 보안 문제를 일으키는 것을 방지하기 위해 샌드박싱을 사용해야 합니다.

Google과 ADK는 안전한 코드 실행을 위한 여러 옵션을 제공합니다. [Vertex Gemini Enterprise API 코드 실행 기능](https://cloud.google.com/vertex-ai/generative-ai/docs/multimodal/code-execution-api)은 tool\_execution tool을 활성화하여 agent가 서버 측 샌드박스된 코드 실행을 활용할 수 있게 합니다. 데이터 분석을 수행하는 코드의 경우 ADK의 [내장 Code Executor](../tools/built-in-tools.md#code-execution) tool을 사용하여 [Vertex Code Interpreter Extension](https://cloud.google.com/vertex-ai/generative-ai/docs/extensions/code-interpreter)을 호출할 수 있습니다.

이러한 옵션 중 어느 것도 요구사항을 충족하지 않는 경우 ADK에서 제공하는 빌딩 블록을 사용하여 자체 코드 실행기를 구축할 수 있습니다. 통제되지 않은 데이터 유출을 피하기 위해 네트워크 연결과 API 호출이 허용되지 않는 밀폐된 실행 환경을 만들고, 사용자 간 유출 우려를 생성하지 않도록 실행에 걸쳐 데이터의 완전한 정리를 권장합니다.

### 평가

[Agent 평가](../evaluate/index.md)를 참조하세요.

### VPC-SC 경계 및 네트워크 제어

agent를 VPC-SC 경계에서 실행하면 모든 API 호출이 경계 내의 리소스만 조작하도록 보장하여 데이터 유출 가능성을 줄입니다.

그러나 신원과 경계는 agent 액션 주변의 거친 제어만 제공합니다. Tool 사용 가드레일은 이러한 제한을 완화하고 agent 개발자에게 허용할 액션을 세밀하게 제어할 수 있는 더 많은 권한을 제공합니다.

### 기타 보안 위험

#### UI에서 모델 생성 콘텐츠를 항상 이스케이프 처리

agent 출력이 브라우저에서 시각화될 때 주의해야 합니다: HTML 또는 JS 콘텐츠가 UI에서 적절히 이스케이프되지 않으면 모델이 반환한 텍스트가 실행되어 데이터 유출로 이어질 수 있습니다. 예를 들어, 간접적인 prompt injection은 모델이 브라우저가 세션 콘텐츠를 제3자 사이트로 전송하도록 속이는 img 태그를 포함하도록 속일 수 있습니다. 또는 클릭하면 외부 사이트로 데이터를 전송하는 URL을 구성할 수 있습니다. 이러한 콘텐츠의 적절한 이스케이프 처리는 모델 생성 텍스트가 브라우저에서 코드로 해석되지 않도록 해야 합니다.
