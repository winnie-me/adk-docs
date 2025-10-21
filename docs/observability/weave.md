# WandB의 Weave를 사용한 Agent 관찰성

## 요약

[WandB의 Weave](https://weave-docs.wandb.ai/)는 모델 호출을 로깅하고 시각화하기 위한 강력한 플랫폼을 제공합니다. Google ADK를 Weave와 통합함으로써, OpenTelemetry (OTEL) 추적을 사용하여 agent의 성능과 동작을 추적하고 분석할 수 있습니다.

**주요 특징:**
- **모델 호출 로깅 및 시각화:** AI agent의 모든 모델 호출, 도구 호출, 추론 과정을 포괄적으로 추적
- **OpenTelemetry 통합:** 표준 OTEL 프로토콜을 사용한 안정적이고 확장 가능한 추적
- **실시간 대시보드:** Weave 대시보드에서 실시간으로 추적 데이터 시각화
- **타임라인 뷰:** agent 실행 과정의 시간 순서별 호출 분석

**설정 과정:**
1. WandB 계정 생성 및 API 키 발급
2. 필요한 패키지 설치: `google-adk`, `opentelemetry-sdk`, `opentelemetry-exporter-otlp-proto-http`
3. 환경 변수 설정: `WANDB_API_KEY`, `GOOGLE_API_KEY`
4. OTLP Span Exporter 구성 및 전역 tracer provider 설정
5. agent 실행 시 자동 추적 시작

**활용 사례:**
- AI agent의 모델 호출 패턴 분석
- 도구 사용 효율성 평가
- 추론 과정의 병목 지점 식별
- 성능 최적화를 위한 상세한 추적 데이터 활용

**중요 사항:**
- ADK 컴포넌트 사용 전에 전역 tracer provider 설정 필수
- WandB 엔티티 및 프로젝트 이름 정확한 설정 필요
- 환경 변수 올바른 설정으로 인증 보장

---

[Weave by Weights & Biases (WandB)](https://weave-docs.wandb.ai/) provides a powerful platform for logging and visualizing model calls. By integrating Google ADK with Weave, you can track and analyze your agent's performance and behavior using OpenTelemetry (OTEL) traces.

## 사전 요구사항

1. [WandB](https://wandb.ai)에서 계정을 생성하세요.

2. [WandB Authorize](https://wandb.ai/authorize)에서 API 키를 발급받으세요.

3. 필요한 API 키로 환경을 구성하세요:

   ```bash
   export WANDB_API_KEY=<your-wandb-api-key>
   export GOOGLE_API_KEY=<your-google-api-key>
   ```

## 종속성 설치

필요한 패키지가 설치되어 있는지 확인하세요:

```bash
pip install google-adk opentelemetry-sdk opentelemetry-exporter-otlp-proto-http
```

## Weave로 추적 전송

이 예시는 OpenTelemetry를 구성하여 Google ADK 추적을 Weave로 전송하는 방법을 보여줍니다.

```python
# math_agent/agent.py

import base64
import os
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk import trace as trace_sdk
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry import trace

from google.adk.agents import LlmAgent
from google.adk.tools import FunctionTool

from dotenv import load_dotenv

load_dotenv()

# Weave 엔드포인트 및 인증 구성
WANDB_BASE_URL = "https://trace.wandb.ai"
PROJECT_ID = "your-entity/your-project"  # 예: "teamid/projectid"
OTEL_EXPORTER_OTLP_ENDPOINT = f"{WANDB_BASE_URL}/otel/v1/traces"

# 인증 설정
WANDB_API_KEY = os.getenv("WANDB_API_KEY")
AUTH = base64.b64encode(f"api:{WANDB_API_KEY}".encode()).decode()

OTEL_EXPORTER_OTLP_HEADERS = {
    "Authorization": f"Basic {AUTH}",
    "project_id": PROJECT_ID,
}

# 엔드포인트와 헤더로 OTLP span exporter 생성
exporter = OTLPSpanExporter(
    endpoint=OTEL_EXPORTER_OTLP_ENDPOINT,
    headers=OTEL_EXPORTER_OTLP_HEADERS,
)

# tracer provider 생성 및 exporter 추가
tracer_provider = trace_sdk.TracerProvider()
tracer_provider.add_span_processor(SimpleSpanProcessor(exporter))

# ADK 가져오기/사용 전에 전역 tracer provider 설정
trace.set_tracer_provider(tracer_provider)

# 데모를 위한 간단한 도구 정의
def calculator(a: float, b: float) -> str:
    """두 숫자를 더하고 결과를 반환합니다.

    Args:
        a: 첫 번째 숫자
        b: 두 번째 숫자

    Returns:
        a와 b의 합
    """
    return str(a + b)

calculator_tool = FunctionTool(func=calculator)

# LLM agent 생성
root_agent = LlmAgent(
    name="MathAgent",
    model="gemini-2.0-flash-exp",
    instruction=(
        "당신은 수학을 할 수 있는 도움이 되는 어시스턴트입니다. "
        "수학 문제를 요청받으면 계산기 도구를 사용하여 해결하세요."
    ),
    tools=[calculator_tool],
)
```

## Weave 대시보드에서 추적 보기

agent가 실행되면, 모든 추적이 [Weave 대시보드](https://wandb.ai/home)의 해당 프로젝트에 로깅됩니다.

![Traces in Weave](https://wandb.github.io/weave-public-assets/google-adk/traces-overview.png)

실행 중에 ADK agent가 수행한 호출의 타임라인을 볼 수 있습니다 -

![Timeline view](https://wandb.github.io/weave-public-assets/google-adk/adk-weave-timeline.gif)


## 참고사항

- **환경 변수**: WandB와 Google API 키 모두에 대해 환경 변수가 올바르게 설정되어 있는지 확인하세요.
- **프로젝트 구성**: `<your-entity>/<your-project>`를 실제 WandB 엔티티와 프로젝트 이름으로 교체하세요.
- **엔티티 이름**: [WandB 대시보드](https://wandb.ai/home)를 방문하고 왼쪽 사이드바의 **Teams** 필드를 확인하여 엔티티 이름을 찾을 수 있습니다.
- **Tracer Provider**: 적절한 추적을 보장하기 위해 ADK 컴포넌트를 사용하기 전에 전역 tracer provider를 설정하는 것이 중요합니다.

이러한 단계를 따르면 Google ADK를 Weave와 효과적으로 통합하여 AI agent의 모델 호출, 도구 호출, 추론 과정의 포괄적인 로깅과 시각화를 가능하게 할 수 있습니다.

## 리소스

- **[Weave로 OpenTelemetry 추적 전송](https://weave-docs.wandb.ai/guides/tracking/otel)** - 인증 및 고급 구성 옵션을 포함한 Weave와 OTEL 구성에 대한 포괄적인 가이드.

- **[추적 뷰 탐색](https://weave-docs.wandb.ai/guides/tracking/trace-tree)** - 추적 계층 구조와 span 세부사항 이해를 포함하여 Weave UI에서 추적을 효과적으로 분석하고 디버깅하는 방법을 학습하세요.

- **[Weave 통합](https://weave-docs.wandb.ai/guides/integrations/)** - 다른 프레임워크 통합을 탐색하고 Weave가 전체 AI 스택과 어떻게 작동할 수 있는지 확인하세요.