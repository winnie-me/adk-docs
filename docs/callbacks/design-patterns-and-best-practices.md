# Callbacks를 위한 Design Patterns 및 Best Practices

## 요약

이 문서는 ADK에서 Callbacks를 효과적으로 활용하기 위한 일반적인 디자인 패턴과 구현 모범 사례를 제시합니다.

주요 내용:
- **8가지 핵심 Design Patterns**: 가드레일, 상태 관리, 로깅, 캐싱, 요청/응답 수정, 조건부 단계 건너뛰기, 도구별 액션, Artifact 처리
- **구체적인 구현 방법**: 각 패턴별 상세한 구현 단계와 예제
- **Best Practices**: 성능, 오류 처리, 상태 관리, 신뢰성, 테스팅에 대한 가이드라인
- **실용적 예제**: 실제 사용 사례와 코드 예제를 통한 패턴 설명

이 가이드는 Callbacks를 사용하여 더 견고하고 관찰 가능하며 사용자 정의된 agent 동작을 만드는 데 도움이 됩니다.

---

Callbacks는 agent lifecycle에 강력한 훅을 제공합니다. 다음은 ADK에서 효과적으로 활용하는 일반적인 디자인 패턴과 구현을 위한 모범 사례입니다.

## Design Patterns

이러한 패턴들은 callbacks를 사용하여 agent 동작을 향상시키거나 제어하는 일반적인 방법을 보여줍니다:

### 1. Guardrails & Policy Enforcement { #guardrails-policy-enforcement }

**패턴 개요:**
LLM이나 도구에 도달하기 전에 요청을 가로채서 규칙을 강제합니다.

**구현:**
- `before_model_callback`을 사용하여 `LlmRequest` 프롬프트를 검사합니다
- `before_tool_callback`을 사용하여 도구 인수를 검사합니다
- 정책 위반이 감지되면 (예: 금지된 주제, 욕설):
  - 작업을 차단하기 위해 미리 정의된 응답(`LlmResponse` 또는 `dict`/`Map`)을 반환합니다
  - 선택적으로 위반을 로깅하기 위해 `context.state`를 업데이트합니다

**예제 사용 사례:**
`before_model_callback`이 `llm_request.contents`에서 민감한 키워드를 확인하고 발견되면 표준 "이 요청을 처리할 수 없습니다" `LlmResponse`를 반환하여 LLM 호출을 방지합니다.

### 2. Dynamic State Management { #dynamic-state-management }

**패턴 개요:**
Callbacks 내에서 세션 상태를 읽고 쓰기하여 agent 동작을 컨텍스트 인식으로 만들고 단계 간에 데이터를 전달합니다.

**구현:**
- `callback_context.state` 또는 `tool_context.state`에 액세스합니다
- 수정사항(`state['key'] = value`)은 후속 `Event.actions.state_delta`에서 자동으로 추적됩니다
- 변경사항은 `SessionService`에 의해 지속됩니다

**예제 사용 사례:**
`after_tool_callback`이 도구 결과에서 `transaction_id`를 `tool_context.state['last_transaction_id']`에 저장합니다. 나중에 `before_agent_callback`이 `state['user_tier']`를 읽어서 agent의 인사말을 사용자 정의할 수 있습니다.

### 3. Logging and Monitoring { #logging-and-monitoring }

**패턴 개요:**
관찰 가능성과 디버깅을 위해 특정 lifecycle 지점에서 상세한 로깅을 추가합니다.

**구현:**
- Callbacks를 구현합니다 (예: `before_agent_callback`, `after_tool_callback`, `after_model_callback`)
- 다음을 포함하는 구조화된 로그를 출력하거나 전송합니다:
  - Agent 이름
  - 도구 이름
  - Invocation ID
  - 컨텍스트나 인수에서 관련 데이터

**예제 사용 사례:**
`INFO: [Invocation: e-123] Before Tool: search_api - Args: {'query': 'ADK'}`와 같은 메시지를 로깅합니다.

### 4. Caching { #caching }

**패턴 개요:**
결과를 캐싱하여 중복된 LLM 호출이나 도구 실행을 피합니다.

**구현 단계:**
1. **작업 전:** `before_model_callback` 또는 `before_tool_callback`에서:
   - 요청/인수를 기반으로 캐시 키를 생성합니다
   - 이 키에 대해 `context.state` (또는 외부 캐시)를 확인합니다
   - 발견되면 캐시된 `LlmResponse` 또는 결과를 직접 반환합니다

2. **작업 후:** 캐시 미스가 발생한 경우:
   - 해당하는 `after_` callback을 사용하여 키를 사용하여 새 결과를 캐시에 저장합니다

**예제 사용 사례:**
`get_stock_price(symbol)`에 대한 `before_tool_callback`이 `state[f"cache:stock:{symbol}"]`를 확인합니다. 존재하면 캐시된 가격을 반환하고, 그렇지 않으면 API 호출을 허용하고 `after_tool_callback`이 결과를 상태 키에 저장합니다.

### 5. Request/Response Modification { #request-response-modification }

**패턴 개요:**
LLM/도구로 전송되기 바로 전이나 받은 후에 데이터를 변경합니다.

**구현 옵션:**
- **`before_model_callback`:** `llm_request`를 수정합니다 (예: `state`를 기반으로 시스템 지시사항 추가)
- **`after_model_callback`:** 반환된 `LlmResponse`를 수정합니다 (예: 텍스트 포맷팅, 콘텐츠 필터링)
- **`before_tool_callback`:** 도구 `args` 딕셔너리 (또는 Java에서 Map)를 수정합니다
- **`after_tool_callback`:** `tool_response` 딕셔너리 (또는 Java에서 Map)를 수정합니다

**예제 사용 사례:**
`context.state['lang'] == 'es'`이면 `before_model_callback`이 `llm_request.config.system_instruction`에 "User language preference: Spanish"를 추가합니다.

### 6. Conditional Skipping of Steps { #conditional-skipping-of-steps }

**패턴 개요:**
특정 조건에 따라 표준 작업(agent 실행, LLM 호출, 도구 실행)을 방지합니다.

**구현:**
- `before_` callback에서 값을 반환하여 정상 실행을 건너뜁니다:
  - `before_agent_callback`에서 `Content`
  - `before_model_callback`에서 `LlmResponse`
  - `before_tool_callback`에서 `dict`
- 프레임워크가 이 반환된 값을 해당 단계의 결과로 해석합니다

**예제 사용 사례:**
`before_tool_callback`이 `tool_context.state['api_quota_exceeded']`를 확인합니다. `True`이면 `{'error': 'API quota exceeded'}`를 반환하여 실제 도구 함수 실행을 방지합니다.

### 7. Tool-Specific Actions (Authentication & Summarization Control) { #tool-specific-actions-authentication-summarization-control }

**패턴 개요:**
주로 인증과 도구 결과의 LLM 요약 제어를 포함하여 도구 lifecycle에 특화된 액션을 처리합니다.

**구현:**
도구 callbacks (`before_tool_callback`, `after_tool_callback`) 내에서 `ToolContext`를 사용합니다:

- **인증:** 자격 증명이 필요하지만 찾을 수 없는 경우 (예: `tool_context.get_auth_response` 또는 상태 검사를 통해) `before_tool_callback`에서 `tool_context.request_credential(auth_config)`를 호출합니다. 이것은 인증 흐름을 시작합니다.
- **요약:** 도구의 원시 딕셔너리 출력이 LLM으로 다시 전달되거나 잠재적으로 직접 표시되어야 하는 경우 `tool_context.actions.skip_summarization = True`를 설정하여 기본 LLM 요약 단계를 우회합니다.

**예제 사용 사례:**
보안 API에 대한 `before_tool_callback`이 상태에서 인증 토큰을 확인하고, 없으면 `request_credential`을 호출합니다. 구조화된 JSON을 반환하는 도구에 대한 `after_tool_callback`은 `skip_summarization = True`를 설정할 수 있습니다.

### 8. Artifact Handling { #artifact-handling }

**패턴 개요:**
Agent lifecycle 동안 세션 관련 파일이나 큰 데이터 블롭을 저장하거나 로드합니다.

**구현:**
- **저장:** 데이터를 저장하기 위해 `callback_context.save_artifact` / `await tool_context.save_artifact`를 사용합니다:
  - 생성된 보고서
  - 로그
  - 중간 데이터
- **로딩:** 이전에 저장된 artifacts를 검색하기 위해 `load_artifact`를 사용합니다
- **추적:** 변경사항은 `Event.actions.artifact_delta`를 통해 추적됩니다

**예제 사용 사례:**
"generate_report" 도구에 대한 `after_tool_callback`이 `await tool_context.save_artifact("report.pdf", report_part)`를 사용하여 출력 파일을 저장합니다. `before_agent_callback`은 `callback_context.load_artifact("agent_config.json")`를 사용하여 구성 artifact를 로드할 수 있습니다.

## Callbacks를 위한 Best Practices

### Design Principles

**집중 유지:**
각 callback을 단일하고 잘 정의된 목적(예: 로깅만, 검증만)을 위해 설계합니다. 모놀리식 callbacks를 피합니다.

**성능 고려:**
Callbacks는 agent의 처리 루프 내에서 동기적으로 실행됩니다. 장기 실행되거나 블로킹 작업(네트워크 호출, 무거운 계산)을 피합니다. 필요하면 오프로드하되 이것이 복잡성을 추가한다는 것을 인식합니다.

### Error Handling

**오류를 우아하게 처리:**
- Callback 함수 내에서 `try...except/catch` 블록을 사용합니다
- 오류를 적절히 로깅합니다
- Agent 호출이 중단되어야 하는지 또는 복구를 시도해야 하는지 결정합니다
- Callback 오류가 전체 프로세스를 크래시하지 않도록 합니다

### State Management

**상태를 신중하게 관리:**
- `context.state`에서 읽고 쓰는 것에 대해 의도적으로 접근합니다
- 변경사항은 *현재* 호출 내에서 즉시 보이며 이벤트 처리 끝에 지속됩니다
- 의도하지 않은 부작용을 피하기 위해 광범위한 구조를 수정하는 대신 특정 상태 키를 사용합니다
- 특히 지속적인 `SessionService` 구현과 함께 명확성을 위해 상태 접두사(`State.APP_PREFIX`, `State.USER_PREFIX`, `State.TEMP_PREFIX`) 사용을 고려합니다

### Reliability

**멱등성 고려:**
Callback이 외부 부작용이 있는 액션(예: 외부 카운터 증가)을 수행하는 경우, 프레임워크나 애플리케이션에서 잠재적인 재시도를 처리하기 위해 가능하면 멱등성(동일한 입력으로 여러 번 실행해도 안전)을 갖도록 설계합니다.

### Testing & Documentation

**철저히 테스트:**
- Mock 컨텍스트 객체를 사용하여 callback 함수를 단위 테스트합니다
- Callbacks가 전체 agent 흐름 내에서 올바르게 작동하는지 확인하기 위해 통합 테스트를 수행합니다

**명확성 보장:**
- Callback 함수에 대해 설명적인 이름을 사용합니다
- 목적, 실행 시점, 부작용(특히 상태 수정)을 설명하는 명확한 docstring을 추가합니다

**올바른 컨텍스트 타입 사용:**
적절한 메서드와 속성에 액세스할 수 있도록 제공된 특정 컨텍스트 타입(`CallbackContext`는 agent/model용, `ToolContext`는 도구용)을 항상 사용합니다.

이러한 패턴과 모범 사례를 적용함으로써, ADK에서 더 견고하고 관찰 가능하며 사용자 정의된 agent 동작을 만들기 위해 callbacks를 효과적으로 사용할 수 있습니다.