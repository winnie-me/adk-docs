# Quickstart with Agent Development Kit

## 요약

이 문서는 Agent Development Kit (ADK)를 사용하여 Memory Bank와 함께 장기 memories를 관리하는 방법을 설명하는 튜토리얼입니다.
ADK agent를 Memory Bank를 사용하도록 구성하면, agent가 Memory Bank에 대한 호출을 조율하여 장기 memories를 관리합니다.
튜토리얼은 다음 단계로 구성됩니다: 1) 로컬 ADK agent 및 runner 생성, 2) agent와 상호작용하여 세션 간 액세스 가능한 장기 memories를 동적으로 생성, 3) 정리.
ADK agent를 개발할 때는 Memory tool(예: PreloadMemoryTool)을 포함하여 agent가 memories를 검색하는 시기와 prompt에 memories를 포함하는 방법을 제어합니다.
VertexAiMemoryBankService는 ADK runner가 memories를 검색하는 데 사용하는 memory service입니다.
ADK Runtime(adk.Runner 또는 Agent Engine ADK template)은 agents, tools, callbacks의 실행을 조율합니다.
ADK는 주로 비동기 함수를 사용하므로, 표준 Python 스크립트로 실행하는 경우 asyncio.run()으로 async 함수 호출을 래핑해야 합니다.

---

Agent Development Kit (ADK) agent를 Memory Bank를 사용하도록 구성한 후, agent가 Memory Bank에 대한 호출을 조율하여 장기 memories를 관리합니다.

이 튜토리얼은 ADK와 함께 Memory Bank를 사용하여 장기 memories를 관리하는 방법을 시연합니다:

1. 로컬 ADK agent 및 runner를 생성합니다.
    ADK runners는 agent를 session 및 memory management를 제공하는 서비스에 연결합니다.

2. Agent와 상호작용하여 세션 간 액세스 가능한 장기 memories를 동적으로 생성합니다.

3. 정리합니다.

ADK orchestration 없이 Memory Bank에 직접 호출하려면 Quickstart with Agent Engine SDK를 참조하세요.
Agent Engine SDK를 사용하는 것은 Memory Bank가 memories를 생성하는 방법을 이해하거나 Memory Bank의 내용을 검사하는 데 유용합니다.

> Important: ADK는 주로 비동기 함수를 사용합니다. Colab과 같은 notebook에서 코드를 실행하는 경우, event loop가 이미 실행 중이므로 async 함수를 직접 await할 수 있습니다. 이 코드를 표준 Python 스크립트로 실행하는 경우, async 함수를 실행하기 위해 event loop를 생성하고 관리하기 위해 asyncio.run()으로 async 함수 호출을 래핑해야 합니다. 그렇지 않으면 'await' outside function과 같은 오류가 발생할 수 있습니다.

> ADK와 함께 Memory Bank를 사용하는 예제를 보려면 다음 환경 중 하나에서 "Get started with Memory Bank on ADK" notebook을 실행하세요:

## Before you begin

이 튜토리얼에서 설명하는 단계를 완료하려면 먼저 Set up for Memory Bank의 단계를 따라야 합니다.

> Note: 이미 Google Cloud Project가 있는 경우, "Google Cloud Project" 지침을 사용하여 project number와 location으로 가이드를 따를 수 있습니다. 처음 Google Cloud를 사용하는 경우, gmail 계정으로 가입하여 Express Mode Registration을 통해 청구 없이 Express Mode Project 및 API key를 얻은 다음, "Vertex AI Express Mode" 지침을 사용하여 가이드를 따를 수 있습니다.

## Set environment variables

## Create your ADK agent

1. ADK agent를 개발할 때, agent가 memories를 검색하는 시기와 prompt에 memories를 포함하는 방법을 제어하는 Memory tool을 포함하세요.
    예제 agent는 PreloadMemoryTool을 사용하며, 이는 각 턴 시작 시 항상 memories를 검색하고 system instruction에 memories를 포함합니다:

2. ADK runner가 memories를 검색하는 데 사용하는 VertexAiMemoryBankService memory service를 생성합니다.
    자체 ADK runtime을 정의하는 대신 Agent Engine ADK template을 사용하는 경우 이것은 선택 사항입니다.
    Memory Bank instance의 동작을 구성하려면 set up guide를 참조하세요.

VertexAiMemoryBankService는 ADK의 BaseMemoryService에 의해 정의되고 Agent Engine SDK와 다른 interface를 사용하는 Memory Bank 주변의 ADK wrapper입니다.
Agent Engine SDK를 사용하여 Memory Bank에 직접 API 호출을 할 수 있습니다.
VertexAiMemoryBankService interface는 다음을 포함합니다:

- memory_service.add_session_to_memory: 제공된 adk.Session을 source content로 사용하여 Memory Bank에 GenerateMemories 요청을 트리거합니다.
    이 메서드에 대한 호출은 ADK runner에 의해 조율되지 않습니다.
    ADK로 memory generation을 자동화하려면 자체 callback functions를 정의해야 합니다.

- memory_service.search_memory: 현재 user_id 및 app_name에 대한 관련 memories를 가져오기 위해 Memory Bank에 RetrieveMemories 요청을 트리거합니다.
    Agent에 Memory tool을 제공하면 이 메서드에 대한 호출은 ADK runner에 의해 조율됩니다.

3. Agents, tools, callbacks의 실행을 조율하는 ADK Runtime을 생성합니다.
    ADK Runner 설정은 사용하는 배포 환경에 따라 다릅니다:

- adk.Runner는 일반적으로 Colab과 같은 로컬 환경에서 사용됩니다.
    Agent Engine Runtime과 같은 대부분의 배포 옵션은 ADK를 위한 자체 runtime을 제공합니다.

- Agent Engine ADK template (AdkApp)은 로컬에서 사용하거나 ADK agent를 Agent Engine Runtime에 배포하는 데 사용할 수 있습니다.
    Agent Engine Runtime에 배포되면, Agent Engine ADK template은 VertexAiMemoryBankService를 기본 memory service로 사용하며, Memory Bank에 대해 Agent Engine Runtime과 동일한 Agent Engine instance를 사용합니다.
    이 경우 memory service를 명시적으로 제공할 필요가 없습니다.

    - Agent Engine Runtime 설정에 대한 자세한 내용(예: Memory Bank의 동작을 커스터마이징하는 방법)은 Configure Agent Engine을 참조하세요.

    - 다음 코드를 사용하여 ADK agent를 Agent Engine Runtime에 배포합니다:

    - Note: Express Mode 사용자는 ADK App을 배포하기 위해 Deploying from Source Files 지침을 따라야 합니다.

    - 로컬에서 실행할 때, ADK template은 InMemoryMemoryService를 기본 memory service로 사용합니다.
        그러나 기본 memory service를 재정의하여 VertexAiMemoryBankService를 사용할 수 있습니다:

```py
# Google Cloud Project 사용자용:
def memory_bank_service_builder():
    return VertexAiMemoryBankService(
        project="PROJECT_ID",
        location="LOCATION",
        agent_engine_id="AGENT_ENGINE_ID"
    )

adk_app = AdkApp(
    agent=adk_agent,
    # 기본 memory service를 오버라이드합니다.
    memory_service_builder=memory_bank_service_builder
)

async def call_agent(query, session_id, user_id):
    # adk_app은 로컬 agent입니다. 
    # Agent Engine Runtime에 배포하려면 `client.agent_engines.create(...)` 또는 `client.agent_engines.update(...)`로
    # Agent Engine instance를 생성(또는 업데이트)한 후 해당 instance를 호출하세요.
    async for event in adk_app.async_stream_query(
        user_id=user_id,
        session_id=session_id,
        message=query,
    ):
        print(event)
```

## Interact with your agent

Agent를 정의하고 Memory Bank를 설정한 후, agent와 상호작용할 수 있습니다.

1. 첫 번째 session을 생성합니다.
    사용자와의 첫 번째 session 동안 사용 가능한 memories가 없으므로, agent는 선호하는 temperature와 같은 사용자 선호도를 알지 못합니다:
    - Note: 사용되는 모델에 따라 agent 및 Memory Bank의 응답에 약간의 차이가 있을 수 있습니다.
    - adk.Runner를 사용할 때, ADK memory 및 session services를 직접 호출할 수 있습니다.
    - Agent Engine ADK template을 사용할 때, Agent Engine Runtime을 호출하여 memory 및 sessions와 상호작용할 수 있습니다.

2. 현재 session에 대한 memories를 생성합니다.
    Memory Bank가 대화에서 memories를 추출하면, 이들은 scope {"user_id": USER_ID, "app_name": APP_NAME} 아래에 저장됩니다.

3. 두 번째 session을 생성합니다.
    PreloadMemoryTool을 사용한 경우, agent는 각 턴 시작 시 memories를 검색하여 사용자가 이전에 agent에게 전달한 선호도에 액세스합니다.

```py
session = await session_service.create_session(
    app_name=app_name,
    user_id="USER_ID"
)

await call_agent("Fix the temperature!", session.id, "USER_ID")
# Agent 응답:  Setting temperature to 71 degrees.  Is that correct?

# memory_service.search_memory를 직접 호출하여 memories를 검색할 수도 있습니다:
await memory_service.search_memory(
    app_name="APP_NAME",
    user_id="USER_ID",
    query="Fix the temperature!",
)
```

```py
# 표준 Python script에서 실행하는 경우 `asyncio.run(agent_engine.async_add_session_to_memory(...))`를 사용하세요.
session = await agent_engine.async_create_session(user_id="USER_ID")

# 표준 Python script에서 실행하는 경우 `asyncio.run(call_agent(...))`를 사용하세요.
await call_agent("Fix the temperature!", session.get("id"), "USER_ID")
# Agent 응답:  Setting temperature to 71 degrees.  Is that correct?

# agent_engine.async_search_memory를 직접 호출하여 memories를 검색할 수도 있습니다.
# 또는 Memory Bank에 직접 호출해서 memories를 검색할 수 있습니다.
await agent_engine.async_search_memory(
    user_id="USER_ID",
    query="Fix the temperature!",
)
```

## Clean up
