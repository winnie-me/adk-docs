# Vertex AI Agent Engine Memory Bank 개요

## 요약

이 문서는 Vertex AI Agent Engine Memory Bank에 대한 종합 개요를 제공합니다.
Memory Bank는 사용자와 agent 간의 대화를 기반으로 장기 memories를 동적으로 생성할 수 있게 하는 서비스입니다.
주요 기능으로는 Memory generation(Memory Extraction, Memory Consolidation, Asynchronous Generation, Customizable Extraction, Multimodal Understanding), Managed Storage and Retrieval(Data isolation, Persistent Storage, Similarity Search, Automatic Expiration, Memory Revisions), Agent integration(ADK Integration, Other frameworks)이 있습니다.
Memory Bank는 stateless agent 상호작용을 stateful, contextual 경험으로 변환하여 agent가 기억하고, 학습하고, 시간이 지남에 따라 적응할 수 있게 합니다.
주요 사용 사례는 Long-Term Personalization, LLM-driven Knowledge Extraction, Dynamic & Evolving Context입니다.
Memory Bank는 Vertex AI Agent Engine Sessions와 함께 사용하여 대화 기록에서 memories를 생성하고 검색할 수 있습니다.
또한 prompt injection 및 memory poisoning과 같은 보안 위험을 고려해야 하며, Model Armor, Adversarial testing, Sandbox execution을 통해 완화할 수 있습니다.

---

> Preview
> 이 기능은 Service Specific Terms의 General Service Terms 섹션에 있는 "Pre-GA Offerings Terms"의 적용을 받습니다.
Pre-GA 기능은 "있는 그대로" 제공되며 제한적인 지원을 받을 수 있습니다.
자세한 내용은 launch stage descriptions을 참조하세요.

Vertex AI Agent Engine Memory Bank를 사용하면 사용자와 agent 간의 대화를 기반으로 장기 memories를 동적으로 생성할 수 있습니다.
장기 memories는 특정 사용자에 대해 여러 세션에 걸쳐 액세스할 수 있는 개인화된 정보입니다.
Agent는 memories를 사용하여 사용자에 대한 응답을 개인화하고 cross-session continuity를 생성할 수 있습니다.

## Overview

Memory Bank는 memories를 관리하여 agent가 사용자와 상호작용하는 방식을 개인화하고 context window를 관리할 수 있도록 도와줍니다.
각 scope에 대해 Memory Bank는 격리된 memories 컬렉션을 유지합니다.
각 memory는 agent가 사용할 수 있는 context를 확장하는 데 사용할 수 있는 독립적이고 자체 포함된 정보 조각입니다.
예를 들어:

```json
{
  "name": "projects/.../locations/.../reasoningEngines/.../memories/...",
  "scope": {
    "agent_name": "My agent",
    "user": "my user ID"
  },
  "fact": "I use Memory Bank to manage my memories."
}
```

Memory Bank는 다음 기능을 포함합니다:

- Memory generation: Large language model (LLM)을 사용하여 memories를 생성, 정제 및 관리합니다.

    - Memory Extraction: Source data에서 가장 의미 있는 정보만 추출하여 memories로 지속합니다.

    - Memory Consolidation: 새로 추출된 정보를 기존 memories와 통합하여 새로운 정보가 수집됨에 따라 memories가 진화할 수 있게 합니다.
        Pre-extracted memories(agent 또는 human-in-the-loop이 의미 있다고 간주하는 정보와 같은)를 기존 memories와 통합할 수도 있습니다.

    - Asynchronous Generation: Background에서 memories를 생성하여 agent가 memory generation이 완료될 때까지 기다릴 필요가 없습니다.

    - Customizable Extraction: 특정 topics와 few-shot examples를 제공하여 Memory Bank가 의미 있다고 간주하는 정보를 구성합니다.

    - Multimodal Understanding: Multimodal 정보를 처리하여 텍스트 인사이트를 생성하고 지속합니다.

- Managed Storage and Retrieval: 완전히 관리되는, 지속적이고 액세스 가능한 memory store의 이점을 누립니다.

    - Data isolation across identities: Memory consolidation 및 retrieval은 특정 identity로 격리됩니다.

    - Persistent and Accessible Storage: Vertex AI Agent Engine Runtime, 로컬 환경 또는 기타 배포 옵션을 포함한 여러 환경에서 액세스할 수 있는 memories를 저장합니다.

    - Similarity Search: 특정 identity로 범위가 지정된 similarity search를 사용하여 memories를 검색합니다.

    - Automatic Expiration: Memories에 time to live (TTL)을 설정하여 오래된 정보가 자동으로 삭제되도록 합니다.
        Memory Bank instance를 구성하여 삽입되거나 생성된 memories에 TTL이 자동으로 적용되도록 합니다.

    - Memory Revisions: 새로운 정보가 수집됨에 따라 memories가 어떻게 변환되는지 검사할 수 있도록 memory revisions를 자동으로 생성하고 유지합니다.

- Agent integration: Memory Bank를 agent에 연결하여 memories 생성 및 검색에 대한 호출을 조율할 수 있게 합니다.

    - Agent Development Kit (ADK) Integration: 내장된 ADK tools 및 VertexAiMemoryBankService를 사용하여 ADK 기반 agent에서 호출을 조율하여 Memory Bank에서 읽고 쓸 수 있습니다.

    - Other frameworks: Memory Bank 코드를 tools 및 callbacks로 래핑하여 memory generation 및 retrieval을 조율합니다.

## Use cases

Memory Bank를 사용하여 stateless agent 상호작용을 agent가 기억하고, 학습하고, 시간이 지남에 따라 적응하는 stateful, contextual 경험으로 변환할 수 있습니다.
Memory Bank는 다음이 필요한 애플리케이션에 이상적입니다:

- Long-Term Personalization: 개별 사용자에게 맞춤화된 경험을 구축합니다.
    Memory Bank는 memories를 특정 identity로 범위를 지정하여 agent가 여러 세션에 걸쳐 사용자의 선호도, 기록 및 주요 세부 사항을 기억할 수 있게 합니다.

    - Example: 사용자의 과거 지원 티켓 및 제품 선호도에서 주요 정보를 기억하여 다시 물어볼 필요 없이 작동하는 고객 서비스 agent.

- LLM-driven Knowledge Extraction: 수동 개입 없이 대화 또는 multimodal content에서 가장 중요한 정보를 자동으로 식별하고 지속해야 할 때 사용합니다.

    - Example: 일련의 기술 논문을 읽고 주요 발견, 방법론 및 결론의 통합 memory를 구축하는 연구 agent.

- Dynamic & Evolving Context: 정적이지 않은 지식 소스가 필요할 때 Memory Bank를 사용합니다.
    Memory Bank는 agent에서 새로운 정보를 지속적으로 통합하고, 새로운 데이터를 사용할 수 있게 되면 저장된 memories를 정제하고 업데이트하도록 설계되었습니다.
    이를 통해 agent가 의존하는 context가 항상 최신이고 정확하도록 보장합니다.
    RAG는 정적이고 외부 지식 기반을 가지는 반면, Memory Bank는 agent가 제공하는 context를 기반으로 진화할 수 있습니다.

## Example usage

그림: Vertex AI Agent Engine Memory Bank conceptual overview

다음 프로세스를 사용하여 저장된 sessions에서 memories를 생성하기 위해 Vertex AI Agent Engine Sessions와 함께 Memory Bank를 사용할 수 있습니다:

1. (Sessions) CreateSession: 각 대화 시작 시 새 session을 생성합니다.
    Agent가 사용하는 대화 기록은 이 session으로 범위가 지정됩니다.
    Session은 사용자와 agent 간의 상호작용에 대한 메시지 및 작업(SessionEvents)의 시간순 시퀀스를 포함합니다.
    모든 sessions는 user ID를 가져야 합니다.
    이 session에 대해 추출된 memories(GenerateMemories 참조)는 이 사용자에 매핑됩니다.

2. (Sessions) AppendEvent: 사용자가 agent와 상호작용할 때 events(사용자 메시지, agent 응답, tool actions 등)가 Sessions에 업로드됩니다.
    Events는 대화 기록을 지속하고 memories를 생성하는 데 사용할 수 있는 대화 기록을 만듭니다.

3. (Sessions) ListEvents: 사용자가 agent와 상호작용할 때, agent는 대화 기록을 검색합니다.

4. (Memory Bank) Generate or create memories:

    - GenerateMemories: 지정된 간격(예: 모든 세션 종료 시 또는 모든 턴 종료 시)에서 agent는 대화 기록을 사용하여 memories가 생성되도록 트리거할 수 있습니다.
        사용자에 대한 사실이 대화 기록에서 자동으로 추출되어 현재 또는 향후 세션에서 사용할 수 있게 됩니다.

    - CreateMemory: Agent가 Memory Bank에 memories를 직접 쓸 수 있습니다.
        예를 들어, agent는 memory가 작성되어야 하는 시기와 저장해야 하는 정보를 결정할 수 있습니다(memory-as-a-tool).
        Agent가 추출되는 사실을 더 많이 제어하도록 하려면 CreateMemory를 사용하세요.

5. (Memory Bank) RetrieveMemories: 사용자가 agent와 상호작용할 때, agent는 해당 사용자에 대해 저장된 memories를 검색할 수 있습니다.
    모든 memories를 검색하거나(간단한 retrieval) 현재 대화와 가장 관련된 memories만 검색할 수 있습니다(similarity search retrieval).
    그런 다음 검색된 memories를 prompt에 삽입할 수 있습니다.

## Quickstarts

<https://docs.cloud.google.com/agent-builder/agent-engine/memory-bank/quickstart-adk>

## Security risks of prompt injection

Vertex AI shared responsibility에 설명된 보안 책임 외에도, 장기 memories를 사용할 때 agent에 영향을 줄 수 있는 prompt injection 및 memory poisoning의 위험을 고려하세요.
Memory poisoning은 Memory Bank에 잘못된 정보가 저장될 때 발생합니다.
Agent는 이후 세션에서 이 잘못되었거나 악의적인 정보를 기반으로 작동할 수 있습니다.

Memory poisoning의 위험을 완화하기 위해 다음을 수행할 수 있습니다:

- Model Armor: Memory Bank로 전송되거나 agent에서 전송되는 prompts를 검사하기 위해 Model Armor를 사용합니다.

- Adversarial testing: 공격을 시뮬레이션하여 LLM 애플리케이션의 prompt injection 취약점을 사전에 테스트합니다.
    이것은 일반적으로 "red teaming"으로 알려져 있습니다.

- Sandbox execution: Agent가 외부 또는 중요한 시스템을 실행하거나 상호작용할 수 있는 기능이 있는 경우, 이러한 작업은 엄격한 액세스 제어 및 human review가 있는 sandboxed 환경에서 수행되어야 합니다.

자세한 내용은 Google's Approach for Secure AI Agents를 참조하세요.

- 다음 페이지
  - Set up Memory Bank
  - Generate memories
  - Fetch memories
  - Memory revisions
