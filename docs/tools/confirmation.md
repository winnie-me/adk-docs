# ADK Tool에 대한 작업 확인 받기

## 요약

이 문서는 ADK의 Tool Confirmation 기능에 대한 포괄적인 가이드입니다. 주요 내용은 다음과 같습니다:

- **Tool Confirmation의 목적**: 의사결정, 검증, 보안 또는 일반적인 감독을 위해 인간이나 감독 시스템의 확인이 필요한 agent workflow 지원
- **Boolean Confirmation**: 간단한 예/아니오 확인을 위한 `require_confirmation` 매개변수 사용
- **Advanced Confirmation**: 구조화된 데이터 응답이 필요한 경우 `tool_context.request_confirmation()` 메서드 사용
- **Remote Confirmation**: REST API를 통한 원격 확인 처리 방법
- **실제 구현 예시**: 휴가 요청 처리, 환급 승인 등 실제 사용 사례
- **제한사항**: DatabaseSessionService와 VertexAiSessionService 미지원

이 기능은 실험적 기능이며 피드백을 환영합니다. 개발자가 인간의 개입이 필요한 agent workflow를 구축하는 데 필요한 모든 정보를 제공합니다.

---

일부 agent workflow는 의사결정, 검증, 보안 또는 일반적인 감독을 위해 확인이 필요합니다. 이러한 경우에는 workflow를 진행하기 전에 인간이나 감독 시스템으로부터 응답을 받고 싶을 것입니다. Agent Development Kit (ADK)의 *Tool Confirmation* 기능을 통해 ADK Tool이 실행을 일시 중지하고 진행하기 전에 확인을 받거나 구조화된 데이터를 수집하기 위해 사용자나 다른 시스템과 상호작용할 수 있습니다. 다음과 같은 방법으로 ADK Tool과 함께 Tool Confirmation을 사용할 수 있습니다:

-   **[Boolean Confirmation](#boolean-confirmation):** `require_confirmation` 매개변수로 FunctionTool을 구성할 수 있습니다. 이 옵션은 Tool을 예 또는 아니오 확인 응답을 위해 일시 중지합니다.
-   **[Advanced Confirmation](#advanced-confirmation):** 구조화된 데이터 응답이 필요한 시나리오의 경우, 확인을 설명하는 텍스트 프롬프트와 예상 응답으로 `FunctionTool`을 구성할 수 있습니다.

!!! example "실험적"
    Tool Confirmation 기능은 실험적이며 일부 [알려진 제한사항](#known-limitations)이 있습니다.
    [피드백](https://github.com/google/adk-python/issues/new?template=feature_request.md&labels=tool%20confirmation)을 환영합니다!

사용자에게 요청이 어떻게 전달되는지 구성할 수 있으며, 시스템은 ADK 서버의 REST API를 통해 전송된 [원격 응답](#remote-response)도 사용할 수 있습니다. ADK 웹 사용자 인터페이스와 함께 확인 기능을 사용할 때, agent workflow는 사용자에게 입력을 요청하는 대화 상자를 표시합니다. 그림 1에서 보여주는 것처럼:

![Tool 확인을 위한 기본 사용자 인터페이스 스크린샷](/adk-docs/assets/confirmation-ui.png)

**그림 1.** 고급 Tool 응답 구현을 사용한 예시 확인 응답 요청 대화 상자.

다음 섹션에서는 확인 시나리오에 이 기능을 사용하는 방법을 설명합니다. 완전한 코드 샘플은
[human_tool_confirmation](https://github.com/google/adk-python/blob/fc90ce968f114f84b14829f8117797a4c256d710/contributing/samples/human_tool_confirmation/agent.py)
예시를 참조하세요. Agent workflow에 인간의 입력을 통합하는 추가 방법이 있습니다. 자세한 내용은
[Human-in-the-loop](/adk-docs/agents/multi-agents/#human-in-the-loop-pattern)
agent 패턴을 참조하세요.

## Boolean confirmation {#boolean-confirmation}

Tool이 사용자로부터 간단한 `예` 또는 `아니오`만 필요할 때, 래퍼로 `FunctionTool` 클래스를 사용하여 확인 단계를 추가할 수 있습니다. 예를 들어, `reimburse`라는 Tool이 있다면, `FunctionTool` 클래스로 래핑하고 `require_confirmation` 매개변수를 `True`로 설정하여 확인 단계를 활성화할 수 있습니다. 다음 예시에서 보여주는 것처럼:

```
# From agent.py
root_agent = Agent(
   ...
   tools=[
        # Tool 호출에 사용자 확인이 필요하도록 require_confirmation을 True로 설정
        FunctionTool(reimburse, require_confirmation=True),
    ],
...
```

이 구현 방법은 최소한의 코드가 필요하지만, 사용자나 확인 시스템의 간단한 승인으로 제한됩니다. 이 접근법의 완전한 예시는
[human_tool_confirmation](https://github.com/google/adk-python/blob/fc90ce968f114f84b14829f8117797a4c256d710/contributing/samples/human_tool_confirmation/agent.py)
코드 샘플을 참조하세요.

### 확인 요구 function

`require_confirmation` 응답의 동작을 boolean 응답을 반환하는 function으로 대체하여 수정할 수 있습니다. 다음 예시는 확인이 필요한지 결정하는 function을 보여줍니다:

```
async def confirmation_threshold(
    amount: int, tool_context: ToolContext
) -> bool:
  """금액이 1000보다 크면 true를 반환합니다."""
  return amount > 1000
```

이 function은 `require_confirmation` 매개변수의 매개변수 값으로 설정할 수 있습니다:

```
root_agent = Agent(
   ...
   tools=[
        # 사용자 확인이 필요하도록 require_confirmation을 True로 설정
        FunctionTool(reimburse, require_confirmation=confirmation_threshold),
    ],
...
```

이 구현의 완전한 예시는
[human_tool_confirmation](https://github.com/google/adk-python/blob/fc90ce968f114f84b14829f8117797a4c256d710/contributing/samples/human_tool_confirmation/agent.py)
코드 샘플을 참조하세요.

## Advanced confirmation {#advanced-confirmation}

Tool 확인에 사용자에 대한 더 많은 세부사항이나 더 복잡한 응답이 필요한 경우, tool_confirmation 구현을 사용하세요. 이 접근법은 `ToolContext` 객체를 확장하여 사용자에 대한 요청의 텍스트 설명을 추가하고 더 복잡한 응답 데이터를 허용합니다. 이 방법으로 Tool 확인을 구현할 때, Tool의 실행을 일시 중지하고, 특정 정보를 요청한 다음, 제공된 데이터로 Tool을 재개할 수 있습니다.

이 확인 flow에는 시스템이 입력 요청 인간 응답을 조립하고 전송하는 요청 단계와 시스템이 반환된 데이터를 받고 처리하는 응답 단계가 있습니다.

### 확인 정의

고급 확인이 있는 Tool을 만들 때, ToolContext 객체를 포함하는 function을 만드세요. 그런 다음 `hint`와 `payload` 매개변수가 있는 `tool_context.request_confirmation()` 메서드로 tool_confirmation 객체를 사용하여 확인을 정의하세요. 이러한 속성은 다음과 같이 사용됩니다:

-   `hint`: 사용자로부터 필요한 것을 설명하는 설명 메시지입니다.
-   `payload`: 반환에서 기대하는 데이터의 구조입니다. 이 데이터 타입은 Any이며 dictionary나 pydantic model과 같은 JSON 형식 문자열로 직렬화 가능해야 합니다.

다음 코드는 직원의 휴가 요청을 처리하는 Tool에 대한 예시 구현을 보여줍니다:

```
def request_time_off(days: int, tool_context: ToolContext):
  """직원의 휴가 요청."""
  ...
  tool_confirmation = tool_context.tool_confirmation
  if not tool_confirmation:
    tool_context.request_confirmation(
        hint=(
            'Tool 호출 request_time_off()를 승인하거나 거부하세요. '
            '예상되는 ToolConfirmation payload가 있는 FunctionResponse로 응답하세요.'
        ),
        payload={
            'approved_days': 0,
        },
    )
    # Tool이 확인 응답을 기다리고 있음을 나타내는 중간 상태 반환:
    return {'status': 'Manager approval is required.'}

  approved_days = tool_confirmation.payload['approved_days']
  approved_days = min(approved_days, days)
  if approved_days == 0:
    return {'status': 'The time off request is rejected.', 'approved_days': 0}
  return {
      'status': 'ok',
      'approved_days': approved_days,
  }
```

이 접근법의 완전한 예시는
[human_tool_confirmation](https://github.com/google/adk-python/blob/fc90ce968f114f84b14829f8117797a4c256d710/contributing/samples/human_tool_confirmation/agent.py)
코드 샘플을 참조하세요. 확인을 받는 동안 agent workflow Tool 실행이 일시 중지된다는 것을 기억하세요. 확인을 받은 후, `tool_confirmation.payload` 객체에서 확인 응답에 접근할 수 있고 그 다음 workflow 실행을 진행할 수 있습니다.

## REST API를 통한 원격 확인 {#remote-response}

Agent workflow의 인간 확인을 위한 활성 사용자 인터페이스가 없는 경우, 명령줄 인터페이스를 통해 또는 이메일이나 채팅 애플리케이션과 같은 다른 채널을 통해 라우팅하여 확인을 처리할 수 있습니다. Tool 호출을 확인하려면, 사용자나 호출 애플리케이션이 Tool 확인 데이터가 있는 `FunctionResponse` event를 보내야 합니다.

요청을 ADK API 서버의 `/run` 또는 `/run_sse` 엔드포인트로 보내거나, 직접 ADK runner로 보낼 수 있습니다. 다음 예시는 확인을 `/run_sse` 엔드포인트로 보내기 위해 `curl` 명령을 사용합니다:

```
 curl -X POST http://localhost:8000/run_sse \
 -H "Content-Type: application/json" \
 -d '{
    "app_name": "human_tool_confirmation",
    "user_id": "user",
    "session_id": "7828f575-2402-489f-8079-74ea95b6a300",
    "new_message": {
        "parts": [
            {
                "function_response": {
                    "id": "adk-13b84a8c-c95c-4d66-b006-d72b30447e35",
                    "name": "adk_request_confirmation",
                    "response": {
                        "confirmed": true
                    }
                }
            }
        ],
        "role": "user"
    }
}'
```

확인에 대한 REST 기반 응답은 다음 요구사항을 충족해야 합니다:

-   `function_response`의 `id`는 `RequestConfirmation` `FunctionCall` event의 `function_call_id`와 일치해야 합니다.
-   `name`은 `adk_request_confirmation`이어야 합니다.
-   `response` 객체는 확인 상태와 Tool에서 요구하는 추가 payload 데이터를 포함합니다.

## 알려진 제한사항 {#known-limitations}

Tool 확인 기능에는 다음 제한사항이 있습니다:

-   [DatabaseSessionService](/adk-docs/api-reference/python/google-adk.html#google.adk.sessions.DatabaseSessionService)
    이 기능에서 지원되지 않습니다.
-   [VertexAiSessionService](/adk-docs/api-reference/python/google-adk.html#google.adk.sessions.VertexAiSessionService)
    이 기능에서 지원되지 않습니다.

## 다음 단계

Agent workflow를 위한 ADK Tool 구축에 대한 자세한 정보는 [Function tools](/adk-docs/tools/function-tools/)를 참조하세요.