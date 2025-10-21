# Quickstart: Exposing a remote agent via A2A

## 요약

이 문서는 A2A Protocol을 통해 agent를 노출하는 방법에 대한 포괄적인 quickstart 가이드입니다. 개발자가 가장 자주 접하는 시작점인 "agent가 있습니다. 다른 agent들이 A2A를 통해 제 agent를 사용할 수 있도록 어떻게 노출하나요?"에 대한 답변을 제공합니다. 문서에서는 `to_a2a()` 함수를 사용한 agent 노출 방법과 `adk api_server --a2a`를 사용한 방법을 설명하며, 실제 샘플 코드와 단계별 구현 가이드를 통해 복잡한 멀티 에이전트 시스템을 구축하는 방법을 보여줍니다. 또한 주사위 굴리기와 소수 확인 기능이 있는 Hello World Agent 예제를 통해 실제 사용 사례를 제공합니다.

이 quickstart는 모든 개발자가 가장 자주 접하는 시작점을 다룹니다: **"agent가 있습니다. 다른 agent들이 A2A를 통해 제 agent를 사용할 수 있도록 어떻게 노출하나요?"**. 이는 서로 다른 agent들이 협업하고 상호작용해야 하는 복잡한 멀티 에이전트 시스템을 구축하는 데 중요합니다.

## 개요

이 샘플은 ADK agent를 쉽게 노출하여 다른 agent가 A2A Protocol을 사용하여 소비할 수 있게 하는 방법을 보여줍니다.

ADK agent를 A2A를 통해 노출하는 두 가지 주요 방법이 있습니다.

* **`to_a2a(root_agent)` 함수 사용**: 기존 agent를 A2A와 함께 작동하도록 변환하고 `adk deploy api_server` 대신 `uvicorn`을 통해 서버를 통해 노출하고 싶다면 이 함수를 사용하세요. 이는 agent를 프로덕션화할 때 `uvicorn`을 통해 노출하고 싶은 것을 더 세밀하게 제어할 수 있음을 의미합니다. 또한 `to_a2a()` 함수는 agent 코드를 기반으로 agent card를 자동 생성합니다.
* **자체 agent card (`agent.json`) 생성 및 `adk api_server --a2a`를 사용하여 호스팅**: 이 접근 방식을 사용하는 두 가지 주요 이점이 있습니다. 첫째, `adk api_server --a2a`는 `adk web`과 함께 작동하여 agent를 쉽게 사용, 디버그 및 테스트할 수 있게 합니다. 둘째, `adk api_server`를 사용하면 여러 개의 별도 agent가 있는 상위 폴더를 지정할 수 있습니다. agent card (`agent.json`)가 있는 agent들은 동일한 서버를 통해 다른 agent들이 A2A를 통해 자동으로 사용할 수 있게 됩니다. 그러나 자체 agent card를 생성해야 합니다. agent card를 생성하려면 [A2A Python tutorial](https://a2a-protocol.org/latest/tutorials/python/1-introduction/)을 따를 수 있습니다.

이 quickstart는 `to_a2a()`에 중점을 둘 것입니다. 이는 agent를 노출하는 가장 쉬운 방법이며 백그라운드에서 agent card를 자동 생성하기 때문입니다. `adk api_server` 접근 방식을 사용하고 싶다면 [A2A Quickstart (Consuming) 문서](quickstart-consuming.md)에서 사용되는 것을 볼 수 있습니다.

```text
이전:
                                                ┌────────────────────┐
                                                │ Hello World Agent  │
                                                │  (Python 객체)     │
                                                | agent card 없음    |
                                                └────────────────────┘

                                                          │
                                                          │ to_a2a()
                                                          ▼

이후:
┌────────────────┐                             ┌───────────────────────────────┐
│   Root Agent   │       A2A Protocol          │ A2A 노출된 Hello World Agent  │
│(RemoteA2aAgent)│────────────────────────────▶│      (localhost: 8001)         │
│(localhost:8000)│                             └───────────────────────────────┘
└────────────────┘
```

샘플은 다음으로 구성됩니다:

- **원격 Hello World Agent** (`remote_a2a/hello_world/agent.py`): 다른 agent들이 A2A를 통해 사용할 수 있도록 노출하고 싶은 agent입니다. 주사위 굴리기와 소수 확인을 처리하는 agent입니다. `to_a2a()` 함수를 사용하여 노출되고 `uvicorn`을 사용하여 서비스됩니다.
- **Root Agent** (`agent.py`): 원격 Hello World agent를 호출하는 간단한 agent입니다.

## `to_a2a(root_agent)` 함수를 사용한 원격 Agent 노출

ADK를 사용하여 구축한 기존 agent를 가져와서 `to_a2a()` 함수를 사용하여 간단히 래핑하면 A2A 호환으로 만들 수 있습니다. 예를 들어, `root_agent`에 다음과 같이 정의된 agent가 있다면:

```python
# 여기에 agent 코드
root_agent = Agent(
    model='gemini-2.0-flash',
    name='hello_world_agent',
    
    <...agent 코드...>
)
```

그러면 `to_a2a(root_agent)`를 사용하여 간단히 A2A 호환으로 만들 수 있습니다:

```python
from google.adk.a2a.utils.agent_to_a2a import to_a2a

# agent를 A2A 호환으로 만들기
a2a_app = to_a2a(root_agent, port=8001)
```

`to_a2a()` 함수는 [ADK agent에서 스킬, 기능 및 메타데이터를 추출](https://github.com/google/adk-python/blob/main/src/google/adk/a2a/utils/agent_card_builder.py)하여 백그라운드에서 메모리 내에 agent card를 자동 생성하므로, agent 엔드포인트가 `uvicorn`을 사용하여 서비스될 때 잘 알려진 agent card가 사용 가능하게 됩니다.

`agent_card` 매개변수를 사용하여 자체 agent card를 제공할 수도 있습니다. 값은 `AgentCard` 객체이거나 agent card JSON 파일의 경로일 수 있습니다.

**`AgentCard` 객체 예제:**
```python
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from a2a.types import AgentCard

# A2A agent card 정의
my_agent_card = AgentCard(
    "name": "file_agent",
    "url": "http://example.com",
    "description": "파일의 테스트 agent",
    "version": "1.0.0",
    "capabilities": {},
    "skills": [],
    "defaultInputModes": ["text/plain"],
    "defaultOutputModes": ["text/plain"],
    "supportsAuthenticatedExtendedCard": False,
)
a2a_app = to_a2a(root_agent, port=8001, agent_card=my_agent_card)
```

**JSON 파일 경로 예제:**
```python
from google.adk.a2a.utils.agent_to_a2a import to_a2a

# 파일에서 A2A agent card 로드
a2a_app = to_a2a(root_agent, port=8001, agent_card="/path/to/your/agent-card.json")
```

이제 샘플 코드를 살펴보겠습니다.

### 1. 샘플 코드 가져오기 { #getting-the-sample-code }

먼저 필요한 종속성이 설치되어 있는지 확인하세요:

```bash
pip install google-adk[a2a]
```

여기서 [**a2a_root** 샘플](https://github.com/google/adk-python/tree/main/contributing/samples/a2a_root)을 클론하고 탐색할 수 있습니다:

```bash
git clone https://github.com/google/adk-python.git
```

보시다시피 폴더 구조는 다음과 같습니다:

```text
a2a_root/
├── remote_a2a/
│   └── hello_world/    
│       ├── __init__.py
│       └── agent.py    # 원격 Hello World Agent
├── README.md
└── agent.py            # Root agent
```

#### Root Agent (`a2a_root/agent.py`)

- **`root_agent`**: 원격 A2A 서비스에 연결하는 `RemoteA2aAgent`
- **Agent Card URL**: 원격 서버의 잘 알려진 agent card 엔드포인트를 가리킴

#### 원격 Hello World Agent (`a2a_root/remote_a2a/hello_world/agent.py`)

- **`roll_die(sides: int)`**: 상태 관리가 있는 주사위 굴리기 함수 tool
- **`check_prime(nums: list[int])`**: 소수 확인을 위한 비동기 함수
- **`root_agent`**: 포괄적인 지시사항이 있는 메인 agent
- **`a2a_app`**: `to_a2a()` 유틸리티를 사용하여 생성된 A2A 애플리케이션

### 2. 원격 A2A Agent 서버 시작 { #start-the-remote-a2a-agent-server }

이제 hello_world agent 내에서 `a2a_app`을 호스팅하는 원격 agent 서버를 시작할 수 있습니다:

```bash
# 현재 작업 디렉토리가 adk-python/인지 확인
# uvicorn을 사용하여 원격 agent 시작
uvicorn contributing.samples.a2a_root.remote_a2a.hello_world.agent:a2a_app --host localhost --port 8001
```

??? note "왜 포트 8001을 사용하나요?"
    이 quickstart에서 로컬로 테스트할 때 agent들이 localhost를 사용하므로, 노출된 agent(원격 소수 agent)에 대한 A2A 서버의 `port`는 소비 agent의 포트와 달라야 합니다. 소비 agent와 상호작용할 `adk web`의 기본 포트는 `8000`이므로, A2A 서버가 별도의 포트 `8001`을 사용하여 생성됩니다.

실행하면 다음과 같은 내용이 표시됩니다:

```shell
INFO:     Started server process [10615]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://localhost:8001 (Press CTRL+C to quit)
```

### 3. 원격 agent가 실행 중인지 확인 { #check-that-your-remote-agent-is-running }

`a2a_root/remote_a2a/hello_world/agent.py`의 `to_a2a()` 함수의 일부로 이전에 자동 생성된 agent card를 방문하여 agent가 실행 중인지 확인할 수 있습니다:

[http://localhost:8001/.well-known/agent-card.json](http://localhost:8001/.well-known/agent-card.json)

agent card의 내용이 표시되어야 하며, 다음과 같이 보일 것입니다:

```json
{"capabilities":{},"defaultInputModes":["text/plain"],"defaultOutputModes":["text/plain"],"description":"hello world agent that can roll a dice of 8 sides and check prime numbers.","name":"hello_world_agent","protocolVersion":"0.2.6","skills":[{"description":"hello world agent that can roll a dice of 8 sides and check prime numbers. \n      I roll dice and answer questions about the outcome of the dice rolls.\n      I can roll dice of different sizes.\n      I can use multiple tools in parallel by calling functions in parallel(in one request and in one round).\n      It is ok to discuss previous dice roles, and comment on the dice rolls.\n      When I are asked to roll a die, I must call the roll_die tool with the number of sides. Be sure to pass in an integer. Do not pass in a string.\n      I should never roll a die on my own.\n      When checking prime numbers, call the check_prime tool with a list of integers. Be sure to pass in a list of integers. I should never pass in a string.\n      I should not check prime numbers before calling the tool.\n      When I are asked to roll a die and check prime numbers, I should always make the following two function calls:\n      1. I should first call the roll_die tool to get a roll. Wait for the function response before calling the check_prime tool.\n      2. After I get the function response from roll_die tool, I should call the check_prime tool with the roll_die result.\n        2.1 If user asks I to check primes based on previous rolls, make sure I include the previous rolls in the list.\n      3. When I respond, I must include the roll_die result from step 1.\n      I should always perform the previous 3 steps when asking for a roll and checking prime numbers.\n      I should not rely on the previous history on prime results.\n    ","id":"hello_world_agent","name":"model","tags":["llm"]},{"description":"Roll a die and return the rolled result.\n\nArgs:\n  sides: The integer number of sides the die has.\n  tool_context: the tool context\nReturns:\n  An integer of the result of rolling the die.","id":"hello_world_agent-roll_die","name":"roll_die","tags":["llm","tools"]},{"description":"Check if a given list of numbers are prime.\n\nArgs:\n  nums: The list of numbers to check.\n\nReturns:\n  A str indicating which number is prime.","id":"hello_world_agent-check_prime","name":"check_prime","tags":["llm","tools"]}],"supportsAuthenticatedExtendedCard":false,"url":"http://localhost:8001","version":"0.0.1"}
```

### 4. 메인 (소비) Agent 실행 { #run-the-main-consuming-agent }

이제 원격 agent가 실행 중이므로 dev UI를 시작하고 agent로 "a2a_root"를 선택할 수 있습니다.

```bash
# 별도의 터미널에서 adk web 서버 실행
adk web contributing/samples/
```

adk web 서버를 열려면 다음으로 이동하세요: [http://localhost:8000](http://localhost:8000).

## 예제 상호작용

두 서비스가 모두 실행되면 root agent와 상호작용하여 A2A를 통해 원격 agent를 호출하는 방법을 볼 수 있습니다:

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

이제 A2A 서버를 통해 원격 agent를 노출하는 agent를 생성했으므로, 다음 단계는 다른 agent에서 이를 소비하는 방법을 배우는 것입니다.

- [**A2A Quickstart (소비)**](./quickstart-consuming.md): agent가 A2A Protocol을 사용하여 다른 agent를 사용하는 방법을 배우세요.
