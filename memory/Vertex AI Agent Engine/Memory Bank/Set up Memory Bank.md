# Set up Memory Bank

## 요약

이 문서는 Vertex AI Agent Engine Memory Bank를 설정하는 방법을 설명합니다.
Memory Bank를 사용하려면 Vertex AI Agent Engine instance가 필요합니다.
설정 과정은 환경 설정, Vertex AI SDK client 설정, Agent Engine instance 생성 또는 업데이트로 구성됩니다.
Agent Engine instance는 Vertex AI Agent Engine Sessions와 Memory Bank를 기본적으로 지원합니다.
Memory Bank는 Vertex AI Agent Engine Runtime과 함께 사용하거나 다른 runtime(Cloud Run, Colab 등)에서 사용할 수 있습니다.
Memory Bank의 동작을 커스터마이징하려면 Customization configuration(메모리 topics 및 few-shot examples), Similarity search configuration(embedding model), Generation configuration(LLM), TTL configuration(expiration time)을 설정할 수 있습니다.
Memory topics는 Managed topics와 Custom topics 두 가지 유형이 있으며, scope-level별로 다른 동작을 구성할 수 있습니다.

---

Vertex AI Agent Engine Memory Bank를 사용하려면 Vertex AI Agent Engine instance가 필요합니다.
이 페이지는 환경을 설정하고 Vertex AI Agent Engine instance를 생성하는 방법을 시연합니다.

## Getting started

Vertex AI Agent Engine Memory Bank로 작업하기 전에 환경을 설정해야 합니다.

## Set up a Vertex AI SDK client

## Create or update an Agent Engine instance

Memory Bank를 시작하려면 먼저 Agent Engine instance가 필요합니다.
```python
# 아직 instance가 없는 경우 기본 구성으로 생성할 수 있습니다:
agent_engine = client.agent_engines.create()

# 이후 Agent Engine instance와 상호작용하려면 이 resource name이 필요합니다.
print(agent_engine.api_resource.name)
```
> Memory Bank instance의 동작 구성을 커스터마이징하려면 Configure your Agent Engine instance for Memory Bank(다음 항목)를 참조하세요.

Agent Engine instance는 Vertex AI Agent Engine Sessions와 Memory Bank를 기본적으로 지원합니다.
Instance를 생성할 때 agent는 배포되지 않습니다.
Vertex AI Agent Engine Runtime을 사용하려면 Agent Engine instance를 생성하거나 업데이트할 때 배포해야 하는 agent를 제공해야 합니다.

Agent Engine instance가 있으면 instance의 이름을 사용하여 memories를 읽거나 쓸 수 있습니다.
예를 들어:
```python
# Memory Bank instance를 사용하여 memories 생성하기
client.agent_engines.memories.generate(
  # `name`은 반드시 `projects/.../locations/.../reasoningEngines/...` 형식이어야 함
  name=agent_engine.api_resource.name,
  ...
)
```

### Use with Vertex AI Agent Engine Runtime
> 이 방식으로 안하고 싶음 

Memory Bank는 모든 runtime에서 사용할 수 있지만, 배포된 agent에서 memories를 읽고 쓰기 위해 Agent Engine Runtime과 함께 Memory Bank를 사용할 수도 있습니다.

Vertex AI Agent Engine Runtime에서 Memory Bank와 함께 agent를 배포하려면, 먼저 Agent Engine runtime을 위한 환경을 설정하세요.
그런 다음 memory integration과 함께 Agent Engine Runtime에 배포할 agent를 준비하세요.
배포된 agent는 필요에 따라 memories를 읽고 쓰는 호출을 해야 합니다.

> Agent Engine Agent Development Kit template을 사용하는 경우, agent는 Agent Engine Runtime에 배포될 때 기본적으로 VertexAiMemoryBankService를 사용합니다. 이는 ADK Memory tools가 Memory Bank에서 memories를 읽는다는 의미입니다.

Vertex AI Agent Engine Runtime에서 agent에 대해 기본 service agent를 사용하는 경우, agent는 이미 memories를 읽고 쓸 권한이 있습니다.
Customer service account를 사용하는 경우, service account에 memories를 읽고 쓸 권한을 부여해야 합니다.
필요한 권한은 agent가 수행할 수 있어야 하는 작업에 따라 다릅니다.
Agent가 memories를 검색하고 생성하기만 하려면, aiplatform.memories.generate 및 aiplatform.memories.retrieve가 충분합니다.

### Use in all other runtimes
> To see an example of using Memory Bank with Google Kubernetes Engine, run the "Get started with Sessions and Memory Bank for ADK agents in Google Kubernetes Engine" notebook in one of the following environments:
> https://github.com/GoogleCloudPlatform/generative-ai/blob/main/agents/gke/agents_with_memory/get_started_with_memory_for_adk_in_gke.ipynb

[이어서]

Cloud Run 또는 Colab과 같은 다른 환경에서 Memory Bank를 사용하려면, agent를 제공하지 않고 Agent Engine을 생성하세요.
구성을 제공하지 않으면 Memory Bank는 memory generation 및 retrieval을 관리하기 위한 기본 설정으로 생성됩니다.

이전에 Agent Engine을 사용한 적이 있는 경우, Runtime 없이 새로운 Agent Engine instance를 생성하는 것은 몇 초만 걸립니다.
Agent Engine을 처음 사용하는 경우 더 오래 걸릴 수 있습니다(1-2분).

동작을 구성하려면 Memory Bank 구성을 제공하세요:

Memories를 읽고 쓸 권한이 있는 모든 환경에서 Memory Bank를 사용할 수 있습니다.
예를 들어, Cloud Run과 함께 Memory Bank를 사용하려면 Cloud Run service identity에 memories를 읽고 쓸 권한을 부여하세요.
필요한 권한은 agent가 수행할 수 있어야 하는 작업에 따라 다릅니다.
Agent가 memories를 검색하고 생성하기만 하려면, aiplatform.memories.generate 및 aiplatform.memories.retrieve가 충분합니다.

## Configure your Agent Engine instance for Memory Bank

선택적으로 Memory Bank를 구성하여 memories가 생성되고 관리되는 방식을 커스터마이징할 수 있습니다.
구성이 제공되지 않으면 Memory Bank는 각 구성 유형에 대한 기본 설정을 사용합니다.

Memory Bank 구성은 Agent Engine instance를 생성하거나 업데이트할 때 설정됩니다:

Instance에 대해 다음 설정을 구성할 수 있습니다:

- Customization configuration: Source data에서 memories를 추출하는 방법을 구성합니다.
- Similarity search configuration: Similarity search에 사용되는 embedding model을 구성합니다.
    기본값은 text-embedding-005입니다.
- Generation configuration: Memory generation에 사용되는 LLM을 구성합니다.
    기본값은 gemini-2.5-flash입니다.
- TTL configuration: 생성되거나 업데이트된 memories에 대해 TTL이 자동으로 설정되는 방법을 구성합니다.
    기본값은 TTL 없음입니다.

### Customization configuration

Source data에서 memories를 추출하는 방식을 커스터마이징하려면 Agent Engine instance를 설정할 때 memory extraction 동작을 구성할 수 있습니다.
커스터마이징에 사용할 수 있는 두 가지 레버가 있습니다:

- Configuring memory topics: Memory Bank가 지속할 만큼 의미 있다고 간주해야 하는 정보 유형을 정의합니다.
    이러한 memory topics 중 하나에 맞는 정보만 Memory Bank에 의해 지속됩니다.
- Providing few-shot examples: Memory extraction에 대한 예상 동작을 Memory Bank에 시연합니다.

Memory Bank의 extraction 동작을 커스터마이징하는 것을 두 단계로 생각할 수 있습니다: Telling과 Showing.
Memory Topics는 Memory Bank에 지속할 정보를 알려줍니다.
Few-shots는 Memory Bank에 어떤 종류의 정보가 특정 memory로 이어져야 하는지 보여주어, 이해하기를 기대하는 패턴, 뉘앙스 및 표현을 학습하는 데 도움을 줍니다.

선택적으로 다른 scope-level에 대해 다른 동작을 구성할 수 있습니다.
예를 들어, session-level memories에 의미 있는 topics는 user-level memories(여러 세션에 걸쳐)에 의미가 없을 수 있습니다.
특정 memories 하위 집합에 대한 동작을 구성하려면 customization configuration의 scope keys를 설정하세요.
해당 scope keys를 포함하는 GenerateMemories requests만 해당 구성을 사용합니다.
scope_key 필드를 생략하여 기본 동작(모든 scope keys 세트에 적용)을 구성할 수도 있습니다.
이 구성은 다른 customization configuration의 scope keys와 정확히 일치하는 구성이 없는 모든 requests에 적용됩니다.

예를 들어, user_level_config는 정확히 scope key user_id를 사용하는 GenerateMemories requests(즉, 추가 키 없이 scope={"user_id": "123"})에만 적용됩니다.
default_config는 다른 requests에 적용됩니다:

#### Configuring memory topics

"Memory topics"는 Memory Bank가 의미 있다고 간주하여 생성된 memories로 지속해야 하는 정보를 식별합니다.
Memory Bank는 두 가지 유형의 memory topics를 지원합니다:

- Managed topics: Label과 instructions는 Memory Bank에 의해 정의됩니다.
    Managed topic의 이름만 제공하면 됩니다.
    예를 들어,

    Memory Bank에서 지원하는 다음 managed topics:

    - Personal information (USER_PERSONAL_INFO): 이름, 관계, 취미, 중요한 날짜와 같은 사용자에 대한 중요한 개인 정보.
        예를 들어, "I work at Google" 또는 "My wedding anniversary is on December 31".
    - User preferences (USER_PREFERENCES): 명시되거나 암시된 좋아함, 싫어함, 선호하는 스타일 또는 패턴.
        예를 들어, "I prefer the middle seat."
    - Key conversation events and task outcomes (KEY_CONVERSATION_DETAILS): 대화 내의 중요한 마일스톤 또는 결론.
        예를 들어, "I booked plane tickets for a round trip between JFK and SFO.
        I leave on June 1, 2025 and return on June 7, 2025."
    - Explicit remember / forget instructions (EXPLICIT_INSTRUCTIONS): 사용자가 agent에게 명시적으로 기억하거나 잊어달라고 요청하는 정보.
        예를 들어, 사용자가 "Remember that I primarily use Python"이라고 말하면, Memory Bank는 "I primarily use Python"과 같은 memory를 생성합니다.

- Custom topics: Label과 instructions는 Memory Bank instance를 설정할 때 사용자가 정의합니다.
    Memory Bank의 extraction 단계를 위한 prompt에서 사용됩니다.
    예를 들어,
    Custom topics를 사용할 때는 대화에서 memories를 추출하는 방법을 시연하는 few-shot examples도 제공하는 것이 좋습니다.

커스터마이징을 통해 memory topics의 모든 조합을 사용할 수 있습니다.
예를 들어, 사용 가능한 managed memory topics의 하위 집합을 사용할 수 있습니다:

Managed topics와 custom topics의 조합을 사용할 수도 있습니다(또는 custom topics만 사용):

#### Few-shot examples

Few-shot examples를 사용하면 Memory Bank에 예상되는 memory extraction 동작을 시연할 수 있습니다.
예를 들어, 샘플 입력 대화와 해당 대화에서 추출될 것으로 예상되는 memories를 제공할 수 있습니다.

Memory Bank가 의도한 동작을 학습할 수 있도록 custom topics와 함께 few-shots를 항상 사용하는 것을 권장합니다.
Memory Bank가 각 topic에 대한 예제를 정의하므로 managed topics를 사용할 때 few-shots는 선택 사항입니다.
빈 generated_memories 목록을 제공하여 memories로 이어지지 않을 것으로 예상되는 대화를 시연하세요.

예를 들어, 고객 메시지에서 비즈니스에 대한 피드백을 추출하는 방법을 시연하는 few-shot examples를 제공할 수 있습니다:

예상 출력(generated_memories)에 대해 빈 목록을 제공하여 생성된 memories가 없어야 하는 대화의 예제를 제공할 수도 있습니다:

### Similarity search configuration

Similarity search configuration은 instance가 similarity search에 사용하는 embedding model을 제어합니다.
Similarity search는 어떤 memories가 consolidation의 후보가 되어야 하는지 식별하고 similarity search-based memory retrieval에 사용됩니다.
이 구성이 제공되지 않으면 Memory Bank는 기본 모델로 text-embedding-005를 사용합니다.

사용자 대화가 영어가 아닌 언어로 이루어질 것으로 예상되는 경우, gemini-embedding-001 또는 text-multilingual-embedding-002와 같은 여러 언어를 지원하는 모델을 사용하여 retrieval 품질을 향상시키세요.

다음을 교체하세요:

- EMBEDDING_MODEL: Similarity search에 사용할 Google text embedding model, 형식은 projects/{project}/locations/{location}/publishers/google/models/{model}입니다.

### Generation configuration

Generation configuration은 memories를 생성하는 데 사용되는 LLM을 제어하며, memories 추출 및 새로운 memories를 기존 memories와 통합하는 것을 포함합니다.

Memory Bank는 기본 모델로 gemini-2.5-flash를 사용합니다.
Regional Gemini 가용성이 없는 지역의 경우 global endpoint가 사용됩니다.

### Time to live (TTL) configuration

TTL configuration은 Memory Bank가 memories의 expiration time을 동적으로 설정하는 방법을 제어합니다.
Expiration time이 경과하면 memories는 retrieval에 사용할 수 없게 되고 삭제됩니다.

구성이 제공되지 않으면, 생성되거나 업데이트된 memories에 대해 expiration time이 동적으로 설정되지 않으므로, expiration time이 수동으로 설정되지 않는 한 memories는 만료되지 않습니다.

TTL configuration에는 두 가지 옵션이 있습니다:

- Default TTL: TTL은 UpdateMemory, CreateMemory, GenerateMemories를 포함하여 memory를 생성하거나 업데이트하는 모든 작업에 적용됩니다.
- Granular (per-operation) TTL: TTL은 어떤 작업이 Memory를 생성하거나 업데이트했는지에 따라 계산됩니다.
    주어진 작업에 대해 설정되지 않으면, 작업이 Memory의 expiration time을 업데이트하지 않습니다.
