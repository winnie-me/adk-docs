# Variance across frameworks and models

## 요약

이 문서는 다양한 agent frameworks와 models 간의 차이점을 설명합니다. 핵심 아이디어는 유사하지만, 서로 다른 agent frameworks는 sessions, events, state를 고유한 방식으로 구현합니다. Agent frameworks는 코드와 LLM 사이의 universal translator 역할을 하며, 개발자는 일관된 내부 데이터 구조로 작업하고, framework는 이를 LLM이 요구하는 정확한 형식으로 변환합니다. 최종 목표는 LLM이 이해할 수 있는 "request"를 생성하는 것으로, Google의 Gemini models의 경우 List[Content] 형식입니다. ADK는 명시적인 Session 객체를 사용하며 Event 객체 목록과 별도의 state 객체를 포함합니다. LangGraph는 공식적인 "session" 객체가 없으며, state가 session입니다. LangGraph의 state는 mutable하여 변환 가능하고, history compaction과 같은 전략으로 기록을 변경할 수 있어 긴 대화와 token 한계를 관리하는 데 유용합니다.

---

핵심 아이디어는 유사하지만, 서로 다른 agent frameworks는 sessions, events, state를 고유한 방식으로 구현합니다. Agent frameworks는 LLM을 위한 대화 기록과 state를 유지하고, 이 context를 사용하여 LLM 요청을 구축하며, LLM 응답을 파싱하고 저장하는 책임이 있습니다.

Agent frameworks는 코드와 LLM 사이의 universal translator 역할을 합니다. 개발자인 당신은 각 대화 턴에 대해 framework의 일관된 내부 데이터 구조로 작업하는 반면, framework는 이러한 구조를 LLM이 요구하는 정확한 형식으로 변환하는 중요한 작업을 처리합니다. 이 추상화는 강력합니다. agent의 로직을 사용 중인 특정 LLM에서 분리하여 vendor lock-in을 방지하기 때문입니다.

(그림: Figure 2: Flow of context management for agents)

궁극적으로, 목표는 LLM이 이해할 수 있는 "request"를 생성하는 것입니다. Google의 Gemini models의 경우, 이것은 List[Content]입니다. 각 Content 객체는 두 개의 키를 포함하는 간단한 딕셔너리와 같은 구조입니다: 누가 말하는지를 정의하는 role("user" 또는 "model")과 메시지의 실제 내용을 정의하는 parts(텍스트, 이미지, tool calls 등).

Framework는 API 호출을 하기 전에 내부 객체(예: ADK Event)에서 데이터를 Content 객체의 해당 role과 parts로 매핑하는 것을 자동으로 처리합니다. 본질적으로, framework는 개발자를 위한 안정적인 내부 API를 제공하는 동시에, 배후에서 서로 다른 LLM의 복잡하고 다양한 외부 API를 관리합니다.

ADK는 Event 객체 목록과 별도의 state 객체를 포함하는 명시적인 Session 객체를 사용합니다. Session은 파일 캐비닛과 같으며, 하나의 폴더는 대화 기록(events)을 위한 것이고 다른 하나는 working memory(state)를 위한 것입니다.

LangGraph는 공식적인 "session" 객체가 없습니다. 대신, state가 session입니다. 이 모든 것을 포함하는 state 객체는 대화 기록(Message 객체 목록으로)과 다른 모든 working data를 보유합니다. 전통적인 session의 append-only 로그와 달리, LangGraph의 state는 mutable합니다. 변환될 수 있으며, history compaction과 같은 전략이 기록을 변경할 수 있습니다. 이것은 긴 대화와 token 한계를 관리하는 데 유용합니다.
