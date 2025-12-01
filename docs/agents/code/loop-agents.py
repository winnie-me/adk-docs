import asyncio
import os
from google.adk.agents import LoopAgent, LlmAgent, BaseAgent, SequentialAgent
from google.genai import types
from google.adk.runners import InMemoryRunner
from google.adk.agents.invocation_context import InvocationContext
from google.adk.tools.tool_context import ToolContext
from typing import AsyncGenerator, Optional
from google.adk.events import Event, EventActions

# --- 상수 정의 ---
APP_NAME = "doc_writing_app_v3" # 새 App 이름
USER_ID = "dev_user_01"
SESSION_ID_BASE = "loop_exit_tool_session" # 새 기본 Session ID
GEMINI_MODEL = "gemini-2.0-flash"
STATE_INITIAL_TOPIC = "initial_topic"

# --- State 키 ---
STATE_CURRENT_DOC = "current_document"
STATE_CRITICISM = "criticism"
# Critic이 completion을 알리기 위해 사용할 정확한 문구 정의
COMPLETION_PHRASE = "No major issues found."

# --- Tool 정의 ---
def exit_loop(tool_context: ToolContext):
  """critique가 더 이상 변경이 필요 없음을 나타낼 때만 이 함수를 호출하여 iterative process 종료를 알림"""
  print(f"  [Tool Call] exit_loop triggered by {tool_context.agent_name}")
  tool_context.actions.escalate = True
  # tools는 일반적으로 JSON-serializable 출력을 반환해야 하므로 빈 dict 반환
  return {}

# --- Agent 정의 ---

# STEP 1: 초기 Writer Agent (처음에 한 번만 실행)
initial_writer_agent = LlmAgent(
    name="InitialWriterAgent",
    model=GEMINI_MODEL,
    include_contents='none',
    # MODIFIED Instruction: 약간 더 발전된 시작을 요청
    instruction=f"""You are a Creative Writing Assistant tasked with starting a story.
    Write the *first draft* of a short story (aim for 2-4 sentences).
    Base the content *only* on the topic provided below. Try to introduce a specific element (like a character, a setting detail, or a starting action) to make it engaging.
    Topic: {{initial_topic}}

    Output *only* the story/document text. Do not add introductions or explanations.
""",
    description="Writes the initial document draft based on the topic, aiming for some initial substance.",
    output_key=STATE_CURRENT_DOC
)

# STEP 2a: Critic Agent (Refinement Loop 내부)
critic_agent_in_loop = LlmAgent(
    name="CriticAgent",
    model=GEMINI_MODEL,
    include_contents='none',
    # MODIFIED Instruction: 더 세밀한 completion 기준, 명확한 개선 경로 찾기
    instruction=f"""You are a Constructive Critic AI reviewing a short document draft (typically 2-6 sentences). Your goal is balanced feedback.

    **Document to Review:**
    ```
    {{current_document}}
    ```

    **Task:**
    Review the document for clarity, engagement, and basic coherence according to the initial topic (if known).

    IF you identify 1-2 *clear and actionable* ways the document could be improved to better capture the topic or enhance reader engagement (e.g., "Needs a stronger opening sentence", "Clarify the character's goal"):
    Provide these specific suggestions concisely. Output *only* the critique text.

    ELSE IF the document is coherent, addresses the topic adequately for its length, and has no glaring errors or obvious omissions:
    Respond *exactly* with the phrase "{COMPLETION_PHRASE}" and nothing else. It doesn't need to be perfect, just functionally complete for this stage. Avoid suggesting purely subjective stylistic preferences if the core is sound.

    Do not add explanations. Output only the critique OR the exact completion phrase.
""",
    description="Reviews the current draft, providing critique if clear improvements are needed, otherwise signals completion.",
    output_key=STATE_CRITICISM
)


# STEP 2b: Refiner/Exiter Agent (Refinement Loop 내부)
refiner_agent_in_loop = LlmAgent(
    name="RefinerAgent",
    model=GEMINI_MODEL,
    # placeholders를 통해 state에만 의존
    include_contents='none',
    instruction=f"""You are a Creative Writing Assistant refining a document based on feedback OR exiting the process.
    **Current Document:**
    ```
    {{current_document}}
    ```
    **Critique/Suggestions:**
    {{criticism}}

    **Task:**
    Analyze the 'Critique/Suggestions'.
    IF the critique is *exactly* "{COMPLETION_PHRASE}":
    You MUST call the 'exit_loop' function. Do not output any text.
    ELSE (the critique contains actionable feedback):
    Carefully apply the suggestions to improve the 'Current Document'. Output *only* the refined document text.

    Do not add explanations. Either output the refined document OR call the exit_loop function.
""",
    description="Refines the document based on critique, or calls exit_loop if critique indicates completion.",
    tools=[exit_loop], # exit_loop tool 제공
    output_key=STATE_CURRENT_DOC # state['current_document']를 refactored 버전으로 덮어쓰기
)


# STEP 2: Refinement Loop Agent
refinement_loop = LoopAgent(
    name="RefinementLoop",
    # Agent 순서가 중요: Critique 먼저, 그다음 Refine/Exit
    sub_agents=[
        critic_agent_in_loop,
        refiner_agent_in_loop,
    ],
    max_iterations=5 # loop 제한
)

# STEP 3: 전체 Sequential Pipeline
# ADK tools 호환성을 위해 root agent는 `root_agent`라는 이름이어야 함
root_agent = SequentialAgent(
    name="IterativeWritingPipeline",
    sub_agents=[
        initial_writer_agent, # 먼저 실행하여 초기 doc 생성
        refinement_loop       # 그다음 critique/refine loop 실행
    ],
    description="Writes an initial document and then iteratively refines it with critique using an exit tool."
)
# --8<-- [end:init]


# --- Notebooks/Scripts에서 Agent 실행 ---
runner = InMemoryRunner(agent=root_agent, app_name=APP_NAME)
print(f"InMemoryRunner created for agent '{root_agent.name}'.")


# Interaction function (agent 이름과 flow를 보여주도록 수정)
async def call_pipeline_async(initial_topic: str, user_id: str, session_id: str):
    print(f"\n--- Starting Iterative Writing Pipeline (Exit Tool) for topic: '{initial_topic}' ---")
    session_service = runner.session_service
    initial_state = {STATE_INITIAL_TOPIC: initial_topic}
    # run_async 전에 명시적으로 session 생성/확인
    session = session_service.get_session(app_name=APP_NAME, user_id=user_id, session_id=session_id)
    if not session:
        print(f"  Session '{session_id}' not found, creating with initial state...")
        session = session_service.create_session(app_name=APP_NAME, user_id=user_id, session_id=session_id, state=initial_state)
        print(f"  Session '{session_id}' created.")
    else:
        print(f"  Session '{session_id}' exists. Resetting state for new run.")
        try:
            # session ID 재사용 시 iterative state 초기화
            stored_session = session_service.sessions[APP_NAME][user_id][session_id]
            stored_session.state = {STATE_INITIAL_TOPIC: initial_topic} # state 리셋
        except KeyError: pass # get_session이 성공했다면 발생하지 않아야 함

    initial_message = types.Content(role='user', parts=[types.Part(text="Start the writing pipeline.")])
    loop_iteration = 0
    pipeline_finished_via_exit = False
    last_known_doc = "No document generated." # 마지막 document 출력 저장

    try:
        async for event in runner.run_async(user_id=user_id, session_id=session_id, new_message=initial_message):
            author_name = event.author or "System"
            is_final = event.is_final_response()
            print(f"  [Event] From: {author_name}, Final: {is_final}")

            # 각 메인 agent가 완료될 때 출력 표시
            if is_final and event.content and event.content.parts:
                output_text = event.content.parts[0].text.strip()

                if author_name == initial_writer_agent.name:
                    print(f"\n[Initial Draft] By {author_name} ({STATE_CURRENT_DOC}):")
                    print(output_text)
                    last_known_doc = output_text
                elif author_name == critic_agent_in_loop.name:
                    loop_iteration += 1
                    print(f"\n[Loop Iteration {loop_iteration}] Critique by {author_name} ({STATE_CRITICISM}):")
                    print(output_text)
                    print(f"  (Saving to state key '{STATE_CRITICISM}')")
                elif author_name == refiner_agent_in_loop.name:
                    # 실제로 refine된 경우에만 출력 (exit_loop를 호출하지 않은 경우)
                    if not event.actions.escalate: # 이 event의 actions에서 exit가 트리거되지 않았는지 확인
                        print(f"[Loop Iteration {loop_iteration}] Refinement by {author_name} ({STATE_CURRENT_DOC}):")
                        print(output_text)
                        last_known_doc = output_text
                        print(f"  (Overwriting state key '{STATE_CURRENT_DOC}')")

            # exit_loop tool의 escalation에 의해 loop가 종료되었는지 확인
            # 참고: escalation action은 *tool response* event나
            # summarization이 발생하는 경우 *subsequent model response*에 연결될 수 있음
            # RefinerAgent가 tool을 호출하는지( tool의 print 문으로 표시) 또는 max iterations에 도달했는지로
            # loop 종료를 감지함
            if event.actions and event.actions.escalate:
                 # internal escalation propagation인 경우 여기서 author를 확실히 알 수 없음
                 print(f"\n--- Refinement Loop terminated (Escalation detected) ---")
                 pipeline_finished_via_exit = True
                 # escalation이 감지되면 event processing loop 종료
                 # LoopAgent가 더 이상 내부 events를 yield하지 않아야 하기 때문
                 break

            elif event.error_message:
                 print(f"  -> Error from {author_name}: {event.error_message}")
                 break # 에러 시 중단

    except Exception as e: print(f"\n❌ An error occurred during agent execution: {e}")

    # exit_loop가 (추정으로) 호출되었는지에 따라 최종 상태 결정
    if pipeline_finished_via_exit:
        print(f"\n--- Pipeline Finished (Terminated by exit_loop) ---")
    else:
        print(f"\n--- Pipeline Finished (Max iterations {refinement_loop.max_iterations} reached or error) ---")

    print(f"Final Document Output:\n{last_known_doc}")

    # 최종 state 조회
    final_session_object = runner.session_service.get_session(app_name=APP_NAME,user_id=user_id, session_id=session_id)
    print("\n--- Final Session State ---")
    if final_session_object: print(final_session_object.state)
    else: print("State not found (Final session object could not be retrieved).")
    print("-" * 30)


topic = "a robot developing unexpected emotions"
# topic = "the challenges of communicating with a plant-based alien species"


session_id = f"{SESSION_ID_BASE}_{hash(topic) % 1000}" # 고유한 session ID

# Colab/Jupyter에서:
await call_pipeline_async(topic, user_id=USER_ID, session_id=session_id)

# 독립 실행 Python script 또는 await가 지원되지 않는 경우:
# asyncio.run(call_pipeline_async(topic, user_id=USER_ID, session_id=session_id))
