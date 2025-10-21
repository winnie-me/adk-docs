# ADK와 함께 다양한 모델 사용하기

## 요약

이 문서는 ADK에서 다양한 Large Language Model(LLM)을 통합하는 방법에 대해 설명합니다. ADK는 유연성을 위해 설계되어 다양한 LLM을 Agent에 통합할 수 있습니다.

주요 통합 방법:
- **Direct String/Registry**: Google Cloud와 긴밀하게 통합된 모델(Gemini, Vertex AI)에 대해 모델 이름을 직접 제공
- **Wrapper Classes**: Google 생태계 외부 모델이나 특정 클라이언트 구성이 필요한 모델에 대해 래퍼 클래스 사용

지원되는 모델 유형:
- **Google Gemini**: Google AI Studio 또는 Vertex AI를 통한 접근
- **Anthropic Claude**: Java에서 직접 API 또는 Vertex AI 백엔드 지원
- **LiteLLM**: OpenAI, Anthropic, Cohere 등 다양한 제공업체의 모델 지원
- **로컬/자체 호스팅**: Ollama, vLLM 등을 통한 오픈소스 모델
- **Vertex AI**: Model Garden 배포, 파인튜닝 모델, 서드파티 모델

---

!!! Note
    Java ADK는 현재 Gemini와 Anthropic 모델을 지원합니다. 더 많은 모델 지원이 곧 제공될 예정입니다.

Agent Development Kit (ADK)는 유연성을 위해 설계되어 다양한 Large Language Model(LLM)을 Agent에 통합할 수 있습니다. Google Gemini 모델 설정은 [기초 모델 설정](../get-started/installation.md) 가이드에서 다루지만, 이 페이지는 Gemini를 효과적으로 활용하고 외부에서 호스팅되거나 로컬에서 실행되는 다른 인기 모델을 포함한 모델을 통합하는 방법을 자세히 설명합니다.

ADK는 모델 통합을 위해 주로 두 가지 메커니즘을 사용합니다:

1. **Direct String / Registry:** Google Cloud와 긴밀하게 통합된 모델(Google AI Studio 또는 Vertex AI를 통해 액세스되는 Gemini 모델과 같은)이나 Vertex AI 엔드포인트에서 호스팅되는 모델의 경우. 일반적으로 모델 이름이나 엔드포인트 리소스 문자열을 `LlmAgent`에 직접 제공합니다. ADK의 내부 레지스트리가 이 문자열을 적절한 백엔드 클라이언트로 해결하며, 종종 `google-genai` 라이브러리를 활용합니다.
2. **Wrapper Classes:** 더 넓은 호환성을 위해, 특히 Google 생태계 외부의 모델이나 특정 클라이언트 구성이 필요한 모델(LiteLLM을 통해 액세스되는 모델과 같은)의 경우. 특정 래퍼 클래스(예: `LiteLlm`)를 인스턴스화하고 이 객체를 `LlmAgent`의 `model` 매개변수로 전달합니다.

다음 섹션들은 필요에 따라 이러한 방법을 사용하는 방법을 안내합니다.

## Google Gemini 모델 사용하기

이 섹션은 빠른 개발을 위한 Google AI Studio 또는 엔터프라이즈 애플리케이션을 위한 Google Cloud Vertex AI를 통해 Google의 Gemini 모델로 인증하는 방법을 다룹니다. 이는 ADK 내에서 Google의 플래그십 모델을 사용하는 가장 직접적인 방법입니다.

**통합 방법:** 아래 방법 중 하나를 사용하여 인증하면 모델의 식별자 문자열을 `LlmAgent`의 `model` 매개변수에 직접 전달할 수 있습니다.


!!!tip 

    Gemini 모델에 대해 ADK에서 내부적으로 사용하는 `google-genai` 라이브러리는 Google AI Studio 또는 Vertex AI를 통해 연결할 수 있습니다.

    **음성/비디오 스트리밍을 위한 모델 지원**

    ADK에서 음성/비디오 스트리밍을 사용하려면 Gemini Live API를 지원하는 Gemini 모델을 사용해야 합니다. Gemini Live API를 지원하는 **모델 ID**는 다음 문서에서 찾을 수 있습니다:

    - [Google AI Studio: Gemini Live API](https://ai.google.dev/gemini-api/docs/models#live-api)
    - [Vertex AI: Gemini Live API](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api)

### Google AI Studio

이는 가장 간단한 방법이며 빠르게 시작하기에 권장됩니다.

*   **인증 방법:** API Key
*   **설정:**
    1.  **API 키 받기:** [Google AI Studio](https://aistudio.google.com/apikey)에서 키를 받습니다.
    2.  **환경 변수 설정:** 프로젝트의 루트 디렉토리에 `.env` 파일(Python) 또는 `.properties` 파일(Java)을 생성하고 다음 줄들을 추가합니다. ADK가 이 파일을 자동으로 로드합니다.

        ```shell
        export GOOGLE_API_KEY="YOUR_GOOGLE_API_KEY"
        export GOOGLE_GENAI_USE_VERTEXAI=FALSE
        ```

        (또는)
        
        모델 초기화 중에 `Client`를 통해 이러한 변수들을 전달합니다(아래 예제 참조).

* **모델:** [Google AI for Developers 사이트](https://ai.google.dev/gemini-api/docs/models)에서 사용 가능한 모든 모델을 찾을 수 있습니다.

### Google Cloud Vertex AI

확장 가능하고 프로덕션 지향적인 사용 사례의 경우 Vertex AI가 권장 플랫폼입니다. Vertex AI의 Gemini는 엔터프라이즈급 기능, 보안 및 컴플라이언스 제어를 지원합니다. 개발 환경과 사용 사례에 따라 *아래 방법 중 하나를 선택하여 인증하세요*.

**전제 조건:** [Vertex AI가 활성화된](https://console.cloud.google.com/apis/enableflow;apiid=aiplatform.googleapis.com) Google Cloud Project.

### **방법 A: 사용자 자격 증명 (로컬 개발용)**

1.  **gcloud CLI 설치:** 공식 [설치 지침](https://cloud.google.com/sdk/docs/install)을 따릅니다.
2.  **ADC를 사용하여 로그인:** 이 명령은 로컬 개발을 위해 사용자 계정을 인증하기 위해 브라우저를 엽니다.
    ```bash
    gcloud auth application-default login
    ```
3.  **환경 변수 설정:**
    ```shell
    export GOOGLE_CLOUD_PROJECT="YOUR_PROJECT_ID"
    export GOOGLE_CLOUD_LOCATION="YOUR_VERTEX_AI_LOCATION" # 예: us-central1
    ```     
    
    라이브러리가 Vertex AI를 사용하도록 명시적으로 알립니다:

    ```shell
    export GOOGLE_GENAI_USE_VERTEXAI=TRUE
    ```

4. **모델:** [Vertex AI 문서](https://cloud.google.com/vertex-ai/generative-ai/docs/learn/models)에서 사용 가능한 모델 ID를 찾습니다.

### **방법 B: Vertex AI Express Mode**
[Vertex AI Express Mode](https://cloud.google.com/vertex-ai/generative-ai/docs/start/express-mode/overview)는 빠른 프로토타이핑을 위한 간소화된 API 키 기반 설정을 제공합니다.

1.  **Express Mode에 가입**하여 API 키를 받습니다.
2.  **환경 변수 설정:**
    ```shell
    export GOOGLE_API_KEY="PASTE_YOUR_EXPRESS_MODE_API_KEY_HERE"
    export GOOGLE_GENAI_USE_VERTEXAI=TRUE
    ```

### **방법 C: 서비스 계정 (프로덕션 및 자동화용)**

배포된 애플리케이션의 경우 서비스 계정이 표준 방법입니다.

1.  [**서비스 계정 생성**](https://cloud.google.com/iam/docs/service-accounts-create#console)하고 `Vertex AI User` 역할을 부여합니다.
2.  **애플리케이션에 자격 증명 제공:**
    *   **Google Cloud에서:** Cloud Run, GKE, VM 또는 기타 Google Cloud 서비스에서 Agent를 실행하는 경우 환경이 자동으로 서비스 계정 자격 증명을 제공할 수 있습니다. 키 파일을 생성할 필요가 없습니다.
    *   **다른 곳에서:** [서비스 계정 키 파일](https://cloud.google.com/iam/docs/keys-create-delete#console)을 생성하고 환경 변수로 가리킵니다:
        ```bash
        export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/keyfile.json"
        ```
    키 파일 대신 Workload Identity를 사용하여 서비스 계정을 인증할 수도 있습니다. 하지만 이는 이 가이드의 범위를 벗어납니다.

**Example:**

=== "Python"

    ```python
    from google.adk.agents import LlmAgent
    
    # --- Example using a stable Gemini Flash model ---
    agent_gemini_flash = LlmAgent(
        # Use the latest stable Flash model identifier
        model="gemini-2.0-flash",
        name="gemini_flash_agent",
        instruction="You are a fast and helpful Gemini assistant.",
        # ... other agent parameters
    )
    
    # --- Example using a powerful Gemini Pro model ---
    # Note: Always check the official Gemini documentation for the latest model names,
    # including specific preview versions if needed. Preview models might have
    # different availability or quota limitations.
    agent_gemini_pro = LlmAgent(
        # Use the latest generally available Pro model identifier
        model="gemini-2.5-pro-preview-03-25",
        name="gemini_pro_agent",
        instruction="You are a powerful and knowledgeable Gemini assistant.",
        # ... other agent parameters
    )
    ```

=== "Java"

    ```java
    // --- Example #1: using a stable Gemini Flash model with ENV variables---
    LlmAgent agentGeminiFlash =
        LlmAgent.builder()
            // Use the latest stable Flash model identifier
            .model("gemini-2.0-flash") // Set ENV variables to use this model
            .name("gemini_flash_agent")
            .instruction("You are a fast and helpful Gemini assistant.")
            // ... other agent parameters
            .build();

    // --- Example #2: using a powerful Gemini Pro model with API Key in model ---
    LlmAgent agentGeminiPro =
        LlmAgent.builder()
            // Use the latest generally available Pro model identifier
            .model(new Gemini("gemini-2.5-pro-preview-03-25",
                Client.builder()
                    .vertexAI(false)
                    .apiKey("API_KEY") // Set the API Key (or) project/ location
                    .build()))
            // Or, you can also directly pass the API_KEY
            // .model(new Gemini("gemini-2.5-pro-preview-03-25", "API_KEY"))
            .name("gemini_pro_agent")
            .instruction("You are a powerful and knowledgeable Gemini assistant.")
            // ... other agent parameters
            .build();

    // Note: Always check the official Gemini documentation for the latest model names,
    // including specific preview versions if needed. Preview models might have
    // different availability or quota limitations.
    ```

!!!warning "자격 증명 보안"
    서비스 계정 자격 증명이나 API 키는 강력한 자격 증명입니다. 절대 공개적으로 노출하지 마세요. 프로덕션에서 안전하게 저장하고 액세스하기 위해 [Google Secret Manager](https://cloud.google.com/secret-manager)와 같은 비밀 관리자를 사용하세요.

## Anthropic 모델 사용하기

![java_only](https://img.shields.io/badge/Supported_in-Java-orange){ title="이 기능은 현재 Java에서 사용할 수 있습니다. 직접 Anthropic API(비-Vertex)에 대한 Python 지원은 LiteLLM을 통해 제공됩니다."}

ADK의 `Claude` 래퍼 클래스를 사용하여 Anthropic의 Claude 모델을 API 키를 통해 직접 통합하거나 Vertex AI 백엔드에서 Java ADK 애플리케이션으로 통합할 수 있습니다.

Vertex AI 백엔드의 경우 [Vertex AI의 서드파티 모델](#third-party-models-on-vertex-ai-eg-anthropic-claude) 섹션을 참조하세요.

**전제 조건:**

1.  **의존성:**
    *   **Anthropic SDK 클래스 (전이적):** Java ADK의 `com.google.adk.models.Claude` 래퍼는 Anthropic의 공식 Java SDK의 클래스에 의존합니다. 이들은 일반적으로 **전이적 의존성**으로 포함됩니다.

2.  **Anthropic API 키:**
    *   Anthropic에서 API 키를 받습니다. 비밀 관리자를 사용하여 이 키를 안전하게 관리하세요.

**통합:**

원하는 Claude 모델 이름과 API 키로 구성된 `AnthropicOkHttpClient`를 제공하여 `com.google.adk.models.Claude`를 인스턴스화합니다. 그런 다음 이 `Claude` 인스턴스를 `LlmAgent`에 전달합니다.

**Example:**

```java
import com.anthropic.client.AnthropicClient;
import com.google.adk.agents.LlmAgent;
import com.google.adk.models.Claude;
import com.anthropic.client.okhttp.AnthropicOkHttpClient; // From Anthropic's SDK

public class DirectAnthropicAgent {
  
  private static final String CLAUDE_MODEL_ID = "claude-3-7-sonnet-latest"; // Or your preferred Claude model

  public static LlmAgent createAgent() {

    // It's recommended to load sensitive keys from a secure config
    AnthropicClient anthropicClient = AnthropicOkHttpClient.builder()
        .apiKey("ANTHROPIC_API_KEY")
        .build();

    Claude claudeModel = new Claude(
        CLAUDE_MODEL_ID,
        anthropicClient
    );

    return LlmAgent.builder()
        .name("claude_direct_agent")
        .model(claudeModel)
        .instruction("You are a helpful AI assistant powered by Anthropic Claude.")
        // ... other LlmAgent configurations
        .build();
  }

  public static void main(String[] args) {
    try {
      LlmAgent agent = createAgent();
      System.out.println("Successfully created direct Anthropic agent: " + agent.name());
    } catch (IllegalStateException e) {
      System.err.println("Error creating agent: " + e.getMessage());
    }
  }
}
```



## LiteLLM을 통한 클라우드 및 독점 모델 사용

![python_only](https://img.shields.io/badge/Supported_in-Python-blue)

OpenAI, Anthropic(비-Vertex AI), Cohere 및 기타 많은 제공업체의 다양한 LLM에 액세스하기 위해 ADK는 LiteLLM 라이브러리를 통한 통합을 제공합니다.

**통합 방법:** `LiteLlm` 래퍼 클래스를 인스턴스화하고 이를 `LlmAgent`의 `model` 매개변수에 전달합니다.

**LiteLLM 개요:** [LiteLLM](https://docs.litellm.ai/)은 100개 이상의 LLM에 대한 표준화된 OpenAI 호환 인터페이스를 제공하는 번역 계층 역할을 합니다.

**설정:**

1. **LiteLLM 설치:**
        ```shell
        pip install litellm
        ```
2. **제공업체 API 키 설정:** 사용하려는 특정 제공업체에 대한 API 키를 환경 변수로 구성합니다.

    * *OpenAI 예제:*

        ```shell
        export OPENAI_API_KEY="YOUR_OPENAI_API_KEY"
        ```

    * *Anthropic(비-Vertex AI) 예제:*

        ```shell
        export ANTHROPIC_API_KEY="YOUR_ANTHROPIC_API_KEY"
        ```

    * *다른 제공업체에 대한 올바른 환경 변수 이름은 [LiteLLM 제공업체 문서](https://docs.litellm.ai/docs/providers)를 참조하세요.*

        **Example:**

        ```python
        from google.adk.agents import LlmAgent
        from google.adk.models.lite_llm import LiteLlm

        # --- Example Agent using OpenAI's GPT-4o ---
        # (Requires OPENAI_API_KEY)
        agent_openai = LlmAgent(
            model=LiteLlm(model="openai/gpt-4o"), # LiteLLM model string format
            name="openai_agent",
            instruction="You are a helpful assistant powered by GPT-4o.",
            # ... other agent parameters
        )

        # --- Example Agent using Anthropic's Claude Haiku (non-Vertex) ---
        # (Requires ANTHROPIC_API_KEY)
        agent_claude_direct = LlmAgent(
            model=LiteLlm(model="anthropic/claude-3-haiku-20240307"),
            name="claude_direct_agent",
            instruction="You are an assistant powered by Claude Haiku.",
            # ... other agent parameters
        )
        ```

!!!warning "LiteLLM용 Windows 인코딩 참고사항"

    Windows에서 LiteLLM과 함께 ADK Agent를 사용할 때 `UnicodeDecodeError`가 발생할 수 있습니다. 이 오류는 LiteLLM이 UTF-8 대신 기본 Windows 인코딩(`cp1252`)을 사용하여 캐시된 파일을 읽으려고 시도하기 때문에 발생합니다.

    이를 방지하기 위해 `PYTHONUTF8` 환경 변수를 `1`로 설정하는 것을 권장합니다. 이렇게 하면 Python이 모든 파일 I/O에 대해 UTF-8을 사용하도록 강제됩니다.

    **예제 (PowerShell):**
    ```powershell
    # 현재 세션에 대해 설정
    $env:PYTHONUTF8 = "1"

    # 사용자에 대해 지속적으로 설정
    [System.Environment]::SetEnvironmentVariable('PYTHONUTF8', '1', [System.EnvironmentVariableTarget]::User)
    ```


## LiteLLM을 통한 오픈 및 로컬 모델 사용

![python_only](https://img.shields.io/badge/Supported_in-Python-blue)

최대한의 제어, 비용 절약, 프라이버시 또는 오프라인 사용 사례를 위해 오픈소스 모델을 로컬에서 실행하거나 자체 호스팅하고 LiteLLM을 사용하여 통합할 수 있습니다.

**통합 방법:** 로컬 모델 서버를 가리키도록 구성된 `LiteLlm` 래퍼 클래스를 인스턴스화합니다.

### Ollama 통합

[Ollama](https://ollama.com/)를 사용하면 오픈소스 모델을 로컬에서 쉽게 실행할 수 있습니다.

#### 모델 선택

Agent가 도구에 의존하는 경우 [Ollama 웹사이트](https://ollama.com/search?c=tools)에서 도구 지원이 있는 모델을 선택했는지 확인하세요.

안정적인 결과를 위해 도구 지원이 있는 적당한 크기의 모델 사용을 권장합니다.

다음 명령으로 모델의 도구 지원을 확인할 수 있습니다:

```bash
ollama show mistral-small3.1
  Model
    architecture        mistral3
    parameters          24.0B
    context length      131072
    embedding length    5120
    quantization        Q4_K_M

  Capabilities
    completion
    vision
    tools
```

기능에서 `tools`가 나열된 것을 볼 수 있어야 합니다.

모델이 사용하는 템플릿을 보고 필요에 따라 조정할 수도 있습니다.

```bash
ollama show --modelfile llama3.2 > model_file_to_modify
```

예를 들어, 위 모델의 기본 템플릿은 모델이 항상 함수를 호출해야 한다고 암시합니다. 이는 함수 호출의 무한 루프를 초래할 수 있습니다.

```
다음 함수가 주어지면, 주어진 프롬프트에 가장 잘 답하는 함수 호출과 적절한 인수를 가진 JSON으로 응답하세요.

{"name": 함수 이름, "parameters": 인수 이름과 그 값의 딕셔너리} 형식으로 응답하세요. 변수를 사용하지 마세요.
```

무한 도구 호출 루프를 방지하기 위해 이러한 프롬프트를 더 설명적인 것으로 교체할 수 있습니다.

예를 들어:

```
사용자의 프롬프트와 아래 나열된 사용 가능한 함수를 검토하세요.
먼저 이러한 함수 중 하나를 호출하는 것이 가장 적절한 응답 방법인지 결정하세요. 프롬프트가 특정 작업을 요청하거나 외부 데이터 조회가 필요하거나 함수가 처리하는 계산을 포함하는 경우 함수 호출이 필요할 가능성이 높습니다. 프롬프트가 일반적인 질문이거나 직접 답변할 수 있는 경우 함수 호출이 필요하지 않을 가능성이 높습니다.

함수 호출이 필요하다고 판단되면: {"name": "function_name", "parameters": {"argument_name": "value"}} 형식의 JSON 객체로만 응답하세요. 매개변수 값이 구체적이고 변수가 아닌지 확인하세요.

함수 호출이 필요하지 않다고 판단되면: 사용자의 프롬프트에 직접 일반 텍스트로 응답하여 요청된 답변이나 정보를 제공하세요. JSON을 출력하지 마세요.
```

그런 다음 다음 명령으로 새 모델을 생성할 수 있습니다:

```bash
ollama create llama3.2-modified -f model_file_to_modify
```

#### ollama_chat 제공업체 사용

LiteLLM 래퍼를 사용하여 Ollama 모델로 Agent를 생성할 수 있습니다.

```py
root_agent = Agent(
    model=LiteLlm(model="ollama_chat/mistral-small3.1"),
    name="dice_agent",
    description=(
        "hello world agent that can roll a dice of 8 sides and check prime"
        " numbers."
    ),
    instruction="""
      You roll dice and answer questions about the outcome of the dice rolls.
    """,
    tools=[
        roll_die,
        check_prime,
    ],
)
```

**`ollama` 대신 제공업체 `ollama_chat`을 설정하는 것이 중요합니다. `ollama`를 사용하면 무한 도구 호출 루프나 이전 컨텍스트 무시와 같은 예상치 못한 동작이 발생할 수 있습니다.**

생성을 위해 LiteLLM 내에서 `api_base`를 제공할 수 있지만, LiteLLM 라이브러리는 완료 후 v1.65.5부터 환경 변수에 의존하는 다른 API를 호출합니다. 따라서 현재는 ollama 서버를 가리키도록 환경 변수 `OLLAMA_API_BASE`를 설정하는 것을 권장합니다.

```bash
export OLLAMA_API_BASE="http://localhost:11434"
adk web
```

#### openai 제공업체 사용

대안적으로 `openai`를 제공업체 이름으로 사용할 수 있습니다. 하지만 이는 `OLLAMA_API_BASE` 대신 `OPENAI_API_BASE=http://localhost:11434/v1`과 `OPENAI_API_KEY=anything` 환경 변수를 설정해야 합니다. **api base가 이제 끝에 `/v1`이 있다는 점에 유의하세요.**

```py
root_agent = Agent(
    model=LiteLlm(model="openai/mistral-small3.1"),
    name="dice_agent",
    description=(
        "hello world agent that can roll a dice of 8 sides and check prime"
        " numbers."
    ),
    instruction="""
      You roll dice and answer questions about the outcome of the dice rolls.
    """,
    tools=[
        roll_die,
        check_prime,
    ],
)
```

```bash
export OPENAI_API_BASE=http://localhost:11434/v1
export OPENAI_API_KEY=anything
adk web
```

#### 디버깅

import 후에 Agent 코드에 다음을 추가하여 Ollama 서버로 전송된 요청을 볼 수 있습니다.

```py
import litellm
litellm._turn_on_debug()
```

다음과 같은 줄을 찾으세요:

```bash
Request Sent from LiteLLM:
curl -X POST \
http://localhost:11434/api/chat \
-d '{'model': 'mistral-small3.1', 'messages': [{'role': 'system', 'content': ...
```

### 자체 호스팅 엔드포인트 (예: vLLM)

![python_only](https://img.shields.io/badge/Supported_in-Python-blue)

[vLLM](https://github.com/vllm-project/vllm)과 같은 도구를 사용하면 모델을 효율적으로 호스팅하고 종종 OpenAI 호환 API 엔드포인트를 노출할 수 있습니다.

**설정:**

1. **모델 배포:** vLLM(또는 유사한 도구)을 사용하여 선택한 모델을 배포합니다. API 기본 URL(예: `https://your-vllm-endpoint.run.app/v1`)을 기록하세요.
    * *ADK 도구에 중요:* 배포할 때 서빙 도구가 OpenAI 호환 도구/함수 호출을 지원하고 활성화하는지 확인하세요. vLLM의 경우 모델에 따라 `--enable-auto-tool-choice` 및 특정 `--tool-call-parser`와 같은 플래그가 필요할 수 있습니다. 도구 사용에 대한 vLLM 문서를 참조하세요.
2. **인증:** 엔드포인트가 인증을 처리하는 방법(예: API 키, bearer 토큰)을 결정합니다.

    **Integration Example:**

    ```python
    import subprocess
    from google.adk.agents import LlmAgent
    from google.adk.models.lite_llm import LiteLlm

    # --- Example Agent using a model hosted on a vLLM endpoint ---

    # Endpoint URL provided by your vLLM deployment
    api_base_url = "https://your-vllm-endpoint.run.app/v1"

    # Model name as recognized by *your* vLLM endpoint configuration
    model_name_at_endpoint = "hosted_vllm/google/gemma-3-4b-it" # Example from vllm_test.py

    # Authentication (Example: using gcloud identity token for a Cloud Run deployment)
    # Adapt this based on your endpoint's security
    try:
        gcloud_token = subprocess.check_output(
            ["gcloud", "auth", "print-identity-token", "-q"]
        ).decode().strip()
        auth_headers = {"Authorization": f"Bearer {gcloud_token}"}
    except Exception as e:
        print(f"Warning: Could not get gcloud token - {e}. Endpoint might be unsecured or require different auth.")
        auth_headers = None # Or handle error appropriately

    agent_vllm = LlmAgent(
        model=LiteLlm(
            model=model_name_at_endpoint,
            api_base=api_base_url,
            # Pass authentication headers if needed
            extra_headers=auth_headers
            # Alternatively, if endpoint uses an API key:
            # api_key="YOUR_ENDPOINT_API_KEY"
        ),
        name="vllm_agent",
        instruction="You are a helpful assistant running on a self-hosted vLLM endpoint.",
        # ... other agent parameters
    )
    ```

## Vertex AI에서 호스팅 및 튜닝된 모델 사용

엔터프라이즈급 확장성, 안정성 및 Google Cloud의 MLOps 생태계와의 통합을 위해 Vertex AI 엔드포인트에 배포된 모델을 사용할 수 있습니다. 여기에는 Model Garden의 모델이나 자체 파인튜닝 모델이 포함됩니다.

**통합 방법:** 전체 Vertex AI 엔드포인트 리소스 문자열(`projects/PROJECT_ID/locations/LOCATION/endpoints/ENDPOINT_ID`)을 `LlmAgent`의 `model` 매개변수에 직접 전달합니다.

**Vertex AI 설정 (통합):**

환경이 Vertex AI에 대해 구성되었는지 확인하세요:

1. **인증:** Application Default Credentials (ADC) 사용:

    ```shell
    gcloud auth application-default login
    ```

2. **환경 변수:** 프로젝트와 위치 설정:

    ```shell
    export GOOGLE_CLOUD_PROJECT="YOUR_PROJECT_ID"
    export GOOGLE_CLOUD_LOCATION="YOUR_VERTEX_AI_LOCATION" # 예: us-central1
    ```

3. **Vertex 백엔드 활성화:** 중요한 것은 `google-genai` 라이브러리가 Vertex AI를 대상으로 하도록 하는 것입니다:

    ```shell
    export GOOGLE_GENAI_USE_VERTEXAI=TRUE
    ```

### Model Garden 배포

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="이 기능은 현재 Python에서 사용할 수 있습니다. Java 지원이 계획되어 있습니다/ 곧 제공될 예정입니다."}

[Vertex AI Model Garden](https://console.cloud.google.com/vertex-ai/model-garden)의 다양한 오픈 및 독점 모델을 엔드포인트에 배포할 수 있습니다.

**예제:**

```python
from google.adk.agents import LlmAgent
from google.genai import types # For config objects

# --- Model Garden에서 배포된 Llama 3 모델을 사용하는 예제 Agent ---

# 실제 Vertex AI 엔드포인트 리소스 이름으로 교체
llama3_endpoint = "projects/YOUR_PROJECT_ID/locations/us-central1/endpoints/YOUR_LLAMA3_ENDPOINT_ID"

agent_llama3_vertex = LlmAgent(
    model=llama3_endpoint,
    name="llama3_vertex_agent",
    instruction="You are a helpful assistant based on Llama 3, hosted on Vertex AI.",
    generate_content_config=types.GenerateContentConfig(max_output_tokens=2048),
    # ... other agent parameters
)
```

### 파인튜닝 모델 엔드포인트

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="이 기능은 현재 Python에서 사용할 수 있습니다. Java 지원이 계획되어 있습니다/ 곧 제공될 예정입니다."}

파인튜닝 모델(Gemini 또는 Vertex AI에서 지원하는 다른 아키텍처를 기반으로 한)을 배포하면 직접 사용할 수 있는 엔드포인트가 생성됩니다.

**예제:**

```python
from google.adk.agents import LlmAgent

# --- 파인튜닝된 Gemini 모델 엔드포인트를 사용하는 예제 Agent ---

# 파인튜닝된 모델의 엔드포인트 리소스 이름으로 교체
finetuned_gemini_endpoint = "projects/YOUR_PROJECT_ID/locations/us-central1/endpoints/YOUR_FINETUNED_ENDPOINT_ID"

agent_finetuned_gemini = LlmAgent(
    model=finetuned_gemini_endpoint,
    name="finetuned_gemini_agent",
    instruction="You are a specialized assistant trained on specific data.",
    # ... other agent parameters
)
```

### Vertex AI의 서드파티 모델 (예: Anthropic Claude)

Anthropic과 같은 일부 제공업체는 Vertex AI를 통해 모델을 직접 사용할 수 있게 합니다.

=== "Python"

    **통합 방법:** 직접 모델 문자열(예: `"claude-3-sonnet@20240229"`)을 사용하지만 ADK 내에서 *수동 등록이 필요*합니다.
    
    **등록이 필요한 이유?** ADK의 레지스트리는 `gemini-*` 문자열과 표준 Vertex AI 엔드포인트 문자열(`projects/.../endpoints/...`)을 자동으로 인식하고 `google-genai` 라이브러리를 통해 라우팅합니다. Vertex AI를 통해 직접 사용되는 다른 모델 유형(Claude와 같은)의 경우, ADK 레지스트리에 해당 모델 식별자 문자열을 Vertex AI 백엔드로 처리하는 방법을 알고 있는 특정 래퍼 클래스(`Claude`의 경우)를 명시적으로 알려야 합니다.
    
    **설정:**
    
    1. **Vertex AI 환경:** 통합된 Vertex AI 설정(ADC, 환경 변수, `GOOGLE_GENAI_USE_VERTEXAI=TRUE`)이 완료되었는지 확인합니다.
    
    2. **제공업체 라이브러리 설치:** Vertex AI에 대해 구성된 필요한 클라이언트 라이브러리를 설치합니다.
    
        ```shell
        pip install "anthropic[vertex]"
        ```
    
    3. **모델 클래스 등록:** Claude 모델 문자열을 사용하여 Agent를 생성하기 *전에* 애플리케이션 시작 부분에 이 코드를 추가합니다:
    
        ```python
        # Vertex AI를 통해 Claude 모델 문자열을 직접 사용하기 위해 LlmAgent에 필요
        from google.adk.models.anthropic_llm import Claude
        from google.adk.models.registry import LLMRegistry
    
        LLMRegistry.register(Claude)
        ```
    
       **Example:**

       ```python
       from google.adk.agents import LlmAgent
       from google.adk.models.anthropic_llm import Claude # Import needed for registration
       from google.adk.models.registry import LLMRegistry # Import needed for registration
       from google.genai import types
        
       # --- Register Claude class (do this once at startup) ---
       LLMRegistry.register(Claude)
        
       # --- Example Agent using Claude 3 Sonnet on Vertex AI ---
        
       # Standard model name for Claude 3 Sonnet on Vertex AI
       claude_model_vertexai = "claude-3-sonnet@20240229"
        
       agent_claude_vertexai = LlmAgent(
           model=claude_model_vertexai, # Pass the direct string after registration
           name="claude_vertexai_agent",
           instruction="You are an assistant powered by Claude 3 Sonnet on Vertex AI.",
           generate_content_config=types.GenerateContentConfig(max_output_tokens=4096),
           # ... other agent parameters
       )
       ```

=== "Java"

    **통합 방법:** 제공업체별 모델 클래스(예: `com.google.adk.models.Claude`)를 직접 인스턴스화하고 Vertex AI 백엔드로 구성합니다.
    
    **직접 인스턴스화가 필요한 이유?** Java ADK의 `LlmRegistry`는 기본적으로 Gemini 모델을 주로 처리합니다. Vertex AI의 Claude와 같은 서드파티 모델의 경우, `LlmAgent`에 ADK의 래퍼 클래스(예: `Claude`) 인스턴스를 직접 제공합니다. 이 래퍼 클래스는 Vertex AI에 대해 구성된 특정 클라이언트 라이브러리를 통해 모델과 상호작용할 책임이 있습니다.
    
    **설정:**
    
    1.  **Vertex AI 환경:**
        *   Google Cloud 프로젝트와 리전이 올바르게 설정되었는지 확인합니다.
        *   **Application Default Credentials (ADC):** 환경에서 ADC가 올바르게 구성되었는지 확인합니다. 이는 일반적으로 `gcloud auth application-default login`을 실행하여 수행됩니다. Java 클라이언트 라이브러리는 이러한 자격 증명을 사용하여 Vertex AI로 인증합니다. 자세한 설정은 [Google Cloud Java ADC 문서](https://cloud.google.com/java/docs/reference/google-auth-library/latest/com.google.auth.oauth2.GoogleCredentials#com_google_auth_oauth2_GoogleCredentials_getApplicationDefault__)를 따르세요.
    
    2.  **제공업체 라이브러리 의존성:**
        *   **서드파티 클라이언트 라이브러리 (종종 전이적):** ADK 핵심 라이브러리는 종종 Vertex AI의 일반적인 서드파티 모델(Anthropic의 필수 클래스와 같은)에 대한 필요한 클라이언트 라이브러리를 **전이적 의존성**으로 포함합니다. 이는 `pom.xml` 또는 `build.gradle`에서 Anthropic Vertex SDK에 대한 별도의 의존성을 명시적으로 추가할 필요가 없을 수 있음을 의미합니다.

    3.  **모델 인스턴스화 및 구성:**
        `LlmAgent`를 생성할 때 `Claude` 클래스(또는 다른 제공업체에 해당하는 클래스)를 인스턴스화하고 `VertexBackend`를 구성합니다.
    
    **Example:**

    ```java
    import com.anthropic.client.AnthropicClient;
    import com.anthropic.client.okhttp.AnthropicOkHttpClient;
    import com.anthropic.vertex.backends.VertexBackend;
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.models.Claude; // ADK's wrapper for Claude
    import com.google.auth.oauth2.GoogleCredentials;
    import java.io.IOException;

    // ... other imports

    public class ClaudeVertexAiAgent {

        public static LlmAgent createAgent() throws IOException {
            // Model name for Claude 3 Sonnet on Vertex AI (or other versions)
            String claudeModelVertexAi = "claude-3-7-sonnet"; // Or any other Claude model

            // Configure the AnthropicOkHttpClient with the VertexBackend
            AnthropicClient anthropicClient = AnthropicOkHttpClient.builder()
                .backend(
                    VertexBackend.builder()
                        .region("us-east5") // Specify your Vertex AI region
                        .project("your-gcp-project-id") // Specify your GCP Project ID
                        .googleCredentials(GoogleCredentials.getApplicationDefault())
                        .build())
                .build();

            // Instantiate LlmAgent with the ADK Claude wrapper
            LlmAgent agentClaudeVertexAi = LlmAgent.builder()
                .model(new Claude(claudeModelVertexAi, anthropicClient)) // Pass the Claude instance
                .name("claude_vertexai_agent")
                .instruction("You are an assistant powered by Claude 3 Sonnet on Vertex AI.")
                // .generateContentConfig(...) // Optional: Add generation config if needed
                // ... other agent parameters
                .build();
            
            return agentClaudeVertexAi;
        }

        public static void main(String[] args) {
            try {
                LlmAgent agent = createAgent();
                System.out.println("Successfully created agent: " + agent.name());
                // Here you would typically set up a Runner and Session to interact with the agent
            } catch (IOException e) {
                System.err.println("Failed to create agent: " + e.getMessage());
                e.printStackTrace();
            }
        }
    }
    ```
