# Understanding Vertex AI Search Grounding

## 요약

이 문서는 Agent Development Kit (ADK)의 Vertex AI Search Grounding 기능에 대한 포괄적인 가이드입니다. Vertex AI Search Grounding은 AI agent가 조직의 개인 기업 문서와 데이터 저장소에서 정보에 접근할 수 있게 하는 강력한 기능입니다. 문서에서는 빠른 설정 방법, 기업 문서 grounding의 아키텍처와 데이터 플로우, 응답 구조 해석 방법, 그리고 사용자에게 인용과 문서 참조를 표시하는 모범 사례에 대해 설명합니다. 또한 실제 코드 예제와 단계별 구현 가이드를 통해 Vertex AI Search 기능이 포함된 agent를 구축하는 방법을 보여줍니다.

[Vertex AI Search Grounding tool](../tools/built-in-tools.md#vertex-ai-search)은 Agent Development Kit (ADK)의 강력한 기능으로, AI agent가 개인 기업 문서와 데이터 저장소에서 정보에 접근할 수 있게 합니다. agent를 인덱싱된 기업 콘텐츠에 연결함으로써 조직의 지식 기반에 근거한 답변을 사용자에게 제공할 수 있습니다.

이 기능은 내부 문서, 정책, 연구 논문 또는 [Vertex AI Search](https://cloud.google.com/enterprise-search) 데이터 저장소에 인덱싱된 모든 독점 콘텐츠에서 정보가 필요한 기업별 쿼리에 특히 유용합니다. agent가 지식 기반의 정보가 필요하다고 판단하면 자동으로 인덱싱된 문서를 검색하고 적절한 인용과 함께 결과를 응답에 통합합니다.

## 배울 내용

이 가이드에서 다음을 발견할 수 있습니다:

- **빠른 설정**: 처음부터 Vertex AI Search 기능이 있는 agent를 생성하고 실행하는 방법
- **Grounding 아키텍처**: 기업 문서 grounding 뒤의 데이터 플로우와 기술적 프로세스
- **응답 구조**: grounded 응답과 메타데이터를 해석하는 방법
- **모범 사례**: 사용자에게 인용과 문서 참조를 표시하는 가이드라인

## Vertex AI Search Grounding Quickstart

이 quickstart는 Vertex AI Search grounding 기능이 있는 ADK agent를 생성하는 과정을 안내합니다. 이 quickstart는 Python 3.9+와 터미널 접근이 가능한 로컬 IDE (VS Code 또는 PyCharm 등)를 가정합니다.

### 1. Vertex AI Search 준비 { #prepare-vertex-ai-search }

이미 Vertex AI Search Data Store와 Data Store ID가 있다면 이 섹션을 건너뛸 수 있습니다. 그렇지 않다면 `Unstructured data` 탭을 선택하여 [Get started with custom search](https://cloud.google.com/generative-ai-app-builder/docs/try-enterprise-search#unstructured-data)의 [Create a data store](https://cloud.google.com/generative-ai-app-builder/docs/try-enterprise-search#create_a_data_store) 끝까지 지시사항을 따르세요. 이 지시사항을 통해 [Alphabet investor site](https://abc.xyz/)의 수익 보고서 PDF로 샘플 Data Store를 구축할 수 있습니다.

Create a data store 섹션을 완료한 후 [Data Stores](https://console.cloud.google.com/gen-app-builder/data-stores/)를 열고 생성한 데이터 저장소를 선택하여 `Data store ID`를 찾으세요:

![Vertex AI Search Data Store](../assets/vertex_ai_search_grd_data_store.png)

나중에 사용할 것이므로 이 `Data store ID`를 기록해 두세요.

### 2. 환경 설정 및 ADK 설치 { #set-up-environment-install-adk }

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
pip install google-adk==1.5.0
```

### 3. Agent 프로젝트 생성 { #create-agent-project }

프로젝트 디렉토리에서 다음 명령어를 실행하세요:

=== "OS X &amp; Linux"
    ```bash
    # 단계 1: agent를 위한 새 디렉토리 생성
    mkdir vertex_search_agent

    # 단계 2: agent를 위한 __init__.py 생성
    echo "from . import agent" > vertex_search_agent/__init__.py

    # 단계 3: agent.py (agent 정의)와 .env (인증 설정) 생성
    touch vertex_search_agent/agent.py .env
    ```

=== "Windows"
    ```shell
    # 단계 1: agent를 위한 새 디렉토리 생성
    mkdir vertex_search_agent

    # 단계 2: agent를 위한 __init__.py 생성
    echo "from . import agent" > vertex_search_agent/__init__.py

    # 단계 3: agent.py (agent 정의)와 .env (인증 설정) 생성
    type nul > vertex_search_agent\agent.py 
    type nul > google_search_agent\.env
    ```

#### `agent.py` 편집

다음 코드를 `agent.py`에 복사하여 붙여넣고, `Configuration` 부분의 `YOUR_PROJECT_ID`와 `YOUR_DATASTORE_ID`를 각각 프로젝트 ID와 Data Store ID로 교체하세요:

```python title="vertex_search_agent/agent.py"
from google.adk.agents import Agent
from google.adk.tools import VertexAiSearchTool

# 설정
DATASTORE_ID = "projects/YOUR_PROJECT_ID/locations/global/collections/default_collection/dataStores/YOUR_DATASTORE_ID"

root_agent = Agent(
    name="vertex_search_agent",
    model="gemini-2.5-flash",
    instruction="내부 문서에서 정보를 찾기 위해 Vertex AI Search를 사용하여 질문에 답하세요. 가능할 때 항상 소스를 인용하세요.",
    description="Vertex AI Search 기능이 있는 기업 문서 검색 어시스턴트",
    tools=[VertexAiSearchTool(data_store_id=DATASTORE_ID)]
)
```

이제 다음과 같은 디렉토리 구조를 가지게 됩니다:

```console
my_project/
    vertex_search_agent/
        __init__.py
        agent.py
    .env
```

### 4. 인증 설정 { #authentication-setup }

**참고: Vertex AI Search는 Google Cloud Platform (Vertex AI) 인증이 필요합니다. 이 tool에는 Google AI Studio가 지원되지 않습니다.**

  * [gcloud CLI 설정](https://cloud.google.com/vertex-ai/generative-ai/docs/start/quickstarts/quickstart-multimodal#setup-local)
  * 터미널에서 `gcloud auth login`을 실행하여 Google Cloud에 인증하세요.
  * **`.env`** 파일을 열고 다음 코드를 복사하여 붙여넣고 프로젝트 ID와 위치를 업데이트하세요.

    ```env title=".env"
    GOOGLE_GENAI_USE_VERTEXAI=TRUE
    GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
    GOOGLE_CLOUD_LOCATION=LOCATION
    ```


### 5. Agent 실행 { #run-your-agent }

agent와 상호작용하는 여러 방법이 있습니다:

=== "Dev UI (adk web)"
    **dev UI**를 시작하려면 다음 명령어를 실행하세요.

    ```shell
    adk web
    ```
    
    !!!info "Windows 사용자를 위한 참고사항"

        `_make_subprocess_transport NotImplementedError`가 발생하면 대신 `adk web --no-reload`를 사용해보세요.


    **단계 1:** 제공된 URL (보통 `http://localhost:8000` 또는 `http://127.0.0.1:8000`)을 브라우저에서 직접 열어보세요.

    **단계 2.** UI의 왼쪽 상단 모서리에서 드롭다운에서 agent를 선택할 수 있습니다. "vertex_search_agent"를 선택하세요.

    !!!note "문제 해결"

        드롭다운 메뉴에서 "vertex_search_agent"가 보이지 않으면 agent 폴더의 **상위 폴더**에서 `adk web`을 실행하고 있는지 확인하세요 (즉, vertex_search_agent의 상위 폴더).

    **단계 3.** 이제 텍스트박스를 사용하여 agent와 채팅할 수 있습니다.

=== "Terminal (adk run)"

    Vertex AI Search agent와 채팅하려면 다음 명령어를 실행하세요.

    ```
    adk run vertex_search_agent
    ```
    종료하려면 Cmd/Ctrl+C를 사용하세요.

### 📝 시도해볼 예제 프롬프트

이러한 질문으로 agent가 실제로 Vertex AI Search를 호출하여 Alphabet 보고서에서 정보를 가져오는지 확인할 수 있습니다:

* Google Cloud의 2022년 1분기 수익은 얼마인가요?
* YouTube는 어떤가요?

![Vertex AI Search Grounding 데이터 플로우](../assets/vertex_ai_search_grd_adk_web.png)

ADK를 사용하여 Vertex AI Search agent를 성공적으로 생성하고 상호작용했습니다!

## Vertex AI Search로 grounding이 작동하는 방식

Vertex AI Search로 grounding은 agent를 조직의 인덱싱된 문서와 데이터에 연결하여 개인 기업 콘텐츠를 기반으로 정확한 응답을 생성할 수 있게 하는 프로세스입니다. 사용자의 프롬프트가 내부 지식 기반의 정보를 요구할 때, agent의 기본 LLM은 인덱싱된 문서에서 관련 사실을 찾기 위해 `VertexAiSearchTool`을 호출하도록 지능적으로 결정합니다.

### **데이터 플로우 다이어그램**

이 다이어그램은 사용자 쿼리가 grounded 응답으로 이어지는 단계별 프로세스를 보여줍니다.

![Vertex AI Search Grounding 데이터 플로우](../assets/vertex_ai_search_grd_dataflow.png)

### **상세 설명**

grounding agent는 다이어그램에 설명된 데이터 플로우를 사용하여 기업 정보를 검색하고 처리하여 사용자에게 제시되는 최종 답변에 통합합니다.

1. **사용자 쿼리**: 최종 사용자가 내부 문서나 기업 데이터에 대해 질문하여 agent와 상호작용합니다.

2. **ADK 오케스트레이션**: Agent Development Kit이 agent의 동작을 오케스트레이션하고 사용자의 메시지를 agent의 핵심으로 전달합니다.

3. **LLM 분석 및 Tool 호출**: agent의 LLM (예: Gemini 모델)이 프롬프트를 분석합니다. 인덱싱된 문서의 정보가 필요하다고 판단하면 VertexAiSearchTool을 호출하여 grounding 메커니즘을 트리거합니다. 이는 회사 정책, 기술 문서 또는 독점 연구에 대한 쿼리에 답하는 데 이상적입니다.

4. **Vertex AI Search 서비스 상호작용**: VertexAiSearchTool이 인덱싱된 기업 문서를 포함하는 구성된 Vertex AI Search 데이터 저장소와 상호작용합니다. 서비스는 개인 콘텐츠에 대해 검색 쿼리를 공식화하고 실행합니다.

5. **문서 검색 및 순위**: Vertex AI Search는 의미적 유사성과 관련성 점수를 기반으로 데이터 저장소에서 가장 관련성 높은 문서 청크를 검색하고 순위를 매깁니다.

6. **컨텍스트 주입**: 검색 서비스가 최종 응답이 생성되기 전에 검색된 문서 스니펫을 모델의 컨텍스트에 통합합니다. 이 중요한 단계는 모델이 조직의 사실적 데이터에 대해 "추론"할 수 있게 합니다.

7. **Grounded 응답 생성**: 이제 관련 기업 콘텐츠로 정보를 얻은 LLM이 문서에서 검색된 정보를 통합한 응답을 생성합니다.

8. **소스와 함께 응답 제시**: ADK가 필요한 소스 문서 참조와 groundingMetadata를 포함한 최종 grounded 응답을 받아 인용과 함께 사용자에게 제시합니다. 이를 통해 최종 사용자가 기업 소스에 대해 정보를 검증할 수 있습니다.

## Vertex AI Search 응답으로 grounding 이해하기

agent가 Vertex AI Search를 사용하여 응답을 grounding할 때, 최종 텍스트 답변과 그 답변을 생성하는 데 사용된 문서에 대한 메타데이터를 포함하는 상세한 정보를 반환합니다. 이 메타데이터는 응답을 검증하고 기업 소스에 대한 인용을 제공하는 데 중요합니다.

### Grounded 응답의 예제

다음은 기업 문서에 대한 grounded 쿼리 후 모델이 반환한 content 객체의 예제입니다.

**최종 답변 텍스트:**

```
"Developing models for a medical scribe presents several significant challenges, primarily due to the complex nature of medical documentation, the sensitive data involved, and the demanding requirements of clinical workflows. Key challenges include: **Accuracy and Reliability:** Medical documentation requires extremely high levels of accuracy, as errors can lead to misdiagnoses, incorrect treatments, and legal repercussions. Ensuring that AI models can reliably capture nuanced medical language, distinguish between subjective and objective information, and accurately transcribe physician-patient interactions is a major hurdle. **Natural Language Understanding (NLU) and Speech Recognition:** Medical conversations are often rapid, involve highly specialized jargon, acronyms, and abbreviations, and can be spoken by individuals with diverse accents or speech patterns... [response continues with detailed analysis of privacy, integration, and technical challenges]"
```

**Grounding 메타데이터 스니펫:**

이것은 받게 될 grounding 메타데이터입니다. `adk web`에서는 `Response` 탭에서 이를 찾을 수 있습니다:

```json
{
  "groundingMetadata": {
    "groundingChunks": [
      {
        "document": {
          "title": "AI in Medical Scribing: Technical Challenges",
          "uri": "projects/your-project/locations/global/dataStores/your-datastore-id/documents/doc-medical-scribe-ai-tech-challenges",
          "id": "doc-medical-scribe-ai-tech-challenges"
        }
      },
      {
        "document": {
          "title": "Regulatory and Ethical Hurdles for AI in Healthcare",
          "uri": "projects/your-project/locations/global/dataStores/your-datastore-id/documents/doc-ai-healthcare-ethics",
          "id": "doc-ai-healthcare-ethics"
        }
      }
      // ... 추가 문서들
    ],
    "groundingSupports": [
      {
        "groundingChunkIndices": [0, 1],
        "segment": {
          "endIndex": 637,
          "startIndex": 433,
          "text": "Ensuring that AI models can reliably capture nuanced medical language..."
        }
      }
      // ... 텍스트 세그먼트를 소스 문서에 연결하는 추가 지원들
    ],
    "retrievalQueries": [
      "challenges in natural language processing medical domain",
      "AI medical scribe challenges",
      "difficulties in developing AI for medical scribes"
      // ... 실행된 추가 검색 쿼리들
    ]
  }
}
```

### 응답 해석 방법

메타데이터는 모델이 생성한 텍스트와 이를 뒷받침하는 기업 문서 간의 연결을 제공합니다. 다음은 단계별 분석입니다:

- **groundingChunks**: 모델이 참조한 기업 문서 목록입니다. 각 청크는 문서 제목, uri (문서 경로), id를 포함합니다.

- **groundingSupports**: 이 목록은 최종 답변의 특정 문장을 `groundingChunks`로 다시 연결합니다.

- **segment**: 이 객체는 `startIndex`, `endIndex` 및 `text` 자체로 정의된 최종 텍스트 답변의 특정 부분을 식별합니다.

- **groundingChunkIndices**: 이 배열은 `groundingChunks`에 나열된 소스에 해당하는 인덱스 번호를 포함합니다. 예를 들어, "HIPAA compliance"에 대한 텍스트는 인덱스 1의 `groundingChunks` ( "Regulatory and Ethical Hurdles" 문서)의 정보로 뒷받침됩니다.

- **retrievalQueries**: 이 배열은 관련 정보를 찾기 위해 데이터 저장소에 대해 실행된 특정 검색 쿼리를 보여줍니다.

## Vertex AI Search로 grounding 응답 표시 방법

Google Search grounding과 달리, Vertex AI Search grounding은 특정 표시 구성 요소가 필요하지 않습니다. 그러나 인용과 문서 참조를 표시하면 신뢰를 구축하고 사용자가 조직의 권위 있는 소스에 대해 정보를 검증할 수 있게 합니다.

### 선택적 인용 표시

grounding 메타데이터가 제공되므로 애플리케이션 요구사항에 따라 인용 표시를 구현할 수 있습니다:

**간단한 텍스트 표시 (최소 구현):**

```python
for event in events:
    if event.is_final_response():
        print(event.content.parts[0].text)
        
        # 선택사항: 소스 개수 표시
        if event.grounding_metadata:
            print(f"\n{len(event.grounding_metadata.grounding_chunks)}개 문서를 기반으로 함")
```

**향상된 인용 표시 (선택사항):** 각 문장을 뒷받침하는 문서를 보여주는 대화형 인용을 구현할 수 있습니다. grounding 메타데이터는 텍스트 세그먼트를 소스 문서에 매핑하는 데 필요한 모든 정보를 제공합니다.

### 구현 고려사항

Vertex AI Search grounding 표시를 구현할 때:

1. **문서 접근**: 참조된 문서에 대한 사용자 권한을 확인하세요
2. **간단한 통합**: 기본 텍스트 출력은 추가 표시 로직이 필요하지 않습니다
3. **선택적 향상**: 사용 사례가 소스 인용으로 이익을 얻는 경우에만 인용을 추가하세요
4. **문서 링크**: 필요할 때 문서 URI를 접근 가능한 내부 링크로 변환하세요
5. **검색 쿼리**: retrievalQueries 배열은 데이터 저장소에 대해 수행된 검색을 보여줍니다

## 요약

Vertex AI Search Grounding은 AI agent를 범용 어시스턴트에서 조직의 개인 문서에서 정확하고 소스가 인용된 정보를 제공할 수 있는 기업별 지식 시스템으로 변환합니다. 이 기능을 ADK agent에 통합함으로써 다음과 같은 기능을 활성화할 수 있습니다:

- 인덱싱된 문서 저장소에서 독점 정보에 접근
- 투명성과 신뢰를 위한 소스 인용 제공
- 검증 가능한 기업 사실과 함께 포괄적인 답변 제공
- Google Cloud 환경 내에서 데이터 프라이버시 유지

grounding 프로세스는 사용자 쿼리를 조직의 지식 기반에 원활하게 연결하여 대화 흐름을 유지하면서 개인 문서의 관련 컨텍스트로 응답을 풍부하게 만듭니다. 적절한 구현을 통해 agent는 기업 정보 발견과 의사결정을 위한 강력한 도구가 됩니다.
