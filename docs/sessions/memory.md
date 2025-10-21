# Memory: `MemoryService`를 통한 장기 지식

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="이 기능은 현재 Python에서 사용 가능합니다. Java 지원은 계획 중입니다."}

## 요약

이 문서는 ADK의 `MemoryService`에 대해 설명합니다. `MemoryService`는 과거 대화나 외부 지식 베이스에서 정보를 기억하고 검색할 수 있는 장기 지식 저장소를 제공합니다.

주요 내용:
- **MemoryService 역할**: 검색 가능한 장기 지식 저장소 관리 (`add_session_to_memory`, `search_memory`)
- **구현 옵션**: `InMemoryMemoryService` (프로토타이핑용), `VertexAiMemoryBankService` (프로덕션용)
- **작동 방식**: 세션 정보 수집 → 지식 저장소에 저장 → 검색 쿼리를 통한 정보 검색
- **고급 개념**: 다중 메모리 서비스 사용, 메모리 워크플로우 내부 동작

Memory는 Session의 단기 기억과 달리 여러 대화에 걸친 장기 지식을 관리하여 agent가 과거 경험을 학습하고 활용할 수 있게 해줍니다.

---

`Session`이 *단일, 진행 중인 대화*에 대한 기록(`events`)과 임시 데이터(`state`)를 추적하는 방법을 살펴보았습니다. 하지만 agent가 *과거* 대화에서 정보를 기억하거나 외부 지식 베이스에 액세스해야 한다면 어떻게 될까요? 바로 여기서 **장기 지식**과 **`MemoryService`** 개념이 작동합니다.

이렇게 생각해보세요:

* **`Session` / `State`:** 특정 채팅 중의 단기 기억과 같습니다.  
* **장기 지식 (`MemoryService`)**: agent가 상담할 수 있는 검색 가능한 아카이브나 지식 라이브러리와 같으며, 많은 과거 채팅이나 다른 소스의 정보를 잠재적으로 포함할 수 있습니다.

## `MemoryService` 역할

`BaseMemoryService`는 이 검색 가능한 장기 지식 저장소를 관리하기 위한 인터페이스를 정의합니다. 주요 책임은 다음과 같습니다:

1. **정보 수집 (`add_session_to_memory`):** (일반적으로 완료된) `Session`의 내용을 가져와서 관련 정보를 장기 지식 저장소에 추가합니다.  
2. **정보 검색 (`search_memory`):** agent(일반적으로 `Tool`을 통해)가 지식 저장소를 쿼리하고 검색 쿼리를 기반으로 관련 스니펫이나 컨텍스트를 검색할 수 있게 합니다.

## 적절한 Memory Service 선택

ADK는 서로 다른 사용 사례에 맞춤화된 두 가지 고유한 `MemoryService` 구현을 제공합니다. 아래 표를 사용하여 agent에 가장 적합한 것을 결정하세요.

| **기능** | **InMemoryMemoryService** | **[NEW!] VertexAiMemoryBankService** |
| :--- | :--- | :--- |
| **지속성** | 없음 (재시작 시 데이터 손실) | 예 (Vertex AI에서 관리) |
| **주요 사용 사례** | 프로토타이핑, 로컬 개발, 간단한 테스트. | 사용자 대화에서 의미 있는, 진화하는 기억 구축. |
| **메모리 추출** | 전체 대화 저장 | 대화에서 [의미 있는 정보](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/memory-bank/generate-memories)를 추출하고 기존 기억과 통합 (LLM 기반) |
| **검색 기능** | 기본 키워드 매칭. | 고급 의미 검색. |
| **설정 복잡성** | 없음. 기본값입니다. | 낮음. Vertex AI에서 [Agent Engine](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/memory-bank/overview)이 필요합니다. |
| **의존성** | 없음. | Google Cloud Project, Vertex AI API |
| **사용 시기** | 프로토타이핑을 위해 여러 세션의 채팅 기록을 검색하고 싶을 때. | agent가 과거 상호작용을 기억하고 학습하기를 원할 때. |

## In-Memory Memory

`InMemoryMemoryService`는 애플리케이션의 메모리에 세션 정보를 저장하고 검색을 위한 기본 키워드 매칭을 수행합니다. 설정이 필요하지 않으며 지속성이 필요하지 않은 프로토타이핑과 간단한 테스트 시나리오에 가장 적합합니다.

```py
from google.adk.memory import InMemoryMemoryService
memory_service = InMemoryMemoryService()
```

**예제: 메모리 추가 및 검색**

이 예제는 간단함을 위해 `InMemoryMemoryService`를 사용한 기본 흐름을 보여줍니다.

??? "전체 코드"

    ```py
    import asyncio
    from google.adk.agents import LlmAgent
    from google.adk.sessions import InMemorySessionService, Session
    from google.adk.memory import InMemoryMemoryService # MemoryService 가져오기
    from google.adk.runners import Runner
    from google.adk.tools import load_memory # 메모리를 쿼리하는 도구
    from google.genai.types import Content, Part

    # --- 상수 ---
    APP_NAME = "memory_example_app"
    USER_ID = "mem_user"
    MODEL = "gemini-2.0-flash" # 유효한 모델 사용

    # --- Agent 정의 ---
    # Agent 1: 정보를 캡처하는 간단한 agent
    info_capture_agent = LlmAgent(
        model=MODEL,
        name="InfoCaptureAgent",
        instruction="사용자의 진술을 인정하세요.",
    )

    # Agent 2: 메모리를 사용할 수 있는 agent
    memory_recall_agent = LlmAgent(
        model=MODEL,
        name="MemoryRecallAgent",
        instruction="사용자의 질문에 답하세요. 답이 과거 대화에 있을 수 있다면 "
                    "'load_memory' 도구를 사용하세요.",
        tools=[load_memory] # agent에게 도구 제공
    )

    # --- 서비스 ---
    # 서비스는 상태와 메모리를 공유하기 위해 runner 간에 공유되어야 함
    session_service = InMemorySessionService()
    memory_service = InMemoryMemoryService() # 데모용 in-memory 사용

    async def run_scenario():
        # --- 시나리오 ---

        # 턴 1: 세션에서 일부 정보 캡처
        print("--- 턴 1: 정보 캡처 ---")
        runner1 = Runner(
            # 정보 캡처 agent로 시작
            agent=info_capture_agent,
            app_name=APP_NAME,
            session_service=session_service,
            memory_service=memory_service # Runner에 메모리 서비스 제공
        )
        session1_id = "session_info"
        await runner1.session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=session1_id)
        user_input1 = Content(parts=[Part(text="내가 가장 좋아하는 프로젝트는 Project Alpha입니다.")], role="user")

        # agent 실행
        final_response_text = "(최종 응답 없음)"
        async for event in runner1.run_async(user_id=USER_ID, session_id=session1_id, new_message=user_input1):
            if event.is_final_response() and event.content and event.content.parts:
                final_response_text = event.content.parts[0].text
        print(f"Agent 1 응답: {final_response_text}")

        # 완료된 세션 가져오기
        completed_session1 = await runner1.session_service.get_session(app_name=APP_NAME, user_id=USER_ID, session_id=session1_id)

        # 이 세션의 내용을 Memory Service에 추가
        print("\n--- 세션 1을 메모리에 추가 ---")
        await memory_service.add_session_to_memory(completed_session1)
        print("세션이 메모리에 추가되었습니다.")

        # 턴 2: 새 세션에서 정보 회상
        print("\n--- 턴 2: 정보 회상 ---")
        runner2 = Runner(
            # 메모리 도구가 있는 두 번째 agent 사용
            agent=memory_recall_agent,
            app_name=APP_NAME,
            session_service=session_service, # 동일한 서비스 재사용
            memory_service=memory_service   # 동일한 서비스 재사용
        )
        session2_id = "session_recall"
        await runner2.session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=session2_id)
        user_input2 = Content(parts=[Part(text="내가 가장 좋아하는 프로젝트는 무엇인가요?")], role="user")

        # 두 번째 agent 실행
        final_response_text_2 = "(최종 응답 없음)"
        async for event in runner2.run_async(user_id=USER_ID, session_id=session2_id, new_message=user_input2):
            if event.is_final_response() and event.content and event.content.parts:
                final_response_text_2 = event.content.parts[0].text
        print(f"Agent 2 응답: {final_response_text_2}")

    # 이 예제를 실행하려면 다음 스니펫을 사용할 수 있습니다:
    # asyncio.run(run_scenario())

    # await run_scenario()
    ```

## Vertex AI Memory Bank

`VertexAiMemoryBankService`는 agent를 [Vertex AI Memory Bank](https://cloud.google.com/vertex-ai/generative-ai/docs/agent-engine/memory-bank/overview)에 연결합니다. 이는 대화형 agent를 위한 정교하고 지속적인 메모리 기능을 제공하는 완전 관리형 Google Cloud 서비스입니다.

### 작동 방식

서비스는 두 가지 주요 작업을 자동으로 처리합니다:

*   **메모리 생성:** 대화가 끝날 때, ADK는 세션의 이벤트를 Memory Bank로 보내며, 이는 정보를 지능적으로 처리하고 "메모리"로 저장합니다.
*   **메모리 검색:** agent 코드는 Memory Bank에 대해 검색 쿼리를 발행하여 과거 대화에서 관련 메모리를 검색할 수 있습니다.

### 사전 요구사항

이 기능을 사용하기 전에 다음이 있어야 합니다:

1.  **Google Cloud 프로젝트:** Vertex AI API가 활성화된 상태.
2.  **Agent Engine:** Vertex AI에서 Agent Engine을 생성해야 합니다. 이는 구성에 필요한 **Agent Engine ID**를 제공합니다.
3.  **인증:** 로컬 환경이 Google Cloud 서비스에 액세스할 수 있도록 인증되어 있는지 확인하세요. 가장 간단한 방법은 다음을 실행하는 것입니다:
    ```bash
    gcloud auth application-default login
    ```
4.  **환경 변수:** 서비스에는 Google Cloud 프로젝트 ID와 위치가 필요합니다. 환경 변수로 설정하세요:
    ```bash
    export GOOGLE_CLOUD_PROJECT="your-gcp-project-id"
    export GOOGLE_CLOUD_LOCATION="your-gcp-location"
    ```

### 구성

agent를 Memory Bank에 연결하려면 ADK 서버(`adk web` 또는 `adk api_server`)를 시작할 때 `--memory_service_uri` 플래그를 사용하세요. URI는 `agentengine://<agent_engine_id>` 형식이어야 합니다.

```bash title="bash"
adk web path/to/your/agents_dir --memory_service_uri="agentengine://1234567890"
```

또는 `VertexAiMemoryBankService`를 수동으로 인스턴스화하고 `Runner`에 전달하여 agent가 Memory Bank를 사용하도록 구성할 수 있습니다.

```py
from google.adk.memory import VertexAiMemoryBankService

agent_engine_id = agent_engine.api_resource.name.split("/")[-1]

memory_service = VertexAiMemoryBankService(
    project="PROJECT_ID",
    location="LOCATION",
    agent_engine_id=agent_engine_id
)

runner = adk.Runner(
    ...
    memory_service=memory_service
)
``` 

### Agent에서 메모리 사용

서비스가 구성되면 ADK가 자동으로 세션 데이터를 Memory Bank에 저장합니다. agent가 이 메모리를 사용하도록 하려면 agent 코드에서 `search_memory` 메서드를 호출해야 합니다.

이는 일반적으로 응답을 생성하기 전에 관련 컨텍스트를 가져오기 위해 턴의 시작 부분에서 수행됩니다.

**예제:**

```python
from google.adk.agents import Agent
from google.genai import types

class MyAgent(Agent):
    async def run(self, request: types.Content, **kwargs) -> types.Content:
        # 사용자의 최신 메시지 가져오기
        user_query = request.parts[0].text

        # 사용자의 쿼리와 관련된 컨텍스트에 대해 메모리 검색
        search_result = await self.search_memory(query=user_query)

        # 검색된 메모리를 포함하는 프롬프트 생성
        prompt = f"내 메모리에 따르면, 귀하의 쿼리에 대해 다음과 같이 기억합니다: {search_result.memories}\n\n이제 다음에 응답해 주세요: {user_query}"

        # 향상된 프롬프트로 LLM 호출
        return await self.llm.generate_content_async(prompt)
```

## 고급 개념

### 실제로 메모리가 작동하는 방식

메모리 워크플로우는 내부적으로 다음 단계를 포함합니다:

1. **세션 상호작용:** 사용자가 `SessionService`가 관리하는 `Session`을 통해 agent와 상호작용합니다. 이벤트가 추가되고 상태가 업데이트될 수 있습니다.  
2. **메모리로 수집:** 어떤 시점(종종 세션이 완료된 것으로 간주되거나 중요한 정보를 산출했을 때)에 애플리케이션이 `memory_service.add_session_to_memory(session)`을 호출합니다. 이는 세션의 이벤트에서 관련 정보를 추출하고 장기 지식 저장소(in-memory 딕셔너리 또는 RAG Corpus)에 추가합니다.  
3. **나중에 쿼리:** *다른* (또는 동일한) 세션에서 사용자가 과거 컨텍스트가 필요한 질문을 할 수 있습니다 (예: "지난주에 프로젝트 X에 대해 무엇을 논의했나요?").  
4. **Agent가 메모리 도구 사용:** 메모리 검색 도구(내장 `load_memory` 도구와 같은)를 갖춘 agent가 과거 컨텍스트의 필요성을 인식합니다. 도구를 호출하여 검색 쿼리를 제공합니다 (예: "지난주 프로젝트 X 논의").  
5. **검색 실행:** 도구가 내부적으로 `memory_service.search_memory(app_name, user_id, query)`를 호출합니다.  
6. **결과 반환:** `MemoryService`가 저장소를 검색하고 (키워드 매칭 또는 의미 검색 사용) 관련 스니펫을 `MemoryResult` 객체 목록을 포함하는 `SearchMemoryResponse`로 반환합니다 (각각은 관련 과거 세션의 이벤트를 잠재적으로 보유).  
7. **Agent가 결과 사용:** 도구가 이러한 결과를 agent에 반환하며, 일반적으로 컨텍스트나 함수 응답의 일부로 반환됩니다. agent는 그런 다음 이 검색된 정보를 사용하여 사용자에 대한 최종 답변을 공식화할 수 있습니다.

### agent가 하나 이상의 메모리 서비스에 액세스할 수 있나요?

*   **표준 구성을 통해: 아니요.** 프레임워크(`adk web`, `adk api_server`)는 `--memory_service_uri` 플래그를 통해 한 번에 하나의 메모리 서비스로 구성되도록 설계되었습니다. 이 단일 서비스는 그런 다음 agent에 제공되고 내장 `self.search_memory()` 메서드를 통해 액세스됩니다. 구성 관점에서, 해당 프로세스에서 제공하는 모든 agent에 대해 하나의 백엔드(`InMemory`, `VertexAiMemoryBankService`)만 선택할 수 있습니다.

*   **Agent 코드 내에서: 네, 절대적으로 가능합니다.** agent 코드 내에서 직접 다른 메모리 서비스를 수동으로 가져오고 인스턴스화하는 것을 방해하는 것은 없습니다. 이를 통해 단일 agent 턴 내에서 여러 메모리 소스에 액세스할 수 있습니다.

예를 들어, agent는 프레임워크 구성된 `VertexAiMemoryBankService`를 사용하여 대화 기록을 회상하고, 기술 매뉴얼에서 정보를 조회하기 위해 `InMemoryMemoryService`를 수동으로 인스턴스화할 수도 있습니다.

#### 예제: 두 개의 메모리 서비스 사용

agent 코드에서 이를 구현하는 방법은 다음과 같습니다:

```python
from google.adk.agents import Agent
from google.adk.memory import InMemoryMemoryService, VertexAiMemoryBankService
from google.genai import types

class MultiMemoryAgent(Agent):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.memory_service = InMemoryMemoryService()
        # 문서 조회를 위한 두 번째 메모리 서비스를 수동으로 인스턴스화
        self.vertexai_memorybank_service = VertexAiMemoryBankService(
            project="PROJECT_ID",
            location="LOCATION",
            agent_engine_id="AGENT_ENGINE_ID"
        )

    async def run(self, request: types.Content, **kwargs) -> types.Content:
        user_query = request.parts[0].text

        # 1. 프레임워크 제공 메모리를 사용하여 대화 기록 검색
        #    (구성된 경우 이것은 InMemoryMemoryService가 됨)
        conversation_context = await self.memory_service.search_memory(query=user_query)

        # 2. 수동으로 생성된 서비스를 사용하여 문서 지식 베이스 검색
        document_context = await self.vertexai_memorybank_service.search_memory(query=user_query)

        # 두 소스의 컨텍스트를 결합하여 더 나은 응답 생성
        prompt = "과거 대화에서 기억하는 것:\n"
        prompt += f"{conversation_context.memories}\n\n"
        prompt += "기술 매뉴얼에서 찾은 것:\n"
        prompt += f"{document_context.memories}\n\n"
        prompt += f"이 모든 것을 바탕으로 '{user_query}'에 대한 답변은 다음과 같습니다:"

        return await self.llm.generate_content_async(prompt)
```
