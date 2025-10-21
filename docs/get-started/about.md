# Agent Development Kit (ADK)

## 📋 요약

이 문서는 Agent Development Kit (ADK)에 대한 개요와 핵심 개념을 설명합니다. ADK는 개발자가 AI 기반 agent를 구축, 관리, 평가 및 배포할 수 있도록 설계된 강력하고 유연한 환경을 제공합니다.

### 주요 내용:

**1. 핵심 개념**:
- **Agent**: 특정 작업을 위한 기본 작업 단위 (LlmAgent, workflow agents)
- **Tool**: 외부 API, 검색, 코드 실행 등과 상호작용할 수 있는 능력
- **Callbacks**: agent 프로세스의 특정 지점에서 실행되는 커스텀 코드
- **Session Management**: 대화 컨텍스트와 상태 관리
- **Memory**: 여러 세션에 걸친 장기 기억 관리
- **Artifact Management**: 파일 및 바이너리 데이터 관리

**2. 주요 기능**:
- **Multi-Agent System**: 계층적 다중 agent 시스템 설계
- **Rich Tool Ecosystem**: 다양한 도구와 기능 통합
- **Flexible Orchestration**: 복잡한 agent 워크플로우 정의
- **Native Streaming Support**: 실시간 양방향 스트리밍 지원
- **Built-in Evaluation**: agent 성능 평가 도구
- **Broad LLM Support**: 다양한 LLM 모델 지원

**3. 개발자 도구**:
- CLI 및 Developer UI
- 로컬 개발 및 디버깅 도구
- 실행 단계 검사 및 시각화
- 평가 및 배포 지원

이 가이드를 통해 ADK의 전체적인 아키텍처와 핵심 기능을 이해하고 효과적으로 활용할 수 있습니다.

---

<p style="text-align:center;"> <b> Build, Evaluate and Deploy agents, seamlessly! </b> </p>

ADK는 개발자가 AI 기반 agent를 구축, 관리, 평가 및 배포할 수 있도록 설계되었습니다. 복잡한 작업과 워크플로우를 처리할 수 있는 대화형 및 비대화형 agent를 모두 생성할 수 있는 강력하고 유연한 환경을 제공합니다.

![intro_components.png](../assets/adk-components.png)

## 핵심 개념

ADK는 강력하고 유연하게 만드는 몇 가지 핵심 원시 요소와 개념을 중심으로 구축되었습니다. 필수 요소들은 다음과 같습니다:

* **Agent:** 특정 작업을 위해 설계된 기본 작업 단위입니다. Agent는 복잡한 추론을 위해 언어 모델(`LlmAgent`)을 사용하거나, 실행의 결정론적 컨트롤러 역할을 할 수 있으며, 이를 "[workflow agents](../agents/workflow-agents/index.md)"(`SequentialAgent`, `ParallelAgent`, `LoopAgent`)라고 합니다.
* **Tool:** Agent에게 대화를 넘어서는 능력을 제공하여 외부 API와 상호작용하고, 정보를 검색하고, 코드를 실행하거나 다른 서비스를 호출할 수 있게 합니다.
* **Callbacks:** Agent 프로세스의 특정 지점에서 실행되도록 제공하는 커스텀 코드 스니펫으로, 검사, 로깅 또는 동작 수정을 허용합니다.
* **Session Management (`Session` & `State`):** 단일 대화의 컨텍스트(`Session`)를 처리하며, 이는 해당 대화의 기록(`Events`)과 Agent의 작업 메모리(`State`)를 포함합니다.
* **Memory:** Agent가 *여러* 세션에 걸쳐 사용자에 대한 정보를 기억할 수 있게 하여 장기 컨텍스트를 제공합니다 (단기 세션 `State`와 구별됨).
* **Artifact Management (`Artifact`):** Agent가 세션이나 사용자와 연결된 파일이나 바이너리 데이터(이미지, PDF 등)를 저장, 로드 및 관리할 수 있게 합니다.
* **Code Execution:** Agent(보통 Tool을 통해)가 복잡한 계산이나 작업을 수행하기 위해 코드를 생성하고 실행할 수 있는 능력입니다.
* **Planning:** Agent가 복잡한 목표를 더 작은 단계로 분해하고 ReAct planner처럼 이를 달성하는 방법을 계획할 수 있는 고급 기능입니다.
* **Models:** `LlmAgent`를 구동하는 기본 LLM으로, 추론 및 언어 이해 능력을 가능하게 합니다.
* **Event:** 세션 중에 발생하는 것들(사용자 메시지, agent 응답, 도구 사용)을 나타내는 통신의 기본 단위로, 대화 기록을 형성합니다.
* **Runner:** 실행 흐름을 관리하고, Event를 기반으로 agent 상호작용을 조율하며, 백엔드 서비스와 조정하는 엔진입니다.

***참고:** Multimodal Streaming, Evaluation, Deployment, Debugging, Trace와 같은 기능들도 더 넓은 ADK 생태계의 일부로, 실시간 상호작용과 개발 생명주기를 지원합니다.*

## 주요 기능

ADK는 agentic 애플리케이션을 구축하는 개발자들에게 여러 주요 이점을 제공합니다:

1. **Multi-Agent System Design:** 계층적으로 배치된 여러 전문 agent로 구성된 애플리케이션을 쉽게 구축할 수 있습니다. Agent는 복잡한 작업을 조율하고, LLM 기반 전송이나 명시적 `AgentTool` 호출을 사용하여 하위 작업을 위임할 수 있어 모듈화되고 확장 가능한 솔루션을 가능하게 합니다.
2. **Rich Tool Ecosystem:** Agent에 다양한 기능을 제공합니다. ADK는 커스텀 함수(`FunctionTool`) 통합, 다른 agent를 도구로 사용(`AgentTool`), 코드 실행과 같은 내장 기능 활용, 외부 데이터 소스 및 API(예: Search, Databases)와의 상호작용을 지원합니다. 장기 실행 도구에 대한 지원은 비동기 작업을 효과적으로 처리할 수 있게 합니다.
3. **Flexible Orchestration:** 내장된 workflow agent(`SequentialAgent`, `ParallelAgent`, `LoopAgent`)와 함께 LLM 기반 동적 라우팅을 사용하여 복잡한 agent 워크플로우를 정의할 수 있습니다. 이를 통해 예측 가능한 파이프라인과 적응형 agent 동작을 모두 가능하게 합니다.
4. **Integrated Developer Tooling:** 로컬에서 쉽게 개발하고 반복할 수 있습니다. ADK는 agent 실행, 실행 단계 검사(이벤트, 상태 변경), 상호작용 디버깅, agent 정의 시각화를 위한 CLI 및 Developer UI와 같은 도구를 포함합니다.
5. **Native Streaming Support:** 양방향 스트리밍(텍스트 및 오디오)에 대한 네이티브 지원으로 실시간, 인터랙티브 경험을 구축할 수 있습니다. 이는 [Gemini Developer API용 Multimodal Live API](https://ai.google.dev/gemini-api/docs/live) (또는 [Vertex AI](https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/multimodal-live)용)와 같은 기본 기능과 원활하게 통합되며, 종종 간단한 구성 변경으로 활성화됩니다.
6. **Built-in Agent Evaluation:** Agent 성능을 체계적으로 평가합니다. 프레임워크는 다중 턴 평가 데이터셋을 생성하고 로컬에서(CLI 또는 dev UI를 통해) 평가를 실행하여 품질을 측정하고 개선을 안내하는 도구를 포함합니다.
7. **Broad LLM Support:** Google의 Gemini 모델에 최적화되어 있지만, 프레임워크는 유연성을 위해 설계되어 `BaseLlm` 인터페이스를 통해 다양한 LLM(오픈소스 또는 파인튜닝된 모델 포함)과의 통합을 허용합니다.
8. **Artifact Management:** Agent가 파일과 바이너리 데이터를 처리할 수 있게 합니다. 프레임워크는 Agent가 실행 중에 이미지, 문서 또는 생성된 보고서와 같은 버전 관리된 아티팩트를 저장, 로드 및 관리할 수 있는 메커니즘(`ArtifactService`, 컨텍스트 메서드)을 제공합니다.
9. **Extensibility and Interoperability:** ADK는 개방형 생태계를 촉진합니다. 핵심 도구를 제공하면서도 개발자가 LangChain과 CrewAI를 포함한 다른 인기 있는 agent 프레임워크의 도구를 쉽게 통합하고 재사용할 수 있게 합니다.
10. **State and Memory Management:** `SessionService`에 의해 관리되는 단기 대화 메모리(`Session` 내의 `State`)를 자동으로 처리합니다. 더 장기적인 `Memory` 서비스를 위한 통합 지점을 제공하여 Agent가 여러 세션에 걸쳐 사용자 정보를 기억할 수 있게 합니다.

![intro_components.png](../assets/adk-lifecycle.png)

## 시작하기

* 첫 번째 agent를 구축할 준비가 되셨나요? [퀵스타트를 시도해보세요](./quickstart.md)
