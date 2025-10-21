# Phoenix를 사용한 Agent 관찰성

## 요약

[Phoenix](https://arize.com/docs/phoenix)는 대규모 LLM 애플리케이션과 AI Agent를 모니터링, 디버깅, 개선하기 위한 오픈소스, 셀프 호스팅 관찰성 플랫폼입니다. Google ADK 애플리케이션에 대한 포괄적인 추적 및 평가 기능을 제공합니다.

**주요 특징:**
- **오픈소스 & 셀프 호스팅:** 자체 인프라에서 데이터 보관 및 완전한 제어
- **자동 추적:** OpenInference 계측을 통한 모든 agent 실행, 도구 호출, 모델 요청/응답 자동 캡처
- **성능 평가:** 커스텀 또는 사전 구축된 평가자를 사용한 agent 동작 평가 및 실험 실행
- **문제 디버깅:** 상세한 추적 분석으로 병목 지점, 실패한 도구 호출, 예상치 못한 agent 동작 식별

**설정 과정:**
1. 필요한 패키지 설치: `openinference-instrumentation-google-adk`, `google-adk`, `arize-phoenix-otel`
2. Phoenix Cloud 계정 생성 및 API 키 발급
3. Phoenix 연결: `phoenix.otel.register()` 사용
4. agent 실행 시 자동 추적 시작

**배포 옵션:**
- **Phoenix Cloud:** 클라우드 기반 서비스 (무료 계정 제공)
- **노트북:** Jupyter 노트북에서 직접 실행
- **터미널:** 명령줄에서 실행
- **컨테이너:** 셀프 호스팅 배포

**활용 사례:**
- 복잡한 agent 워크플로우의 성능 분석
- 실험을 통한 agent 구성 최적화
- 프로덕션 환경에서의 안정성 보장
- 데이터 프라이버시가 중요한 환경에서의 사용

---

[Phoenix](https://arize.com/docs/phoenix) is an open-source, self-hosted observability platform for monitoring, debugging, and improving LLM applications and AI Agents at scale. It provides comprehensive tracing and evaluation capabilities for your Google ADK applications. To get started, sign up for a [free account](https://phoenix.arize.com/). 


## 개요

Phoenix는 [OpenInference 계측](https://github.com/Arize-ai/openinference/tree/main/python/instrumentation/openinference-instrumentation-google-adk)을 사용하여 Google ADK에서 자동으로 추적을 수집할 수 있으며, 다음을 가능하게 합니다:

- **Agent 상호작용 추적** - 전체 컨텍스트와 메타데이터와 함께 모든 agent 실행, 도구 호출, 모델 요청, 응답을 자동으로 캡처
- **성능 평가** - 커스텀 또는 사전 구축된 평가자를 사용하여 agent 동작을 평가하고 agent 구성을 테스트하기 위한 실험 실행
- **문제 디버깅** - 상세한 추적을 분석하여 병목 지점, 실패한 도구 호출, 예상치 못한 agent 동작을 신속하게 식별
- **셀프 호스팅 제어** - 자체 인프라에서 데이터 보관

## 설치

### 1. 필요한 패키지 설치 { #install-required-packages }

```bash
pip install openinference-instrumentation-google-adk google-adk arize-phoenix-otel
```

## 설정

### 1. Phoenix 시작 { #launch-phoenix }

이 지침은 Phoenix Cloud 사용 방법을 보여줍니다. 또한 [노트북에서 Phoenix를 시작](https://arize.com/docs/phoenix/integrations/llm-providers/google-gen-ai/google-adk-tracing)하거나, 터미널에서 실행하거나, 컨테이너를 사용하여 셀프 호스팅할 수도 있습니다.

1. [무료 Phoenix 계정](https://phoenix.arize.com/)에 가입하세요.
2. 새 Phoenix Space의 설정 페이지에서 API 키를 생성하세요
3. 다음과 같은 엔드포인트를 복사하세요: https://app.phoenix.arize.com/s/[your-space-name]

**Phoenix 엔드포인트와 API 키를 설정하세요:**

```python
import os

os.environ["PHOENIX_API_KEY"] = "ADD YOUR PHOENIX API KEY"
os.environ["PHOENIX_COLLECTOR_ENDPOINT"] = "ADD YOUR PHOENIX COLLECTOR ENDPOINT"

# 2025년 6월 24일 이전에 Phoenix Cloud 인스턴스를 생성한 경우, API 키를 헤더로 설정하세요:
# os.environ["PHOENIX_CLIENT_HEADERS"] = f"api_key={os.getenv('PHOENIX_API_KEY')}"
```

### 2. 애플리케이션을 Phoenix에 연결 { #connect-your-application-to-phoenix }

```python
from phoenix.otel import register

# Phoenix 추적기 구성
tracer_provider = register(
    project_name="my-llm-app",  # 기본값은 'default'
    auto_instrument=True        # 설치된 OI 종속성을 기반으로 앱 자동 계측
)
```

## 관찰

이제 추적이 설정되었으므로, 모든 Google ADK SDK 요청이 관찰성과 평가를 위해 Phoenix로 스트리밍됩니다.

```python
import nest_asyncio
nest_asyncio.apply()

from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai import types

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
agent = Agent(
    name="weather_agent",
    model="gemini-2.0-flash-exp",
    description="날씨 도구를 사용하여 질문에 답변하는 Agent.",
    instruction="답변을 찾기 위해 사용 가능한 도구를 사용해야 합니다.",
    tools=[get_weather]
)

app_name = "weather_app"
user_id = "test_user"
session_id = "test_session"
runner = InMemoryRunner(agent=agent, app_name=app_name)
session_service = runner.session_service

await session_service.create_session(
    app_name=app_name,
    user_id=user_id,
    session_id=session_id
)

# agent 실행 (모든 상호작용이 추적됨)
async for event in runner.run_async(
    user_id=user_id,
    session_id=session_id,
    new_message=types.Content(role="user", parts=[
        types.Part(text="뉴욕의 날씨는 어떤가요?")]
    )
):
    if event.is_final_response():
        print(event.content.parts[0].text.strip())
```

## 지원 및 리소스
- [Phoenix 문서](https://arize.com/docs/phoenix/integrations/llm-providers/google-gen-ai/google-adk-tracing)
- [Community Slack](https://arize-ai.slack.com/join/shared_invite/zt-11t1vbu4x-xkBIHmOREQnYnYDH1GDfCg#/shared-invite/email)
- [OpenInference 패키지](https://github.com/Arize-ai/openinference/tree/main/python/instrumentation/openinference-instrumentation-google-adk)
