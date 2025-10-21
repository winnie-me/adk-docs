# Vertex AI Express Mode: Vertex AI Sessions와 Memory 무료 사용

## 요약

이 문서는 Google Cloud 프로젝트 없이도 `VertexAiSessionService`와 `VertexAiMemoryBankService`를 무료로 사용할 수 있는 Vertex AI Express Mode에 대해 설명합니다.

주요 내용:
- **Express Mode 가입**: 적격한 Gmail 계정으로 무료 가입 가능
- **Agent Engine 생성**: Gen AI SDK를 사용한 Agent Engine 생성 방법
- **Session 관리**: `VertexAiSessionService`를 사용한 세션 관리 (100개 세션, 10,000개 이벤트 제한)
- **Memory 관리**: `VertexAiMemoryBankService`를 사용한 메모리 관리 (200개 메모리 엔티티 제한)
- **실제 예제**: 날씨 agent 예제를 통한 Session과 Memory 활용

Express Mode는 90일간 유효하며 제한된 할당량이 있지만, ADK의 고급 기능을 무료로 체험할 수 있는 좋은 방법입니다.

---

`VertexAiSessionService` 또는 `VertexAiMemoryBankService`를 사용하고 싶지만 Google Cloud 프로젝트가 없다면, Vertex AI Express Mode에 가입하여 무료로 액세스하고 이러한 서비스를 체험해볼 수 있습니다! 적격한 ***gmail*** 계정으로 [여기](https://console.cloud.google.com/expressmode)에서 가입할 수 있습니다. Vertex AI Express mode에 대한 자세한 내용은 [개요 페이지](https://cloud.google.com/vertex-ai/generative-ai/docs/start/express-mode/overview)를 참조하세요.
가입 후 [API 키](https://cloud.google.com/vertex-ai/generative-ai/docs/start/express-mode/overview#api-keys)를 받으면 로컬 ADK agent와 함께 Vertex AI Session 및 Memory 서비스를 사용하기 시작할 수 있습니다!

!!! info Vertex AI Express mode 제한사항

    Vertex AI Express Mode는 무료 티어에서 특정 제한사항이 있습니다. 무료 Express mode 프로젝트는 90일간만 유효하며 제한된 할당량으로 선택된 서비스만 사용할 수 있습니다. 예를 들어, Agent Engine 수는 10개로 제한되며 Agent Engine 배포는 유료 티어에서만 가능합니다. 할당량 제한을 제거하고 Vertex AI의 모든 서비스를 사용하려면 Express Mode 프로젝트에 결제 계정을 추가하세요.

## Agent Engine 생성

`Session` 객체는 `AgentEngine`의 자식입니다. Vertex AI Express Mode를 사용할 때는 모든 `Session`과 `Memory` 객체를 관리할 빈 `AgentEngine` 부모를 생성할 수 있습니다.
먼저 환경 변수가 올바르게 설정되어 있는지 확인하세요. 예를 들어, Python에서:

```env title="weather_agent/.env"
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_EXPRESS_MODE_API_KEY_HERE
```

다음으로 Agent Engine 인스턴스를 생성할 수 있습니다. Gen AI SDK를 사용할 수 있습니다.

=== "Gen AI SDK"

    1. Gen AI SDK를 가져옵니다.

        ```py
        from google import genai
        ```

    2. Vertex AI를 True로 설정한 다음 `POST` 요청을 사용하여 Agent Engine 생성
        
        ```py
        # Gen AI SDK로 Agent Engine 생성
        client = genai.Client(vertexai=True)._api_client

        response = client.request(
            http_method='POST',
            path=f'reasoningEngines',
            request_dict={"displayName": "YOUR_AGENT_ENGINE_DISPLAY_NAME", "description": "YOUR_AGENT_ENGINE_DESCRIPTION"},
        )
        response
        ```

    3. `YOUR_AGENT_ENGINE_DISPLAY_NAME`과 `YOUR_AGENT_ENGINE_DESCRIPTION`을 사용 사례에 맞게 교체합니다.
    4. 응답에서 Agent Engine 이름과 ID 가져오기

        ```py
        APP_NAME = "/".join(response['name'].split("/")[:6])
        APP_ID = APP_NAME.split('/')[-1]
        ```

## `VertexAiSessionService`로 Session 관리

[`VertexAiSessionService`](session.md###sessionservice-implementations)는 Vertex AI Express mode API 키와 호환됩니다. 프로젝트나 위치 없이도 세션 객체를 초기화할 수 있습니다.

```py
# 요구사항: pip install google-adk[vertexai]
# 환경 변수 설정 추가:
# GOOGLE_GENAI_USE_VERTEXAI=TRUE
# GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_EXPRESS_MODE_API_KEY_HERE
from google.adk.sessions import VertexAiSessionService

# 이 서비스와 함께 사용되는 app_name은 Reasoning Engine ID 또는 이름이어야 함
APP_ID = "your-reasoning-engine-id"

# Vertex Express Mode로 초기화할 때는 프로젝트와 위치가 필요하지 않음
session_service = VertexAiSessionService(agent_engine_id=APP_ID)
# 서비스 메서드를 호출할 때 REASONING_ENGINE_APP_ID 사용, 예:
# session = await session_service.create_session(app_name=REASONING_ENGINE_APP_ID, user_id= ...)
```

!!! info Session Service 할당량

    무료 Express Mode 프로젝트의 경우 `VertexAiSessionService`는 다음 할당량을 가집니다:

    - 100개 Session 엔티티
    - 10,000개 Event 엔티티

## `VertexAiMemoryBankService`로 Memory 관리

[`VertexAiMemoryBankService`](memory.md###memoryservice-implementations)는 Vertex AI Express mode API 키와 호환됩니다. 프로젝트나 위치 없이도 메모리 객체를 초기화할 수 있습니다.

```py
# 요구사항: pip install google-adk[vertexai]
# 환경 변수 설정 추가:
# GOOGLE_GENAI_USE_VERTEXAI=TRUE
# GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_EXPRESS_MODE_API_KEY_HERE
from google.adk.sessions import VertexAiMemoryBankService

# 이 서비스와 함께 사용되는 app_name은 Reasoning Engine ID 또는 이름이어야 함
APP_ID = "your-reasoning-engine-id"

# Vertex Express Mode로 초기화할 때는 프로젝트와 위치가 필요하지 않음
memory_service = VertexAiMemoryBankService(agent_engine_id=APP_ID)
# Agent가 사용자에 대한 관련 세부사항을 기억할 수 있도록 해당 세션에서 메모리 생성
# memory = await memory_service.add_session_to_memory(session)
```

!!! info Memory Service 할당량

    무료 Express Mode 프로젝트의 경우 `VertexAiMemoryBankService`는 다음 할당량을 가집니다:

    - 200개 Memory 엔티티

## 코드 샘플: Vertex AI Express Mode를 사용한 Session과 Memory가 있는 날씨 Agent

이 샘플에서는 컨텍스트 관리를 위해 `VertexAiSessionService`와 `VertexAiMemoryBankService` 모두를 활용하는 날씨 agent를 생성하여 agent가 사용자 선호도와 대화를 회상할 수 있게 합니다!

**[Vertex AI Express Mode를 사용한 Session과 Memory가 있는 날씨 Agent](https://github.com/google/adk-docs/blob/main/examples/python/notebooks/express-mode-weather-agent.ipynb)**
