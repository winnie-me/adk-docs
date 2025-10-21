# Plugins

## 요약

이 문서는 Agent Development Kit (ADK)의 Plugins 기능에 대한 포괄적인 가이드입니다. Plugin은 agent workflow lifecycle의 다양한 단계에서 callback hooks를 사용하여 실행할 수 있는 사용자 정의 코드 모듈입니다. 문서에서는 Plugin의 정의, 작동 방식, 구현 방법, 그리고 다양한 callback hooks (User Message, Runner, Agent, Model, Tool, Event 등)에 대해 설명합니다. 또한 Plugin과 Agent Callbacks의 차이점과 각각의 사용 사례에 대해서도 자세히 다룹니다.

## Plugin이란 무엇인가요?

Agent Development Kit (ADK)의 Plugin은 callback hooks를 사용하여 agent workflow lifecycle의 다양한 단계에서 실행할 수 있는 사용자 정의 코드 모듈입니다. Plugin은 agent workflow 전반에 적용 가능한 기능에 사용됩니다. Plugin의 일반적인 응용 사례는 다음과 같습니다:

-   **로깅 및 추적**: 디버깅 및 성능 분석을 위해 agent, tool, 생성형 AI 모델 활동의 상세한 로그를 생성합니다.
-   **정책 강제**: 사용자가 특정 tool을 사용할 권한이 있는지 확인하고 권한이 없으면 실행을 방지하는 함수와 같은 보안 가드레일을 구현합니다.
-   **모니터링 및 메트릭**: Prometheus나 [Google Cloud Observability](https://cloud.google.com/stackdriver/docs) (이전 Stackdriver)와 같은 모니터링 시스템에 토큰 사용량, 실행 시간, 호출 횟수에 대한 메트릭을 수집하고 내보냅니다.
-   **응답 캐싱**: 요청이 이전에 이루어졌는지 확인하여 캐시된 응답을 반환하고 비용이 많이 드는 또는 시간이 오래 걸리는 AI 모델이나 tool 호출을 건너뛸 수 있습니다.
-   **요청 또는 응답 수정**: AI 모델 프롬프트에 동적으로 정보를 추가하거나 tool 출력 응답을 표준화합니다.

!!! tip
    보안 가드레일과 정책을 구현할 때는 Callbacks보다 더 나은 모듈성과 유연성을 위해 ADK Plugins를 사용하세요. 자세한 내용은 [Callbacks and Plugins for Security Guardrails](/adk-docs/safety/#callbacks-and-plugins-for-security-guardrails)를 참조하세요.

!!! warning "주의"
    Plugins는 [ADK web interface](../evaluate/#1-adk-web-run-evaluations-via-the-web-ui)에서 지원되지 않습니다. 
    ADK workflow에서 Plugins를 사용하는 경우 web interface 없이 workflow를 실행해야 합니다.

팁: 보안 가드레일과 정책을 구현할 때는 Callbacks보다 더 나은 모듈성과 유연성을 위해 ADK Plugins를 사용하세요. 자세한 내용은 [Callbacks and Plugins for Security Guardrails](../safety/index.md#callbacks-and-plugins-for-security-guardrails)를 참조하세요.

## Plugin은 어떻게 작동하나요?

ADK Plugin은 `BasePlugin` 클래스를 확장하고 하나 이상의 `callback` 메서드를 포함하며, Plugin이 agent lifecycle의 어느 지점에서 실행되어야 하는지를 나타냅니다. agent의 `Runner` 클래스에 Plugin을 등록하여 agent에 통합합니다. agent 애플리케이션에서 Plugin을 언제 어디서 트리거할 수 있는지에 대한 자세한 정보는 [Plugin callback hooks](#plugin-callback-hooks)를 참조하세요.

Plugin 기능은 ADK의 확장 가능한 아키텍처의 핵심 설계 요소인 [Callbacks](../callbacks/)를 기반으로 구축됩니다. 일반적인 Agent Callback이 *단일 agent, 단일 tool*에 대해 *특정 작업*으로 구성되는 반면, Plugin은 `Runner`에 *한 번* 등록되고 그 callback이 해당 runner가 관리하는 모든 agent, tool, LLM 호출에 *전역적으로* 적용됩니다. Plugin을 사용하면 관련된 callback 함수들을 함께 패키징하여 workflow 전반에서 사용할 수 있습니다. 이는 Plugin을 전체 agent 애플리케이션에 걸쳐 있는 기능을 구현하는 이상적인 솔루션으로 만듭니다.

## Plugin 정의 및 등록

이 섹션에서는 Plugin 클래스를 정의하고 agent workflow의 일부로 등록하는 방법을 설명합니다. 완전한 코드 예제는 저장소의 [Plugin Basic](https://github.com/google/adk-python/tree/main/contributing/samples/plugin_basic)을 참조하세요.

### Plugin 클래스 생성

다음 코드 예제와 같이 `BasePlugin` 클래스를 확장하고 하나 이상의 `callback` 메서드를 추가하는 것으로 시작하세요:

```py title="count_plugin.py"
from google.adk.agents.base_agent import BaseAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.plugins.base_plugin import BasePlugin

class CountInvocationPlugin(BasePlugin):
  """agent와 tool 호출을 계산하는 사용자 정의 plugin입니다."""

  def __init__(self) -> None:
    """카운터로 plugin을 초기화합니다."""
    super().__init__(name="count_invocation")
    self.agent_count: int = 0
    self.tool_count: int = 0
    self.llm_request_count: int = 0

  async def before_agent_callback(
      self, *, agent: BaseAgent, callback_context: CallbackContext
  ) -> None:
    """agent 실행을 계산합니다."""
    self.agent_count += 1
    print(f"[Plugin] Agent run count: {self.agent_count}")

  async def before_model_callback(
      self, *, callback_context: CallbackContext, llm_request: LlmRequest
  ) -> None:
    """LLM 요청을 계산합니다."""
    self.llm_request_count += 1
    print(f"[Plugin] LLM request count: {self.llm_request_count}")
```

이 예제 코드는 agent의 lifecycle 동안 이러한 작업의 실행을 계산하기 위해 `before_agent_callback`과 `before_model_callback`에 대한 callback을 구현합니다.

### Plugin 클래스 등록

`plugins` 매개변수를 사용하여 agent 초기화 중에 `Runner` 클래스의 일부로 Plugin 클래스를 등록하여 통합합니다. 이 매개변수로 여러 Plugin을 지정할 수 있습니다. 다음 코드 예제는 이전 섹션에서 정의한 `CountInvocationPlugin` plugin을 간단한 ADK agent와 함께 등록하는 방법을 보여줍니다.

```py
from google.adk.runners import InMemoryRunner
from google.adk import Agent
from google.adk.tools.tool_context import ToolContext
from google.genai import types
import asyncio

# plugin을 가져옵니다.
from .count_plugin import CountInvocationPlugin

async def hello_world(tool_context: ToolContext, query: str):
  print(f'Hello world: query is [{query}]')

root_agent = Agent(
    model='gemini-2.0-flash',
    name='hello_world',
    description='사용자 쿼리와 함께 hello world를 출력합니다.',
    instruction="""hello_world tool을 사용하여 hello world와 사용자 쿼리를 출력하세요.
    """,
    tools=[hello_world],
)

async def main():
  """agent의 메인 진입점입니다."""
  prompt = 'hello world'
  runner = InMemoryRunner(
      agent=root_agent,
      app_name='test_app_with_plugin',

      # 여기에 plugin을 추가하세요. 여러 plugin을 추가할 수 있습니다.
      plugins=[CountInvocationPlugin()],
  )

  # 나머지는 일반적인 ADK runner 시작과 동일합니다.
  session = await runner.session_service.create_session(
      user_id='user',
      app_name='test_app_with_plugin',
  )

  async for event in runner.run_async(
      user_id='user',
      session_id=session.id,
      new_message=types.Content(
        role='user', parts=[types.Part.from_text(text=prompt)]
      )
  ):
    print(f'** Got event from {event.author}')

if __name__ == "__main__":
  asyncio.run(main())
```

### Plugin과 함께 agent 실행

일반적으로 하듯이 plugin을 실행하세요. 다음은 명령줄에서 실행하는 방법을 보여줍니다:

```sh
python3 -m path.to.main
```

Plugins는 [ADK web interface](../evaluate/#1-adk-web-run-evaluations-via-the-web-ui)에서 지원되지 않습니다.
ADK workflow에서 Plugins를 사용하는 경우 web interface 없이 workflow를 실행해야 합니다.

앞서 설명한 agent의 출력은 다음과 유사해야 합니다:

```log
[Plugin] Agent run count: 1
[Plugin] LLM request count: 1
** Got event from hello_world
Hello world: query is [hello world]
** Got event from hello_world
[Plugin] LLM request count: 2
** Got event from hello_world
```


ADK agent 실행에 대한 자세한 정보는 [Quickstart](/get-started/quickstart/#run-your-agent) 가이드를 참조하세요.

## Plugin으로 workflow 구축

Plugin callback hooks는 agent의 실행 lifecycle을 가로채고, 수정하며, 심지어 제어하는 로직을 구현하는 메커니즘입니다. 각 hook은 특정 순간에 코드를 실행할 수 있도록 구현할 수 있는 Plugin 클래스의 특정 메서드입니다. hook의 반환값에 따라 두 가지 작동 모드 중에서 선택할 수 있습니다:

-   **관찰하기**: 반환값이 없는 hook을 구현합니다 (`None`). 이 접근법은 로깅이나 메트릭 수집과 같은 작업에 사용되며, agent의 workflow가 중단 없이 다음 단계로 진행할 수 있게 합니다. 예를 들어, Plugin에서 `after_tool_callback`을 사용하여 디버깅을 위해 모든 tool의 결과를 로그로 남길 수 있습니다.
-   **개입하기**: hook을 구현하고 값을 반환합니다. 이 접근법은 workflow를 단축시킵니다. `Runner`는 처리를 중단하고, 후속 plugin들과 원래 의도된 액션(예: Model 호출)을 건너뛰고, Plugin callback의 반환값을 결과로 사용합니다. 일반적인 사용 사례는 중복되고 비용이 많이 드는 API 호출을 방지하기 위해 `before_model_callback`을 구현하여 캐시된 `LlmResponse`를 반환하는 것입니다.
-   **수정하기**: hook을 구현하고 Context 객체를 수정합니다. 이 접근법을 사용하면 해당 모듈의 실행을 중단하지 않고 실행될 모듈의 컨텍스트 데이터를 수정할 수 있습니다. 예를 들어, Model 객체 실행을 위한 추가적이고 표준화된 프롬프트 텍스트를 추가하는 것입니다.

**주의:** Plugin callback 함수는 객체 수준에서 구현된 callback보다 우선순위를 가집니다. 이는 모든 Plugin callback 코드가 Agent, Model, 또는 Tool 객체 callback이 실행되기 *전에* 실행됨을 의미합니다. 또한 Plugin 수준의 agent callback이 빈 (`None`) 응답이 아닌 값을 반환하면, Agent, Model, 또는 Tool 수준의 callback은 *실행되지 않습니다* (건너뛰어집니다).

Plugin 설계는 코드 실행의 계층 구조를 설정하고 전역적인 관심사를 로컬 agent 로직과 분리합니다. Plugin은 `PerformanceMonitoringPlugin`과 같이 구축하는 상태를 가진 *모듈*이고, callback hooks는 해당 모듈 내에서 실행되는 특정 *함수*입니다. 이 아키텍처는 다음과 같은 중요한 방식으로 표준 Agent Callback과 근본적으로 다릅니다:

-   **범위**: Plugin hooks는 *전역적*입니다. `Runner`에 Plugin을 한 번 등록하면 그 hooks가 관리하는 모든 Agent, Model, Tool에 보편적으로 적용됩니다. 반면 Agent Callbacks는 *로컬적*이며, 특정 agent 인스턴스에 개별적으로 구성됩니다.
-   **실행 순서**: Plugin은 *우선순위*를 가집니다. 주어진 이벤트에 대해 Plugin hooks는 항상 해당하는 Agent Callback보다 먼저 실행됩니다. 이 시스템 동작은 Plugin을 보안 정책, 범용 캐싱, 애플리케이션 전체에 걸친 일관된 로깅과 같은 횡단 관심사 기능을 구현하는 올바른 아키텍처 선택으로 만듭니다.

### Agent Callbacks와 Plugins

이전 섹션에서 언급했듯이, Plugins와 Agent Callbacks 사이에는 일부 기능적 유사성이 있습니다. 다음 표는 Plugins와 Agent Callbacks의 차이점을 더 자세히 비교합니다.

<table>
  <thead>
    <tr>
      <th></th>
      <th><strong>Plugins</strong></th>
      <th><strong>Agent Callbacks</strong></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>범위</strong></td>
      <td><strong>전역적</strong>: <code>Runner</code>의 모든 agent/tool/LLM에 적용됩니다.</td>
      <td><strong>로컬적</strong>: 구성된 특정 agent 인스턴스에만 적용됩니다.</td>
    </tr>
    <tr>
      <td><strong>주요 사용 사례</strong></td>
      <td><strong>횡단 기능</strong>: 로깅, 정책, 모니터링, 전역 캐싱.</td>
      <td><strong>특정 Agent 로직</strong>: 단일 agent의 동작이나 상태 수정.</td>
    </tr>
    <tr>
      <td><strong>구성</strong></td>
      <td><code>Runner</code>에서 한 번 구성합니다.</td>
      <td>각 <code>BaseAgent</code> 인스턴스에 개별적으로 구성합니다.</td>
    </tr>
    <tr>
      <td><strong>실행 순서</strong></td>
      <td>Plugin callback이 Agent Callback보다 <strong>먼저</strong> 실행됩니다.</td>
      <td>Agent callback이 Plugin callback <strong>후에</strong> 실행됩니다.</td>
    </tr>
  </tbody>
</table>

## Plugin callback hooks

Plugin 클래스에서 정의할 callback 함수로 Plugin이 언제 호출되는지 정의합니다. 사용자 메시지가 수신될 때, `Runner`, `Agent`, `Model`, 또는 `Tool`이 호출되기 전후에, `Events`에 대해, 그리고 `Model` 또는 `Tool` 오류가 발생할 때 callback을 사용할 수 있습니다. 이러한 callback은 Agent, Model, Tool 클래스 내에서 정의된 모든 callback을 포함하고 우선순위를 가집니다.

다음 다이어그램은 agent workflow 동안 Plugin 기능을 연결하고 실행할 수 있는 callback 지점을 보여줍니다:

![ADK Plugin callback hooks](../assets/workflow-plugin-hooks.svg)
**그림 1.** Plugin callback hook 위치가 있는 ADK agent workflow 다이어그램.

다음 섹션에서는 Plugin에서 사용 가능한 callback hooks에 대해 더 자세히 설명합니다.

-   [User Message callbacks](#user-message-callbacks)
-   [Runner start callbacks](#runner-start-callbacks)
-   [Agent execution callbacks](#agent-execution-callbacks)
-   [Model callbacks](#model-callbacks)
-   [Tool callbacks](#tool-callbacks)
-   [Runner end callbacks](#runner-end-callbacks)

### User Message callbacks

*User Message callback* (`on_user_message_callback`)은 사용자가 메시지를 보낼 때 발생합니다. `on_user_message_callback`은 실행되는 첫 번째 hook으로, 초기 입력을 검사하거나 수정할 기회를 제공합니다.

-   **실행 시점**: 이 callback은 다른 처리 전에 `runner.run()` 직후에 발생합니다.
-   **목적**: 사용자의 원시 입력을 검사하거나 수정할 첫 번째 기회입니다.
-   **흐름 제어**: 사용자의 원래 메시지를 **대체**하기 위해 `types.Content` 객체를 반환합니다.

The following code example shows the basic syntax of this callback:

```py
async def on_user_message_callback(
    self,
    *,
    invocation_context: InvocationContext,
    user_message: types.Content,
) -> Optional[types.Content]:
```

### Runner start callbacks

*Runner start* callback (`before_run_callback`)은 `Runner` 객체가 잠재적으로 수정된 사용자 메시지를 받아서 실행을 준비할 때 발생합니다. `before_run_callback`이 여기서 실행되어 agent 로직이 시작되기 전에 전역 설정을 허용합니다.

-   **실행 시점**: 다른 처리 전에 `runner.run()`이 호출된 직후입니다.
-   **목적**: 사용자의 원시 입력을 검사하거나 수정할 첫 번째 기회입니다.
-   **흐름 제어**: 사용자의 원래 메시지를 **대체**하기 위해 `types.Content` 객체를 반환합니다.

The following code example shows the basic syntax of this callback:

```py
async def before_run_callback(
    self, *, invocation_context: InvocationContext
) -> Optional[types.Content]:
```

### Agent execution callbacks

*Agent execution* callback (`before_agent`, `after_agent`)은 `Runner` 객체가 agent를 호출할 때 발생합니다. `before_agent_callback`은 agent의 주요 작업이 시작되기 직전에 실행됩니다. 주요 작업은 요청을 처리하는 agent의 전체 프로세스를 포함하며, 여기에는 모델이나 tool 호출이 포함될 수 있습니다. agent가 모든 단계를 완료하고 결과를 준비한 후, `after_agent_callback`이 실행됩니다.

**주의:** 이러한 callback을 구현하는 Plugin은 Agent 수준의 callback이 실행되기 *전에* 실행됩니다. 또한 Plugin 수준의 agent callback이 `None` 또는 null 응답이 아닌 값을 반환하면, Agent 수준의 callback은 *실행되지 않습니다* (건너뛰어집니다).

Agent 객체의 일부로 정의된 Agent callback에 대한 자세한 정보는 [Types of Callbacks](../callbacks/types-of-callbacks/#agent-lifecycle-callbacks)를 참조하세요.

### Model callbacks

Model callbacks **(`before_model`, `after_model`, `on_model_error`)** happen
before and after a Model object executes. The Plugins feature also supports a
callback in the event of an error, as detailed below:

-   If an agent needs to call an AI model, `before_model_callback` runs first.
-   If the model call is successful, `after_model_callback` runs next.
-   If the model call fails with an exception, the `on_model_error_callback`
    is triggered instead, allowing for graceful recovery.

**Caution:** Plugins that implement the **`before_model`** and  `**after_model`
**callback methods are executed *before* the Model-level callbacks are executed.
Furthermore, if a Plugin-level model callback returns anything other than a
`None` or null response, the Model-level callback is *not executed* (skipped).

#### Model on error callback details

The on error callback for Model objects is only supported by the Plugins
feature works as follows:

-   **When It Runs:** When an exception is raised during the model call.
-   **Common Use Cases:** Graceful error handling, logging the specific
    error, or returning a fallback response, such as "The AI service is
    currently unavailable."
-   **Flow Control:**
    -   Returns an `LlmResponse` object to **suppress the exception**
        and provide a fallback result.
    -   Returns `None` to allow the original exception to be raised.

**Note**: If the execution of the Model object returns a `LlmResponse`, the
system resumes the execution flow, and `after_model_callback` will be triggered
normally.****

The following code example shows the basic syntax of this callback:

```py
async def on_model_error_callback(
    self,
    *,
    callback_context: CallbackContext,
    llm_request: LlmRequest,
    error: Exception,
) -> Optional[LlmResponse]:
```

### Tool callbacks

Tool callback **(`before_tool`, `after_tool`, `on_tool_error`)**은 Plugin에 대해 tool이 실행되기 전후에 또는 오류가 발생할 때 발생합니다. Plugin 기능은 아래에 자세히 설명된 대로 오류가 발생한 경우의 callback도 지원합니다:

-   agent가 Tool을 실행할 때, `before_tool_callback`이 먼저 실행됩니다.
-   tool이 성공적으로 실행되면, `after_tool_callback`이 다음에 실행됩니다.
-   tool이 예외를 발생시키면, 대신 `on_tool_error_callback`이 트리거되어 실패를 처리할 기회를 제공합니다. `on_tool_error_callback`이 dict를 반환하면, `after_tool_callback`이 정상적으로 트리거됩니다.

**주의:** 이러한 callback을 구현하는 Plugin은 Tool 수준의 callback이 실행되기 *전에* 실행됩니다. 또한 Plugin 수준의 tool callback이 `None` 또는 null 응답이 아닌 값을 반환하면, Tool 수준의 callback은 *실행되지 않습니다* (건너뛰어집니다).

#### Tool on error callback details

The on error callback for Tool objects is only supported by the Plugins feature
works as follows:

-   **When It Runs:** When an exception is raised during the execution of a
    tool's `run` method.
-   **Purpose:** Catching specific tool exceptions (like `APIError`),
    logging the failure, and providing a user-friendly error message back to
    the LLM.
-   **Flow Control:** Return a `dict` to **suppress the exception**, provide
    a fallback result. Return `None` to allow the original exception to be raised.

**Note**: By returning a `dict`, this resumes the execution flow, and
`after_tool_callback` will be triggered normally.

The following code example shows the basic syntax of this callback:

```py
async def on_tool_error_callback(
    self,
    *,
    tool: BaseTool,
    tool_args: dict[str, Any],
    tool_context: ToolContext,
    error: Exception,
) -> Optional[dict]:
```

### Event callbacks

*Event callback* (`on_event_callback`)은 agent가 텍스트 응답이나 tool 호출 결과와 같은 출력을 생성할 때 `Event` 객체로 생성할 때 발생합니다. `on_event_callback`은 각 이벤트에 대해 실행되어 클라이언트로 스트리밍되기 전에 수정할 수 있게 합니다.

-   **실행 시점**: agent가 `Event`를 생성한 후 사용자에게 전송되기 전입니다. agent의 실행은 여러 이벤트를 생성할 수 있습니다.
-   **목적**: 이벤트를 수정하거나 풍부하게 만드는 데 유용합니다 (예: 메타데이터 추가) 또는 특정 이벤트를 기반으로 부작용을 트리거하는 데 유용합니다.
-   **흐름 제어**: 원래 이벤트를 **대체**하기 위해 `Event` 객체를 반환합니다.

The following code example shows the basic syntax of this callback:

```py
async def on_event_callback(
    self, *, invocation_context: InvocationContext, event: Event
) -> Optional[Event]:
```

### Runner end callbacks

*Runner end* callback **(`after_run_callback`)**은 agent가 전체 프로세스를 완료하고 모든 이벤트가 처리된 후 `Runner`가 실행을 완료할 때 발생합니다. `after_run_callback`은 정리 및 최종 보고에 완벽한 마지막 hook입니다.

-   **실행 시점**: `Runner`가 요청의 실행을 완전히 완료한 후입니다.
-   **목적**: 연결 종료 또는 로그 및 메트릭 데이터 최종화와 같은 전역 정리 작업에 이상적입니다.
-   **흐름 제어**: 이 callback은 정리를 위한 것이며 최종 결과를 변경할 수 없습니다.

The following code example shows the basic syntax of this callback:

```py
async def after_run_callback(
    self, *, invocation_context: InvocationContext
) -> Optional[None]:
```
