# Cloud Trace를 사용한 Agent 관찰성

## 요약

ADK의 **Cloud Trace** 통합은 Google Cloud Observability의 핵심 구성요소로, 클라우드 배포된 agent의 상호작용을 중앙화된 대시보드에서 관찰할 수 있게 해줍니다.

**주요 특징:**
- **OpenTelemetry 기반:** 오픈소스 표준을 활용한 언어 및 수집 방법 지원
- **자동 추적:** agent 상호작용의 지연 시간 및 오류 진단을 위한 자동 데이터 수집
- **시각적 분석:** Trace Explorer를 통한 히트맵, 라인 차트, 워터폴 뷰 제공

**지원하는 배포 방식:**
- **Agent Engine 배포:** `adk deploy agent_engine --trace_to_cloud` 또는 Python SDK의 `enable_tracing=True`
- **Cloud Run 배포:** `adk deploy cloud_run --trace_to_cloud`
- **커스터마이즈된 배포:** `get_fast_api_app` 모듈 또는 `CloudTraceSpanExporter` 사용

**추적되는 Span 유형:**
- `invocation`: 전체 호출 프로세스
- `agent_run`: agent 실행 단계
- `call_llm`: LLM 호출
- `execute_tool`: 도구 실행

**활용 사례:**
- 복잡한 agent 워크플로우의 성능 병목 지점 식별
- 서비스 간 통신 지연 시간 분석
- 도구 호출 및 LLM 응답 시간 모니터링
- 오류 발생 지점 및 원인 분석

---

With ADK, you've already capable of inspecting and observing your agent interaction locally utilizing the powerful web development UI discussed in [here](https://google.github.io/adk-docs/evaluate/#debugging-with-the-trace-view). However, if we aim for cloud deployment, we will need a centralized dashboard to observe real traffic.

ADK를 사용하면 [여기](https://google.github.io/adk-docs/evaluate/#debugging-with-the-trace-view)에서 논의된 강력한 웹 개발 UI를 활용하여 agent 상호작용을 로컬에서 검사하고 관찰할 수 있습니다. 그러나 클라우드 배포를 목표로 한다면, 실제 트래픽을 관찰할 수 있는 중앙화된 대시보드가 필요합니다.

Cloud Trace는 Google Cloud Observability의 구성요소입니다. 추적 기능에 특별히 집중하여 애플리케이션의 성능을 모니터링, 디버깅, 개선하는 강력한 도구입니다. Agent Development Kit (ADK) 애플리케이션의 경우, Cloud Trace는 포괄적인 추적을 가능하게 하여 요청이 agent의 상호작용을 통해 어떻게 흐르는지 이해하고 AI agent 내의 성능 병목 지점이나 오류를 식별하는 데 도움을 줍니다.

## 개요

Cloud Trace는 많은 언어와 추적 데이터 생성 수집 방법을 지원하는 오픈소스 표준인 [OpenTelemetry](https://opentelemetry.io/)를 기반으로 구축되었습니다. 이는 OpenTelemetry 호환 계측을 활용하는 ADK 애플리케이션의 관찰성 관행과 일치하며, 다음을 가능하게 합니다:

- **Agent 상호작용 추적:** Cloud Trace는 프로젝트에서 추적 데이터를 지속적으로 수집하고 분석하여 ADK 애플리케이션 내의 지연 시간 문제와 오류를 신속하게 진단할 수 있게 합니다. 이 자동 데이터 수집은 복잡한 agent 워크플로우에서 문제를 식별하는 과정을 단순화합니다.
- **문제 디버깅:** 상세한 추적을 분석하여 지연 시간 문제와 오류를 신속하게 진단합니다. 다양한 서비스 간의 통신 지연 시간 증가나 도구 호출과 같은 특정 agent 액션 중에 나타나는 문제를 이해하는 데 중요합니다.
- **심층 분석 및 시각화:** Trace Explorer는 추적을 분석하는 주요 도구로, span 지속 시간에 대한 히트맵과 요청/오류 비율에 대한 라인 차트와 같은 시각적 도구를 제공합니다. 또한 서비스와 작업별로 그룹화할 수 있는 spans 테이블을 제공하여 대표적인 추적에 대한 원클릭 접근과 워터폴 뷰를 제공하여 agent의 실행 경로 내에서 병목 지점과 오류 소스를 쉽게 식별할 수 있게 합니다.

다음 예시는 다음과 같은 agent 디렉토리 구조를 가정합니다:

```
working_dir/
├── weather_agent/
│   ├── agent.py
│   └── __init__.py
└── deploy_agent_engine.py
└── deploy_fast_api_app.py
└── agent_runner.py
```

```python
# weather_agent/agent.py

import os
from google.adk.agents import Agent

os.environ.setdefault("GOOGLE_CLOUD_PROJECT", "{your-project-id}")
os.environ.setdefault("GOOGLE_CLOUD_LOCATION", "global")
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "True")


# 도구 함수 정의
def get_weather(city: str) -> dict:
    """지정된 도시의 현재 날씨 보고서를 검색합니다.

    Args:
        city (str): 날씨 보고서를 검색할 도시 이름.

    Returns:
        dict: 상태와 결과 또는 오류 메시지.
    """
    if city.lower() == "new york":
        return {
            "status": "success",
            "report": (
                "뉴욕의 날씨는 섭씨 25도(화씨 77도)의 맑은 날씨입니다."
            ),
        }
    else:
        return {
            "status": "error",
            "error_message": f"'{city}'의 날씨 정보를 사용할 수 없습니다.",
        }


# 도구가 있는 agent 생성
root_agent = Agent(
    name="weather_agent",
    model="gemini-2.5-flash",
    description="날씨 도구를 사용하여 질문에 답변하는 Agent.",
    instruction="답변을 찾기 위해 사용 가능한 도구를 사용해야 합니다.",
    tools=[get_weather],
)
```

## Cloud Trace 설정

### Agent Engine 배포 설정

#### Agent Engine 배포 - ADK CLI에서

Agent Engine 배포를 위해 `adk deploy agent_engine` 명령어를 사용하여 agent를 배포할 때 `--trace_to_cloud` 플래그를 추가하여 클라우드 추적을 활성화할 수 있습니다.

```bash
adk deploy agent_engine \
    --project=$GOOGLE_CLOUD_PROJECT \
    --region=$GOOGLE_CLOUD_LOCATION \
    --staging_bucket=$STAGING_BUCKET \
    --trace_to_cloud \
    $AGENT_PATH
```

#### Agent Engine 배포 - Python SDK에서

Python SDK 사용을 선호한다면, `AdkApp` 객체를 초기화할 때 `enable_tracing=True`를 추가하여 클라우드 추적을 활성화할 수 있습니다.

```python
# deploy_agent_engine.py

from vertexai.preview import reasoning_engines
from vertexai import agent_engines
from weather_agent.agent import root_agent

import vertexai

PROJECT_ID = "{your-project-id}"
LOCATION = "{your-preferred-location}"
STAGING_BUCKET = "{your-staging-bucket}"

vertexai.init(
    project=PROJECT_ID,
    location=LOCATION,
    staging_bucket=STAGING_BUCKET,
)

adk_app = reasoning_engines.AdkApp(
    agent=root_agent,
    enable_tracing=True,
)


remote_app = agent_engines.create(
    agent_engine=adk_app,
    extra_packages=[
        "./weather_agent",
    ],
    requirements=[
        "google-cloud-aiplatform[adk,agent_engines]",
    ],
)
```

### Cloud Run 배포 설정

#### Cloud Run 배포 - ADK CLI에서

Cloud Run 배포를 위해 `adk deploy cloud_run` 명령어를 사용하여 agent를 배포할 때 `--trace_to_cloud` 플래그를 추가하여 클라우드 추적을 활성화할 수 있습니다.

```bash
adk deploy cloud_run \
    --project=$GOOGLE_CLOUD_PROJECT \
    --region=$GOOGLE_CLOUD_LOCATION \
    --trace_to_cloud \
    $AGENT_PATH
```

클라우드 추적을 활성화하고 Cloud Run에서 커스터마이즈된 agent 서비스 배포를 사용하려면 아래의 [커스터마이즈된 배포 설정](#커스터마이즈된-배포-설정) 섹션을 참조할 수 있습니다.

### 커스터마이즈된 배포 설정

#### 내장 `get_fast_api_app` 모듈에서

자체 agent 서비스를 커스터마이즈하려면, 내장 `get_fast_api_app` 모듈을 사용하여 FastAPI 앱을 초기화하고 `trace_to_cloud=True`로 설정하여 클라우드 추적을 활성화할 수 있습니다.

```python
# deploy_fast_api_app.py

import os
from google.adk.cli.fast_api import get_fast_api_app
from fastapi import FastAPI

# 클라우드 추적을 위한 GOOGLE_CLOUD_PROJECT 환경 변수 설정
os.environ.setdefault("GOOGLE_CLOUD_PROJECT", "alvin-exploratory-2")

# 현재 작업 디렉토리에서 `weather_agent` 디렉토리 발견
AGENT_DIR = os.path.dirname(os.path.abspath(__file__))

# 클라우드 추적이 활성화된 FastAPI 앱 생성
app: FastAPI = get_fast_api_app(
    agents_dir=AGENT_DIR,
    web=True,
    trace_to_cloud=True,
)

app.title = "weather-agent"
app.description = "Agent weather-agent와 상호작용하기 위한 API"


# 메인 실행
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8080)
```


#### 커스터마이즈된 Agent Runner에서

ADK agent 런타임을 완전히 커스터마이즈하려면, Opentelemetry의 `CloudTraceSpanExporter` 모듈을 사용하여 클라우드 추적을 활성화할 수 있습니다.

```python
# agent_runner.py

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from weather_agent.agent import root_agent as weather_agent
from google.genai.types import Content, Part
from opentelemetry import trace
from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter
from opentelemetry.sdk.trace import export
from opentelemetry.sdk.trace import TracerProvider

APP_NAME = "weather_agent"
USER_ID = "u_123"
SESSION_ID = "s_123"

provider = TracerProvider()
processor = export.BatchSpanProcessor(
    CloudTraceSpanExporter(project_id="{your-project-id}")
)
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

session_service = InMemorySessionService()
runner = Runner(agent=weather_agent, app_name=APP_NAME, session_service=session_service)


async def main():
    session = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
    )
    if session is None:
        session = await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
        )

    user_content = Content(
        role="user", parts=[Part(text="파리의 날씨는 어떤가요?")]
    )

    final_response_content = "응답 없음"
    async for event in runner.run_async(
        user_id=USER_ID, session_id=SESSION_ID, new_message=user_content
    ):
        if event.is_final_response() and event.content and event.content.parts:
            final_response_content = event.content.parts[0].text

    print(final_response_content)


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
```

## Cloud Trace 검사

설정이 완료되면, agent와 상호작용할 때마다 자동으로 추적 데이터가 Cloud Trace로 전송됩니다. [console.cloud.google.com](https://console.cloud.google.com)에 가서 구성된 Google Cloud Project의 Trace Explorer를 방문하여 추적을 검사할 수 있습니다.

![cloud-trace](../assets/cloud-trace1.png)

그러면 `invocation`, `agent_run`, `call_llm`, `execute_tool`과 같은 여러 span 이름으로 구성된 ADK agent에 의해 생성된 모든 사용 가능한 추적을 볼 수 있습니다.

![cloud-trace](../assets/cloud-trace2.png)

추적 중 하나를 클릭하면, `adk web` 명령어로 웹 개발 UI에서 보는 것과 유사한 상세 프로세스의 워터폴 뷰를 볼 수 있습니다.

![cloud-trace](../assets/cloud-trace3.png)

## 리소스

- [Google Cloud Trace 문서](https://cloud.google.com/trace)
