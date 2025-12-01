# Memory Retrieval

## 요약

이 문서는 Memory retrieval의 전략과 방법을 설명합니다.
Memory retrieval은 현재 대화와 가장 관련 있는 memories를 검색하는 중요한 작업입니다.
고급 memory 시스템은 단순 검색을 넘어 Relevance(Semantic Similarity), Recency(Time-based), Importance(Significance)의 다차원 점수로 최적의 memories를 찾습니다.
정확도가 중요한 경우 query rewriting, reranking, specialized retriever와 같은 기법을 사용할 수 있지만, 이들은 계산 비용이 높고 지연 시간을 증가시킵니다.
Retrieval의 타이밍에는 두 가지 접근 방식이 있습니다: proactive retrieval(매 턴 시작 시 자동 로드)과 reactive retrieval("Memory-as-a-Tool", agent가 필요할 때 tool을 통해 검색).
각각 장단점이 있으며, 최상의 retrieval 접근법은 고품질의 memory corpus를 생성하는 것으로 시작됩니다.

---

Memory generation 메커니즘이 준비되면, retrieval이라는 중요한 작업에 집중할 수 있습니다.
지능형 retrieval 전략은 agent의 성능에 필수적이며, 어떤 memories를 검색할지와 언제 검색할지에 대한 결정을 포함합니다.

Memory를 검색하는 전략은 memories가 어떻게 구성되어 있는지에 크게 의존합니다.
구조화된 user profile의 경우, retrieval은 일반적으로 전체 profile 또는 특정 속성에 대한 간단한 조회입니다.
그러나 memories 컬렉션의 경우, retrieval은 훨씬 더 복잡한 검색 문제입니다.
목표는 구조화되지 않았거나 반구조화된 데이터의 큰 풀에서 가장 관련 있고 개념적으로 관련된 정보를 발견하는 것입니다.
이 섹션에서 논의되는 전략은 memory collections에 대한 이 복잡한 retrieval 도전을 해결하도록 설계되었습니다.

Memory retrieval은 현재 대화와 가장 관련 있는 memories를 검색합니다.
효과적인 retrieval 전략이 중요합니다.
관련 없는 memories를 제공하면 모델을 혼란스럽게 하고 응답을 저하시킬 수 있지만, 완벽한 context를 찾으면 놀랍도록 지능적인 상호작용으로 이어질 수 있습니다.
핵심 도전은 엄격한 latency budget 내에서 memory의 '유용성'을 균형 잡는 것입니다.

고급 memory 시스템은 단순한 검색을 넘어 여러 차원에서 잠재적 memories를 점수화하여 최적의 것을 찾습니다.

• Relevance (Semantic Similarity): 이 memory가 현재 대화와 개념적으로 얼마나 관련이 있나요?
• Recency (Time-based): 이 memory가 얼마나 최근에 생성되었나요?
• Importance (Significance): 이 memory가 전체적으로 얼마나 중요한가요? Relevance와 달리, memory의 "importance"는 generation-time에 정의될 수 있습니다.

벡터 기반 relevance에만 의존하는 것은 일반적인 함정입니다.
Similarity scores는 개념적으로 유사하지만 오래되었거나 사소한 memories를 표면화할 수 있습니다.
가장 효과적인 전략은 세 차원의 점수를 모두 결합하는 혼합 접근 방식입니다.

정확도가 가장 중요한 애플리케이션의 경우, query rewriting, reranking, specialized retrievers와 같은 접근 방식을 사용하여 retrieval을 개선할 수 있습니다.
그러나 이러한 기법은 계산 비용이 많이 들고 상당한 지연 시간을 추가하여 대부분의 real-time 애플리케이션에 부적합합니다.
이러한 복잡한 알고리즘이 필요하고 memories가 빠르게 부실해지지 않는 시나리오의 경우, caching layer가 효과적인 완화책이 될 수 있습니다.
Caching은 retrieval query의 비용이 많이 드는 결과를 임시로 저장하여 후속 동일한 요청에 대한 높은 지연 시간 비용을 우회할 수 있게 합니다.

Query rewriting을 사용하면, LLM을 사용하여 검색 query 자체를 개선할 수 있습니다.
이것은 사용자의 모호한 입력을 더 정확한 query로 다시 작성하거나, 단일 query를 여러 관련 query로 확장하여 주제의 다른 측면을 캡처하는 것을 포함할 수 있습니다.
이것은 초기 검색 결과의 품질을 크게 개선하지만, 프로세스 시작 시 추가 LLM 호출의 지연 시간을 추가합니다.

Reranking을 사용하면, 초기 retrieval이 similarity search를 사용하여 광범위한 후보 memories 세트(예: 상위 50개 결과)를 가져옵니다.
그런 다음, LLM이 이 더 작은 세트를 재평가하고 재순위화하여 더 정확한 최종 목록을 생성할 수 있습니다.

마지막으로, fine-tuning을 사용하여 specialized retriever를 훈련할 수 있습니다.
그러나 이것은 labeled data에 대한 액세스가 필요하며 비용을 크게 증가시킬 수 있습니다.

궁극적으로, retrieval에 대한 최상의 접근법은 더 나은 memory generation으로 시작합니다.
Memory corpus가 고품질이고 관련 없는 정보가 없는지 확인하는 것이 검색된 memories 세트가 도움이 될 것임을 보장하는 가장 효과적인 방법입니다.

## Timing for retrieval

Retrieval에 대한 최종 아키텍처 결정은 memories를 검색할 시기입니다.
한 가지 접근 방식은 proactive retrieval입니다.
여기서 memories는 매 턴 시작 시 자동으로 로드됩니다.
이것은 context가 항상 사용 가능하도록 보장하지만, memory 액세스가 필요하지 않은 턴에 불필요한 지연 시간을 도입합니다.
Memories는 단일 턴 동안 정적으로 유지되므로, 이 성능 비용을 완화하기 위해 효율적으로 캐시할 수 있습니다.

예를 들어, ADK에서 내장된 PreloadMemoryTool 또는 사용자 정의 callback을 사용하여 proactive retrieval을 구현할 수 있습니다:

Snippet 10: Retrieve memories at the start of every turn with ADK using a built-in tool or custom callback

```py
# Option 1: 매 턴마다 similarity search를 사용하여 memories를 검색하는 내장 PreloadMemoryTool 사용
agent = LlmAgent(
    ...,
    tools=[adk.tools.preload_memory_tool.PreloadMemoryTool()]
)

# Option 2: memories 검색 방식을 더 세밀하게 제어하기 위한 사용자 정의 callback 사용
def retrieve_memories_callback(callback_context, llm_request):
    user_id = callback_context._invocation_context.user_id
    app_name = callback_context._invocation_context.app_name
    response = client.agent_engines.memories.retrieve(
        name="projects/.../locations/...reasoningEngines/...",
        scope={
            "user_id": user_id,
            "app_name": app_name
        }
    )
    memories = [f"* {memory.memory.fact}" for memory in list(response)]
    if not memories:
        # System Instructions에 추가할 memories가 없음
        return
    # 포맷된 memories를 System Instructions에 추가
    llm_request.config.system_instruction += "\nHere is information that you have about the user:\n"
    llm_request.config.system_instruction += "\n".join(memories)

agent = LlmAgent(
    ...,
    before_model_callback=retrieve_memories_callback,
)
```

또는 reactive retrieval("Memory-as-a-Tool")을 사용할 수 있습니다.
여기서 agent는 memory를 쿼리하는 tool이 주어져 스스로 context를 검색할 시기를 결정합니다.
이것은 더 효율적이고 견고하지만 추가 LLM 호출이 필요하여 지연 시간과 비용을 증가시킵니다.
그러나 memory는 필요할 때만 검색되므로 지연 시간 비용이 덜 자주 발생합니다.
또한, agent는 검색할 관련 정보가 존재하는지 알지 못할 수 있습니다.
그러나 이것은 agent가 사용 가능한 memories 유형을 인식하도록 하여(예: 사용자 정의 tool을 사용하는 경우 tool의 설명에서) 쿼리할 시기에 대한 더 정보에 입각한 결정을 허용함으로써 완화할 수 있습니다.

Snippet 11: Configure your ADK agent to decide when memories should be retrieved using a built-in or custom tool

```py
# Option 1: 내장 LoadMemoryTool 사용
agent = LlmAgent(
    ...,
    tools=[adk.tools.load_memory_tool.LoadMemoryTool()],
)

# Option 2: 사용 가능한 정보 유형을 설명할 수 있는 사용자 정의 tool 사용
def load_memory(query: str, tool_context: ToolContext):
    """사용자에 대한 memories를 검색합니다.
    
    사용자에 대해 저장될 수 있는 정보 유형:
    * User preferences, 예: 사용자가 좋아하는 음식
    ...
    """
    # similarity search를 사용하여 memories 검색
    response = tool_context.search_memory(query)
    return response.memories

agent = LlmAgent(
    ...,
    tools=[load_memory],
)
```
