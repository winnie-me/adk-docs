# Get started with Memory Bank for ADK agents in Google Kubernetes Engine

## 요약

이 문서는 ADK와 Vertex AI Agent Engine Sessions service 및 Vertex AI Agent Engine Memory Bank를 사용하여 단기 및 장기 memory를 가진 agent를 구축하고 Google Kubernetes Engine (GKE)에 배포하는 방법을 설명하는 튜토리얼입니다.
주요 내용으로는 Vertex AI Agent Engine에 agent 등록, Vertex AI Sessions를 사용한 ADK session 데이터 저장, ADK 및 Agent Engine Memory Bank를 사용한 memories 생성 및 검색, GKE에 agent 배포가 포함됩니다.
이 튜토리얼은 프로덕션 환경에서 확장 가능한 agent를 구축할 때 단기 memory(Sessions)와 장기 memory(Memory Bank)를 모두 활용하는 방법을 보여줍니다.

---

## Overview

이 튜토리얼은 ADK와 Vertex AI Agent Engine Sessions service 및 Vertex AI Agent Engine Memory Bank를 사용하여 단기 및 장기 memory를 가진 agent를 구축하고 Google Kubernetes Engine (GKE)에 배포하는 방법을 시연합니다.

이 튜토리얼은 다음을 다룹니다:

- Vertex AI Agent Engine에 agent 등록.
- Vertex AI Sessions를 사용한 ADK session 데이터 저장.
- ADK 및 Agent Engine Memory Bank를 사용한 memories 생성.
- ADK 및 Agent Engine Memory Bank를 사용한 memories 검색.
- GKE에 agent 배포.

## ADK Sessions as short-term memory

ADK agent와의 모든 사용자 상호작용은 session을 받으며, 해당 session은 ADK BaseSessionService에 의해 관리됩니다.
각 session은 채팅과 같은 다중 턴 대화의 기록 역할을 하며, session ID, user ID, event history(대화 스레드), state와 같은 중요한 필드를 포함합니다.

기본적으로 ADK는 InMemorySessionService를 사용하며, session 데이터를 메모리에 기록합니다.
이는 ADK의 runner가 종료되면 모든 session 데이터가 손실된다는 의미입니다.
그리고 ADK로 확장 가능한 프로덕션급 agent를 실행하는 경우, 여러 ADK agent 인스턴스가 있으면 사용자 요청이 항상 동일한 인스턴스에 도달한다고 보장할 수 없습니다.
이는 요청 1이 instance A로 가고 요청 2가 instance B로 가면, instance B는 instance A 내부에 저장된 메모리 내 session state를 갖지 않는다는 의미입니다.

따라서 프로덕션급 agent의 경우, agent의 runtime 외부에 session 데이터를 저장해야 합니다.
ADK는 이를 수행하는 두 가지 방법을 제공합니다:

- DatabaseSessionService: SQLLite, MySQL 또는 PostgreSQL과 같은 SQL 데이터베이스에 session 데이터를 저장합니다.
- VertexAISessionService: 확장 가능한 완전 관리형 Agent Engine Sessions service입니다.
이 notebook은 VertexAISessionService를 시작하는 방법을 보여줍니다.

## Long-term Memory for ADK Agents

ADK는 장기 memory service를 위한 기반을 제공합니다 - memories를 생성하고 검색하기 위한 인터페이스입니다.
BaseMemoryService는 이 검색 가능한 장기 지식 저장소를 관리하기 위한 인터페이스를 정의합니다.
주요 책임은 다음과 같습니다:

- 정보 수집 (add_session_to_memory): (일반적으로 완료된) Session의 내용을 가져와 장기 지식 저장소에 관련 정보를 추가합니다.
- 정보 검색 (search_memory): agent(일반적으로 Tool을 통해)가 지식 저장소를 쿼리하고 검색 쿼리를 기반으로 관련 스니펫 또는 context를 검색할 수 있게 합니다.

ADK는 또한 2개의 내장 memory tools를 제공합니다:

- PreloadMemory: 각 턴 시작 시 항상 memory를 검색합니다(callback과 유사).
- LoadMemory: agent가 도움이 될 것이라고 결정할 때 memory를 검색합니다.

기본적으로 ADK는 장기 memory service를 사용하지 않습니다.
지속성이 필요하지 않은 프로토타이핑 및 간단한 테스트 시나리오의 경우 InMemoryMemoryService를 활용할 수 있습니다.
모든 정보를 메모리에 지속하며, InMemorySessionService와 마찬가지로 ADK의 runner가 종료되면 모든 session 데이터가 손실됩니다.
메모리 내 sessions를 사용하면 events가 압축되지 않고 정보가 추출되지 않습니다.

ADK가 지원하는 또 다른 Memory Service는 VertexAiMemoryBankService입니다.
Vertex AI Memory Bank는 추출된 memories를 저장하며, 의미 있는 정보만 지속합니다.
모든 대화가 생성된 memories로 이어지는 것은 아닙니다.
또한 정보는 개별적이고 자체 포함된 memories로 압축됩니다.

### Getting started with VertexAISessionService and VertexAiMemoryBankService

Agent Engine Sessions와 Memory Bank를 시작하려면 먼저 Agent Engine을 생성해야 합니다.
이것은 몇 초만 걸립니다.

그 후, 각각의 ADK components를 통해 Vertex AI가 제공하는 sessions service와 memory bank를 사용하기 시작할 수 있습니다.

agent를 Agent Engine service에 배포하지 않습니다.
대신, Vertex AI Session Service와 Memory Bank가 agent와 연결하여 각각의 sessions와 memories를 저장할 수 있도록 Agent Engine resource만 등록합니다.

## Using Sessions and Memory in ADK agents

이제 agent를 Sessions와 Memory에 연결하여 memories를 agent가 가져와 추론에 사용할 수 있게 합니다.
이를 통해 agent가 새로운 빈 session에서 이전 sessions의 정보를 기억할 수 있습니다.

ADK의 내장 tools를 사용하여 memories를 가져와 prompt에 통합할 수 있습니다.
내장 memory tools를 사용할 때는 Agent를 생성할 때 memory tool을 제공하고 Runner를 정의할 때 memory service를 제공하는 것이 중요합니다.
마찬가지로 Runner도 session service가 필요합니다.

아래 코드는 각 agent 턴 후 memories를 생성하도록 보장하는 특수 callback(Agent의 after_agent_callback 인수)이 있는 간단한 weather agent를 시연합니다.
add_session_to_memory 함수가 이를 처리합니다.

또한 PreloadMemoryTool을 사용하므로 검색된 memories가 System Instructions에 추가됩니다.

## Running the Agent

agent를 실행하려면 ADK Runner 인스턴스가 필요합니다.

call_agent는 agent를 빠르게 테스트하는 데 도움이 되는 함수입니다.

요청할 때마다 새로운 session을 생성합니다.
따라서 기본 LLM은 사용자의 쿼리 자체와 PreloadMemoryTool에 의해 로드된 장기 memories에만 액세스할 수 있습니다.

먼저 agent가 답을 알고 있는 질문을 해봅시다.

이제 답할 수 없는 질문을 해봅시다.

agent는 New York 날씨에 대해서만 "알고" 있으므로 질문에 답할 수 없습니다.

하지만 이 상황(Seattle 날씨)에 대한 선호도를 표시할 수 있습니다.

이제 Seattle로 다시 시도해봅시다.

그리고 답을 얻었습니다!

Memory Bank는 sessions에 걸쳐 전달되는 memory를 생성했습니다.

## Deploying the Agent to GKE

> 배포에 대한 내용
