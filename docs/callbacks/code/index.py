from google.adk.agents import LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmResponse, LlmRequest
from typing import Optional

# --- Callback function 정의 ---
def my_before_model_logic(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    print(f"Callback running before model call for agent: {callback_context.agent_name}")
    # ... custom logic 여기에 ...
    return None # model call 진행 허용

# --- Agent 생성 중에 등록 ---
my_agent = LlmAgent(
    name="MyCallbackAgent",
    model="gemini-2.0-flash", # 또는 원하는 model
    instruction="Be helpful.",
    # 기타 agent parameters...
    before_model_callback=my_before_model_logic # function을 여기에 전달
)
# --8<-- [end:callback_basic]

APP_NAME = "guardrail_app"
USER_ID = "user_1"
SESSION_ID = "session_001"

from google.adk.runners import Runner
from google.genai import types 
from google.adk.sessions import InMemorySessionService

# Session과 Runner 설정
async def setup_session_and_runner():
    session_service = InMemorySessionService()
    session = await session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID)
    runner = Runner(agent=my_agent, app_name=APP_NAME, session_service=session_service)
    return session, runner

# Agent 상호작용
async def call_agent_async(query):
    content = types.Content(role='user', parts=[types.Part(text=query)])
    session, runner = await setup_session_and_runner()
    events = runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content)

    async for event in events:
        if event.is_final_response():
            final_response = event.content.parts[0].text
            print("Agent Response: ", final_response)

# 참고: Colab에서는 top level에서 직접 'await' 사용 가능
# 이 코드를 독립 실행 Python script로 실행하면 asyncio.run() 사용하거나 event loop를 관리해야 함
await call_agent_async("write a short joke")
