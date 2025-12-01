# Sessions for multi-agent systems

## 요약

이 문서는 multi-agent 시스템에서 session history를 관리하는 방법을 설명합니다. Session history와 LLM에 전송되는 context를 구별하는 것이 중요합니다. Agent frameworks는 두 가지 주요 접근 방식으로 multi-agent 시스템의 session history를 처리합니다: shared, unified history(모든 agents가 단일 로그에 기여) 또는 separate, individual histories(각 agent가 자신의 관점을 유지). Shared history 모델은 tightly coupled, collaborative tasks에 적합하며, ADK의 LLM-driven delegation을 사용하면 sub-agent의 모든 중간 events가 root agent와 동일한 session에 기록됩니다. Separate histories 모델에서는 각 agent가 자신의 private conversation history를 유지하며, Agent-as-a-Tool 또는 Agent-to-Agent (A2A) Protocol을 통해 통신합니다. Interoperability 측면에서는 framework의 내부 데이터 표현이 다른 framework의 agents와의 격리를 만듭니다. A2A communication은 메시지 교환을 가능하게 하지만 rich, contextual state 공유의 핵심 문제를 해결하지 못합니다. 더 견고한 패턴은 shared knowledge를 framework-agnostic data layer인 Memory로 추상화하는 것으로, 이는 heterogeneous agents가 custom translators 없이 공통 인지 리소스를 공유하여 진정한 협업 지능을 달성할 수 있게 합니다.

---

Multi-agent 시스템에서 여러 agents가 협력합니다. 각 agent는 더 작고 전문화된 작업에 집중합니다. 이러한 agents가 효과적으로 함께 작동하려면 정보를 공유해야 합니다. 아래 다이어그램에 표시된 것처럼, 시스템의 아키텍처는 정보를 공유하는 데 사용하는 통신 패턴을 정의합니다. 이 아키텍처의 핵심 구성 요소는 시스템이 session history—모든 상호작용의 지속적인 로그—를 처리하는 방법입니다.

(그림: Figure 3: Different multi-agent architectural patterns30)

이 history를 관리하는 아키텍처 패턴을 탐색하기 전에, LLM에 전송되는 context와 구별하는 것이 중요합니다. Session history를 전체 대화의 영구적이고 완전한 기록으로 생각하세요. 반면, context는 단일 턴에 대해 LLM에 전송되는 신중하게 제작된 정보 페이로드입니다. Agent는 history에서 관련 발췌만 선택하거나 모델의 응답을 안내하는 가이드 프리앰블과 같은 특수 포맷을 추가하여 이 context를 구성할 수 있습니다. 이 섹션은 LLM에 전송되는 context가 아니라 agents 간에 전달되는 정보에 초점을 맞춥니다.

Agent frameworks는 두 가지 주요 접근 방식 중 하나를 사용하여 multi-agent 시스템의 session history를 처리합니다: 모든 agents가 단일 로그에 기여하는 shared, unified history 또는 각 agent가 자신의 관점을 유지하는 separate, individual histories. 이 두 패턴 사이의 선택은 작업의 성격과 agents 간의 원하는 협업 스타일에 따라 달라집니다.

Shared, unified history 모델의 경우, 시스템의 모든 agents가 동일한 단일 대화 기록에서 읽고 모든 events를 기록합니다. 모든 agent의 메시지, tool call, 관찰은 시간순으로 하나의 중앙 로그에 추가됩니다. 이 접근 방식은 단일 소스의 진실이 필요한 tightly coupled, collaborative tasks에 가장 적합합니다. 예를 들어, 한 agent의 출력이 다음 agent의 직접 입력인 다단계 문제 해결 프로세스입니다. Shared history가 있어도, sub-agent는 LLM에 전달하기 전에 로그를 처리할 수 있습니다. 예를 들어, 관련 events의 하위 집합을 필터링하거나 각 event를 생성한 agent를 식별하는 레이블을 추가할 수 있습니다.

ADK의 LLM-driven delegation을 사용하여 sub-agents에 handoff하는 경우, sub-agent의 모든 중간 events가 root agent와 동일한 session에 기록됩니다:

Snippet 2: A2A communication across multiple agent frameworks

```py
from google.adk.agents import LlmAgent 
# The sub-agent has access to Session and writes events to it. 
sub_agent_1 = LlmAgent(...) 
# Optionally, the sub-agent can save the final response text (or structured output) to the specified state key.  
sub_agent_2 = LlmAgent( 
 ..., 
 output_key="..." 
) 
# Parent agent. 
root_agent = LlmAgent( 
 ..., 
 sub_agents=[sub_agent_1, sub_agent_2] 
)
```

Separate, individual histories 모델에서, 각 agent는 자신의 private conversation history를 유지하며 다른 agents에 대해 black box처럼 작동합니다. 중간 생각, tool 사용, 추론 단계와 같은 모든 내부 프로세스는 agent의 private log 내에 유지되며 다른 agents에게는 보이지 않습니다. 통신은 명시적 메시지를 통해서만 발생하며, agent는 프로세스가 아닌 최종 출력을 공유합니다.

이 상호작용은 일반적으로 Agent-as-a-Tool을 구현하거나 Agent-to-Agent (A2A) Protocol을 사용하여 구현됩니다. Agent-as-a-Tool을 사용하면, 한 agent가 다른 agent를 표준 tool처럼 호출하여 입력을 전달하고 최종 자체 포함 출력을 받습니다. Agent-to-Agent (A2A) Protocol을 사용하면, agents는 직접 메시징을 위한 구조화된 프로토콜을 사용합니다.

다음 세션에서 A2A 프로토콜을 더 자세히 탐색할 것입니다.

## Interoperability across multiple agent frameworks

(그림: Figure 4: A2A communication across multiple agents that use different frameworks)

Framework의 내부 데이터 표현 사용은 multi-agent 시스템에 대한 중요한 아키텍처 트레이드오프를 도입합니다: agent를 LLM에서 분리하는 추상화가 다른 agent frameworks를 사용하는 agents와의 격리도 만듭니다. 이 격리는 persistence layer에서 고정됩니다. Session에 대한 storage model은 일반적으로 데이터베이스 schema를 framework의 내부 객체에 직접 결합하여, 경직되고 상대적으로 이식 불가능한 대화 기록을 만듭니다. 따라서 LangGraph로 구축된 agent는 ADK 기반 agent에 의해 지속된 고유한 Session 및 Event 객체를 기본적으로 해석할 수 없어, 원활한 작업 handoff를 불가능하게 만듭니다.

이러한 격리된 agents 간의 협업을 조정하기 위한 하나의 새로운 아키텍처 패턴은 Agent-to-Agent (A2A) communication입니다. 이 패턴은 agents가 메시지를 교환할 수 있게 하지만, rich, contextual state를 공유하는 핵심 문제를 해결하지 못합니다. 각 agent의 대화 기록은 framework의 내부 schema로 인코딩됩니다. 결과적으로, session events를 포함하는 모든 A2A 메시지는 유용하려면 translation layer가 필요합니다.

Interoperability를 위한 더 견고한 아키텍처 패턴은 shared knowledge를 Memory와 같은 framework-agnostic data layer로 추상화하는 것을 포함합니다. Events와 Messages와 같은 원시 framework-specific 객체를 보존하는 Session store와 달리, memory layer는 처리된 표준 정보를 보유하도록 설계되었습니다. 요약, 추출된 엔티티, 사실과 같은 핵심 정보는 대화에서 추출되며 일반적으로 문자열이나 딕셔너리로 저장됩니다. Memory layer의 데이터 구조는 단일 framework의 내부 데이터 표현에 결합되지 않아, 보편적이고 공통 데이터 layer로 작동할 수 있게 합니다. 이 패턴은 heterogeneous agents가 custom translators 없이 공통 인지 리소스를 공유하여 진정한 collaborative intelligence를 달성할 수 있게 합니다.
