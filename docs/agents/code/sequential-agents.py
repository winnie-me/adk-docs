from typing import Optional
from google.adk.agents.sequential_agent import SequentialAgent
from google.adk.agents.llm_agent import LlmAgent
from google.adk.runners import InMemoryRunner
from google.genai import types
# Change 1: InMemoryRunner를 사용 (Runner/InMemorySessionService 대신)

# --- 상수 정의 ---
APP_NAME = "code_pipeline_app"
USER_ID = "dev_user_01"
SESSION_ID = "pipeline_session_02" # 각 실행마다 고유한 session ID 사용 권장
GEMINI_MODEL = "gemini-2.0-flash"


# --8<-- [start:init]
# Part of agent.py --> 설정 방법은 https://google.github.io/adk-docs/get-started/quickstart/ 참조

# --- 1. 파이프라인 단계별 Sub-Agent 정의 ---

# Code Writer Agent
# 초기 명세서(user query)를 받아서 코드를 작성
code_writer_agent = LlmAgent(
    name="CodeWriterAgent",
    model=GEMINI_MODEL,
    # Change 3: 개선된 instruction
    instruction="""You are a Python Code Generator.
Based *only* on the user's request, write Python code that fulfills the requirement.
Output *only* the complete Python code block, enclosed in triple backticks (```python ... ```). 
Do not add any other text before or after the code block.
""",
    description="Writes initial Python code based on a specification.",
    output_key="generated_code" # 출력을 state['generated_code']에 저장
)

# Code Reviewer Agent
# 이전 agent가 생성한 코드(state에서 읽음)를 검토하고 피드백 제공
code_reviewer_agent = LlmAgent(
    name="CodeReviewerAgent",
    model=GEMINI_MODEL,
    # Change 3: 개선된 instruction, state key injection을 올바르게 사용
    instruction="""You are an expert Python Code Reviewer. 
    Your task is to provide constructive feedback on the provided code.

    **Code to Review:**
    ```python
    {generated_code}
    ```

**Review Criteria:**
1.  **Correctness:** Does the code work as intended? Are there logic errors?
2.  **Readability:** Is the code clear and easy to understand? Follows PEP 8 style guidelines?
3.  **Efficiency:** Is the code reasonably efficient? Any obvious performance bottlenecks?
4.  **Edge Cases:** Does the code handle potential edge cases or invalid inputs gracefully?
5.  **Best Practices:** Does the code follow common Python best practices?

**Output:**
Provide your feedback as a concise, bulleted list. Focus on the most important points for improvement.
If the code is excellent and requires no changes, simply state: "No major issues found."
Output *only* the review comments or the "No major issues" statement.
""",
    description="Reviews code and provides feedback.",
    output_key="review_comments", # 출력을 state['review_comments']에 저장
)


# Code Refactorer Agent
# 원본 코드와 review comments(state에서 읽음)를 받아서 코드를 리팩토링
code_refactorer_agent = LlmAgent(
    name="CodeRefactorerAgent",
    model=GEMINI_MODEL,
    # Change 3: 개선된 instruction, state key injection을 올바르게 사용
    instruction="""You are a Python Code Refactoring AI.
Your goal is to improve the given Python code based on the provided review comments.

  **Original Code:**
  ```python
  {generated_code}
  ```

  **Review Comments:**
  {review_comments}

**Task:**
Carefully apply the suggestions from the review comments to refactor the original code.
If the review comments state "No major issues found," return the original code unchanged.
Ensure the final code is complete, functional, and includes necessary imports and docstrings.

**Output:**
Output *only* the final, refactored Python code block, enclosed in triple backticks (```python ... ```). 
Do not add any other text before or after the code block.
""",
    description="Refactors code based on review comments.",
    output_key="refactored_code", # 출력을 state['refactored_code']에 저장
)


# --- 2. SequentialAgent 생성 ---
# sub_agents를 순서대로 실행하여 파이프라인을 orchestrate하는 agent
code_pipeline_agent = SequentialAgent(
    name="CodePipelineAgent",
    sub_agents=[code_writer_agent, code_reviewer_agent, code_refactorer_agent],
    description="Executes a sequence of code writing, reviewing, and refactoring.",
    # 제공된 순서대로 agents 실행: Writer -> Reviewer -> Refactorer
)

# ADK tools 호환성을 위해 root agent는 `root_agent`라는 이름이어야 함
root_agent = code_pipeline_agent
# --8<-- [end:init]

# --- 3. Agent 실행 (로컬 테스트용 InMemoryRunner 사용) ---

# InMemoryRunner 사용
runner = InMemoryRunner(agent=root_agent, app_name=APP_NAME)
print(f"InMemoryRunner created for agent '{root_agent.name}'.")


# --- Interaction Function ---
async def call_code_pipeline(query: str, user_id: str, session_id: str) -> Optional[str]:
    """주어진 query에 대해 code pipeline을 실행하고 중간/최종 단계를 출력"""
    print(f"\n{'='*15} Running Code Pipeline for Query: '{query}' {'='*15}")
    print(f"Attempting to use Session ID: {session_id}")
    content = types.Content(role='user', parts=[types.Part(text=query)])
    final_code = None
    pipeline_step_outputs = {}

    # --- run_async 전에 명시적으로 Session 생성/확인 ---
    session_service = runner.session_service
    session = session_service.create_session(app_name=APP_NAME, user_id=user_id, session_id=session_id)
  
    # --- Agent 실행 ---
    async for event in runner.run_async(
        user_id=user_id, session_id=session_id, new_message=content
    ):
        author_name = event.author or "System"
        is_final = event.is_final_response()

        if is_final and event.content and event.content.parts:
            output_text = event.content.parts[0].text.strip()
            pipeline_step_outputs[author_name] = output_text

            print(f"\n--- Output from: {author_name} ---")
            print(output_text)
            print("-" * (len(author_name) + 18))

            if author_name == code_refactorer_agent.name:
                final_code = output_text

        elif event.error_message:
              # 에러 로그 출력하되 가능하면 loop 계속 진행
              print(f"  -> Error from {author_name}: {event.error_message}")

    if final_code is None:
        print("\nPipeline did not produce final refactored code.")

    # --- 최종 State 조회 ---
    print("\n--- Attempting to retrieve Final Session State ---")
    final_session_object = None
    try:
        # 내부 session_service를 통해 올바른 method 사용
        final_session_object = runner.session_service.get_session(
            app_name=APP_NAME, user_id=user_id, session_id=session_id
        )
    except Exception as e:
         print(f"   -> Error retrieving final session object: {e}")

    if final_session_object:
        print(final_session_object.state) # .state 속성에 접근
    else:
        print("State not found (Final session object could not be retrieved).")
    print("=" * 50)

    return final_code


query = "Write a Python function to calculate the factorial of a number using recursion."
# query = "Create a simple Python class for a 'Book' with attributes title and author."
# query = "Generate a Python function that takes a list of numbers and returns the sum of squares."
# query = "Write a Python script to read the first line of a text file named 'input.txt'."

# Colab/Jupyter에서:
await call_code_pipeline(query, user_id=USER_ID, session_id=SESSION_ID)

# 독립 실행 Python script 또는 await가 지원되지 않는 경우:
# asyncio.run(call_code_pipeline(query, user_id=USER_ID, session_id=SESSION_ID))