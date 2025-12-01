# Managing long context conversation: tradeoffs and optimizations

## 요약

이 문서는 긴 대화 context를 관리하는 방법과 트레이드오프를 설명합니다. 긴 대화는 Context Window Limits, API Costs, Latency, Quality 문제를 야기합니다. Compaction strategies는 긴 대화 기록을 축소하여 모델의 context window에 맞추고, API 비용과 지연 시간을 줄입니다. 주요 전략으로는 Keep the last N turns, Token-Based Truncation, Recursive Summarization이 있습니다. 비용이 많이 드는 작업(예: recursive summarization)은 백그라운드에서 비동기적으로 수행하고 결과를 영구 저장해야 합니다. Compaction 트리거 메커니즘은 Count-Based Triggers, Time-Based Triggers, Event-Based Triggers로 구분됩니다. Session compaction은 대화 기록에서 정보를 추출하는 memory generation의 주요 예시입니다.

---

단순한 아키텍처에서, session은 사용자와 agent 간의 대화에 대한 불변 로그입니다. 그러나 대화가 확장됨에 따라, 대화의 token 사용량이 증가합니다. 현대 LLM은 긴 context를 처리할 수 있지만, 특히 latency-sensitive 애플리케이션의 경우 제한이 존재합니다:

1. Context Window Limits: 모든 LLM은 한 번에 처리할 수 있는 최대 텍스트 양(context window)을 가집니다. 대화 기록이 이 한계를 초과하면 API 호출이 실패합니다.
2. API Costs ($): 대부분의 LLM 제공업체는 보내고 받는 token 수를 기준으로 요금을 청구합니다. 짧은 기록은 더 적은 token과 턴당 더 낮은 비용을 의미합니다.
3. Latency (Speed): 모델에 더 많은 텍스트를 보내는 것은 처리하는 데 더 오래 걸리며, 사용자에 대한 더 느린 응답 시간을 초래합니다. Compaction은 agent를 빠르고 반응적으로 느껴지게 유지합니다.
4. Quality: Token 수가 증가함에 따라, context의 추가 노이즈와 autoregressive error로 인해 성능이 악화될 수 있습니다.

Agent와의 긴 대화를 관리하는 것은 장기 여행을 위해 여행 가방을 싸는 현명한 여행자에 비유할 수 있습니다. 여행 가방은 agent의 제한된 context window를 나타내고, 옷과 물건은 대화에서 나온 정보 조각입니다. 모든 것을 그냥 집어넣으려고 하면, 여행 가방이 너무 무겁고 정리되지 않아 필요한 것을 빠르게 찾기 어려워집니다—과부하된 context window가 처리 비용을 증가시키고 응답 시간을 늦추는 것처럼. 반면, 너무 적게 싸면 여권이나 따뜻한 코트와 같은 필수 품목을 뒤에 두고 전체 여행을 손상시킬 위험이 있습니다—agent가 중요한 context를 잃어 관련 없거나 부정확한 답변으로 이어질 수 있는 것처럼. 여행자와 agent 모두 유사한 제약 하에서 작동합니다: 성공은 얼마나 많이 운반할 수 있는지가 아니라 필요한 것만 운반하는 것에 달려 있습니다.

Compaction strategies는 긴 대화 기록을 축소하여 대화를 모델의 context window에 맞도록 압축하고, API 비용과 지연 시간을 줄입니다. 대화가 길어질수록, 각 턴에 모델에 보내는 기록이 너무 커질 수 있습니다. Compaction strategies는 가장 중요한 context를 보존하려고 하면서 지능적으로 기록을 트리밍하여 이를 해결합니다.

그렇다면 가치 있는 정보를 잃지 않고 Session에서 어떤 content를 버려야 할지 어떻게 알 수 있을까요? 전략은 간단한 truncation부터 정교한 compaction까지 다양합니다:

• Keep the last N turns: 이것은 가장 간단한 전략입니다. Agent는 대화의 가장 최근 N 턴만 유지하고("sliding window") 더 오래된 모든 것을 버립니다.
• Token-Based Truncation: 기록을 모델에 보내기 전에, agent는 메시지의 token을 계산합니다. 가장 최근부터 시작하여 뒤로 작업합니다. 미리 정의된 token 한계(예: 4000 tokens)를 초과하지 않고 가능한 한 많은 메시지를 포함합니다. 더 오래된 모든 것은 단순히 잘립니다.
• Recursive Summarization: 대화의 오래된 부분은 AI 생성 요약으로 대체됩니다. 대화가 성장함에 따라, agent는 주기적으로 다른 LLM 호출을 사용하여 가장 오래된 메시지를 요약합니다. 이 요약은 그런 다음 기록의 압축된 형태로 사용되며, 종종 더 최근의 문자 그대로의 메시지 앞에 접두사로 붙습니다.

예를 들어, ADK 앱에 내장된 플러그인을 사용하여 모델에 보내는 context를 제한하여 마지막 N 턴을 유지할 수 있습니다. 이것은 session storage에 저장된 역사적 events를 수정하지 않습니다:

Snippet 3: Session truncation to only use the last N turns with ADK

```py
from google.adk.apps import App 
from google.adk.plugins.context_filter_plugin import ContextFilterPlugin 
app = App( 
 name='hello_world_app', 
 root_agent=agent, 
 plugins=[ 
# Keep the last 10 turns and the most recent user query. 
 ContextFilterPlugin(num_invocations_to_keep=10), 
 ], 
)
```

정교한 compaction strategies가 비용과 지연 시간을 줄이는 것을 목표로 하기 때문에, 비용이 많이 드는 작업(예: recursive summarization)을 백그라운드에서 비동기적으로 수행하고 결과를 영구 저장하는 것이 중요합니다. "백그라운드에서"는 클라이언트가 기다리지 않도록 보장하고, "영구 저장"은 비용이 많이 드는 계산이 과도하게 반복되지 않도록 보장합니다. 종종, agent의 memory manager는 이러한 recursive summaries를 생성하고 영구 저장하는 책임이 있습니다. Agent는 또한 어떤 events가 압축된 요약에 포함되었는지 기록을 유지해야 합니다. 이것은 원래의 더 장황한 events가 불필요하게 LLM에 전송되는 것을 방지합니다.

또한, agent는 compaction이 필요한 시기를 결정해야 합니다. 트리거 메커니즘은 일반적으로 몇 가지 구별되는 범주로 나뉩니다:

• Count-Based Triggers(즉, token size 또는 turn count threshold): 대화가 특정 미리 정의된 임계값을 초과하면 대화가 압축됩니다. 이 접근 방식은 context 길이를 관리하는 데 종종 "충분히 좋습니다".
• Time-Based Triggers: Compaction은 대화의 크기가 아니라 활동 부족에 의해 트리거됩니다. 사용자가 설정된 기간(예: 15분 또는 30분) 동안 상호작용을 중단하면, 시스템은 백그라운드에서 compaction 작업을 실행할 수 있습니다.
• Event-Based Triggers(즉, Semantic/Task Completion): Agent는 특정 작업, 하위 목표, 또는 대화 주제가 종료되었음을 감지할 때 compaction을 트리거하기로 결정합니다.

예를 들어, ADK의 EventsCompactionConfig를 사용하여 구성된 턴 수 후에 LLM 기반 요약을 트리거할 수 있습니다:

Snippet 4: Session compaction using summarization with ADK

```py
from google.adk.apps import App 
from google.adk.apps.app import EventsCompactionConfig 
app = App( 
 name='hello_world_app', 
 root_agent=agent, 
 events_compaction_config=EventsCompactionConfig( 
 compaction_interval=5, 
 overlap_size=1, 
 ), 
)
```

Memory generation은 장황하고 노이즈가 많은 데이터 소스에서 지속적인 지식을 추출하는 광범위한 기능입니다. 이 섹션에서, 우리는 대화 기록에서 정보를 추출하는 주요 예시인 session compaction을 다 covered했습니다. Compaction은 전체 대화의 문자 그대로의 기록을 정제하여, 대화 채우기를 버리면서 핵심 사실과 요약을 추출합니다.

Compaction을 기반으로, 다음 섹션은 memory generation과 관리를 더 광범위하게 탐색할 것입니다. Agent의 장기 지식을 구축하기 위해 memories가 생성, 저장, 검색될 수 있는 다양한 방법을 논의할 것입니다.
