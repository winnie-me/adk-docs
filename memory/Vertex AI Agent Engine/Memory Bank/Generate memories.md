# Generate memories

## 요약

이 문서는 Memory Bank에서 memories를 생성하는 방법을 설명합니다.
Memory Bank는 사용자와 agent 간의 대화에서 장기 memories를 구성할 수 있게 합니다.
Memory generation은 Extraction과 Consolidation 두 단계로 구성됩니다.
Extraction은 사용자와 agent의 대화에서 사용자에 대한 정보를 추출하고, Consolidation은 동일한 scope를 가진 기존 memories와 비교하여 중복 제거, 업데이트, 삭제를 수행합니다.
Memory topics는 Memory Bank가 의미 있다고 간주하여 지속할 정보를 식별합니다.
Managed topics와 Custom topics 두 가지 유형이 있으며, 기본적으로 USER_PERSONAL_INFO, USER_PREFERENCES, KEY_CONVERSATION_DETAILS, EXPLICIT_INSTRUCTIONS가 포함됩니다.
Memory generation은 GenerateMemories를 사용하여 세션 종료 시 또는 세션 내 정기적으로 트리거할 수 있으며, background에서 비동기적으로 실행할 수 있습니다.
Data source로는 payload의 events, Vertex AI Agent Engine Sessions, pre-extracted facts를 사용할 수 있습니다.
또한 multimodal input(이미지, 비디오, 오디오)에서도 memories를 추출할 수 있습니다.

---

Memory Bank를 사용하면 사용자와 agent 간의 대화에서 장기 memories를 구성할 수 있습니다.
이 페이지는 memory generation이 작동하는 방식, memories 추출 방식을 커스터마이징하는 방법, memory generation을 트리거하는 방법을 설명합니다.

이 가이드에서 설명하는 단계를 완료하려면 먼저 Set up for Memory Bank의 단계를 따라야 합니다.

## Understanding memory generation

> Important: 모든 user-agent 상호작용이 memories 생성 또는 업데이트로 이어지는 것은 아닙니다. Memory Bank는 향후 상호작용에 가치 있다고 판단되는 정보만 지속합니다.
> Caution: Memory Bank는 민감하거나 개인 데이터를 제외하도록 지시받았지만, 시스템이 완벽하지는 않습니다. 따라서 일부 민감하거나 개인 정보가 여전히 저장될 수 있다고 가정해야 하며, 이러한 데이터를 필터링하기 위해 이 기능에만 의존해서는 안 됩니다.

Memory Bank는 source data에서 memories를 추출하고, 시간이 지남에 따라 memories를 추가, 업데이트, 제거하여 특정 memories 컬렉션(scope로 정의됨)에 대한 memories를 자체 큐레이션합니다.

Memory generation을 트리거하면, Memory Bank는 다음 작업을 수행합니다:

Extraction: 사용자와 agent의 대화에서 사용자에 대한 정보를 추출합니다.
instance의 memory topics 중 최소 하나와 일치하는 정보만 지속됩니다.

Consolidation: 추출된 정보를 기반으로 동일한 scope를 가진 기존 memories를 삭제하거나 업데이트해야 하는지 식별합니다.
Memory Bank는 새로운 memories가 기존 memories와 병합되기 전에 중복되거나 모순되지 않는지 확인합니다.
기존 memories가 새로운 정보와 겹치지 않으면 새로운 memory가 생성됩니다.

그림: Memory generation algorithm

Memory revisions를 사용하여 memory generation의 중간 단계를 검사하고 여러 요청에 걸쳐 memory가 어떻게 변경되는지 볼 수 있습니다.
각 revision은 extraction 단계의 중간 출력(extracted_memories)과 각 memory generation 요청에 대한 최종 consolidation 단계(fact)를 포함합니다.

### Memory topics

"Memory topics"는 Memory Bank가 의미 있다고 간주하여 생성된 memories로 지속해야 하는 정보를 식별합니다.
Memory Bank는 두 가지 유형의 memory topics를 지원합니다:

- Managed topics: Label과 instructions는 Memory Bank에 의해 정의됩니다.
    Managed topic의 이름만 제공하면 됩니다.
    예를 들어:
- Custom topics: Label과 instructions는 Memory Bank instance를 설정할 때 사용자가 정의합니다.
    Memory Bank의 extraction 단계를 위한 prompt에서 사용됩니다.
    예를 들어:
    Custom topics를 사용할 때는 대화에서 memories를 추출하는 방법을 시연하기 위해 few-shot examples도 제공하는 것이 좋습니다.

기본적으로 Memory Bank는 다음 managed topics를 모두 지속합니다:

- Personal information (USER_PERSONAL_INFO): 이름, 관계, 취미, 중요한 날짜와 같은 사용자에 대한 중요한 개인 정보.
    예를 들어, "I work at Google" 또는 "My wedding anniversary is on December 31".
- User preferences (USER_PREFERENCES): 명시되거나 암시된 좋아함, 싫어함, 선호하는 스타일 또는 패턴.
    예를 들어, "I prefer the middle seat."
- Key conversation events and task outcomes (KEY_CONVERSATION_DETAILS): 대화 내의 중요한 마일스톤 또는 결론.
    예를 들어, "I booked plane tickets for a round trip between JFK and SFO.
    I leave on June 1, 2025 and return on June 7, 2025."
- Explicit remember / forget instructions (EXPLICIT_INSTRUCTIONS): 사용자가 agent에게 명시적으로 기억하거나 잊어달라고 요청하는 정보.
    예를 들어, 사용자가 "Remember that I primarily use Python"이라고 말하면, Memory Bank는 "I primarily use Python"과 같은 memory를 생성합니다.

이는 다음 managed memory topics 세트를 사용하는 것과 동일합니다:

Memory Bank가 지속하는 topics를 커스터마이징하려면, Memory Bank를 설정할 때 customization configuration에서 memory topics를 설정하세요.

## Triggering memory generation

GenerateMemories를 사용하여 세션 종료 시 또는 세션 내 정기적으로 memory generation을 트리거할 수 있습니다.
Memory generation은 source conversations에서 핵심 context를 추출하고 동일한 scope를 가진 기존 memories와 결합합니다.
예를 들어, {"user_id": "123", "session_id": "456"}과 같은 scope를 사용하여 session-level memories를 생성할 수 있습니다.
동일한 scope를 가진 memories는 함께 통합되고 검색될 수 있습니다.

GenerateMemories는 long-running operation입니다.
작업이 완료되면, AgentEngineGenerateMemoriesOperation에 생성된 memories 목록이 포함됩니다(생성된 경우):

생성된 각 memory에는 해당 memory에 대해 수행된 action이 포함됩니다:

- CREATED: 새로운 memory가 추가되었음을 나타내며, 기존 memories에 의해 캡처되지 않은 새로운 개념을 나타냅니다.
- UPDATED: 기존 memory가 업데이트되었음을 나타내며, memory가 새로 추출된 정보와 유사한 개념을 다루는 경우 발생합니다.
    Memory의 fact는 새로운 정보로 업데이트되거나 동일하게 유지될 수 있습니다.
- DELETED: 기존 memory가 삭제되었음을 나타내며, 그 정보가 대화에서 추출된 새로운 정보와 모순되기 때문입니다.

> Note: Memory Bank가 user-agent 대화에서 의미 있는 정보를 찾지 못하면 memories가 생성되지 않습니다. Memories가 생성될 것으로 예상했다면 troubleshooting guide를 참조하세요.

CREATED 또는 UPDATED memories의 경우, GetMemories를 사용하여 memory의 전체 내용을 검색할 수 있습니다.
DELETED memories를 검색하면 404 오류가 발생합니다.

### Generating memories in the background

GenerateMemories는 long-running operation입니다.
기본적으로 client.agent_engines.generate_memories는 작업이 완료될 때까지 작업을 polling하는 blocking function입니다.
Memory generation을 blocking operation으로 실행하는 것은 생성된 memories를 수동으로 검사하거나 최종 사용자에게 어떤 memories가 생성되었는지 알리고 싶을 때 유용합니다.

그러나 프로덕션 agent의 경우, 일반적으로 memory generation을 background에서 비동기 프로세스로 실행하려고 합니다.
대부분의 경우, client가 현재 실행에 대한 출력을 사용할 필요가 없으므로 응답을 기다리는 추가 지연 시간을 발생시킬 필요가 없습니다.
Memory generation을 background에서 실행하려면 wait_for_completion을 False로 설정하세요:

## Data sources

Memory generation을 위한 source data를 제공하는 여러 방법이 있습니다:

- Payload에서 events를 직접 제공합니다.

- Vertex AI Agent Engine Sessions를 사용하여 events를 제공합니다.

- Pre-extracted facts를 제공하여 동일한 scope를 가진 기존 memories와 통합합니다.

Payload에서 events를 직접 제공하거나 Vertex AI Agent Engine Sessions를 사용하면, 대화에서 정보가 추출되고 동일한 scope를 가진 기존 memories와 통합됩니다.
이러한 data sources에서 정보만 추출하려면 consolidation을 비활성화할 수 있습니다:

### Using events in payload as the data source

Payload에서 직접 제공된 events를 사용하여 memories를 생성하려면 direct_contents_source를 사용하세요.
이러한 events에서 의미 있는 정보가 추출되고 동일한 scope를 가진 기존 정보와 통합됩니다.
Vertex AI Agent Engine Sessions와 다른 session storage를 사용하는 경우 이 접근 방식을 사용할 수 있습니다.

### Using Vertex AI Agent Engine Sessions as the data source

Agent Engine Sessions를 사용하면, Memory Bank는 session events를 memory generation을 위한 source conversation으로 사용합니다.

생성된 memories의 scope를 지정하기 위해, Memory Bank는 기본적으로 session에서 user ID를 추출하여 사용합니다.
예를 들어, session의 user_id가 "123"이면 memories의 scope는 {"user_id": "123"}으로 저장됩니다.
Scope를 직접 제공할 수도 있으며, 이는 session의 user_id를 scope로 사용하는 것을 재정의합니다.

선택적으로, Session의 어떤 events가 포함되어야 하는지를 나타내는 time range를 제공할 수 있습니다.
제공되지 않으면 Session의 모든 events가 포함됩니다.

### Consolidating pre-extracted memories

Memory Bank의 자동 extraction 프로세스를 사용하는 대신, pre-extracted memories를 직접 제공할 수 있습니다.
Direct source memories는 동일한 scope를 가진 기존 memories와 통합됩니다.
이는 agent 또는 human-in-the-loop이 memories 추출을 담당하도록 하고 싶지만, 중복되거나 모순되는 memories가 없도록 Memory Bank의 consolidation을 여전히 활용하고 싶을 때 유용할 수 있습니다.

## Using multimodal input

Multimodal input에서 memories를 추출할 수 있습니다.
그러나 memories는 source content의 text, inline files, file data에서만 추출됩니다.
Function calls 및 responses를 포함한 다른 모든 content는 memories를 생성할 때 무시됩니다.

사용자가 제공한 이미지, 비디오, 오디오에서 memories를 추출할 수 있습니다.
Multimodal input이 제공하는 context가 Memory Bank에 의해 향후 상호작용에 의미 있다고 판단되면, 입력에서 추출된 정보를 포함하는 텍스트 memory가 생성될 수 있습니다.
예를 들어, 사용자가 "This is my dog"라는 텍스트와 함께 골든 리트리버 이미지를 제공하면, Memory Bank는 "My dog is a golden retriever"와 같은 memory를 생성합니다.

예를 들어, payload에서 이미지와 이미지에 대한 context를 제공할 수 있습니다:
```python 
from google import genai
import vertexai

with open(file_name, "rb") as f:
    inline_data = f.read()

events = [
  vertexai.types.GenerateMemoriesRequestDirectContentsSourceEvent(
    content=genai.types.Content(
      role="user",
      parts=[
        genai.types.Part.from_text(text="This is my dog"),
        genai.types.Part.from_bytes(
          data=inline_data,
          mime_type="image/jpeg",
        ),
        genai.types.Part.from_uri(
          file_uri="gs://cloud-samples-data/generative-ai/image/dog.jpg",
          mime_type="image/jpeg",
        )
      ]
    )
  )
]
```

Vertex AI Agent Engine Sessions를 data source로 사용할 때, multimodal content는 Session의 events에 직접 제공됩니다.
