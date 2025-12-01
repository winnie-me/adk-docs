# Quickstart with Vertex AI Agent Engine SDK

## 요약

이 문서는 Vertex AI Agent Engine SDK를 사용하여 Vertex AI Agent Engine Sessions와 Memory Bank에 직접 API 호출을 수행하는 방법을 설명하는 튜토리얼입니다.
Vertex AI Agent Engine SDK는 agent framework가 호출을 조율하지 않고 직접 제어하고 싶을 때, 또는 Agent Development Kit (ADK)가 아닌 다른 agent framework(LangGraph 등)와 Sessions 및 Memory Bank를 통합하고 싶을 때 사용합니다.
주요 단계는 다음과 같습니다: 1) Vertex AI Agent Engine Sessions를 사용하여 memories 생성 또는 직접 memories 업로드, 2) memories 검색 및 사용, 3) 정리.
이 튜토리얼은 ADK orchestration 없이 Memory Bank의 동작을 직접 제어하고 싶거나, Memory Bank가 memories를 생성하는 방법을 이해하고 싶을 때 유용합니다.

---

이 튜토리얼은 Vertex AI Agent Engine SDK를 사용하여 Vertex AI Agent Engine Sessions와 Memory Bank에 직접 API 호출을 수행하는 방법을 시연합니다.
agent framework가 호출을 조율하지 않고 직접 제어하고 싶거나, Agent Development Kit (ADK)가 아닌 다른 agent framework와 Sessions 및 Memory Bank를 통합하고 싶을 때 Vertex AI Agent Engine SDK를 사용하세요.

ADK를 사용한 quickstart는 Quickstart with Agent Development Kit을 참조하세요.

이 튜토리얼은 다음 단계를 사용합니다:

1. 다음 옵션을 사용하여 memories 생성:
    - Vertex AI Agent Engine Memory Bank를 사용하여 memories 생성: Vertex AI Agent Engine Sessions에 sessions와 events를 작성하여 Vertex AI Agent Engine Memory Bank가 memories를 생성할 수 있는 소스로 사용합니다.
    - memories 직접 업로드: 지속할 정보를 완전히 제어하고 싶다면 직접 memories를 작성하거나 agent가 memories를 구축하도록 합니다.
2. memories 검색.
3. 정리.

> Agent Engine SDK와 함께 Memory Bank를 사용하는 예제를 보려면 다음 환경 중 하나에서 "Get started with Memory Bank" notebook을 실행하세요:
> LangGraph와 함께 Memory Bank를 사용하는 예제를 보려면 다음 환경 중 하나에서 "Get started with Memory Bank - LangGraph" notebook을 실행하세요:

## Before you begin

이 튜토리얼에서 설명하는 단계를 완료하려면 먼저 Set up for Memory Bank의 단계를 따라야 합니다.

> Note: 이미 Google Cloud Project가 있는 경우, project number와 location으로 가이드를 따를 수 있습니다. 처음 Google Cloud를 사용하는 경우, gmail 계정으로 가입하여 Express Mode Registration을 통해 청구 없이 Express Mode Project 및 API key를 얻을 수 있으며, Vertex AI Agent Engine SDK를 초기화할 때 API key를 사용할 수 있습니다.

## Generate memories with Vertex AI Agent Engine Sessions

Vertex AI Agent Engine Sessions와 Memory Bank를 설정한 후, sessions를 생성하고 events를 추가할 수 있습니다.
Memories는 사용자와 agent 간의 대화에서 사실로 생성되어 향후 사용자 상호작용에 사용할 수 있게 됩니다.
자세한 내용은 Generate memories 및 Fetch memories를 참조하세요.

> Note: direct contents source를 사용하여 GenerateMemories payload에 대화 기록을 직접 제공할 수도 있습니다.

1. 불투명한 user ID로 session을 생성합니다.
    이 session에서 생성된 모든 memories는 memories를 생성할 때 scope를 명시적으로 제공하지 않는 한 scope {"user_id": "USER_ID"}로 자동 키 지정됩니다.

2. session에 events를 반복적으로 업로드합니다.
    Events는 사용자, agent, tools 간의 모든 상호작용을 포함할 수 있습니다.
    정렬된 events 목록은 session의 대화 기록을 나타냅니다.
    이 대화 기록은 특정 사용자에 대한 memories를 생성하기 위한 소스 자료로 사용됩니다.

3. 대화 기록에서 memories를 생성하려면 session에 대한 memory generation 요청을 트리거합니다:

## Upload memories

원시 대화를 사용하여 memories를 생성하는 대신, pre-extracted facts와 함께 GenerateMemories를 사용하여 memories를 업로드하거나 agent가 직접 추가하도록 할 수 있습니다.
Memory Bank가 콘텐츠에서 정보를 추출하는 대신, 사용자에 대해 저장해야 하는 사실을 직접 제공합니다.
사용자에 대한 사실을 1인칭으로 작성하는 것을 권장합니다(예: I am a software engineer).

또는 CreateMemory를 사용하여 memory extraction 또는 consolidation에 Memory Bank를 사용하지 않고 memories를 업로드할 수 있습니다.

> Caution: CreateMemory를 사용하여 업로드된 memories는 기존 memories와 통합되지 않으므로, 동일한 scope에 대해 중복된 memories가 발생할 수 있습니다.
생성된 memories는 similarity search에 사용할 수 있으며, memories를 생성할 때 향후 요청에 대해 통합될 수 있습니다.

## Retrieve and use memories

사용자에 대한 memories를 검색하고 system instructions에 포함하여 LLM이 개인화된 context에 액세스할 수 있도록 할 수 있습니다.

scope-based 방법을 사용하여 memories를 검색하는 방법에 대한 자세한 내용은 Fetch memories를 참조하세요.

jinja를 사용하여 구조화된 memories를 prompt로 변환할 수 있습니다:

## Delete memories

resource name을 사용하여 특정 memory를 삭제할 수 있습니다:

## Clean up

이 프로젝트에서 사용한 모든 리소스를 정리하려면 quickstart에 사용한 Google Cloud project를 삭제할 수 있습니다.

그렇지 않으면 이 튜토리얼에서 생성한 개별 리소스를 다음과 같이 삭제할 수 있습니다:

1. 다음 코드 샘플을 사용하여 Vertex AI Agent Engine instance를 삭제합니다.
    이는 Vertex AI Agent Engine instance와 연결된 모든 sessions 또는 memories도 삭제합니다.

2. 로컬에서 생성한 파일을 삭제합니다.
