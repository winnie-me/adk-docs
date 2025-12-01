# Context Engineering

## 요약

이 문서는 Context Engineering의 개념과 중요성을 설명합니다. LLM은 본질적으로 stateless이며, 단일 API 호출의 "context window" 내에서 제공된 정보로만 추론과 인식이 제한됩니다. Stateful하고 지능적인 agents를 구축하려면 매 대화 턴마다 context를 구성해야 하며, 이 동적 조립과 관리를 Context Engineering이라고 합니다. Context Engineering은 전통적인 Prompt Engineering의 진화로, 전체 payload를 다루며 사용자, 대화 기록, 외부 데이터를 기반으로 state-aware prompt를 동적으로 구성합니다. Context는 Context to guide reasoning(System Instructions, Tool Definitions, Few-Shot Examples), Evidential & Factual Data(Long-Term Memory, External Knowledge, Tool Outputs, Sub-Agent Outputs, Artifacts), Immediate conversational information(Conversation History, State/Scratchpad, User's Prompt)로 구성됩니다. Context Engineering은 Fetch Context, Prepare Context, Invoke LLM and Tools, Upload Context의 연속적인 사이클로 구현됩니다. 이 lifecycle의 핵심은 sessions와 memory 두 가지 기본 구성 요소입니다.

---

LLM은 본질적으로 stateless입니다. 훈련 데이터 외부에서, 그들의 추론과 인식은 단일 API 호출의 "context window" 내에서 제공된 정보로 제한됩니다. 이것은 근본적인 문제를 제시합니다. AI agents는 취할 수 있는 행동을 식별하는 운영 지침, 추론할 증거 및 사실 데이터, 현재 작업을 정의하는 즉각적인 대화 정보를 갖춰야 하기 때문입니다. 기억하고, 학습하고, 상호작용을 개인화할 수 있는 stateful하고 지능적인 agents를 구축하려면, 개발자는 대화의 매 턴마다 이 context를 구성해야 합니다. LLM을 위한 정보의 이 동적 조립과 관리를 Context Engineering이라고 합니다.

Context Engineering은 전통적인 Prompt Engineering의 진화를 나타냅니다. Prompt engineering은 최적의 종종 정적인 system instructions를 제작하는 데 초점을 맞춥니다. 반대로, Context Engineering은 전체 payload를 다루며, 사용자, 대화 기록, 외부 데이터를 기반으로 state-aware prompt를 동적으로 구성합니다. 이것은 관련성을 최대화하면서 노이즈를 최소화하기 위해 다양한 유형의 정보를 전략적으로 선택, 요약, 주입하는 것을 포함합니다. RAG databases, session stores, memory managers와 같은 외부 시스템이 이 context의 많은 부분을 관리합니다. Agent framework는 이러한 시스템을 조율하여 context를 검색하고 최종 prompt로 조립해야 합니다.

Context Engineering을 agent를 위한 mise en place—요리사가 요리하기 전에 모든 재료를 모으고 준비하는 중요한 단계—로 생각하세요. 요리사에게 레시피(prompt)만 주면, 가지고 있는 무작위 재료로 괜찮은 식사를 만들 수 있습니다. 그러나 먼저 모든 올바른 고품질 재료, 전문화된 도구, 프레젠테이션 스타일에 대한 명확한 이해를 보장하면, 그들은 신뢰할 수 있게 훌륭하고 맞춤화된 결과를 생산할 수 있습니다. Context engineering의 목표는 모델이 작업을 완료하는 데 가장 관련 있는 정보를 더 많지도 적지도 않게 보장하는 것입니다.

Context Engineering은 다양한 구성 요소를 포함할 수 있는 복잡한 payload의 조립을 관리합니다:

• Context to guide reasoning은 agent의 기본 추론 패턴과 사용 가능한 행동을 정의하여 그 행동을 지시합니다:
    • System Instructions: Agent의 페르소나, 기능, 제약을 정의하는 고수준 지시사항입니다.
    • Tool Definitions: Agent가 외부 세계와 상호작용하는 데 사용할 수 있는 API 또는 함수에 대한 Schemas입니다.
    • Few-Shot Examples: In-context learning을 통해 모델의 추론 프로세스를 안내하는 큐레이션된 예제입니다.
• Evidential & Factual Data는 agent가 추론하는 실질적인 데이터로, 사전 존재하는 지식과 특정 작업을 위해 동적으로 검색된 정보를 포함합니다. 이것은 agent의 응답에 대한 '증거' 역할을 합니다:
    • Long-Term Memory: 여러 세션에 걸쳐 수집된 사용자 또는 주제에 대한 지속된 지식입니다.
    • External Knowledge: 데이터베이스나 문서에서 검색된 정보로, 종종 Retrieval-Augmented Generation (RAG)을 사용합니다.
    • Tool Outputs: Tool에 의해 반환된 데이터 또는 결과입니다.
    • Sub-Agent Outputs: 특정 하위 작업을 위임받은 전문화된 agents에 의해 반환된 결론 또는 결과입니다.
        • Artifacts: 사용자 또는 세션과 관련된 비텍스트 데이터(예: 파일, 이미지)입니다.
• Immediate conversational information은 agent를 현재 상호작용에 기반을 두게 하며, 즉각적인 작업을 정의합니다:
    • Conversation History: 현재 상호작용의 턴별 기록입니다.
    • State / Scratchpad: Agent가 즉각적인 추론 프로세스에 사용하는 임시 진행 중인 정보 또는 계산입니다.
    • User's Prompt: 다뤄야 할 즉각적인 쿼리입니다.

Context의 동적 구성이 중요합니다. 예를 들어, Memories는 정적이 아닙니다. 사용자가 agent와 상호작용하거나 새로운 데이터가 수집됨에 따라 선택적으로 검색되고 업데이트되어야 합니다. 또한, 효과적인 추론은 종종 in-context learning(LLM이 prompt의 시연에서 작업을 수행하는 방법을 학습하는 프로세스)에 의존합니다. In-context learning은 agent가 하드코딩된 것에 의존하는 대신 현재 작업과 관련된 few-shot examples를 사용할 때 더 효과적일 수 있습니다. 마찬가지로, 외부 지식은 사용자의 즉각적인 쿼리를 기반으로 RAG tools에 의해 검색됩니다.

Context-aware agent를 구축하는 데 있어 가장 중요한 도전 과제 중 하나는 계속 성장하는 대화 기록을 관리하는 것입니다. 이론적으로, 큰 context window를 가진 모델은 광범위한 기록을 처리할 수 있습니다. 실제로는 context가 성장함에 따라 비용과 지연 시간이 증가합니다. 또한, 모델은 "context rot"를 겪을 수 있습니다. 이것은 context가 성장함에 따라 중요한 정보에 주의를 기울이는 능력이 감소하는 현상입니다. Context Engineering은 요약, 선택적 가지치기, 또는 기타 compaction 기법과 같은 전략을 사용하여 기록을 동적으로 변형함으로써 이를 직접 해결하여, 전체 token 수를 관리하면서 중요한 정보를 보존하고, 궁극적으로 더 견고하고 개인화된 AI 경험으로 이어집니다.

이 실천은 대화의 각 턴에 대해 agent의 운영 루프 내에서 연속적인 사이클로 나타납니다:

(그림: Figure 1. Flow of context management for agents)

1. Fetch Context: Agent는 context를 검색하는 것으로 시작합니다—예: 사용자 memories, RAG documents, 최근 대화 events. 동적 context 검색을 위해, agent는 사용자 쿼리와 기타 metadata를 사용하여 검색할 정보를 식별합니다.
2. Prepare Context: Agent framework는 LLM 호출을 위한 전체 prompt를 동적으로 구성합니다. 개별 API 호출은 비동기일 수 있지만, context 준비는 blocking, "hot-path" 프로세스입니다. Context가 준비될 때까지 agent는 진행할 수 없습니다.
3. Invoke LLM and Tools: Agent는 사용자를 위한 최종 응답이 생성될 때까지 LLM과 필요한 tools를 반복적으로 호출합니다. Tool 및 모델 출력이 context에 추가됩니다.
4. Upload Context: 턴 동안 수집된 새로운 정보가 영구 저장소에 업로드됩니다. 이것은 종종 "background" 프로세스로, agent가 실행을 완료하는 동안 memory consolidation 또는 기타 후처리가 비동기적으로 발생할 수 있게 합니다.

이 lifecycle의 핵심은 두 가지 기본 구성 요소입니다: sessions와 memory. Session은 단일 대화의 턴별 state를 관리합니다. 반대로, Memory는 장기 지속성을 위한 메커니즘을 제공하여 여러 세션에 걸쳐 핵심 정보를 캡처하고 통합합니다.

Session을 특정 프로젝트에 사용하는 작업대나 책상으로 생각할 수 있습니다. 작업하는 동안, 그것은 모든 필요한 도구, 노트, 참고 자료로 덮여 있습니다. 모든 것이 즉시 접근 가능하지만 임시적이며 현재 작업에 특정적입니다. 프로젝트가 완료되면, 전체 지저분한 책상을 저장소에 밀어넣지 않습니다. 대신, memory를 생성하는 프로세스를 시작합니다. 이것은 정리된 파일 캐비닛과 같습니다. 책상의 자료를 검토하고, 초안과 중복된 노트를 버리고, 가장 중요한 최종 문서만 레이블이 붙은 폴더에 파일로 정리합니다. 이것은 파일 캐비닛이 작업대의 일시적인 혼란으로 어수선해지지 않고 모든 미래 프로젝트를 위한 깨끗하고 신뢰할 수 있으며 효율적인 진실의 소스로 남아있도록 보장합니다. 이 비유는 효과적인 agent가 작동하는 방식을 직접 반영합니다: session은 단일 대화를 위한 임시 작업대 역할을 하고, agent의 memory는 신중하게 정리된 파일 캐비닛으로, 향후 상호작용 중에 핵심 정보를 기억할 수 있게 합니다.

Context engineering의 이 고수준 개요를 기반으로, 이제 두 가지 핵심 구성 요소인 sessions와 memory를 탐색할 수 있으며, sessions부터 시작합니다.
