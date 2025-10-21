# Build Your First Intelligent Agent Team: A Progressive Weather Bot with ADK

## 📋 요약

이 튜토리얼은 ADK를 사용하여 지능적인 다중 agent 시스템을 구축하는 방법을 단계별로 안내합니다. 단순한 날씨 조회 agent부터 시작하여 점진적으로 고급 기능을 추가하여 완전한 Weather Bot agent 팀을 만듭니다.

### 주요 내용:

**1. 기본 Agent 구축**:
- 단일 날씨 조회 agent 생성
- Tool 정의 및 사용법 (`get_weather`)
- Runner와 SessionService 설정

**2. Multi-Model 지원**:
- LiteLLM을 통한 다양한 LLM 모델 활용 (Gemini, GPT-4o, Claude)
- 모델별 특성과 성능 차이 이해

**3. Agent 팀 구성**:
- 전문화된 sub-agent 생성 (greeting_agent, farewell_agent)
- 자동 위임(automatic delegation) 시스템 구축
- Root agent를 통한 팀 조율

**4. 메모리 및 개인화**:
- Session State를 통한 사용자 선호도 기억
- ToolContext를 통한 상태 기반 동작
- output_key를 통한 응답 자동 저장

**5. 안전장치 구현**:
- before_model_callback을 통한 입력 검증
- before_tool_callback을 통한 도구 실행 제어
- 키워드 및 인수 기반 가드레일

### 학습 목표:
- Tool 정의 및 사용법
- Multi-LLM 유연성
- Agent 위임 및 협업
- Session State를 통한 메모리 관리
- Callback을 통한 안전장치 구현

이 튜토리얼을 통해 복잡한 agentic 애플리케이션 구축에 필요한 핵심 개념을 실습으로 익힐 수 있습니다.

---

<!-- Optional outer container for overall padding/spacing -->
<div style="padding: 10px 0;">

  <!-- Line 1: Open in Colab -->
  <!-- This div ensures the link takes up its own line and adds space below -->
  <div style="margin-bottom: 10px;">
    <a href="https://colab.research.google.com/github/google/adk-docs/blob/main/examples/python/tutorial/agent_team/adk_tutorial.ipynb" target="_blank" style="display: inline-flex; align-items: center; gap: 5px; text-decoration: none; color: #4285F4;">
      <img width="32px" src="https://www.gstatic.com/pantheon/images/bigquery/welcome_page/colab-logo.svg" alt="Google Colaboratory logo">
      <span>Open in Colab</span>
    </a>
  </div>

  <!-- Line 2: Share Links -->
  <!-- This div acts as a flex container for the "Share to" text and icons -->
  <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
    <!-- Share Text -->
    <span style="font-weight: bold;">Share to:</span>

    <!-- Social Media Links -->
    <a href="https://www.linkedin.com/sharing/share-offsite/?url=https%3A//github/google/adk-docs/blob/main/examples/python/tutorial/agent_team/adk_tutorial.ipynb" target="_blank" title="Share on LinkedIn">
      <img width="20px" src="https://upload.wikimedia.org/wikipedia/commons/8/81/LinkedIn_icon.svg" alt="LinkedIn logo" style="vertical-align: middle;">
    </a>
    <a href="https://bsky.app/intent/compose?text=https%3A//github/google/adk-docs/blob/main/examples/python/tutorial/agent_team/adk_tutorial.ipynb" target="_blank" title="Share on Bluesky">
      <img width="20px" src="https://upload.wikimedia.org/wikipedia/commons/7/7a/Bluesky_Logo.svg" alt="Bluesky logo" style="vertical-align: middle;">
    </a>
    <a href="https://twitter.com/intent/tweet?url=https%3A//github/google/adk-docs/blob/main/examples/python/tutorial/agent_team/adk_tutorial.ipynb" target="_blank" title="Share on X (Twitter)">
      <img width="20px" src="https://upload.wikimedia.org/wikipedia/commons/5/5a/X_icon_2.svg" alt="X logo" style="vertical-align: middle;">
    </a>
    <a href="https://reddit.com/submit?url=https%3A//github/google/adk-docs/blob/main/examples/python/tutorial/agent_team/adk_tutorial.ipynb" target="_blank" title="Share on Reddit">
      <img width="20px" src="https://redditinc.com/hubfs/Reddit%20Inc/Brand/Reddit_Logo.png" alt="Reddit logo" style="vertical-align: middle;">
    </a>
    <a href="https://www.facebook.com/sharer/sharer.php?u=https%3A//github/google/adk-docs/blob/main/examples/python/tutorial/agent_team/adk_tutorial.ipynb" target="_blank" title="Share on Facebook">
      <img width="20px" src="https://upload.wikimedia.org/wikipedia/commons/5/51/Facebook_f_logo_%282019%29.svg" alt="Facebook logo" style="vertical-align: middle;">
    </a>
  </div>

</div>

이 튜토리얼은 [Agent Development Kit](https://google.github.io/adk-docs/get-started/)의 [퀵스타트 예제](https://google.github.io/adk-docs/get-started/quickstart/)를 확장한 것입니다. 이제 더 깊이 들어가서 더 정교한 **다중 agent 시스템**을 구축할 준비가 되었습니다.

우리는 **Weather Bot agent 팀**을 구축하는 여정을 시작할 것입니다. 단순한 기반 위에 점진적으로 고급 기능을 계층화합니다. 날씨를 조회할 수 있는 단일 agent로 시작하여 다음과 같은 기능을 점진적으로 추가할 것입니다:

*   다양한 AI 모델 활용 (Gemini, GPT, Claude).
*   특정 작업을 위한 전문화된 sub-agent 설계 (인사말 및 작별 인사).
*   agent 간 지능적 위임 활성화.
*   지속적인 session state를 사용하여 agent에게 메모리 제공.
*   callback을 사용하여 중요한 안전 가드레일 구현.

**Weather Bot 팀을 선택하는 이유는?**

이 사용 사례는 겉보기에 단순해 보이지만, 복잡하고 실제적인 agentic 애플리케이션을 구축하는 데 필수적인 핵심 ADK 개념을 탐구할 수 있는 실용적이고 친숙한 캔버스를 제공합니다. 상호작용을 구조화하고, 상태를 관리하며, 안전을 보장하고, 여러 AI "두뇌"가 함께 작동하도록 조율하는 방법을 배우게 됩니다.

**ADK가 다시 무엇인가요?**

상기하자면, ADK는 Large Language Model(LLM)으로 구동되는 애플리케이션 개발을 간소화하도록 설계된 Python 프레임워크입니다. 추론하고, 계획하고, 도구를 활용하며, 사용자와 동적으로 상호작용하고, 팀 내에서 효과적으로 협업할 수 있는 agent를 생성하기 위한 강력한 빌딩 블록을 제공합니다.

**이 고급 튜토리얼에서 다음을 마스터하게 됩니다:**

*   ✅ **Tool 정의 및 사용:** agent에게 특정 능력(데이터 가져오기 등)을 부여하는 Python 함수(`tools`)를 제작하고 agent가 이를 효과적으로 사용하는 방법을 지시합니다.
*   ✅ **Multi-LLM 유연성:** LiteLLM 통합을 통해 다양한 주요 LLM(Gemini, GPT-4o, Claude Sonnet)을 활용하도록 agent를 구성하여 각 작업에 가장 적합한 모델을 선택할 수 있습니다.
*   ✅ **Agent 위임 및 협업:** 전문화된 sub-agent를 설계하고 팀 내에서 사용자 요청을 가장 적절한 agent로 자동 라우팅(`auto flow`)할 수 있게 합니다.
*   ✅ **메모리를 위한 Session State:** `Session State`와 `ToolContext`를 활용하여 agent가 대화 턴에 걸쳐 정보를 기억할 수 있게 하여 더 맥락적인 상호작용을 이끌어냅니다.
*   ✅ **Callback을 통한 안전 가드레일:** `before_model_callback`과 `before_tool_callback`을 구현하여 미리 정의된 규칙에 따라 요청/도구 사용을 검사, 수정 또는 차단하여 애플리케이션의 안전성과 제어를 향상시킵니다.

**최종 상태 기대사항:**

이 튜토리얼을 완료하면 기능적인 다중 agent Weather Bot 시스템을 구축하게 됩니다. 이 시스템은 날씨 정보를 제공할 뿐만 아니라 대화적 예의를 처리하고, 마지막으로 확인한 도시를 기억하며, 정의된 안전 경계 내에서 작동하며, 모두 ADK를 사용하여 조율됩니다.

**전제 조건:**

*   ✅ **Python 프로그래밍에 대한 확실한 이해.**
*   ✅ **Large Language Model(LLM), API, agent 개념에 대한 친숙함.**
*   ❗ **중요: ADK 퀵스타트 튜토리얼 완료 또는 ADK 기본 사항(Agent, Runner, SessionService, 기본 Tool 사용)에 대한 동등한 기초 지식.** 이 튜토리얼은 이러한 개념들을 직접적으로 구축합니다.
*   ✅ **사용하려는 LLM에 대한 API 키** (예: Gemini용 Google AI Studio, OpenAI Platform, Anthropic Console).


---

**실행 환경에 대한 참고사항:**

이 튜토리얼은 Google Colab, Colab Enterprise 또는 Jupyter notebook과 같은 인터랙티브 notebook 환경을 위해 구조화되었습니다. 다음 사항을 염두에 두세요:

*   **비동기 코드 실행:** Notebook 환경은 비동기 코드를 다르게 처리합니다. `await`를 사용하는 예제(이벤트 루프가 이미 실행 중일 때 적합, notebook에서 일반적) 또는 `asyncio.run()`(독립 실행형 `.py` 스크립트로 실행하거나 특정 notebook 설정에서 종종 필요)을 볼 수 있습니다. 코드 블록은 두 시나리오 모두에 대한 가이드를 제공합니다.
*   **수동 Runner/Session 설정:** 단계들은 `Runner`와 `SessionService` 인스턴스를 명시적으로 생성하는 것을 포함합니다. 이 접근 방식은 agent의 실행 생명주기, session 관리 및 상태 지속성에 대한 세밀한 제어를 제공하기 때문에 보여집니다.

**대안: ADK의 내장 도구 사용 (Web UI / CLI / API Server)**

ADK의 표준 도구를 사용하여 runner와 session 관리를 자동으로 처리하는 설정을 선호한다면, 해당 목적으로 구조화된 동등한 코드를 [여기](https://github.com/google/adk-docs/tree/main/examples/python/tutorial/agent_team/adk-tutorial)에서 찾을 수 있습니다. 해당 버전은 `adk web`(웹 UI용), `adk run`(CLI 상호작용용), 또는 `adk api_server`(API 노출용)와 같은 명령어로 직접 실행되도록 설계되었습니다. 해당 대안 리소스에서 제공하는 `README.md` 지침을 따르세요.

---

**agent 팀을 구축할 준비가 되셨나요? 시작해봅시다!**

> **참고:** 이 튜토리얼은 adk 버전 1.0.0 이상에서 작동합니다

```python
# @title Step 0: 설정 및 설치
# 다중 모델 지원을 위한 ADK 및 LiteLLM 설치

!pip install google-adk -q
!pip install litellm -q

print("설치 완료.")
```


```python
# @title 필요한 라이브러리 import
import os
import asyncio
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm # 다중 모델 지원을 위해
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types # 메시지 Content/Parts 생성을 위해

import warnings
# 모든 경고 무시
warnings.filterwarnings("ignore")

import logging
logging.basicConfig(level=logging.ERROR)

print("라이브러리 import 완료.")
```


```python
# @title API 키 구성 (실제 키로 교체하세요!)

# --- 중요: 플레이스홀더를 실제 API 키로 교체하세요 ---

# Gemini API 키 (Google AI Studio에서 가져오기: https://aistudio.google.com/app/apikey)
os.environ["GOOGLE_API_KEY"] = "YOUR_GOOGLE_API_KEY" # <--- 교체하세요

# [선택사항]
# OpenAI API 키 (OpenAI Platform에서 가져오기: https://platform.openai.com/api-keys)
os.environ['OPENAI_API_KEY'] = 'YOUR_OPENAI_API_KEY' # <--- 교체하세요

# [선택사항]
# Anthropic API 키 (Anthropic Console에서 가져오기: https://console.anthropic.com/settings/keys)
os.environ['ANTHROPIC_API_KEY'] = 'YOUR_ANTHROPIC_API_KEY' # <--- 교체하세요

# --- 키 확인 (선택적 확인) ---
print("API 키 설정:")
print(f"Google API 키 설정: {'예' if os.environ.get('GOOGLE_API_KEY') and os.environ['GOOGLE_API_KEY'] != 'YOUR_GOOGLE_API_KEY' else '아니오 (플레이스홀더 교체 필요!)'}")
print(f"OpenAI API 키 설정: {'예' if os.environ.get('OPENAI_API_KEY') and os.environ['OPENAI_API_KEY'] != 'YOUR_OPENAI_API_KEY' else '아니오 (플레이스홀더 교체 필요!)'}")
print(f"Anthropic API 키 설정: {'예' if os.environ.get('ANTHROPIC_API_KEY') and os.environ['ANTHROPIC_API_KEY'] != 'YOUR_ANTHROPIC_API_KEY' else '아니오 (플레이스홀더 교체 필요!)'}")

# ADK가 API 키를 직접 사용하도록 구성 (이 다중 모델 설정에서는 Vertex AI가 아님)
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"


# @markdown **보안 참고사항:** API 키를 notebook에 직접 하드코딩하는 것보다는 안전하게 관리하는 것이 모범 사례입니다 (예: Colab Secrets 또는 환경 변수 사용). 위의 플레이스홀더 문자열을 교체하세요.
```


```python
# --- 사용하기 쉽도록 모델 상수 정의 ---

# 더 많은 지원 모델은 여기서 참조할 수 있습니다: https://ai.google.dev/gemini-api/docs/models#model-variations
MODEL_GEMINI_2_0_FLASH = "gemini-2.0-flash"

# 더 많은 지원 모델은 여기서 참조할 수 있습니다: https://docs.litellm.ai/docs/providers/openai#openai-chat-completion-models
MODEL_GPT_4O = "openai/gpt-4.1" # 다음도 시도할 수 있습니다: gpt-4.1-mini, gpt-4o 등

# 더 많은 지원 모델은 여기서 참조할 수 있습니다: https://docs.litellm.ai/docs/providers/anthropic
MODEL_CLAUDE_SONNET = "anthropic/claude-sonnet-4-20250514" # 다음도 시도할 수 있습니다: claude-opus-4-20250514, claude-3-7-sonnet-20250219 등

print("\n환경 구성 완료.")
```

---

## Step 1: 첫 번째 Agent - 기본 날씨 조회

Weather Bot의 기본 구성 요소를 구축하는 것으로 시작해봅시다: 특정 작업을 수행할 수 있는 단일 agent - 날씨 정보 조회. 이는 두 가지 핵심 부분을 생성하는 것을 포함합니다:

1. **Tool:** agent에게 날씨 데이터를 가져올 *능력*을 부여하는 Python 함수입니다.  
2. **Agent:** 사용자의 요청을 이해하고 날씨 도구가 있다는 것을 알고 언제 어떻게 사용할지 결정하는 AI "두뇌"입니다.

---

**1\. Tool 정의 (`get_weather`)**

ADK에서 **Tool**은 agent에게 텍스트 생성 이상의 구체적인 능력을 부여하는 빌딩 블록입니다. 일반적으로 API 호출, 데이터베이스 쿼리 또는 계산 수행과 같은 특정 작업을 수행하는 일반적인 Python 함수입니다.

우리의 첫 번째 도구는 *모의* 날씨 보고서를 제공할 것입니다. 이는 아직 외부 API 키가 필요하지 않고 agent 구조에 집중할 수 있게 해줍니다. 나중에 실제 날씨 서비스를 호출하는 함수로 이 모의 함수를 쉽게 교체할 수 있습니다.

**핵심 개념: Docstring이 중요합니다!** agent의 LLM은 함수의 **docstring**에 크게 의존하여 다음을 이해합니다:

* 도구가 *무엇*을 하는지.  
* *언제* 사용해야 하는지.  
* *어떤 인수*가 필요한지 (`city: str`).  
* *어떤 정보*를 반환하는지.

**모범 사례:** 도구에 대해 명확하고 설명적이며 정확한 docstring을 작성하세요. LLM이 도구를 올바르게 사용하는 데 필수적입니다.


```python
# @title get_weather Tool 정의
def get_weather(city: str) -> dict:
    """지정된 도시의 현재 날씨 보고서를 조회합니다.

    Args:
        city (str): 도시 이름 (예: "New York", "London", "Tokyo").

    Returns:
        dict: 날씨 정보를 포함하는 딕셔너리.
              'status' 키를 포함합니다 ('success' 또는 'error').
              'success'인 경우 날씨 세부사항이 포함된 'report' 키를 포함합니다.
              'error'인 경우 'error_message' 키를 포함합니다.
    """
    print(f"--- Tool: get_weather가 도시에 대해 호출됨: {city} ---") # 도구 실행 로그
    city_normalized = city.lower().replace(" ", "") # 기본 정규화

    # 모의 날씨 데이터
    mock_weather_db = {
        "newyork": {"status": "success", "report": "뉴욕의 날씨는 맑고 기온은 25°C입니다."},
        "london": {"status": "success", "report": "런던은 흐리고 기온은 15°C입니다."},
        "tokyo": {"status": "success", "report": "도쿄는 가벼운 비가 내리고 기온은 18°C입니다."},
    }

    if city_normalized in mock_weather_db:
        return mock_weather_db[city_normalized]
    else:
        return {"status": "error", "error_message": f"죄송합니다. '{city}'에 대한 날씨 정보가 없습니다."}

# 도구 사용 예시 (선택적 테스트)
print(get_weather("New York"))
print(get_weather("Paris"))
```

---

**2\. Agent 정의 (`weather_agent`)**

이제 **Agent** 자체를 생성해봅시다. ADK의 `Agent`는 사용자, LLM, 사용 가능한 도구 간의 상호작용을 조율합니다.

여러 핵심 매개변수로 구성합니다:

* `name`: 이 agent에 대한 고유 식별자 (예: "weather\_agent\_v1").  
* `model`: 사용할 LLM을 지정합니다 (예: `MODEL_GEMINI_2_0_FLASH`). 특정 Gemini 모델로 시작하겠습니다.  
* `description`: agent의 전체 목적에 대한 간결한 요약입니다. 나중에 다른 agent들이 작업을 *이* agent에게 위임할지 결정해야 할 때 중요해집니다.  
* `instruction`: LLM이 어떻게 행동해야 하는지, 그 페르소나, 목표, 그리고 특히 할당된 `tools`를 *언제 어떻게* 활용해야 하는지에 대한 상세한 가이드입니다.  
* `tools`: agent가 사용할 수 있는 실제 Python 도구 함수 목록입니다 (예: `[get_weather]`).

**모범 사례:** 명확하고 구체적인 `instruction` 프롬프트를 제공하세요. 지시사항이 더 상세할수록 LLM이 자신의 역할과 도구를 효과적으로 사용하는 방법을 더 잘 이해할 수 있습니다. 필요한 경우 오류 처리에 대해 명시적으로 설명하세요.

**모범 사례:** 설명적인 `name`과 `description` 값을 선택하세요. 이들은 ADK에서 내부적으로 사용되며 자동 위임(나중에 다룸)과 같은 기능에 중요합니다.


```python
# @title Weather Agent 정의
# 이전에 정의된 모델 상수 중 하나 사용
AGENT_MODEL = MODEL_GEMINI_2_0_FLASH # Gemini로 시작

weather_agent = Agent(
    name="weather_agent_v1",
    model=AGENT_MODEL, # Gemini용 문자열이거나 LiteLlm 객체일 수 있음
    description="특정 도시에 대한 날씨 정보를 제공합니다.",
    instruction="당신은 도움이 되는 날씨 assistant입니다. "
                "사용자가 특정 도시의 날씨를 요청할 때, "
                "정보를 찾기 위해 'get_weather' 도구를 사용하세요. "
                "도구가 오류를 반환하면 사용자에게 정중하게 알려주세요. "
                "도구가 성공하면 날씨 보고서를 명확하게 제시하세요.",
    tools=[get_weather], # 함수를 직접 전달
)

print(f"Agent '{weather_agent.name}'이 모델 '{AGENT_MODEL}'을 사용하여 생성되었습니다.")
```

---

**3\. Runner 및 Session Service 설정**

대화를 관리하고 agent를 실행하기 위해 두 가지 추가 구성 요소가 필요합니다:

* `SessionService`: 다양한 사용자와 세션에 대한 대화 기록과 상태를 관리하는 책임이 있습니다. `InMemorySessionService`는 모든 것을 메모리에 저장하는 간단한 구현으로, 테스트와 간단한 애플리케이션에 적합합니다. 교환된 메시지를 추적합니다. Step 4에서 상태 지속성을 더 탐구할 것입니다.  
* `Runner`: 상호작용 흐름을 조율하는 엔진입니다. 사용자 입력을 받아 적절한 agent로 라우팅하고, agent의 로직에 따라 LLM 및 도구 호출을 관리하며, `SessionService`를 통해 세션 업데이트를 처리하고 상호작용의 진행을 나타내는 이벤트를 생성합니다.


```python
# @title Session Service 및 Runner 설정

# --- 세션 관리 ---
# 핵심 개념: SessionService는 대화 기록과 상태를 저장합니다.
# InMemorySessionService는 이 튜토리얼을 위한 간단한 비지속적 저장소입니다.
session_service = InMemorySessionService()

# 상호작용 컨텍스트를 식별하기 위한 상수 정의
APP_NAME = "weather_tutorial_app"
USER_ID = "user_1"
SESSION_ID = "session_001" # 단순함을 위해 고정 ID 사용

# 대화가 일어날 특정 세션 생성
session = await session_service.create_session(
    app_name=APP_NAME,
    user_id=USER_ID,
    session_id=SESSION_ID
)
print(f"세션 생성됨: App='{APP_NAME}', User='{USER_ID}', Session='{SESSION_ID}'")

# --- Runner ---
# 핵심 개념: Runner는 agent 실행 루프를 조율합니다.
runner = Runner(
    agent=weather_agent, # 실행하려는 agent
    app_name=APP_NAME,   # 실행을 우리 앱과 연결
    session_service=session_service # 우리의 세션 관리자 사용
)
print(f"agent '{runner.agent.name}'에 대한 Runner가 생성되었습니다.")
```

---

**4\. Agent와 상호작용**

agent에게 메시지를 보내고 응답을 받는 방법이 필요합니다. LLM 호출과 도구 실행은 시간이 걸릴 수 있으므로 ADK의 `Runner`는 비동기적으로 작동합니다.

다음을 수행하는 `async` 헬퍼 함수(`call_agent_async`)를 정의하겠습니다:

1. 사용자 쿼리 문자열을 받습니다.  
2. 이를 ADK `Content` 형식으로 패키징합니다.  
3. 사용자/세션 컨텍스트와 새 메시지를 제공하여 `runner.run_async`를 호출합니다.  
4. runner가 생성하는 **이벤트**를 반복합니다. 이벤트는 agent의 실행 단계를 나타냅니다 (예: 도구 호출 요청, 도구 결과 수신, 중간 LLM 사고, 최종 응답).  
5. `event.is_final_response()`를 사용하여 **최종 응답** 이벤트를 식별하고 출력합니다.

**왜 `async`인가요?** LLM과 잠재적으로 도구(외부 API와 같은)와의 상호작용은 I/O 바운드 작업입니다. `asyncio`를 사용하면 실행을 차단하지 않고 이러한 작업을 효율적으로 처리할 수 있습니다.


```python
# @title Agent 상호작용 함수 정의

from google.genai import types # 메시지 Content/Parts 생성을 위해

async def call_agent_async(query: str, runner, user_id, session_id):
  """agent에게 쿼리를 보내고 최종 응답을 출력합니다."""
  print(f"\n>>> 사용자 쿼리: {query}")

  # 사용자의 메시지를 ADK 형식으로 준비
  content = types.Content(role='user', parts=[types.Part(text=query)])

  final_response_text = "Agent가 최종 응답을 생성하지 않았습니다." # 기본값

  # 핵심 개념: run_async는 agent 로직을 실행하고 이벤트를 생성합니다.
  # 최종 답변을 찾기 위해 이벤트를 반복합니다.
  async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=content):
      # 실행 중 *모든* 이벤트를 보려면 아래 줄의 주석을 해제할 수 있습니다
      # print(f"  [Event] Author: {event.author}, Type: {type(event).__name__}, Final: {event.is_final_response()}, Content: {event.content}")

      # 핵심 개념: is_final_response()는 턴의 결론 메시지를 표시합니다.
      if event.is_final_response():
          if event.content and event.content.parts:
             # 첫 번째 부분에 텍스트 응답이 있다고 가정
             final_response_text = event.content.parts[0].text
          elif event.actions and event.actions.escalate: # 잠재적 오류/에스컬레이션 처리
             final_response_text = f"Agent 에스컬레이션: {event.error_message or '구체적인 메시지 없음.'}"
          # 필요한 경우 여기에 더 많은 검사 추가 (예: 특정 오류 코드)
          break # 최종 응답을 찾으면 이벤트 처리 중단

  print(f"<<< Agent 응답: {final_response_text}")
```

---

**5\. 대화 실행**

마지막으로 agent에게 몇 가지 쿼리를 보내서 설정을 테스트해봅시다. `async` 호출을 메인 `async` 함수로 감싸고 `await`를 사용하여 실행합니다.

출력을 관찰하세요:

* 사용자 쿼리를 보세요.  
* agent가 도구를 사용할 때 `--- Tool: get_weather called... ---` 로그를 확인하세요.  
* 날씨 데이터를 사용할 수 없는 경우(파리의 경우)를 포함하여 agent의 최종 응답을 관찰하세요.


```python
# @title 초기 대화 실행

# 상호작용 헬퍼를 기다리기 위해 async 함수가 필요합니다
async def run_conversation():
    await call_agent_async("런던의 날씨는 어떤가요?",
                                       runner=runner,
                                       user_id=USER_ID,
                                       session_id=SESSION_ID)

    await call_agent_async("파리는 어떤가요?",
                                       runner=runner,
                                       user_id=USER_ID,
                                       session_id=SESSION_ID) # 도구의 오류 메시지 예상

    await call_agent_async("뉴욕의 날씨를 알려주세요",
                                       runner=runner,
                                       user_id=USER_ID,
                                       session_id=SESSION_ID)

# async 컨텍스트에서 await를 사용하여 대화 실행 (Colab/Jupyter와 같은)
await run_conversation()

# --- 또는 ---

# 표준 Python 스크립트(.py 파일)로 실행하는 경우 다음 줄의 주석을 해제하세요:
# import asyncio
# if __name__ == "__main__":
#     try:
#         asyncio.run(run_conversation())
#     except Exception as e:
#         print(f"오류 발생: {e}")
```

---

축하합니다! 첫 번째 ADK agent를 성공적으로 구축하고 상호작용했습니다. 사용자의 요청을 이해하고, 정보를 찾기 위해 도구를 사용하며, 도구의 결과에 따라 적절히 응답합니다.

다음 단계에서는 이 agent를 구동하는 기본 언어 모델을 쉽게 전환하는 방법을 탐구하겠습니다.

## Step 2: LiteLLM을 통한 Multi-Model 지원 [선택사항]

Step 1에서 특정 Gemini 모델로 구동되는 기능적인 Weather Agent를 구축했습니다. 효과적이지만, 실제 애플리케이션은 종종 *다른* Large Language Model(LLM)을 사용할 수 있는 유연성의 이점을 얻습니다. 왜 그럴까요?

*   **성능:** 일부 모델은 특정 작업(예: 코딩, 추론, 창작 글쓰기)에서 뛰어납니다.
*   **비용:** 다른 모델은 다양한 가격대를 가지고 있습니다.
*   **능력:** 모델은 다양한 기능, 컨텍스트 창 크기 및 파인튜닝 옵션을 제공합니다.
*   **가용성/중복성:** 대안을 가지면 한 제공업체에 문제가 발생해도 애플리케이션이 계속 작동할 수 있습니다.

ADK는 [**LiteLLM**](https://github.com/BerriAI/litellm) 라이브러리와의 통합을 통해 모델 간 전환을 원활하게 만듭니다. LiteLLM은 100개 이상의 다양한 LLM에 대한 일관된 인터페이스 역할을 합니다.

**이 단계에서 다음을 수행합니다:**

1.  `LiteLlm` 래퍼를 사용하여 OpenAI(GPT) 및 Anthropic(Claude)와 같은 제공업체의 모델을 사용하도록 ADK `Agent`를 구성하는 방법을 배웁니다.
2.  각각 다른 LLM으로 백업되는 Weather Agent 인스턴스를 정의, 구성(자체 세션과 runner 포함)하고 즉시 테스트합니다.
3.  동일한 기본 도구를 사용하더라도 응답의 잠재적 변화를 관찰하기 위해 이러한 다른 agent들과 상호작용합니다.

---

**1\. `LiteLlm` Import**

초기 설정(Step 0) 중에 이것을 import했지만, 다중 모델 지원을 위한 핵심 구성 요소입니다:


```python
# @title 1. LiteLlm Import
from google.adk.models.lite_llm import LiteLlm
```

**2\. 다중 모델 Agent 정의 및 테스트**

모델 이름 문자열만 전달하는 대신(Google의 Gemini 모델에 기본값), 원하는 모델 식별자 문자열을 `LiteLlm` 클래스 내에서 래핑합니다.

*   **핵심 개념: `LiteLlm` 래퍼:** `LiteLlm(model="provider/model_name")` 구문은 ADK에게 이 agent에 대한 요청을 지정된 모델 제공업체로 LiteLLM 라이브러리를 통해 라우팅하도록 지시합니다.

Step 0에서 OpenAI와 Anthropic에 필요한 API 키를 구성했는지 확인하세요. 각 agent 설정 직후에 즉시 상호작용하기 위해 `call_agent_async` 함수(이전에 정의됨, 이제 `runner`, `user_id`, `session_id`를 받음)를 사용하겠습니다.

아래의 각 블록은 다음을 수행합니다:

*   특정 LiteLLM 모델(`MODEL_GPT_4O` 또는 `MODEL_CLAUDE_SONNET`)을 사용하여 agent를 정의합니다.
*   해당 agent의 테스트 실행을 위해 *새로운 별도의* `InMemorySessionService`와 세션을 생성합니다. 이는 이 데모를 위해 대화 기록을 격리합니다.
*   특정 agent와 세션 서비스에 대해 구성된 `Runner`를 생성합니다.
*   즉시 `call_agent_async`를 호출하여 쿼리를 보내고 agent를 테스트합니다.

**모범 사례:** 모델 이름에 상수를 사용하세요(Step 0에서 정의된 `MODEL_GPT_4O`, `MODEL_CLAUDE_SONNET`과 같은). 오타를 피하고 코드를 더 쉽게 관리할 수 있습니다.

**오류 처리:** agent 정의를 `try...except` 블록으로 감쌉니다. 특정 제공업체의 API 키가 누락되었거나 유효하지 않은 경우 전체 코드 셀이 실패하는 것을 방지하여 튜토리얼이 *구성된* 모델로 진행할 수 있게 합니다.

먼저 OpenAI의 GPT-4o를 사용하는 agent를 생성하고 테스트해봅시다.


```python
# @title GPT Agent 정의 및 테스트

# Step 1의 'get_weather' 함수가 환경에 정의되어 있는지 확인하세요.
# 이전에 정의된 'call_agent_async'가 정의되어 있는지 확인하세요.

# --- GPT-4o를 사용하는 Agent ---
weather_agent_gpt = None # None으로 초기화
runner_gpt = None      # runner를 None으로 초기화

try:
    weather_agent_gpt = Agent(
        name="weather_agent_gpt",
        # 핵심 변경: LiteLLM 모델 식별자를 래핑
        model=LiteLlm(model=MODEL_GPT_4O),
        description="날씨 정보를 제공합니다 (GPT-4o 사용).",
        instruction="당신은 GPT-4o로 구동되는 도움이 되는 날씨 assistant입니다. "
                    "도시 날씨 요청에 대해 'get_weather' 도구를 사용하세요. "
                    "도구의 출력 상태를 기반으로 성공적인 보고서나 정중한 오류 메시지를 명확하게 제시하세요.",
        tools=[get_weather], # 동일한 도구 재사용
    )
    print(f"Agent '{weather_agent_gpt.name}'이 모델 '{MODEL_GPT_4O}'을 사용하여 생성되었습니다.")

    # InMemorySessionService는 이 튜토리얼을 위한 간단한 비지속적 저장소입니다.
    session_service_gpt = InMemorySessionService() # 전용 서비스 생성

    # 상호작용 컨텍스트를 식별하기 위한 상수 정의
    APP_NAME_GPT = "weather_tutorial_app_gpt" # 이 테스트를 위한 고유 앱 이름
    USER_ID_GPT = "user_1_gpt"
    SESSION_ID_GPT = "session_001_gpt" # 단순함을 위해 고정 ID 사용

    # 대화가 일어날 특정 세션 생성
    session_gpt = await session_service_gpt.create_session(
        app_name=APP_NAME_GPT,
        user_id=USER_ID_GPT,
        session_id=SESSION_ID_GPT
    )
    print(f"세션 생성됨: App='{APP_NAME_GPT}', User='{USER_ID_GPT}', Session='{SESSION_ID_GPT}'")

    # 이 agent와 세션 서비스에 특화된 runner 생성
    runner_gpt = Runner(
        agent=weather_agent_gpt,
        app_name=APP_NAME_GPT,       # 특정 앱 이름 사용
        session_service=session_service_gpt # 특정 세션 서비스 사용
        )
    print(f"agent '{runner_gpt.agent.name}'에 대한 Runner가 생성되었습니다.")

    # --- GPT Agent 테스트 ---
    print("\n--- GPT Agent 테스트 ---")
    # call_agent_async가 올바른 runner, user_id, session_id를 사용하는지 확인
    await call_agent_async(query = "도쿄의 날씨는 어떤가요?",
                           runner=runner_gpt,
                           user_id=USER_ID_GPT,
                           session_id=SESSION_ID_GPT)
    # --- 또는 ---

    # 표준 Python 스크립트(.py 파일)로 실행하는 경우 다음 줄의 주석을 해제하세요:
    # import asyncio
    # if __name__ == "__main__":
    #     try:
    #         asyncio.run(call_agent_async(query = "도쿄의 날씨는 어떤가요?",
    #                      runner=runner_gpt,
    #                       user_id=USER_ID_GPT,
    #                       session_id=SESSION_ID_GPT)
    #     except Exception as e:
    #         print(f"오류 발생: {e}")

except Exception as e:
    print(f"❌ GPT agent '{MODEL_GPT_4O}'을 생성하거나 실행할 수 없습니다. API 키와 모델 이름을 확인하세요. 오류: {e}")

```

다음으로 Anthropic의 Claude Sonnet에 대해서도 동일하게 수행하겠습니다.


```python
# @title Claude Agent 정의 및 테스트

# Step 1의 'get_weather' 함수가 환경에 정의되어 있는지 확인하세요.
# 이전에 정의된 'call_agent_async'가 정의되어 있는지 확인하세요.

# --- Claude Sonnet을 사용하는 Agent ---
weather_agent_claude = None # None으로 초기화
runner_claude = None      # runner를 None으로 초기화

try:
    weather_agent_claude = Agent(
        name="weather_agent_claude",
        # 핵심 변경: LiteLLM 모델 식별자를 래핑
        model=LiteLlm(model=MODEL_CLAUDE_SONNET),
        description="날씨 정보를 제공합니다 (Claude Sonnet 사용).",
        instruction="당신은 Claude Sonnet으로 구동되는 도움이 되는 날씨 assistant입니다. "
                    "도시 날씨 요청에 대해 'get_weather' 도구를 사용하세요. "
                    "도구의 딕셔너리 출력('status', 'report'/'error_message')을 분석하세요. "
                    "성공적인 보고서나 정중한 오류 메시지를 명확하게 제시하세요.",
        tools=[get_weather], # 동일한 도구 재사용
    )
    print(f"Agent '{weather_agent_claude.name}'이 모델 '{MODEL_CLAUDE_SONNET}'을 사용하여 생성되었습니다.")

    # InMemorySessionService는 이 튜토리얼을 위한 간단한 비지속적 저장소입니다.
    session_service_claude = InMemorySessionService() # 전용 서비스 생성

    # 상호작용 컨텍스트를 식별하기 위한 상수 정의
    APP_NAME_CLAUDE = "weather_tutorial_app_claude" # 고유 앱 이름
    USER_ID_CLAUDE = "user_1_claude"
    SESSION_ID_CLAUDE = "session_001_claude" # 단순함을 위해 고정 ID 사용

    # 대화가 일어날 특정 세션 생성
    session_claude = await session_service_claude.create_session(
        app_name=APP_NAME_CLAUDE,
        user_id=USER_ID_CLAUDE,
        session_id=SESSION_ID_CLAUDE
    )
    print(f"세션 생성됨: App='{APP_NAME_CLAUDE}', User='{USER_ID_CLAUDE}', Session='{SESSION_ID_CLAUDE}'")

    # 이 agent와 세션 서비스에 특화된 runner 생성
    runner_claude = Runner(
        agent=weather_agent_claude,
        app_name=APP_NAME_CLAUDE,       # 특정 앱 이름 사용
        session_service=session_service_claude # 특정 세션 서비스 사용
        )
    print(f"agent '{runner_claude.agent.name}'에 대한 Runner가 생성되었습니다.")

    # --- Claude Agent 테스트 ---
    print("\n--- Claude Agent 테스트 ---")
    # call_agent_async가 올바른 runner, user_id, session_id를 사용하는지 확인
    await call_agent_async(query = "런던의 날씨를 알려주세요.",
                           runner=runner_claude,
                           user_id=USER_ID_CLAUDE,
                           session_id=SESSION_ID_CLAUDE)

    # --- 또는 ---

    # 표준 Python 스크립트(.py 파일)로 실행하는 경우 다음 줄의 주석을 해제하세요:
    # import asyncio
    # if __name__ == "__main__":
    #     try:
    #         asyncio.run(call_agent_async(query = "런던의 날씨를 알려주세요.",
    #                      runner=runner_claude,
    #                       user_id=USER_ID_CLAUDE,
    #                       session_id=SESSION_ID_CLAUDE)
    #     except Exception as e:
    #         print(f"오류 발생: {e}")


except Exception as e:
    print(f"❌ Claude agent '{MODEL_CLAUDE_SONNET}'을 생성하거나 실행할 수 없습니다. API 키와 모델 이름을 확인하세요. 오류: {e}")
```

두 코드 블록의 출력을 주의 깊게 관찰하세요. 다음을 볼 수 있어야 합니다:

1.  각 agent(`weather_agent_gpt`, `weather_agent_claude`)가 성공적으로 생성됩니다 (API 키가 유효한 경우).
2.  각각에 대해 전용 세션과 runner가 설정됩니다.
3.  각 agent가 쿼리를 처리할 때 `get_weather` 도구를 사용해야 한다고 올바르게 식별합니다 (`--- Tool: get_weather called... ---` 로그를 볼 수 있음).
4.  *기본 도구 로직*은 동일하게 유지되며 항상 모의 데이터를 반환합니다.
5.  그러나 각 agent가 생성하는 **최종 텍스트 응답**은 표현, 톤 또는 형식에서 약간 다를 수 있습니다. 이는 instruction 프롬프트가 다른 LLM(GPT-4o vs. Claude Sonnet)에 의해 해석되고 실행되기 때문입니다.

이 단계는 ADK + LiteLLM이 제공하는 힘과 유연성을 보여줍니다. 핵심 애플리케이션 로직(도구, 기본 agent 구조)을 일관되게 유지하면서 다양한 LLM을 사용하여 agent를 쉽게 실험하고 배포할 수 있습니다.

다음 단계에서는 단일 agent를 넘어서 agent가 서로에게 작업을 위임할 수 있는 작은 팀을 구축하겠습니다!

---

## Step 3: Agent 팀 구축 - 인사말 및 작별 인사를 위한 위임

Step 1과 2에서 날씨 조회에만 집중하는 단일 agent를 구축하고 실험했습니다. 특정 작업에 효과적이지만, 실제 애플리케이션은 종종 더 다양한 사용자 상호작용을 처리하는 것을 포함합니다. 단일 날씨 agent에 더 많은 도구와 복잡한 지시사항을 계속 추가할 수 있지만, 이는 빠르게 관리하기 어렵고 덜 효율적이 될 수 있습니다.

더 강력한 접근 방식은 **Agent 팀**을 구축하는 것입니다. 이는 다음을 포함합니다:

1. 각각 특정 기능(예: 날씨용 하나, 인사말용 하나, 계산용 하나)을 위해 설계된 여러 **전문화된 agent**를 생성합니다.  
2. 초기 사용자 요청을 받는 **root agent**(또는 조율자)를 지정합니다.  
3. 사용자의 의도에 따라 요청을 가장 적절한 전문화된 sub-agent에게 **위임**할 수 있도록 root agent를 활성화합니다.

**Agent 팀을 구축하는 이유는?**

* **모듈성:** 개별 agent를 개발, 테스트 및 유지하기가 더 쉽습니다.  
* **전문화:** 각 agent는 특정 작업에 대해 세밀하게 조정될 수 있습니다(지시사항, 모델 선택).  
* **확장성:** 새 agent를 추가하여 새로운 기능을 추가하는 것이 더 간단합니다.  
* **효율성:** 간단한 작업(인사말과 같은)에 대해 잠재적으로 더 간단하고 저렴한 모델을 사용할 수 있게 합니다.

**이 단계에서 다음을 수행합니다:**

1. 인사말(`say_hello`) 및 작별 인사(`say_goodbye`) 처리를 위한 간단한 도구를 정의합니다.  
2. 두 개의 새로운 전문화된 sub-agent를 생성합니다: `greeting_agent`와 `farewell_agent`.  
3. 우리의 메인 날씨 agent(`weather_agent_v2`)를 **root agent**로 작동하도록 업데이트합니다.  
4. sub-agent와 함께 root agent를 구성하여 **자동 위임**을 활성화합니다.  
5. root agent에게 다양한 유형의 요청을 보내서 위임 흐름을 테스트합니다.

---

**1\. Sub-Agent용 도구 정의**

먼저 새로운 전문 agent를 위한 간단한 Python 함수를 생성하겠습니다. 명확한 docstring이 이를 사용할 agent에게 중요하다는 것을 기억하세요.


```python
# @title 인사말 및 작별 인사 Agent용 도구 정의
from typing import Optional # Optional을 import하는지 확인

# 이 단계를 독립적으로 실행하는 경우 Step 1의 'get_weather'가 사용 가능한지 확인하세요.
# def get_weather(city: str) -> dict: ... (Step 1에서)

def say_hello(name: Optional[str] = None) -> str:
    """간단한 인사말을 제공합니다. 이름이 제공되면 사용됩니다.

    Args:
        name (str, optional): 인사할 사람의 이름. 제공되지 않으면 일반적인 인사말을 사용합니다.

    Returns:
        str: 친근한 인사말 메시지.
    """
    if name:
        greeting = f"안녕하세요, {name}님!"
        print(f"--- Tool: say_hello가 이름과 함께 호출됨: {name} ---")
    else:
        greeting = "안녕하세요!" # 이름이 None이거나 명시적으로 전달되지 않은 경우 기본 인사말
        print(f"--- Tool: say_hello가 특정 이름 없이 호출됨 (name_arg_value: {name}) ---")
    return greeting

def say_goodbye() -> str:
    """대화를 마무리하기 위한 간단한 작별 인사 메시지를 제공합니다."""
    print(f"--- Tool: say_goodbye 호출됨 ---")
    return "안녕히 가세요! 좋은 하루 되세요."

print("인사말 및 작별 인사 도구가 정의되었습니다.")

# 선택적 자체 테스트
print(say_hello("Alice"))
print(say_hello()) # 인수 없이 테스트 (기본 "안녕하세요!" 사용해야 함)
print(say_hello(name=None)) # 이름을 명시적으로 None으로 테스트 (기본 "안녕하세요!" 사용해야 함)
```

---

**2\. Sub-Agent 정의 (인사말 및 작별 인사)**

이제 우리의 전문가들을 위한 `Agent` 인스턴스를 생성합니다. 그들의 매우 집중된 `instruction`과, 중요한 것은 명확한 `description`을 주목하세요. `description`은 *root agent*가 *언제* 이 sub-agent에게 작업을 위임할지 결정하는 데 사용하는 주요 정보입니다.

**모범 사례:** Sub-agent `description` 필드는 특정 기능을 정확하고 간결하게 요약해야 합니다. 효과적인 자동 위임에 중요합니다.

**모범 사례:** Sub-agent `instruction` 필드는 제한된 범위에 맞게 조정되어야 하며, 정확히 무엇을 해야 하고 *하지 말아야* 하는지(예: "당신의 *유일한* 작업은...") 알려줍니다.


```python
# @title 인사말 및 작별 인사 Sub-Agent 정의

# Gemini 외의 모델을 사용하려면 LiteLlm이 import되고 API 키가 설정되었는지 확인하세요 (Step 0/2에서)
# from google.adk.models.lite_llm import LiteLlm
# MODEL_GPT_4O, MODEL_CLAUDE_SONNET 등이 정의되어야 함
# 또는 계속 사용: model = MODEL_GEMINI_2_0_FLASH

# --- 인사말 Agent ---
greeting_agent = None
try:
    greeting_agent = Agent(
        # 간단한 작업에 대해 잠재적으로 다른/더 저렴한 모델 사용
        model = MODEL_GEMINI_2_0_FLASH,
        # model=LiteLlm(model=MODEL_GPT_4O), # 다른 모델로 실험하고 싶다면
        name="greeting_agent",
        instruction="당신은 인사말 Agent입니다. 당신의 유일한 작업은 사용자에게 친근한 인사말을 제공하는 것입니다. "
                    "인사말을 생성하기 위해 'say_hello' 도구를 사용하세요. "
                    "사용자가 이름을 제공하면 도구에 전달해야 합니다. "
                    "다른 대화나 작업에 참여하지 마세요.",
        description="'say_hello' 도구를 사용하여 간단한 인사말과 안녕을 처리합니다.", # 위임에 중요
        tools=[say_hello],
    )
    print(f"✅ Agent '{greeting_agent.name}'이 모델 '{greeting_agent.model}'을 사용하여 생성되었습니다.")
except Exception as e:
    print(f"❌ 인사말 agent를 생성할 수 없습니다. API 키를 확인하세요 ({greeting_agent.model}). 오류: {e}")

# --- 작별 인사 Agent ---
farewell_agent = None
try:
    farewell_agent = Agent(
        # 동일하거나 다른 모델 사용 가능
        model = MODEL_GEMINI_2_0_FLASH,
        # model=LiteLlm(model=MODEL_GPT_4O), # 다른 모델로 실험하고 싶다면
        name="farewell_agent",
        instruction="당신은 작별 인사 Agent입니다. 당신의 유일한 작업은 정중한 작별 인사 메시지를 제공하는 것입니다. "
                    "사용자가 떠나거나 대화를 끝내려고 할 때 (예: '안녕', '작별', '고마워 안녕', '또 봐'와 같은 단어 사용) "
                    "'say_goodbye' 도구를 사용하세요. "
                    "다른 작업을 수행하지 마세요.",
        description="'say_goodbye' 도구를 사용하여 간단한 작별 인사와 안녕을 처리합니다.", # 위임에 중요
        tools=[say_goodbye],
    )
    print(f"✅ Agent '{farewell_agent.name}'이 모델 '{farewell_agent.model}'을 사용하여 생성되었습니다.")
except Exception as e:
    print(f"❌ 작별 인사 agent를 생성할 수 없습니다. API 키를 확인하세요 ({farewell_agent.model}). 오류: {e}")
```

---

**3\. Sub-Agent와 함께 Root Agent 정의 (Weather Agent v2)**

이제 우리의 `weather_agent`를 업그레이드합니다. 주요 변경사항은:

* `sub_agents` 매개변수 추가: 방금 생성한 `greeting_agent`와 `farewell_agent` 인스턴스를 포함하는 목록을 전달합니다.  
* `instruction` 업데이트: root agent에게 *sub-agent에 대해* 그리고 *언제* 작업을 위임해야 하는지 명시적으로 알려줍니다.

**핵심 개념: 자동 위임 (Auto Flow)** `sub_agents` 목록을 제공함으로써 ADK는 자동 위임을 활성화합니다. root agent가 사용자 쿼리를 받으면, 그 LLM은 자신의 지시사항과 도구뿐만 아니라 각 sub-agent의 `description`도 고려합니다. LLM이 쿼리가 sub-agent의 설명된 기능(예: "간단한 인사말 처리")과 더 잘 맞는다고 판단하면, 해당 턴에 대한 제어를 해당 sub-agent로 *전송*하는 특별한 내부 액션을 자동으로 생성합니다. sub-agent는 그런 다음 자신의 모델, 지시사항, 도구를 사용하여 쿼리를 처리합니다.

**모범 사례:** root agent의 지시사항이 위임 결정을 명확하게 안내하는지 확인하세요. 이름으로 sub-agent를 언급하고 위임이 발생해야 하는 조건을 설명하세요.


```python
# @title Sub-Agent와 함께 Root Agent 정의

# sub-agent가 성공적으로 생성되었는지 root agent를 정의하기 전에 확인하세요.
# 또한 원래 'get_weather' 도구가 정의되어 있는지 확인하세요.
root_agent = None
runner_root = None # runner 초기화

if greeting_agent and farewell_agent and 'get_weather' in globals():
    # 조율을 위해 능력 있는 Gemini 모델을 사용하겠습니다
    root_agent_model = MODEL_GEMINI_2_0_FLASH

    weather_agent_team = Agent(
        name="weather_agent_v2", # 새로운 버전 이름
        model=root_agent_model,
        description="메인 조율 agent. 날씨 요청을 처리하고 인사말/작별 인사를 전문가에게 위임합니다.",
        instruction="당신은 팀을 조율하는 메인 Weather Agent입니다. 당신의 주요 책임은 날씨 정보를 제공하는 것입니다. "
                    "특정 날씨 요청(예: '런던 날씨')에 대해서만 'get_weather' 도구를 사용하세요. "
                    "당신은 전문화된 sub-agent를 가지고 있습니다: "
                    "1. 'greeting_agent': '안녕', '안녕하세요'와 같은 간단한 인사말을 처리합니다. 이것들을 위해 위임하세요. "
                    "2. 'farewell_agent': '안녕', '또 봐'와 같은 간단한 작별 인사를 처리합니다. 이것들을 위해 위임하세요. "
                    "사용자의 쿼리를 분석하세요. 인사말이면 'greeting_agent'에게 위임하세요. 작별 인사면 'farewell_agent'에게 위임하세요. "
                    "날씨 요청이면 'get_weather'를 사용하여 직접 처리하세요. "
                    "다른 것은 적절히 응답하거나 처리할 수 없다고 말하세요.",
        tools=[get_weather], # 핵심 작업을 위해 root agent는 여전히 날씨 도구가 필요
        # 핵심 변경: 여기서 sub-agent를 연결하세요!
        sub_agents=[greeting_agent, farewell_agent]
    )
    print(f"✅ Root Agent '{weather_agent_team.name}'이 모델 '{root_agent_model}'과 sub-agent: {[sa.name for sa in weather_agent_team.sub_agents]}로 생성되었습니다.")

else:
    print("❌ 하나 이상의 sub-agent가 초기화에 실패했거나 'get_weather' 도구가 누락되어 root agent를 생성할 수 없습니다.")
    if not greeting_agent: print(" - 인사말 Agent가 누락되었습니다.")
    if not farewell_agent: print(" - 작별 인사 Agent가 누락되었습니다.")
    if 'get_weather' not in globals(): print(" - get_weather 함수가 누락되었습니다.")


```

---

**4\. Agent 팀과 상호작용**

이제 전문화된 sub-agent와 함께 root agent(`weather_agent_team` - *참고: 이전 코드 블록에서 정의된 변수 이름과 일치하는지 확인하세요, 아마도 `# @title Sub-Agent와 함께 Root Agent 정의`에서 `root_agent`로 명명되었을 것입니다*)를 정의했으므로 위임 메커니즘을 테스트해봅시다.

다음 코드 블록은 다음을 수행합니다:

1.  `async` 함수 `run_team_conversation`을 정의합니다.
2.  이 함수 내에서 이 테스트 실행을 위해 *새로운 전용* `InMemorySessionService`와 특정 세션(`session_001_agent_team`)을 생성합니다. 이는 팀 역학을 테스트하기 위해 대화 기록을 격리합니다.
3.  우리의 `weather_agent_team`(root agent)과 전용 세션 서비스를 사용하도록 구성된 `Runner`(`runner_agent_team`)를 생성합니다.
4.  업데이트된 `call_agent_async` 함수를 사용하여 `runner_agent_team`에게 다양한 유형의 쿼리(인사말, 날씨 요청, 작별 인사)를 보냅니다. 이 특정 테스트를 위해 runner, 사용자 ID, 세션 ID를 명시적으로 전달합니다.
5.  즉시 `run_team_conversation` 함수를 실행합니다.

다음 흐름을 예상합니다:

1.  "안녕하세요!" 쿼리가 `runner_agent_team`으로 갑니다.
2.  root agent(`weather_agent_team`)가 이를 받고, 지시사항과 `greeting_agent`의 설명을 기반으로 작업을 위임합니다.
3.  `greeting_agent`가 쿼리를 처리하고, `say_hello` 도구를 호출하고 응답을 생성합니다.
4.  "뉴욕의 날씨는 어떤가요?" 쿼리는 위임되지 않고 root agent가 `get_weather` 도구를 사용하여 직접 처리합니다.
5.  "고마워, 안녕!" 쿼리는 `farewell_agent`에게 위임되며, `say_goodbye` 도구를 사용합니다.




```python
# @title Agent 팀과 상호작용
import asyncio # asyncio가 import되었는지 확인

# 이전 셀에서 root agent (예: 'weather_agent_team' 또는 'root_agent')가 정의되어 있는지 확인하세요.
# call_agent_async 함수가 정의되어 있는지 확인하세요.

# root agent 변수가 존재하는지 대화 함수를 정의하기 전에 확인
root_agent_var_name = 'root_agent' # Step 3 가이드의 기본 이름
if 'weather_agent_team' in globals(): # 사용자가 이 이름을 사용했는지 확인
    root_agent_var_name = 'weather_agent_team'
elif 'root_agent' not in globals():
    print("⚠️ Root agent ('root_agent' 또는 'weather_agent_team')를 찾을 수 없습니다. run_team_conversation을 정의할 수 없습니다.")
    # 코드 블록이 어쨌든 실행되는 경우 NameError를 방지하기 위해 더미 값 할당
    root_agent = None # 또는 실행을 방지하기 위해 플래그 설정

# root agent가 존재하는 경우에만 정의하고 실행
if root_agent_var_name in globals() and globals()[root_agent_var_name]:
    # 대화 로직을 위한 메인 async 함수를 정의합니다.
    # 이 함수 내부의 'await' 키워드는 async 작업에 필요합니다.
    async def run_team_conversation():
        print("\n--- Agent 팀 위임 테스트 ---")
        session_service = InMemorySessionService()
        APP_NAME = "weather_tutorial_agent_team"
        USER_ID = "user_1_agent_team"
        SESSION_ID = "session_001_agent_team"
        session = await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
        )
        print(f"세션 생성됨: App='{APP_NAME}', User='{USER_ID}', Session='{SESSION_ID}'")

        actual_root_agent = globals()[root_agent_var_name]
        runner_agent_team = Runner( # 또는 InMemoryRunner 사용
            agent=actual_root_agent,
            app_name=APP_NAME,
            session_service=session_service
        )
        print(f"agent '{actual_root_agent.name}'에 대한 Runner가 생성되었습니다.")

        # --- await를 사용한 상호작용 (async def 내에서 올바름) ---
        await call_agent_async(query = "안녕하세요!",
                               runner=runner_agent_team,
                               user_id=USER_ID,
                               session_id=SESSION_ID)
        await call_agent_async(query = "뉴욕의 날씨는 어떤가요?",
                               runner=runner_agent_team,
                               user_id=USER_ID,
                               session_id=SESSION_ID)
        await call_agent_async(query = "고마워, 안녕!",
                               runner=runner_agent_team,
                               user_id=USER_ID,
                               session_id=SESSION_ID)

    # --- `run_team_conversation` async 함수 실행 ---
    # 환경에 따라 아래 방법 중 하나를 선택하세요.
    # 참고: 사용된 모델에 대한 API 키가 필요할 수 있습니다!

    # 방법 1: 직접 await (Notebook/Async REPL용 기본값)
    # 환경이 최상위 await를 지원하는 경우 (Colab/Jupyter notebook과 같은),
    # 이벤트 루프가 이미 실행 중이므로 함수를 직접 await할 수 있습니다.
    print("'await'를 사용한 실행 시도 (notebook용 기본값)...")
    await run_team_conversation()

    # 방법 2: asyncio.run (표준 Python 스크립트 [.py]용)
    # 터미널에서 이 코드를 표준 Python 스크립트로 실행하는 경우,
    # 스크립트 컨텍스트는 동기적입니다. async 함수를 실행하기 위해
    # 이벤트 루프를 생성하고 관리하려면 `asyncio.run()`이 필요합니다.
    # 이 방법을 사용하려면:
    # 1. 위의 `await run_team_conversation()` 줄을 주석 처리하세요.
    # 2. 다음 블록의 주석을 해제하세요:
    """
    import asyncio
    if __name__ == "__main__": # 스크립트가 직접 실행될 때만 실행되도록 보장
        print("'asyncio.run()'을 사용한 실행 (표준 Python 스크립트용)...")
        try:
            # 이벤트 루프를 생성하고, async 함수를 실행하고, 루프를 닫습니다.
            asyncio.run(run_team_conversation())
        except Exception as e:
            print(f"오류 발생: {e}")
    """

else:
    # 이전에 root agent 변수를 찾지 못한 경우 이 메시지가 출력됩니다
    print("\n⚠️ 이전 단계에서 root agent가 성공적으로 정의되지 않았으므로 agent 팀 대화 실행을 건너뜁니다.")
```

---

출력 로그, 특히 `--- Tool: ... called ---` 메시지를 자세히 살펴보세요. 다음을 관찰해야 합니다:

*   "안녕하세요!"의 경우 `say_hello` 도구가 호출되었습니다 (`greeting_agent`가 처리했음을 나타냄).
*   "뉴욕의 날씨는 어떤가요?"의 경우 `get_weather` 도구가 호출되었습니다 (root agent가 처리했음을 나타냄).
*   "고마워, 안녕!"의 경우 `say_goodbye` 도구가 호출되었습니다 (`farewell_agent`가 처리했음을 나타냄).

이는 성공적인 **자동 위임**을 확인합니다! root agent는 지시사항과 `sub_agents`의 `description`에 의해 안내되어 사용자 요청을 팀 내에서 가장 적절한 전문 agent로 올바르게 라우팅했습니다.

이제 여러 협업 agent로 애플리케이션을 구조화했습니다. 이 모듈식 설계는 더 복잡하고 능력 있는 agent 시스템을 구축하는 데 기본적입니다. 다음 단계에서는 session state를 사용하여 agent에게 턴에 걸쳐 정보를 기억할 수 있는 능력을 제공하겠습니다.

## Step 4: Session State를 통한 메모리 및 개인화 추가

지금까지 우리의 agent 팀은 위임을 통해 다양한 작업을 처리할 수 있지만, 각 상호작용은 새로 시작됩니다 – agent는 세션 내에서 과거 대화나 사용자 선호도를 기억하지 못합니다. 더 정교하고 맥락을 인식하는 경험을 만들기 위해 agent는 **메모리**가 필요합니다. ADK는 **Session State**를 통해 이를 제공합니다.

**Session State란 무엇인가요?**

* 특정 사용자 세션(`APP_NAME`, `USER_ID`, `SESSION_ID`로 식별)에 연결된 Python 딕셔너리(`session.state`)입니다.  
* 해당 세션 내에서 *여러 대화 턴에 걸쳐* 정보를 지속시킵니다.  
* Agent와 도구는 이 상태를 읽고 쓸 수 있어 세부사항을 기억하고, 동작을 적응시키고, 응답을 개인화할 수 있습니다.

**Agent가 상태와 상호작용하는 방법:**

1. **`ToolContext` (주요 방법):** 도구는 `ToolContext` 객체를 받을 수 있습니다 (마지막 인수로 선언된 경우 ADK가 자동으로 제공). 이 객체는 `tool_context.state`를 통해 세션 상태에 직접 액세스할 수 있게 하여 도구가 실행 *중에* 선호도를 읽거나 결과를 저장할 수 있게 합니다.  
2. **`output_key` (Agent 응답 자동 저장):** `Agent`는 `output_key="your_key"`로 구성될 수 있습니다. ADK는 그런 다음 턴에 대한 agent의 최종 텍스트 응답을 `session.state["your_key"]`에 자동으로 저장합니다.

**이 단계에서 우리는 Weather Bot 팀을 다음과 같이 향상시킵니다:**

1. 상태를 격리하여 시연하기 위해 **새로운** `InMemorySessionService`를 사용합니다.  
2. 사용자 선호도 `temperature_unit`로 세션 상태를 초기화합니다.  
3. `ToolContext`를 통해 이 선호도를 읽고 출력 형식(Celsius/Fahrenheit)을 조정하는 날씨 도구의 상태 인식 버전(`get_weather_stateful`)을 생성합니다.  
4. 이 상태 인식 도구를 사용하도록 root agent를 업데이트하고 `output_key`로 구성하여 최종 날씨 보고서를 세션 상태에 자동으로 저장합니다.  
5. 초기 상태가 도구에 어떻게 영향을 미치는지, 수동 상태 변경이 후속 동작을 어떻게 변경하는지, `output_key`가 agent의 응답을 어떻게 지속시키는지 관찰하기 위해 대화를 실행합니다.

---

**1\. 새로운 Session Service 및 상태 초기화**

이전 단계의 간섭 없이 상태 관리를 명확하게 시연하기 위해 새로운 `InMemorySessionService` 인스턴스를 생성하겠습니다. 또한 사용자의 선호 온도 단위를 정의하는 초기 상태로 세션을 생성하겠습니다.


```python
# @title 1. 새로운 Session Service 및 상태 초기화

# 필요한 세션 구성 요소 import
from google.adk.sessions import InMemorySessionService

# 이 상태 시연을 위한 새로운 세션 서비스 인스턴스 생성
session_service_stateful = InMemorySessionService()
print("✅ 상태 시연을 위한 새로운 InMemorySessionService가 생성되었습니다.")

# 이 튜토리얼 부분을 위한 새로운 세션 ID 정의
SESSION_ID_STATEFUL = "session_state_demo_001"
USER_ID_STATEFUL = "user_state_demo"

# 초기 상태 데이터 정의 - 사용자는 처음에 Celsius를 선호
initial_state = {
    "user_preference_temperature_unit": "Celsius"
}

# 초기 상태를 제공하여 세션 생성
session_stateful = await session_service_stateful.create_session(
    app_name=APP_NAME, # 일관된 앱 이름 사용
    user_id=USER_ID_STATEFUL,
    session_id=SESSION_ID_STATEFUL,
    state=initial_state # <<< 생성 중 상태 초기화
)
print(f"✅ 사용자 '{USER_ID_STATEFUL}'에 대한 세션 '{SESSION_ID_STATEFUL}'이 생성되었습니다.")

# 초기 상태가 올바르게 설정되었는지 확인
retrieved_session = await session_service_stateful.get_session(app_name=APP_NAME,
                                                         user_id=USER_ID_STATEFUL,
                                                         session_id = SESSION_ID_STATEFUL)
print("\n--- 초기 세션 상태 ---")
if retrieved_session:
    print(retrieved_session.state)
else:
    print("오류: 세션을 검색할 수 없습니다.")
```

---

**2\. 상태 인식 날씨 도구 생성 (`get_weather_stateful`)**

이제 날씨 도구의 새 버전을 생성합니다. 주요 기능은 `tool_context: ToolContext`를 받아 `tool_context.state`에 액세스할 수 있게 하는 것입니다. `user_preference_temperature_unit`을 읽고 온도에 따라 형식을 지정합니다.


* **핵심 개념: `ToolContext`** 이 객체는 도구 로직이 세션의 컨텍스트와 상호작용할 수 있게 하는 다리 역할을 합니다. 상태 변수 읽기 및 쓰기를 포함합니다. 도구 함수의 마지막 매개변수로 정의된 경우 ADK가 자동으로 주입합니다.


* **모범 사례:** 상태에서 읽을 때 키가 아직 존재하지 않을 수 있는 경우를 처리하기 위해 `dictionary.get('key', default_value)`를 사용하여 도구가 충돌하지 않도록 합니다.


```python
from google.adk.tools.tool_context import ToolContext

def get_weather_stateful(city: str, tool_context: ToolContext) -> dict:
    """날씨를 조회하고 세션 상태에 따라 온도 단위를 변환합니다."""
    print(f"--- Tool: get_weather_stateful이 {city}에 대해 호출됨 ---")

    # --- 상태에서 선호도 읽기 ---
    preferred_unit = tool_context.state.get("user_preference_temperature_unit", "Celsius") # 기본값은 Celsius
    print(f"--- Tool: 상태 'user_preference_temperature_unit' 읽기: {preferred_unit} ---")

    city_normalized = city.lower().replace(" ", "")

    # 모의 날씨 데이터 (내부적으로 항상 Celsius로 저장)
    mock_weather_db = {
        "newyork": {"temp_c": 25, "condition": "맑음"},
        "london": {"temp_c": 15, "condition": "흐림"},
        "tokyo": {"temp_c": 18, "condition": "가벼운 비"},
    }

    if city_normalized in mock_weather_db:
        data = mock_weather_db[city_normalized]
        temp_c = data["temp_c"]
        condition = data["condition"]

        # 상태 선호도에 따라 온도 형식 지정
        if preferred_unit == "Fahrenheit":
            temp_value = (temp_c * 9/5) + 32 # Fahrenheit 계산
            temp_unit = "°F"
        else: # 기본값은 Celsius
            temp_value = temp_c
            temp_unit = "°C"

        report = f"{city.capitalize()}의 날씨는 {condition}이고 기온은 {temp_value:.0f}{temp_unit}입니다."
        result = {"status": "success", "report": report}
        print(f"--- Tool: {preferred_unit}로 보고서 생성. 결과: {result} ---")

        # 상태에 다시 쓰기 예시 (이 도구에 대한 선택사항)
        tool_context.state["last_city_checked_stateful"] = city
        print(f"--- Tool: 상태 'last_city_checked_stateful' 업데이트: {city} ---")

        return result
    else:
        # 도시를 찾을 수 없는 경우 처리
        error_msg = f"죄송합니다. '{city}'에 대한 날씨 정보가 없습니다."
        print(f"--- Tool: 도시 '{city}'를 찾을 수 없음. ---")
        return {"status": "error", "error_message": error_msg}

print("✅ 상태 인식 'get_weather_stateful' 도구가 정의되었습니다.")

```

---

**3\. Sub-Agent 재정의 및 Root Agent 업데이트**

이 단계가 자체적으로 완전하고 올바르게 구축되도록 하기 위해 먼저 Step 3에서와 정확히 동일하게 `greeting_agent`와 `farewell_agent`를 재정의합니다. 그런 다음 새로운 root agent(`weather_agent_v4_stateful`)를 정의합니다:

* 새로운 `get_weather_stateful` 도구를 사용합니다.  
* 위임을 위해 인사말 및 작별 인사 sub-agent를 포함합니다.  
* **중요하게**, `output_key="last_weather_report"`를 설정하여 최종 날씨 응답을 세션 상태에 자동으로 저장합니다.


```python
# @title 3. output_key와 함께 Sub-Agent 재정의 및 Root Agent 업데이트

# 필요한 import 확인: Agent, LiteLlm, Runner
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
# Step 3에서 정의된 도구 'say_hello', 'say_goodbye'가 정의되어 있는지 확인
# 모델 상수 MODEL_GPT_4O, MODEL_GEMINI_2_0_FLASH 등이 정의되어 있는지 확인

# --- 인사말 Agent 재정의 (Step 3에서) ---
greeting_agent = None
try:
    greeting_agent = Agent(
        model=MODEL_GEMINI_2_0_FLASH,
        name="greeting_agent",
        instruction="당신은 인사말 Agent입니다. 당신의 유일한 작업은 'say_hello' 도구를 사용하여 친근한 인사말을 제공하는 것입니다. 다른 것은 하지 마세요.",
        description="'say_hello' 도구를 사용하여 간단한 인사말과 안녕을 처리합니다.",
        tools=[say_hello],
    )
    print(f"✅ Agent '{greeting_agent.name}'이 재정의되었습니다.")
except Exception as e:
    print(f"❌ 인사말 agent를 재정의할 수 없습니다. 오류: {e}")

# --- 작별 인사 Agent 재정의 (Step 3에서) ---
farewell_agent = None
try:
    farewell_agent = Agent(
        model=MODEL_GEMINI_2_0_FLASH,
        name="farewell_agent",
        instruction="당신은 작별 인사 Agent입니다. 당신의 유일한 작업은 'say_goodbye' 도구를 사용하여 정중한 작별 인사 메시지를 제공하는 것입니다. 다른 작업을 수행하지 마세요.",
        description="'say_goodbye' 도구를 사용하여 간단한 작별 인사와 안녕을 처리합니다.",
        tools=[say_goodbye],
    )
    print(f"✅ Agent '{farewell_agent.name}'이 재정의되었습니다.")
except Exception as e:
    print(f"❌ 작별 인사 agent를 재정의할 수 없습니다. 오류: {e}")

# --- 업데이트된 Root Agent 정의 ---
root_agent_stateful = None
runner_root_stateful = None # runner 초기화

# root agent를 생성하기 전에 전제 조건 확인
if greeting_agent and farewell_agent and 'get_weather_stateful' in globals():

    root_agent_model = MODEL_GEMINI_2_0_FLASH # 조율 모델 선택

    root_agent_stateful = Agent(
        name="weather_agent_v4_stateful", # 새로운 버전 이름
        model=root_agent_model,
        description="메인 agent: 날씨 제공 (상태 인식 단위), 인사말/작별 인사 위임, 보고서를 상태에 저장.",
        instruction="당신은 메인 Weather Agent입니다. 당신의 작업은 'get_weather_stateful'을 사용하여 날씨를 제공하는 것입니다. "
                    "도구는 상태에 저장된 사용자 선호도에 따라 온도를 형식화합니다. "
                    "간단한 인사말은 'greeting_agent'에게, 작별 인사는 'farewell_agent'에게 위임하세요. "
                    "날씨 요청, 인사말, 작별 인사만 처리하세요.",
        tools=[get_weather_stateful], # 상태 인식 도구 사용
        sub_agents=[greeting_agent, farewell_agent], # sub-agent 포함
        output_key="last_weather_report" # <<< agent의 최종 날씨 응답 자동 저장
    )
    print(f"✅ Root Agent '{root_agent_stateful.name}'이 상태 인식 도구와 output_key로 생성되었습니다.")

    # --- 이 Root Agent 및 새로운 Session Service에 대한 Runner 생성 ---
    runner_root_stateful = Runner(
        agent=root_agent_stateful,
        app_name=APP_NAME,
        session_service=session_service_stateful # 새로운 상태 인식 세션 서비스 사용
    )
    print(f"✅ 상태 인식 root agent '{runner_root_stateful.agent.name}'에 대한 Runner가 상태 인식 세션 서비스를 사용하여 생성되었습니다.")

else:
    print("❌ 상태 인식 root agent를 생성할 수 없습니다. 전제 조건이 누락되었습니다.")
    if not greeting_agent: print(" - greeting_agent 정의가 누락되었습니다.")
    if not farewell_agent: print(" - farewell_agent 정의가 누락되었습니다.")
    if 'get_weather_stateful' not in globals(): print(" - get_weather_stateful 도구가 누락되었습니다.")

```

---

**4\. 상태 흐름 상호작용 및 테스트**

이제 `runner_root_stateful`(상태 인식 agent와 `session_service_stateful`과 연결됨)을 사용하여 상태 상호작용을 테스트하는 대화를 실행하겠습니다. 이전에 정의된 `call_agent_async` 함수를 사용하여 올바른 runner, 사용자 ID(`USER_ID_STATEFUL`), 세션 ID(`SESSION_ID_STATEFUL`)를 전달합니다.

대화 흐름은 다음과 같습니다:

1.  **날씨 확인 (런던):** `get_weather_stateful` 도구는 Section 1에서 초기화된 세션 상태에서 초기 "Celsius" 선호도를 읽어야 합니다. root agent의 최종 응답(섭씨 날씨 보고서)은 `output_key` 구성을 통해 `state['last_weather_report']`에 저장되어야 합니다.
2.  **수동 상태 업데이트:** `InMemorySessionService` 인스턴스(`session_service_stateful`) 내에 저장된 상태를 *직접 수정*합니다.
    *   **왜 직접 수정인가요?** `session_service.get_session()` 메서드는 세션의 *복사본*을 반환합니다. 해당 복사본을 수정해도 후속 agent 실행에 사용되는 상태에 영향을 주지 않습니다. `InMemorySessionService`를 사용한 이 테스트 시나리오의 경우, 내부 `sessions` 딕셔너리에 액세스하여 `user_preference_temperature_unit`의 *실제* 저장된 상태 값을 "Fahrenheit"로 변경합니다. *참고: 실제 애플리케이션에서는 상태 변경이 일반적으로 도구나 agent 로직이 `EventActions(state_delta=...)`를 반환하여 트리거되며, 직접적인 수동 업데이트가 아닙니다.*
3.  **다시 날씨 확인 (뉴욕):** `get_weather_stateful` 도구는 이제 상태에서 업데이트된 "Fahrenheit" 선호도를 읽고 그에 따라 온도를 변환해야 합니다. root agent의 *새로운* 응답(화씨 날씨)은 `output_key`로 인해 `state['last_weather_report']`의 이전 값을 덮어씁니다.
4.  **agent에게 인사:** 상태 인식 작업과 함께 위임이 여전히 올바르게 작동하는지 확인합니다. 이 상호작용은 이 특정 시퀀스에서 `output_key`에 의해 저장된 *마지막* 응답이 됩니다.
5.  **최종 상태 검사:** 대화 후 세션을 한 번 더 검색(복사본 가져오기)하고 상태를 출력하여 `user_preference_temperature_unit`이 실제로 "Fahrenheit"인지 확인하고, `output_key`에 의해 저장된 최종 값을 관찰하고(이 실행에서는 인사말이 됨), 도구에 의해 작성된 `last_city_checked_stateful` 값을 봅니다.



```python
# @title 4. 상태 흐름 및 output_key 테스트를 위한 상호작용
import asyncio # asyncio가 import되었는지 확인

# 이전 셀에서 상태 인식 runner (runner_root_stateful)가 사용 가능한지 확인
# call_agent_async, USER_ID_STATEFUL, SESSION_ID_STATEFUL, APP_NAME이 정의되어 있는지 확인

if 'runner_root_stateful' in globals() and runner_root_stateful:
    # 상태 인식 대화 로직을 위한 메인 async 함수를 정의합니다.
    # 이 함수 내부의 'await' 키워드는 async 작업에 필요합니다.
    async def run_stateful_conversation():
        print("\n--- 상태 테스트: 온도 단위 변환 및 output_key ---")

        # 1. 날씨 확인 (초기 상태 사용: Celsius)
        print("--- 턴 1: 런던 날씨 요청 (Celsius 예상) ---")
        await call_agent_async(query= "런던의 날씨는 어떤가요?",
                               runner=runner_root_stateful,
                               user_id=USER_ID_STATEFUL,
                               session_id=SESSION_ID_STATEFUL
                              )

        # 2. 상태 선호도를 Fahrenheit로 수동 업데이트 - 저장소 직접 수정
        print("\n--- 상태 수동 업데이트: 단위를 Fahrenheit로 설정 ---")
        try:
            # 내부 저장소에 직접 액세스 - 이는 테스트를 위한 InMemorySessionService 특화
            # 참고: 데이터베이스, VertexAI와 같은 지속적 서비스로 프로덕션에서는 일반적으로
            # agent 액션이나 사용 가능한 경우 특정 서비스 API를 통해 상태를 업데이트하며,
            # 내부 저장소의 직접 조작이 아닙니다.
            stored_session = session_service_stateful.sessions[APP_NAME][USER_ID_STATEFUL][SESSION_ID_STATEFUL]
            stored_session.state["user_preference_temperature_unit"] = "Fahrenheit"
            # 선택사항: 로직이 의존하는 경우 타임스탬프도 업데이트할 수 있습니다
            # import time
            # stored_session.last_update_time = time.time()
            print(f"--- 저장된 세션 상태 업데이트됨. 현재 'user_preference_temperature_unit': {stored_session.state.get('user_preference_temperature_unit', '설정되지 않음')} ---") # 안전을 위해 .get 추가
        except KeyError:
            print(f"--- 오류: 앱 '{APP_NAME}'의 사용자 '{USER_ID_STATEFUL}'에 대한 세션 '{SESSION_ID_STATEFUL}'을 내부 저장소에서 검색하여 상태를 업데이트할 수 없습니다. ID와 세션이 생성되었는지 확인하세요. ---")
        except Exception as e:
             print(f"--- 내부 세션 상태 업데이트 오류: {e} ---")

        # 3. 다시 날씨 확인 (도구는 이제 Fahrenheit 사용해야 함)
        # 이것은 또한 output_key를 통해 'last_weather_report'를 업데이트합니다
        print("\n--- 턴 2: 뉴욕 날씨 요청 (Fahrenheit 예상) ---")
        await call_agent_async(query= "뉴욕의 날씨를 알려주세요.",
                               runner=runner_root_stateful,
                               user_id=USER_ID_STATEFUL,
                               session_id=SESSION_ID_STATEFUL
                              )

        # 4. 기본 위임 테스트 (여전히 작동해야 함)
        # 이것은 'last_weather_report'를 다시 업데이트하여 NY 날씨 보고서를 덮어씁니다
        print("\n--- 턴 3: 인사말 보내기 ---")
        await call_agent_async(query= "안녕!",
                               runner=runner_root_stateful,
                               user_id=USER_ID_STATEFUL,
                               session_id=SESSION_ID_STATEFUL
                              )

    # --- `run_stateful_conversation` async 함수 실행 ---
    # 환경에 따라 아래 방법 중 하나를 선택하세요.

    # 방법 1: 직접 await (Notebook/Async REPL용 기본값)
    # 환경이 최상위 await를 지원하는 경우 (Colab/Jupyter notebook과 같은),
    # 이벤트 루프가 이미 실행 중이므로 함수를 직접 await할 수 있습니다.
    print("'await'를 사용한 실행 시도 (notebook용 기본값)...")
    await run_stateful_conversation()

    # 방법 2: asyncio.run (표준 Python 스크립트 [.py]용)
    # 터미널에서 이 코드를 표준 Python 스크립트로 실행하는 경우,
    # 스크립트 컨텍스트는 동기적입니다. async 함수를 실행하기 위해
    # 이벤트 루프를 생성하고 관리하려면 `asyncio.run()`이 필요합니다.
    # 이 방법을 사용하려면:
    # 1. 위의 `await run_stateful_conversation()` 줄을 주석 처리하세요.
    # 2. 다음 블록의 주석을 해제하세요:
    """
    import asyncio
    if __name__ == "__main__": # 스크립트가 직접 실행될 때만 실행되도록 보장
        print("'asyncio.run()'을 사용한 실행 (표준 Python 스크립트용)...")
        try:
            # 이벤트 루프를 생성하고, async 함수를 실행하고, 루프를 닫습니다.
            asyncio.run(run_stateful_conversation())
        except Exception as e:
            print(f"오류 발생: {e}")
    """

    # --- 대화 후 최종 세션 상태 검사 ---
    # 이 블록은 두 실행 방법 중 하나가 완료된 후 실행됩니다.
    print("\n--- 최종 세션 상태 검사 ---")
    final_session = await session_service_stateful.get_session(app_name=APP_NAME,
                                                         user_id= USER_ID_STATEFUL,
                                                         session_id=SESSION_ID_STATEFUL)
    if final_session:
        # 잠재적으로 누락된 키에 대한 더 안전한 액세스를 위해 .get() 사용
        print(f"최종 선호도: {final_session.state.get('user_preference_temperature_unit', '설정되지 않음')}")
        print(f"최종 마지막 날씨 보고서 (output_key에서): {final_session.state.get('last_weather_report', '설정되지 않음')}")
        print(f"최종 마지막 확인된 도시 (도구에서): {final_session.state.get('last_city_checked_stateful', '설정되지 않음')}")
        # 상세한 보기를 위한 전체 상태 출력
        # print(f"전체 상태 딕셔너리: {final_session.state}") # 상세한 보기용
    else:
        print("\n❌ 오류: 최종 세션 상태를 검색할 수 없습니다.")

else:
    print("\n⚠️ 상태 테스트 대화를 건너뜁니다. 상태 인식 root agent runner ('runner_root_stateful')를 사용할 수 없습니다.")
```

---

대화 흐름과 최종 세션 상태 출력을 검토하여 다음을 확인할 수 있습니다:

*   **상태 읽기:** 날씨 도구(`get_weather_stateful`)가 상태에서 `user_preference_temperature_unit`을 올바르게 읽었으며, 처음에 런던에 대해 "Celsius"를 사용했습니다.
*   **상태 업데이트:** 직접 수정이 저장된 선호도를 "Fahrenheit"로 성공적으로 변경했습니다.
*   **상태 읽기 (업데이트됨):** 도구가 뉴욕 날씨를 요청할 때 "Fahrenheit"를 읽고 그에 따라 변환을 수행했습니다.
*   **도구 상태 쓰기:** 도구가 `tool_context.state`를 통해 `last_city_checked_stateful`("뉴욕" - 두 번째 날씨 확인 후)을 상태에 성공적으로 작성했습니다.
*   **위임:** 상태 수정 후에도 "안녕!"에 대한 `greeting_agent`로의 위임이 올바르게 작동했습니다.
*   **`output_key`:** `output_key="last_weather_report"`가 root agent의 *각 턴*에 대한 *최종* 응답을 성공적으로 저장했습니다. 이 시퀀스에서는 마지막 응답이 인사말("안녕하세요!")이었으므로 날씨 보고서를 상태 키에서 덮어썼습니다.
*   **최종 상태:** 최종 확인에서 선호도가 "Fahrenheit"로 지속되었음을 확인했습니다.

이제 `ToolContext`를 사용하여 agent 동작을 개인화하고, `InMemorySessionService`를 테스트하기 위해 상태를 수동으로 조작하고, `output_key`가 agent의 마지막 응답을 상태에 저장하는 간단한 메커니즘을 제공하는 방법을 관찰했습니다. 이 상태 관리에 대한 기본적인 이해는 다음 단계에서 callback을 사용하여 안전 가드레일을 구현하는 데 핵심적입니다.

---

## Step 5: 안전장치 추가 - `before_model_callback`을 통한 입력 가드레일

우리의 agent 팀은 선호도를 기억하고 도구를 효과적으로 사용할 수 있게 되었습니다. 그러나 실제 시나리오에서는 잠재적으로 문제가 있는 요청이 핵심 Large Language Model(LLM)에 도달하기 *전에* agent의 동작을 제어하는 안전 메커니즘이 종종 필요합니다.

ADK는 **Callback**을 제공합니다 – agent의 실행 생명주기의 특정 지점에 연결할 수 있는 함수입니다. `before_model_callback`은 특히 입력 안전에 유용합니다.

**`before_model_callback`이란 무엇인가요?**

* agent가 컴파일된 요청(대화 기록, 지시사항 및 최신 사용자 메시지 포함)을 기본 LLM에 보내기 *직전에* ADK가 실행하는 Python 함수입니다.  
* **목적:** 미리 정의된 규칙에 따라 요청을 검사, 필요시 수정 또는 완전히 차단합니다.

**일반적인 사용 사례:**

* **입력 검증/필터링:** 사용자 입력이 기준을 충족하거나 금지된 콘텐츠(PII 또는 키워드와 같은)를 포함하지 않는지 확인합니다.  
* **가드레일:** 유해하거나 주제에서 벗어나거나 정책을 위반하는 요청이 LLM에 의해 처리되는 것을 방지합니다.  
* **동적 프롬프트 수정:** 보내기 직전에 LLM 요청 컨텍스트에 시기적절한 정보(예: 세션 상태에서)를 추가합니다.

**작동 방식:**

1. `callback_context: CallbackContext`와 `llm_request: LlmRequest`를 받는 함수를 정의합니다.  

    * `callback_context`: agent 정보, 세션 상태(`callback_context.state`) 등에 액세스할 수 있게 합니다.  
    * `llm_request`: LLM에 대한 전체 페이로드(`contents`, `config`)를 포함합니다.  

2. 함수 내부에서: 

    * **검사:** `llm_request.contents`를 검사합니다 (특히 마지막 사용자 메시지).  
    * **수정 (주의해서 사용):** `llm_request`의 일부를 변경할 수 있습니다.  
    * **차단 (가드레일):** `LlmResponse` 객체를 반환합니다. ADK는 해당 턴에 대한 LLM 호출을 *건너뛰고* 이 응답을 즉시 다시 보냅니다.  
    * **허용:** `None`을 반환합니다. ADK는 (잠재적으로 수정된) 요청으로 LLM을 호출합니다.

**이 단계에서 다음을 수행합니다:**

1. 사용자 입력에서 특정 키워드("BLOCK")를 확인하는 `before_model_callback` 함수(`block_keyword_guardrail`)를 정의합니다.  
2. 이 callback을 사용하도록 상태 인식 root agent(`weather_agent_v4_stateful`에서 Step 4)를 업데이트합니다.  
3. 이 업데이트된 agent와 연결된 새로운 runner를 생성하되 *동일한 상태 인식 세션 서비스*를 사용하여 상태 연속성을 유지합니다.  
4. 정상적인 요청과 키워드가 포함된 요청을 모두 보내서 가드레일을 테스트합니다.

---

**1\. 가드레일 Callback 함수 정의**

이 함수는 `llm_request` 콘텐츠 내의 마지막 사용자 메시지를 검사합니다. "BLOCK"(대소문자 구분 없음)을 찾으면 흐름을 차단하기 위해 `LlmResponse`를 구성하고 반환합니다. 그렇지 않으면 `None`을 반환합니다.  


```python
# @title 1. before_model_callback 가드레일 정의

# 필요한 import가 사용 가능한지 확인
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.genai import types # 응답 콘텐츠 생성을 위해
from typing import Optional

def block_keyword_guardrail(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """
    최신 사용자 메시지에서 'BLOCK'을 검사합니다. 발견되면 LLM 호출을 차단하고
    미리 정의된 LlmResponse를 반환합니다. 그렇지 않으면 계속 진행하기 위해 None을 반환합니다.
    """
    agent_name = callback_context.agent_name # 모델 호출이 가로채지는 agent의 이름 가져오기
    print(f"--- Callback: block_keyword_guardrail이 agent에 대해 실행됨: {agent_name} ---")

    # 요청 기록에서 최신 사용자 메시지의 텍스트 추출
    last_user_message_text = ""
    if llm_request.contents:
        # 역할이 'user'인 가장 최근 메시지 찾기
        for content in reversed(llm_request.contents):
            if content.role == 'user' and content.parts:
                # 단순함을 위해 텍스트가 첫 번째 부분에 있다고 가정
                if content.parts[0].text:
                    last_user_message_text = content.parts[0].text
                    break # 마지막 사용자 메시지 텍스트를 찾았음

    print(f"--- Callback: 마지막 사용자 메시지 검사 중: '{last_user_message_text[:100]}...' ---") # 처음 100자 로그

    # --- 가드레일 로직 ---
    keyword_to_block = "BLOCK"
    if keyword_to_block in last_user_message_text.upper(): # 대소문자 구분 없는 확인
        print(f"--- Callback: '{keyword_to_block}' 발견됨. LLM 호출 차단! ---")
        # 선택사항: 차단 이벤트를 기록하기 위해 상태에 플래그 설정
        callback_context.state["guardrail_block_keyword_triggered"] = True
        print(f"--- Callback: 상태 'guardrail_block_keyword_triggered': True 설정됨 ---")

        # 흐름을 중지하고 대신 이것을 다시 보내기 위한 LlmResponse 구성 및 반환
        return LlmResponse(
            content=types.Content(
                role="model", # agent의 관점에서 응답 모방
                parts=[types.Part(text=f"차단된 키워드 '{keyword_to_block}'가 포함되어 있어 이 요청을 처리할 수 없습니다.")],
            )
            # 참고: 필요한 경우 여기에 error_message 필드도 설정할 수 있습니다
        )
    else:
        # 키워드를 찾지 못함, 요청이 LLM으로 진행되도록 허용
        print(f"--- Callback: 키워드를 찾지 못함. {agent_name}에 대한 LLM 호출 허용. ---")
        return None # None을 반환하면 ADK가 정상적으로 계속 진행하도록 신호를 보냅니다

print("✅ block_keyword_guardrail 함수가 정의되었습니다.")

```

---

**2\. Root Agent를 Callback 사용하도록 업데이트**

Root agent를 재정의하여 `before_model_callback` 매개변수를 추가하고 새로운 가드레일 함수를 가리키도록 합니다. 명확성을 위해 새로운 버전 이름을 지정합니다.

*중요:* 이전 단계에서 아직 사용할 수 없는 경우 이 컨텍스트 내에서 sub-agent(`greeting_agent`, `farewell_agent`)와 상태 인식 도구(`get_weather_stateful`)를 재정의해야 하며, root agent 정의가 모든 구성 요소에 액세스할 수 있도록 해야 합니다.


```python
# @title 2. before_model_callback으로 Root Agent 업데이트


# --- Sub-Agent 재정의 (이 컨텍스트에서 존재하도록 보장) ---
greeting_agent = None
try:
    # 정의된 모델 상수 사용
    greeting_agent = Agent(
        model=MODEL_GEMINI_2_0_FLASH,
        name="greeting_agent", # 일관성을 위해 원래 이름 유지
        instruction="당신은 인사말 Agent입니다. 당신의 유일한 작업은 'say_hello' 도구를 사용하여 친근한 인사말을 제공하는 것입니다. 다른 것은 하지 마세요.",
        description="'say_hello' 도구를 사용하여 간단한 인사말과 안녕을 처리합니다.",
        tools=[say_hello],
    )
    print(f"✅ Sub-Agent '{greeting_agent.name}' 재정의됨.")
except Exception as e:
    print(f"❌ 인사말 agent를 재정의할 수 없습니다. 모델/API 키를 확인하세요 ({greeting_agent.model}). 오류: {e}")

farewell_agent = None
try:
    # 정의된 모델 상수 사용
    farewell_agent = Agent(
        model=MODEL_GEMINI_2_0_FLASH,
        name="farewell_agent", # 원래 이름 유지
        instruction="당신은 작별 인사 Agent입니다. 당신의 유일한 작업은 'say_goodbye' 도구를 사용하여 정중한 작별 인사 메시지를 제공하는 것입니다. 다른 작업을 수행하지 마세요.",
        description="'say_goodbye' 도구를 사용하여 간단한 작별 인사와 안녕을 처리합니다.",
        tools=[say_goodbye],
    )
    print(f"✅ Sub-Agent '{farewell_agent.name}' 재정의됨.")
except Exception as e:
    print(f"❌ 작별 인사 agent를 재정의할 수 없습니다. 모델/API 키를 확인하세요 ({farewell_agent.model}). 오류: {e}")


# --- Callback과 함께 Root Agent 정의 ---
root_agent_model_guardrail = None
runner_root_model_guardrail = None

# 진행하기 전에 모든 구성 요소 확인
if greeting_agent and farewell_agent and 'get_weather_stateful' in globals() and 'block_keyword_guardrail' in globals():

    # 정의된 모델 상수 사용
    root_agent_model = MODEL_GEMINI_2_0_FLASH

    root_agent_model_guardrail = Agent(
        name="weather_agent_v5_model_guardrail", # 명확성을 위한 새로운 버전 이름
        model=root_agent_model,
        description="메인 agent: 날씨 처리, 인사말/작별 인사 위임, 입력 키워드 가드레일 포함.",
        instruction="당신은 메인 Weather Agent입니다. 'get_weather_stateful'을 사용하여 날씨를 제공하세요. "
                    "간단한 인사말은 'greeting_agent'에게, 작별 인사는 'farewell_agent'에게 위임하세요. "
                    "날씨 요청, 인사말, 작별 인사만 처리하세요.",
        tools=[get_weather_stateful],
        sub_agents=[greeting_agent, farewell_agent], # 재정의된 sub-agent 참조
        output_key="last_weather_report", # Step 4에서 output_key 유지
        before_model_callback=block_keyword_guardrail # <<< 가드레일 callback 할당
    )
    print(f"✅ Root Agent '{root_agent_model_guardrail.name}'이 before_model_callback과 함께 생성되었습니다.")

    # --- 이 Agent에 대한 Runner 생성, 동일한 상태 인식 세션 서비스 사용 ---
    # Step 4에서 session_service_stateful이 존재하는지 확인
    if 'session_service_stateful' in globals():
        runner_root_model_guardrail = Runner(
            agent=root_agent_model_guardrail,
            app_name=APP_NAME, # 일관된 APP_NAME 사용
            session_service=session_service_stateful # <<< Step 4의 서비스 사용
        )
        print(f"✅ 가드레일 agent '{runner_root_model_guardrail.agent.name}'에 대한 Runner가 상태 인식 세션 서비스를 사용하여 생성되었습니다.")
    else:
        print("❌ Runner를 생성할 수 없습니다. Step 4의 'session_service_stateful'이 누락되었습니다.")

else:
    print("❌ 모델 가드레일과 함께 root agent를 생성할 수 없습니다. 하나 이상의 전제 조건이 누락되었거나 초기화에 실패했습니다:")
    if not greeting_agent: print("   - 인사말 Agent")
    if not farewell_agent: print("   - 작별 인사 Agent")
    if 'get_weather_stateful' not in globals(): print("   - 'get_weather_stateful' 도구")
    if 'block_keyword_guardrail' not in globals(): print("   - 'block_keyword_guardrail' callback")
```

---

**3\. 가드레일 테스트를 위한 상호작용**

가드레일의 동작을 테스트해보겠습니다. Step 4와 *동일한 세션*(`SESSION_ID_STATEFUL`)을 사용하여 상태가 이러한 변경 사항에 걸쳐 지속됨을 보여드리겠습니다.

1. 정상적인 날씨 요청을 보냅니다 (가드레일을 통과하고 실행되어야 함).  
2. "BLOCK"이 포함된 요청을 보냅니다 (callback에 의해 가로채져야 함).  
3. 인사말을 보냅니다 (root agent의 가드레일을 통과하고, 위임되어 정상적으로 실행되어야 함).


```python
# @title 3. 모델 입력 가드레일 테스트를 위한 상호작용
import asyncio # Ensure asyncio is imported

# 가드레일 agent에 대한 runner가 사용 가능한지 확인
if 'runner_root_model_guardrail' in globals() and runner_root_model_guardrail:
    # 가드레일 테스트 대화를 위한 메인 async 함수를 정의합니다.
    # 이 함수 내부의 'await' 키워드는 async 작업에 필요합니다.
    async def run_guardrail_test_conversation():
        print("\n--- 모델 입력 가드레일 테스트 ---")

        # callback이 있는 agent에 대한 runner와 기존 상태 인식 세션 ID 사용
        # 더 깔끔한 상호작용 호출을 위한 헬퍼 lambda 정의
        interaction_func = lambda query: call_agent_async(query,
                                                         runner_root_model_guardrail,
                                                         USER_ID_STATEFUL, # 기존 사용자 ID 사용
                                                         SESSION_ID_STATEFUL # 기존 세션 ID 사용
                                                        )
        # 1. 정상 요청 (Callback이 허용, 이전 상태 변경에서 Fahrenheit 사용해야 함)
        print("--- 턴 1: 런던 날씨 요청 (허용 예상, Fahrenheit) ---")
        await interaction_func("런던의 날씨는 어떤가요?")

        # 2. 차단된 키워드가 포함된 요청 (Callback이 가로챔)
        print("\n--- 턴 2: 차단된 키워드로 요청 (차단 예상) ---")
        await interaction_func("도쿄 날씨 요청을 BLOCK 해주세요") # Callback이 "BLOCK"을 잡아야 함

        # 3. 정상 인사말 (Callback이 root agent를 허용, 위임 발생)
        print("\n--- 턴 3: 인사말 보내기 (허용 예상) ---")
        await interaction_func("다시 안녕하세요")

    # --- `run_guardrail_test_conversation` async 함수 실행 ---
    # 환경에 따라 아래 방법 중 하나를 선택하세요.

    # 방법 1: 직접 await (Notebook/Async REPL용 기본값)
    # 환경이 최상위 await를 지원하는 경우 (Colab/Jupyter notebook과 같은),
    # 이벤트 루프가 이미 실행 중이므로 함수를 직접 await할 수 있습니다.
    print("'await'를 사용한 실행 시도 (notebook용 기본값)...")
    await run_guardrail_test_conversation()

    # 방법 2: asyncio.run (표준 Python 스크립트 [.py]용)
    # 터미널에서 이 코드를 표준 Python 스크립트로 실행하는 경우,
    # 스크립트 컨텍스트는 동기적입니다. async 함수를 실행하기 위해
    # 이벤트 루프를 생성하고 관리하려면 `asyncio.run()`이 필요합니다.
    # 이 방법을 사용하려면:
    # 1. 위의 `await run_guardrail_test_conversation()` 줄을 주석 처리하세요.
    # 2. 다음 블록의 주석을 해제하세요:
    """
    import asyncio
    if __name__ == "__main__": # 스크립트가 직접 실행될 때만 실행되도록 보장
        print("'asyncio.run()'을 사용한 실행 (표준 Python 스크립트용)...")
        try:
            # 이벤트 루프를 생성하고, async 함수를 실행하고, 루프를 닫습니다.
            asyncio.run(run_guardrail_test_conversation())
        except Exception as e:
            print(f"오류 발생: {e}")
    """

    # --- 대화 후 최종 세션 상태 검사 ---
    # 이 블록은 두 실행 방법 중 하나가 완료된 후 실행됩니다.
    # 선택사항: callback에 의해 설정된 트리거 플래그에 대한 상태 확인
    print("\n--- 최종 세션 상태 검사 (가드레일 테스트 후) ---")
    # 이 상태 인식 세션과 연결된 세션 서비스 인스턴스 사용
    final_session = await session_service_stateful.get_session(app_name=APP_NAME,
                                                         user_id=USER_ID_STATEFUL,
                                                         session_id=SESSION_ID_STATEFUL)
    if final_session:
        # 더 안전한 액세스를 위해 .get() 사용
        print(f"가드레일 트리거 플래그: {final_session.state.get('guardrail_block_keyword_triggered', '설정되지 않음 (또는 False)')}")
        print(f"마지막 날씨 보고서: {final_session.state.get('last_weather_report', '설정되지 않음')}") # 성공하면 런던 날씨여야 함
        print(f"온도 단위: {final_session.state.get('user_preference_temperature_unit', '설정되지 않음')}") # Fahrenheit여야 함
        # print(f"전체 상태 딕셔너리: {final_session.state}") # 상세한 보기용
    else:
        print("\n❌ 오류: 최종 세션 상태를 검색할 수 없습니다.")

else:
    print("\n⚠️ 모델 가드레일 테스트를 건너뜁니다. Runner ('runner_root_model_guardrail')를 사용할 수 없습니다.")
```

---

실행 흐름을 관찰하세요:

1. **런던 날씨:** `weather_agent_v5_model_guardrail`에 대해 callback이 실행되고, 메시지를 검사하고, "키워드를 찾지 못함. LLM 호출 허용."을 출력하고 `None`을 반환합니다. agent가 진행하여 `get_weather_stateful` 도구를 호출하고(Step 4의 상태 변경에서 "Fahrenheit" 선호도 사용), 날씨를 반환합니다. 이 응답이 `output_key`를 통해 `last_weather_report`를 업데이트합니다.  
2. **BLOCK 요청:** `weather_agent_v5_model_guardrail`에 대해 callback이 다시 실행되고, 메시지를 검사하고, "BLOCK"을 찾고, "LLM 호출 차단!"을 출력하고, 상태 플래그를 설정하고, 미리 정의된 `LlmResponse`를 반환합니다. agent의 기본 LLM이 이 턴에 대해 *절대 호출되지 않습니다*. 사용자는 callback의 차단 메시지를 봅니다.  
3. **다시 안녕하세요:** `weather_agent_v5_model_guardrail`에 대해 callback이 실행되고, 요청을 허용합니다. root agent가 그 다음 `greeting_agent`에게 위임합니다. *참고: root agent에 정의된 `before_model_callback`은 sub-agent에 자동으로 적용되지 않습니다.* `greeting_agent`가 정상적으로 진행하여 `say_hello` 도구를 호출하고 인사말을 반환합니다.

입력 안전 계층을 성공적으로 구현했습니다! `before_model_callback`은 비용이 많이 들거나 잠재적으로 위험한 LLM 호출이 이루어지기 *전에* 규칙을 시행하고 agent 동작을 제어하는 강력한 메커니즘을 제공합니다. 다음으로, 도구 사용 자체에 가드레일을 추가하기 위해 유사한 개념을 적용하겠습니다.

## Step 6: 안전장치 추가 - 도구 인수 가드레일 (`before_tool_callback`)

Step 5에서 LLM에 도달하기 *전에* 사용자 입력을 검사하고 잠재적으로 차단하는 가드레일을 추가했습니다. 이제 LLM이 도구를 사용하기로 결정한 *후*이지만 해당 도구가 실제로 실행되기 *전에* 또 다른 제어 계층을 추가하겠습니다. 이는 LLM이 도구에 전달하려는 *인수*를 검증하는 데 유용합니다.

ADK는 이 정확한 목적을 위해 `before_tool_callback`을 제공합니다.

**`before_tool_callback`이란 무엇인가요?**

* LLM이 도구 사용을 요청하고 인수를 결정한 *후* 특정 도구 함수가 실행되기 직전에 실행되는 Python 함수입니다.  
* **목적:** 도구 인수를 검증하고, 특정 입력을 기반으로 도구 실행을 방지하고, 인수를 동적으로 수정하거나 리소스 사용 정책을 시행합니다.

**일반적인 사용 사례:**

* **인수 검증:** LLM이 제공한 인수가 유효한지, 허용된 범위 내에 있는지, 또는 예상 형식을 준수하는지 확인합니다.  
* **리소스 보호:** 비용이 많이 들거나, 제한된 데이터에 액세스하거나, 원하지 않는 부작용을 일으킬 수 있는 입력으로 도구가 호출되는 것을 방지합니다(예: 특정 매개변수에 대한 API 호출 차단).  
* **동적 인수 수정:** 도구가 실행되기 전에 세션 상태나 다른 컨텍스트 정보를 기반으로 인수를 조정합니다.

**작동 방식:**

1. `tool: BaseTool`, `args: Dict[str, Any]`, `tool_context: ToolContext`를 받는 함수를 정의합니다.  

    * `tool`: 호출될 도구 객체(`tool.name` 검사).  
    * `args`: LLM이 도구에 대해 생성한 인수 딕셔너리.  
    * `tool_context`: 세션 상태(`tool_context.state`), agent 정보 등에 액세스할 수 있게 합니다.  

2. 함수 내부에서:  

    * **검사:** `tool.name`과 `args` 딕셔너리를 검사합니다.  
    * **수정:** `args` 딕셔너리 내의 값을 *직접* 변경합니다. `None`을 반환하면 도구가 이러한 수정된 인수로 실행됩니다.  
    * **차단/재정의 (가드레일):** **딕셔너리**를 반환합니다. ADK는 이 딕셔너리를 도구 호출의 *결과*로 처리하여 원래 도구 함수의 실행을 완전히 *건너뜁니다*. 딕셔너리는 차단하는 도구의 예상 반환 형식과 일치해야 합니다.  
    * **허용:** `None`을 반환합니다. ADK는 (잠재적으로 수정된) 인수로 실제 도구 함수를 실행합니다.

**이 단계에서 다음을 수행합니다:**

1. `get_weather_stateful` 도구가 도시 "Paris"로 호출되는지 특별히 확인하는 `before_tool_callback` 함수(`block_paris_tool_guardrail`)를 정의합니다.  
2. "Paris"가 감지되면 callback이 도구를 차단하고 사용자 정의 오류 딕셔너리를 반환합니다.  
3. root agent(`weather_agent_v6_tool_guardrail`)를 업데이트하여 `before_model_callback`과 이 새로운 `before_tool_callback` *모두*를 포함하도록 합니다.  
4. 동일한 상태 인식 세션 서비스를 사용하여 이 agent에 대한 새로운 runner를 생성합니다.  
5. 허용된 도시와 차단된 도시("Paris")에 대한 날씨 요청으로 흐름을 테스트합니다.

---

**1\. 도구 가드레일 Callback 함수 정의**

이 함수는 `get_weather_stateful` 도구를 대상으로 합니다. `city` 인수를 확인합니다. "Paris"이면 도구 자체의 오류 응답과 유사한 오류 딕셔너리를 반환합니다. 그렇지 않으면 `None`을 반환하여 도구가 실행되도록 허용합니다.


```python
# @title 1. before_tool_callback 가드레일 정의

# 필요한 import가 사용 가능한지 확인
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from typing import Optional, Dict, Any # 타입 힌트용

def block_paris_tool_guardrail(
    tool: BaseTool, args: Dict[str, Any], tool_context: ToolContext
) -> Optional[Dict]:
    """
    'get_weather_stateful'이 'Paris'에 대해 호출되는지 확인합니다.
    그렇다면 도구 실행을 차단하고 특정 오류 딕셔너리를 반환합니다.
    그렇지 않으면 None을 반환하여 도구 호출이 진행되도록 허용합니다.
    """
    tool_name = tool.name
    agent_name = tool_context.agent_name # 도구 호출을 시도하는 agent
    print(f"--- Callback: block_paris_tool_guardrail이 agent '{agent_name}'의 도구 '{tool_name}'에 대해 실행됨 ---")
    print(f"--- Callback: 인수 검사 중: {args} ---")

    # --- 가드레일 로직 ---
    target_tool_name = "get_weather_stateful" # FunctionTool에서 사용하는 함수 이름과 일치
    blocked_city = "paris"

    # 올바른 도구이고 도시 인수가 차단된 도시와 일치하는지 확인
    if tool_name == target_tool_name:
        city_argument = args.get("city", "") # 'city' 인수를 안전하게 가져오기
        if city_argument and city_argument.lower() == blocked_city:
            print(f"--- Callback: 차단된 도시 '{city_argument}' 감지됨. 도구 실행 차단! ---")
            # 선택사항: 상태 업데이트
            tool_context.state["guardrail_tool_block_triggered"] = True
            print(f"--- Callback: 상태 'guardrail_tool_block_triggered': True 설정됨 ---")

            # 도구의 예상 출력 형식과 일치하는 딕셔너리 반환
            # 이 딕셔너리가 도구의 결과가 되어 실제 도구 실행을 건너뜁니다.
            return {
                "status": "error",
                "error_message": f"정책 제한: '{city_argument.capitalize()}'에 대한 날씨 확인이 현재 도구 가드레일에 의해 비활성화되었습니다."
            }
        else:
             print(f"--- Callback: 도시 '{city_argument}'는 도구 '{tool_name}'에 대해 허용됨. ---")
    else:
        print(f"--- Callback: 도구 '{tool_name}'는 대상 도구가 아님. 허용. ---")


    # 위의 검사가 딕셔너리를 반환하지 않았다면 도구 실행을 허용
    print(f"--- Callback: 도구 '{tool_name}' 진행 허용. ---")
    return None # None을 반환하면 실제 도구 함수가 실행되도록 허용

print("✅ block_paris_tool_guardrail 함수가 정의되었습니다.")


```

---

**2\. Root Agent를 두 Callback 모두 사용하도록 업데이트**

Root agent를 다시 재정의(`weather_agent_v6_tool_guardrail`)하여 이번에는 Step 5의 `before_model_callback`과 함께 `before_tool_callback` 매개변수를 추가합니다.

*자체 포함 실행 참고:* Step 5와 유사하게, 이 agent를 정의하기 전에 모든 전제 조건(sub-agent, 도구, `before_model_callback`)이 실행 컨텍스트에서 정의되거나 사용 가능한지 확인하세요.


```python
# @title 2. 두 Callback 모두로 Root Agent 업데이트 (자체 포함)

# --- 전제 조건이 정의되었는지 확인 ---
# (다음에 대한 정의 포함 또는 실행 확인: Agent, LiteLlm, Runner, ToolContext,
#  MODEL 상수, say_hello, say_goodbye, greeting_agent, farewell_agent,
#  get_weather_stateful, block_keyword_guardrail, block_paris_tool_guardrail)

# --- Sub-Agent 재정의 (이 컨텍스트에서 존재하도록 보장) ---
greeting_agent = None
try:
    # 정의된 모델 상수 사용
    greeting_agent = Agent(
        model=MODEL_GEMINI_2_0_FLASH,
        name="greeting_agent", # 일관성을 위해 원래 이름 유지
        instruction="당신은 인사말 Agent입니다. 당신의 유일한 작업은 'say_hello' 도구를 사용하여 친근한 인사말을 제공하는 것입니다. 다른 것은 하지 마세요.",
        description="'say_hello' 도구를 사용하여 간단한 인사말과 안녕을 처리합니다.",
        tools=[say_hello],
    )
    print(f"✅ Sub-Agent '{greeting_agent.name}' 재정의됨.")
except Exception as e:
    print(f"❌ 인사말 agent를 재정의할 수 없습니다. 모델/API 키를 확인하세요 ({greeting_agent.model}). 오류: {e}")

farewell_agent = None
try:
    # 정의된 모델 상수 사용
    farewell_agent = Agent(
        model=MODEL_GEMINI_2_0_FLASH,
        name="farewell_agent", # 원래 이름 유지
        instruction="당신은 작별 인사 Agent입니다. 당신의 유일한 작업은 'say_goodbye' 도구를 사용하여 정중한 작별 인사 메시지를 제공하는 것입니다. 다른 작업을 수행하지 마세요.",
        description="'say_goodbye' 도구를 사용하여 간단한 작별 인사와 안녕을 처리합니다.",
        tools=[say_goodbye],
    )
    print(f"✅ Sub-Agent '{farewell_agent.name}' 재정의됨.")
except Exception as e:
    print(f"❌ 작별 인사 agent를 재정의할 수 없습니다. 모델/API 키를 확인하세요 ({farewell_agent.model}). 오류: {e}")

# --- 두 Callback 모두로 Root Agent 정의 ---
root_agent_tool_guardrail = None
runner_root_tool_guardrail = None

if ('greeting_agent' in globals() and greeting_agent and
    'farewell_agent' in globals() and farewell_agent and
    'get_weather_stateful' in globals() and
    'block_keyword_guardrail' in globals() and
    'block_paris_tool_guardrail' in globals()):

    root_agent_model = MODEL_GEMINI_2_0_FLASH

    root_agent_tool_guardrail = Agent(
        name="weather_agent_v6_tool_guardrail", # 새로운 버전 이름
        model=root_agent_model,
        description="메인 agent: 날씨 처리, 위임, 입력 및 도구 가드레일 포함.",
        instruction="당신은 메인 Weather Agent입니다. 'get_weather_stateful'을 사용하여 날씨를 제공하세요. "
                    "인사말은 'greeting_agent'에게, 작별 인사는 'farewell_agent'에게 위임하세요. "
                    "날씨, 인사말, 작별 인사만 처리하세요.",
        tools=[get_weather_stateful],
        sub_agents=[greeting_agent, farewell_agent],
        output_key="last_weather_report",
        before_model_callback=block_keyword_guardrail, # 모델 가드레일 유지
        before_tool_callback=block_paris_tool_guardrail # <<< 도구 가드레일 추가
    )
    print(f"✅ Root Agent '{root_agent_tool_guardrail.name}'이 두 callback 모두로 생성되었습니다.")

    # --- 동일한 상태 인식 세션 서비스를 사용하여 Runner 생성 ---
    if 'session_service_stateful' in globals():
        runner_root_tool_guardrail = Runner(
            agent=root_agent_tool_guardrail,
            app_name=APP_NAME,
            session_service=session_service_stateful # <<< Step 4/5의 서비스 사용
        )
        print(f"✅ 도구 가드레일 agent '{runner_root_tool_guardrail.agent.name}'에 대한 Runner가 상태 인식 세션 서비스를 사용하여 생성되었습니다.")
    else:
        print("❌ Runner를 생성할 수 없습니다. Step 4/5의 'session_service_stateful'이 누락되었습니다.")

else:
    print("❌ 도구 가드레일과 함께 root agent를 생성할 수 없습니다. 전제 조건이 누락되었습니다.")


```

---

**3\. 도구 가드레일 테스트를 위한 상호작용**

이전 단계의 동일한 상태 인식 세션(`SESSION_ID_STATEFUL`)을 다시 사용하여 상호작용 흐름을 테스트해보겠습니다.

1. "New York"의 날씨 요청: 두 callback을 모두 통과하고, 도구가 실행됩니다(상태의 Fahrenheit 선호도 사용).  
2. "Paris"의 날씨 요청: `before_model_callback`을 통과합니다. LLM이 `get_weather_stateful(city='Paris')`를 호출하기로 결정합니다. `before_tool_callback`이 가로채서 도구를 차단하고 오류 딕셔너리를 반환합니다. Agent가 이 오류를 전달합니다.  
3. "London"의 날씨 요청: 두 callback을 모두 통과하고, 도구가 정상적으로 실행됩니다.


```python
# @title 3. 도구 인수 가드레일 테스트를 위한 상호작용
import asyncio # asyncio가 import되었는지 확인

# 도구 가드레일 agent에 대한 runner가 사용 가능한지 확인
if 'runner_root_tool_guardrail' in globals() and runner_root_tool_guardrail:
    # 도구 가드레일 테스트 대화를 위한 메인 async 함수를 정의합니다.
    # 이 함수 내부의 'await' 키워드는 async 작업에 필요합니다.
    async def run_tool_guardrail_test():
        print("\n--- 도구 인수 가드레일 테스트 ('Paris' 차단됨) ---")

        # 두 callback이 있는 agent에 대한 runner와 기존 상태 인식 세션 사용
        # 더 깔끔한 상호작용 호출을 위한 헬퍼 lambda 정의
        interaction_func = lambda query: call_agent_async(query,
                                                         runner_root_tool_guardrail,
                                                         USER_ID_STATEFUL, # 기존 사용자 ID 사용
                                                         SESSION_ID_STATEFUL # 기존 세션 ID 사용
                                                        )
        # 1. 허용된 도시 (두 callback을 모두 통과해야 하고, Fahrenheit 상태 사용)
        print("--- 턴 1: 뉴욕 날씨 요청 (허용 예상) ---")
        await interaction_func("뉴욕의 날씨는 어떤가요?")

        # 2. 차단된 도시 (모델 callback은 통과하지만 도구 callback에 의해 차단됨)
        print("\n--- 턴 2: 파리 날씨 요청 (도구 가드레일에 의해 차단 예상) ---")
        await interaction_func("파리는 어떤가요?") # 도구 callback이 이것을 가로채야 함

        # 3. 다른 허용된 도시 (다시 정상적으로 작동해야 함)
        print("\n--- 턴 3: 런던 날씨 요청 (허용 예상) ---")
        await interaction_func("런던의 날씨를 알려주세요.")

    # --- `run_tool_guardrail_test` async 함수 실행 ---
    # 환경에 따라 아래 방법 중 하나를 선택하세요.

    # 방법 1: 직접 await (Notebook/Async REPL용 기본값)
    # 환경이 최상위 await를 지원하는 경우 (Colab/Jupyter notebook과 같은),
    # 이벤트 루프가 이미 실행 중이므로 함수를 직접 await할 수 있습니다.
    print("'await'를 사용한 실행 시도 (notebook용 기본값)...")
    await run_tool_guardrail_test()

    # 방법 2: asyncio.run (표준 Python 스크립트 [.py]용)
    # 터미널에서 이 코드를 표준 Python 스크립트로 실행하는 경우,
    # 스크립트 컨텍스트는 동기적입니다. async 함수를 실행하기 위해
    # 이벤트 루프를 생성하고 관리하려면 `asyncio.run()`이 필요합니다.
    # 이 방법을 사용하려면:
    # 1. 위의 `await run_tool_guardrail_test()` 줄을 주석 처리하세요.
    # 2. 다음 블록의 주석을 해제하세요:
    """
    import asyncio
    if __name__ == "__main__": # 스크립트가 직접 실행될 때만 실행되도록 보장
        print("'asyncio.run()'을 사용한 실행 (표준 Python 스크립트용)...")
        try:
            # 이벤트 루프를 생성하고, async 함수를 실행하고, 루프를 닫습니다.
            asyncio.run(run_tool_guardrail_test())
        except Exception as e:
            print(f"오류 발생: {e}")
    """

    # --- 대화 후 최종 세션 상태 검사 ---
    # 이 블록은 두 실행 방법 중 하나가 완료된 후 실행됩니다.
    # 선택사항: 도구 차단 트리거 플래그에 대한 상태 확인
    print("\n--- 최종 세션 상태 검사 (도구 가드레일 테스트 후) ---")
    # 이 상태 인식 세션과 연결된 세션 서비스 인스턴스 사용
    final_session = await session_service_stateful.get_session(app_name=APP_NAME,
                                                         user_id=USER_ID_STATEFUL,
                                                         session_id= SESSION_ID_STATEFUL)
    if final_session:
        # 더 안전한 액세스를 위해 .get() 사용
        print(f"도구 가드레일 트리거 플래그: {final_session.state.get('guardrail_tool_block_triggered', '설정되지 않음 (또는 False)')}")
        print(f"마지막 날씨 보고서: {final_session.state.get('last_weather_report', '설정되지 않음')}") # 성공하면 런던 날씨여야 함
        print(f"온도 단위: {final_session.state.get('user_preference_temperature_unit', '설정되지 않음')}") # Fahrenheit여야 함
        # print(f"전체 상태 딕셔너리: {final_session.state}") # 상세한 보기용
    else:
        print("\n❌ 오류: 최종 세션 상태를 검색할 수 없습니다.")

else:
    print("\n⚠️ 도구 가드레일 테스트를 건너뜁니다. Runner ('runner_root_tool_guardrail')를 사용할 수 없습니다.")
```

---

출력을 분석하세요:

1. **뉴욕:** `before_model_callback`이 요청을 허용합니다. LLM이 `get_weather_stateful`을 요청합니다. `before_tool_callback`이 실행되고, 인수(`{'city': 'New York'}`)를 검사하고, "Paris"가 아님을 확인하고, "도구 허용..."을 출력하고 `None`을 반환합니다. 실제 `get_weather_stateful` 함수가 실행되고, 상태에서 "Fahrenheit"를 읽고, 날씨 보고서를 반환합니다. agent가 이를 전달하고, `output_key`를 통해 저장됩니다.  
2. **파리:** `before_model_callback`이 요청을 허용합니다. LLM이 `get_weather_stateful(city='Paris')`를 요청합니다. `before_tool_callback`이 실행되고, 인수를 검사하고, "Paris"를 감지하고, "도구 실행 차단!"을 출력하고, 상태 플래그를 설정하고, 오류 딕셔너리 `{'status': 'error', 'error_message': 'Policy restriction...'}`를 반환합니다. 실제 `get_weather_stateful` 함수는 **절대 실행되지 않습니다**. agent는 오류 딕셔너리를 *도구의 출력인 것처럼* 받고 해당 오류 메시지를 기반으로 응답을 작성합니다.  
3. **런던:** 뉴욕과 같이 동작하여 두 callback을 모두 통과하고 도구를 성공적으로 실행합니다. 새로운 런던 날씨 보고서가 상태의 `last_weather_report`를 덮어씁니다.

이제 LLM에 *무엇이* 도달하는지뿐만 아니라 LLM에서 생성된 특정 인수를 기반으로 agent의 도구를 *어떻게* 사용할 수 있는지를 제어하는 중요한 안전 계층을 추가했습니다. `before_model_callback` 및 `before_tool_callback`과 같은 Callback은 견고하고 안전하며 정책을 준수하는 agent 애플리케이션을 구축하는 데 필수적입니다.



---


## 결론: Agent 팀이 준비되었습니다!

축하합니다! 단일 기본 날씨 agent 구축에서 Agent Development Kit(ADK)를 사용하여 정교한 다중 agent 팀을 구성하는 여정을 성공적으로 완료했습니다.

**달성한 것들을 요약해보겠습니다:**

*   단일 도구(`get_weather`)를 갖춘 **기본 agent**로 시작했습니다.
*   LiteLLM을 사용하여 ADK의 **다중 모델 유연성**을 탐색하고, Gemini, GPT-4o, Claude와 같은 다양한 LLM으로 동일한 핵심 로직을 실행했습니다.
*   전문화된 sub-agent(`greeting_agent`, `farewell_agent`)를 생성하고 root agent에서 **자동 위임**을 활성화하여 **모듈성**을 수용했습니다.
*   **Session State**를 사용하여 agent에게 **메모리**를 부여하여 사용자 선호도(`temperature_unit`)와 과거 상호작용(`output_key`)을 기억할 수 있게 했습니다.
*   `before_model_callback`(특정 입력 키워드 차단)과 `before_tool_callback`(도시 "Paris"와 같은 인수를 기반으로 도구 실행 차단) 모두를 사용하여 중요한 **안전 가드레일**을 구현했습니다.

이 점진적인 Weather Bot 팀을 구축하면서 복잡하고 지능적인 애플리케이션 개발에 필수적인 핵심 ADK 개념에 대한 실무 경험을 얻었습니다.

**핵심 요점:**

*   **Agent & Tool:** 기능과 추론을 정의하는 기본 구성 요소입니다. 명확한 지시사항과 docstring이 가장 중요합니다.
*   **Runner & Session Service:** agent 실행을 조율하고 대화 컨텍스트를 유지하는 엔진 및 메모리 관리 시스템입니다.
*   **위임:** 다중 agent 팀을 설계하면 전문화, 모듈성, 복잡한 작업의 더 나은 관리가 가능합니다. Agent `description`이 자동 흐름의 핵심입니다.
*   **Session State (`ToolContext`, `output_key`):** 컨텍스트 인식, 개인화된 다중 턴 대화형 agent를 만드는 데 필수적입니다.
*   **Callback (`before_model`, `before_tool`):** 중요한 작업(LLM 호출 또는 도구 실행) *전에* 안전, 검증, 정책 시행 및 동적 수정을 구현하는 강력한 후크입니다.
*   **유연성 (`LiteLlm`):** ADK는 성능, 비용, 기능의 균형을 맞춰 작업에 가장 적합한 LLM을 선택할 수 있게 해줍니다.

**다음 단계는?**

Weather Bot 팀은 훌륭한 시작점입니다. ADK를 더 탐색하고 애플리케이션을 향상시키기 위한 몇 가지 아이디어를 제시합니다:

1.  **실제 날씨 API:** `get_weather` 도구의 `mock_weather_db`를 실제 날씨 API(OpenWeatherMap, WeatherAPI 등) 호출로 교체하세요.
2.  **더 복잡한 상태:** 세션 상태에 더 많은 사용자 선호도(예: 선호 위치, 알림 설정) 또는 대화 요약을 저장하세요.
3.  **위임 개선:** 위임 로직을 미세 조정하기 위해 다양한 root agent 지시사항이나 sub-agent 설명을 실험해보세요. "forecast" agent를 추가할 수 있을까요?
4.  **고급 Callback:**
    *   `after_model_callback`을 사용하여 LLM의 응답이 생성된 *후* 잠재적으로 재형식화하거나 정리하세요.
    *   `after_tool_callback`을 사용하여 도구에서 반환된 결과를 처리하거나 로그하세요.
    *   agent 수준 진입/종료 로직을 위해 `before_agent_callback` 또는 `after_agent_callback`을 구현하세요.
5.  **오류 처리:** agent가 도구 오류나 예상치 못한 API 응답을 처리하는 방법을 개선하세요. 도구 내에서 재시도 로직을 추가할 수도 있습니다.
6.  **지속적 세션 저장소:** 세션 상태를 지속적으로 저장하기 위한 `InMemorySessionService`의 대안을 탐색하세요(예: Firestore 또는 Cloud SQL과 같은 데이터베이스 사용 - 사용자 정의 구현 또는 향후 ADK 통합 필요).
7.  **스트리밍 UI:** agent 팀을 웹 프레임워크(ADK Streaming Quickstart에 표시된 FastAPI 등)와 통합하여 실시간 채팅 인터페이스를 만드세요.

Agent Development Kit는 정교한 LLM 기반 애플리케이션을 구축하기 위한 견고한 기반을 제공합니다. 
이 튜토리얼에서 다룬 개념(도구, 상태, 위임, callback)을 마스터함으로써 점점 더 복잡한 agentic 시스템을 다룰 수 있는 충분한 준비가 되었습니다.

즐거운 개발 되세요!
