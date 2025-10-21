# Agent Development Kit (ADK)의 Logging

## 요약

ADK의 **Logging**은 Python의 표준 `logging` 모듈을 사용하여 유연하고 강력한 로깅 기능을 제공합니다. agent 동작을 모니터링하고 문제를 효과적으로 디버깅하기 위해 이러한 로그를 구성하고 해석하는 방법을 이해하는 것이 중요합니다.

**주요 특징:**
- **표준 라이브러리:** Python의 표준 `logging` 라이브러리 사용
- **계층적 Logger:** 모듈 경로 기반의 계층적 logger 이름 (예: `google_adk.google.adk.agents.llm_agent`)
- **사용자 구성:** 프레임워크가 직접 로깅을 구성하지 않음, 개발자가 애플리케이션 진입점에서 설정

**Log Level:**
- `DEBUG`: 디버깅에 필수, 가장 상세한 진단 정보 (전체 LLM 프롬프트, API 응답, 내부 상태 전환)
- `INFO`: agent 생명주기에 대한 일반 정보 (초기화, 세션 생성/삭제, 도구 실행)
- `WARNING`: 잠재적 문제나 deprecated 기능 사용
- `ERROR`: 작업 완료를 방해하는 심각한 오류

**구성 방법:**
- 프로그래밍 방식: `logging.basicConfig()` 사용
- CLI 방식: `adk web --log_level DEBUG` 명령어 사용
- 프로덕션에서는 `INFO` 또는 `WARNING` 권장, `DEBUG`는 문제 해결 시에만 사용

**실용적 활용:**
- LLM 프롬프트 검증 및 디버깅
- 도구 호출 및 응답 분석
- 성능 모니터링 및 문제 진단

---

The Agent Development Kit (ADK) uses Python's standard `logging` module to provide flexible and powerful logging capabilities. Understanding how to configure and interpret these logs is crucial for monitoring agent behavior and debugging issues effectively.

## Logging 철학

ADK의 로깅 접근 방식은 기본적으로 과도하게 장황하지 않으면서도 상세한 진단 정보를 제공하는 것입니다. 개발 환경이든 프로덕션 환경이든 상관없이 특정 요구사항에 맞게 로그 출력을 조정할 수 있도록 애플리케이션 개발자가 구성할 수 있도록 설계되었습니다.

- **표준 라이브러리:** 표준 `logging` 라이브러리를 사용하므로, 이와 함께 작동하는 모든 구성이나 핸들러가 ADK와 함께 작동합니다.
- **계층적 Logger:** Logger는 모듈 경로를 기반으로 계층적으로 명명됩니다 (예: `google_adk.google.adk.agents.llm_agent`). 이를 통해 프레임워크의 어떤 부분이 로그를 생성하는지 세밀하게 제어할 수 있습니다.
- **사용자 구성:** 프레임워크는 자체적으로 로깅을 구성하지 않습니다. 프레임워크를 사용하는 개발자가 애플리케이션의 진입점에서 원하는 로깅 구성을 설정할 책임이 있습니다.

## Logging 구성 방법

agent를 초기화하고 실행하기 전에 메인 애플리케이션 스크립트(예: `main.py`)에서 로깅을 구성할 수 있습니다. 가장 간단한 방법은 `logging.basicConfig`를 사용하는 것입니다.

### 예시 구성

`DEBUG` 레벨 메시지를 포함한 상세한 로깅을 활성화하려면 스크립트 상단에 다음을 추가하세요:

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(name)s - %(message)s'
)

# ADK agent 코드가 이어집니다...
# from google.adk.agents import LlmAgent
# ...
```

### ADK CLI로 Logging 구성

ADK의 내장 웹 또는 API 서버를 사용하여 agent를 실행할 때, 명령줄에서 직접 로그 상세도를 쉽게 제어할 수 있습니다. `adk web`, `adk api_server`, `adk deploy cloud_run` 명령어는 모두 `--log_level` 옵션을 받습니다.

이는 agent의 소스 코드를 수정하지 않고도 로깅 레벨을 설정하는 편리한 방법을 제공합니다.

> **참고:** 명령줄 설정은 항상 프로그래밍 방식 구성(예: `logging.basicConfig`)보다 ADK의 logger에 대해 우선순위를 가집니다. 프로덕션에서는 `INFO` 또는 `WARNING`을 사용하고, 문제 해결 시에만 `DEBUG`를 활성화하는 것이 권장됩니다.

**`adk web` 사용 예시:**

`DEBUG` 레벨 로깅으로 웹 서버를 시작하려면 다음을 실행하세요:

```bash
adk web --log_level DEBUG path/to/your/agents_dir
```

`--log_level` 옵션에 사용할 수 있는 로그 레벨은 다음과 같습니다:

- `DEBUG`
- `INFO` (기본값)
- `WARNING`
- `ERROR`
- `CRITICAL`

> `-v` 또는 `--verbose`를 `--log_level DEBUG`의 단축키로 사용할 수도 있습니다.
>
> ```bash
> adk web -v path/to/your/agents_dir
> ```

### Log Level

ADK는 메시지를 분류하기 위해 표준 로그 레벨을 사용합니다. 구성된 레벨은 어떤 정보가 로그되는지를 결정합니다.

| 레벨 | 설명 | 로그되는 정보 유형 |
| :--- | :--- | :--- |
| **`DEBUG`** | **디버깅에 필수적.** 세밀한 진단 정보를 위한 가장 상세한 레벨. | <ul><li>**전체 LLM 프롬프트:** 시스템 지시사항, 히스토리, 도구를 포함하여 언어 모델에 전송된 완전한 요청.</li><li>서비스의 상세한 API 응답.</li><li>내부 상태 전환 및 변수 값.</li></ul> |
| **`INFO`** | agent의 생명주기에 대한 일반 정보. | <ul><li>Agent 초기화 및 시작.</li><li>세션 생성 및 삭제 이벤트.</li><li>도구 실행, 이름과 인수 포함.</li></ul> |
| **`WARNING`** | 잠재적 문제나 deprecated 기능 사용을 나타냅니다. agent는 계속 작동하지만 주의가 필요할 수 있습니다. | <ul><li>Deprecated 메서드나 매개변수 사용.</li><li>시스템이 복구한 비중요 오류.</li></ul> |
| **`ERROR`** | 작업 완료를 방해한 심각한 오류. | <ul><li>외부 서비스(예: LLM, Session Service)에 대한 실패한 API 호출.</li><li>Agent 실행 중 처리되지 않은 예외.</li><li>구성 오류.</li></ul> |

> **참고:** 프로덕션 환경에서는 `INFO` 또는 `WARNING` 사용을 권장합니다. `DEBUG` 로그는 매우 상세할 수 있고 민감한 정보를 포함할 수 있으므로, 문제를 적극적으로 해결할 때만 `DEBUG`를 활성화하세요.

## 로그 읽기 및 이해

`basicConfig` 예시의 `format` 문자열이 각 로그 메시지의 구조를 결정합니다.

다음은 샘플 로그 항목입니다:

```text
2025-07-08 11:22:33,456 - DEBUG - google_adk.google.adk.models.google_llm - LLM Request: contents { ... }
```

| 로그 세그먼트 | 형식 지정자 | 의미 |
| ------------------------------- | ---------------- | ---------------------------------------------- |
| `2025-07-08 11:22:33,456` | `%(asctime)s` | 타임스탬프 |
| `DEBUG` | `%(levelname)s` | 심각도 레벨 |
| `google_adk.models.google_llm` | `%(name)s` | Logger 이름 (로그를 생성한 모듈) |
| `LLM Request: contents { ... }` | `%(message)s` | 실제 로그 메시지 |

Logger 이름을 읽으면 로그의 출처를 즉시 파악하고 agent 아키텍처 내에서의 컨텍스트를 이해할 수 있습니다.

## 로그로 디버깅하기: 실용적인 예시

**시나리오:** agent가 예상된 출력을 생성하지 않고 있으며, LLM에 전송되는 프롬프트가 잘못되었거나 정보가 누락되었다고 의심됩니다.

**단계:**

1.  **DEBUG 로깅 활성화:** 구성 예시에 표시된 대로 `main.py`에서 로깅 레벨을 `DEBUG`로 설정합니다.

    ```python
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s - %(name)s - %(message)s'
    )
    ```

2.  **Agent 실행:** 평소처럼 agent 작업을 실행합니다.

3.  **로그 검사:** `google.adk.models.google_llm` logger에서 `LLM Request:`로 시작하는 메시지를 찾아 콘솔 출력을 살펴봅니다.

    ```log
    ...
    2025-07-10 15:26:13,778 - DEBUG - google_adk.google.adk.models.google_llm - Sending out request, model: gemini-2.0-flash, backend: GoogleLLMVariant.GEMINI_API, stream: False
    2025-07-10 15:26:13,778 - DEBUG - google_adk.google.adk.models.google_llm - 
    LLM Request:
    -----------------------------------------------------------
    System Instruction:

          You roll dice and answer questions about the outcome of the dice rolls.
          You can roll dice of different sizes.
          You can use multiple tools in parallel by calling functions in parallel(in one request and in one round).
          It is ok to discuss previous dice roles, and comment on the dice rolls.
          When you are asked to roll a die, you must call the roll_die tool with the number of sides. Be sure to pass in an integer. Do not pass in a string.
          You should never roll a die on your own.
          When checking prime numbers, call the check_prime tool with a list of integers. Be sure to pass in a list of integers. You should never pass in a string.
          You should not check prime numbers before calling the tool.
          When you are asked to roll a die and check prime numbers, you should always make the following two function calls:
          1. You should first call the roll_die tool to get a roll. Wait for the function response before calling the check_prime tool.
          2. After you get the function response from roll_die tool, you should call the check_prime tool with the roll_die result.
            2.1 If user asks you to check primes based on previous rolls, make sure you include the previous rolls in the list.
          3. When you respond, you must include the roll_die result from step 1.
          You should always perform the previous 3 steps when asking for a roll and checking prime numbers.
          You should not rely on the previous history on prime results.
        

    You are an agent. Your internal name is "hello_world_agent".

    The description about you is "hello world agent that can roll a dice of 8 sides and check prime numbers."
    -----------------------------------------------------------
    Contents:
    {"parts":[{"text":"Roll a 6 sided dice"}],"role":"user"}
    {"parts":[{"function_call":{"args":{"sides":6},"name":"roll_die"}}],"role":"model"}
    {"parts":[{"function_response":{"name":"roll_die","response":{"result":2}}}],"role":"user"}
    -----------------------------------------------------------
    Functions:
    roll_die: {'sides': {'type': <Type.INTEGER: 'INTEGER'>}} 
    check_prime: {'nums': {'items': {'type': <Type.INTEGER: 'INTEGER'>}, 'type': <Type.ARRAY: 'ARRAY'>}} 
    -----------------------------------------------------------

    2025-07-10 15:26:13,779 - INFO - google_genai.models - AFC is enabled with max remote calls: 10.
    2025-07-10 15:26:14,309 - INFO - google_adk.google.adk.models.google_llm - 
    LLM Response:
    -----------------------------------------------------------
    Text:
    I have rolled a 6 sided die, and the result is 2.
    ...
    ```

4.  **프롬프트 분석:** 로그된 요청의 `System Instruction`, `contents`, `functions` 섹션을 검사하여 다음을 확인할 수 있습니다:
    -   시스템 지시사항이 올바른가?
    -   대화 히스토리(`user`와 `model` 턴)가 정확한가?
    -   가장 최근 사용자 쿼리가 포함되어 있는가?
    -   모델에 올바른 도구가 제공되고 있는가?
    -   모델이 도구를 올바르게 호출하고 있는가?
    -   모델이 응답하는 데 얼마나 걸리는가?

이러한 상세한 출력을 통해 로그 파일에서 직접 잘못된 프롬프트 엔지니어링부터 도구 정의 문제까지 광범위한 문제를 진단할 수 있습니다.
