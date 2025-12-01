from google.adk.agents.parallel_agent import ParallelAgent
from google.adk.agents.llm_agent import LlmAgent
# 병렬 및 merge 단계를 orchestrate하기 위해 SequentialAgent import
from google.adk.agents.sequential_agent import SequentialAgent
# 로컬 테스트/프로토타이핑용 InMemoryRunner 사용
from google.adk.runners import InMemoryRunner
from google.adk.tools import google_search
from google.genai import types

# --- 설정 ---
APP_NAME = "parallel_research_app"
USER_ID = "research_user_01"
SESSION_ID = "parallel_research_session_with_merge"
GEMINI_MODEL = "gemini-2.0-flash"


# --8<-- [start:init]
# Part of agent.py --> 설정 방법은 https://google.github.io/adk-docs/get-started/quickstart/ 참조
# --- 1. Researcher Sub-Agent 정의 (병렬로 실행될 것들) ---

# Researcher 1: 재생 가능 에너지
researcher_agent_1 = LlmAgent(
    name="RenewableEnergyResearcher",
    model=GEMINI_MODEL,
    instruction="""You are an AI Research Assistant specializing in energy.
Research the latest advancements in 'renewable energy sources'.
Use the Google Search tool provided.
Summarize your key findings concisely (1-2 sentences).
Output *only* the summary.
""",
    description="Researches renewable energy sources.",
    tools=[google_search],
    # merger agent를 위해 state에 결과 저장
    output_key="renewable_energy_result"
)

# Researcher 2: 전기 차량
researcher_agent_2 = LlmAgent(
    name="EVResearcher",
    model=GEMINI_MODEL,
    instruction="""You are an AI Research Assistant specializing in transportation.
Research the latest developments in 'electric vehicle technology'.
Use the Google Search tool provided.
Summarize your key findings concisely (1-2 sentences).
Output *only* the summary.
""",
    description="Researches electric vehicle technology.",
    tools=[google_search],
    # merger agent를 위해 state에 결과 저장
    output_key="ev_technology_result"
)

# Researcher 3: 탄소 포집
researcher_agent_3 = LlmAgent(
    name="CarbonCaptureResearcher",
    model=GEMINI_MODEL,
    instruction="""You are an AI Research Assistant specializing in climate solutions.
Research the current state of 'carbon capture methods'.
Use the Google Search tool provided.
Summarize your key findings concisely (1-2 sentences).
Output *only* the summary.
""",
    description="Researches carbon capture methods.",
    tools=[google_search],
    # merger agent를 위해 state에 결과 저장
    output_key="carbon_capture_result"
)

# --- 2. ParallelAgent 생성 (researchers를 동시에 실행) ---
# 이 agent는 researchers의 concurrent execution을 orchestrate함
# 모든 researchers가 완료되고 state에 결과를 저장하면 종료됨
parallel_research_agent = ParallelAgent(
    name="ParallelWebResearchAgent",
    sub_agents=[researcher_agent_1, researcher_agent_2, researcher_agent_3],
    description="Runs multiple research agents in parallel to gather information."
)

# --- 3. Merger Agent 정의 (병렬 agents *이후*에 실행) ---
# 이 agent는 parallel agents가 session state에 저장한 결과를 가져와서
# attributions와 함께 단일, 구조화된 응답으로 합성함
merger_agent = LlmAgent(
    name="SynthesisAgent",
    model=GEMINI_MODEL,  # Or potentially a more powerful model if needed for synthesis
    instruction="""You are an AI Assistant responsible for combining research findings into a structured report.

Your primary task is to synthesize the following research summaries, clearly attributing findings to their source areas. Structure your response using headings for each topic. Ensure the report is coherent and integrates the key points smoothly.

**Crucially: Your entire response MUST be grounded *exclusively* on the information provided in the 'Input Summaries' below. Do NOT add any external knowledge, facts, or details not present in these specific summaries.**

**Input Summaries:**

*   **Renewable Energy:**
    {renewable_energy_result}

*   **Electric Vehicles:**
    {ev_technology_result}

*   **Carbon Capture:**
    {carbon_capture_result}

**Output Format:**

## Summary of Recent Sustainable Technology Advancements

### Renewable Energy Findings
(Based on RenewableEnergyResearcher's findings)
[Synthesize and elaborate *only* on the renewable energy input summary provided above.]

### Electric Vehicle Findings
(Based on EVResearcher's findings)
[Synthesize and elaborate *only* on the EV input summary provided above.]

### Carbon Capture Findings
(Based on CarbonCaptureResearcher's findings)
[Synthesize and elaborate *only* on the carbon capture input summary provided above.]

### Overall Conclusion
[Provide a brief (1-2 sentence) concluding statement that connects *only* the findings presented above.]

Output *only* the structured report following this format. Do not include introductory or concluding phrases outside this structure, and strictly adhere to using only the provided input summary content.
""",
    description="Combines research findings from parallel agents into a structured, cited report, strictly grounded on provided inputs.",
    # No tools needed for merging
    # No output_key needed here, as its direct response is the final output of the sequence
)


# --- 4. SequentialAgent 생성 (전체 flow를 orchestrate) ---
# 실행될 main agent. 먼저 ParallelAgent를 실행하여 state를 채우고,
# 그다음 MergerAgent를 실행하여 최종 출력을 생성함
sequential_pipeline_agent = SequentialAgent(
    name="ResearchAndSynthesisPipeline",
    # 먼저 병렬 research 실행, 그다음 merge
    sub_agents=[parallel_research_agent, merger_agent],
    description="Coordinates parallel research and synthesizes the results."
)

root_agent = sequential_pipeline_agent
# --8<-- [end:init]

# # --- 5. Agent 실행 (로컬 테스트용 InMemoryRunner 사용) 이는 Notebooks와 script 파일에서 작동함 ---

# InMemoryRunner 사용: 빠른 프로토타이핑 및 로컬 테스트에 이상적
runner = InMemoryRunner(agent=root_agent, app_name=APP_NAME)
print(f"InMemoryRunner created for agent '{root_agent.name}'.")

# 실행을 위해 session instance를 생성하기 위해
# session service(InMemoryRunner에 포함됨)에 대한 access가 여전히 필요함
session_service = runner.session_service
session = session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID)
print(f"Session '{SESSION_ID}' created for direct run.")


async def call_sequential_pipeline(query: str, user_id: str, session_id: str):
    """
    sequential agent pipeline을 호출하는 helper async function
    parallel agents의 중간 결과와 최종 merged 응답을 출력
    """
    print(f"\n--- Running Research & Synthesis Pipeline for query: '{query}' ---")
    # 초기 query는 주로 pipeline을 트리거함; 이 예제에서는 research topics가 agents에 고정됨
    content = types.Content(role='user', parts=[types.Part(text=query)])
    final_response_text = None
    # 어떤 researchers가 보고했는지 추적
    researcher_outputs = {}
    researcher_names = {"RenewableEnergyResearcher", "EVResearcher", "CarbonCaptureResearcher"}
    merger_agent_name = "SynthesisAgent" # sequence에서 마지막 agent의 이름

    print("Starting pipeline...")
    try:
        async for event in runner.run_async(
            user_id=user_id, session_id=session_id, new_message=content
        ):
            author_name = event.author or "System"
            is_final = event.is_final_response()
            print(f"  [Event] From: {author_name}, Final: {is_final}") # Basic event logging

            # researcher agents 중 하나의 final response인지 확인
            if is_final and author_name in researcher_names and event.content and event.content.parts:
                researcher_output = event.content.parts[0].text.strip()
                if author_name not in researcher_outputs: # researcher당 한 번만 출력
                    print(f"    -> Intermediate Result from {author_name}: {researcher_output}")
                    researcher_outputs[author_name] = researcher_output

            # merger agent의 final response인지 확인 (sequence에서 마지막 agent)
            elif is_final and author_name == merger_agent_name and event.content and event.content.parts:
                 final_response_text = event.content.parts[0].text.strip()
                 print(f"\n<<< Final Synthesized Response (from {author_name}):\n{final_response_text}")
                 # sequence에서 마지막 agent이므로 final response 후 break 가능
                 break

            elif event.is_error():
                 print(f"  -> Error from {author_name}: {event.error_message}")

        if final_response_text is None:
             print("<<< Pipeline finished but did not produce the expected final text response from the SynthesisAgent.")

    except Exception as e:
        print(f"\n❌ An error occurred during agent execution: {e}")



initial_trigger_query = "Summarize recent sustainable tech advancements."

# Colab/Jupyter에서:
await call_sequential_pipeline(initial_trigger_query, user_id=USER_ID, session_id=SESSION_ID)

# 독립 실행 Python script 또는 await가 지원되지 않는 경우:
# import asyncio
# asyncio.run(call_sequential_pipeline(initial_trigger_query, user_id=USER_ID, session_id=SESSION_ID))
