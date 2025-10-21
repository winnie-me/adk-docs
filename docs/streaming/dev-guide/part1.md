# ADK Bidi-streaming development guide: Part 1 - Introduction

## 📋 요약

이 문서는 Agent Development Kit (ADK)의 양방향 스트리밍(Bidi-streaming) 개발 가이드 Part 1입니다. 전통적인 요청-응답 패턴에서 자연스러운 인간 대화와 같은 동적이고 실시간적인 대화로의 전환을 다룹니다.

### 주요 내용:

**1. Bidi-streaming 개념**:
- 실시간 양방향 통신으로 사용자와 AI가 동시에 말하고 듣고 응답 가능
- 응답 중단 기능으로 자연스러운 대화 경험 제공
- 텍스트, 오디오, 비디오 동시 지원 (멀티모달)

**2. 아키텍처 개요**:
- ADK와 Gemini Live API 통합
- LiveRequestQueue, Runner, Agent, LLM Flow 구성요소
- WebSocket/SSE를 통한 실시간 통신

**3. 개발 환경 설정**:
- 가상환경 생성 및 ADK 설치
- Google AI Studio 또는 Vertex AI 설정
- 환경 검증 스크립트 제공

**4. 실제 응용 사례**:
- 고객 서비스 및 콜센터
- 현장 서비스 및 기술 지원
- 의료 및 원격진료
- 금융 서비스 및 자산 관리

이 가이드를 통해 자연스러운 AI 대화 시스템을 구축할 수 있습니다.


AI assistant를 구축한다고 상상해보세요. 당신이 말을 끝내기를 기다리지 않고, 적극적으로 듣고 있으며, 갑자기 생각이 들 때 문장 중간에 중단할 수 있는 assistant를 말입니다. 
오디오, 비디오, 텍스트를 동시에 처리하면서 대화 전체에 걸쳐 컨텍스트를 유지하는 고객 지원 봇을 만드는 것을 상상해보세요. 이것이 양방향 스트리밍의 힘이며, ADK는 모든 개발자가 접근할 수 있게 만듭니다.

## 1.1 Bidi-streaming이란 무엇인가? { #what-is-bidi-streaming }

Bidi-streaming (양방향 스트리밍)은 전통적인 AI 상호작용에서 근본적인 전환을 나타냅니다. 
엄격한 "질문하고 기다리기" 패턴 대신, 인간과 AI가 동시에 말하고, 듣고, 응답할 수 있는 **실시간 양방향 통신**을 가능하게 합니다. 
이를 통해 즉각적인 응답과 진행 중인 상호작용을 중단할 수 있는 혁신적인 능력을 가진 자연스럽고 인간다운 대화를 만들어냅니다.

이메일을 보내는 것과 전화 통화를 하는 것의 차이를 생각해보세요. 
전통적인 AI 상호작용은 이메일과 같습니다—완전한 메시지를 보내고, 완전한 응답을 기다린 다음, 또 다른 완전한 메시지를 보냅니다. 
양방향 스트리밍은 전화 통화와 같습니다—유동적이고 자연스러우며, 중단하고, 명확히 하고, 실시간으로 응답할 수 있는 능력이 있습니다.

### 주요 특징

이러한 특징들이 양방향 스트리밍을 전통적인 AI 상호작용과 구별하고 매력적인 사용자 경험을 만드는 데 독특한 힘을 부여합니다:

- **양방향 통신**: 완전한 응답을 기다리지 않고 지속적인 데이터 교환. 사용자와 AI 모두 질문의 첫 몇 단어에 응답하기 시작할 수 있으며, 여전히 말하고 있는 동안에도 트랜잭션적이기보다는 진정으로 대화적인 경험을 만듭니다.

- **반응형 중단**: 자연스러운 사용자 경험을 위한 가장 중요한 기능—사용자는 인간 대화에서처럼 응답 중간에 새로운 입력으로 agent를 중단할 수 있습니다. AI가 양자 물리학을 설명하고 있는데 갑자기 "잠깐, 전자가 뭐야?"라고 물으면 AI는 즉시 멈추고 당신의 질문을 다룹니다.

- **멀티모달에 최적**: 텍스트, 오디오, 비디오 입력의 동시 지원이 풍부하고 자연스러운 상호작용을 만듭니다. 사용자는 문서를 보여주면서 말하거나, 음성 통화 중에 후속 질문을 타이핑하거나, 컨텍스트를 잃지 않고 통신 모드 간에 원활하게 전환할 수 있습니다.

```mermaid
sequenceDiagram
    participant Client as User
    participant Agent

    Client->>Agent: "Hi!"
    Client->>Agent: "Explain the history of Japan"
    Agent->>Client: "Hello!"
    Agent->>Client: "Sure! Japan's history is a..." (partial content)
    Client->>Agent: "Ah, wait."

    Agent->>Client: "OK, how can I help?" (interrupted = True)
```

### 다른 스트리밍 유형과의 차이점

양방향 스트리밍이 다른 접근 방식과 어떻게 다른지 이해하는 것은 그 독특한 가치를 인정하는 데 중요합니다. 스트리밍 환경에는 각각 다른 사용 사례를 제공하는 여러 가지 고유한 패턴이 포함되어 있습니다:

!!! info "스트리밍 유형 비교"

    **Bidi-streaming**은 다른 스트리밍 접근 방식과 근본적으로 다릅니다:

    - **서버 측 스트리밍**: 서버에서 클라이언트로의 단방향 데이터 흐름. 라이브 비디오 스트림을 보는 것과 같습니다—지속적인 데이터를 받지만 실시간으로 상호작용할 수는 없습니다. 대시보드나 라이브 피드에는 유용하지만 대화에는 적합하지 않습니다.

    - **토큰 레벨 스트리밍**: 중단 없는 순차적 텍스트 토큰 전달. AI가 단어별로 응답을 생성하지만, 새로운 입력을 보내기 전에 완료를 기다려야 합니다. 누군가 실시간으로 메시지를 타이핑하는 것을 보는 것과 같습니다—형성되는 것을 볼 수 있지만 중단할 수는 없습니다.

    - **양방향 스트리밍**: 중단 지원이 있는 완전한 양방향 통신. 양쪽이 동시에 말하고, 듣고, 응답할 수 있는 진정한 대화형 AI입니다. 이것이 대화 중간에 중단하고, 명확히 하고, 주제를 바꿀 수 있는 자연스러운 대화를 가능하게 합니다.

### 실제 응용 사례

양방향 스트리밍은 agent가 인간다운 반응성과 지능으로 작동할 수 있게 하여 agentic AI 애플리케이션을 혁신합니다. 
이러한 애플리케이션들은 스트리밍이 정적인 AI 상호작용을 진정으로 지능적이고 능동적으로 느껴지는 동적이고 agent 주도 경험으로 변환하는 방법을 보여줍니다.

[Shopper's Concierge 데모](https://www.youtube.com/watch?v=LwHPYyw7u6U) 비디오에서 멀티모달 양방향 스트리밍 기능이 더 빠르고 직관적인 쇼핑 경험을 가능하게 하여 전자상거래의 사용자 경험을 크게 개선합니다. 대화형 이해와 빠르고 병렬화된 검색의 결합은 가상 체험과 같은 고급 기능으로 이어져 구매자 신뢰를 높이고 온라인 쇼핑의 마찰을 줄입니다.

<div class="video-grid">
  <div class="video-item">
    <div class="video-container">
      <iframe src="https://www.youtube-nocookie.com/embed/LwHPYyw7u6U?si=xxIEhnKBapzQA6VV" title="Shopper's Concierge" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
    </div>
  </div>
</div>

또한 양방향 스트리밍을 위한 많은 가능한 실제 응용 사례를 생각해볼 수 있습니다:

1. **고객 서비스 및 콜센터**: 이것이 가장 직접적인 응용입니다. 이 기술은 전통적인 챗봇을 훨씬 뛰어넘는 정교한 가상 agent를 만들 수 있습니다.

    - **사용 사례**: 고객이 결함이 있는 제품에 대해 소매 회사의 지원 라인에 전화합니다.
    - **멀티모달리티 (비디오)**: 고객이 "제 커피 머신이 바닥에서 새고 있어요, 보여드릴게요"라고 말할 수 있습니다. 그런 다음 휴대폰 카메라를 사용하여 문제의 라이브 비디오를 스트리밍할 수 있습니다. AI agent는 시각 기능을 사용하여 모델과 특정 고장 지점을 식별할 수 있습니다.
    - **라이브 상호작용 및 중단**: agent가 "좋습니다, Model X 커피 머신에 대한 반품을 처리하고 있습니다"라고 말하면, 고객이 "아니요, 잠깐요, Model Y Pro입니다"라고 중단할 수 있고, agent는 대화를 다시 시작하지 않고 즉시 방향을 수정할 수 있습니다.

2. **현장 서비스 및 기술 지원**: 현장에서 작업하는 기술자들은 실시간 도움을 받기 위해 핸즈프리 음성 활성화 assistant를 사용할 수 있습니다.

    - **사용 사례**: HVAC 기술자가 복잡한 상업용 에어컨 장치를 진단하려고 현장에 있습니다.
    - **멀티모달리티 (비디오 및 음성)**: 스마트 안경을 착용하거나 휴대폰을 사용하는 기술자는 AI agent에게 자신의 시점을 스트리밍할 수 있습니다. "이 압축기에서 이상한 소리가 나는데 식별하고 이 모델의 진단 플로우차트를 가져올 수 있나요?"라고 물을 수 있습니다.
    - **라이브 상호작용**: agent는 기술자를 단계별로 안내할 수 있고, 기술자는 도구에서 손을 떼지 않고도 명확한 질문을 하거나 언제든지 중단할 수 있습니다.

3. **의료 및 원격진료**: agent는 환자 접수, 분류 및 기본 상담을 위한 첫 번째 접점 역할을 할 수 있습니다.

    - **사용 사례**: 환자가 피부 상태에 대한 예비 상담을 위해 제공자의 앱을 사용합니다.
    - **멀티모달리티 (비디오/이미지)**: 환자는 발진의 라이브 비디오나 고해상도 이미지를 안전하게 공유할 수 있습니다. AI는 예비 분석을 수행하고 명확한 질문을 할 수 있습니다.

4. **금융 서비스 및 자산 관리**: agent는 클라이언트에게 안전하고 상호작용적이며 데이터가 풍부한 방식으로 재정을 관리할 수 있는 방법을 제공할 수 있습니다.

    - **사용 사례**: 클라이언트가 투자 포트폴리오를 검토하고 시장 동향에 대해 논의하고 싶어합니다.
    - **멀티모달리티 (화면 공유)**: agent는 차트, 그래프 및 포트폴리오 성과 데이터를 표시하기 위해 화면을 공유할 수 있습니다. 클라이언트는 또한 특정 뉴스 기사를 가리키며 "이 사건이 제 기술 주식에 미칠 잠재적 영향은 무엇인가요?"라고 물을 수 있도록 화면을 공유할 수 있습니다.
    - **라이브 상호작용**: 계정 데이터에 액세스하여 클라이언트의 현재 포트폴리오 할당을 분석합니다. 포트폴리오의 위험 프로필에 대한 잠재적 거래의 영향을 시뮬레이션합니다.

## 1.2 ADK Bidi-streaming 아키텍처 개요 { #adk-bidi-streaming-architecture-overview }

ADK Bidi-streaming 아키텍처는 양방향 AI 대화가 인간 대화만큼 자연스럽게 느껴지도록 합니다. 
이 아키텍처는 낮은 지연 시간과 높은 처리량 통신을 위해 설계된 정교한 파이프라인을 통해 Google의 [Gemini Live API](https://ai.google.dev/gemini-api/docs/live)와 원활하게 통합됩니다.

시스템은 실시간 스트리밍에 필요한 복잡한 오케스트레이션을 처리합니다—여러 동시 데이터 흐름 관리, 중단을 우아하게 처리, 멀티모달 입력을 동시에 처리, 동적 상호작용에 걸쳐 대화 상태를 유지합니다. ADK Bidi-streaming은 이 복잡성을 개발자가 스트리밍 프로토콜이나 AI 모델 통신 패턴의 복잡한 세부사항을 이해할 필요 없이 사용할 수 있는 간단하고 직관적인 API로 추상화합니다.

### 고수준 아키텍처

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
            G2[Gemini Live API]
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

    class C1,T1,L3 external
    class L1,L2,L4,G1,G2 adk
```

| Developer provides: | ADK provides: | Gemini provides: |
|:----------------------------|:------------------|:------------------------------|
| **Web / Mobile**: Frontend applications that users interact with, handling UI/UX, user input capture, and response display<br><br>**[WebSocket](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket) / [SSE](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events) Server**: Real-time communication server (such as [FastAPI](https://fastapi.tiangolo.com/)) that manages client connections, handles streaming protocols, and routes messages between clients and ADK<br><br>**Agent**: Custom AI agent definition with specific instructions, tools, and behavior tailored to your application's needs | **[LiveRequestQueue](https://github.com/google/adk-python/blob/main/src/google/adk/agents/live_request_queue.py)**: Message queue that buffers and sequences incoming user messages (text content, audio blobs, control signals) for orderly processing by the agent<br><br>**[Runner](https://github.com/google/adk-python/blob/main/src/google/adk/runners.py)**: Execution engine that orchestrates agent sessions, manages conversation state, and provides the `run_live()` streaming interface<br><br>**[LLM Flow](https://github.com/google/adk-python/blob/main/src/google/adk/flows/llm_flows/base_llm_flow.py)**: Processing pipeline that handles streaming conversation logic, manages context, and coordinates with language models<br><br>**[GeminiLlmConnection](https://github.com/google/adk-python/blob/main/src/google/adk/models/gemini_llm_connection.py)**: Abstraction layer that bridges ADK's streaming architecture with Gemini Live API, handling protocol translation and connection management | **[Gemini Live API](https://ai.google.dev/gemini-api/docs/live)**: Google's real-time language model service that processes streaming input, generates responses, handles interruptions, supports multimodal content (text, audio, video), and provides advanced AI capabilities like function calling and contextual understanding |

## 1.3 개발 환경 설정 { #setting-up-your-development-environment }

이제 ADK Bidi-streaming 아키텍처와 제공하는 가치를 이해했으니, 실습 경험을 얻을 시간입니다. 이 섹션에서는 이전 섹션에서 설명한 스트리밍 agent와 애플리케이션을 구축하기 시작할 수 있도록 개발 환경을 준비합니다.

이 설정이 끝나면 우리가 논의한 지능형 음성 assistant, 능동적인 고객 지원 agent, 멀티 agent 협업 플랫폼을 만드는 데 필요한 모든 것을 갖게 됩니다. 설정 과정은 간단합니다—ADK가 복잡한 스트리밍 인프라를 처리하므로, 저수준 스트리밍 프로토콜과 씨름하는 대신 agent의 고유한 기능을 구축하는 데 집중할 수 있습니다.

### 설치 단계

#### 1. 가상환경 생성 (권장) { #create-virtual-environment-recommended }

```bash
# 가상환경 생성
python -m venv .venv

# 가상환경 활성화
# macOS/Linux:
source .venv/bin/activate
# Windows CMD:
# .venv\Scripts\activate.bat
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
```

#### 2. ADK 설치 { #install-adk }

프로젝트 루트에 `requirements.txt` 파일을 생성하세요. `google-adk` 라이브러리에는 bidi-streaming 애플리케이션의 웹 서버로 사용할 수 있는 FastAPI와 uvicorn이 포함되어 있습니다.

```txt
google-adk==1.3.0
python-dotenv>=1.0.0
```

모든 의존성을 설치하세요:

```bash
pip install -r requirements.txt
```

#### 3. SSL 인증서 경로 설정 (macOS만) { #set-ssl-certificate-path-macos-only }

```bash
# macOS에서 적절한 SSL 처리를 위해 필요
export SSL_CERT_FILE=$(python -m certifi)
```

#### 4. API 키 설정 { #set-up-api-keys }

agent 실행을 위한 선호하는 플랫폼을 선택하세요:

=== "Google AI Studio"

    1. [Google AI Studio](https://aistudio.google.com/apikey)에서 API 키를 받으세요
    2. 프로젝트 루트에 `.env` 파일을 생성하세요:

    ```env
    GOOGLE_GENAI_USE_VERTEXAI=FALSE
    GOOGLE_API_KEY=your_actual_api_key_here
    ```

=== "Google Cloud Vertex AI"

    1. [Google Cloud 프로젝트](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-gcp)를 설정하세요
    2. [gcloud CLI](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-local)를 설치하고 구성하세요
    3. 인증: `gcloud auth login`
    4. [Vertex AI API 활성화](https://console.cloud.google.com/flows/enableapi?apiid=aiplatform.googleapis.com)
    5. 프로젝트 루트에 `.env` 파일을 생성하세요:

    ```env
    GOOGLE_GENAI_USE_VERTEXAI=TRUE
    GOOGLE_CLOUD_PROJECT=your_actual_project_id
    GOOGLE_CLOUD_LOCATION=us-central1
    ```

#### 5. 환경 설정 스크립트 생성 { #create-environment-setup-script }

설치를 검증할 검증 스크립트를 생성하겠습니다:

```bash
# 디렉토리 구조 생성
mkdir -p src/part1
```

`src/part1/1-3-1_environment_setup.py` 생성:

```python
#!/usr/bin/env python3
"""
Part 1.3.1: 환경 설정 검증
ADK 스트리밍 환경 구성을 검증하는 포괄적인 스크립트입니다.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

def validate_environment():
    """ADK 스트리밍 환경 설정을 검증합니다."""

    print("🔧 ADK Streaming Environment Validation")
    print("=" * 45)

    # 환경 변수 로드
    env_path = Path(__file__).parent.parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        print(f"✓ 환경 파일 로드됨: {env_path}")
    else:
        print(f"❌ 환경 파일을 찾을 수 없음: {env_path}")
        return False

    # Python 버전 확인
    python_version = sys.version_info
    if python_version >= (3, 8):
        print(f"✓ Python 버전: {python_version.major}.{python_version.minor}.{python_version.micro}")
    else:
        print(f"❌ Python 버전 {python_version.major}.{python_version.minor} - 3.8+ 필요")
        return False

    # ADK 설치 테스트
    try:
        import google.adk
        print(f"✓ ADK import 성공")

        # 버전 정보 가져오기 시도
        try:
            from google.adk.version import __version__
            print(f"✓ ADK 버전: {__version__}")
        except:
            print("ℹ️ ADK 버전 정보를 사용할 수 없음")

    except ImportError as e:
        print(f"❌ ADK import 실패: {e}")
        return False

    # 필수 import 확인
    essential_imports = [
        ('google.adk.agents', 'Agent, LiveRequestQueue'),
        ('google.adk.runners', 'InMemoryRunner'),
        ('google.genai.types', 'Content, Part, Blob'),
    ]

    for module, components in essential_imports:
        try:
            __import__(module)
            print(f"✓ Import: {module}")
        except ImportError as e:
            print(f"❌ Import 실패: {module} - {e}")
            return False

    # 환경 변수 검증
    env_checks = [
        ('GOOGLE_GENAI_USE_VERTEXAI', '플랫폼 구성'),
        ('GOOGLE_API_KEY', 'API 인증'),
    ]

    for env_var, description in env_checks:
        value = os.getenv(env_var)
        if value:
            # 보안을 위해 API 키 마스킹
            display_value = value if env_var != 'GOOGLE_API_KEY' else f"{value[:10]}..."
            print(f"✓ {description}: {display_value}")
        else:
            print(f"❌ 누락됨: {env_var} ({description})")
            return False

    # 기본 ADK 기능 테스트
    try:
        from google.adk.agents import LiveRequestQueue
        from google.genai.types import Content, Part

        # 테스트 큐 생성
        queue = LiveRequestQueue()
        test_content = Content(parts=[Part(text="테스트 메시지")])
        queue.send_content(test_content)
        queue.close()

        print("✓ 기본 ADK 기능 테스트 통과")

    except Exception as e:
        print(f"❌ ADK 기능 테스트 실패: {e}")
        return False

    print("\n🎉 환경 검증 성공!")
    print("\n다음 단계:")
    print("• src/agents/에서 스트리밍 agent 구축 시작")
    print("• src/tools/에서 커스텀 도구 생성")
    print("• src/utils/에 유틸리티 함수 추가")
    print("• Part 3 예제로 테스트")

    return True

def main():
    """환경 검증을 실행합니다."""

    try:
        success = validate_environment()
        sys.exit(0 if success else 1)

    except KeyboardInterrupt:
        print("\n\n⚠️ 사용자에 의해 검증이 중단됨")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 예상치 못한 오류: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

### 프로젝트 구조

이제 스트리밍 프로젝트는 다음과 같은 구조를 가져야 합니다:

```text
your-streaming-project/
├── .env                              # 환경 변수 (API 키)
├── requirements.txt                 # Python 의존성
└── src/
    └── part1/
        └── 1-3-1_environment_setup.py  # 환경 검증 스크립트
```

### 실행하기

모든 것이 올바르게 구성되었는지 확인하기 위해 완전한 환경 설정 스크립트를 사용하세요:

```bash
python src/part1/1-3-1_environment_setup.py
```

!!! example "예상 출력"

    검증 스크립트를 실행하면 다음과 유사한 출력을 볼 수 있습니다:

    ```
    🔧 ADK Streaming Environment Validation
    =============================================
    ✓ 환경 파일 로드됨: /path/to/your-streaming-project/.env
    ✓ Python 버전: 3.12.8
    ✓ ADK import 성공
    ✓ ADK 버전: 1.3.0
    ✓ Import: google.adk.agents
    ✓ Import: google.adk.runners
    ✓ Import: google.genai.types
    ✓ 플랫폼 구성: FALSE
    ✓ API 인증: AIzaSyAolZ...
    ✓ 기본 ADK 기능 테스트 통과

    🎉 환경 검증 성공!
    ```

    이 포괄적인 검증 스크립트는 다음을 확인합니다:

    - ADK 설치 및 버전
    - 필수 환경 변수
    - API 키 검증
    - 기본 import 검증

### 다음 단계

환경이 설정되면 핵심 스트리밍 API에 대해 알아볼 준비가 되었습니다. 다음 파트(곧 출시)에서는 다음에 대해 배우게 됩니다:

- **LiveRequestQueue**: 양방향 통신의 핵심
- **run_live() 메서드**: 스트리밍 세션 시작
- **이벤트 처리**: 실시간 응답 처리
- **Gemini Live API**: 직접 통합 패턴
