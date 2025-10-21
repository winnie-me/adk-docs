# Arize AX를 사용한 Agent 관찰성

## 요약

[Arize AX](https://arize.com/docs/ax)는 대규모 LLM 애플리케이션과 AI Agent를 모니터링, 디버깅, 개선하기 위한 프로덕션급 관찰성 플랫폼입니다. Google ADK 애플리케이션에 대한 포괄적인 추적, 평가, 모니터링 기능을 제공합니다.

**주요 특징:**
- **자동 추적:** OpenInference 계측을 통한 모든 agent 실행, 도구 호출, 모델 요청/응답 자동 캡처
- **성능 평가:** 커스텀 또는 사전 구축된 평가자를 사용한 agent 동작 평가 및 실험 실행
- **프로덕션 모니터링:** 실시간 대시보드와 알림을 통한 성능 추적
- **문제 디버깅:** 상세한 추적 분석으로 병목 지점, 실패한 도구 호출, 예상치 못한 agent 동작 식별

**설정 과정:**
1. 필요한 패키지 설치: `openinference-instrumentation-google-adk`, `google-adk`, `arize-otel`
2. 환경 변수 설정: `GOOGLE_API_KEY` 설정
3. Arize AX 연결: `arize.otel.register()` 및 `GoogleADKInstrumentor` 사용
4. agent 실행 시 자동 추적 시작

**활용 사례:**
- 복잡한 agent 워크플로우의 성능 분석
- 실시간 모니터링 및 알림 설정
- agent 구성 실험 및 최적화
- 프로덕션 환경에서의 안정성 보장

**대안:** 오픈소스, 셀프 호스팅 옵션으로 [Phoenix](https://arize.com/docs/phoenix) 제공

---

[Arize AX](https://arize.com/docs/ax) is a production-grade observability platform for monitoring, debugging, and improving LLM applications and AI Agents at scale. It provides comprehensive tracing, evaluation, and monitoring capabilities for your Google ADK applications. To get started, sign up for a [free account](https://app.arize.com/auth/join).

오픈소스, 셀프 호스팅 대안으로는 [Phoenix](https://arize.com/docs/phoenix)를 확인해보세요.

## 개요

Arize AX는 [OpenInference 계측](https://github.com/Arize-ai/openinference/tree/main/python/instrumentation/openinference-instrumentation-google-adk)을 사용하여 Google ADK에서 자동으로 추적을 수집할 수 있으며, 다음을 가능하게 합니다:

- **Agent 상호작용 추적** - 컨텍스트와 메타데이터와 함께 모든 agent 실행, 도구 호출, 모델 요청, 응답을 자동으로 캡처
- **성능 평가** - 커스텀 또는 사전 구축된 평가자를 사용하여 agent 동작을 평가하고 agent 구성을 테스트하기 위한 실험 실행
- **프로덕션에서 모니터링** - 성능을 추적하기 위한 실시간 대시보드와 알림 설정
- **문제 디버깅** - 상세한 추적을 분석하여 병목 지점, 실패한 도구 호출, 예상치 못한 agent 동작을 신속하게 식별

![Agent Traces](https://storage.googleapis.com/arize-phoenix-assets/assets/images/google-adk-traces.png)

## 설치

필요한 패키지를 설치하세요:

```bash
pip install openinference-instrumentation-google-adk google-adk arize-otel
```

## 설정

### 1. 환경 변수 구성 { #configure-environment-variables }

Google API 키를 설정하세요:

```bash
export GOOGLE_API_KEY=[your_key_here]
```

### 2. 애플리케이션을 Arize AX에 연결 { #connect-your-application-to-arize-ax }

```python
from arize.otel import register

# Arize AX에 등록
tracer_provider = register(
    space_id="your-space-id",      # 앱 공간 설정 페이지에서 찾을 수 있음
    api_key="your-api-key",        # 앱 공간 설정 페이지에서 찾을 수 있음
    project_name="your-project-name"  # 원하는 이름으로 설정
)

# OpenInference에서 자동 계측기를 가져와서 구성
from openinference.instrumentation.google_adk import GoogleADKInstrumentor

# 자동 계측 완료
GoogleADKInstrumentor().instrument(tracer_provider=tracer_provider)
```

## 관찰

이제 추적이 설정되었으므로, 모든 Google ADK SDK 요청이 관찰성과 평가를 위해 Arize AX로 스트리밍됩니다.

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

## Arize AX에서 결과 보기
![Traces in Arize AX](https://storage.googleapis.com/arize-phoenix-assets/assets/images/google-adk-dashboard.png)
![Agent Visualization](https://storage.googleapis.com/arize-phoenix-assets/assets/images/google-adk-agent.png)
![Agent Experiments](https://storage.googleapis.com/arize-phoenix-assets/assets/images/google-adk-experiments.png)

## 지원 및 리소스
- [Arize AX 문서](https://arize.com/docs/ax/integrations/frameworks-and-platforms/google-adk)
- [Arize Community Slack](https://arize-ai.slack.com/join/shared_invite/zt-11t1vbu4x-xkBIHmOREQnYnYDH1GDfCg#/shared-invite/email)
- [OpenInference 패키지](https://github.com/Arize-ai/openinference/tree/main/python/instrumentation/openinference-instrumentation-google-adk)
