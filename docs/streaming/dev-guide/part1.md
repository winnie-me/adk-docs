---
**파일 요약**

이 파일은 ADK의 Bidi-streaming 아키텍처를 소개하는 가이드입니다.
주요 내용은 다음과 같습니다:

1.
**Bidi-streaming 소개**: 실시간 양방향 통신을 가능하게 하는 Bidi-streaming의 개념과 특징, 다른 스트리밍 방식과의 차이점, 실제 활용 사례를 설명합니다.
2.
**Live API 기술**: Gemini Live API와 Vertex AI Live API의 핵심 기능, 기술 사양, 두 플랫폼 간의 차이점을 다룹니다.
3.
**ADK Bidi-streaming**: Live API를 직접 사용하는 것과 ADK를 사용하는 것의 차이, 플랫폼 유연성, 개발-프로덕션 워크플로우를 설명합니다.
4.
**아키텍처 개요**: ADK Bidi-streaming의 전체 데이터 흐름과 주요 컴포넌트(`LiveRequestQueue`, `Runner`, `Agent`)의 역할을 설명합니다.
5.
**애플리케이션 라이프사이클**: 4단계 라이프사이클(애플리케이션 초기화, 세션 초기화, Bidi-streaming 실행, 세션 종료)과 각 단계에서의 구현 방법을 상세히 설명합니다.
6.
**FastAPI 예제**: 완전한 FastAPI WebSocket 애플리케이션 예제를 제공하여 실제 구현 방법을 보여줍니다.
이 가이드는 ADK를 사용하여 실시간 스트리밍 애플리케이션을 구축하는 데 필요한 기초 지식을 제공합니다.
---

# Part 1: ADK Bidi-streaming 소개

Google의 Agent Development Kit([ADK](https://google.github.io/adk-docs/))은 Gemini 모델을 사용하여 Bidi-streaming 애플리케이션을 구축하기 위한 프로덕션 준비 프레임워크를 제공합니다.
이 가이드는 multimodal 채널(text, audio, video)을 통해 사용자와 AI agent 간의 실시간 양방향 통신을 가능하게 하는 ADK의 스트리밍 아키텍처를 소개합니다.
**학습 내용**: 이 파트는 Bidi-streaming의 기초, 기본 Live API 기술(Gemini Live API 및 Vertex AI Live API), ADK의 아키텍처 컴포넌트(`LiveRequestQueue`, `Runner`, `Agent`), 그리고 완전한 FastAPI 구현 예제를 다룹니다.
ADK가 세션 관리, 도구 오케스트레이션, 플랫폼 추상화를 어떻게 처리하는지 이해하게 됩니다—인프라 개발에 수개월이 걸리는 작업을 선언적 구성으로 줄여줍니다.
## ADK Bidi-streaming Demo

이 가이드의 개념을 이해하는 데 도움이 되도록, ADK 양방향 스트리밍이 실제로 작동하는 데모 애플리케이션을 제공합니다.
이 FastAPI 기반 데모는 실용적이고 실제 환경의 아키텍처로 완전한 스트리밍 라이프사이클을 구현합니다.
**Demo Repository**: [adk-samples/python/agents/bidi-demo](https://github.com/google/adk-samples/tree/main/python/agents/bidi-demo)

![ADK Bidi-streaming Demo](assets/bidi-demo-screen.png)

데모 기능:

- **WebSocket Communication**: 동시 upstream/downstream 작업을 통한 실시간 양방향 스트리밍
- **Multimodal Requests**: 자동 전사 기능이 있는 text, audio, image/video 입력
- **Flexible Responses**: 모델 기능에 따른 text 또는 audio 출력
- **Interactive UI**: Live API 이벤트 모니터링을 위한 이벤트 콘솔이 있는 웹 인터페이스
- **Google Search Integration**: 도구 호출 기능이 있는 Agent

**가이드를 시작하기 전에 이 데모를 설치하고 실행하는 것을 강력히 권장합니다**.
실습을 통해 개념을 더 깊이 이해할 수 있으며, 데모 코드는 이 가이드의 모든 파트에서 실용적인 참고 자료로 사용됩니다.
설치 지침 및 사용 세부사항은 [demo README](https://github.com/google/adk-samples/tree/main/python/agents/bidi-demo)를 참조하세요.
## 1.1 Bidi-streaming이란 무엇인가?

Bidi-streaming(Bidirectional streaming)은 전통적인 AI 상호작용에서 근본적인 변화를 나타냅니다.
경직된 "ask-and-wait" 패턴 대신, 인간과 AI가 동시에 말하고, 듣고, 응답할 수 있는 **실시간 양방향 통신**을 가능하게 합니다.
이를 통해 즉각적인 응답과 진행 중인 상호작용을 중단할 수 있는 혁신적인 기능을 갖춘 자연스럽고 인간과 같은 대화를 만들 수 있습니다.
이메일을 보내는 것과 전화 통화를 하는 것의 차이를 생각해보세요.
전통적인 AI 상호작용은 이메일과 같습니다—완전한 메시지를 보내고, 완전한 응답을 기다린 다음, 또 다른 완전한 메시지를 보냅니다.
Bidi-streaming은 전화 통화와 같습니다—유연하고 자연스러우며, 중단하고, 명확히 하고, 실시간으로 응답할 수 있는 능력이 있습니다.
### 주요 특징

이러한 특징들이 Bidi-streaming을 전통적인 AI 상호작용과 구별하며, 매력적인 사용자 경험을 만드는 데 독특하게 강력하게 만듭니다:

- **양방향 통신**: 완전한 응답을 기다리지 않고 지속적인 데이터 교환.
사용자는 새로운 입력으로 AI 응답 중간에 중단할 수 있어 자연스러운 대화 흐름을 만듭니다.
AI는 사용자가 말을 마쳤는지 감지한 후 응답합니다(자동 voice activity detection 또는 명시적 activity 신호를 통해).
- **반응형 중단**: 자연스러운 사용자 경험을 위한 아마도 가장 중요한 기능—사용자는 인간 대화에서와 같이 새로운 입력으로 agent 응답 중간에 중단할 수 있습니다.
AI가 양자 물리학을 설명하고 있는데 갑자기 "잠깐, 전자가 뭐야?"라고 물으면, AI는 즉시 멈추고 질문에 답합니다.
- **Multimodal에 최적**: Bidi-streaming은 단일 연결을 통해 다른 입력 유형을 동시에 처리할 수 있기 때문에 multimodal 상호작용에서 뛰어납니다.
사용자는 문서를 보여주면서 말하거나, 음성 통화 중 후속 질문을 입력하거나, 컨텍스트를 잃지 않고 통신 모드 간에 원활하게 전환할 수 있습니다.
이 통합 접근 방식은 각 modality에 대한 별도 채널을 관리하는 복잡성을 제거합니다.
```mermaid
sequenceDiagram
    participant Client as User
    participant Agent

    Client->>Agent: "Hi!"
    Client->>Agent: "Explain the history of Japan"
    Agent->>Client: "Hello!"
    Agent->>Client: "Sure! Japan's history is a..." (partial content)
    Client->>Agent: "Ah, wait."

    Agent->>Client: "OK, how can I help?" [interrupted: true]
```

### 다른 스트리밍 유형과의 차이점

Bidi-streaming이 다른 접근 방식과 어떻게 다른지 이해하는 것은 그 고유한 가치를 인정하는 데 중요합니다.
스트리밍 환경에는 여러 가지 고유한 패턴이 있으며, 각각 다른 사용 사례를 제공합니다:

!!! note "Streaming Types Comparison"

    **Bidi-streaming**은 다른 스트리밍 접근 방식과 근본적으로 다릅니다:

    - **Server-Side Streaming**: 서버에서 클라이언트로의 단방향 데이터 흐름.
라이브 비디오 스트림을 보는 것과 같습니다—연속적인 데이터를 받지만 실시간으로 상호작용할 수 없습니다.
대시보드나 라이브 피드에는 유용하지만 대화에는 적합하지 않습니다.
- **Token-Level Streaming**: 중단 없이 순차적인 text token 전달.
AI가 단어별로 응답을 생성하지만, 새로운 입력을 보내기 전에 완료를 기다려야 합니다.
누군가 실시간으로 메시지를 입력하는 것을 보는 것과 같습니다—형성되는 것을 볼 수 있지만 중단할 수 없습니다.
- **Bidi-streaming**: 중단 지원이 있는 완전한 양방향 통신.
양쪽이 동시에 말하고, 듣고, 응답할 수 있는 진정한 대화형 AI입니다.
이것이 대화 중간에 중단하고, 명확히 하고, 주제를 변경할 수 있는 자연스러운 대화를 가능하게 합니다.
### 실제 활용 사례

Bidi-streaming은 agent가 인간과 같은 반응성과 지능으로 작동할 수 있게 함으로써 agentic AI 애플리케이션을 혁신합니다.
이러한 애플리케이션은 스트리밍이 정적인 AI 상호작용을 진정으로 지능적이고 능동적으로 느껴지는 동적이고 agent 주도 경험으로 변환하는 방법을 보여줍니다.
[Shopper's Concierge 데모](https://www.youtube.com/watch?v=LwHPYyw7u6U) 비디오에서 multimodal Bidi-streaming 기능은 더 빠르고 직관적인 쇼핑 경험을 가능하게 함으로써 전자상거래의 사용자 경험을 크게 개선합니다.
대화형 이해와 빠르고 병렬화된 검색의 결합은 가상 체험과 같은 고급 기능으로 이어져 구매자 신뢰를 높이고 온라인 쇼핑의 마찰을 줄입니다.
<div class="video-grid">
  <div class="video-item">
    <div class="video-container">
      <iframe src="https://www.youtube-nocookie.com/embed/LwHPYyw7u6U?si=xxIEhnKBapzQA6VV" title="Shopper's Concierge" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
    </div>
  </div>
</div>

또한 Bidi-streaming을 위한 많은 실제 활용 사례가 있습니다:

#### 고객 서비스 및 콜센터

이것이 가장 직접적인 활용 사례입니다.
이 기술은 전통적인 챗봇을 훨씬 뛰어넘는 정교한 가상 agent를 만들 수 있습니다.
- 사용 사례: 고객이 결함 제품에 대해 소매 회사의 지원 라인에 전화를 겁니다.
- Multimodality (video): 고객이 "제 커피 머신이 바닥에서 새고 있어요, 보여드릴게요"라고 말할 수 있습니다.
그런 다음 전화기의 카메라를 사용하여 문제의 라이브 비디오를 스트리밍할 수 있습니다.
AI agent는 비전 기능을 사용하여 모델과 특정 고장 지점을 식별할 수 있습니다.
- Live Interaction & Interruption: agent가 "좋아요, Model X 커피 머신에 대한 반품을 처리하고 있습니다"라고 말하면, 고객이 "아니요, 잠깐, Model Y Pro예요"라고 중단할 수 있고, agent는 대화를 다시 시작하지 않고도 즉시 경로를 수정할 수 있습니다.
#### 전자상거래 및 개인화된 쇼핑

agent는 라이브이고 대화형인 개인 쇼핑 어시스턴트 역할을 하여 온라인 소매 경험을 향상시킬 수 있습니다.
- 사용 사례: 사용자가 패션 웹사이트를 탐색하고 스타일링 조언을 원합니다.
- Multimodality (Voice & Image): 사용자가 웹캠에 옷을 들고 "이 바지와 잘 어울리는 신발을 찾아줄 수 있어요?"라고 물을 수 있습니다.
agent는 바지의 색상과 스타일을 분석합니다.
- Live Interaction: 대화는 유연한 주고받기가 될 수 있습니다: "좀 더 캐주얼한 것을 보여줘" ...
"좋아, 이 스니커즈는 어때?" ...
"완벽해, 파란색 사이즈 10을 장바구니에 추가해줘"

#### 현장 서비스 및 기술 지원

현장에서 작업하는 기술자는 핸즈프리 음성 활성화 어시스턴트를 사용하여 실시간 도움을 받을 수 있습니다.
- 사용 사례: HVAC 기술자가 복잡한 상업용 공조 장치를 진단하려고 현장에 있습니다.
- Multimodality (Video & Voice): 스마트 안경을 착용하거나 전화를 사용하는 기술자는 AI agent에게 자신의 시점을 스트리밍할 수 있습니다.
"이 압축기에서 이상한 소리가 들려요.
이것을 식별하고 이 모델의 진단 플로우차트를 가져올 수 있어요?"라고 물을 수 있습니다.
- Live Interaction: agent는 기술자를 단계별로 안내할 수 있고, 기술자는 도구에서 손을 떼지 않고도 명확한 질문을 하거나 언제든지 중단할 수 있습니다.
#### 의료 및 원격 의료

agent는 환자 접수, 분류 및 기본 상담을 위한 첫 접점 역할을 할 수 있습니다.
- 사용 사례: 환자가 피부 질환에 대한 예비 상담을 위해 제공자의 앱을 사용합니다.
- Multimodality (Video/Image): 환자는 발진의 라이브 비디오 또는 고해상도 이미지를 안전하게 공유할 수 있습니다.
AI는 예비 분석을 수행하고 명확한 질문을 할 수 있습니다.
#### 금융 서비스 및 자산 관리

agent는 고객에게 안전하고 대화형이며 데이터가 풍부한 방식으로 재무를 관리할 수 있는 방법을 제공할 수 있습니다.
- 사용 사례: 고객이 투자 포트폴리오를 검토하고 시장 동향에 대해 논의하고 싶어합니다.
- Multimodality (Screen Sharing): agent는 화면을 공유하여 차트, 그래프 및 포트폴리오 성과 데이터를 표시할 수 있습니다.
고객은 또한 화면을 공유하여 특정 뉴스 기사를 가리키고 "이 이벤트가 내 기술 주식에 미치는 잠재적 영향은 무엇인가요?"라고 물을 수 있습니다.
- Live Interaction: 계정 데이터에 액세스하여 고객의 현재 포트폴리오 할당을 분석합니다.
잠재적 거래가 포트폴리오의 위험 프로필에 미치는 영향을 시뮬레이션합니다.
## 1.2 Gemini Live API 및 Vertex AI Live API

ADK의 Bidi-streaming 기능은 두 플랫폼을 통해 사용할 수 있는 Live API 기술로 구동됩니다: **[Gemini Live API](https://ai.google.dev/gemini-api/docs/live)** (Google AI Studio를 통해) 및 **[Vertex AI Live API](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api)** (Google Cloud를 통해).
둘 다 Gemini 모델과의 실시간, 저지연 스트리밍 대화를 제공하지만 다른 개발 및 배포 요구사항을 제공합니다.
이 가이드 전체에서 **"Live API"**를 두 플랫폼을 총칭하여 지칭하며, 플랫폼별 기능이나 차이점을 논의할 때만 "Gemini Live API" 또는 "Vertex AI Live API"를 명시합니다.
### Live API란 무엇인가?

Live API는 Gemini 모델과의 **저지연 Bidi-streaming**을 가능하게 하는 Google의 실시간 대화형 AI 기술입니다.
전통적인 request-response API와 달리 Live API는 다음을 지원하는 영구 WebSocket 연결을 설정합니다:

**핵심 기능:**

- **Multimodal streaming**: audio, video, text의 연속 스트림을 실시간으로 처리
- **Voice Activity Detection (VAD)**: 사용자가 말을 마쳤는지 자동으로 감지하여 명시적 신호 없이 자연스러운 턴테이킹을 가능하게 합니다.
AI는 언제 응답을 시작하고 언제 더 많은 입력을 기다려야 하는지 알고 있습니다
- **즉각적인 응답**: 최소 지연으로 인간과 같은 음성 또는 text 응답 제공
- **지능형 중단**: 사용자가 인간 대화에서와 같이 AI 응답 중간에 중단할 수 있게 합니다
- **Audio Transcription**: 사용자 입력과 모델 출력 모두의 실시간 전사로, 별도의 전사 서비스 없이 접근성 기능과 대화 로깅을 가능하게 합니다
- **Session Management**: 긴 대화는 session resumption을 통해 여러 연결에 걸쳐 있을 수 있으며, API는 재연결 전반에 걸쳐 전체 대화 기록과 컨텍스트를 보존합니다
- **Tool Integration**: Function calling이 스트리밍 모드에서 원활하게 작동하며, 대화가 계속되는 동안 도구가 백그라운드에서 실행됩니다

**Native Audio Model 기능:**

- **Proactive Audio**: 모델은 컨텍스트 인식을 기반으로 응답을 시작할 수 있어 AI가 능동적으로 도움을 제공하거나 명확히 하는 더 자연스러운 상호작용을 만듭니다 (Native Audio 모델만 해당)
- **Affective Dialog**: 고급 모델은 음성 톤과 감정적 컨텍스트를 이해하여 대화 분위기와 사용자 감정에 맞게 응답을 조정합니다 (Native Audio 모델만 해당)

!!! note "Learn More"

    Native Audio 모델 및 이러한 기능에 대한 자세한 정보는 [Part 5: Audio and Video - Proactivity and Affective Dialog](part5.md#proactivity-and-affective-dialog)를 참조하세요.
**기술 사양:**

- **Audio input**: 16kHz에서 16비트 PCM (모노)
- **Audio output**: 24kHz에서 16비트 PCM (native audio 모델)
- **Video input**: 초당 1프레임, 권장 해상도 768x768
- **Context windows**: 모델에 따라 다름 (일반적으로 Live API 모델의 경우 32k-128k 토큰).
특정 제한 사항은 [Gemini models](https://ai.google.dev/gemini-api/docs/models/gemini)를 참조하세요.
- **Languages**: 자동 감지로 지원되는 24개 이상의 언어

### Gemini Live API vs Vertex AI Live API

두 API 모두 동일한 핵심 Live API 기술을 제공하지만 배포 플랫폼, 인증 및 엔터프라이즈 기능에서 다릅니다:

| **측면** | **Gemini Live API** | **Vertex AI Live API** |
|--------|-----------------|-------------------|
| **Access** | Google AI Studio | Google Cloud |
| **Authentication** | API key (`GOOGLE_API_KEY`) | Google Cloud credentials (`GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`) |
| **Best for** | 빠른 프로토타이핑, 개발, 실험 | 프로덕션 배포, 엔터프라이즈 애플리케이션 |
| **Session Duration** | Audio-only: 15분<br>Audio+video: 2분<br>[Part 4: Context Window Compression](part4.md#live-api-context-window-compression) 사용 시: 무제한 | 둘 다: 10분<br>[Part 4: Context Window Compression](part4.md#live-api-context-window-compression) 사용 시: 무제한 |
| **Concurrent Sessions** | 계층 기반 할당량 ([API quotas](https://ai.google.dev/gemini-api/docs/quota) 참조) | 프로젝트당 최대 1,000개 (할당량 요청을 통해 구성 가능) |
| **Enterprise Features** | 기본 | 고급 모니터링, 로깅, SLA, session resumption (24시간) |
| **Setup Complexity** | 최소 (API key만) | Google Cloud 프로젝트 설정 필요 |
| **API Version** | `v1beta` | `v1beta1` |
| **API Endpoint** | `generativelanguage.googleapis.com` | `{location}-aiplatform.googleapis.com` |
| **Billing** | API key를 통한 사용량 추적 | Google Cloud 프로젝트 청구 |

!!! note "Live API Reference Notes"

    **Concurrent session limits**: 할당량 기반이며 계정 계층 또는 구성에 따라 다를 수 있습니다.
Google AI Studio 또는 Google Cloud Console에서 현재 할당량을 확인하세요.
**Official Documentation**: [Gemini Live API Guide](https://ai.google.dev/gemini-api/docs/live-guide) | [Vertex AI Live API Overview](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api)

## 1.3 ADK Bidi-streaming: 실시간 Agent 애플리케이션 구축을 위해

처음부터 실시간 Agent 애플리케이션을 구축하는 것은 상당한 엔지니어링 과제를 제시합니다.
Live API가 기본 스트리밍 기술을 제공하지만, 프로덕션 애플리케이션에 통합하려면 복잡한 문제를 해결해야 합니다: WebSocket 연결 및 재연결 로직 관리, 도구 실행 및 응답 처리 오케스트레이션, 세션 전반에 걸친 대화 상태 지속, multimodal 입력을 위한 동시 데이터 흐름 조정, 개발 및 프로덕션 환경 간의 플랫폼 차이 처리.
ADK는 이러한 과제를 간단하고 선언적인 API로 변환합니다.
세션 관리, 도구 오케스트레이션 및 상태 지속을 위한 인프라를 구축하는 데 수개월을 보내는 대신, 개발자는 agent 동작을 정의하고 사용자 경험을 만드는 데 집중할 수 있습니다.
이 섹션은 ADK가 자동으로 처리하는 것과 프로덕션 준비 스트리밍 애플리케이션을 구축하는 데 권장되는 경로인 이유를 탐구합니다.
**Raw Live API v.
ADK Bidi-streaming:**

| Feature | Raw Live API (`google-genai` SDK) | ADK Bidi-streaming (`adk-python` and `adk-java` SDK) |
|---------|-----------------------------------|------------------------------------------------------|
| **Agent Framework** | ❌ Not available | ✅ Single agent, multi-agent with sub-agents, and sequential workflow agents, Tool ecosystem, Deployment ready, Evaluation, Security and more (see [ADK Agent docs](https://google.github.io/adk-docs/agents/)) |
| **Tool Execution** | ❌ Manual tool execution and response handling | ✅ Automatic tool execution (see [Part 3: Tool Call Events](part3.md#tool-call-events)) |
| **Connection Management** | ❌ Manual reconnection and session resumption | ✅ Automatic reconnection and session resumption (see [Part 4: Live API Session Resumption](part4.md#live-api-session-resumption)) |
| **Event Model** | ❌ Custom event structures and serialization | ✅ Unified event model with metadata (see [Part 3: Event Handling](part3.md)) |
| **Async Event Processing Framework** | ❌ Manual async coordination and stream handling | ✅ `LiveRequestQueue`, `run_live()` async generator, automatic bidirectional flow coordination (see [Part 2](part2.md) and [Part 3](part3.md)) |
| **App-level Session Persistence** | ❌ Manual implementation | ✅ SQL databases (PostgreSQL, MySQL, SQLite), Vertex AI, in-memory (see [ADK Session docs](https://google.github.io/adk-docs/sessions/)) |

### 플랫폼 유연성

ADK의 가장 강력한 기능 중 하나는 [Gemini Live API](https://ai.google.dev/gemini-api/docs/live)와 [Vertex AI Live API](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api) 모두에 대한 투명한 지원입니다.
이 플랫폼 유연성은 원활한 개발-프로덕션 워크플로우를 가능하게 합니다: 무료 API key를 사용하여 Gemini API로 로컬에서 개발한 다음, 엔터프라이즈 Google Cloud 인프라를 사용하여 Vertex AI로 프로덕션에 배포—모두 **애플리케이션 코드 변경 없이**, 환경 구성만 변경합니다.
#### 플랫폼 선택 작동 방식

ADK는 `GOOGLE_GENAI_USE_VERTEXAI` 환경 변수를 사용하여 사용할 Live API 플랫폼을 결정합니다:

- `GOOGLE_GENAI_USE_VERTEXAI=FALSE` (또는 설정되지 않음): Google AI Studio를 통해 Gemini Live API 사용
- `GOOGLE_GENAI_USE_VERTEXAI=TRUE`: Google Cloud를 통해 Vertex AI Live API 사용

이 환경 변수는 ADK가 LLM 연결을 생성할 때 기본 `google-genai` SDK에 의해 읽힙니다.
플랫폼을 전환할 때 코드 변경이 필요하지 않습니다—환경 구성 변경만 필요합니다.
##### 개발 단계: Gemini Live API (Google AI Studio)

```bash
# .env.development
GOOGLE_GENAI_USE_VERTEXAI=FALSE
GOOGLE_API_KEY=your_api_key_here
```

**장점:**

- Google AI Studio의 무료 API key로 빠른 프로토타이핑
- Google Cloud 설정 불필요
- 스트리밍 기능 즉시 실험
- 개발 중 인프라 비용 없음

##### 프로덕션 단계: Vertex AI Live API (Google Cloud)

```bash
# .env.production
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=your_project_id
GOOGLE_CLOUD_LOCATION=us-central1
```

**장점:**

- Google Cloud를 통한 엔터프라이즈급 인프라
- 고급 모니터링, 로깅 및 비용 제어
- 기존 Google Cloud 서비스와의 통합
- 프로덕션 SLA 및 지원
- **코드 변경 불필요** - 환경 구성만 필요

세션 관리, 도구 오케스트레이션, 상태 지속 및 플랫폼 차이의 복잡성을 처리함으로써, ADK는 스트리밍 인프라와 씨름하는 대신 지능형 agent 경험을 구축하는 데 집중할 수 있게 합니다.
동일한 코드가 개발 및 프로덕션 환경 전반에 걸쳐 원활하게 작동하여 구현 부담 없이 Bidi-streaming의 전체 기능을 제공합니다.
## 1.4 ADK Bidi-streaming 아키텍처 개요

이제 Live API 기술과 ADK가 가치를 추가하는 이유를 이해했으니, ADK가 실제로 어떻게 작동하는지 살펴보겠습니다.
이 섹션은 애플리케이션에서 ADK의 파이프라인을 통해 Live API로, 그리고 다시 돌아오는 완전한 데이터 흐름을 매핑하여 어떤 컴포넌트가 어떤 책임을 처리하는지 보여줍니다.
`LiveRequestQueue`, `Runner`, `Agent`와 같은 주요 컴포넌트가 WebSocket 연결 관리, async 흐름 조정, 플랫폼별 API 차이 처리 없이 스트리밍 대화를 오케스트레이션하는 방법을 볼 수 있습니다.
### High-Level Architecture

```mermaid
graph TB
    subgraph "Application"
        subgraph "Client"
            C1["Web / Mobile"]
        end

        subgraph "Transport Layer"
            T1["WebSocket / SSE (e.g. FastAPI)"]
        end
    end

    subgraph "ADK"
        subgraph "ADK Bidi-streaming"
            L1[LiveRequestQueue]
            L2[Runner]
            L3[Agent]
            L4[LLM Flow]
        end

        subgraph "LLM Integration"
            G1[GeminiLlmConnection]
            G2[Gemini Live API / Vertex AI Live API]
        end
    end

    C1 <--> T1
    T1 -->|"live_request_queue.send()"| L1
    L1 -->|"runner.run_live(queue)"| L2
    L2 -->|"agent.run_live()"| L3
    L3 -->|"_llm_flow.run_live()"| L4
    L4 -->|"llm.connect()"| G1
    G1 <--> G2
    G1 -->|"yield LlmResponse"| L4
    L4 -->|"yield Event"| L3
    L3 -->|"yield Event"| L2
    L2 -->|"yield Event"| T1

    classDef external fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef adk fill:#f3e5f5,stroke:#4a148c,stroke-width:2px

    class C1,T1 external
    class L1,L2,L3,L4,G1,G2 adk
```

| Developer provides: | ADK provides: | Live API provide: |
|---------------------|---------------|------------------|
| **Web / Mobile**: 사용자가 상호작용하는 프론트엔드 애플리케이션으로, UI/UX 처리, 사용자 입력 캡처, 응답 표시를 담당합니다<br><br>**[WebSocket](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket) / [SSE](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events) Server**: 클라이언트 연결을 관리하고, 스트리밍 프로토콜을 처리하며, 클라이언트와 ADK 간 메시지를 라우팅하는 실시간 통신 서버(예: [FastAPI](https://fastapi.tiangolo.com/))<br><br>**`Agent`**: 애플리케이션의 요구사항에 맞게 특정 지시사항, 도구 및 동작을 가진 사용자 정의 AI agent 정의 | **[LiveRequestQueue](https://github.com/google/adk-python/blob/main/src/google/adk/agents/live_request_queue.py)**: agent가 순서대로 처리할 수 있도록 들어오는 사용자 메시지(text 콘텐츠, audio blob, control 신호)를 버퍼링하고 순서를 정하는 메시지 queue<br><br>**[Runner](https://github.com/google/adk-python/blob/main/src/google/adk/runners.py)**: agent 세션을 오케스트레이션하고, 대화 상태를 관리하며, `run_live()` 스트리밍 인터페이스를 제공하는 실행 엔진<br><br>**[RunConfig](https://github.com/google/adk-python/blob/main/src/google/adk/agents/run_config.py)**: 스트리밍 동작, modality 및 고급 기능에 대한 구성<br><br>**Internal components** (자동으로 관리되며 개발자가 직접 사용하지 않음): 처리 파이프라인을 위한 [LLM Flow](https://github.com/google/adk-python/blob/main/src/google/adk/flows/llm_flows/base_llm_flow.py) 및 프로토콜 변환을 위한 [GeminiLlmConnection](https://github.com/google/adk-python/blob/main/src/google/adk/models/gemini_llm_connection.py) | **[Gemini Live API](https://ai.google.dev/gemini-api/docs/live)** (Google AI Studio를 통해) 및 **[Vertex AI Live API](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api)** (Google Cloud를 통해): 스트리밍 입력을 처리하고, 응답을 생성하며, 중단을 처리하고, multimodal 콘텐츠(text, audio, video)를 지원하며, function calling 및 컨텍스트 이해와 같은 고급 AI 기능을 제공하는 Google의 실시간 언어 모델 서비스 |

이 아키텍처는 ADK의 명확한 관심사 분리를 보여줍니다: 애플리케이션은 사용자 상호작용 및 전송 프로토콜을 처리하고, ADK는 스트리밍 오케스트레이션 및 상태를 관리하며, Live API는 AI 지능을 제공합니다.
LLM 측 스트리밍 연결 관리, event loop, 프로토콜 변환의 복잡성을 추상화함으로써, ADK는 스트리밍 인프라보다는 agent 동작 및 사용자 경험 구축에 집중할 수 있게 합니다.
## 1.5 ADK Bidi-streaming 애플리케이션 라이프사이클

ADK Bidi-streaming은 Live API session을 ADK 프레임워크의 애플리케이션 라이프사이클에 통합합니다.
이 통합은 ADK의 agent 관리와 Live API의 실시간 스트리밍 기능을 결합한 4단계 라이프사이클을 만듭니다:

- **Phase 1: Application Initialization** (Once at Startup)
  - ADK Application initialization
    - Create an [Agent](https://google.github.io/adk-docs/agents/): for interacting with users, utilize external tools, and coordinate with other agents.
- Create a [SessionService](https://google.github.io/adk-docs/sessions/session/#managing-sessions-with-a-sessionservice): for getting or creating ADK `Session`
    - Create a [Runner](https://google.github.io/adk-docs/runtime/): for providing a runtime for the Agent

- **Phase 2: Session Initialization** (Once per User Session)
  - ADK `Session` initialization:
    - Get or Create an ADK `Session` using the `SessionService`
  - ADK Bidi-streaming initialization:
    - Create a [RunConfig](part4.md) for configuring ADK Bidi-streaming
    - Create a [LiveRequestQueue](part2.md) for sending user messages to the `Agent`
    - Start a [run_live()](part3.md) event loop

- **Phase 3: Bidi-streaming with `run_live()` event loop** (One or More Times per User Session)
  - Upstream: User sends message to the agent with `LiveRequestQueue`
  - Downstream: Agent responds to the user with `Event`

- **Phase 4: Terminate Live API session** (One or More Times per User Session)
  - `LiveRequestQueue.close()`

**Lifecycle Flow Overview:**

```mermaid
graph TD
    A[Phase 1: Application Init<br/>Once at Startup] --> B[Phase 2: Session Init<br/>Per User Connection]
    B --> C[Phase 3: Bidi-streaming<br/>Active Communication]
    C --> D[Phase 4: Terminate<br/>Close Session]
    D -.New Connection.-> B

    style A fill:#e3f2fd
    style B fill:#e8f5e9
    style C fill:#fff3e0
    style D fill:#ffebee
```

이 플로우차트는 고수준 라이프사이클 단계와 연결 방식을 보여줍니다.
아래의 상세 시퀀스 다이어그램은 각 단계 내의 특정 컴포넌트와 상호작용을 설명합니다.
```mermaid
sequenceDiagram
    participant Client
    participant App as Application Server
    participant Queue as LiveRequestQueue
    participant Runner
    participant Agent
    participant API as Live API

    rect rgb(230, 240, 255)
        Note over App: Phase 1: Application Initialization (Once at Startup)
        App->>Agent: 1. Create Agent(model, tools, instruction)
        App->>App: 2. Create SessionService()
        App->>Runner: 3. Create Runner(app_name, agent, session_service)
    end

    rect rgb(240, 255, 240)
        Note over Client,API: Phase 2: Session Initialization (Every Time a User Connected)
        Client->>App: 1. WebSocket connect(user_id, session_id)
        App->>App: 2. get_or_create_session(app_name, user_id, session_id)
        App->>App: 3. Create RunConfig(streaming_mode, modalities)
        App->>Queue: 4. Create LiveRequestQueue()
        App->>Runner: 5. Start run_live(user_id, session_id, queue, config)
        Runner->>API: Connect to Live API session
    end

    rect rgb(255, 250, 240)
        Note over Client,API: Phase 3: Bidi-streaming with run_live() Event Loop

        par Upstream: User sends messages via LiveRequestQueue
            Client->>App: User message (text/audio/video)
            App->>Queue: send_content() / send_realtime()
            Queue->>Runner: Buffered request
            Runner->>Agent: Process request
            Agent->>API: Stream to Live API
        and Downstream: Agent responds via Events
            API->>Agent: Streaming response
            Agent->>Runner: Process response
            Runner->>App: yield Event (text/audio/tool/turn)
            App->>Client: Forward Event via WebSocket
        end

        Note over Client,API: (Event loop continues until close signal)
    end

    rect rgb(255, 240, 240)
        Note over Client,API: Phase 4: Terminate Live API session
        Client->>App: WebSocket disconnect
        App->>Queue: close()
        Queue->>Runner: Close signal
        Runner->>API: Disconnect from Live API
        Runner->>App: run_live() exits
    end
```

다음 섹션에서는 각 단계를 자세히 살펴보고, 각 컴포넌트를 정확히 언제 생성하는지와 함께 작동하는 방식을 보여줍니다.
이 라이프사이클 패턴을 이해하는 것은 여러 동시 세션을 효율적으로 처리할 수 있는 강력한 스트리밍 애플리케이션을 구축하는 데 필수적입니다.
### Phase 1: 애플리케이션 초기화

이 컴포넌트들은 애플리케이션이 시작될 때 한 번 생성되며 모든 스트리밍 세션에서 공유됩니다.
agent의 기능을 정의하고, 대화 기록을 관리하며, 스트리밍 실행을 오케스트레이션합니다.
#### Agent 정의하기

`Agent`는 스트리밍 애플리케이션의 핵심입니다—AI가 할 수 있는 것, 동작 방식, 어떤 AI 모델이 이를 구동하는지를 정의합니다.
특정 모델, 사용할 수 있는 도구(Google Search 또는 사용자 정의 API 등), 성격과 동작을 형성하는 지시사항으로 agent를 구성합니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/google_search_agent/agent.py#L10-L15" target="_blank">agent.py:10-15</a>'
"""Google Search Agent definition for ADK Bidi-streaming demo."""

import os
from google.adk.agents import Agent
from google.adk.tools import google_search

# Default models for Live API with native audio support:
# - Gemini Live API: gemini-2.5-flash-native-audio-preview-09-2025
# - Vertex AI Live API: gemini-live-2.5-flash-preview-native-audio-09-2025
agent = Agent(
    name="google_search_agent",
    model=os.getenv("DEMO_AGENT_MODEL", "gemini-2.5-flash-native-audio-preview-09-2025"),
    tools=[google_search],
    instruction="You are a helpful assistant that can search the web."
)
```

agent 인스턴스는 **상태가 없고 재사용 가능**합니다—한 번 생성하고 모든 스트리밍 세션에서 사용합니다.
Agent 구성은 [ADK Agent documentation](https://google.github.io/adk-docs/agents/)에서 다룹니다.
!!! note "Model Availability"

    For the latest supported models and their capabilities, see [Part 5: Understanding Audio Model Architectures](part5.md#understanding-audio-model-architectures).
!!! note "Agent vs LlmAgent"

    `Agent` is the recommended shorthand for `LlmAgent` (both are imported from `google.adk.agents`).
They are identical - use whichever you prefer.
This guide uses `Agent` for brevity, but you may see `LlmAgent` in other ADK documentation and examples.
#### SessionService 정의하기

ADK [Session](https://google.github.io/adk-docs/sessions/session/)은 스트리밍 세션 전반에 걸쳐 대화 상태와 기록을 관리합니다.
세션 데이터를 저장하고 검색하여 대화 재개 및 컨텍스트 지속과 같은 기능을 가능하게 합니다.
`Session`을 생성하거나 지정된 `session_id`에 대한 기존 세션을 가져오려면 모든 ADK 애플리케이션에 [SessionService](https://google.github.io/adk-docs/sessions/session/#managing-sessions-with-a-sessionservice)가 필요합니다.
개발 목적으로 ADK는 애플리케이션이 종료될 때 `Session` 상태를 잃는 간단한 `InMemorySessionService`를 제공합니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L46" target="_blank">main.py:46</a>'
from google.adk.sessions import InMemorySessionService

# Define your session service
session_service = InMemorySessionService()
```

For production applications, choose a persistent session service based on your infrastructure:

**Use `DatabaseSessionService` if:**

- You have existing PostgreSQL/MySQL/SQLite infrastructure
- You need full control over data storage and backups
- You're running outside Google Cloud or in hybrid environments
- Example: `DatabaseSessionService(connection_string="postgresql://...")`

**Use `VertexAiSessionService` if:**

- You're already using Google Cloud Platform
- You want managed storage with built-in scalability
- You need tight integration with Vertex AI features
- Example: `VertexAiSessionService(project="my-project")`

Both provide the same session persistence capabilities—choose based on your infrastructure.
With persistent session services, the state of the `Session` will be preserved even after application shutdown.
See the [ADK Session Management documentation](https://google.github.io/adk-docs/sessions/) for more details.
#### Runner 정의하기

[Runner](https://google.github.io/adk-docs/runtime/)는 `Agent`에 대한 runtime을 제공합니다.
대화 흐름을 관리하고, 도구 실행을 조정하며, 이벤트를 처리하고, 세션 저장소와 통합합니다.
애플리케이션 시작 시 하나의 runner 인스턴스를 생성하고 모든 스트리밍 세션에서 재사용합니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L34" target="_blank">main.py:34,49-53</a>'
from google.adk.runners import Runner

APP_NAME = "bidi-demo"

# Define your runner
runner = Runner(
    app_name=APP_NAME,
    agent=agent,
    session_service=session_service
)
```

`app_name` 매개변수는 필수이며 세션 저장소에서 애플리케이션을 식별합니다.
애플리케이션의 모든 세션은 이 이름 아래에 구성됩니다.
### Phase 2: 세션 초기화

#### 세션 가져오기 또는 생성하기

ADK `Session`은 Bidi-streaming 애플리케이션의 "대화 스레드"를 제공합니다.
모든 텍스트 메시지를 처음부터 시작하지 않는 것처럼, agent는 진행 중인 상호작용에 대한 컨텍스트가 필요합니다.
`Session`은 이러한 개별 대화 스레드를 추적하고 관리하도록 특별히 설계된 ADK 객체입니다.
##### ADK `Session` vs Live API session

ADK `Session`(SessionService에 의해 관리됨)은 여러 Bidi-streaming 세션에 걸쳐 **영구 대화 저장소**를 제공합니다(수시간, 수일 또는 수개월에 걸칠 수 있음).
반면 Live API session(Live API 백엔드에 의해 관리됨)은 단일 Bidi-streaming event loop 동안에만 존재하는 **일시적인 스트리밍 컨텍스트**입니다(일반적으로 수분 또는 수시간).
나중에 논의할 내용입니다.
루프가 시작되면 ADK는 ADK `Session`의 기록으로 Live API session을 초기화한 다음, 새 이벤트가 발생할 때 ADK `Session`을 업데이트합니다.
!!! note "Learn More"

    For a detailed comparison with sequence diagrams, see [Part 4: ADK `Session` vs Live API session](part4.md#adk-session-vs-live-api-session).
##### 세션 식별자는 애플리케이션에서 정의됨

세션은 세 가지 매개변수로 식별됩니다: `app_name`, `user_id`, `session_id`.
이 3단계 계층 구조는 각 사용자가 여러 동시 세션을 가질 수 있는 멀티테넌트 애플리케이션을 가능하게 합니다.
`user_id`와 `session_id` 모두 애플리케이션의 요구사항에 따라 정의하는 **임의의 문자열 식별자**입니다.
ADK는 `session_id`에 대해 `.strip()` 이상의 형식 검증을 수행하지 않습니다—애플리케이션에 의미가 있는 모든 문자열 값을 사용할 수 있습니다:

- **`user_id` examples**: User UUIDs (`"550e8400-e29b-41d4-a716-446655440000"`), email addresses (`"alice@example.com"`), database IDs (`"user_12345"`), or simple identifiers (`"demo-user"`)
- **`session_id` examples**: Custom session tokens, UUIDs, timestamp-based IDs (`"session_2025-01-27_143022"`), or simple identifiers (`"demo-session"`)

**자동 생성**: `create_session()`에 `session_id=None` 또는 빈 문자열을 전달하면 ADK가 자동으로 UUID를 생성합니다(예: `"550e8400-e29b-41d4-a716-446655440000"`).
**조직 계층 구조**: 이러한 식별자는 3단계 구조로 세션을 구성합니다:

```text
app_name → user_id → session_id → Session
```

이 설계는 다음과 같은 시나리오를 가능하게 합니다:

- 다른 사용자가 격리된 대화 공간을 갖는 멀티테넌트 애플리케이션
- 여러 동시 채팅 스레드를 가진 단일 사용자(예: 다른 주제)
- 디바이스별 또는 브라우저별 세션 격리

##### 권장 패턴: Get-or-Create

권장되는 프로덕션 패턴은 먼저 세션이 존재하는지 확인한 다음 필요한 경우에만 생성하는 것입니다.
이 접근 방식은 새 세션과 대화 재개를 모두 안전하게 처리합니다:

```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L110-L121" target="_blank">main.py:110-121</a>'
# Get or create session (handles both new sessions and reconnections)
session = await session_service.get_session(
    app_name=APP_NAME,
    user_id=user_id,
    session_id=session_id
)
if not session:
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=session_id
    )
```

이 패턴은 모든 시나리오에서 올바르게 작동합니다:

- **새 대화**: 세션이 존재하지 않으면 자동으로 생성됩니다
- **대화 재개**: 세션이 이미 존재하는 경우(예: 네트워크 중단 후 재연결), 전체 대화 기록과 함께 기존 세션이 재사용됩니다
- **멱등성**: 오류 없이 여러 번 호출해도 안전합니다

**중요**: 동일한 식별자로 `runner.run_live()`를 호출하기 전에 세션이 존재해야 합니다.
세션이 존재하지 않으면 `run_live()`는 `ValueError: Session not found`를 발생시킵니다.
#### RunConfig 생성하기

[RunConfig](part4.md)는 이 특정 세션에 대한 스트리밍 동작을 정의합니다—사용할 modality(text 또는 audio), 전사 활성화 여부, voice activity detection, proactivity 및 기타 고급 기능.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L89-L95" target="_blank">main.py:89-95</a>'
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.genai import types

# Native audio models require AUDIO response modality with audio transcription
response_modalities = ["AUDIO"]
run_config = RunConfig(
    streaming_mode=StreamingMode.BIDI,
    response_modalities=response_modalities,
    input_audio_transcription=types.AudioTranscriptionConfig(),
    output_audio_transcription=types.AudioTranscriptionConfig(),
    session_resumption=types.SessionResumptionConfig()
)
```

`RunConfig`는 **세션별**입니다—각 스트리밍 세션은 다른 구성을 가질 수 있습니다.
예를 들어, 한 사용자는 text 전용 응답을 선호할 수 있지만 다른 사용자는 음성 모드를 사용할 수 있습니다.
전체 구성 옵션은 [Part 4: Understanding RunConfig](part4.md)를 참조하세요.
#### LiveRequestQueue 생성하기

`LiveRequestQueue`는 스트리밍 중 agent에게 메시지를 보내는 통신 채널입니다.
순서대로 처리하기 위해 사용자 메시지(text 콘텐츠, audio blob, activity 신호)를 버퍼링하는 스레드 안전 async queue입니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L123" target="_blank">main.py:123</a>'
from google.adk.agents.live_request_queue import LiveRequestQueue

live_request_queue = LiveRequestQueue()
```

`LiveRequestQueue`는 **세션별이며 상태를 가집니다**—각 스트리밍 세션에 대해 새 queue를 생성하고 세션이 끝나면 닫습니다.
`Agent` 및 `Runner`와 달리 queue는 세션 간에 재사용할 수 없습니다.
!!! warning "One Queue Per Session"

    Never reuse a `LiveRequestQueue` across multiple streaming sessions.
Each call to `run_live()` requires a fresh queue.
Reusing queues can cause message ordering issues and state corruption.
The close signal persists in the queue (see [`live_request_queue.py:59-60`](https://github.com/google/adk-python/blob/main/src/google/adk/agents/live_request_queue.py#L59-L60)) and terminates the sender loop (see [`base_llm_flow.py:238-240`](https://github.com/google/adk-python/blob/main/src/google/adk/flows/llm_flows/base_llm_flow.py#L238-L240)).
Reusing a queue would carry over this signal and any remaining messages from the previous session.
### Phase 3: `run_live()` event loop를 사용한 Bidi-streaming

스트리밍 루프가 실행되면 agent에게 메시지를 보내고 **동시에** 응답을 받을 수 있습니다—이것이 작동 중인 Bidi-streaming입니다.
agent는 새로운 입력을 보내는 동안 응답을 생성할 수 있어 자연스러운 중단 기반 대화를 가능하게 합니다.
#### Agent에게 메시지 보내기

스트리밍 세션 중에 `LiveRequestQueue` 메서드를 사용하여 agent에게 다양한 유형의 메시지를 보냅니다:

```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L136-L176" target="_blank">main.py:136-176</a>'
from google.genai import types

# Send text content
content = types.Content(parts=[types.Part(text=json_message["text"])])
live_request_queue.send_content(content)

# Send audio blob
audio_blob = types.Blob(
    mime_type="audio/pcm;rate=16000",
    data=audio_data
)
live_request_queue.send_realtime(audio_blob)
```

이러한 메서드는 **논블로킹**입니다—처리를 기다리지 않고 즉시 메시지를 queue에 추가합니다.
이를 통해 무거운 AI 처리 중에도 부드럽고 반응형 사용자 경험을 가능하게 합니다.
자세한 API 문서는 [Part 2: Sending messages with LiveRequestQueue](part2.md)를 참조하세요.
#### 이벤트 수신 및 처리

`run_live()` async generator는 agent가 입력을 처리하고 응답을 생성할 때 지속적으로 `Event` 객체를 생성합니다.
각 이벤트는 개별 발생을 나타냅니다—부분 text 생성, audio 청크, 도구 실행, 전사, 중단 또는 턴 완료.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L178-L190" target="_blank">main.py:178-190</a>'
async for event in runner.run_live(
    user_id=user_id,
    session_id=session_id,
    live_request_queue=live_request_queue,
    run_config=run_config
):
    event_json = event.model_dump_json(exclude_none=True, by_alias=True)
    await websocket.send_text(event_json)
```

이벤트는 **스트리밍 전달**을 위해 설계되었습니다—완전한 메시지뿐만 아니라 생성되는 대로 부분 응답을 받습니다.
이를 통해 실시간 UI 업데이트와 반응형 사용자 경험을 가능하게 합니다.
포괄적인 이벤트 처리 패턴은 [Part 3: Event handling with run_live()](part3.md)를 참조하세요.
### Phase 4: Live API session 종료

스트리밍 세션이 종료되어야 할 때(사용자 연결 끊김, 대화 완료, 타임아웃 발생) queue를 우아하게 닫아 Live API session 종료를 신호합니다.
#### Queue 닫기

스트리밍 루프를 종료하기 위해 queue를 통해 close 신호를 보냅니다:

```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L213" target="_blank">main.py:213</a>'
live_request_queue.close()
```

이것은 `run_live()`에 이벤트 생성을 중지하고 async generator 루프를 종료하도록 신호를 보냅니다.
agent는 진행 중인 처리를 완료하고 스트리밍 세션이 깔끔하게 종료됩니다.
### FastAPI 애플리케이션 예제

적절한 Bidi-streaming과 통합된 4단계를 모두 보여주는 완전한 FastAPI WebSocket 애플리케이션입니다.
핵심 패턴은 **upstream/downstream 작업**입니다: upstream 작업은 WebSocket에서 메시지를 받아 `LiveRequestQueue`로 보내고, downstream 작업은 `run_live()`에서 `Event` 객체를 받아 WebSocket으로 보냅니다.
!!! note "Complete Demo Implementation"

    For the production-ready implementation with multimodal support (text, audio, image), see the complete [`main.py`](https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py) file.
**Complete Implementation:**

```python
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from google.adk.runners import Runner
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.agents.live_request_queue import LiveRequestQueue
from google.adk.sessions import InMemorySessionService
from google.genai import types
from google_search_agent.agent import agent

# ========================================
# Phase 1: Application Initialization (once at startup)
# ========================================

APP_NAME = "bidi-demo"

app = FastAPI()

# Define your session service
session_service = InMemorySessionService()

# Define your runner
runner = Runner(
    app_name=APP_NAME,
    agent=agent,
    session_service=session_service
)

# ========================================
# WebSocket Endpoint
# ========================================

@app.websocket("/ws/{user_id}/{session_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str, session_id: str) -> None:
    await websocket.accept()

    # ========================================
    # Phase 2: Session Initialization (once per streaming session)
    # ========================================

    # Create RunConfig
    response_modalities = ["AUDIO"]
    run_config = RunConfig(
        streaming_mode=StreamingMode.BIDI,
        response_modalities=response_modalities,
        input_audio_transcription=types.AudioTranscriptionConfig(),
        output_audio_transcription=types.AudioTranscriptionConfig(),
        session_resumption=types.SessionResumptionConfig()
    )

    # Get or create session
    session = await session_service.get_session(
        app_name=APP_NAME,
        user_id=user_id,
        session_id=session_id
    )
    if not session:
        await session_service.create_session(
            app_name=APP_NAME,
            user_id=user_id,
            session_id=session_id
        )

    # Create LiveRequestQueue
    live_request_queue = LiveRequestQueue()

    # ========================================
    # Phase 3: Active Session (concurrent bidirectional communication)
    # ========================================

    async def upstream_task() -> None:
        """Receives messages from WebSocket and sends to LiveRequestQueue."""
        try:
            while True:
                # Receive text message from WebSocket
                data: str = await websocket.receive_text()

                # Send to LiveRequestQueue
                content = types.Content(parts=[types.Part(text=data)])
                live_request_queue.send_content(content)
        except WebSocketDisconnect:
            # Client disconnected - signal queue to close
            pass

    async def downstream_task() -> None:
        """Receives Events from run_live() and sends to WebSocket."""
        async for event in runner.run_live(
            user_id=user_id,
            session_id=session_id,
            live_request_queue=live_request_queue,
            run_config=run_config
        ):
            # Send event as JSON to WebSocket
            await websocket.send_text(
                event.model_dump_json(exclude_none=True, by_alias=True)
            )

    # Run both tasks concurrently
    try:
        await asyncio.gather(
            upstream_task(),
            downstream_task(),
            return_exceptions=True
        )
    finally:
        # ========================================
        # Phase 4: Session Termination
        # ========================================

        # Always close the queue, even if exceptions occurred
        live_request_queue.close()
```

!!! note "Async Context Required"

    모든 ADK 양방향 스트리밍 애플리케이션은 **async 컨텍스트에서 실행되어야 합니다**.
이 요구사항은 여러 컴포넌트에서 비롯됩니다:

    - **`run_live()`**: ADK의 스트리밍 메서드는 동기 래퍼가 없는 async generator입니다(`run()`과 달리)
    - **Session 작업**: `get_session()` 및 `create_session()`은 async 메서드입니다
    - **WebSocket 작업**: FastAPI의 `websocket.accept()`, `receive_text()`, `send_text()`는 모두 async입니다
    - **동시 작업**: upstream/downstream 패턴은 동시 실행을 위해 `asyncio.gather()`가 필요합니다

    이 가이드의 모든 코드 예제는 async 컨텍스트에서 실행되는 것으로 가정합니다(예: async 함수 또는 coroutine 내).
ADK의 공식 문서 패턴과의 일관성을 위해 예제는 보일러플레이트 래퍼 함수 없이 핵심 로직을 보여줍니다.
### 주요 개념

**Upstream Task (WebSocket → LiveRequestQueue)**

upstream 작업은 WebSocket 클라이언트에서 지속적으로 메시지를 받아 `LiveRequestQueue`로 전달합니다.
이를 통해 사용자는 agent가 응답을 생성하는 동안에도 언제든지 agent에게 메시지를 보낼 수 있습니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L129-L176" target="_blank">main.py:129-176</a>'
async def upstream_task() -> None:
    """Receives messages from WebSocket and sends to LiveRequestQueue."""
    try:
        while True:
            data: str = await websocket.receive_text()
            content = types.Content(parts=[types.Part(text=data)])
            live_request_queue.send_content(content)
    except WebSocketDisconnect:
        pass  # Client disconnected
```

**Downstream Task (run_live() → WebSocket)**

downstream 작업은 `run_live()`에서 지속적으로 `Event` 객체를 받아 WebSocket 클라이언트로 보냅니다.
이를 통해 agent의 응답, 도구 실행, 전사 및 기타 이벤트를 사용자에게 실시간으로 스트리밍합니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L178-L190" target="_blank">main.py:178-190</a>'
async def downstream_task() -> None:
    """Receives Events from run_live() and sends to WebSocket."""
    async for event in runner.run_live(
        user_id=user_id,
        session_id=session_id,
        live_request_queue=live_request_queue,
        run_config=run_config
    ):
        await websocket.send_text(
            event.model_dump_json(exclude_none=True, by_alias=True)
        )
```

**정리와 함께 동시 실행**

두 작업은 `asyncio.gather()`를 사용하여 동시에 실행되어 진정한 Bidi-streaming을 가능하게 합니다.
`try/finally` 블록은 예외가 발생하더라도 `LiveRequestQueue.close()`가 호출되도록 보장하여 세션 리소스 사용을 최소화합니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L195-L213" target="_blank">main.py:195-213</a>'
try:
    await asyncio.gather(
        upstream_task(),
        downstream_task(),
        return_exceptions=True
    )
finally:
    live_request_queue.close()  # Always cleanup
```

이 패턴—정리 보장과 함께 동시 upstream/downstream 작업—은 프로덕션 준비 스트리밍 애플리케이션의 기초입니다.
라이프사이클 패턴(한 번 초기화, 여러 번 스트리밍)은 효율적인 리소스 사용과 명확한 관심사 분리를 가능하게 하며, 애플리케이션 컴포넌트는 상태가 없고 재사용 가능한 상태로 유지되면서 세션별 상태는 `LiveRequestQueue`, `RunConfig` 및 세션 기록에 격리됩니다.
#### 프로덕션 고려사항

이 예제는 핵심 패턴을 보여줍니다.
프로덕션 애플리케이션의 경우 다음을 고려하세요:

- **Error handling (ADK)**: Add proper error handling for ADK streaming events.
For details on error event handling, see [Part 3: Error Events](part3.md#error-events).
- Handle task cancellation gracefully by catching `asyncio.CancelledError` during shutdown
  - Check exceptions from `asyncio.gather()` with `return_exceptions=True` - exceptions don't propagate automatically
- **Error handling (Web)**: Handle web application-specific errors in upstream/downstream tasks.
For example, with FastAPI you would need to:
  - Catch `WebSocketDisconnect` (client disconnected), `ConnectionClosedError` (connection lost), and `RuntimeError` (sending to closed connection)
  - Validate WebSocket connection state before sending with `websocket.client_state` to prevent errors when the connection is closed
- **Authentication and authorization**: Implement authentication and authorization for your endpoints
- **Rate limiting and quotas**: Add rate limiting and timeout controls.
For guidance on concurrent sessions and quota management, see [Part 4: Concurrent Live API Sessions and Quota Management](part4.md#concurrent-live-api-sessions-and-quota-management).
- **Structured logging**: Use structured logging for debugging.
- **Persistent session services**: Consider using persistent session services (`DatabaseSessionService` or `VertexAiSessionService`).
See the [ADK Session Services documentation](https://google.github.io/adk-docs/sessions/) for more details.
## 1.6 학습 내용

이 가이드는 스트리밍 애플리케이션의 자연스러운 흐름을 따라 ADK의 Bidi-streaming 아키텍처를 단계별로 안내합니다: 메시지가 사용자에서 agent로 upstream으로 이동하는 방법, 이벤트가 agent에서 사용자로 downstream으로 흐르는 방법, 세션 동작을 구성하는 방법, multimodal 기능을 구현하는 방법.
각 파트는 즉시 적용할 수 있는 실용적인 패턴과 함께 스트리밍 아키텍처의 특정 컴포넌트에 중점을 둡니다:

- **[Part 2: Sending messages with LiveRequestQueue](part2.md)** - ADK의 `LiveRequestQueue`가 text, audio, 제어 메시지를 처리하기 위한 통합 인터페이스를 제공하는 방법을 학습합니다.
`LiveRequest` 메시지 모델, 다양한 유형의 콘텐츠를 보내는 방법, 사용자 activity 신호 관리, 단일 우아한 API를 통한 우아한 세션 종료 처리 방법을 이해하게 됩니다.
- **[Part 3: Event handling with run_live()](part3.md)** - ADK의 스트리밍 아키텍처에서 이벤트 처리를 마스터합니다.
다양한 이벤트 유형(text, audio, transcriptions, tool calls)을 처리하는 방법, 중단 및 턴 완료 신호로 대화 흐름을 관리하는 방법, 네트워크 전송을 위한 이벤트 직렬화, ADK의 자동 도구 실행 활용 방법을 학습합니다.
이벤트 처리를 이해하는 것은 반응형 스트리밍 애플리케이션을 구축하는 데 필수적입니다.
- **[Part 4: Understanding RunConfig](part4.md)** - multimodal 상호작용, 지능형 proactivity, session resumption, 비용 제어를 포함한 정교한 스트리밍 동작을 구성합니다.
다양한 모델에서 사용할 수 있는 기능과 RunConfig를 통해 스트리밍 세션을 선언적으로 제어하는 방법을 학습합니다.
- **[Part 5: How to Use Audio, Image and Video](part5.md)** - ADK의 multimodal 기능으로 음성 및 비디오 기능을 구현합니다.
audio 사양, 스트리밍 아키텍처, voice activity detection, audio transcription, 자연스러운 음성 지원 AI 경험을 구축하기 위한 모범 사례를 이해합니다.
### 사전 요구사항 및 학습 자료

프로덕션에서 ADK Bidi-streaming 애플리케이션을 구축하려면 다음 기술에 대한 기본 지식이 있는 것이 좋습니다:

**[ADK (Agent Development Kit)](https://google.github.io/adk-docs/)**

스트리밍 기능이 있는 AI agent를 구축하기 위한 Google의 프로덕션 준비 프레임워크.
ADK는 세션 관리, 도구 오케스트레이션 및 상태 지속을 위한 고수준 추상화를 제공하여 처음부터 저수준 스트리밍 인프라를 구현할 필요를 없앱니다.
**Live API ([Gemini Live API](https://ai.google.dev/gemini-api/docs/live) 및 [Vertex AI Live API](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api))**

Gemini 모델과의 저지연 양방향 스트리밍을 가능하게 하는 Google의 실시간 대화형 AI 기술.
Live API는 ADK의 스트리밍 기능을 구동하는 기본 WebSocket 기반 프로토콜을 제공하며, multimodal 입력/출력 및 자연스러운 대화 흐름을 처리합니다.
**[Python Async Programming](https://docs.python.org/3/library/asyncio.html)**

`async`/`await` 구문 및 `asyncio` 라이브러리를 사용한 비동기 프로그래밍에 대한 Python의 내장 지원.
ADK 스트리밍은 async generator 및 coroutine을 기반으로 구축되어 async 함수, 작업 대기, `asyncio.gather()`를 사용한 동시 실행과 같은 개념에 대한 친숙함이 필요합니다.
**[Pydantic](https://docs.pydantic.dev/)**

Python 타입 주석을 사용한 데이터 검증 및 설정 관리를 위한 Python 라이브러리.
ADK는 구조화된 데이터(`Event`, `RunConfig`, `Content` 등)에 대해 Pydantic 모델을 광범위하게 사용하여 타입 안전성, 자동 검증 및 `.model_dump_json()`을 통한 JSON 직렬화를 제공합니다.
**[FastAPI](https://fastapi.tiangolo.com/)**

자동 OpenAPI 문서화가 있는 API 구축을 위한 현대적이고 고성능 Python 웹 프레임워크.
FastAPI의 WebSocket 및 async 요청 처리에 대한 네이티브 지원은 ADK 스트리밍 엔드포인트를 구축하는 데 이상적입니다.
FastAPI는 `adk-python` 패키지에 포함되어 있으며 빠른 프로토타이핑을 위해 ADK의 `adk web` 도구에서 사용됩니다.
WebSocket 지원이 있는 대체 프레임워크(Flask-SocketIO 또는 Starlette 등)도 사용할 수 있습니다.
**[WebSockets](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API)**

단일 TCP 연결을 통한 전이중(양방향) 통신 채널을 제공하는 프로토콜.
WebSocket은 클라이언트와 서버 간의 실시간 양방향 데이터 흐름을 가능하게 하여 스트리밍 애플리케이션의 표준 전송이 됩니다.
HTTP request-response와 달리 WebSocket 연결은 지속되어 양쪽이 언제든지 메시지를 보낼 수 있습니다.
**[SSE (Server-Sent Events)](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)**

서버가 HTTP를 통해 웹 클라이언트에 데이터를 푸시하기 위한 표준.
WebSocket과 달리 SSE는 단방향(서버-클라이언트만)이므로 더 간단하지만 덜 유연합니다.
SSE는 클라이언트-서버 스트리밍이 필요하지 않을 때(예: 사용자 입력이 별도의 HTTP POST 요청을 통해 오는 경우) agent 응답을 스트리밍하는 데 유용합니다.
이 가이드는 ADK 특정 개념을 철저히 다루지만, 이러한 기본 기술에 대한 친숙함은 더 강력한 프로덕션 애플리케이션을 구축하는 데 도움이 됩니다.
## 요약

이 소개에서 ADK가 복잡한 실시간 스트리밍 인프라를 개발자 친화적인 프레임워크로 변환하는 방법을 배웠습니다.
Live API의 양방향 스트리밍 기능의 기초를 다루었고, ADK가 `LiveRequestQueue`, `Runner`, `run_live()`와 같은 추상화를 통해 스트리밍 복잡성을 어떻게 단순화하는지 검토했으며, 초기화부터 세션 종료까지의 완전한 애플리케이션 라이프사이클을 탐구했습니다.
이제 ADK가 무거운 작업—LLM 측 스트리밍 연결 관리, 상태 지속, 플랫폼 차이, 이벤트 조정—을 어떻게 처리하는지 이해했으므로 지능형 agent 경험을 구축하는 데 집중할 수 있습니다.
이 기초가 마련되었으므로 다음 파트에서 메시지 전송, 이벤트 처리, 세션 구성, multimodal 기능 구현의 세부 사항을 살펴볼 준비가 되었습니다.
---

[Next: Part 2 - Sending Messages with LiveRequestQueue](part2.md) →
