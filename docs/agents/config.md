# Agent Config로 Agent 구축하기

## 요약

이 문서는 ADK의 Agent Config 기능에 대해 설명합니다. Agent Config는 코드를 작성하지 않고도 YAML 형식의 텍스트 파일을 사용하여 ADK 워크플로우를 구축할 수 있게 해주는 기능입니다.

주요 특징:
- **코드 없는 Agent 구축**: YAML 파일로 Agent 정의
- **간단한 설정**: Agent 이름, 모델, 설명, 지시사항 등을 간단히 정의
- **복잡한 구성 지원**: Functions, Tools, Sub-Agents 등 포함 가능
- **다양한 실행 방법**: 웹 UI, 터미널, API 서버 모드 지원

현재 실험적 기능으로 Gemini 모델만 지원하며, Python 환경이 필요합니다.

---

ADK Agent Config 기능을 사용하면 코드를 작성하지 않고도 ADK 워크플로우를 구축할 수 있습니다. Agent Config는 Agent에 대한 간단한 설명이 포함된 YAML 형식의 텍스트 파일을 사용하여, 거의 모든 사람이 ADK Agent를 조립하고 실행할 수 있게 해줍니다. 다음은 기본 Agent Config 정의의 간단한 예입니다:

```
name: assistant_agent
model: gemini-2.5-flash
description: A helper agent that can answer users' questions.
instruction: You are an agent to help answer users' various questions.
```

Agent Config 파일을 사용하여 Functions, Tools, Sub-Agents 등을 포함할 수 있는 더 복잡한 Agent를 구축할 수 있습니다. 이 페이지는 Agent Config 기능을 사용하여 ADK 워크플로우를 구축하고 실행하는 방법을 설명합니다. Agent Config 형식에서 지원하는 구문과 설정에 대한 자세한 정보는 [Agent Config 구문 참조](/adk-docs/api-reference/agentconfig/)를 참조하세요.

!!! example "실험적"
    Agent Config 기능은 실험적이며 일부 [알려진 제한사항](#known-limitations)이 있습니다. 여러분의 [피드백](https://github.com/google/adk-python/issues/new?template=feature_request.md&labels=agent%20config)을 환영합니다!

## 시작하기

이 섹션은 설치 설정, Agent 구축, Agent 실행을 포함하여 ADK와 Agent Config 기능을 사용하여 Agent를 설정하고 구축을 시작하는 방법을 설명합니다.

### 설정

Google Agent Development Kit 라이브러리를 설치하고 Gemini API와 같은 생성형 AI 모델에 대한 액세스 키를 제공해야 합니다. 이 섹션은 Agent Config 파일로 Agent를 실행하기 전에 설치하고 구성해야 하는 것들에 대한 세부사항을 제공합니다.

!!! note
    Agent Config 기능은 현재 Gemini 모델만 지원합니다. 추가적인 기능 제한에 대한 자세한 정보는 [알려진 제한사항](#known-limitations)을 참조하세요.

Agent Config와 함께 ADK를 설정하려면:

1.  [설치](/adk-docs/get-started/installation/#python) 지침을 따라 ADK Python 라이브러리를 설치합니다. *현재 Python이 필요합니다.* 자세한 정보는 [알려진 제한사항](?tab=t.0#heading=h.xefmlyt7zh0i)을 참조하세요.
1.  터미널에서 다음 명령을 실행하여 ADK가 설치되었는지 확인합니다:

        adk --version

    이 명령은 설치된 ADK 버전을 표시해야 합니다.

!!! Tip
    `adk` 명령이 실행되지 않고 2단계에서 버전이 나열되지 않으면 Python 환경이 활성화되어 있는지 확인하세요. Mac과 Linux에서는 터미널에서 `source .venv/bin/activate`를 실행하세요. 다른 플랫폼 명령에 대해서는 [설치](/adk-docs/get-started/installation/#python) 페이지를 참조하세요.

### Agent 구축하기

Agent Config를 사용하여 Agent를 구축하려면 `adk create` 명령을 사용하여 Agent의 프로젝트 파일을 생성한 다음, 생성된 `root_agent.yaml` 파일을 편집합니다.

Agent Config 사용을 위한 ADK 프로젝트를 생성하려면:

1.  터미널 창에서 다음 명령을 실행하여 설정 기반 Agent를 생성합니다:

        adk create --type=config my_agent

    이 명령은 `root_agent.yaml` 파일과 `.env` 파일을 포함하는 `my_agent/` 폴더를 생성합니다.

1.  `my_agent/.env` 파일에서 Agent가 생성형 AI 모델 및 기타 서비스에 액세스할 수 있도록 환경 변수를 설정합니다:

    1.  Google API를 통한 Gemini 모델 액세스를 위해 파일에 API 키가 포함된 줄을 추가합니다:

            GOOGLE_GENAI_USE_VERTEXAI=0
            GOOGLE_API_KEY=<your-Google-Gemini-API-key>

        Google AI Studio [API Keys](https://aistudio.google.com/app/apikey) 페이지에서 API 키를 얻을 수 있습니다.

    1.  Google Cloud를 통한 Gemini 모델 액세스를 위해 파일에 다음 줄들을 추가합니다:

            GOOGLE_GENAI_USE_VERTEXAI=1
            GOOGLE_CLOUD_PROJECT=<your_gcp_project>
            GOOGLE_CLOUD_LOCATION=us-central1

        Cloud Project 생성에 대한 정보는 Google Cloud 문서의 [프로젝트 생성 및 관리](https://cloud.google.com/resource-manager/docs/creating-managing-projects)를 참조하세요.

1.  텍스트 편집기를 사용하여 Agent Config 파일 `my_agent/root_agent.yaml`을 아래와 같이 편집합니다:

```
# yaml-language-server: $schema=https://raw.githubusercontent.com/google/adk-python/refs/heads/main/src/google/adk/agents/config_schemas/AgentConfig.json
name: assistant_agent
model: gemini-2.5-flash
description: A helper agent that can answer users' questions.
instruction: You are an agent to help answer users' various questions.
```

ADK [샘플 저장소](https://github.com/search?q=repo%3Agoogle%2Fadk-python+path%3A%2F%5Econtributing%5C%2Fsamples%5C%2F%2F+.yaml&type=code) 또는 [Agent Config 구문](/adk-docs/api-reference/agentconfig/) 참조를 참조하여 `root_agent.yaml` Agent 구성 파일에 대한 더 많은 구성 옵션을 발견할 수 있습니다.

### Agent 실행하기

Agent Config 편집을 완료하면 웹 인터페이스, 명령줄 터미널 실행 또는 API 서버 모드를 사용하여 Agent를 실행할 수 있습니다.

Agent Config로 정의된 Agent를 실행하려면:

1.  터미널에서 `root_agent.yaml` 파일이 포함된 `my_agent/` 디렉토리로 이동합니다.
1.  다음 명령 중 하나를 입력하여 Agent를 실행합니다:
    -   `adk web` - Agent용 웹 UI 인터페이스를 실행합니다.
    -   `adk run` - 사용자 인터페이스 없이 터미널에서 Agent를 실행합니다.
    -   `adk api_server` - 다른 애플리케이션에서 사용할 수 있는 서비스로 Agent를 실행합니다.

Agent를 실행하는 방법에 대한 자세한 정보는 [빠른 시작](/adk-docs/get-started/quickstart/#run-your-agent)의 *Agent 실행하기* 항목을 참조하세요. ADK 명령줄 옵션에 대한 자세한 정보는 [ADK CLI 참조](/adk-docs/api-reference/cli/)를 참조하세요.

## 예제 구성

이 섹션은 Agent 구축을 시작할 수 있도록 Agent Config 파일의 예제를 보여줍니다. 추가적이고 더 완전한 예제는 ADK [샘플 저장소](https://github.com/search?q=repo%3Agoogle%2Fadk-python+path%3A%2F%5Econtributing%5C%2Fsamples%5C%2F%2F+root_agent.yaml&type=code)를 참조하세요.

### 내장 도구 예제

다음 예제는 Google 검색을 사용하기 위한 내장 ADK 도구 함수를 사용하여 Agent에 기능을 제공합니다. 이 Agent는 사용자 요청에 응답하기 위해 검색 도구를 자동으로 사용합니다.

```
# yaml-language-server: $schema=https://raw.githubusercontent.com/google/adk-python/refs/heads/main/src/google/adk/agents/config_schemas/AgentConfig.json
name: search_agent
model: gemini-2.0-flash
description: 'an agent whose job it is to perform Google search queries and answer questions about the results.'
instruction: You are an agent whose job is to perform Google search queries and answer questions about the results.
tools:
  - name: google_search
```

자세한 내용은 [ADK 샘플 저장소](https://github.com/google/adk-python/blob/main/contributing/samples/tool_builtin_config/root_agent.yaml)에서 이 샘플의 전체 코드를 참조하세요.

### 사용자 정의 도구 예제

다음 예제는 Python 코드로 구축된 사용자 정의 도구를 사용하며 구성 파일의 `tools:` 섹션에 나열되어 있습니다. 이 Agent는 사용자가 제공한 숫자 목록이 소수인지 확인하는 데 이 도구를 사용합니다.

```
# yaml-language-server: $schema=https://raw.githubusercontent.com/google/adk-python/refs/heads/main/src/google/adk/agents/config_schemas/AgentConfig.json
agent_class: LlmAgent
model: gemini-2.5-flash
name: prime_agent
description: Handles checking if numbers are prime.
instruction: |
  You are responsible for checking whether numbers are prime.
  When asked to check primes, you must call the check_prime tool with a list of integers.
  Never attempt to determine prime numbers manually.
  Return the prime number results to the root agent.
tools:
  - name: ma_llm.check_prime
```

자세한 내용은 [ADK 샘플 저장소](https://github.com/google/adk-python/blob/main/contributing/samples/multi_agent_llm_config/prime_agent.yaml)에서 이 샘플의 전체 코드를 참조하세요.

### 하위 Agent 예제

다음 예제는 구성 파일의 `sub_agents:` 섹션에 두 개의 하위 Agent가 정의된 Agent와 구성 파일의 `tools:` 섹션에 예제 도구를 보여줍니다. 이 Agent는 사용자가 원하는 것을 결정하고 요청을 해결하기 위해 하위 Agent 중 하나에게 위임합니다. 하위 Agent들은 Agent Config YAML 파일을 사용하여 정의됩니다.

```
# yaml-language-server: $schema=https://raw.githubusercontent.com/google/adk-python/refs/heads/main/src/google/adk/agents/config_schemas/AgentConfig.json
agent_class: LlmAgent
model: gemini-2.5-flash
name: root_agent
description: Learning assistant that provides tutoring in code and math.
instruction: |
  You are a learning assistant that helps students with coding and math questions.

  You delegate coding questions to the code_tutor_agent and math questions to the math_tutor_agent.

  Follow these steps:
  1. If the user asks about programming or coding, delegate to the code_tutor_agent.
  2. If the user asks about math concepts or problems, delegate to the math_tutor_agent.
  3. Always provide clear explanations and encourage learning.
sub_agents:
  - config_path: code_tutor_agent.yaml
  - config_path: math_tutor_agent.yaml
```

자세한 내용은 [ADK 샘플 저장소](https://github.com/google/adk-python/blob/main/contributing/samples/multi_agent_basic_config/root_agent.yaml)에서 이 샘플의 전체 코드를 참조하세요.

## Agent Config 배포

Agent Config Agent는 코드 기반 Agent와 동일한 절차를 사용하여 [Cloud Run](/adk-docs/deploy/cloud-run/)과 [Agent Engine](/adk-docs/deploy/agent-engine/)으로 배포할 수 있습니다. Agent Config 기반 Agent를 준비하고 배포하는 방법에 대한 자세한 정보는 [Cloud Run](/adk-docs/deploy/cloud-run/)과 [Agent Engine](/adk-docs/deploy/agent-engine/) 배포 가이드를 참조하세요.

## 알려진 제한사항 {#known-limitations}

Agent Config 기능은 실험적이며 다음과 같은 제한사항이 있습니다:

-   **모델 지원:** 현재 Gemini 모델만 지원됩니다. 서드파티 모델과의 통합이 진행 중입니다.
-   **프로그래밍 언어:** Agent Config 기능은 현재 도구 및 프로그래밍 코드가 필요한 기타 기능에 대해 Python 코드만 지원합니다.
-   **ADK 도구 지원:** 다음 ADK 도구들이 Agent Config 기능에서 지원되지만, *모든 도구가 완전히 지원되는 것은 아닙니다*:
    -   `google_search`
    -   `load_artifacts`
    -   `url_context`
    -   `exit_loop`
    -   `preload_memory`
    -   `get_user_choice`
    -   `enterprise_web_search`
    -   `load_web_page`: 웹 페이지에 액세스하려면 완전한 경로가 필요합니다.
-   **Agent 유형 지원:** `LangGraphAgent`와 `A2aAgent` 유형은 아직 지원되지 않습니다.
    -   `AgentTool`
    -   `LongRunningFunctionTool`
    -   `VertexAiSearchTool`
    -   `MCPToolset`
    -   `CrewaiTool`
    -   `LangchainTool`
    -   `ExampleTool`

## 다음 단계

ADK Agent Config로 무엇을 어떻게 구축할지에 대한 아이디어는 ADK [adk-samples](https://github.com/search?q=repo:google/adk-python+path:/%5Econtributing%5C/samples%5C//+root_agent.yaml&type=code) 저장소의 yaml 기반 Agent 정의를 참조하세요. Agent Config 형식에서 지원하는 구문과 설정에 대한 자세한 정보는 [Agent Config 구문 참조](/adk-docs/api-reference/agentconfig/)를 참조하세요.
