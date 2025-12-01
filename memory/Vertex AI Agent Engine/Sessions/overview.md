# Vertex AI Agent Engine Sessions 개요

## 요약

이 문서는 Vertex AI Agent Engine Sessions에 대한 종합 개요를 제공합니다. Vertex AI Agent Engine Sessions는 사용자와 agents 간의 상호작용 기록을 유지하며, 장기 memory 및 대화 context에 대한 확정적인 소스를 제공합니다. Sessions를 사용하는 방법에는 Agent Development Kit(ADK agent를 배포하면 session management가 자동으로 처리됨)과 직접 API 호출이 있습니다. 핵심 개념으로는 Session(단일 진행 중인 상호작용의 메시지 및 작업의 시간순 시퀀스), Event(대화 내용 및 function calls와 같은 agent의 작업), State(현재 대화 중에만 관련된 임시 데이터), Memory(특정 사용자에 대해 여러 세션에 걸쳐 액세스할 수 있는 개인화된 정보)가 있습니다. 핵심 기능으로는 새 대화 시작, 기존 대화 재개, 진행 상황 저장, 대화 나열, 정리가 포함됩니다.

---

Vertex AI Agent Engine Sessions는 사용자와 agents 간의 상호작용 기록을 유지합니다. Sessions는 장기 memory 및 대화 context에 대한 확정적인 소스를 제공합니다.

Vertex AI Agent Engine Sessions를 사용하는 몇 가지 옵션이 있습니다:

- Agent Development Kit: Agent Development Kit (ADK) agent를 Vertex AI Agent Engine에 배포하면 session management가 자동으로 처리됩니다.

- API calls: ADK agent를 사용하여 sessions를 관리하지 않으려면 Vertex AI Agent Engine Sessions에 직접 API 호출을 할 수 있습니다.

## Core concepts

- Session: Session은 사용자와 agent system 간의 단일 진행 중인 상호작용에 대한 메시지 및 작업(events)의 시간순 시퀀스를 나타냅니다.

- Event: Event는 대화의 내용과 function calls와 같은 agents가 수행한 작업을 저장합니다.

- State: State는 현재 대화 중에만 관련된 임시 데이터를 보유합니다.

- Memory: Memory는 특정 사용자에 대해 여러 세션에 걸쳐 액세스할 수 있는 개인화된 정보입니다. Agent는 memories를 사용하여 사용자에 대한 응답을 개인화하고 cross-session continuity를 보장할 수 있습니다.

## Core functionalities

Vertex AI Agent Engine Sessions의 핵심 기능은 다음을 포함합니다:

- Starting new conversations: 사용자가 agent와 상호작용을 시작할 때 새 sessions를 생성합니다.

- Resuming existing conversations: 특정 session을 검색하여 agent가 일시 중지된 대화를 재개할 수 있게 합니다.

- Saving progress: Session의 기록에 새로운 상호작용(events)을 추가하여 session을 업데이트합니다.

- Listing conversations: 특정 사용자 및 애플리케이션에 대한 활성 session threads를 찾습니다.

- Cleaning up: 대화가 완료되거나 더 이상 필요하지 않을 때 session objects 및 관련 데이터를 삭제합니다.
