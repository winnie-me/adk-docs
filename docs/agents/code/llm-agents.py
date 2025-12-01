    from typing import ClassVar, List, Literal, Optional, Type, Union
from google.adk.agents import BaseAgent, LlmAgent
from google.adk.agents.common_configs import CodeConfig
from google.adk.agents.llm_agent import InstructionProvider
from google.genai import types
    # Example: Defining the basic identity
capital_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="capital_agent",
        description="Answers user questions about the capital city of a given country."
        # instruction and tools will be added next
    )
#####################################################
    # Example: Adding instructions
    capital_agent = LlmAgent(
        model="gemini-2.0-flash",
        name="capital_agent",
        description="Answers user questions about the capital city of a given country.",
        instruction="""You are an agent that provides the capital city of a country.
    When a user asks for the capital of a country:
    1. Identify the country name from the user's query.
    2. Use the `get_capital_city` tool to find the capital.
    3. Respond clearly to the user, stating the capital city.
    Example Query: "What's the capital of {country}?"
    Example Response: "The capital of France is Paris."
    """,
        # tools will be added next
    )
#####################################################
    from google.adk.agents.base_agent_config import BaseAgentConfig
from google.adk.agents.llm_agent_config import LlmAgentConfig
from pydantic import BaseModel, ConfigDict, Field
    
    class CapitalOutput(BaseModel):
        capital: str = Field(description="The capital of the country.")
    
    structured_capital_agent = LlmAgent(
        # ... name, model, description
        instruction="""You are a Capital Information Agent. Given a country, respond ONLY with a JSON object containing the capital. Format: {"capital": "capital_name"}""",
        output_schema=CapitalOutput, # Enforce JSON output
        output_key="found_capital"  # Store result in state['found_capital']
        # Cannot use tools=[get_capital_city] effectively here
    )
#####################################################
    stateless_agent = LlmAgent(
        # ... other params
        include_contents='none'
    )
#####################################################
#####################################################
#####################################################
#####################################################
class LlmAgent(BaseAgent):
  """LLM-based Agent."""

  model: Union[str, BaseLlm] = ''
  """agent에서 사용할 model.

  설정하지 않으면, agent는 상위 agent(ancestor)로부터 model을 상속받음.
  """

  config_type: ClassVar[Type[BaseAgentConfig]] = LlmAgentConfig
  """이 agent의 config type."""

  instruction: Union[str, InstructionProvider] = ''
  """LLM model을 위한 동적 instruction. agent behavior를 가이드함.

  이 instruction에서는 {variable_name} 형태의 placeholder를 사용할 수 있고,
  런타임에 session state 및 context로 치환됨.

  **static_instruction에 따라 동작이 달라짐:**
  - static_instruction이 None이면: instruction은 system_instruction으로 전달됨
  - static_instruction이 있으면: instruction은 요청의 user content로 전달됨

  이렇게 하면 static content(static_instruction)가 prompt의 앞부분에 위치해
  context cache 최적화에 유리하고, 그 다음에 동적 content(instruction)가 옴.
  """

  global_instruction: Union[str, InstructionProvider] = ''
  """agent 트리 전체에 적용되는 instruction.

  오직 루트 agent의 global_instruction만 동작함.

  예시: global_instruction을 활용해서 모든 agent에 identity나 personality 통일 가능
  """

  static_instruction: Optional[types.Content] = None
  """system_instruction 맨 앞에 그대로 실리는 static instruction.

  변하지 않고, placeholder를 포함하지 않는(고정된) 내용을 넣기 위한 필드.
  가공이나 치환 없이 model에 바로 전달됨.

  주로 context cache 최적화를 위한 용도. static_instruction이 요청 앞부분에 들어가
  고정된 내용의 재전송시 속도가 빨라짐. Live API는 자체 cache를 쓰므로 잘 동작하지 않음.

  **instruction 필드에 미치는 영향:**
  - static_instruction이 None이면: instruction → system_instruction
  - static_instruction이 있으면: instruction → static_content 다음의 user content

  **Context Caching:**
  - **Implicit Cache**: model provider가 자동으로 cache 적용(따로 설정 불필요)
  - **Explicit Cache**: 사용자가 instruction/tool/content 단위로 명시적으로 cache 설정

  Implicit/Explicit Cache에 대한 자세한 설명은 아래 참고
  Gemini API: https://ai.google.dev/gemini-api/docs/caching?lang=python
  Vertex API: https://cloud.google.com/vertex-ai/generative-ai/docs/context-cache/context-cache-overview

  static_instruction만 설정해도 자동으로 cache가 적용되지는 않음.
  수동 cache 설정은 App level의 context_cache_config에서 지정

  **Content 지원 예시:**
  텍스트, 파일, 바이너리 등 types.Content가 지원하는 다양한 part(text, inline_data, file_data 등)로 구성 가능

  **예시:**
  ```python
  static_instruction = types.Content(
      role='user',
      parts=[
          types.Part(text='You are a helpful assistant.'),
          types.Part(file_data=types.FileData(...))
      ]
  )
  ```
  """

  tools: list[ToolUnion] = Field(default_factory=list)
  """이 agent가 사용할 수 있는 tool 목록."""

  generate_content_config: Optional[types.GenerateContentConfig] = None
  """추가적인 LLM content generation 설정.

  주의: 모든 필드 사용 가능한 것 아님. 예를 들어 tool은 반드시 `tools`로 설정,
  thinking_config는 LlmAgent의 `planner`로 설정해야 함.

  예시: model의 temperature, 안전 설정 등 세부 옵션 조정에 사용
  """

  # LLM 기반 agent transfer 설정 - 시작
  disallow_transfer_to_parent: bool = False
  """LLM이 parent agent로 transfer하는 것을 금지.

  주의: True로 하면 이 agent가 end-user에게 계속 답변하는 것도 막힘.
  이로 인해 agent tree에서 한 agent에서 빠져나올 수 없는 one-way 전이 현상을 방지함.
  """
  disallow_transfer_to_peers: bool = False
  """LLM이 peer agent로 transfer하는 것을 금지."""
  # LLM 기반 agent transfer 설정 - 끝

  include_contents: Literal['default', 'none'] = 'default'
  """model로 보낼 contents(이전 대화 기록) 포함 여부.

  옵션:
    default: model이 관련 대화 기록(history)을 주고받음
    none: 대화 기록 없이 instruction/입력만 보고 동작함 (stateless)
  """

  # 입력/출력 제어 설정 - 시작
  input_schema: Optional[type[BaseModel]] = None
  """이 agent를 tool로 사용할 때의 입력 schema."""
  output_schema: Optional[type[BaseModel]] = None
  """agent가 응답할 때의 출력 schema.

  주의:
    이 값을 설정하면 agent는 오로지 reply만 가능하며, tool(function tool, RAG, agent transfer 등)은 사용 불가.
  """
  output_key: Optional[str] = None
  """agent 최종 출력을 session state에 저장할 key.

  주요 용도:
  - agent reply를 이후 tool/callback 등에서 사용하도록 추출
  - agent 간, 단계 간 결과 연동
  """
  # 입력/출력 제어 설정 - 끝

  # 고급 기능 - 시작
  planner: Optional[BasePlanner] = None
  """agent에게 플래닝(planning)을 지시해 step-by-step 실행하게 함.

  주의:
    model의 내장 thinking 기능을 사용하려면 `google.adk.planners.built_in_planner` 내의
    `thinking_config` 필드를 세팅할 것.
  """

  code_executor: Optional[BaseCodeExecutor] = None
  """agent가 model 응답 내 코드 블록을 실행할 수 있게 하는 code executor.

  다양한 code executor는 `google.adk.code_executor`에서 확인 가능

  주의:
    model 내장 code executor를 쓰려면 `BuiltInCodeExecutor` 사용
  """
  # 고급 기능 - 끝

  # Callback 관련 - 시작
  before_model_callback: Optional[BeforeModelCallback] = None
  """LLM 호출 전에 실행할 callback(들).

  여러 callback이 있을 경우, 순서대로 실행하고 반환값이 None이 아닌 시점에서 중단

  Args:
    callback_context: CallbackContext,
    llm_request: LlmRequest (raw model 요청; callback에서 변경 가능)

  Returns:
    user에게 바로 반환할 content. 값이 있으면 LLM 호출 없이 해당 content를 그대로 반환
  """
  after_model_callback: Optional[AfterModelCallback] = None
  """LLM 호출 후 실행할 callback(들).

  여러 callback이 있을 경우, 순서대로 실행하고 반환값이 None이 아닌 시점에서 중단

  Args:
    callback_context: CallbackContext,
    llm_response: LlmResponse (실제 model 응답)

  Returns:
    user에게 반환할 content. 값이 있으면 실제 응답을 무시하고 해당 값 반환
  """
  before_tool_callback: Optional[BeforeToolCallback] = None
  """tool 호출 전에 실행할 callback(들).

  여러 callback이 있을 경우, 순서대로 실행하고 반환값이 None이 아닌 시점에서 중단

  Args:
    tool: 호출될 tool
    args: tool에 넘길 인자 dict
    tool_context: ToolContext

  Returns:
    tool의 응답. 값이 있으면 실제 tool 호출 없이 해당 값 반환
  """
  after_tool_callback: Optional[AfterToolCallback] = None
  """tool 호출 후 실행할 callback(들).

  여러 callback이 있을 경우, 순서대로 실행하고 반환값이 None이 아닌 시점에서 중단

  Args:
    tool: 호출된 tool
    args: tool에 넘긴 인자 dict
    tool_context: ToolContext
    tool_response: tool의 응답값

  Returns:
    값이 있으면 해당 dict를 tool 결과로 사용
  """
  # Callback 관련 - 끝

#####################################################
class LlmAgentConfig(BaseAgentConfig):
  """LlmAgent의 YAML 스키마용 config 클래스."""

  model_config = ConfigDict(
      extra='forbid',  # config 외 추가 필드 허용 안 함
  )

  agent_class: str = Field(
      default='LlmAgent',
      description=(
          'LlmAgent 클래스를 식별하기 위한 값. 비어있으면 기본적으로 LlmAgent로 취급.'
      ),
  )

  model: Optional[str] = Field(
      default=None,
      description=(
          '선택사항. LlmAgent.model. 지정하지 않으면 상위 agent로부터 model을 상속함.'
      ),
  )

  instruction: str = Field(
      description=(
          '필수. LlmAgent.instruction. placeholder 지원하는 동적 instruction. '
          '동작: static_instruction이 None이면 system_instruction에 전달, '
          'static_instruction이 있으면 static_content 다음의 user content로 전달.'
      )
  )

  static_instruction: Optional[types.Content] = Field(
      default=None,
      description=(
          '선택사항. LlmAgent.static_instruction. placeholder 처리 없이 0번 위치에 '
          '그대로 전달되는 static content. 값을 지정하면 instruction 동작이 '
          'system_instruction 대신 user content로 이동함. context cache 및 다양한 content '
          '(text, file, binary 등) 지원.'
      ),
  )

  disallow_transfer_to_parent: Optional[bool] = Field(
      default=None,
      description='선택사항. LlmAgent.disallow_transfer_to_parent. 부모로 transfer 금지 여부.',
  )

  disallow_transfer_to_peers: Optional[bool] = Field(
      default=None, description='선택사항. LlmAgent.disallow_transfer_to_peers. peer로 transfer 금지 여부.'
  )

  input_schema: Optional[CodeConfig] = Field(
      default=None, description='선택사항. LlmAgent.input_schema.'
  )

  output_schema: Optional[CodeConfig] = Field(
      default=None, description='선택사항. LlmAgent.output_schema.'
  )

  output_key: Optional[str] = Field(
      default=None, description='선택사항. LlmAgent.output_key.'
  )

  include_contents: Literal['default', 'none'] = Field(
      default='default', description='선택사항. LlmAgent.include_contents.'
  )

  tools: Optional[list[types.ToolConfig]] = Field(
      default=None,
      description="""\
선택사항. LlmAgent.tools.

예시:

  ADK 내장 tool (`google.adk.tools` 패키지)은 name으로 직접 참조 가능:

    ```
    tools:
      - name: google_search
      - name: load_memory
    ```

  사용자 정의 tool은 전체 경로로 참조:

    ```
    tools:
      - name: my_library.my_tools.my_tool
    ```

  함수를 통해 생성하는 tool의 경우:

    ```
    tools:
      - name: my_library.my_tools.create_tool
        args:
          - name: param1
            value: value1
          - name: param2
            value: value2
    ```

  복잡한 tool은 config에서 arg 지정 대신 Python 파일에 객체 정의 후 참조 권장(e.g.)

    ```
    # tools.py
    my_mcp_toolset = MCPToolset(
        connection_params=StdioServerParameters(
            command="npx",
            args=["-y", "@notionhq/notion-mcp-server"],
            env={"OPENAPI_MCP_HEADERS": NOTION_HEADERS},
        )
    )
    ```

  config에서는 다음처럼 참조:

  ```
  tools:
    - name: tools.my_mcp_toolset
  ```""",
  )

  before_model_callbacks: Optional[List[CodeConfig]] = Field(
      default=None,
      description="""\
선택사항. LlmAgent.before_model_callbacks.

예시:

  ```
  before_model_callbacks:
    - name: my_library.callbacks.before_model_callback
  ```""",
  )

  after_model_callbacks: Optional[List[CodeConfig]] = Field(
      default=None, description='선택사항. LlmAgent.after_model_callbacks.'
  )

  before_tool_callbacks: Optional[List[CodeConfig]] = Field(
      default=None, description='선택사항. LlmAgent.before_tool_callbacks.'
  )

  after_tool_callbacks: Optional[List[CodeConfig]] = Field(
      default=None, description='선택사항. LlmAgent.after_tool_callbacks.'
  )

  generate_content_config: Optional[types.GenerateContentConfig] = Field(
      default=None, description='선택사항. LlmAgent.generate_content_config.'
  )

#####################################################
#####################################################
#####################################################