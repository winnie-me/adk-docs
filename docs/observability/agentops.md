# AgentOps를 사용한 Agent 관찰성

## 요약

**단 두 줄의 코드**로 [AgentOps](https://www.agentops.ai)는 agent에 대한 세션 재생, 메트릭, 모니터링을 제공합니다.

**주요 특징:**
- **간편한 설정:** 최소한의 코드 변경으로 포괄적인 ADK 추적 가능
- **통합 추적 및 재생 분석:** ADK와 AI 스택의 다른 구성요소에서 추적 통합
- **풍부한 시각화:** agent 실행 흐름, LLM 호출, 도구 성능을 시각화하는 직관적인 대시보드
- **상세한 디버깅:** 특정 span으로 드릴다운, 프롬프트, 완성, 토큰 수, 오류 확인
- **LLM 비용 및 지연 시간 추적:** 지연 시간, 비용(토큰 사용량), 병목 지점 식별

**ADK와의 통합 방식:**
- ADK의 네이티브 OpenTelemetry 추적 시스템을 중화하고 AgentOps가 제어
- 계층적 span 구조 생성 (Agent → LLM → Tool)
- ADK의 내부 데이터 추출 로직 재사용하여 풍부한 속성 수집

**설정 과정:**
1. `pip install -U agentops` 설치
2. API 키 생성 및 환경 변수 설정
3. `agentops.init()` 호출로 자동 계측 시작

**활용 사례:**
- 복잡한 ADK agent 플로우의 내부 작동 방식 이해
- 상세한 추적 데이터로 빠른 문제 진단
- 지연 시간 및 토큰 사용량 분석을 통한 성능 최적화

---

**With just two lines of code**, [AgentOps](https://www.agentops.ai) provides session replays, metrics, and monitoring for agents.

## ADK에서 AgentOps를 사용하는 이유

관찰성은 대화형 AI agent를 개발하고 배포하는 핵심 측면입니다. 개발자가 자신의 agent가 어떻게 성능을 발휘하는지, 사용자와 어떻게 상호작용하는지, 외부 도구와 API를 어떻게 사용하는지 이해할 수 있게 해줍니다.

AgentOps를 통합함으로써, 개발자는 ADK agent의 동작, LLM 상호작용, 도구 사용에 대한 깊은 통찰을 얻을 수 있습니다.

Google ADK는 자체 OpenTelemetry 기반 추적 시스템을 포함하고 있으며, 주로 개발자가 agent 내에서 실행의 기본 흐름을 추적할 수 있는 방법을 제공하는 것을 목표로 합니다. AgentOps는 다음과 같은 전용이고 더 포괄적인 관찰성 플랫폼을 제공하여 이를 향상시킵니다:

*   **통합 추적 및 재생 분석:** ADK와 AI 스택의 다른 구성요소에서 추적을 통합합니다.
*   **풍부한 시각화:** agent 실행 흐름, LLM 호출, 도구 성능을 시각화하는 직관적인 대시보드.
*   **상세한 디버깅:** 특정 span으로 드릴다운하고, 프롬프트, 완성, 토큰 수, 오류를 확인합니다.
*   **LLM 비용 및 지연 시간 추적:** 지연 시간, 비용(토큰 사용량을 통해), 병목 지점을 추적하고 식별합니다.
*   **간소화된 설정:** 몇 줄의 코드로 시작할 수 있습니다.

![AgentOps Agent Observability Dashboard](https://raw.githubusercontent.com/AgentOps-AI/agentops/refs/heads/main/docs/images/external/app_screenshots/overview.png)

![AgentOps Dashboard showing an ADK trace with nested agent, LLM, and tool spans.](../assets/agentops-adk-trace-example.jpg)

*AgentOps 대시보드에서 다단계 ADK 애플리케이션 실행의 추적을 표시합니다. 메인 agent 워크플로우, 개별 하위 agent, LLM 호출, 도구 실행을 포함한 span의 계층적 구조를 볼 수 있습니다. 명확한 계층 구조를 주목하세요: 메인 워크플로우 agent span은 다양한 하위 agent 작업, LLM 호출, 도구 실행을 위한 자식 span을 포함합니다.*

## AgentOps와 ADK 시작하기

ADK 애플리케이션에 AgentOps를 통합하는 것은 간단합니다:

1.  **AgentOps 설치:**
    ```bash
    pip install -U agentops
    ```

2. **API 키 생성**
    여기서 사용자 API 키를 생성하세요: [API 키 생성](https://app.agentops.ai/settings/projects)하고 환경을 구성하세요:

    환경 변수에 API 키를 추가하세요:
    ```
    AGENTOPS_API_KEY=<YOUR_AGENTOPS_API_KEY>
    ```

3.  **AgentOps 초기화:**
    ADK 애플리케이션 스크립트 시작 부분(예: ADK `Runner`를 실행하는 메인 Python 파일)에 다음 줄을 추가하세요:

    ```python
    import agentops
    agentops.init()
    ```

    이는 AgentOps 세션을 시작하고 ADK agent를 자동으로 추적합니다.

    상세한 예시:

    ```python
    import agentops
    import os
    from dotenv import load_dotenv

    # 환경 변수 로드 (API 키에 .env 파일을 사용하는 경우 선택사항)
    load_dotenv()

    agentops.init(
        api_key=os.getenv("AGENTOPS_API_KEY"), # AgentOps API 키
        trace_name="my-adk-app-trace"  # 선택사항: 추적에 대한 이름
        # auto_start_session=True가 기본값입니다.
        # 세션 시작/종료를 수동으로 제어하려면 False로 설정하세요.
    )
    ```

    > 🚨 🔑 가입 후 [AgentOps 대시보드](https://app.agentops.ai/)에서 AgentOps API 키를 찾을 수 있습니다. 환경 변수(`AGENTOPS_API_KEY`)로 설정하는 것이 권장됩니다.

초기화되면, AgentOps는 ADK agent 계측을 자동으로 시작합니다.

**ADK agent의 모든 원격 측정 데이터를 캡처하는 데 필요한 것은 이것뿐입니다**

## AgentOps가 ADK를 계측하는 방법

AgentOps는 ADK의 네이티브 원격 측정과 충돌하지 않으면서 원활한 관찰성을 제공하기 위해 정교한 전략을 사용합니다:

1.  **ADK의 네이티브 원격 측정 중화:**
    AgentOps는 ADK를 감지하고 ADK의 내부 OpenTelemetry 추적기(일반적으로 `trace.get_tracer('gcp.vertex.agent')`)를 지능적으로 패치합니다. 이를 `NoOpTracer`로 교체하여 ADK 자체의 원격 측정 span 생성 시도가 효과적으로 침묵되도록 합니다. 이는 중복 추적을 방지하고 AgentOps가 관찰성 데이터의 권위 있는 소스가 되도록 합니다.

2.  **AgentOps 제어 Span 생성:**
    AgentOps는 주요 ADK 메서드를 래핑하여 논리적 계층의 span을 생성함으로써 제어권을 가집니다:

    *   **Agent 실행 Span (예: `adk.agent.MySequentialAgent`):**
        ADK agent(`BaseAgent`, `SequentialAgent`, `LlmAgent` 등)가 `run_async` 메서드를 시작할 때, AgentOps는 해당 agent 실행을 위한 부모 span을 시작합니다.

    *   **LLM 상호작용 Span (예: `adk.llm.gemini-pro`):**
        agent가 LLM에 호출을 할 때(ADK의 `BaseLlmFlow._call_llm_async`를 통해), AgentOps는 일반적으로 LLM 모델 이름을 따서 명명된 전용 자식 span을 생성합니다. 이 span은 요청 세부사항(프롬프트, 모델 매개변수)을 캡처하고, 완료 시(ADK의 `_finalize_model_response_event`를 통해) 완성, 토큰 사용량, 완료 이유와 같은 응답 세부사항을 기록합니다.

    *   **도구 사용 Span (예: `adk.tool.MyCustomTool`):**
        agent가 도구를 사용할 때(ADK의 `functions.__call_tool_async`를 통해), AgentOps는 도구 이름을 따서 명명된 단일하고 포괄적인 자식 span을 생성합니다. 이 span은 도구의 입력 매개변수와 반환하는 결과를 포함합니다.

3.  **풍부한 속성 수집:**
    AgentOps는 ADK의 내부 데이터 추출 로직을 재사용합니다. ADK의 특정 원격 측정 함수(예: `google.adk.telemetry.trace_tool_call`, `trace_call_llm`)를 패치합니다. 이러한 함수에 대한 AgentOps 래퍼는 ADK가 수집하는 상세한 정보를 가져와서 *현재 활성 AgentOps span*에 속성으로 첨부합니다.

## AgentOps에서 ADK Agent 시각화

ADK 애플리케이션을 AgentOps로 계측하면, AgentOps 대시보드에서 agent 실행의 명확하고 계층적인 뷰를 얻을 수 있습니다.

1.  **초기화:**
    `agentops.init()`이 호출될 때(예: `agentops.init(trace_name="my_adk_application")`), init 매개변수 `auto_start_session=True`(기본값 true)인 경우 초기 부모 span이 생성됩니다. 이 span은 종종 `my_adk_application.session`과 유사하게 명명되며, 해당 추적 내의 모든 작업에 대한 루트가 됩니다.

2.  **ADK Runner 실행:**
    ADK `Runner`가 최상위 agent(예: 워크플로우를 조율하는 `SequentialAgent`)를 실행할 때, AgentOps는 세션 추적 아래에 해당하는 agent span을 생성합니다. 이 span은 최상위 ADK agent의 이름을 반영합니다(예: `adk.agent.YourMainWorkflowAgent`).

3.  **하위 Agent 및 LLM/도구 호출:**
    이 메인 agent가 하위 agent, LLM, 도구 호출을 포함한 로직을 실행할 때:
    *   각 **하위 agent 실행**은 부모 agent 아래에 중첩된 자식 span으로 나타납니다.
    *   **대형 언어 모델**에 대한 호출은 프롬프트 세부사항, 응답, 토큰 사용량을 캡처하는 추가 중첩 자식 span(예: `adk.llm.<model_name>`)을 생성합니다.
    *   **도구 호출**은 매개변수와 결과를 보여주는 별개의 자식 span(예: `adk.tool.<your_tool_name>`)도 생성합니다.

이는 span의 워터폴을 생성하여 ADK 애플리케이션의 각 단계의 순서, 지속 시간, 세부사항을 볼 수 있게 합니다. LLM 프롬프트, 완성, 토큰 수, 도구 입력/출력, agent 이름과 같은 모든 관련 속성이 캡처되고 표시됩니다.

실용적인 데모를 위해, Google ADK와 AgentOps를 사용한 인간 승인 워크플로우를 보여주는 샘플 Jupyter Notebook을 탐색할 수 있습니다:
[GitHub의 Google ADK 인간 승인 예시](https://github.com/AgentOps-AI/agentops/blob/main/examples/google_adk_example/adk_human_approval_example.ipynb).

이 예시는 도구 사용이 있는 다단계 agent 프로세스가 AgentOps에서 어떻게 시각화되는지를 보여줍니다.

## 이점

*   **간편한 설정:** 포괄적인 ADK 추적을 위한 최소한의 코드 변경.
*   **깊은 가시성:** 복잡한 ADK agent 플로우의 내부 작동 방식 이해.
*   **빠른 디버깅:** 상세한 추적 데이터로 문제를 빠르게 정확히 파악.
*   **성능 최적화:** 지연 시간과 토큰 사용량 분석.

AgentOps를 통합함으로써, ADK 개발자는 견고한 AI agent를 구축, 디버깅, 유지하는 능력을 크게 향상시킬 수 있습니다.

## 추가 정보

시작하려면 [AgentOps 계정을 생성](http://app.agentops.ai)하세요. 기능 요청이나 버그 보고는 [AgentOps 저장소](https://github.com/AgentOps-AI/agentops)에서 AgentOps 팀에 연락하세요.

### 추가 링크
🐦 [Twitter](http://x.com/agentopsai)   •   📢 [Discord](http://x.com/agentopsai)   •   🖇️ [AgentOps 대시보드](http://app.agentops.ai)   •   📙 [문서](http://docs.agentops.ai)
