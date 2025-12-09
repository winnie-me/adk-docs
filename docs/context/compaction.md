# 성능을 위한 agent context 압축

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v1.16.0</span>
</div>

## 요약

ADK Context Compaction은 agent가 실행되면서 수집되는 context 정보의 크기를 줄여 성능을 향상시키는 기능입니다. 이 기능은 *sliding window* 방식을 사용하여 Session 내의 오래된 workflow event 데이터를 요약합니다. `compaction_interval`과 `overlap_size`를 설정하여 압축 빈도와 유지할 데이터 양을 제어할 수 있으며, 필요시 `LlmEventSummarizer`를 사용하여 요약에 사용할 AI 모델을 커스터마이징할 수 있습니다.

---

ADK agent가 실행되면서 사용자 지시사항, 검색된 데이터, tool 응답, 생성된 콘텐츠를 포함한 *context* 정보를 수집합니다. 이 context 데이터의 크기가 커질수록 agent 처리 시간도 일반적으로 증가합니다. 더 많은 데이터가 agent가 사용하는 생성형 AI 모델로 전송되어 처리 시간이 늘어나고 응답이 느려집니다. ADK Context Compaction 기능은 agent workflow event history의 오래된 부분을 요약하여 agent가 실행되는 동안 context의 크기를 줄이도록 설계되었습니다.

Context Compaction 기능은 [Session](/adk-docs/sessions/session/) 내에서 agent workflow event 데이터를 수집하고 요약하기 위해 *sliding window* 방식을 사용합니다. agent에서 이 기능을 구성하면 현재 Session에서 특정 수의 workflow event 또는 invocation에 도달하면 오래된 이벤트의 데이터를 요약합니다.

## Context compaction 구성

workflow의 App 객체에 Events Compaction Configuration 설정을 추가하여 agent workflow에 context compaction을 추가합니다. 구성의 일부로 다음 샘플 코드에 표시된 대로 compaction interval과 overlap size를 지정해야 합니다:

```python
from google.adk.apps.app import App
from google.adk.apps.app import EventsCompactionConfig

app = App(
    name='my-agent',
    root_agent=root_agent,
    events_compaction_config=EventsCompactionConfig(
        compaction_interval=3,  # 3개의 새로운 invocation마다 compaction을 트리거합니다.
        overlap_size=1          # 이전 window의 마지막 invocation을 포함합니다.
    ),
)
```

구성이 완료되면 ADK `Runner`가 session이 interval에 도달할 때마다 백그라운드에서 compaction 프로세스를 처리합니다.

## Context compaction 예제

`compaction_interval`을 3으로, `overlap_size`를 1로 설정하면 event 3, 6, 9가 완료될 때 event 데이터가 압축됩니다. overlap 설정은 두 번째 요약 압축 및 이후 각 요약의 크기를 증가시킵니다. 그림 1에 표시되어 있습니다.

![Context compaction example illustration](/adk-docs/assets/context-compaction.svg)
**그림 1.** interval 3과 overlap 1을 사용한 event compaction 구성의 예시.

이 예제 구성에서 context 압축 작업은 다음과 같이 수행됩니다:

1.  **Event 3 완료**: 모든 3개의 event가 요약으로 압축됩니다
1.  **Event 6 완료**: Event 3부터 6까지가 압축되며, 이전 event 1개의 overlap이 포함됩니다
1.  **Event 9 완료**: Event 6부터 9까지가 압축되며, 이전 event 1개의 overlap이 포함됩니다

## 구성 설정

이 기능의 구성 설정은 event 데이터가 얼마나 자주 압축되는지와 agent workflow가 실행되는 동안 얼마나 많은 데이터가 유지되는지를 제어합니다. 선택적으로 compactor 객체를 구성할 수 있습니다

*   **`compaction_interval`**: 이전 event 데이터의 compaction을 트리거하는 완료된 event 수를 설정합니다.
*   **`overlap_size`**: 새로 압축된 context 세트에 이전에 압축된 event 중 몇 개가 포함되는지 설정합니다.
*   **`summarizer`**: (선택사항) 요약에 사용할 특정 AI 모델을 포함한 summarizer 객체를 정의합니다. 자세한 내용은 [Summarizer 정의](#define-summarizer)를 참조하세요.

### Summarizer 정의 {#define-summarizer}
summarizer를 정의하여 context 압축 프로세스를 커스터마이징할 수 있습니다.
LlmEventSummarizer 클래스를 사용하면 요약에 사용할 특정 모델을 지정할 수 있습니다.
다음 코드 예제는 커스텀 summarizer를 정의하고 구성하는 방법을 보여줍니다:

```python
from google.adk.apps.app import App, EventsCompactionConfig
from google.adk.apps.llm_event_summarizer import LlmEventSummarizer
from google.adk.models import Gemini

# 요약에 사용할 AI 모델을 정의합니다:
summarization_llm = Gemini(model="gemini-2.5-flash")

# 커스텀 모델로 summarizer를 생성합니다:
my_summarizer = LlmEventSummarizer(llm=summarization_llm)

# 커스텀 summarizer와 compaction 설정으로 App을 구성합니다:
app = App(
    name='my-agent',
    root_agent=root_agent,
    events_compaction_config=EventsCompactionConfig(
        compaction_interval=3,
        overlap_size=1,
        summarizer=my_summarizer,
    ),
)
```

`SlidingWindowCompactor`의 동작을 `LlmEventSummarizer` 클래스의 `prompt_template` 설정을 변경하는 것을 포함하여 해당 summarizer 클래스를 수정하여 더욱 세밀하게 조정할 수 있습니다. 자세한 내용은 [`LlmEventSummarizer` 코드](https://github.com/google/adk-python/blob/main/src/google/adk/apps/llm_event_summarizer.py#L60)를 참조하세요.
