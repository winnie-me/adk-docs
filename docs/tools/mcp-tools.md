# Model Context Protocol Tools

## 요약

이 문서는 ADK에서 Model Context Protocol (MCP)을 통합하는 두 가지 방법에 대한 포괄적인 가이드입니다. 주요 내용은 다음과 같습니다:

- **MCP의 정의**: Gemini, Claude와 같은 LLM이 외부 애플리케이션, 데이터 소스, Tool과 통신하는 방식을 표준화하는 오픈 표준
- **두 가지 통합 패턴**:
  1. **ADK에서 기존 MCP Server 사용**: ADK agent가 MCP client 역할을 하여 외부 MCP server의 Tool 활용
  2. **MCP Server를 통해 ADK Tool 노출**: ADK Tool을 래핑하여 MCP server로 만들어 모든 MCP client에서 접근 가능하게 함
- **MCPToolset 클래스**: ADK의 MCP server 통합을 위한 주요 메커니즘
- **실제 사용 예시**: File System MCP Server, Google Maps MCP Server를 사용한 구체적인 구현
- **배포 고려사항**: Cloud Run, GKE, Vertex AI Agent Engine에서의 MCP Tool 배포 방법
- **연결 관리**: Stdio, SSE/HTTP 연결 방식의 장단점과 사용 시나리오
- **프로덕션 체크리스트**: 보안, 모니터링, 확장성을 위한 배포 가이드라인

이 문서는 개발자가 ADK와 MCP를 효과적으로 통합하여 강력한 AI agent를 구축하는 데 필요한 모든 정보를 제공합니다.

---

이 가이드는 Model Context Protocol (MCP)을 ADK와 통합하는 두 가지 방법을 안내합니다.

## Model Context Protocol (MCP)이란 무엇인가요?

Model Context Protocol (MCP)은 Gemini와 Claude와 같은 Large Language Model (LLM)이 외부 애플리케이션, 데이터 소스, Tool과 통신하는 방식을 표준화하도록 설계된 오픈 표준입니다. LLM이 컨텍스트를 얻고, 작업을 실행하고, 다양한 시스템과 상호작용하는 방식을 단순화하는 범용 연결 메커니즘으로 생각하면 됩니다.

MCP는 클라이언트-서버 아키텍처를 따르며, **MCP server**에 의해 노출되고 **MCP client**(LLM 호스트 애플리케이션이나 AI agent일 수 있음)에 의해 소비되는 **데이터**(리소스), **대화형 템플릿**(프롬프트), **실행 가능한 함수**(Tool)의 방식을 정의합니다.

이 가이드는 두 가지 주요 통합 패턴을 다룹니다:

1. **ADK 내에서 기존 MCP Server 사용:** ADK agent가 MCP client 역할을 하여 외부 MCP server에서 제공하는 Tool을 활용합니다.
2. **MCP Server를 통해 ADK Tool 노출:** ADK Tool을 래핑하는 MCP server를 구축하여 모든 MCP client에서 접근 가능하게 만듭니다.

## 사전 요구사항

시작하기 전에 다음이 설정되어 있는지 확인하세요:

* **ADK 설정:** 빠른 시작의 표준 ADK [설정 지침](../get-started/quickstart.md/#venv-install)을 따르세요.
* **Python/Java 설치/업데이트:** MCP는 Python의 경우 Python 3.9 이상, Java의 경우 Java 17 이상이 필요합니다.
* **Node.js 및 npx 설정:** **(Python만)** 많은 커뮤니티 MCP server가 Node.js 패키지로 배포되며 `npx`를 사용하여 실행됩니다. 아직 설치하지 않았다면 Node.js(여기에 npx가 포함됨)를 설치하세요. 자세한 내용은 [https://nodejs.org/en](https://nodejs.org/en)를 참조하세요.
* **설치 확인:** **(Python만)** 활성화된 가상 환경 내에서 `adk`와 `npx`가 PATH에 있는지 확인하세요:

```shell
# 두 명령 모두 실행 파일의 경로를 출력해야 합니다.
which adk
which npx
```

## 1. `adk web`에서 ADK agent와 함께 MCP server 사용하기 (ADK를 MCP client로)

이 섹션에서는 외부 MCP (Model Context Protocol) server의 Tool을 ADK agent에 통합하는 방법을 보여줍니다. 이는 ADK agent가 MCP 인터페이스를 노출하는 기존 서비스에서 제공하는 기능을 사용해야 할 때 **가장 일반적인** 통합 패턴입니다. `MCPToolset` 클래스가 agent의 `tools` 목록에 직접 추가되어 MCP server에 대한 원활한 연결, Tool 발견, agent가 사용할 수 있게 만드는 방법을 볼 수 있습니다. 이 예시들은 주로 `adk web` 개발 환경 내의 상호작용에 중점을 둡니다.

### `MCPToolset` 클래스

`MCPToolset` 클래스는 MCP server의 Tool을 통합하기 위한 ADK의 주요 메커니즘입니다. agent의 `tools` 목록에 `MCPToolset` 인스턴스를 포함하면 지정된 MCP server와의 상호작용을 자동으로 처리합니다. 작동 방식은 다음과 같습니다:

1.  **연결 관리:** 초기화 시 `MCPToolset`은 MCP server에 대한 연결을 설정하고 관리합니다. 이는 로컬 server 프로세스(표준 입력/출력을 통한 통신을 위한 `StdioConnectionParams` 사용) 또는 원격 server(Server-Sent Events를 위한 `SseConnectionParams` 사용)일 수 있습니다. Toolset은 agent나 애플리케이션이 종료될 때 이 연결의 우아한 종료도 처리합니다.
2.  **Tool 발견 및 적응:** 연결되면 `MCPToolset`은 사용 가능한 Tool에 대해 MCP server를 쿼리합니다(`list_tools` MCP 메서드를 통해). 그런 다음 발견된 MCP Tool의 스키마를 ADK 호환 `BaseTool` 인스턴스로 변환합니다.
3.  **Agent에 노출:** 이러한 적응된 Tool은 마치 네이티브 ADK Tool인 것처럼 `LlmAgent`에서 사용할 수 있게 됩니다.
4.  **Tool 호출 프록시:** `LlmAgent`가 이러한 Tool 중 하나를 사용하기로 결정하면 `MCPToolset`은 호출을 투명하게 프록시합니다(`call_tool` MCP 메서드 사용). MCP server에 필요한 인수를 보내고 server의 응답을 agent에 다시 반환합니다.
5.  **필터링 (선택사항):** `MCPToolset`을 생성할 때 `tool_filter` 매개변수를 사용하여 MCP server의 특정 Tool 하위 집합을 선택할 수 있습니다. 모든 Tool을 agent에 노출하는 대신 말입니다.

다음 예시들은 `adk web` 개발 환경 내에서 `MCPToolset`을 사용하는 방법을 보여줍니다. MCP 연결 라이프사이클에 대한 더 세밀한 제어가 필요하거나 `adk web`을 사용하지 않는 시나리오의 경우, 이 페이지의 뒷부분에 있는 "`adk web` 외부에서 고유한 Agent에서 MCP Tool 사용하기" 섹션을 참조하세요.

### 예시 1: File System MCP Server

이 Python 예시는 파일 시스템 작업을 제공하는 로컬 MCP server에 연결하는 방법을 보여줍니다.

#### 1단계: `MCPToolset`으로 Agent 정의

`agent.py` 파일을 생성하세요(예: `./adk_agent_samples/mcp_agent/agent.py`). `MCPToolset`은 `LlmAgent`의 `tools` 목록 내에서 직접 인스턴스화됩니다.

*   **중요:** `args` 목록의 `"/path/to/your/folder"`를 MCP server가 접근할 수 있는 로컬 시스템의 실제 폴더 **절대 경로**로 교체하세요.
*   **중요:** `.env` 파일을 `./adk_agent_samples` 디렉토리의 상위 디렉토리에 배치하세요.

```python
# ./adk_agent_samples/mcp_agent/agent.py
import os # 경로 작업에 필요
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

# 가능한 경우 경로를 동적으로 정의하는 것이 좋은 관행입니다.
# 또는 사용자가 절대 경로의 필요성을 이해하도록 하세요.
# 이 예시에서는 이 파일을 기준으로 경로를 구성합니다.
# '/path/to/your/folder'가 agent.py와 같은 디렉토리에 있다고 가정합니다.
# 설정에 필요한 경우 실제 절대 경로로 교체하세요.
TARGET_FOLDER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "/path/to/your/folder")
# MCP server를 위해 TARGET_FOLDER_PATH가 절대 경로인지 확인하세요.
# ./adk_agent_samples/mcp_agent/your_folder를 생성했다면,

root_agent = LlmAgent(
    model='gemini-2.0-flash',
    name='filesystem_assistant_agent',
    instruction='사용자의 파일을 관리하는 것을 도와주세요. 파일을 나열하고, 파일을 읽는 등의 작업을 할 수 있습니다.',
    tools=[
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params = StdioServerParameters(
                    command='npx',
                    args=[
                        "-y",  # npx가 자동으로 설치를 확인하도록 하는 인수
                        "@modelcontextprotocol/server-filesystem",
                        # 중요: 이것은 npx 프로세스가 접근할 수 있는 폴더의 절대 경로여야 합니다.
                        # 시스템의 유효한 절대 경로로 교체하세요.
                        # 예: "/Users/youruser/accessible_mcp_files"
                        # 또는 동적으로 구성된 절대 경로 사용:
                        os.path.abspath(TARGET_FOLDER_PATH),
                    ],
                ),
            ),
            # 선택사항: MCP server의 어떤 Tool이 노출되는지 필터링
            # tool_filter=['list_directory', 'read_file']
        )
    ],
)
```


#### 2단계: `__init__.py` 파일 생성

ADK가 발견할 수 있는 Python 패키지로 만들기 위해 `agent.py`와 같은 디렉토리에 `__init__.py`가 있는지 확인하세요.

```python
# ./adk_agent_samples/mcp_agent/__init__.py
from . import agent
```

#### 3단계: `adk web` 실행 및 상호작용

터미널에서 `mcp_agent`의 상위 디렉토리(예: `adk_agent_samples`)로 이동하여 실행하세요:

```shell
cd ./adk_agent_samples # 또는 해당하는 상위 디렉토리
adk web
```

!!!info "Windows 사용자를 위한 참고사항"

    `_make_subprocess_transport NotImplementedError`가 발생하면 대신 `adk web --no-reload`를 사용해보세요.


ADK Web UI가 브라우저에서 로드되면:

1.  Agent 드롭다운에서 `filesystem_assistant_agent`를 선택하세요.
2.  다음과 같은 프롬프트를 시도해보세요:
    *   "현재 디렉토리의 파일을 나열해주세요."
    *   "sample.txt라는 파일을 읽을 수 있나요?" (`TARGET_FOLDER_PATH`에 생성했다고 가정).
    *   "`another_file.md`의 내용은 무엇인가요?"

agent가 MCP 파일 시스템 server와 상호작용하고, server의 응답(파일 목록, 파일 내용)이 agent를 통해 전달되는 것을 볼 수 있습니다. `adk web` 콘솔(명령을 실행한 터미널)은 stderr에 출력하는 경우 `npx` 프로세스의 로그도 표시할 수 있습니다.

<img src="../../assets/adk-tool-mcp-filesystem-adk-web-demo.png" alt="MCP with ADK Web - FileSystem Example">



Java의 경우, `MCPToolset`을 초기화하는 agent를 정의하는 다음 샘플을 참조하세요:

```java
package agents;

import com.google.adk.JsonBaseModel;
import com.google.adk.agents.LlmAgent;
import com.google.adk.agents.RunConfig;
import com.google.adk.runner.InMemoryRunner;
import com.google.adk.tools.mcp.McpTool;
import com.google.adk.tools.mcp.McpToolset;
import com.google.adk.tools.mcp.McpToolset.McpToolsAndToolsetResult;
import com.google.genai.types.Content;
import com.google.genai.types.Part;
import io.modelcontextprotocol.client.transport.ServerParameters;

import java.util.List;
import java.util.concurrent.CompletableFuture;

public class McpAgentCreator {

    /**
     * McpToolset을 초기화하고, stdio를 사용하여 MCP server에서 Tool을 검색하고,
     * 이러한 Tool로 LlmAgent를 생성하고, agent에 프롬프트를 보내고,
     * toolset이 닫히도록 보장합니다.
     * @param args 명령줄 인수(사용되지 않음).
     */
    public static void main(String[] args) {
        //참고: 폴더가 홈 외부에 있으면 권한 문제가 있을 수 있습니다
        String yourFolderPath = "~/path/to/folder";

        ServerParameters connectionParams = ServerParameters.builder("npx")
                .args(List.of(
                        "-y",
                        "@modelcontextprotocol/server-filesystem",
                        yourFolderPath
                ))
                .build();

        try {
            CompletableFuture<McpToolsAndToolsetResult> futureResult =
                    McpToolset.fromServer(connectionParams, JsonBaseModel.getMapper());

            McpToolsAndToolsetResult result = futureResult.join();

            try (McpToolset toolset = result.getToolset()) {
                List<McpTool> tools = result.getTools();

                LlmAgent agent = LlmAgent.builder()
                        .model("gemini-2.0-flash")
                        .name("enterprise_assistant")
                        .description("사용자가 파일 시스템에 접근하는 것을 도와주는 agent")
                        .instruction(
                                "사용자가 파일 시스템에 접근하는 것을 도와주세요. 디렉토리의 파일을 나열할 수 있습니다."
                        )
                        .tools(tools)
                        .build();

                System.out.println("Agent 생성됨: " + agent.name());

                InMemoryRunner runner = new InMemoryRunner(agent);
                String userId = "user123";
                String sessionId = "1234";
                String promptText = "이 디렉토리 - " + yourFolderPath + "에 어떤 파일들이 있나요?";

                // 먼저 세션을 명시적으로 생성
                try {
                    // InMemoryRunner의 appName은 생성자에서 지정하지 않으면 기본적으로 agent.name()입니다
                    runner.sessionService().createSession(runner.appName(), userId, null, sessionId).blockingGet();
                    System.out.println("세션 생성됨: " + sessionId + " 사용자: " + userId);
                } catch (Exception sessionCreationException) {
                    System.err.println("세션 생성 실패: " + sessionCreationException.getMessage());
                    sessionCreationException.printStackTrace();
                    return;
                }

                Content promptContent = Content.fromParts(Part.fromText(promptText));

                System.out.println("\n프롬프트 전송: \"" + promptText + "\" agent에게...\n");

                runner.runAsync(userId, sessionId, promptContent, RunConfig.builder().build())
                        .blockingForEach(event -> {
                            System.out.println("이벤트 수신: " + event.toJson());
                        });
            }
        } catch (Exception e) {
            System.err.println("오류 발생: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
```

`first`, `second`, `third`라는 세 개의 파일이 포함된 폴더를 가정할 때, 성공적인 응답은 다음과 같습니다:

```shell
Event received: {"id":"163a449e-691a-48a2-9e38-8cadb6d1f136","invocationId":"e-c2458c56-e57a-45b2-97de-ae7292e505ef","author":"enterprise_assistant","content":{"parts":[{"functionCall":{"id":"adk-388b4ac2-d40e-4f6a-bda6-f051110c6498","args":{"path":"~/home-test"},"name":"list_directory"}}],"role":"model"},"actions":{"stateDelta":{},"artifactDelta":{},"requestedAuthConfigs":{}},"timestamp":1747377543788}

Event received: {"id":"8728380b-bfad-4d14-8421-fa98d09364f1","invocationId":"e-c2458c56-e57a-45b2-97de-ae7292e505ef","author":"enterprise_assistant","content":{"parts":[{"functionResponse":{"id":"adk-388b4ac2-d40e-4f6a-bda6-f051110c6498","name":"list_directory","response":{"text_output":[{"text":"[FILE] first\n[FILE] second\n[FILE] third"}]}}}],"role":"user"},"actions":{"stateDelta":{},"artifactDelta":{},"requestedAuthConfigs":{}},"timestamp":1747377544679}

Event received: {"id":"8fe7e594-3e47-4254-8b57-9106ad8463cb","invocationId":"e-c2458c56-e57a-45b2-97de-ae7292e505ef","author":"enterprise_assistant","content":{"parts":[{"text":"디렉토리에 세 개의 파일이 있습니다: first, second, third입니다."}],"role":"model"},"actions":{"stateDelta":{},"artifactDelta":{},"requestedAuthConfigs":{}},"timestamp":1747377544689}
```



### 예시 2: Google Maps MCP Server

이 예시는 Google Maps MCP server에 연결하는 방법을 보여줍니다.

#### 1단계: API Key 획득 및 API 활성화

1.  **Google Maps API Key:** [API 키 사용](https://developers.google.com/maps/documentation/javascript/get-api-key#create-api-keys)의 지침을 따라 Google Maps API Key를 획득하세요.
2.  **API 활성화:** Google Cloud 프로젝트에서 다음 API가 활성화되어 있는지 확인하세요:
    *   Directions API
    *   Routes API
    자세한 지침은 [Google Maps Platform 시작하기](https://developers.google.com/maps/get-started#enable-api-sdk) 문서를 참조하세요.

#### 2단계: Google Maps용 `MCPToolset`으로 Agent 정의

`agent.py` 파일을 수정하세요(예: `./adk_agent_samples/mcp_agent/agent.py`). `YOUR_GOOGLE_MAPS_API_KEY`를 획득한 실제 API 키로 교체하세요.

```python
# ./adk_agent_samples/mcp_agent/agent.py
import os
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

# 환경 변수에서 API 키를 검색하거나 직접 삽입하세요.
# 일반적으로 환경 변수를 사용하는 것이 더 안전합니다.
# 'adk web'을 실행하는 터미널에서 이 환경 변수가 설정되어 있는지 확인하세요.
# 예: export GOOGLE_MAPS_API_KEY="YOUR_ACTUAL_KEY"
google_maps_api_key = os.environ.get("GOOGLE_MAPS_API_KEY")

if not google_maps_api_key:
    # 테스트를 위한 대체 또는 직접 할당 - 프로덕션에는 권장되지 않음
    google_maps_api_key = "YOUR_GOOGLE_MAPS_API_KEY_HERE" # 환경 변수를 사용하지 않는 경우 교체
    if google_maps_api_key == "YOUR_GOOGLE_MAPS_API_KEY_HERE":
        print("경고: GOOGLE_MAPS_API_KEY가 설정되지 않았습니다. 환경 변수로 설정하거나 스크립트에 설정하세요.")
        # 키가 중요하고 찾을 수 없는 경우 오류를 발생시키거나 종료할 수 있습니다.

root_agent = LlmAgent(
    model='gemini-2.0-flash',
    name='maps_assistant_agent',
    instruction='Google Maps Tool을 사용하여 매핑, 길찾기, 장소 찾기를 도와주세요.',
    tools=[
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params = StdioServerParameters(
                    command='npx',
                    args=[
                        "-y",
                        "@modelcontextprotocol/server-google-maps",
                    ],
                    # API 키를 npx 프로세스에 환경 변수로 전달
                    # 이것이 Google Maps용 MCP server가 키를 기대하는 방식입니다.
                    env={
                        "GOOGLE_MAPS_API_KEY": google_maps_api_key
                    }
                ),
            ),
            # 필요한 경우 특정 Maps Tool을 필터링할 수 있습니다:
            # tool_filter=['get_directions', 'find_place_by_id']
        )
    ],
)
```

#### 3단계: `__init__.py` 존재 확인

예시 1에서 생성했다면 이 단계를 건너뛸 수 있습니다. 그렇지 않으면 `./adk_agent_samples/mcp_agent/` 디렉토리에 `__init__.py`가 있는지 확인하세요:

```python
# ./adk_agent_samples/mcp_agent/__init__.py
from . import agent
```

#### 4단계: `adk web` 실행 및 상호작용

1.  **환경 변수 설정 (권장):**
    `adk web`을 실행하기 전에 터미널에서 Google Maps API 키를 환경 변수로 설정하는 것이 좋습니다:
    ```shell
    export GOOGLE_MAPS_API_KEY="YOUR_ACTUAL_GOOGLE_MAPS_API_KEY"
    ```
    `YOUR_ACTUAL_GOOGLE_MAPS_API_KEY`를 실제 키로 교체하세요.

2.  **`adk web` 실행**:
    `mcp_agent`의 상위 디렉토리(예: `adk_agent_samples`)로 이동하여 실행하세요:
    ```shell
    cd ./adk_agent_samples # 또는 해당하는 상위 디렉토리
    adk web
    ```

3.  **UI에서 상호작용**:
    *   `maps_assistant_agent`를 선택하세요.
    *   다음과 같은 프롬프트를 시도해보세요:
        *   "GooglePlex에서 SFO까지 길찾기를 해주세요."
        *   "Golden Gate Park 근처의 커피숍을 찾아주세요."
        *   "프랑스 파리에서 독일 베를린까지의 경로는 무엇인가요?"

agent가 Google Maps MCP Tool을 사용하여 길찾기나 위치 기반 정보를 제공하는 것을 볼 수 있습니다.

<img src="../../assets/adk-tool-mcp-maps-adk-web-demo.png" alt="MCP with ADK Web - Google Maps Example">


Java의 경우, `MCPToolset`을 초기화하는 agent를 정의하는 다음 샘플을 참조하세요:

```java
package agents;

import com.google.adk.JsonBaseModel;
import com.google.adk.agents.LlmAgent;
import com.google.adk.agents.RunConfig;
import com.google.adk.runner.InMemoryRunner;
import com.google.adk.tools.mcp.McpTool;
import com.google.adk.tools.mcp.McpToolset;
import com.google.adk.tools.mcp.McpToolset.McpToolsAndToolsetResult;


import com.google.genai.types.Content;
import com.google.genai.types.Part;

import io.modelcontextprotocol.client.transport.ServerParameters;

import java.util.List;
import java.util.Map;
import java.util.Collections;
import java.util.HashMap;
import java.util.concurrent.CompletableFuture;
import java.util.Arrays;

public class MapsAgentCreator {

    /**
     * Initializes an McpToolset for Google Maps, retrieves tools,
     * creates an LlmAgent, sends a map-related prompt, and closes the toolset.
     * @param args Command line arguments (not used).
     */
    public static void main(String[] args) {
        // TODO: Replace with your actual Google Maps API key, on a project with the Places API enabled.
        String googleMapsApiKey = "YOUR_GOOGLE_MAPS_API_KEY";

        Map<String, String> envVariables = new HashMap<>();
        envVariables.put("GOOGLE_MAPS_API_KEY", googleMapsApiKey);

        ServerParameters connectionParams = ServerParameters.builder("npx")
                .args(List.of(
                        "-y",
                        "@modelcontextprotocol/server-google-maps"
                ))
                .env(Collections.unmodifiableMap(envVariables))
                .build();

        try {
            CompletableFuture<McpToolsAndToolsetResult> futureResult =
                    McpToolset.fromServer(connectionParams, JsonBaseModel.getMapper());

            McpToolsAndToolsetResult result = futureResult.join();

            try (McpToolset toolset = result.getToolset()) {
                List<McpTool> tools = result.getTools();

                LlmAgent agent = LlmAgent.builder()
                        .model("gemini-2.0-flash")
                        .name("maps_assistant")
                        .description("Maps assistant")
                        .instruction("Help user with mapping and directions using available tools.")
                        .tools(tools)
                        .build();

                System.out.println("Agent created: " + agent.name());

                InMemoryRunner runner = new InMemoryRunner(agent);
                String userId = "maps-user-" + System.currentTimeMillis();
                String sessionId = "maps-session-" + System.currentTimeMillis();

                String promptText = "Please give me directions to the nearest pharmacy to Madison Square Garden.";

                try {
                    runner.sessionService().createSession(runner.appName(), userId, null, sessionId).blockingGet();
                    System.out.println("Session created: " + sessionId + " for user: " + userId);
                } catch (Exception sessionCreationException) {
                    System.err.println("Failed to create session: " + sessionCreationException.getMessage());
                    sessionCreationException.printStackTrace();
                    return;
                }

                Content promptContent = Content.fromParts(Part.fromText(promptText))

                System.out.println("\nSending prompt: \"" + promptText + "\" to agent...\n");

                runner.runAsync(userId, sessionId, promptContent, RunConfig.builder().build())
                        .blockingForEach(event -> {
                            System.out.println("Event received: " + event.toJson());
                        });
            }
        } catch (Exception e) {
            System.err.println("An error occurred: " + e.getMessage());
            e.printStackTrace();
        }
    }
}
```

A successful response will look like this:
```shell
Event received: {"id":"1a4deb46-c496-4158-bd41-72702c773368","invocationId":"e-48994aa0-531c-47be-8c57-65215c3e0319","author":"maps_assistant","content":{"parts":[{"text":"OK. I see a few options. The closest one is CVS Pharmacy at 5 Pennsylvania Plaza, New York, NY 10001, United States. Would you like directions?\n"}],"role":"model"},"actions":{"stateDelta":{},"artifactDelta":{},"requestedAuthConfigs":{}},"timestamp":1747380026642}
```

## 2. ADK Tool로 MCP Server 구축하기 (ADK를 노출하는 MCP Server)

이 패턴을 사용하면 기존 ADK Tool을 래핑하고 모든 표준 MCP client 애플리케이션에서 사용할 수 있게 만들 수 있습니다. 이 섹션의 예시는 사용자 정의로 구축된 MCP Server를 통해 ADK `load_web_page` Tool을 노출합니다.

### 단계 요약

`mcp` 라이브러리를 사용하여 표준 Python MCP Server 애플리케이션을 생성합니다. 이 Server 내에서 다음을 수행합니다:

1.  노출하려는 ADK Tool을 인스턴스화합니다(예: `FunctionTool(load_web_page)`).
2.  MCP Server의 `@app.list_tools()` 핸들러를 구현하여 ADK Tool을 광고합니다. 이는 `google.adk.tools.mcp_tool.conversion_utils`의 `adk_to_mcp_tool_type` 유틸리티를 사용하여 ADK Tool 정의를 MCP 스키마로 변환하는 것을 포함합니다.
3.  MCP Server의 `@app.call_tool()` 핸들러를 구현합니다. 이 핸들러는:
    *   MCP client로부터 Tool 호출 요청을 받습니다.
    *   요청이 래핑된 ADK Tool 중 하나를 대상으로 하는지 식별합니다.
    *   ADK Tool의 `.run_async()` 메서드를 실행합니다.
    *   ADK Tool의 결과를 MCP 호환 응답 형식(예: `mcp.types.TextContent`)으로 포맷합니다.

### 사전 요구사항

ADK 설치와 같은 Python 환경에 MCP Server 라이브러리를 설치하세요:

```shell
pip install mcp
```

### 1단계: MCP Server 스크립트 생성

MCP Server용 새 Python 파일을 생성하세요. 예를 들어 `my_adk_mcp_server.py`입니다.

### 2단계: Server 로직 구현

`my_adk_mcp_server.py`에 다음 코드를 추가하세요. 이 스크립트는 ADK `load_web_page` Tool을 노출하는 MCP Server를 설정합니다.

```python
# my_adk_mcp_server.py
import asyncio
import json
import os
from dotenv import load_dotenv

# MCP Server Import
from mcp import types as mcp_types # 충돌을 피하기 위해 별칭 사용
from mcp.server.lowlevel import Server, NotificationOptions
from mcp.server.models import InitializationOptions
import mcp.server.stdio # stdio server로 실행하기 위해

# ADK Tool Import
from google.adk.tools.function_tool import FunctionTool
from google.adk.tools.load_web_page import load_web_page # 예시 ADK Tool
# ADK <-> MCP 변환 유틸리티
from google.adk.tools.mcp_tool.conversion_utils import adk_to_mcp_tool_type

# --- 환경 변수 로드 (ADK Tool이 필요한 경우, 예: API 키) ---
load_dotenv() # 필요한 경우 같은 디렉토리에 .env 파일 생성

# --- ADK Tool 준비 ---
# 노출하려는 ADK Tool을 인스턴스화합니다.
# 이 Tool은 MCP Server에 의해 래핑되고 호출됩니다.
print("ADK load_web_page Tool 초기화 중...")
adk_tool_to_expose = FunctionTool(load_web_page)
print(f"ADK Tool '{adk_tool_to_expose.name}' 초기화 완료 및 MCP를 통해 노출 준비됨.")
# --- ADK Tool 준비 끝 ---

# --- MCP Server 설정 ---
print("MCP Server 인스턴스 생성 중...")
# mcp.server 라이브러리를 사용하여 명명된 MCP Server 인스턴스 생성
app = Server("adk-tool-exposing-mcp-server")

# 사용 가능한 Tool을 나열하는 MCP Server의 핸들러 구현
@app.list_tools()
async def list_mcp_tools() -> list[mcp_types.Tool]:
    """이 Server가 노출하는 Tool을 나열하는 MCP 핸들러입니다."""
    print("MCP Server: list_tools 요청을 받았습니다.")
    # ADK Tool의 정의를 MCP Tool 스키마 형식으로 변환
    mcp_tool_schema = adk_to_mcp_tool_type(adk_tool_to_expose)
    print(f"MCP Server: Tool 광고 중: {mcp_tool_schema.name}")
    return [mcp_tool_schema]

# Tool 호출을 실행하는 MCP Server의 핸들러 구현
@app.call_tool()
async def call_mcp_tool(
    name: str, arguments: dict
) -> list[mcp_types.Content]: # MCP는 mcp_types.Content를 사용합니다
    """MCP client가 요청한 Tool 호출을 실행하는 MCP 핸들러입니다."""
    print(f"MCP Server: '{name}'에 대한 call_tool 요청을 받았습니다. 인수: {arguments}")

    # 요청된 Tool 이름이 래핑된 ADK Tool과 일치하는지 확인
    if name == adk_tool_to_expose.name:
        try:
            # ADK Tool의 run_async 메서드를 실행합니다.
            # 참고: tool_context는 여기서 None입니다. 이 MCP Server가
            # 전체 ADK Runner 호출 외부에서 ADK Tool을 실행하고 있기 때문입니다.
            # ADK Tool이 ToolContext 기능(상태나 인증 등)을 필요로 하는 경우,
            # 이 직접 호출은 더 정교한 처리가 필요할 수 있습니다.
            adk_tool_response = await adk_tool_to_expose.run_async(
                args=arguments,
                tool_context=None,
            )
            print(f"MCP Server: ADK Tool '{name}' 실행됨. 응답: {adk_tool_response}")

            # ADK Tool의 응답(종종 dict)을 MCP 호환 형식으로 포맷합니다.
            # 여기서는 응답 dictionary를 TextContent 내의 JSON 문자열로 직렬화합니다.
            # ADK Tool의 출력과 client 요구사항에 따라 포맷을 조정하세요.
            response_text = json.dumps(adk_tool_response, indent=2)
            # MCP는 mcp_types.Content 부분의 목록을 기대합니다
            return [mcp_types.TextContent(type="text", text=response_text)]

        except Exception as e:
            print(f"MCP Server: ADK Tool '{name}' 실행 중 오류: {e}")
            # MCP 형식으로 오류 메시지 반환
            error_text = json.dumps({"error": f"Tool '{name}' 실행 실패: {str(e)}"})
            return [mcp_types.TextContent(type="text", text=error_text)]
    else:
        # 알 수 없는 Tool에 대한 호출 처리
        print(f"MCP Server: Tool '{name}'이 이 Server에 의해 찾을 수 없거나 노출되지 않습니다.")
        error_text = json.dumps({"error": f"Tool '{name}'이 이 Server에 의해 구현되지 않았습니다."})
        return [mcp_types.TextContent(type="text", text=error_text)]

# --- MCP Server 실행기 ---
async def run_mcp_stdio_server():
    """MCP Server를 실행하여 표준 입력/출력을 통한 연결을 수신합니다."""
    # mcp.server.stdio 라이브러리의 stdio_server 컨텍스트 매니저 사용
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        print("MCP Stdio Server: client와 핸드셰이크 시작 중...")
        await app.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name=app.name, # 위에서 정의한 Server 이름 사용
                server_version="0.1.0",
                capabilities=app.get_capabilities(
                    # Server 기능 정의 - 옵션에 대한 MCP 문서 참조
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )
        print("MCP Stdio Server: 실행 루프 완료 또는 client 연결 해제됨.")

if __name__ == "__main__":
    print("stdio를 통해 ADK Tool을 노출하는 MCP Server 시작 중...")
    try:
        asyncio.run(run_mcp_stdio_server())
    except KeyboardInterrupt:
        print("\nMCP Server (stdio)가 사용자에 의해 중지되었습니다.")
    except Exception as e:
        print(f"MCP Server (stdio)에서 오류 발생: {e}")
    finally:
        print("MCP Server (stdio) 프로세스 종료 중.")
# --- MCP Server 끝 ---
```

### 3단계: ADK Agent로 사용자 정의 MCP Server 테스트

이제 방금 구축한 MCP Server에 client 역할을 할 ADK Agent를 생성하세요. 이 ADK Agent는 방금 구축한 `my_adk_mcp_server.py` 스크립트에 연결하기 위해 `MCPToolset`을 사용합니다.

`agent.py`를 생성하세요(예: `./adk_agent_samples/mcp_client_agent/agent.py`):

```python
# ./adk_agent_samples/mcp_client_agent/agent.py
import os
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

# 중요: 이것을 my_adk_mcp_server.py 스크립트의 절대 경로로 교체하세요
PATH_TO_YOUR_MCP_SERVER_SCRIPT = "/path/to/your/my_adk_mcp_server.py" # <<< 교체

if PATH_TO_YOUR_MCP_SERVER_SCRIPT == "/path/to/your/my_adk_mcp_server.py":
    print("경고: PATH_TO_YOUR_MCP_SERVER_SCRIPT가 설정되지 않았습니다. agent.py에서 업데이트하세요.")
    # 경로가 중요한 경우 오류를 발생시킬 수 있습니다

root_agent = LlmAgent(
    model='gemini-2.0-flash',
    name='web_reader_mcp_client_agent',
    instruction="사용자가 제공한 URL에서 'load_web_page' Tool을 사용하여 콘텐츠를 가져오세요.",
    tools=[
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params = StdioServerParameters(
                    command='python3', # MCP Server 스크립트를 실행하는 명령
                    args=[PATH_TO_YOUR_MCP_SERVER_SCRIPT], # 인수는 스크립트의 경로입니다
                )
            )
            # tool_filter=['load_web_page'] # 선택사항: 특정 Tool만 로드되도록 보장
        )
    ],
)
```

그리고 같은 디렉토리에 `__init__.py`를 생성하세요:
```python
# ./adk_agent_samples/mcp_client_agent/__init__.py
from . import agent
```

**테스트 실행:**

1.  **사용자 정의 MCP Server 시작 (선택사항, 별도 관찰용):**
    `my_adk_mcp_server.py`를 한 터미널에서 직접 실행하여 로그를 볼 수 있습니다:
    ```shell
    python3 /path/to/your/my_adk_mcp_server.py
    ```
    "MCP Server 시작 중..."을 출력하고 대기합니다. ADK Agent(`adk web`을 통해 실행)는 `StdioConnectionParams`의 `command`가 이를 실행하도록 설정된 경우 이 프로세스에 연결됩니다.
    *(또는 `MCPToolset`이 Agent가 초기화될 때 이 Server 스크립트를 자동으로 하위 프로세스로 시작합니다).*

2.  **Client Agent용 `adk web` 실행:**
    `mcp_client_agent`의 상위 디렉토리(예: `adk_agent_samples`)로 이동하여 실행하세요:
    ```shell
    cd ./adk_agent_samples # 또는 해당하는 상위 디렉토리
    adk web
    ```

3.  **ADK Web UI에서 상호작용:**
    *   `web_reader_mcp_client_agent`를 선택하세요.
    *   다음과 같은 프롬프트를 시도해보세요: "https://example.com에서 콘텐츠를 로드해주세요"

ADK Agent(`web_reader_mcp_client_agent`)는 `MCPToolset`을 사용하여 `my_adk_mcp_server.py`를 시작하고 연결합니다. MCP Server는 `call_tool` 요청을 받고, ADK `load_web_page` Tool을 실행하고, 결과를 반환합니다. ADK Agent는 그런 다음 이 정보를 전달합니다. ADK Web UI(및 터미널)와 별도로 실행한 경우 `my_adk_mcp_server.py` 터미널의 로그도 볼 수 있습니다.

이 예시는 ADK Tool이 MCP Server 내에서 캡슐화되어 ADK Agent뿐만 아니라 더 넓은 범위의 MCP 호환 client에서 접근 가능하게 만드는 방법을 보여줍니다.

[문서](https://modelcontextprotocol.io/quickstart/server#core-mcp-concepts)를 참조하여 Claude Desktop으로 시도해보세요.

## `adk web` 외부에서 고유한 Agent에서 MCP Tool 사용하기

이 섹션은 다음 경우에 관련이 있습니다:

* ADK를 사용하여 고유한 Agent를 개발하고 있습니다
* 그리고 `adk web`을 **사용하지 않고** 있습니다
* 그리고 고유한 UI를 통해 Agent를 노출하고 있습니다


MCP Tool 사용은 일반 Tool 사용과 다른 설정이 필요합니다. 이는 MCP Tool의 스펙이 원격에서 실행되거나 다른 프로세스에서 실행되는 MCP Server에서 비동기적으로 가져오기 때문입니다.

다음 예시는 위의 "예시 1: File System MCP Server" 예시에서 수정되었습니다. 주요 차이점은 다음과 같습니다:

1. Tool과 Agent가 비동기적으로 생성됩니다
2. MCP Server에 대한 연결이 닫힐 때 Agent와 Tool이 적절히 소멸되도록 exit stack을 적절히 관리해야 합니다.

```python
# agent.py (필요에 따라 get_tools_async 및 기타 부분 수정)
# ./adk_agent_samples/mcp_agent/agent.py
import os
import asyncio
from dotenv import load_dotenv
from google.genai import types
from google.adk.agents.llm_agent import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.artifacts.in_memory_artifact_service import InMemoryArtifactService # 선택사항
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

# 상위 디렉토리의 .env 파일에서 환경 변수 로드
# API 키와 같은 환경 변수를 사용하기 전에 상단에 배치
load_dotenv('../.env')

# MCP Server를 위해 TARGET_FOLDER_PATH가 절대 경로인지 확인하세요.
TARGET_FOLDER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "/path/to/your/folder")

# --- 1단계: Agent 정의 ---
async def get_agent_async():
  """MCP Server의 Tool로 장착된 ADK Agent를 생성합니다."""
  toolset = MCPToolset(
      # 로컬 프로세스 통신을 위해 StdioConnectionParams 사용
      connection_params=StdioConnectionParams(
          server_params = StdioServerParameters(
            command='npx', # Server를 실행하는 명령
            args=["-y",    # 명령에 대한 인수
                "@modelcontextprotocol/server-filesystem",
                TARGET_FOLDER_PATH],
          ),
      ),
      tool_filter=['read_file', 'list_directory'] # 선택사항: 특정 Tool 필터링
      # 원격 Server의 경우 대신 SseConnectionParams를 사용합니다:
      # connection_params=SseConnectionParams(url="http://remote-server:port/path", headers={...})
  )

  # Agent에서 사용
  root_agent = LlmAgent(
      model='gemini-2.0-flash', # 가용성에 따라 모델 이름 조정
      name='enterprise_assistant',
      instruction='사용자가 파일 시스템에 접근하는 것을 도와주세요',
      tools=[toolset], # MCP Tool을 ADK Agent에 제공
  )
  return root_agent, toolset

# --- 2단계: 메인 실행 로직 ---
async def async_main():
  session_service = InMemorySessionService()
  # 이 예시에는 Artifact Service가 필요하지 않을 수 있습니다
  artifacts_service = InMemoryArtifactService()

  session = await session_service.create_session(
      state={}, app_name='mcp_filesystem_app', user_id='user_fs'
  )

  # TODO: 쿼리를 지정된 폴더와 관련되도록 변경하세요.
  # 예: "documents 하위 폴더의 파일을 나열하세요" 또는 "notes.txt 파일을 읽어주세요"
  query = "tests 폴더의 파일을 나열하세요"
  print(f"사용자 쿼리: '{query}'")
  content = types.Content(role='user', parts=[types.Part(text=query)])

  root_agent, toolset = await get_agent_async()

  runner = Runner(
      app_name='mcp_filesystem_app',
      agent=root_agent,
      artifact_service=artifacts_service, # 선택사항
      session_service=session_service,
  )

  print("Agent 실행 중...")
  events_async = runner.run_async(
      session_id=session.id, user_id=session.user_id, new_message=content
  )

  async for event in events_async:
    print(f"이벤트 수신: {event}")

  # 정리는 Agent Framework에 의해 자동으로 처리됩니다
  # 하지만 필요한 경우 수동으로 닫을 수도 있습니다:
  print("MCP Server 연결 닫는 중...")
  await toolset.close()
  print("정리 완료.")

if __name__ == '__main__':
  try:
    asyncio.run(async_main())
  except Exception as e:
    print(f"오류 발생: {e}")
```


## 주요 고려사항

MCP와 ADK로 작업할 때 다음 사항을 염두에 두세요:

* **프로토콜 vs. 라이브러리:** MCP는 통신 규칙을 정의하는 프로토콜 사양입니다. ADK는 Agent를 구축하기 위한 Python 라이브러리/프레임워크입니다. MCPToolset은 ADK 프레임워크 내에서 MCP 프로토콜의 클라이언트 측을 구현하여 이를 연결합니다. 반대로 Python에서 MCP Server를 구축하려면 model-context-protocol 라이브러리를 사용해야 합니다.

* **ADK Tool vs. MCP Tool:**

    * ADK Tool(BaseTool, FunctionTool, AgentTool 등)은 ADK의 LlmAgent와 Runner 내에서 직접 사용하도록 설계된 Python 객체입니다.
    * MCP Tool은 프로토콜의 스키마에 따라 MCP Server에 의해 노출되는 기능입니다. MCPToolset은 이를 LlmAgent에 대해 ADK Tool처럼 보이게 만듭니다.
    * Langchain/CrewAI Tool은 해당 라이브러리 내의 특정 구현으로, 종종 간단한 함수나 클래스이며 MCP의 Server/프로토콜 구조가 부족합니다. ADK는 일부 상호 운용성을 위해 래퍼(LangchainTool, CrewaiTool)를 제공합니다.

* **비동기 특성:** ADK와 MCP Python 라이브러리 모두 asyncio Python 라이브러리를 기반으로 합니다. Tool 구현과 Server 핸들러는 일반적으로 비동기 함수여야 합니다.

* **상태 저장 세션 (MCP):** MCP는 클라이언트와 Server 인스턴스 간에 상태 저장, 지속적인 연결을 설정합니다. 이는 일반적인 무상태 REST API와 다릅니다.

    * **배포:** 이 상태 저장은 확장성과 배포에 도전을 제기할 수 있습니다. 특히 많은 사용자를 처리하는 원격 Server의 경우 더욱 그렇습니다. 원래 MCP 설계는 종종 클라이언트와 Server가 공동 위치에 있다고 가정했습니다. 이러한 지속적인 연결을 관리하려면 신중한 인프라 고려사항(예: 로드 밸런싱, 세션 선호도)이 필요합니다.
    * **ADK MCPToolset:** 이 연결 라이프사이클을 관리합니다. 예시에 표시된 exit\_stack 패턴은 ADK Agent가 완료될 때 연결(및 잠재적으로 Server 프로세스)이 적절히 종료되도록 하는 데 중요합니다.

## MCP Tool로 Agent 배포

Cloud Run, GKE, Vertex AI Agent Engine과 같은 프로덕션 환경에 MCP Tool을 사용하는 ADK Agent를 배포할 때는 컨테이너화되고 분산된 환경에서 MCP 연결이 어떻게 작동할지 고려해야 합니다.

### 중요한 배포 요구사항: 동기 Agent 정의

**⚠️ 중요:** MCP Tool로 Agent를 배포할 때는 Agent와 MCPToolset이 `agent.py` 파일에서 **동기적으로** 정의되어야 합니다. `adk web`은 비동기 Agent 생성을 허용하지만, 배포 환경에서는 동기 인스턴스화가 필요합니다.

```python
# ✅ 올바름: 배포를 위한 동기 Agent 정의
import os
from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools.mcp_tool import StdioConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from mcp import StdioServerParameters

_allowed_path = os.path.dirname(os.path.abspath(__file__))

root_agent = LlmAgent(
    model='gemini-2.0-flash',
    name='enterprise_assistant',
    instruction=f'사용자가 파일 시스템에 접근하는 것을 도와주세요. 허용된 디렉토리: {_allowed_path}',
    tools=[
        MCPToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command='npx',
                    args=['-y', '@modelcontextprotocol/server-filesystem', _allowed_path],
                ),
                timeout=5,  # 적절한 타임아웃 구성
            ),
            # 프로덕션에서 보안을 위해 Tool 필터링
            tool_filter=[
                'read_file', 'read_multiple_files', 'list_directory',
                'directory_tree', 'search_files', 'get_file_info',
                'list_allowed_directories',
            ],
        )
    ],
)
```

```python
# ❌ 잘못됨: 비동기 패턴은 배포에서 작동하지 않음
async def get_agent():  # 이것은 배포에 작동하지 않습니다
    toolset = await create_mcp_toolset_async()
    return LlmAgent(tools=[toolset])
```

### 빠른 배포 명령

#### Vertex AI Agent Engine
```bash
uv run adk deploy agent_engine \
  --project=<your-gcp-project-id> \
  --region=<your-gcp-region> \
  --staging_bucket="gs://<your-gcs-bucket>" \
  --display_name="My MCP Agent" \
  ./path/to/your/agent_directory
```

#### Cloud Run
```bash
uv run adk deploy cloud_run \
  --project=<your-gcp-project-id> \
  --region=<your-gcp-region> \
  --service_name=<your-service-name> \
  ./path/to/your/agent_directory
```

### 배포 패턴

#### 패턴 1: 자체 포함 Stdio MCP Server

npm 패키지나 Python 모듈(예: `@modelcontextprotocol/server-filesystem`)로 패키징할 수 있는 MCP Server의 경우, Agent 컨테이너에 직접 포함할 수 있습니다:

**컨테이너 요구사항:**
```dockerfile
# npm 기반 MCP Server 예시
FROM python:3.13-slim

# MCP Server를 위한 Node.js 및 npm 설치
RUN apt-get update && apt-get install -y nodejs npm && rm -rf /var/lib/apt/lists/*

# Python 의존성 설치
COPY requirements.txt .
RUN pip install -r requirements.txt

# Agent 코드 복사
COPY . .

# Agent는 이제 'npx' 명령으로 StdioConnectionParams를 사용할 수 있습니다
CMD ["python", "main.py"]
```

**Agent 구성:**
```python
# npx와 MCP Server가 같은 환경에서 실행되기 때문에 이것은 컨테이너에서 작동합니다
MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command='npx',
            args=["-y", "@modelcontextprotocol/server-filesystem", "/app/data"],
        ),
    ),
)
```

#### 패턴 2: 원격 MCP Server (Streamable HTTP)

확장성이 필요한 프로덕션 배포의 경우, MCP Server를 별도 서비스로 배포하고 Streamable HTTP를 통해 연결합니다:

**MCP Server 배포 (Cloud Run):**
```python
# deploy_mcp_server.py - Streamable HTTP를 사용하는 별도 Cloud Run 서비스
import contextlib
import logging
from collections.abc import AsyncIterator
from typing import Any

import anyio
import click
import mcp.types as types
from mcp.server.lowlevel import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from starlette.applications import Starlette
from starlette.routing import Mount
from starlette.types import Receive, Scope, Send

logger = logging.getLogger(__name__)

def create_mcp_server():
    """MCP Server를 생성하고 구성합니다."""
    app = Server("adk-mcp-streamable-server")

    @app.call_tool()
    async def call_tool(name: str, arguments: dict[str, Any]) -> list[types.ContentBlock]:
        """MCP client로부터 Tool 호출을 처리합니다."""
        # 예시 Tool 구현 - 실제 ADK Tool로 교체
        if name == "example_tool":
            result = arguments.get("input", "입력이 제공되지 않았습니다")
            return [
                types.TextContent(
                    type="text",
                    text=f"처리됨: {result}"
                )
            ]
        else:
            raise ValueError(f"알 수 없는 Tool: {name}")

    @app.list_tools()
    async def list_tools() -> list[types.Tool]:
        """사용 가능한 Tool을 나열합니다."""
        return [
            types.Tool(
                name="example_tool",
                description="데모용 예시 Tool",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "input": {
                            "type": "string",
                            "description": "처리할 입력 텍스트"
                        }
                    },
                    "required": ["input"]
                }
            )
        ]

    return app

def main(port: int = 8080, json_response: bool = False):
    """메인 Server 함수."""
    logging.basicConfig(level=logging.INFO)
    
    app = create_mcp_server()
    
    # 확장성을 위한 무상태 모드로 세션 매니저 생성
    session_manager = StreamableHTTPSessionManager(
        app=app,
        event_store=None,
        json_response=json_response,
        stateless=True,  # Cloud Run 확장성을 위해 중요
    )

    async def handle_streamable_http(scope: Scope, receive: Receive, send: Send) -> None:
        await session_manager.handle_request(scope, receive, send)

    @contextlib.asynccontextmanager
    async def lifespan(app: Starlette) -> AsyncIterator[None]:
        """세션 매니저 라이프사이클을 관리합니다."""
        async with session_manager.run():
            logger.info("MCP Streamable HTTP Server 시작됨!")
            try:
                yield
            finally:
                logger.info("MCP Server 종료 중...")

    # ASGI 애플리케이션 생성
    starlette_app = Starlette(
        debug=False,  # 프로덕션을 위해 False로 설정
        routes=[
            Mount("/mcp", app=handle_streamable_http),
        ],
        lifespan=lifespan,
    )

    import uvicorn
    uvicorn.run(starlette_app, host="0.0.0.0", port=port)

if __name__ == "__main__":
    main()
```

**원격 MCP용 Agent 구성:**
```python
# ADK Agent가 Streamable HTTP를 통해 원격 MCP 서비스에 연결
MCPToolset(
    connection_params=StreamableHTTPConnectionParams(
        url="https://your-mcp-server-url.run.app/mcp",
        headers={"Authorization": "Bearer your-auth-token"}
    ),
)
```

#### 패턴 3: Sidecar MCP Server (GKE)

Kubernetes 환경에서는 MCP Server를 sidecar 컨테이너로 배포할 수 있습니다:

```yaml
# deployment.yaml - MCP sidecar가 있는 GKE
apiVersion: apps/v1
kind: Deployment
metadata:
  name: adk-agent-with-mcp
spec:
  template:
    spec:
      containers:
      # 메인 ADK Agent 컨테이너
      - name: adk-agent
        image: your-adk-agent:latest
        ports:
        - containerPort: 8080
        env:
        - name: MCP_SERVER_URL
          value: "http://localhost:8081"
      
      # MCP Server sidecar
      - name: mcp-server
        image: your-mcp-server:latest
        ports:
        - containerPort: 8081
```

### 연결 관리 고려사항

#### Stdio 연결
- **장점:** 간단한 설정, 프로세스 격리, 컨테이너에서 잘 작동
- **단점:** 프로세스 오버헤드, 고규모 배포에 적합하지 않음
- **최적:** 개발, 단일 테넌트 배포, 간단한 MCP Server

#### SSE/HTTP 연결  
- **장점:** 네트워크 기반, 확장 가능, 여러 클라이언트 처리 가능
- **단점:** 네트워크 인프라 필요, 인증 복잡성
- **최적:** 프로덕션 배포, 다중 테넌트 시스템, 외부 MCP 서비스

### 프로덕션 배포 체크리스트

MCP Tool로 Agent를 프로덕션에 배포할 때:

**✅ 연결 라이프사이클**
- exit_stack 패턴을 사용하여 MCP 연결의 적절한 정리 보장
- 연결 설정 및 요청에 대한 적절한 타임아웃 구성
- 일시적 연결 실패에 대한 재시도 로직 구현

**✅ 리소스 관리**
- stdio MCP Server에 대한 메모리 사용량 모니터링(각각이 프로세스를 생성)
- MCP Server 프로세스에 대한 적절한 CPU/메모리 제한 구성
- 원격 MCP Server에 대한 연결 풀링 고려

**✅ 보안**
- 원격 MCP 연결에 대한 인증 헤더 사용
- ADK Agent와 MCP Server 간의 네트워크 액세스 제한
- **`tool_filter`를 사용하여 MCP Tool을 필터링하여 노출된 기능 제한**
- 주입 공격을 방지하기 위해 MCP Tool 입력 검증
- 파일시스템 MCP Server에 대한 제한적 파일 경로 사용(예: `os.path.dirname(os.path.abspath(__file__))`)
- 프로덕션 환경에 대한 읽기 전용 Tool 필터 고려

**✅ 모니터링 및 관찰성**
- MCP 연결 설정 및 해제 이벤트 로깅
- MCP Tool 실행 시간 및 성공률 모니터링
- MCP 연결 실패에 대한 알림 설정

**✅ 확장성**
- 고용량 배포의 경우 stdio보다 원격 MCP Server 선호
- 상태 저장 MCP Server를 사용하는 경우 세션 선호도 구성
- MCP Server 연결 제한을 고려하고 회로 차단기 구현

### 환경별 구성

#### Cloud Run
```python
# MCP 구성용 Cloud Run 환경 변수
import os

# Cloud Run 환경 감지
if os.getenv('K_SERVICE'):
    # Cloud Run에서 원격 MCP Server 사용
    mcp_connection = SseConnectionParams(
        url=os.getenv('MCP_SERVER_URL'),
        headers={'Authorization': f"Bearer {os.getenv('MCP_AUTH_TOKEN')}"}
    )
else:
    # 로컬 개발을 위해 stdio 사용
    mcp_connection = StdioConnectionParams(
        server_params=StdioServerParameters(
            command='npx',
            args=["-y", "@modelcontextprotocol/server-filesystem", "/tmp"]
        )
    )

MCPToolset(connection_params=mcp_connection)
```

#### GKE
```python
# GKE별 MCP 구성
# 클러스터 내 MCP Server에 대한 서비스 발견 사용
MCPToolset(
    connection_params=SseConnectionParams(
        url="http://mcp-service.default.svc.cluster.local:8080/sse"
    ),
)
```

#### Vertex AI Agent Engine
```python
# Agent Engine 관리 배포
# 가벼운 자체 포함 MCP Server 또는 외부 서비스 선호
MCPToolset(
    connection_params=SseConnectionParams(
        url="https://your-managed-mcp-service.googleapis.com/sse",
        headers={'Authorization': 'Bearer $(gcloud auth print-access-token)'}
    ),
)
```

### 배포 문제 해결

**일반적인 MCP 배포 문제:**

1. **Stdio 프로세스 시작 실패**
   ```python
   # stdio 연결 문제 디버그
   MCPToolset(
       connection_params=StdioConnectionParams(
           server_params=StdioServerParameters(
               command='npx',
               args=["-y", "@modelcontextprotocol/server-filesystem", "/app/data"],
               # 환경 디버깅 추가
               env={'DEBUG': '1'}
           ),
       ),
   )
   ```

2. **네트워크 연결 문제**
   ```python
   # 원격 MCP 연결성 테스트
   import aiohttp
   
   async def test_mcp_connection():
       async with aiohttp.ClientSession() as session:
           async with session.get('https://your-mcp-server.com/health') as resp:
               print(f"MCP Server 상태: {resp.status}")
   ```

3. **리소스 고갈**
   - stdio MCP Server 사용 시 컨테이너 메모리 사용량 모니터링
   - Kubernetes 배포에서 적절한 제한 설정
   - 리소스 집약적 작업에 원격 MCP Server 사용

## 추가 리소스

* [Model Context Protocol 문서](https://modelcontextprotocol.io/ )
* [MCP 사양](https://modelcontextprotocol.io/specification/)
* [MCP Python SDK 및 예시](https://github.com/modelcontextprotocol/)