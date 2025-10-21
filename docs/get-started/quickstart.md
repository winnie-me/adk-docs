# Quickstart

## 📋 요약

이 Quickstart 가이드는 다음 내용을 다룹니다:

1. **환경 설정 및 ADK 설치**: Python/Java 환경에서 Agent Development Kit 설치
2. **Agent 프로젝트 생성**: 기본적인 multi-tool agent 프로젝트 구조 생성
3. **모델 설정**: Gemini (Google AI Studio 또는 Vertex AI) 인증 및 설정
4. **Agent 실행**: 세 가지 방법으로 agent 실행
   - Dev UI (브라우저 기반 인터랙티브 UI)
   - Terminal (명령줄 인터페이스)
   - API Server (FastAPI 서버)

이 가이드를 통해 여러 도구를 가진 기본 agent를 만들고 로컬에서 실행할 수 있습니다.

<!-- <img src="../../assets/quickstart.png" alt="Quickstart setup"> -->

이 quickstart는 Python 3.9+ 또는 Java 17+와 terminal 접근이 가능한 로컬 IDE (VS Code, PyCharm, IntelliJ IDEA 등)를 가정합니다. 이 방법은 애플리케이션을 완전히 로컬 머신에서 실행하며 내부 개발에 권장됩니다.

## 1. 환경 설정 및 ADK 설치 { #set-up-environment-install-adk }

=== "Python"

    가상환경 생성 및 활성화 (권장):

    ```bash
    # 생성
    python -m venv .venv
    # 활성화 (새로운 terminal마다)
    # macOS/Linux: source .venv/bin/activate
    # Windows CMD: .venv\Scripts\activate.bat
    # Windows PowerShell: .venv\Scripts\Activate.ps1
    ```

    ADK 설치:

    ```bash
    pip install google-adk
    ```

=== "Java"

    ADK를 설치하고 환경을 설정하려면 다음 단계를 진행하세요.

## 2. Agent 프로젝트 생성 { #create-agent-project }

### 프로젝트 구조

=== "Python"

    다음 프로젝트 구조를 생성해야 합니다:

    ```console
    parent_folder/
        multi_tool_agent/
            __init__.py
            agent.py
            .env
    ```

    `multi_tool_agent` 폴더를 생성하세요:

    ```bash
    mkdir multi_tool_agent/
    ```

    !!! info "Windows 사용자를 위한 참고사항"

        다음 몇 단계에서 Windows에서 ADK를 사용할 때는 다음 명령어들(`mkdir`, `echo`)이 일반적으로 null 바이트나 잘못된 인코딩으로 파일을 생성하므로 File Explorer나 IDE를 사용하여 Python 파일을 생성하는 것을 권장합니다.

    ### `__init__.py`

    이제 폴더에 `__init__.py` 파일을 생성하세요:

    ```shell
    echo "from . import agent" > multi_tool_agent/__init__.py
    ```

    이제 `__init__.py` 파일이 다음과 같이 보일 것입니다:

    ```python title="multi_tool_agent/__init__.py"
    --8<-- "examples/python/snippets/get-started/multi_tool_agent/__init__.py"
    ```

    ### `agent.py`

    같은 폴더에 `agent.py` 파일을 생성하세요:

    === "OS X &amp; Linux"
        ```shell
        touch multi_tool_agent/agent.py
        ```

    === "Windows"
        ```shell
        type nul > multi_tool_agent/agent.py
        ```

    다음 코드를 `agent.py`에 복사하여 붙여넣으세요:

    ```python title="multi_tool_agent/agent.py"
    --8<-- "examples/python/snippets/get-started/multi_tool_agent/agent.py"
    ```

    ### `.env`

    같은 폴더에 `.env` 파일을 생성하세요:

    === "OS X &amp; Linux"
        ```shell
        touch multi_tool_agent/.env
        ```

    === "Windows"
        ```shell
        type nul > multi_tool_agent\.env
        ```

    이 파일에 대한 자세한 설명은 다음 섹션 [모델 설정](#set-up-the-model)에서 다룹니다.

=== "Java"

    Java 프로젝트는 일반적으로 다음 프로젝트 구조를 가집니다:

    ```console
    project_folder/
    ├── pom.xml (or build.gradle)
    ├── src/
    ├── └── main/
    │       └── java/
    │           └── agents/
    │               └── multitool/
    └── test/
    ```

    ### `MultiToolAgent.java` 생성

    `src/main/java/agents/multitool/` 디렉토리의 `agents.multitool` 패키지에 `MultiToolAgent.java` 소스 파일을 생성하세요.

    다음 코드를 `MultiToolAgent.java`에 복사하여 붙여넣으세요:

    ```java title="agents/multitool/MultiToolAgent.java"
    --8<-- "examples/java/cloud-run/src/main/java/agents/multitool/MultiToolAgent.java:full_code"
    ```

![intro_components.png](../assets/quickstart-flow-tool.png)

## 3. 모델 설정 { #set-up-the-model }

사용자 요청을 이해하고 응답을 생성하는 agent의 능력은 Large Language Model (LLM)에 의해 제공됩니다. Agent는 이 외부 LLM 서비스에 대한 보안 호출을 수행해야 하며, 이는 **인증 자격 증명이 필요**합니다. 유효한 인증 없이는 LLM 서비스가 agent의 요청을 거부하고, agent는 작동할 수 없습니다.

!!!tip "모델 인증 가이드"
    다양한 모델에 대한 인증에 대한 자세한 가이드는 [인증 가이드](../agents/models.md#google-ai-studio)를 참조하세요.
    이는 agent가 LLM 서비스에 호출을 할 수 있도록 하는 중요한 단계입니다.

=== "Gemini - Google AI Studio"
    1. [Google AI Studio](https://aistudio.google.com/apikey)에서 API key를 받으세요.
    2. Python을 사용할 때는 (`multi_tool_agent/`) 내부에 있는 **`.env`** 파일을 열고 다음 코드를 복사하여 붙여넣으세요.

        ```env title="multi_tool_agent/.env"
        GOOGLE_GENAI_USE_VERTEXAI=FALSE
        GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_API_KEY_HERE
        ```

        Java를 사용할 때는 환경 변수를 정의하세요:

        ```console title="terminal"
        export GOOGLE_GENAI_USE_VERTEXAI=FALSE
        export GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_API_KEY_HERE
        ```

    3. `PASTE_YOUR_ACTUAL_API_KEY_HERE`를 실제 `API KEY`로 교체하세요.

=== "Gemini - Google Cloud Vertex AI"
    1. [Google Cloud 프로젝트](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-gcp)를 설정하고 [Vertex AI API를 활성화](https://console.cloud.google.com/flows/enableapi?apiid=aiplatform.googleapis.com)하세요.
    2. [gcloud CLI](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-local)를 설정하세요.
    3. terminal에서 `gcloud auth application-default login`을 실행하여 Google Cloud에 인증하세요.
    4. Python을 사용할 때는 (`multi_tool_agent/`) 내부에 있는 **`.env`** 파일을 열고 다음 코드를 복사하여 붙여넣고 프로젝트 ID와 위치를 업데이트하세요.

        ```env title="multi_tool_agent/.env"
        GOOGLE_GENAI_USE_VERTEXAI=TRUE
        GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
        GOOGLE_CLOUD_LOCATION=LOCATION
        ```

        Java를 사용할 때는 환경 변수를 정의하세요:

        ```console title="terminal"
        export GOOGLE_GENAI_USE_VERTEXAI=TRUE
        export GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
        export GOOGLE_CLOUD_LOCATION=LOCATION
        ```

=== "Gemini - Google Cloud Vertex AI with Express Mode"
    1. 무료 Google Cloud 프로젝트에 가입하고 적격 계정으로 Gemini를 무료로 사용할 수 있습니다!
        * [Vertex AI Express Mode가 있는 Google Cloud 프로젝트](https://cloud.google.com/vertex-ai/generative-ai/docs/start/express-mode/overview)를 설정하세요
        * Express mode 프로젝트에서 API key를 받으세요. 이 key는 ADK와 함께 사용하여 Gemini 모델을 무료로 사용할 수 있으며, Agent Engine 서비스에도 접근할 수 있습니다.
    2. Python을 사용할 때는 (`multi_tool_agent/`) 내부에 있는 **`.env`** 파일을 열고 다음 코드를 복사하여 붙여넣고 프로젝트 ID와 위치를 업데이트하세요.

        ```env title="multi_tool_agent/.env"
        GOOGLE_GENAI_USE_VERTEXAI=TRUE
        GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_EXPRESS_MODE_API_KEY_HERE
        ```

        Java를 사용할 때는 환경 변수를 정의하세요:

        ```console title="terminal"
        export GOOGLE_GENAI_USE_VERTEXAI=TRUE
        export GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_EXPRESS_MODE_API_KEY_HERE
        ```

## 4. Agent 실행 { #run-your-agent }

=== "Python"

    terminal을 사용하여 agent 프로젝트의 상위 디렉토리로 이동하세요 (예: `cd ..` 사용):

    ```console
    parent_folder/      <-- 이 디렉토리로 이동
        multi_tool_agent/
            __init__.py
            agent.py
            .env
    ```

    agent와 상호작용하는 여러 방법이 있습니다:

    === "Dev UI (adk web)"

        !!! success "Vertex AI 사용자를 위한 인증 설정"
            이전 단계에서 **"Gemini - Google Cloud Vertex AI"**를 선택했다면, dev UI를 시작하기 전에 Google Cloud에 인증해야 합니다.
            
            이 명령어를 실행하고 프롬프트를 따르세요:
            ```bash
            gcloud auth application-default login
            ```
            
            **참고:** "Gemini - Google AI Studio"를 사용하는 경우 이 단계를 건너뛰세요.

        **dev UI**를 시작하려면 다음 명령어를 실행하세요.

        ```shell
        adk web
        ```
        
        !!!info "Windows 사용자를 위한 참고사항"

            `_make_subprocess_transport NotImplementedError`가 발생하면 대신 `adk web --no-reload`를 사용해보세요.


        **1단계:** 제공된 URL (보통 `http://localhost:8000` 또는 `http://127.0.0.1:8000`)을 브라우저에서 직접 열세요.

        **2단계.** UI의 왼쪽 상단에서 드롭다운에서 agent를 선택할 수 있습니다. "multi_tool_agent"를 선택하세요.

        !!!note "문제 해결"

            드롭다운 메뉴에서 "multi_tool_agent"가 보이지 않으면 `adk web`을 agent 폴더의 **상위 폴더**에서 실행하고 있는지 확인하세요 (즉, multi_tool_agent의 상위 폴더).

        **3단계.** 이제 텍스트박스를 사용하여 agent와 채팅할 수 있습니다:

        ![adk-web-dev-ui-chat.png](../assets/adk-web-dev-ui-chat.png)


        **4단계.** 왼쪽의 `Events` 탭을 사용하여 액션을 클릭하여 개별 function call, 응답 및 모델 응답을 검사할 수 있습니다:

        ![adk-web-dev-ui-function-call.png](../assets/adk-web-dev-ui-function-call.png)

        `Events` 탭에서 `Trace` 버튼을 클릭하여 각 이벤트의 trace 로그를 볼 수 있으며, 각 function call의 지연 시간을 보여줍니다:

        ![adk-web-dev-ui-trace.png](../assets/adk-web-dev-ui-trace.png)

        **5단계.** 마이크를 활성화하고 agent와 대화할 수도 있습니다:

        !!!note "음성/비디오 스트리밍을 위한 모델 지원"

            ADK에서 음성/비디오 스트리밍을 사용하려면 Gemini Live API를 지원하는 Gemini 모델을 사용해야 합니다. Gemini Live API를 지원하는 **모델 ID**는 다음 문서에서 찾을 수 있습니다:

            - [Google AI Studio: Gemini Live API](https://ai.google.dev/gemini-api/docs/models#live-api)
            - [Vertex AI: Gemini Live API](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api)

            그런 다음 앞서 생성한 `agent.py` 파일의 `root_agent`에서 `model` 문자열을 교체할 수 있습니다 ([섹션으로 이동](#agentpy)). 코드는 다음과 같이 보일 것입니다:

            ```py
            root_agent = Agent(
                name="weather_time_agent",
                model="replace-me-with-model-id", #예: gemini-2.0-flash-live-001
                ...
            ```

        ![adk-web-dev-ui-audio.png](../assets/adk-web-dev-ui-audio.png)

    === "Terminal (adk run)"

        !!! tip

            `adk run`을 사용할 때 다음과 같이 명령어에 텍스트를 파이프하여 agent에 프롬프트를 주입할 수 있습니다:

            ```shell
            "Please start by listing files" | adk run file_listing_agent
            ```
            
        Weather agent와 채팅하려면 다음 명령어를 실행하세요.

        ```
        adk run multi_tool_agent
        ```

        ![adk-run.png](../assets/adk-run.png)

        종료하려면 Cmd/Ctrl+C를 사용하세요.

    === "API Server (adk api_server)"

        `adk api_server`는 단일 명령어로 로컬 FastAPI 서버를 생성할 수 있게 해주며, agent를 배포하기 전에 로컬 cURL 요청을 테스트할 수 있습니다.

        ![adk-api-server.png](../assets/adk-api-server.png)

        테스트를 위해 `adk api_server`를 사용하는 방법을 알아보려면 [테스트 문서](testing.md)를 참조하세요.

=== "Java"

    terminal을 사용하여 agent 프로젝트의 상위 디렉토리로 이동하세요 (예: `cd ..` 사용):

    ```console
    project_folder/                <-- 이 디렉토리로 이동
    ├── pom.xml (or build.gradle)
    ├── src/
    ├── └── main/
    │       └── java/
    │           └── agents/
    │               └── multitool/
    │                   └── MultiToolAgent.java
    └── test/
    ```

    === "Dev UI"

        Dev UI를 시작하려면 terminal에서 다음 명령어를 실행하세요.

        **Dev UI 서버의 main class 이름을 변경하지 마세요.**

        ```console title="terminal"
        mvn exec:java \
            -Dexec.mainClass="com.google.adk.web.AdkWebServer" \
            -Dexec.args="--adk.agents.source-dir=src/main/java" \
            -Dexec.classpathScope="compile"
        ```

        **1단계:** 제공된 URL (보통 `http://localhost:8080` 또는 `http://127.0.0.1:8080`)을 브라우저에서 직접 열세요.

        **2단계.** UI의 왼쪽 상단에서 드롭다운에서 agent를 선택할 수 있습니다. "multi_tool_agent"를 선택하세요.

        !!!note "문제 해결"

            드롭다운 메뉴에서 "multi_tool_agent"가 보이지 않으면 Java 소스 코드가 있는 위치에서 `mvn` 명령어를 실행하고 있는지 확인하세요 (보통 `src/main/java`).

        **3단계.** 이제 텍스트박스를 사용하여 agent와 채팅할 수 있습니다:

        ![adk-web-dev-ui-chat.png](../assets/adk-web-dev-ui-chat.png)

        **4단계.** 액션을 클릭하여 개별 function call, 응답 및 모델 응답을 검사할 수 있습니다:

        ![adk-web-dev-ui-function-call.png](../assets/adk-web-dev-ui-function-call.png)

    === "Maven"

        Maven을 사용하여 다음 명령어로 Java 클래스의 `main()` 메서드를 실행하세요:

        ```console title="terminal"
        mvn compile exec:java -Dexec.mainClass="agents.multitool.MultiToolAgent"
        ```

    === "Gradle"

        Gradle을 사용할 때는 `build.gradle` 또는 `build.gradle.kts` 빌드 파일의 `plugins` 섹션에 다음 Java 플러그인이 있어야 합니다:

        ```groovy
        plugins {
            id('java')
            // other plugins
        }
        ```

        그런 다음 빌드 파일의 최상위 레벨에서 agent의 `main()` 메서드를 실행하는 새로운 task를 생성하세요:

        ```groovy
        tasks.register('runAgent', JavaExec) {
            classpath = sourceSets.main.runtimeClasspath
            mainClass = 'agents.multitool.MultiToolAgent'
        }
        ```

        마지막으로 명령줄에서 다음 명령어를 실행하세요:

        ```console
        gradle runAgent
        ```



### 📝 시도해볼 예시 프롬프트

* 뉴욕의 날씨는 어떤가요?
* 뉴욕의 시간은 몇 시인가요?
* 파리의 날씨는 어떤가요?
* 파리의 시간은 몇 시인가요?

## 🎉 축하합니다!

ADK를 사용하여 첫 번째 agent를 성공적으로 생성하고 상호작용했습니다!

---

## 🛣️ 다음 단계

* **튜토리얼로 이동**: agent에 memory, session, state를 추가하는 방법을 배우세요:
  [튜토리얼](../tutorials/index.md).
* **고급 설정 탐색:** 프로젝트 구조, 설정 및 기타 인터페이스에 대한 심화 학습을 위해 [설정](installation.md) 섹션을 살펴보세요.
* **핵심 개념 이해:** [agent 개념](../agents/index.md)에 대해 알아보세요.
