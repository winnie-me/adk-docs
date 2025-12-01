# Inference with Memories

## 요약

이 문서는 검색된 memories를 LLM의 context window에 전략적으로 배치하는 방법을 설명합니다.
Memories는 주로 system instructions에 추가하거나 conversation history에 주입하는 방식으로 사용됩니다.
System instructions 방식은 안정적이고 전역적인 정보(예: user profile)에 적합하며, conversation history 방식은 일시적이고 에피소드적인 memories에 적합합니다.
각 방식의 장단점과 구현 방법, 그리고 "Memory-as-a-Tool" 접근법에 대해 다룹니다.

---

관련 memories가 검색되면, 최종 단계는 이를 모델의 context window에 전략적으로 배치하는 것입니다.
이는 중요한 프로세스입니다.
Memories의 배치는 LLM의 추론에 큰 영향을 미치고, 운영 비용에 영향을 주며, 궁극적으로 최종 답변의 품질을 결정합니다.

Memories는 주로 system instructions에 추가하거나 conversation history에 주입하는 방식으로 제공됩니다.
실제로는 하이브리드 전략이 가장 효과적입니다.
항상 존재해야 하는 안정적이고 전역적인 memories(예: user profile)에는 system prompt를 사용하세요.
그렇지 않으면 대화의 즉각적인 context에만 관련된 일시적이고 에피소드적인 memories에는 dialogue injection이나 memory-as-a-tool을 사용하세요.
이는 지속적인 context의 필요성과 즉각적인 정보 검색의 유연성 사이의 균형을 맞춥니다.

## Memories in the System Instructions

추론을 위해 memories를 사용하는 간단한 방법은 memories를 system instructions에 추가하는 것입니다.
이 방법은 검색된 memories를 프리앰블과 함께 system prompt에 직접 추가하여 전체 상호작용을 위한 기초 context로 구성함으로써 conversation history를 깔끔하게 유지합니다.
예를 들어, Jinja를 사용하여 system instructions에 memories를 동적으로 추가할 수 있습니다:

Snippet 12: Build your system instruction using retrieved memories

```py
from jinja2 import Template

# 검색된 memories를 포함한 system instruction 템플릿 생성
template = Template("""
{{ system_instructions }}
<MEMORIES>
Here is some information about the user:
{% for retrieved_memory in data %}* {{ retrieved_memory.memory.fact }}
{% endfor %}</MEMORIES>
""")

# 템플릿에 실제 데이터를 주입하여 최종 prompt 생성
prompt = template.render(
    system_instructions=system_instructions,
    data=retrieved_memories
)
```

System instructions에 memories를 포함하면 memories에 높은 권한을 부여하고, context를 대화와 깔끔하게 분리하며, user profile과 같은 안정적이고 "전역적인" 정보에 이상적입니다.
그러나 과도한 영향의 위험이 있습니다.
Agent가 부적절한 경우에도 모든 주제를 핵심 instructions의 memories와 연관시키려고 시도할 수 있습니다.

이 아키텍처 패턴은 몇 가지 제약을 도입합니다.
첫째, 각 LLM 호출 전에 system prompt의 동적 구성을 지원하는 agent framework가 필요합니다.
이 기능이 항상 쉽게 지원되는 것은 아닙니다.
또한 이 패턴은 "Memory-as-a-Tool"과 호환되지 않습니다.
LLM이 memory retrieval tool을 호출하기로 결정하기 전에 system prompt가 최종화되어야 하기 때문입니다.
마지막으로, 비텍스트 memories를 잘 처리하지 못합니다.
대부분의 LLM은 system instructions에 텍스트만 수락하므로, 이미지나 오디오와 같은 멀티모달 콘텐츠를 prompt에 직접 임베드하는 것이 어렵습니다.

## Memories in the Conversation History

이 접근 방식에서는 검색된 memories가 턴별 대화에 직접 주입됩니다.
Memories는 전체 conversation history 앞에 배치하거나 최신 user query 바로 앞에 배치할 수 있습니다.

그러나 이 방법은 노이즈가 많을 수 있으며, token 비용을 증가시키고 검색된 memories가 관련이 없는 경우 모델을 혼란스럽게 할 수 있습니다.
주요 위험은 dialogue injection입니다.
모델이 memory를 실제로 대화에서 말한 것으로 잘못 인식할 수 있습니다.
또한 대화에 주입하는 memories의 관점에 대해 더 주의해야 합니다.
예를 들어, "user" 역할과 user level memories를 사용하는 경우, memories는 1인칭 시점으로 작성되어야 합니다.

Conversation history에 memories를 주입하는 특수한 경우는 tool calls를 통해 memories를 검색하는 것입니다.
Memories는 tool output의 일부로 대화에 직접 포함됩니다.

Snippet 13: Retrieve memories as a tool, which directly inserts memories into the conversation

```py
def load_memory(query: str, tool_context: ToolContext):
    """conversation history에 memories를 로드합니다.
    
    similarity search를 사용하여 사용자에 대한 memories를 검색하고,
    tool output으로 반환하여 대화에 직접 포함시킵니다.
    """
    response = tool_context.search_memory(query)
    return response.memories

agent = LlmAgent(
    ...,
    tools=[load_memory],
)
```
