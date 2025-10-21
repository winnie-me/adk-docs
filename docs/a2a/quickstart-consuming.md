# Quickstart: Consuming a remote agent via A2A

## 요약

이 문서는 A2A Protocol을 통해 원격 agent를 소비하는 방법에 대한 포괄적인 quickstart 가이드입니다. 개발자가 가장 자주 접하는 시작점인 "원격 agent가 있습니다. ADK agent가 A2A를 통해 이를 사용하도록 어떻게 하나요?"에 대한 답변을 제공합니다. 문서에서는 `adk api_server --a2a` 명령을 사용한 agent 노출 방법과 `RemoteA2aAgent`를 사용한 원격 agent 소비 방법을 설명하며, 주사위 굴리기와 소수 확인 기능이 있는 실제 샘플을 통해 복잡한 멀티 에이전트 시스템을 구축하는 방법을 보여줍니다. 또한 agent card의 중요성과 A2A Protocol의 요구사항에 대해서도 다룹니다.

이 quickstart는 모든 개발자가 가장 자주 접하는 시작점을 다룹니다: **"원격 agent가 있습니다. ADK agent가 A2A를 통해 이를 사용하도록 어떻게 하나요?"**. 이는 서로 다른 agent들이 협업하고 상호작용해야 하는 복잡한 멀티 에이전트 시스템을 구축하는 데 중요합니다.

## 개요

이 샘플은 Agent Development Kit (ADK)의 **Agent-to-Agent (A2A)** 아키텍처를 보여주며, 여러 agent들이 복잡한 작업을 처리하기 위해 함께 작동하는 방법을 보여줍니다. 이 샘플은 주사위를 굴리고 숫자가 소수인지 확인할 수 있는 agent를 구현합니다.

```text
┌─────────────────┐    ┌──────────────────┐    ┌────────────────────┐
│   Root Agent    │───▶│   Roll Agent     │    │   Remote Prime     │
│  (로컬)          │    │   (로컬)          │    │   Agent            │
│                 │    │                  │    │  (localhost:8001)  │
│                 │───▶│                  │◀───│                    │
└─────────────────┘    └──────────────────┘    └────────────────────┘
```

A2A Basic 샘플은 다음으로 구성됩니다:

- **Root Agent** (`root_agent`): 전문 sub-agent들에게 작업을 위임하는 메인 오케스트레이터
- **Roll Agent** (`roll_agent`): 주사위 굴리기 작업을 처리하는 로컬 sub-agent
- **Prime Agent** (`prime_agent`): 숫자가 소수인지 확인하는 원격 A2A agent로, 별도의 A2A 서버에서 실행됩니다

## ADK 서버를 사용한 Agent 노출

ADK는 A2A 프로토콜을 사용하여 agent를 노출하는 내장 CLI 명령인 `adk api_server --a2a`를 제공합니다.

`a2a_basic` 예제에서는 로컬 root agent가 사용할 수 있도록 먼저 `check_prime_agent`를 A2A 서버를 통해 노출해야 합니다.

### 1. 샘플 코드 가져오기 { #getting-the-sample-code }

먼저 필요한 종속성이 설치되어 있는지 확인하세요:

```bash
pip install google-adk[a2a]
```

여기서 [**`a2a_basic`** 샘플](https://github.com/google/adk-python/tree/main/contributing/samples/a2a_basic)을 클론하고 탐색할 수 있습니다:

```bash
git clone https://github.com/google/adk-python.git
```

보시다시피 폴더 구조는 다음과 같습니다:

```text
a2a_basic/
├── remote_a2a/
│   └── check_prime_agent/
│       ├── __init__.py
│       ├── agent.json
│       └── agent.py
├── README.md
├── __init__.py
└── agent.py # 로컬 root agent
```

#### 메인 Agent (`a2a_basic/agent.py`)

- **`roll_die(sides: int)`**: 주사위 굴리기 함수 tool
- **`roll_agent`**: 주사위 굴리기에 특화된 로컬 agent
- **`prime_agent`**: 원격 A2A agent 구성
- **`root_agent`**: 위임 로직이 있는 메인 오케스트레이터

#### 원격 Prime Agent (`a2a_basic/remote_a2a/check_prime_agent/`)

- **`agent.py`**: 소수 확인 서비스의 구현
- **`agent.json`**: A2A agent의 agent card
- **`check_prime(nums: list[int])`**: 소수 확인 알고리즘

### 2. 원격 Prime Agent 서버 시작 { #start-the-remote-prime-agent-server }

ADK agent가 A2A를 통해 원격 agent를 소비할 수 있는 방법을 보여주기 위해 먼저 prime agent(`check_prime_agent` 하위)를 호스팅하는 원격 agent 서버를 시작해야 합니다.

```bash
# 포트 8001에서 check_prime_agent를 서비스하는 원격 a2a 서버 시작
adk api_server --a2a --port 8001 contributing/samples/a2a_basic/remote_a2a
```

??? note "디버깅을 위한 로깅 추가 `--log_level debug`"
    디버그 수준 로깅을 활성화하려면 `adk api_server`에 `--log_level debug`를 추가할 수 있습니다:
    ```bash
    adk api_server --a2a --port 8001 contributing/samples/a2a_basic/remote_a2a --log_level debug
    ```
    이렇게 하면 agent를 테스트할 때 검사할 수 있는 더 풍부한 로그를 제공합니다.

??? note "왜 포트 8001을 사용하나요?"
    이 quickstart에서 로컬로 테스트할 때 agent들이 localhost를 사용하므로, 노출된 agent(원격 소수 agent)에 대한 A2A 서버의 `port`는 소비 agent의 포트와 달라야 합니다. 소비 agent와 상호작용할 `adk web`의 기본 포트는 `8000`이므로, A2A 서버가 별도의 포트 `8001`을 사용하여 생성됩니다.

실행하면 다음과 같은 내용이 표시됩니다:

``` shell
INFO:     Started server process [56558]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)
```
  
### 3. 원격 agent의 필수 agent card (`agent-card.json`) 확인 { #look-out-for-the-required-agent-card-agent-json-of-the-remote-agent }

A2A Protocol은 각 agent가 자신이 하는 일을 설명하는 agent card를 가져야 한다고 요구합니다.

다른 사람이 이미 agent에서 소비하려는 원격 A2A agent를 구축했다면, 그들이 agent card (`agent-card.json`)를 가지고 있는지 확인해야 합니다.

샘플에서 `check_prime_agent`는 이미 제공된 agent card를 가지고 있습니다:

```json title="a2a_basic/remote_a2a/check_prime_agent/agent-card.json"

{
  "capabilities": {},
  "defaultInputModes": ["text/plain"],
  "defaultOutputModes": ["application/json"],
  "description": "숫자가 소수인지 확인하는 데 특화된 agent입니다. 개별 숫자나 숫자 목록의 소수성을 효율적으로 판단할 수 있습니다.",
  "name": "check_prime_agent",
  "skills": [
    {
      "id": "prime_checking",
      "name": "소수 확인",
      "description": "효율적인 수학적 알고리즘을 사용하여 목록의 숫자들이 소수인지 확인",
      "tags": ["mathematical", "computation", "prime", "numbers"]
    }
  ],
  "url": "http://localhost:8001/a2a/check_prime_agent",
  "version": "1.0.0"
}
```

??? note "ADK의 agent card에 대한 추가 정보"

    ADK에서는 agent card를 자동으로 생성해주는 `to_a2a(root_agent)` 래퍼를 사용할 수 있습니다. 기존 agent를 노출하여 다른 사람들이 사용할 수 있도록 하는 방법에 대해 더 자세히 알고 싶다면 [A2A Quickstart (노출)](quickstart-exposing.md) 튜토리얼을 살펴보세요. 

### 4. 메인 (소비) Agent 실행 { #run-the-main-consuming-agent }

  ```bash
  # 별도의 터미널에서 adk web 서버 실행
  adk web contributing/samples/
  ```

#### 작동 방식

메인 agent는 `RemoteA2aAgent()` 함수를 사용하여 원격 agent(예제에서는 `prime_agent`)를 소비합니다. 아래에서 볼 수 있듯이 `RemoteA2aAgent()`는 `name`, `description`, 그리고 `agent_card`의 URL이 필요합니다.

```python title="a2a_basic/agent.py"
<...코드 생략...>

from google.adk.agents.remote_a2a_agent import AGENT_CARD_WELL_KNOWN_PATH
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent

prime_agent = RemoteA2aAgent(
    name="prime_agent",
    description="숫자가 소수인지 확인을 처리하는 agent입니다.",
    agent_card=(
        f"http://localhost:8001/a2a/check_prime_agent{AGENT_CARD_WELL_KNOWN_PATH}"
    ),
)

<...코드 생략...>
```

그러면 agent에서 `RemoteA2aAgent`를 간단히 사용할 수 있습니다. 이 경우 `prime_agent`는 아래 `root_agent`의 sub-agent 중 하나로 사용됩니다:

```python title="a2a_basic/agent.py"
from google.adk.agents.llm_agent import Agent
from google.genai import types

root_agent = Agent(
    model="gemini-2.0-flash",
    name="root_agent",
    instruction="""
      <주사위를 굴리고 숫자가 소수인지 확인할 수 있는 도움이 되는 어시스턴트입니다.
      주사위 굴리기 작업은 roll_agent에게 위임하고 소수 확인 작업은 prime_agent에게 위임합니다.
      다음 단계를 따르세요:
      1. 사용자가 주사위를 굴리라고 요청하면 roll_agent에게 위임하세요.
      2. 사용자가 소수를 확인하라고 요청하면 prime_agent에게 위임하세요.
      3. 사용자가 주사위를 굴리고 결과가 소수인지 확인하라고 요청하면 먼저 roll_agent를 호출한 다음 결과를 prime_agent에게 전달하세요.
      항상 진행하기 전에 결과를 명확히 하세요.>
    """,
    global_instruction=(
        "주사위를 굴리고 소수를 확인할 준비가 된 DicePrimeBot입니다."
    ),
    sub_agents=[roll_agent, prime_agent],
    tools=[example_tool],
    generate_content_config=types.GenerateContentConfig(
        safety_settings=[
            types.SafetySetting(  # 주사위 굴리기에 대한 오탐지 방지
                category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                threshold=types.HarmBlockThreshold.OFF,
            ),
        ]
    ),
)
```

## 예제 상호작용

메인 agent와 원격 agent가 모두 실행되면 root agent와 상호작용하여 A2A를 통해 원격 agent를 호출하는 방법을 볼 수 있습니다:

**간단한 주사위 굴리기:**
이 상호작용은 로컬 agent인 Roll Agent를 사용합니다:

```text
사용자: 6면 주사위를 굴려주세요
봇: 4가 나왔습니다.
```

**소수 확인:**

이 상호작용은 A2A를 통해 원격 agent인 Prime Agent를 사용합니다:

```text
사용자: 7은 소수인가요?
봇: 네, 7은 소수입니다.
```

**결합된 작업:**

이 상호작용은 로컬 Roll Agent와 원격 Prime Agent를 모두 사용합니다:

```text
사용자: 10면 주사위를 굴리고 소수인지 확인해주세요
봇: 8이 나왔습니다.
봇: 8은 소수가 아닙니다.
```

## 다음 단계

이제 A2A 서버를 통해 원격 agent를 사용하는 agent를 생성했으므로, 다음 단계는 다른 agent에서 이를 연결하는 방법을 배우는 것입니다.

- [**A2A Quickstart (노출)**](./quickstart-exposing.md): 기존 agent를 노출하여 다른 agent들이 A2A Protocol을 통해 사용할 수 있도록 하는 방법을 배우세요.
