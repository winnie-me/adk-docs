# Memory Generation: Extraction and Consolidation

## 요약

이 문서는 Memory generation의 핵심 프로세스인 Extraction과 Consolidation에 대해 설명합니다.
Memory generation은 원시 대화 데이터를 구조화된 의미 있는 인사이트로 자동 변환하는 LLM 기반 ETL 파이프라인입니다.
이 프로세스는 Ingestion, Extraction & Filtering, Consolidation, Storage의 4단계로 구성됩니다.
Extraction은 대화에서 의미 있는 정보를 필터링하는 과정이며, Consolidation은 중복 제거, 충돌 해결, 정보 진화를 통해 일관되고 정확한 지식 기반을 유지하는 과정입니다.
또한 Memory Provenance(출처 추적)의 중요성과 trust hierarchy, confidence score에 대해 설명하며, Memory generation을 트리거하는 다양한 전략(Session Completion, Turn Cadence, Real-Time, Explicit Command, Memory-as-a-Tool)과 Background vs. Blocking Operations의 차이를 다룹니다.

---

Memory generation은 원시 대화 데이터를 구조화된 의미 있는 인사이트로 자동 변환하여 작동합니다.
이를 LLM 기반 ETL(Extract, Transform, Load) 파이프라인으로 생각할 수 있으며, memories를 추출하고 압축하도록 설계되었습니다.
Memory generation의 ETL 파이프라인은 memory managers를 RAG engines와 전통적인 데이터베이스와 구별합니다.

- Memory generation의 ETL 파이프라인
- memory manager는 LLM을 사용하여 memories를 추가, 업데이트 또는 병합할 시기를 지능적으로 결정합니다. (이 자동화는 memory manager의 핵심 강점)
    - 데이터베이스 콘텐츠 관리, LLM 호출 체이닝, 데이터 처리를 위한 백그라운드 서비스 배포의 복잡성을 추상화합니다.
        - (그림: Figure 6: High-level algorithm of memory generation which extracts memories from new data sources and consolidates them with existing memories)

    - ETL 파이프라인의 4단계
        - Ingestion: 클라이언트가 원시 데이터 소스(일반적으로 conversation history)를 memory manager에 제공할 때 시작됩니다.
        - Extraction & Filtering: Memory manager는 LLM을 사용하여 소스 데이터에서 의미 있는 콘텐츠를 추출합니다.
            - 핵심은 이 LLM이 모든 것을 추출하는 것이 아니라, 미리 정의된 topic definition에 맞는 정보만 캡처한다는 것입니다. 수집된 데이터에 이러한 topics와 일치하는 정보가 없으면 memory가 생성되지 않습니다.
        - Consolidation: 이것은 가장 정교한 단계로, memory manager가 충돌 해결과 중복 제거를 처리합니다.
            - LLM을 사용하여 새로 추출된 정보를 기존 memories와 비교하는 "self-editing" 프로세스를 수행합니다.
            - 사용자의 지식 기반이 일관되고 정확하며 새로운 정보를 기반으로 시간이 지남에 따라 진화하도록 하기 위해, manager는 다음을 결정할 수 있습니다:
                • 기존 memory에 새로운 인사이트를 병합합니다.
                • 무효화된 경우 기존 memory를 삭제합니다.
                • 주제가 새로운 경우 완전히 새로운 memory를 생성합니다.
        - Storage: 마지막으로, 새로운 또는 업데이트된 memory는 향후 상호작용에서 검색할 수 있도록 영구 저장 계층(예: vector database 또는 knowledge graph)에 지속됩니다.


개발자가 수동으로 데이터베이스 작업을 지정하는 대신, memory manager는 LLM을 사용하여 memories를 추가, 업데이트 또는 병합할 시기를 지능적으로 결정합니다.
이 자동화는 memory manager의 핵심 강점입니다.
데이터베이스 콘텐츠 관리, LLM 호출 체이닝, 데이터 처리를 위한 백그라운드 서비스 배포의 복잡성을 추상화합니다.

(그림: Figure 6: High-level algorithm of memory generation which extracts memories from new data sources and consolidates them with existing memories)

특정 알고리즘은 플랫폼에 따라 다르지만(예: Agent Engine Memory Bank, Mem0, Zep), memory generation의 고수준 프로세스는 일반적으로 다음 4단계를 따릅니다:

1. Ingestion: 프로세스는 클라이언트가 원시 데이터 소스(일반적으로 conversation history)를 memory manager에 제공할 때 시작됩니다.
2. Extraction & Filtering: Memory manager는 LLM을 사용하여 소스 데이터에서 의미 있는 콘텐츠를 추출합니다.
핵심은 이 LLM이 모든 것을 추출하는 것이 아니라, 미리 정의된 topic definition에 맞는 정보만 캡처한다는 것입니다. 수집된 데이터에 이러한 topics와 일치하는 정보가 없으면 memory가 생성되지 않습니다.
3. Consolidation: 이것은 가장 정교한 단계로, memory manager가 충돌 해결과 중복 제거를 처리합니다.
LLM을 사용하여 새로 추출된 정보를 기존 memories와 비교하는 "self-editing" 프로세스를 수행합니다.
사용자의 지식 기반이 일관되고 정확하며 새로운 정보를 기반으로 시간이 지남에 따라 진화하도록 하기 위해, manager는 다음을 결정할 수 있습니다:
    • 기존 memory에 새로운 인사이트를 병합합니다.
    • 무효화된 경우 기존 memory를 삭제합니다.
    • 주제가 새로운 경우 완전히 새로운 memory를 생성합니다.
4. Storage: 마지막으로, 새로운 또는 업데이트된 memory는 향후 상호작용에서 검색할 수 있도록 영구 저장 계층(예: vector database 또는 knowledge graph)에 지속됩니다.

Agent Engine Memory Bank와 같은 관리형 memory manager는 이 파이프라인을 완전히 자동화합니다.
그들은 대화 노이즈를 구조화된 지식으로 전환하는 단일하고 일관된 시스템을 제공하여, 개발자가 기본 데이터 인프라를 구축하고 유지하는 대신 agent 로직에 집중할 수 있도록 합니다.
예를 들어, Memory Bank로 memory generation을 트리거하는 것은 간단한 API 호출만 필요합니다:

Snippet 6: Generate memories with Agent Engine Memory Bank

```py
from google.cloud import vertexai

client = vertexai.Client(project=..., location=...)
client.agent_engines.memories.generate(
    name="projects/.../locations/...reasoningEngines/...",
    scope={"user_id": "123"},
    direct_contents_source={
        "events": [...]
    },
    config={
        # Run memory generation in the background.
        "wait_for_completion": False
    }
)
```

Memory generation 프로세스는 정원을 가꾸는 부지런한 정원사의 작업에 비유할 수 있습니다.
Extraction은 새로운 씨앗과 묘목(대화에서 나온 새로운 정보)을 받는 것과 같습니다.
정원사는 그것들을 무작위로 땅에 던지지 않습니다.
대신, Consolidation을 수행하여 잡초를 뽑고(중복되거나 충돌하는 데이터 삭제), 과도하게 자란 가지를 가지치기하여 기존 식물의 건강을 개선하고(기존 memories를 정제하고 요약), 그런 다음 새로운 묘목을 최적의 위치에 신중하게 심습니다.
이 지속적이고 사려 깊은 큐레이션은 정원이 건강하고 조직적으로 유지되며 시간이 지나도 계속 번성하도록 보장하며, 과도하게 자란 사용 불가능한 혼란스러운 상태가 되는 것을 방지합니다.
이 비동기 프로세스는 백그라운드에서 발생하여 정원이 항상 다음 방문을 위해 준비되도록 합니다.

이제 memory generation의 두 가지 핵심 단계인 extraction과 consolidation에 대해 자세히 살펴보겠습니다.

## Deep-dive: Memory Extraction

Memory extraction의 목표는 근본적인 질문에 답하는 것입니다: "이 대화에서 어떤 정보가 memory가 될 만큼 의미 있는가?" 이것은 단순한 요약이 아닙니다.
신호(중요한 사실, 선호도, 목표)를 노이즈(인사말, 채우기 텍스트)로부터 분리하도록 설계된 타겟팅된 지능형 필터링 프로세스입니다.

"의미 있는" 것은 보편적인 개념이 아닙니다.
이것은 전적으로 agent의 목적과 사용 사례에 의해 정의됩니다.
고객 지원 agent가 기억해야 하는 것(예: 주문 번호, 기술적 문제)은 개인 웰니스 코치가 기억해야 하는 것(예: 장기 목표, 감정 상태)과 근본적으로 다릅니다.
따라서 보존되는 정보를 사용자 정의하는 것이 진정으로 효과적인 agent를 만드는 핵심입니다.

Memory manager의 LLM은 복잡한 system prompt에 포함된 신중하게 구성된 프로그래밍 가드레일과 지시사항 세트를 따르면서 무엇을 추출할지 결정합니다.
이 prompt는 LLM에 topic definitions 세트를 제공하여 "의미 있는" 것이 무엇을 의미하는지 정의합니다.
Schema 및 template-based extraction을 사용하면, LLM에 structured output과 같은 LLM 기능을 사용하는 미리 정의된 JSON schema 또는 template이 제공됩니다.
LLM은 대화의 해당 정보를 사용하여 JSON을 구성하도록 지시받습니다.
또는 natural language topic definitions를 사용하면, LLM은 주제의 간단한 자연어 설명에 의해 안내됩니다.

Few-shot prompting을 사용하면, LLM은 예제를 사용하여 추출할 정보를 "보여줍니다".
Prompt에는 입력 텍스트의 여러 예제와 추출되어야 하는 이상적이고 고충실도 memory가 포함됩니다.
LLM은 예제에서 원하는 추출 패턴을 학습하여, schema나 간단한 정의로 설명하기 어려운 사용자 정의 또는 미묘한 주제에 대해 매우 효과적입니다.

대부분의 memory managers는 user preferences, key facts, goals와 같은 일반적인 topics를 찾아서 즉시 작동합니다.
많은 플랫폼은 개발자가 자신만의 사용자 정의 topics를 정의하여 추출 프로세스를 특정 도메인에 맞출 수 있도록 합니다.
예를 들어, 자신만의 topic definitions와 few-shot examples를 제공하여 Agent Engine Memory Bank가 지속할 만큼 의미 있다고 간주하는 정보를 사용자 정의할 수 있습니다:

Snippet 7: Customizing what information Agent Engine Memory Bank considers meaningful to persist

```py
from google.genai.types import Content, Part

# See https://cloud.google.com/agent-builder/agent-engine/memory-bank/set-up for more information.
memory_bank_config = {
    "customization_configs": [{
        "memory_topics": [
            {
                "managed_memory_topic": {
                    "managed_topic_enum": "USER_PERSONAL_INFO"
                }
            },
            {
                "custom_memory_topic": {
                    "label": "business_feedback",
                    "description": """Specific user feedback about their experience at the coffee shop. This includes opinions on drinks, food, pastries, ambiance, staff friendliness, service speed, cleanliness, and any suggestions for improvement."""
                }
            }
        ],
        "generate_memories_examples": {
            "conversationSource": {
                "events": [
                    {
                        "content": Content(
                            role="model",
                            parts=[Part(text="Welcome back to The Daily Grind! We'd love to hear your feedback on your visit.")]
                        )
                    },
                    {
                        "content": Content(
                            role="user",
                            parts=[Part(text="Hey. The drip coffee was a bit lukewarm today, which was a bummer. Also, the music was way too loud, I could barely hear my friend.")]
                        )
                    }
                ]
            },
            "generatedMemories": [
                {"fact": "The user reported that the drip coffee was lukewarm."},
                {"fact": "The user felt the music in the shop was too loud."}
            ]
        }
    }]
}

agent_engine = client.agent_engines.create(
    config={
        "context_spec": {
            "memory_bank_config": memory_bank_config
        }
    }
)
```

Memory extraction 자체는 "요약"이 아니지만, 알고리즘은 정보를 정제하기 위해 요약을 통합할 수 있습니다.
효율성을 높이기 위해 많은 memory managers는 대화의 rolling summary를 memory extraction prompt에 직접 통합합니다.
이 압축된 기록은 최근 상호작용에서 핵심 정보를 추출하는 데 필요한 context를 제공합니다.
이는 context를 유지하기 위해 매 턴마다 전체의 장황한 대화를 반복적으로 처리할 필요를 제거합니다.

정보가 데이터 소스에서 추출되면, 기존의 memories corpus는 consolidation을 통해 새로운 정보를 반영하도록 업데이트되어야 합니다.

## Deep-dive: Memory Consolidation

Memories가 장황한 대화에서 추출된 후, consolidation은 새로운 정보를 일관되고 정확하며 진화하는 지식 기반에 통합해야 합니다.
이것은 memory lifecycle에서 가장 정교한 단계로, 단순한 사실 모음을 사용자에 대한 큐레이션된 이해로 변환합니다.
Consolidation 없이는 agent의 memory가 빠르게 노이즈가 많고 모순적이며 신뢰할 수 없는 모든 정보의 로그가 됩니다.
이 "self-curation"은 일반적으로 LLM에 의해 관리되며, memory manager를 단순한 데이터베이스 이상으로 끌어올리는 것입니다.

Consolidation은 대화 데이터에서 발생하는 근본적인 문제를 해결합니다:

• Information Duplication: 사용자가 서로 다른 대화에서 여러 방식으로 같은 사실을 언급할 수 있습니다(예: "NYC로 가는 비행기가 필요해"와 나중에 "뉴욕으로 여행을 계획하고 있어").
단순한 추출 프로세스는 두 개의 중복 memories를 생성할 것입니다.
• Conflicting Information: 사용자의 상태는 시간이 지남에 따라 변경됩니다.
Consolidation 없이는 agent의 memory에 모순되는 사실이 포함될 것입니다.
• Information Evolution: 간단한 사실이 더 미묘해질 수 있습니다. "사용자가 마케팅에 관심이 있다"는 초기 memory는 "사용자가 Q4 고객 획득에 초점을 맞춘 마케팅 프로젝트를 이끌고 있다"로 진화할 수 있습니다.
• Memory Relevance Decay: 모든 memories가 영원히 유용한 것은 아닙니다.
Agent는 망각에 참여해야 합니다—지식 기반을 관련성 있고 효율적으로 유지하기 위해 오래되고 부실하거나 낮은 신뢰도의 memories를 사전에 가지치기합니다.
망각은 consolidation 중에 LLM에게 새로운 정보를 따르도록 지시하거나 time-to-live (TTL)를 통한 자동 삭제로 발생할 수 있습니다.

Consolidation 프로세스는 새로 추출된 인사이트를 사용자의 기존 memories와 비교하는 LLM 기반 워크플로입니다.
먼저, 워크플로는 새로 추출된 memories와 유사한 기존 memories를 검색하려고 시도합니다.
이러한 기존 memories는 consolidation의 후보입니다.
기존 memory가 새로운 정보에 의해 모순되면 삭제될 수 있습니다.
보강되면 업데이트될 수 있습니다.

둘째, LLM에 기존 memories와 새로운 정보가 모두 제시됩니다.
핵심 작업은 그것들을 함께 분석하고 수행해야 할 작업을 식별하는 것입니다.
주요 작업은 다음과 같습니다:

• UPDATE: 새로운 또는 수정된 정보로 기존 memory를 수정합니다.
• CREATE: 새로운 인사이트가 완전히 새롭고 기존 memories와 관련이 없는 경우, 새로운 것을 생성합니다.
• DELETE / INVALIDATE: 새로운 정보가 오래된 memory를 완전히 관련 없거나 부정확하게 만드는 경우, 삭제하거나 무효화합니다.

마지막으로, memory manager는 LLM의 결정을 memory store를 업데이트하는 트랜잭션으로 변환합니다.

## Memory Provenance

"쓰레기를 넣으면 쓰레기가 나온다"는 고전적인 머신러닝 공리는 LLM에 대해 더욱 중요합니다.
여기서 결과는 종종 "쓰레기를 넣으면 자신감 있는 쓰레기가 나온다"입니다.
Agent가 신뢰할 수 있는 결정을 내리고 memory manager가 memories를 효과적으로 통합하려면, 자신의 memories 품질을 비판적으로 평가할 수 있어야 합니다.
이 신뢰성은 memory의 provenance—그 기원과 역사의 상세한 기록—에서 직접 파생됩니다.

(그림: Figure 7: The flow of information between data sources and memories.
A single memory can be derived from multiple data sources, and a single data source may contribute to multiple memories.)

Memory consolidation 프로세스—여러 소스의 정보를 단일하고 진화하는 memory로 병합—는 그 lineage를 추적할 필요를 만듭니다.
위의 다이어그램에서 보여주듯이, 단일 memory는 여러 데이터 소스의 혼합일 수 있으며, 단일 소스는 여러 memories로 분할될 수 있습니다.

신뢰성을 평가하기 위해, agent는 각 소스에 대한 핵심 세부 사항을 추적해야 합니다.
예를 들어 그 기원(source type)과 나이("freshness")입니다.
이러한 세부 사항은 두 가지 이유로 중요합니다: memory consolidation 중 각 소스가 가지는 가중치를 결정하고, 추론 중에 agent가 해당 memory에 얼마나 의존해야 하는지 알려줍니다.

Source type은 신뢰를 결정하는 가장 중요한 요소 중 하나입니다.
데이터 소스는 세 가지 주요 범주로 나뉩니다:

• Bootstrapped Data: CRM과 같은 내부 시스템에서 사전 로드된 정보입니다.
이 높은 신뢰도 데이터는 cold-start 문제를 해결하기 위해 사용자의 memories를 초기화하는 데 사용할 수 있습니다.
Cold-start 문제는 agent가 이전에 상호작용한 적이 없는 사용자에게 개인화된 경험을 제공하는 도전입니다.
• User Input: 이것은 명시적으로 제공된 데이터(예: 양식을 통해, 높은 신뢰도) 또는 대화에서 암묵적으로 추출된 정보(일반적으로 덜 신뢰할 수 있음)를 포함합니다.
• Tool Output: 외부 tool call에서 반환된 데이터입니다.
Tool Output에서 memories를 생성하는 것은 일반적으로 권장되지 않습니다.
이러한 memories는 취약하고 부실한 경향이 있어 이 소스 유형을 단기 캐싱에 더 적합하게 만들기 때문입니다.

### Accounting for memory lineage during memory management

이 동적이고 다중 소스 접근 방식은 memories를 관리할 때 두 가지 주요 운영 과제를 만듭니다: conflict resolution과 derived data 삭제입니다.

Memory consolidation은 한 데이터 소스가 다른 소스와 충돌하는 충돌을 불가피하게 초래합니다.
Memory의 provenance는 memory manager가 정보 소스에 대한 trust hierarchy를 설정할 수 있게 합니다.
서로 다른 소스의 memories가 서로 모순될 때, agent는 conflict resolution 전략에서 이 계층 구조를 사용해야 합니다.
일반적인 전략에는 가장 신뢰할 수 있는 소스를 우선시하거나, 가장 최근 정보를 선호하거나, 여러 데이터 포인트에서 확인을 찾는 것이 포함됩니다.

Memories를 관리할 때 발생하는 또 다른 도전은 memories를 삭제할 때입니다.
Memory는 여러 데이터 소스에서 파생될 수 있습니다.
사용자가 한 데이터 소스에 대한 액세스를 취소하면, 해당 소스에서 파생된 데이터도 제거되어야 합니다.
해당 소스에 의해 "접촉된" 모든 memory를 삭제하는 것은 과도하게 공격적일 수 있습니다.
더 정확하지만 계산적으로 비용이 많이 드는 접근 방식은 유효한 나머지 소스만 사용하여 영향을 받은 memories를 처음부터 재생성하는 것입니다.

정적 provenance 세부 사항을 넘어서, memory에 대한 confidence는 진화해야 합니다.
Confidence는 확인을 통해 증가합니다.
예를 들어 여러 신뢰할 수 있는 소스가 일관된 정보를 제공할 때입니다.
그러나 효율적인 memory 시스템은 또한 memory pruning을 통해 기존 지식을 적극적으로 큐레이션해야 합니다—더 이상 유용하지 않은 memories를 식별하고 "망각"하는 프로세스입니다.
이 가지치기는 여러 요인에 의해 트리거될 수 있습니다.

• Time-based Decay: Memory의 중요성은 시간이 지남에 따라 감소할 수 있습니다. 2년 전 회의에 대한 memory는 지난주 것보다 덜 관련성이 있을 가능성이 높습니다.
• Low Confidence: 약한 추론에서 생성되고 다른 소스에 의해 확인되지 않은 memory는 가지치기될 수 있습니다.
• Irrelevance: Agent가 사용자에 대한 더 정교한 이해를 얻으면서, 일부 오래되고 사소한 memories가 더 이상 사용자의 현재 목표와 관련이 없다고 판단할 수 있습니다.

반응형 consolidation 파이프라인과 사전 예방적 가지치기를 결합함으로써, memory manager는 agent의 지식 기반이 단순히 말한 모든 것의 증가하는 로그가 아니라는 것을 보장합니다.
대신, 그것은 사용자에 대한 큐레이션되고 정확하며 관련성 있는 이해입니다.

### Accounting for memory lineage during inference

Corpus의 콘텐츠를 큐레이션하는 동안 memory의 lineage를 고려하는 것 외에도, memory의 신뢰성은 추론 시에도 고려되어야 합니다.
Agent의 memory에 대한 confidence는 정적이어서는 안 됩니다.
새로운 정보와 시간 경과를 기반으로 진화해야 합니다.
Confidence는 확인을 통해 증가합니다.
예를 들어 여러 신뢰할 수 있는 소스가 일관된 정보를 제공할 때입니다.
반대로, confidence는 오래된 memories가 부실해지면서 시간이 지남에 따라 감소(또는 decay)하며, 모순되는 정보가 도입될 때도 떨어집니다.
결국, 시스템은 낮은 confidence memories를 보관하거나 삭제하여 "망각"할 수 있습니다.
이 동적 confidence score는 추론 시 중요합니다.
사용자에게 표시되는 대신, memories와 가능한 경우 그들의 confidence scores가 prompt에 주입되어 LLM이 정보 신뢰성을 평가하고 더 미묘한 결정을 내릴 수 있게 합니다.

이 전체 trust framework는 agent의 내부 추론 프로세스를 제공합니다.
Memories와 그들의 confidence scores는 일반적으로 사용자에게 직접 표시되지 않습니다.
대신, system prompt에 주입되어 LLM이 증거를 평가하고, 정보의 신뢰성을 고려하며, 궁극적으로 더 미묘하고 신뢰할 수 있는 결정을 내릴 수 있게 합니다.

## Triggering memory generation

Memory managers가 generation이 트리거되면 memory extraction과 consolidation을 자동화하지만, agent는 여전히 memory generation을 시도해야 할 시기를 결정해야 합니다.
이것은 데이터 신선도와 계산 비용 및 지연 시간 사이의 균형을 맞추는 중요한 아키텍처 선택입니다.
이 결정은 일반적으로 agent의 로직에 의해 관리되며, 여러 트리거링 전략을 사용할 수 있습니다.
Memory generation은 다양한 이벤트를 기반으로 시작할 수 있습니다:

• Session Completion: 다중 턴 세션의 끝에서 generation을 트리거합니다.
• Turn Cadence: 특정 수의 턴 후에 프로세스를 실행합니다(예: 5턴마다).
• Real-Time: 매 턴마다 memories를 생성합니다.
• Explicit Command: 직접 사용자 명령에 따라 프로세스를 활성화합니다(예: "이것을 기억해").

트리거 선택은 비용과 충실도 사이의 직접적인 트레이드오프를 포함합니다.
빈번한 generation(예: real-time)은 memories가 매우 상세하고 신선하며 대화의 모든 뉘앙스를 캡처하도록 보장합니다.
그러나 이것은 가장 높은 LLM 및 데이터베이스 비용을 초래하며, 제대로 처리되지 않으면 지연 시간을 도입할 수 있습니다.
드문 generation(예: session completion에서)은 훨씬 더 비용 효율적이지만, LLM이 한 번에 훨씬 더 큰 대화 블록을 요약해야 하기 때문에 낮은 충실도 memories를 생성할 위험이 있습니다.
또한 memory manager가 동일한 이벤트를 여러 번 처리하지 않도록 주의해야 합니다.
이는 불필요한 비용을 도입하기 때문입니다.

### Memory-as-a-Tool

더 정교한 접근 방식은 agent가 스스로 memory를 생성할 시기를 결정하도록 허용하는 것입니다.
이 패턴에서, memory generation은 tool(예: `create_memory`)로 노출됩니다.
Tool definition은 어떤 유형의 정보가 의미 있다고 간주되어야 하는지 정의해야 합니다.
Agent는 그런 다음 대화를 분석하고 지속할 만한 의미 있는 정보를 식별할 때 이 tool을 호출하기로 자율적으로 결정할 수 있습니다.
이것은 "의미 있는 정보"를 식별하는 책임을 외부 memory manager에서 agent(따라서 개발자인 당신) 자체로 이동시킵니다.

예를 들어, ADK를 사용하여 memory generation 코드를 Tool로 패키징하여 agent가 대화를 지속할 만하다고 판단할 때 호출하기로 결정할 수 있습니다.
Session을 Memory Bank로 보낼 수 있으며, Memory Bank는 conversation history에서 memories를 추출하고 통합합니다:

Snippet 8: ADK agent using a custom tool to trigger memory generation.
Memory Bank will extract and consolidate the memories.

```py
from google.adk.agents import LlmAgent
from google.adk.memory import VertexAiMemoryBankService
from google.adk.runners import Runner
from google.adk.tools import ToolContext

def generate_memories(tool_context: ToolContext):
    """Triggers memory generation to remember the session."""
    # Option 1: Extract memories from the complete conversation history
    # using the ADK memory service.
    tool_context._invocation_context.memory_service.add_session_to_memory(session)
    
    # Option 2: Extract memories from the last conversation turn.
    client.agent_engines.memories.generate(
        name="projects/.../locations/...reasoningEngines/...",
        direct_contents_source={
            "events": [
                {"content": tool_context._invocation_context.user_content}
            ]
        },
        scope={
            "user_id": tool_context._invocation_context.user_id,
            "app_name": tool_context._invocation_context.app_name
        },
        # Generate memories in the background
        config={"wait_for_completion": False}
    )
    return {"status": "success"}

agent = LlmAgent(
    ...,
    tools=[generate_memories]
)

runner = Runner(
    agent=agent,
    app_name=APP_NAME,
    session_service=session_service,
    memory_service=VertexAiMemoryBankService(
        agent_engine_id=AGENT_ENGINE_ID,
        project=PROJECT,
        location=LOCATION
    )
)
```

또 다른 접근 방식은 internal memory를 활용하는 것입니다.
여기서 agent는 대화에서 무엇을 기억할지 적극적으로 결정합니다.
이 워크플로에서, agent는 핵심 정보를 추출하는 책임이 있습니다.
선택적으로, 이러한 추출된 memories는 그런 다음 사용자의 기존 memories와 통합되도록 Agent Engine Memory Bank로 전송됩니다:

Snippet 9: ADK agent using a custom tool to extract memories from the conversation and trigger consolidation with Agent Engine Memory Bank.
Unlike Snippet 8, the agent is responsible for extracting memories, not Memory Bank.

```py
def extract_memories(query: str, tool_context: ToolContext):
    """Triggers memory generation to remember information.
    
    Args:
        query: Meaningful information that should be persisted about the user.
    """
    # The meaningful information is already extracted from the conversation,
    # so we just want to consolidate it with existing memories for the same user.
    client.agent_engines.memories.generate(
        name="projects/.../locations/...reasoningEngines/...",
        direct_memories_source={
            "direct_memories": [{"fact": query}]
        },
        scope={
            "user_id": tool_context._invocation_context.user_id,
            "app_name": tool_context._invocation_context.app_name
        },
        config={"wait_for_completion": False}
    )
    return {"status": "success"}

agent = LlmAgent(
    ...,
    tools=[extract_memories]
)
```

### Background vs. Blocking Operations (완료)

- Memory generation은 LLM 호출과 데이터베이스 쓰기가 필요한 비용이 많이 드는 작업입니다.
    - 프로덕션의 agents의 경우, memory generation은 거의 항상 백그라운드 프로세스로 비동기적으로 처리되어야 합니다.

Agent가 사용자에게 응답을 보낸 후, memory generation 파이프라인은 사용자 경험을 차단하지 않고 병렬로 실행될 수 있습니다.
이 분리는 agent가 빠르고 반응적으로 느껴지도록 유지하는 데 필수적입니다.
사용자가 응답을 받기 전에 memory가 작성될 때까지 기다려야 하는 blocking(또는 동기) 접근 방식은 허용할 수 없을 정도로 느리고 좌절스러운 사용자 경험을 만들 것입니다.
이것은 memory generation이 아키텍처적으로 agent의 핵심 runtime과 분리된 서비스에서 발생해야 함을 필요로 합니다.
