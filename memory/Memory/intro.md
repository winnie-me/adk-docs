# Memory

## 요약

이 문서는 AI agent에서 Memory의 개념과 역할을 설명합니다. Memory는 대화나 데이터 소스에서 추출된 의미 있는 정보의 스냅샷으로, 세션 간 지속되어 연속적이고 개인화된 경험을 제공합니다. Memory manager는 multi-agent 상호 운용성을 위한 기반을 제공하며, framework-agnostic 데이터 구조를 사용합니다. Memory 시스템은 Personalization, Context Window Management, Data Mining and Insight, Agent Self-Improvement 등의 핵심 기능을 제공합니다. Memory 생성과 활용은 User, Agent, Agent Framework, Session Storage, Memory Manager의 5가지 컴포넌트가 협력하는 과정입니다. 또한 이 문서는 Memory와 RAG(Retrieval-Augmented Generation)의 차이를 설명하며, RAG는 정적 외부 데이터를 다루고 Memory는 동적 사용자별 context를 관리한다는 점을 강조합니다.

---

Memory와 Sessions는 깊은 공생 관계를 공유합니다: sessions는 memories를 생성하기 위한 주요 데이터 소스이며, memories는 session의 크기를 관리하는 핵심 전략입니다. Memory는 대화나 데이터 소스에서 추출된 의미 있는 정보의 스냅샷입니다. 중요한 context를 보존하는 압축된 표현으로, 향후 상호작용에 유용합니다. 일반적으로 memories는 세션 간 지속되어 연속적이고 개인화된 경험을 제공합니다.

전문화되고 분리된 서비스로서 "memory manager"는 multi-agent 상호 운용성을 위한 기반을 제공합니다. Memory managers는 단순한 문자열과 딕셔너리와 같은 framework-agnostic 데이터 구조를 자주 사용합니다. 이를 통해 서로 다른 framework로 구축된 agents가 단일 memory store에 연결되어, 연결된 모든 agent가 활용할 수 있는 공유 지식 기반을 만들 수 있습니다.

참고: 일부 framework는 Sessions나 문자 그대로의 대화를 "short-term memory"라고 부를 수도 있습니다. 이 백서에서는 memories를 추출된 정보로 정의하며, 턴별 대화의 원시 대화록이 아닙니다.

Memories를 저장하고 검색하는 것은 정교하고 지능적인 agents를 구축하는 데 중요합니다. 강력한 memory 시스템은 기본 챗봇을 진정한 지능형 agent로 변환하여 여러 핵심 기능을 제공합니다:

• Personalization: 가장 일반적인 사용 사례는 사용자 선호도, 사실, 과거 상호작용을 기억하여 향후 응답을 맞춤화하는 것입니다. 예를 들어, 사용자가 좋아하는 스포츠 팀이나 비행기에서 선호하는 좌석을 기억하면 더 도움이 되고 개인적인 경험을 만듭니다.
• Context Window Management: 대화가 길어질수록 전체 기록이 LLM의 context window를 초과할 수 있습니다. Memory 시스템은 요약을 생성하거나 핵심 사실을 추출하여 이 기록을 압축할 수 있으며, 매 턴마다 수천 개의 token을 보내지 않고도 context를 보존합니다. 이는 비용과 지연 시간을 모두 줄입니다.
• Data Mining and Insight: 많은 사용자에 걸쳐 저장된 memories를 분석하면(집계되고 프라이버시를 보존하는 방식으로) 노이즈에서 인사이트를 추출할 수 있습니다. 예를 들어, 소매 챗봇은 많은 사용자가 특정 제품의 반품 정책에 대해 묻고 있다는 것을 식별하여 잠재적인 문제를 표시할 수 있습니다.
• Agent Self-Improvement and Adaptation: Agent는 이전 실행에서 학습하여 자체 성능에 대한 procedural memories를 생성합니다—어떤 전략, 도구, 또는 추론 경로가 성공적인 결과로 이어졌는지 기록합니다. 이를 통해 agent는 효과적인 솔루션의 플레이북을 구축할 수 있으며, 시간이 지남에 따라 문제 해결을 적응하고 개선할 수 있습니다.

AI 시스템에서 memory를 생성, 저장, 활용하는 것은 협력적인 프로세스입니다. 스택의 각 컴포넌트—최종 사용자부터 개발자 코드까지—는 고유한 역할을 수행합니다.

1. The User: Memories를 위한 원시 소스 데이터를 제공합니다. 일부 시스템에서는 사용자가 직접 memories를 제공할 수 있습니다(예: 양식을 통해).
2. The Agent (Developer Logic): 무엇을, 언제 기억할지 결정하는 방법을 구성하고, memory manager에 대한 호출을 조율합니다. 간단한 아키텍처에서는 개발자가 memory가 *항상* 검색되고 *항상* 생성되도록 트리거되는 로직을 구현할 수 있습니다. 더 고급 아키텍처에서는 개발자가 memory-as-a-tool을 구현할 수 있으며, 여기서 agent(LLM을 통해)는 memory를 검색하거나 생성해야 할 때를 결정합니다.
3. The Agent Framework (예: ADK, LangGraph): Memory 상호작용을 위한 구조와 도구를 제공합니다. Framework는 배관 역할을 합니다. 개발자의 로직이 conversation history에 액세스하고 memory manager와 상호작용할 수 있는 방법을 정의하지만, 장기 저장 자체를 관리하지는 않습니다. 또한 검색된 memories를 context window에 채우는 방법을 정의합니다.
4. The Session Storage (예: Agent Engine Sessions, Spanner, Redis): Session의 턴별 대화를 저장합니다. 원시 대화는 memories를 생성하기 위해 memory manager에 수집됩니다.
5. The Memory Manager (예: Agent Engine Memory Bank, Mem0, Zep): Memories의 저장, 검색, 압축을 처리합니다. Memories를 저장하고 검색하는 메커니즘은 사용되는 provider에 따라 다릅니다. 이것은 agent가 식별한 잠재적 memory를 가져와 전체 lifecycle을 처리하는 전문화된 서비스 또는 컴포넌트입니다.

• Extraction은 소스 데이터에서 핵심 정보를 추출합니다.
• Consolidation은 중복 엔티티를 병합하기 위해 memories를 큐레이션합니다.
• Storage는 memory를 영구 데이터베이스에 지속시킵니다.
• Retrieval은 새로운 상호작용을 위한 context를 제공하기 위해 관련 memories를 가져옵니다.

(그림: Figure 5: The flow of information between sessions, memory, and external knowledge)

책임의 분리는 개발자가 memory 지속성과 관리를 위한 복잡한 기본 인프라를 구축할 필요 없이 agent의 고유한 로직에 집중할 수 있도록 합니다. Memory manager는 수동적인 vector database가 아닌 능동적인 시스템이라는 점을 인식하는 것이 중요합니다. 검색을 위해 similarity search를 사용하지만, 핵심 가치는 시간이 지남에 따라 memories를 지능적으로 추출, 통합, 큐레이션하는 능력에 있습니다. Agent Engine Memory Bank와 같은 관리형 memory 서비스는 memory 생성 및 저장의 전체 lifecycle을 처리하여 agent의 핵심 로직에 집중할 수 있도록 해줍니다.

이 검색 기능은 memory가 다른 핵심 아키텍처 패턴인 Retrieval-Augmented Generation (RAG)와 자주 비교되는 이유이기도 합니다. 그러나 그들은 서로 다른 아키텍처 원칙에 기반을 두고 있습니다. RAG는 정적이고 외부 데이터를 처리하는 반면, Memory는 동적이고 사용자별 context를 큐레이션합니다. 그들은 두 가지 구별되고 상호 보완적인 역할을 수행합니다: RAG는 agent를 사실에 대한 전문가로 만들고, memory는 사용자에 대한 전문가로 만듭니다. 다음 차트는 그들의 고수준 차이를 분석합니다:

(Table 1: Comparison of RAG engines and memory managers)

차이를 이해하는 유용한 방법은 RAG를 agent의 연구 사서로, memory manager를 개인 비서로 생각하는 것입니다.

연구 사서(RAG)는 백과사전, 교과서, 공식 문서로 가득 찬 광대한 공공 도서관에서 일합니다. Agent가 제품의 기술 사양이나 역사적 날짜와 같은 확립된 사실이 필요할 때, 사서에게 상담합니다. 사서는 이 정적이고 공유되며 권위 있는 지식 기반에서 정보를 검색하여 일관되고 사실적인 답변을 제공합니다. 사서는 세계의 사실에 대한 전문가이지만, 질문을 하는 사용자에 대한 개인적인 정보는 전혀 모릅니다.

반대로, 개인 비서(memory)는 agent를 따라다니며 개인 노트북을 가지고 있어 특정 사용자와의 모든 상호작용의 세부 사항을 기록합니다. 이 노트북은 동적이고 매우 격리되어 있으며, 개인 선호도, 과거 대화, 진화하는 목표를 포함합니다. Agent가 사용자가 좋아하는 스포츠 팀이나 지난주 프로젝트 토론의 context를 기억해야 할 때, 비서에게 의존합니다. 비서의 전문성은 전역 사실이 아니라 사용자 자신에 있습니다.

궁극적으로, 진정한 지능형 agent는 둘 다 필요합니다. RAG는 세계에 대한 전문 지식을 제공하고, memory는 서비스하는 사용자에 대한 전문적인 이해를 제공합니다.

다음 섹션은 memory 개념을 핵심 컴포넌트를 검토하여 해체합니다: 저장하는 정보의 유형, 조직을 위한 패턴, 저장 및 생성을 위한 메커니즘, 범위의 전략적 정의, 그리고 멀티모달 대 텍스트 데이터의 처리.
