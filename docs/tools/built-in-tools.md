# Built-in tools

## 요약

이 문서는 ADK에서 제공하는 Built-in Tools에 대한 포괄적인 가이드입니다. 주요 내용은 다음과 같습니다:

- **Built-in Tools의 목적**: Google Search, Code Execution 등 일반적인 기능을 제공하는 즉시 사용 가능한 Tool들
- **사용 방법**: Import → Configure → Register의 3단계 프로세스
- **사용 가능한 Tool들**:
  - Google Search: Gemini 2 모델과 호환되는 웹 검색 기능
  - Code Execution: Gemini 2 모델에서 코드 실행 기능
  - GKE Code Executor: GKE 환경에서 안전하고 확장 가능한 코드 실행
  - Vertex AI RAG Engine: 개인 데이터 검색을 위한 RAG 기능
  - Vertex AI Search: 개인 데이터 스토어 검색
  - BigQuery: 데이터셋, 테이블 정보 조회 및 SQL 실행
  - Spanner: 데이터베이스 스키마 조회 및 SQL 실행
- **다른 Tool과의 조합**: 여러 Built-in Tool 또는 다른 Tool과 함께 사용하는 방법
- **제한사항**: 각 agent당 하나의 Built-in Tool만 지원, sub-agent에서 사용 불가

이 문서는 개발자가 ADK의 Built-in Tools를 효과적으로 활용하는 데 필요한 모든 정보를 제공합니다.

---

이러한 Built-in Tools는 Google Search나 코드 실행기와 같은 일반적인 기능을 제공하여 agent에게 즉시 사용 가능한 기능을 제공합니다. 예를 들어, 웹에서 정보를 검색해야 하는 agent는 추가 설정 없이 **google\_search** Tool을 직접 사용할 수 있습니다.

## 사용 방법

1. **Import:** tools 모듈에서 원하는 Tool을 import합니다. Python에서는 `agents.tools`, Java에서는 `com.google.adk.tools`입니다.
2. **Configure:** 필요한 매개변수가 있다면 제공하여 Tool을 초기화합니다.
3. **Register:** 초기화된 Tool을 Agent의 **tools** 목록에 추가합니다.

Agent에 추가되면, agent는 **사용자 프롬프트**와 **instructions**를 기반으로 Tool 사용을 결정할 수 있습니다. Framework는 agent가 Tool을 호출할 때 Tool의 실행을 처리합니다. 중요: 이 페이지의 ***제한사항*** 섹션을 확인하세요.

## 사용 가능한 Built-in Tools

참고: Java는 현재 Google Search와 Code Execution Tool만 지원합니다.

### Google Search

`google_search` Tool은 agent가 Google Search를 사용하여 웹 검색을 수행할 수 있게 해줍니다. `google_search` Tool은 Gemini 2 모델과만 호환됩니다. Tool에 대한 자세한 내용은 [Google Search grounding 이해하기](../grounding/google_search_grounding.md)를 참조하세요.

!!! warning "`google_search` Tool 사용 시 추가 요구사항"
    Google Search와 함께 grounding을 사용하고 응답에서 Search suggestions를 받는 경우, 프로덕션과 애플리케이션에서 Search suggestions를 표시해야 합니다.
    Google Search와 함께 grounding에 대한 자세한 정보는 [Google AI Studio](https://ai.google.dev/gemini-api/docs/grounding/search-suggestions) 또는 [Vertex AI](https://cloud.google.com/vertex-ai/generative-ai/docs/grounding/grounding-search-suggestions)의 Grounding with Google Search 문서를 참조하세요. UI 코드(HTML)는 Gemini 응답에서 `renderedContent`로 반환되며, 정책에 따라 앱에서 HTML을 표시해야 합니다.

=== "Python"

    ```py
    --8<-- "examples/python/snippets/tools/built-in-tools/google_search.py"
    ```

=== "Java"

    ```java
    --8<-- "examples/java/snippets/src/main/java/tools/GoogleSearchAgentApp.java:full_code"
    ```

### Code Execution

`built_in_code_execution` Tool은 agent가 코드를 실행할 수 있게 해주며, 특히 Gemini 2 모델을 사용할 때 사용됩니다. 이를 통해 모델이 계산, 데이터 조작 또는 작은 스크립트 실행과 같은 작업을 수행할 수 있습니다.

=== "Python"

    ```py
    --8<-- "examples/python/snippets/tools/built-in-tools/code_execution.py"
    ```

=== "Java"

    ```java
    --8<-- "examples/java/snippets/src/main/java/tools/CodeExecutionAgentApp.java:full_code"
    ```

### GKE Code Executor

GKE Code Executor (`GkeCodeExecutor`)는 GKE (Google Kubernetes Engine) Sandbox 환경을 활용하여 LLM 생성 코드를 실행하는 안전하고 확장 가능한 방법을 제공합니다. 이 환경은 workload 격리를 위해 gVisor를 사용합니다.

각 코드 실행 요청에 대해, 강화된 Pod 구성으로 임시적이고 샌드박스된 Kubernetes Job을 동적으로 생성합니다. 이는 보안과 격리가 중요한 GKE의 프로덕션 환경에서 권장되는 실행기입니다.

#### 시스템 요구사항

GKE Code Executor Tool로 ADK 프로젝트를 성공적으로 배포하려면 다음 요구사항을 충족해야 합니다:

- **gVisor 활성화된 노드 풀**이 있는 GKE 클러스터.
- Agent의 서비스 계정은 특정 **RBAC 권한**이 필요하며, 이를 통해 다음이 가능합니다:
    - 각 실행 요청에 대한 **Job** 생성, 감시 및 삭제.
    - Job의 pod에 코드를 주입하기 위한 **ConfigMap** 관리.
    - 실행 결과를 검색하기 위한 **Pod** 나열 및 **로그** 읽기
- GKE 추가 기능과 함께 클라이언트 라이브러리 설치: `pip install google-adk[gke]`

완전하고 즉시 사용 가능한 구성은 
[deployment_rbac.yaml](https://github.com/google/adk-python/blob/main/contributing/samples/gke_agent_sandbox/deployment_rbac.yaml)
샘플을 참조하세요. ADK workflow를 GKE에 배포하는 방법에 대한 자세한 정보는
[Google Kubernetes Engine (GKE)에 배포](/adk-docs/deploy/gke/)를 참조하세요.

=== "Python"

    ```py
    from google.adk.agents import LlmAgent
    from google.adk.code_executors import GkeCodeExecutor

    # ServiceAccount에 필요한 RBAC 권한이 있는 네임스페이스를 대상으로 실행기 초기화
    gke_executor = GkeCodeExecutor(
        namespace="agent-sandbox",
        timeout_seconds=600,
    )

    # Agent는 이제 생성하는 모든 코드에 대해 이 실행기를 사용합니다.
    gke_agent = LlmAgent(
        name="gke_coding_agent",
        model="gemini-2.0-flash",
        instruction="Python 코드를 작성하고 실행하는 도움이 되는 AI agent입니다.",
        code_executor=gke_executor,
    )
    ```

### Vertex AI RAG Engine

`vertex_ai_rag_retrieval` Tool은 agent가 Vertex AI RAG Engine을 사용하여 개인 데이터 검색을 수행할 수 있게 해줍니다.

Vertex AI RAG Engine과 함께 grounding을 사용할 때는 사전에 RAG corpus를 준비해야 합니다.
설정 방법은 [RAG ADK agent 샘플](https://github.com/google/adk-samples/blob/main/python/agents/RAG/rag/shared_libraries/prepare_corpus_and_data.py) 또는 [Vertex AI RAG Engine 페이지](https://cloud.google.com/vertex-ai/generative-ai/docs/rag-engine/rag-quickstart)를 참조하세요.

=== "Python"

    ```py
    --8<-- "examples/python/snippets/tools/built-in-tools/vertexai_rag_engine.py"
    ```

### Vertex AI Search

`vertex_ai_search_tool`은 Google Cloud Vertex AI Search를 사용하여 agent가 개인적이고 구성된 데이터 스토어(예: 내부 문서, 회사 정책, 지식 베이스)를 검색할 수 있게 해줍니다. 이 Built-in Tool은 구성 중에 특정 데이터 스토어 ID를 제공해야 합니다. Tool에 대한 자세한 내용은 [Vertex AI Search grounding 이해하기](../grounding/vertex_ai_search_grounding.md)를 참조하세요.


```py
--8<-- "examples/python/snippets/tools/built-in-tools/vertexai_search.py"
```


### BigQuery

이는 BigQuery와의 통합을 제공하는 Tool 세트입니다:

* **`list_dataset_ids`**: GCP 프로젝트에 있는 BigQuery 데이터셋 ID를 가져옵니다.
* **`get_dataset_info`**: BigQuery 데이터셋에 대한 메타데이터를 가져옵니다.
* **`list_table_ids`**: BigQuery 데이터셋에 있는 테이블 ID를 가져옵니다.
* **`get_table_info`**: BigQuery 테이블에 대한 메타데이터를 가져옵니다.
* **`execute_sql`**: BigQuery에서 SQL 쿼리를 실행하고 결과를 가져옵니다.
* **`ask_data_insights`**: 자연어를 사용하여 BigQuery 테이블의 데이터에 대한 질문에 답변합니다.

이들은 `BigQueryToolset`에 패키지되어 있습니다.



```py
--8<-- "examples/python/snippets/tools/built-in-tools/bigquery.py"
```


### Spanner

이는 Spanner와의 통합을 제공하는 Tool 세트입니다:

* **`list_table_names`**: GCP Spanner 데이터베이스에 있는 테이블 이름을 가져옵니다.
* **`list_table_indexes`**: GCP Spanner 데이터베이스에 있는 테이블 인덱스를 가져옵니다.
* **`list_table_index_columns`**: GCP Spanner 데이터베이스에 있는 테이블 인덱스 컬럼을 가져옵니다.
* **`list_named_schemas`**: Spanner 데이터베이스의 명명된 스키마를 가져옵니다.
* **`get_table_schema`**: Spanner 데이터베이스 테이블 스키마와 메타데이터 정보를 가져옵니다.
* **`execute_sql`**: Spanner 데이터베이스에서 SQL 쿼리를 실행하고 결과를 가져옵니다.
* **`similarity_search`**: 텍스트 쿼리를 사용하여 Spanner에서 유사성 검색을 수행합니다.

이들은 `SpannerToolset`에 패키지되어 있습니다.



```py
--8<-- "examples/python/snippets/tools/built-in-tools/spanner.py"
```

## 다른 Tool과 함께 Built-in Tools 사용하기

다음 코드 샘플은 여러 Built-in Tool을 사용하거나 여러 agent를 사용하여 Built-in Tool을 다른 Tool과 함께 사용하는 방법을 보여줍니다:

=== "Python"

    ```py
    from google.adk.tools.agent_tool import AgentTool
    from google.adk.agents import Agent
    from google.adk.tools import google_search
    from google.adk.code_executors import BuiltInCodeExecutor
    

    search_agent = Agent(
        model='gemini-2.0-flash',
        name='SearchAgent',
        instruction="""
        Google Search 전문가입니다
        """,
        tools=[google_search],
    )
    coding_agent = Agent(
        model='gemini-2.0-flash',
        name='CodeAgent',
        instruction="""
        Code Execution 전문가입니다
        """,
        code_executor=BuiltInCodeExecutor(),
    )
    root_agent = Agent(
        name="RootAgent",
        model="gemini-2.0-flash",
        description="Root Agent",
        tools=[AgentTool(agent=search_agent), AgentTool(agent=coding_agent)],
    )
    ```

=== "Java"

    ```java
    import com.google.adk.agents.BaseAgent;
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.tools.AgentTool;
    import com.google.adk.tools.BuiltInCodeExecutionTool;
    import com.google.adk.tools.GoogleSearchTool;
    import com.google.common.collect.ImmutableList;
    
    public class NestedAgentApp {
    
      private static final String MODEL_ID = "gemini-2.0-flash";
    
      public static void main(String[] args) {

        // SearchAgent 정의
        LlmAgent searchAgent =
            LlmAgent.builder()
                .model(MODEL_ID)
                .name("SearchAgent")
                .instruction("Google Search 전문가입니다")
                .tools(new GoogleSearchTool()) // GoogleSearchTool 인스턴스화
                .build();
    

        // CodingAgent 정의
        LlmAgent codingAgent =
            LlmAgent.builder()
                .model(MODEL_ID)
                .name("CodeAgent")
                .instruction("Code Execution 전문가입니다")
                .tools(new BuiltInCodeExecutionTool()) // BuiltInCodeExecutionTool 인스턴스화
                .build();

        // SearchAgent와 CodingAgent를 래핑하기 위해 AgentTool.create()를 사용하는 RootAgent 정의
        BaseAgent rootAgent =
            LlmAgent.builder()
                .name("RootAgent")
                .model(MODEL_ID)
                .description("Root Agent")
                .tools(
                    AgentTool.create(searchAgent), // create 메서드 사용
                    AgentTool.create(codingAgent)   // create 메서드 사용
                 )
                .build();

        // 참고: 이 샘플은 agent 정의만 보여줍니다.
        // 이러한 agent를 실행하려면 이전 예시와 유사하게 Runner와 SessionService와 통합해야 합니다.
        System.out.println("Agent가 성공적으로 정의되었습니다:");
        System.out.println("  Root Agent: " + rootAgent.name());
        System.out.println("  Search Agent (중첩): " + searchAgent.name());
        System.out.println("  Code Agent (중첩): " + codingAgent.name());
      }
    }
    ```


### 제한사항

!!! warning

    현재, 각 root agent 또는 단일 agent에 대해 하나의 Built-in Tool만 지원됩니다. 동일한 agent에서 다른 유형의 Tool을 사용할 수 없습니다.

 예를 들어, 단일 agent 내에서 ***Built-in Tool과 다른 Tool을 함께 사용***하는 다음 접근법은 현재 **지원되지 않습니다**:

=== "Python"

    ```py
    root_agent = Agent(
        name="RootAgent",
        model="gemini-2.0-flash",
        description="Root Agent",
        tools=[custom_function], 
        code_executor=BuiltInCodeExecutor() # <-- tools와 함께 사용할 때 지원되지 않음
    )
    ```

=== "Java"

    ```java
     LlmAgent searchAgent =
            LlmAgent.builder()
                .model(MODEL_ID)
                .name("SearchAgent")
                .instruction("Google Search 전문가입니다")
                .tools(new GoogleSearchTool(), new YourCustomTool()) // <-- 지원되지 않음
                .build();
    ```

!!! warning

    Built-in Tools는 sub-agent 내에서 사용할 수 없습니다.

예를 들어, sub-agent 내에서 Built-in Tools를 사용하는 다음 접근법은 현재 **지원되지 않습니다**:

=== "Python"

    ```py
    search_agent = Agent(
        model='gemini-2.0-flash',
        name='SearchAgent',
        instruction="""
        Google Search 전문가입니다
        """,
        tools=[google_search],
    )
    coding_agent = Agent(
        model='gemini-2.0-flash',
        name='CodeAgent',
        instruction="""
        Code Execution 전문가입니다
        """,
        code_executor=BuiltInCodeExecutor(),
    )
    root_agent = Agent(
        name="RootAgent",
        model="gemini-2.0-flash",
        description="Root Agent",
        sub_agents=[
            search_agent,
            coding_agent
        ],
    )
    ```

=== "Java"

    ```java
    LlmAgent searchAgent =
        LlmAgent.builder()
            .model("gemini-2.0-flash")
            .name("SearchAgent")
            .instruction("Google Search 전문가입니다")
            .tools(new GoogleSearchTool())
            .build();

    LlmAgent codingAgent =
        LlmAgent.builder()
            .model("gemini-2.0-flash")
            .name("CodeAgent")
            .instruction("Code Execution 전문가입니다")
            .tools(new BuiltInCodeExecutionTool())
            .build();
    

    LlmAgent rootAgent =
        LlmAgent.builder()
            .name("RootAgent")
            .model("gemini-2.0-flash")
            .description("Root Agent")
            .subAgents(searchAgent, codingAgent) // sub agent가 Built-in Tools를 사용하므로 지원되지 않음
            .build();
    ```
