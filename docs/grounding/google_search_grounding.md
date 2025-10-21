# Understanding Google Search Grounding

## 요약

이 문서는 Agent Development Kit (ADK)의 Google Search Grounding 기능에 대한 포괄적인 가이드입니다. Google Search Grounding은 AI agent가 웹에서 실시간이고 권위 있는 정보에 접근할 수 있게 하는 강력한 기능입니다. 문서에서는 빠른 설정 방법, grounding 아키텍처와 데이터 플로우, 응답 구조 해석 방법, 그리고 검색 결과와 인용을 사용자에게 표시하는 모범 사례에 대해 설명합니다. 또한 실제 코드 예제와 단계별 구현 가이드를 통해 Google Search 기능이 포함된 agent를 구축하는 방법을 보여줍니다.

[Google Search Grounding tool](../tools/built-in-tools.md#google-search)은 Agent Development Kit (ADK)의 강력한 기능으로, AI agent가 웹에서 실시간이고 권위 있는 정보에 접근할 수 있게 합니다. agent를 Google Search에 연결함으로써 신뢰할 수 있는 소스에 뒷받침되는 최신 답변을 사용자에게 제공할 수 있습니다.

이 기능은 날씨 업데이트, 뉴스 이벤트, 주식 가격 또는 모델의 훈련 데이터 컷오프 이후 변경되었을 수 있는 모든 사실과 같이 현재 정보가 필요한 쿼리에 특히 유용합니다. agent가 외부 정보가 필요하다고 판단하면 자동으로 웹 검색을 수행하고 적절한 인용과 함께 결과를 응답에 통합합니다.

## 배울 내용

이 가이드에서 다음을 발견할 수 있습니다:

- **빠른 설정**: 처음부터 Google Search 기능이 있는 agent를 생성하고 실행하는 방법
- **Grounding 아키텍처**: 웹 grounding 뒤의 데이터 플로우와 기술적 프로세스
- **응답 구조**: grounded 응답과 메타데이터를 해석하는 방법
- **모범 사례**: 사용자에게 검색 결과와 인용을 표시하는 가이드라인

### 추가 리소스

추가 리소스로, [Gemini Fullstack Agent Development Kit (ADK) Quickstart](https://github.com/google/adk-samples/tree/main/python/agents/gemini-fullstack)에는 전체 스택 애플리케이션 예제로서 [Google Search grounding의 훌륭한 실제 사용 사례](https://github.com/google/adk-samples/blob/main/python/agents/gemini-fullstack/app/agent.py)가 있습니다.

## Google Search Grounding Quickstart

이 quickstart는 Google Search grounding 기능이 있는 ADK agent를 생성하는 과정을 안내합니다. 이 quickstart는 Python 3.9+와 터미널 접근이 가능한 로컬 IDE (VS Code 또는 PyCharm 등)를 가정합니다.

### 1. 환경 설정 및 ADK 설치 { #set-up-environment-install-adk }

가상 환경 생성 및 활성화:

```bash
# 생성
python -m venv .venv

# 활성화 (각 새로운 터미널마다)
# macOS/Linux: source .venv/bin/activate
# Windows CMD: .venv\Scripts\activate.bat
# Windows PowerShell: .venv\Scripts\Activate.ps1
```

ADK 설치:

```bash
pip install google-adk==1.4.2
```

### 2. Agent 프로젝트 생성 { #create-agent-project }

프로젝트 디렉토리에서 다음 명령어를 실행하세요:

=== "OS X &amp; Linux"
    ```bash
    # 단계 1: agent를 위한 새 디렉토리 생성
    mkdir google_search_agent

    # 단계 2: agent를 위한 __init__.py 생성
    echo "from . import agent" > google_search_agent/__init__.py

    # 단계 3: agent.py (agent 정의)와 .env (Gemini 인증 설정) 생성
    touch google_search_agent/agent.py .env
    ```

=== "Windows"
    ```shell
    # 단계 1: agent를 위한 새 디렉토리 생성
    mkdir google_search_agent

    # 단계 2: agent를 위한 __init__.py 생성
    echo "from . import agent" > google_search_agent/__init__.py

    # 단계 3: agent.py (agent 정의)와 .env (Gemini 인증 설정) 생성
    type nul > google_search_agent\agent.py 
    type nul > google_search_agent\.env
    ```



#### `agent.py` 편집

다음 코드를 `agent.py`에 복사하여 붙여넣으세요:

```python title="google_search_agent/agent.py"
from google.adk.agents import Agent
from google.adk.tools import google_search

root_agent = Agent(
    name="google_search_agent",
    model="gemini-2.5-flash",
    instruction="필요할 때 Google Search를 사용하여 질문에 답하세요. 항상 소스를 인용하세요.",
    description="Google Search 기능이 있는 전문 검색 어시스턴트",
    tools=[google_search]
)
```

이제 다음과 같은 디렉토리 구조를 가지게 됩니다:

```console
my_project/
    google_search_agent/
        __init__.py
        agent.py
    .env
```

### 3. 플랫폼 선택 { #choose-a-platform }

agent를 실행하려면 agent가 Gemini 모델을 호출하는 데 사용할 플랫폼을 선택해야 합니다. Google AI Studio 또는 Vertex AI 중 하나를 선택하세요:

=== "Gemini - Google AI Studio"
    1. [Google AI Studio](https://aistudio.google.com/apikey)에서 API 키를 받으세요.
    2. Python을 사용할 때 **`.env`** 파일을 열고 다음 코드를 복사하여 붙여넣으세요.

        ```env title=".env"
        GOOGLE_GENAI_USE_VERTEXAI=FALSE
        GOOGLE_API_KEY=PASTE_YOUR_ACTUAL_API_KEY_HERE
        ```

    3. `PASTE_YOUR_ACTUAL_API_KEY_HERE`를 실제 `API KEY`로 교체하세요.

=== "Gemini - Google Cloud Vertex AI"
    1. 기존 [Google Cloud](https://cloud.google.com/?e=48754805&hl=en) 계정과 프로젝트가 필요합니다.
        * [Google Cloud 프로젝트 설정](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-gcp)
        * [gcloud CLI 설정](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-local)
        * 터미널에서 `gcloud auth login`을 실행하여 Google Cloud에 인증하세요.
        * [Vertex AI API 활성화](https://console.cloud.google.com/flows/enableapi?apiid=aiplatform.googleapis.com)
    2. Python을 사용할 때 **`.env`** 파일을 열고 다음 코드를 복사하여 붙여넣고 프로젝트 ID와 위치를 업데이트하세요.

        ```env title=".env"
        GOOGLE_GENAI_USE_VERTEXAI=TRUE
        GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
        GOOGLE_CLOUD_LOCATION=LOCATION
        ```

### 4. Agent 실행 { #run-your-agent }

agent와 상호작용하는 여러 방법이 있습니다:

=== "Dev UI (adk web)"
    **dev UI**를 시작하려면 다음 명령어를 실행하세요.

    ```shell
    adk web
    ```
    
    !!!info "Windows 사용자를 위한 참고사항"

        `_make_subprocess_transport NotImplementedError`가 발생하면 대신 `adk web --no-reload`를 사용해보세요.


    **단계 1:** 제공된 URL (보통 `http://localhost:8000` 또는 `http://127.0.0.1:8000`)을 브라우저에서 직접 열어보세요.

    **단계 2.** UI의 왼쪽 상단 모서리에서 드롭다운에서 agent를 선택할 수 있습니다. "google_search_agent"를 선택하세요.

    !!!note "문제 해결"

        드롭다운 메뉴에서 "google_search_agent"가 보이지 않으면 agent 폴더의 **상위 폴더**에서 `adk web`을 실행하고 있는지 확인하세요 (즉, google_search_agent의 상위 폴더).

    **단계 3.** 이제 텍스트박스를 사용하여 agent와 채팅할 수 있습니다.

=== "Terminal (adk run)"

    Weather agent와 채팅하려면 다음 명령어를 실행하세요.

    ```
    adk run google_search_agent
    ```
    종료하려면 Cmd/Ctrl+C를 사용하세요.

### 📝 시도해볼 예제 프롬프트

이러한 질문으로 agent가 실제로 Google Search를 호출하여 최신 날씨와 시간을 가져오는지 확인할 수 있습니다.

* 뉴욕의 날씨는 어떤가요?
* 뉴욕의 시간은 몇 시인가요?
* 파리의 날씨는 어떤가요?
* 파리의 시간은 몇 시인가요?

![adk web으로 agent 시도해보기](../assets/google_search_grd_adk_web.png)

ADK를 사용하여 Google Search agent를 성공적으로 생성하고 상호작용했습니다!

## Google Search로 grounding이 작동하는 방식

Grounding은 agent를 웹의 실시간 정보에 연결하여 더 정확하고 최신의 응답을 생성할 수 있게 하는 프로세스입니다. 사용자의 프롬프트가 모델이 훈련받지 않은 정보나 시간에 민감한 정보를 요구할 때, agent의 기본 Large Language Model은 관련 사실을 찾기 위해 google\_search tool을 호출하도록 지능적으로 결정합니다.

### **데이터 플로우 다이어그램**

이 다이어그램은 사용자 쿼리가 grounded 응답으로 이어지는 단계별 프로세스를 보여줍니다.

![](../assets/google_search_grd_dataflow.png)

### **상세 설명**

grounding agent는 다이어그램에 설명된 데이터 플로우를 사용하여 외부 정보를 검색하고 처리하여 사용자에게 제시되는 최종 답변에 통합합니다.

1. **사용자 쿼리**: 최종 사용자가 질문을 하거나 명령을 내려 agent와 상호작용합니다.
2. **ADK 오케스트레이션**: Agent Development Kit이 agent의 동작을 오케스트레이션하고 사용자의 메시지를 agent의 핵심으로 전달합니다.
3. **LLM 분석 및 Tool 호출**: agent의 LLM (예: Gemini 모델)이 프롬프트를 분석합니다. 외부의 최신 정보가 필요하다고 판단하면 google\_search tool을 호출하여 grounding 메커니즘을 트리거합니다. 이는 최근 뉴스, 날씨 또는 모델의 훈련 데이터에 없는 사실에 대한 쿼리에 답하는 데 이상적입니다.
4. **Grounding 서비스 상호작용**: google\_search tool이 Google Search Index에 하나 이상의 쿼리를 공식화하고 전송하는 내부 grounding 서비스와 상호작용합니다.
5. **컨텍스트 주입**: grounding 서비스가 관련 웹 페이지와 스니펫을 검색합니다. 그런 다음 최종 응답이 생성되기 전에 이러한 검색 결과를 모델의 컨텍스트에 통합합니다. 이 중요한 단계는 모델이 사실적이고 실시간 데이터에 대해 "추론"할 수 있게 합니다.
6. **Grounded 응답 생성**: 이제 새로운 검색 결과로 정보를 얻은 LLM이 검색된 정보를 통합한 응답을 생성합니다.
7. **소스와 함께 응답 제시**: ADK가 필요한 소스 URL과 groundingMetadata를 포함한 최종 grounded 응답을 받아 인용과 함께 사용자에게 제시합니다. 이를 통해 최종 사용자가 정보를 검증하고 agent의 답변에 대한 신뢰를 구축할 수 있습니다.

### Google Search 응답으로 grounding 이해하기

agent가 Google Search를 사용하여 응답을 grounding할 때, 최종 텍스트 답변뿐만 아니라 그 답변을 생성하는 데 사용한 소스도 포함하는 상세한 정보 세트를 반환합니다. 이 메타데이터는 응답을 검증하고 원본 소스에 대한 인용을 제공하는 데 중요합니다.

#### **Grounded 응답의 예제**

다음은 grounded 쿼리 후 모델이 반환한 content 객체의 예제입니다.

**최종 답변 텍스트:**

```
"Yes, Inter Miami won their last game in the FIFA Club World Cup. They defeated FC Porto 2-1 in their second group stage match. Their first game in the tournament was a 0-0 draw against Al Ahly FC. Inter Miami is scheduled to play their third group stage match against Palmeiras on Monday, June 23, 2025."
```

**Grounding 메타데이터 스니펫:**

```json
"groundingMetadata": {
  "groundingChunks": [
    { "web": { "title": "mlssoccer.com", "uri": "..." } },
    { "web": { "title": "intermiamicf.com", "uri": "..." } },
    { "web": { "title": "mlssoccer.com", "uri": "..." } }
  ],
  "groundingSupports": [
    {
      "groundingChunkIndices": [0, 1],
      "segment": {
        "startIndex": 65,
        "endIndex": 126,
        "text": "They defeated FC Porto 2-1 in their second group stage match."
      }
    },
    {
      "groundingChunkIndices": [1],
      "segment": {
        "startIndex": 127,
        "endIndex": 196,
        "text": "Their first game in the tournament was a 0-0 draw against Al Ahly FC."
      }
    },
    {
      "groundingChunkIndices": [0, 2],
      "segment": {
        "startIndex": 197,
        "endIndex": 303,
        "text": "Inter Miami is scheduled to play their third group stage match against Palmeiras on Monday, June 23, 2025."
      }
    }
  ],
  "searchEntryPoint": { ... }
}

```

#### **응답 해석 방법**

메타데이터는 모델이 생성한 텍스트와 이를 뒷받침하는 소스 간의 연결을 제공합니다. 다음은 단계별 분석입니다:

1. **groundingChunks**: 모델이 참조한 웹 페이지 목록입니다. 각 청크는 웹페이지의 제목과 소스에 연결되는 uri를 포함합니다.
2. **groundingSupports**: 이 목록은 최종 답변의 특정 문장을 groundingChunks로 다시 연결합니다.
   * **segment**: 이 객체는 startIndex, endIndex 및 텍스트 자체로 정의된 최종 텍스트 답변의 특정 부분을 식별합니다.
   * **groundingChunkIndices**: 이 배열은 groundingChunks에 나열된 소스에 해당하는 인덱스 번호를 포함합니다. 예를 들어, "They defeated FC Porto 2-1..." 문장은 인덱스 0과 1의 groundingChunks (둘 다 mlssoccer.com과 intermiamicf.com에서)의 정보로 뒷받침됩니다.

### Google Search로 grounding 응답 표시 방법

grounding 사용의 중요한 부분은 인용과 검색 제안을 포함한 정보를 최종 사용자에게 올바르게 표시하는 것입니다. 이는 신뢰를 구축하고 사용자가 정보를 검증할 수 있게 합니다.

![Google Search의 응답](../assets/google_search_grd_resp.png)

#### **검색 제안 표시**

`groundingMetadata`의 `searchEntryPoint` 객체에는 검색 쿼리 제안을 표시하기 위한 사전 포맷된 HTML이 포함되어 있습니다. 예제 이미지에서 볼 수 있듯이, 이는 일반적으로 사용자가 관련 주제를 탐색할 수 있게 하는 클릭 가능한 칩으로 렌더링됩니다.

**searchEntryPoint에서 렌더링된 HTML:** 메타데이터는 검색 제안 바를 렌더링하는 데 필요한 HTML과 CSS를 제공하며, 여기에는 Google 로고와 "When is the next FIFA Club World Cup" 및 "Inter Miami FIFA Club World Cup history"와 같은 관련 쿼리에 대한 칩이 포함됩니다. 이 HTML을 애플리케이션의 프론트엔드에 직접 통합하면 의도한 대로 제안이 표시됩니다.

자세한 정보는 Vertex AI 문서의 [Google Search Suggestions 사용](https://cloud.google.com/vertex-ai/generative-ai/docs/grounding/grounding-search-suggestions)을 참조하세요.

## 요약

Google Search Grounding은 AI agent를 정적 지식 저장소에서 실시간이고 정확한 정보를 제공할 수 있는 동적이고 웹에 연결된 어시스턴트로 변환합니다. 이 기능을 ADK agent에 통합함으로써 다음과 같은 기능을 활성화할 수 있습니다:

- 훈련 데이터를 넘어서는 현재 정보에 접근
- 투명성과 신뢰를 위한 소스 인용 제공
- 검증 가능한 사실과 함께 포괄적인 답변 제공
- 관련 검색 제안으로 사용자 경험 향상

grounding 프로세스는 사용자 쿼리를 Google의 방대한 검색 인덱스에 원활하게 연결하여 대화 흐름을 유지하면서 최신 컨텍스트로 응답을 풍부하게 만듭니다. grounded 응답의 적절한 구현과 표시를 통해 agent는 정보 발견과 의사결정을 위한 강력한 도구가 됩니다.
