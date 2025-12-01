# Troubleshooting for Memory Bank

## 요약

이 문서는 Vertex AI Agent Engine Memory Bank 사용 시 발생하는 일반적인 문제를 해결하는 방법을 설명합니다.

**주요 내용:**

- **문제 진단**: Memory generation이 실행되지 않거나 memories가 생성되지 않는 경우의 원인 파악
- **문제 해결 단계**: Memory generation trigger 확인 → LRO 완료 확인 → 오류 확인 → 대화 내용의 의미성 확인
- **일반적인 오류**: Resource exhausted errors, Invalid source data
- **커스터마이징**: Memory topics와 few-shot examples를 통한 Memory Bank 설정 조정

**핵심 개념:**

- Memory generation은 LRO(Long-Running Operation)이며 완료까지 시간이 걸릴 수 있음
- ADK의 `VertexAiMemoryBankService`는 자동으로 memory generation을 트리거하지 않음
- Memory Bank는 "memory topics"를 사용하여 지속할 정보를 식별함
- 대화 내용이 구성된 topics와 일치하지 않으면 memories가 생성되지 않음

---

이 문서는 Vertex AI Agent Engine Memory Bank 사용 시 발생하는 일반적인 문제를 해결하는 방법을 보여줍니다.

## No memories were generated

Memory generation 프로세스에는 중요한 단계가 포함됩니다: source content의 정보가 지속할 만큼 의미 있는지 판단하는 것입니다.
빈 응답은 프로세스가 성공적으로 실행되었지만 저장 기준을 충족하는 정보를 찾지 못했다는 것을 나타냅니다.
Memories가 생성될 것으로 예상했다면, 이 가이드는 잠재적인 오류나 잘못된 구성을 식별하는 데 도움이 될 수 있습니다.

Memories가 생성되지 않는 이유를 해결하려면 다음 단계를 순서대로 따르세요:

### Check if memory generation was triggered

먼저 memory generation 프로세스가 실제로 시작되었는지 확인하세요.
Memory generation은 GenerateMemories (`client.agent_engines.memories.generate(...)`)를 호출하여 시작됩니다.

ADK의 `VertexAiMemoryBankService`를 사용하는 경우, memory generation은 자동으로 트리거되지 않습니다.
Agent나 애플리케이션이 프로세스를 트리거하기 위해 `add_session_to_memory` 메서드를 명시적으로 호출했는지 확인해야 합니다.

`add_session_to_memory`는 Session 객체를 입력으로 받아 session의 events를 memory generation을 위한 data source로 사용합니다.
Session 객체에 events가 채워져 있을 때만 Memory Bank instance를 호출합니다.
ADK 애플리케이션이나 agent가 `add_session_to_memory`를 호출하지만 memory generation이 트리거되지 않은 경우, Session 객체의 events가 채워지지 않았을 수 있습니다.
특히 `adk.Runner`를 사용하는 경우, session과 상호작용했더라도 이런 일이 발생할 수 있습니다.
이 문제를 해결하려면 `add_session_to_memory`를 호출하는 환경에서 session과 그 events를 가져오세요:

### Verify that the memory generation LRO is complete

Memory generation은 long-running operation (LRO)이며 완료하는 데 몇 초가 걸릴 수 있습니다.
정확한 지연 시간은 입력 대화의 길이와 처리되는 정보의 복잡성에 따라 다릅니다.

Agent Engine SDK를 사용할 때, memory generation은 기본적으로 blocking operation입니다.
따라서 `client.generate_memories(...)`는 memory generation LRO가 완료될 때까지 코드 실행을 차단합니다.

ADK의 `VertexAiMemoryBankService`를 사용할 때, `add_session_to_memory`는 non-blocking operation입니다.
Memory generation만 트리거하며 LRO 완료를 기다리지 않습니다.

### Look for errors in the operation response

LRO 응답에는 memory generation이 성공하지 못했다는 것을 나타내는 오류 메시지가 포함될 수 있습니다.
예를 들어:

일반적인 오류는 다음과 같습니다:

- Pay-as-you-go를 사용할 때 Gemini에 대한 resource exhausted errors.
  Dynamic shared quota (DSQ)를 사용하면 사용량에 대한 사전 정의된 quota 제한이 없습니다.
  Memory Bank의 고가용성을 보장하고 프로덕션 워크로드에 대한 예측 가능한 서비스 수준을 얻으려면 Provisioned Throughput을 참조하세요.

- Invalid source data, 예를 들어 Content에서 model과 user 이외의 roles를 사용하는 경우.

### Determine if the conversation was meaningful

프로세스가 트리거되었고, 성공적으로 완료되었으며, 오류가 발생하지 않았다면, Memory Bank가 source conversation의 정보가 지속할 만큼 의미 있지 않다고 판단했을 가능성이 높습니다.

Memory Bank는 "memory topics"를 사용하여 어떤 정보가 의미 있는지 식별합니다.
대화 내용이 구성된 topics와 일치하지 않으면 memories가 생성되지 않습니다.

정보가 지속되었어야 한다고 생각한다면, Memory Bank instance의 구성을 커스터마이징하여 기대치에 더 잘 맞출 수 있습니다.

Memory topics를 구성하면 어떤 정보가 지속되어야 하는지 정의할 수 있습니다.
Few-shot examples를 구성하면 Memory Bank instance가 어떤 정보가 지속되어야 하는지, 어떤 표현으로 지속되어야 하는지의 뉘앙스를 학습하여 기대치에 적응하도록 도와줍니다.
Memory Bank를 커스터마이징하는 것을 두 단계로 생각할 수 있습니다: Telling과 Showing.
Memory Topics는 Memory Bank에게 어떤 정보를 지속해야 하는지 알려줍니다.
Few-shots는 Memory Bank에게 어떤 종류의 정보가 특정 memory로 이어져야 하는지 보여주어, 이해하기를 기대하는 패턴, 뉘앙스, 표현을 학습하도록 도와줍니다.
