##################################################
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
##################################################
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
##################################################
# **1\. Tool 정의 (`get_weather`)**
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

##################################################
# **2\. Agent 정의 (`weather_agent`)**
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
##################################################
# **3\. Runner 및 Session Service 설정**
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
##################################################
# **4\. Agent와 상호작용**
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
##################################################
# **5\. 대화 실행**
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
##################################################
# **1\. `LiteLlm` Import**
from google.adk.models.lite_llm import LiteLlm
##################################################
# **2\. 다중 모델 Agent 정의 및 테스트**

### 먼저 OpenAI의 GPT-4o를 사용하는 agent를 생성하고 테스트해봅시다.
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


### 다음으로 Anthropic의 Claude Sonnet에 대해서도 동일하게 수행하겠습니다.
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

##################################################
# **1\. Sub-Agent용 도구 정의**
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

##################################################
# **2\. Sub-Agent 정의 (인사말 및 작별 인사)**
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

##################################################
# **3\. Sub-Agent와 함께 Root Agent 정의 (Weather Agent v2)**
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

##################################################
# **4\. Agent 팀과 상호작용**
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

##################################################
# **1\. 새로운 Session Service 및 상태 초기화**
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
    
##################################################
# **2\. 상태 인식 날씨 도구 생성 (`get_weather_stateful`)**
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

##################################################
# **3\. Sub-Agent 재정의 및 Root Agent 업데이트**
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

##################################################
# **4\. 상태 흐름 상호작용 및 테스트**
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

##################################################
# **1\. 가드레일 Callback 함수 정의**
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

##################################################
# **2\. Root Agent를 Callback 사용하도록 업데이트**
# ...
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
# ...
##################################################
# **3\. 가드레일 테스트를 위한 상호작용**
##################################################
# **1\. 도구 가드레일 Callback 함수 정의**
##################################################
# **2\. Root Agent를 두 Callback 모두 사용하도록 업데이트**
##################################################
##################################################
##################################################
##################################################