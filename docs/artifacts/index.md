# Artifacts

## 요약

ADK의 **Artifacts**는 특정 사용자 상호작용 세션과 연관되거나 여러 세션에 걸쳐 사용자에게 지속적으로 연결된 명명된 버전 관리 바이너리 데이터를 관리하는 핵심 메커니즘입니다. 

**주요 특징:**
- 바이너리 데이터(파일, 이미지, 오디오 등) 저장 및 관리
- 자동 버전 관리 시스템
- 세션별 또는 사용자별 네임스페이스 지원
- `google.genai.types.Part` 객체로 표준화된 표현
- 다양한 저장 백엔드 지원 (InMemory, GCS)

**핵심 구성요소:**
- `BaseArtifactService`: 저장 및 검색 로직을 담당하는 추상 클래스
- `InMemoryArtifactService`: 개발/테스트용 메모리 저장소
- `GcsArtifactService`: 프로덕션용 Google Cloud Storage 저장소
- Context 객체를 통한 편리한 API 제공

**주요 사용 사례:**
- 생성된 보고서/파일 저장
- 사용자 업로드 파일 처리
- 중간 바이너리 결과 저장
- 지속적인 사용자 데이터 관리
- 생성된 바이너리 콘텐츠 캐싱

---

In ADK, **Artifacts** represent a crucial mechanism for managing named, versioned binary data associated either with a specific user interaction session or persistently with a user across multiple sessions. They allow your agents and tools to handle data beyond simple text strings, enabling richer interactions involving files, images, audio, and other binary formats.

!!! Note
    특정 매개변수나 메서드 이름은 SDK 언어에 따라 약간씩 다를 수 있습니다 (예: Python의 `save_artifact`, Java의 `saveArtifact`). 자세한 내용은 언어별 API 문서를 참조하세요.

## Artifacts란 무엇인가?

*   **정의:** Artifact는 본질적으로 특정 범위(세션 또는 사용자) 내에서 고유한 `filename` 문자열로 식별되는 바이너리 데이터 조각(파일의 내용과 같은)입니다. 같은 filename으로 artifact를 저장할 때마다 새로운 버전이 생성됩니다.

*   **표현:** Artifacts는 표준 `google.genai.types.Part` 객체를 사용하여 일관되게 표현됩니다. 핵심 데이터는 일반적으로 `Part`의 인라인 데이터 구조 내에 저장되며 (`inline_data`를 통해 접근), 여기에는 다음이 포함됩니다:
    *   `data`: 바이트로 된 원시 바이너리 콘텐츠.
    *   `mime_type`: 데이터 유형을 나타내는 문자열 (예: `"image/png"`, `"application/pdf"`). 나중에 데이터를 올바르게 해석하는 데 필수적입니다.


=== "Python"

    ```py
    # artifact가 types.Part로 표현될 수 있는 방법의 예시
    import google.genai.types as types

    # 'image_bytes'가 PNG 이미지의 바이너리 데이터를 포함한다고 가정
    image_bytes = b'\x89PNG\r\n\x1a\n...' # 실제 이미지 바이트의 플레이스홀더

    image_artifact = types.Part(
        inline_data=types.Blob(
            mime_type="image/png",
            data=image_bytes
        )
    )

    # 편의 생성자도 사용할 수 있습니다:
    # image_artifact_alt = types.Part.from_bytes(data=image_bytes, mime_type="image/png")

    print(f"Artifact MIME Type: {image_artifact.inline_data.mime_type}")
    print(f"Artifact Data (first 10 bytes): {image_artifact.inline_data.data[:10]}...")
    ```

=== "Java"

    ```java
    import com.google.genai.types.Part;
    import java.nio.charset.StandardCharsets;

    public class ArtifactExample {
        public static void main(String[] args) {
            // 'imageBytes'가 PNG 이미지의 바이너리 데이터를 포함한다고 가정
            byte[] imageBytes = {(byte) 0x89, (byte) 0x50, (byte) 0x4E, (byte) 0x47, (byte) 0x0D, (byte) 0x0A, (byte) 0x1A, (byte) 0x0A, (byte) 0x01, (byte) 0x02}; // 실제 이미지 바이트의 플레이스홀더

            // Part.fromBytes를 사용하여 이미지 artifact 생성
            Part imageArtifact = Part.fromBytes(imageBytes, "image/png");

            System.out.println("Artifact MIME Type: " + imageArtifact.inlineData().get().mimeType().get());
            System.out.println(
                "Artifact Data (first 10 bytes): "
                    + new String(imageArtifact.inlineData().get().data().get(), 0, 10, StandardCharsets.UTF_8)
                    + "...");
        }
    }
    ```

*   **지속성 및 관리:** Artifacts는 agent나 session state 내에 직접 저장되지 않습니다. 이들의 저장 및 검색은 전용 **Artifact Service** (`google.adk.artifacts`에 정의된 `BaseArtifactService`의 구현체)에 의해 관리됩니다. ADK는 다음과 같은 다양한 구현체를 제공합니다:
    *   테스트나 임시 저장을 위한 인메모리 서비스 (예: Python의 `InMemoryArtifactService`, `google.adk.artifacts.in_memory_artifact_service.py`에 정의됨).
    *   Google Cloud Storage (GCS)를 사용한 지속적 저장을 위한 서비스 (예: Python의 `GcsArtifactService`, `google.adk.artifacts.gcs_artifact_service.py`에 정의됨).
    선택한 서비스 구현체는 데이터를 저장할 때 버전 관리를 자동으로 처리합니다.

## Artifacts를 사용하는 이유는?

Session `state`는 작은 설정 조각이나 대화 컨텍스트(문자열, 숫자, 불린 또는 작은 딕셔너리/리스트와 같은)를 저장하는 데 적합하지만, Artifacts는 바이너리나 대용량 데이터를 포함하는 시나리오를 위해 설계되었습니다:

1. **비텍스트 데이터 처리:** 이미지, 오디오 클립, 비디오 스니펫, PDF, 스프레드시트 또는 agent의 기능과 관련된 기타 파일 형식을 쉽게 저장하고 검색할 수 있습니다.  
2. **대용량 데이터 지속:** Session state는 일반적으로 대용량 데이터 저장에 최적화되지 않았습니다. Artifacts는 session state를 어지럽히지 않고 더 큰 blob을 지속할 수 있는 전용 메커니즘을 제공합니다.  
3. **사용자 파일 관리:** 사용자가 파일을 업로드할 수 있는 기능(artifact로 저장 가능)과 agent가 생성한 파일을 검색하거나 다운로드할 수 있는 기능(artifact에서 로드)을 제공합니다.  
4. **출력 공유:** 도구나 agent가 바이너리 출력(예: PDF 보고서나 생성된 이미지)을 생성할 수 있도록 하여, 이를 `save_artifact`를 통해 저장하고 나중에 애플리케이션의 다른 부분이나 심지어 후속 세션에서도 접근할 수 있게 합니다 (사용자 네임스페이싱을 사용하는 경우).  
5. **바이너리 데이터 캐싱:** 바이너리 데이터를 생성하는 계산 비용이 많이 드는 작업의 결과(예: 복잡한 차트 이미지 렌더링)를 artifact로 저장하여 후속 요청에서 재생성하지 않도록 합니다.

본질적으로, agent가 지속되거나 버전 관리되거나 공유되어야 하는 파일과 같은 바이너리 데이터로 작업해야 할 때마다, `ArtifactService`에 의해 관리되는 Artifacts가 ADK 내에서 적절한 메커니즘입니다.


## 일반적인 사용 사례

Artifacts는 ADK 애플리케이션 내에서 바이너리 데이터를 처리하는 유연한 방법을 제공합니다.

다음은 이들이 가치를 증명하는 일반적인 시나리오들입니다:

* **생성된 보고서/파일:**
    * 도구나 agent가 보고서를 생성합니다 (예: PDF 분석, CSV 데이터 내보내기, 이미지 차트).

* **사용자 업로드 처리:**

    * 사용자가 프론트엔드 인터페이스를 통해 파일을 업로드합니다 (예: 분석용 이미지, 요약용 문서).

* **중간 바이너리 결과 저장:**

    * Agent가 한 단계에서 중간 바이너리 데이터를 생성하는 복잡한 다단계 프로세스를 수행합니다 (예: 오디오 합성, 시뮬레이션 결과).

* **지속적인 사용자 데이터:**

    * 단순한 키-값 state가 아닌 사용자별 설정이나 데이터를 저장합니다.

* **생성된 바이너리 콘텐츠 캐싱:**

    * Agent가 특정 입력을 기반으로 동일한 바이너리 출력을 자주 생성합니다 (예: 회사 로고 이미지, 표준 오디오 인사말).



## 핵심 개념

Artifacts를 이해하려면 몇 가지 핵심 구성요소를 파악해야 합니다: 이를 관리하는 서비스, 이를 보관하는 데 사용되는 데이터 구조, 그리고 이들이 식별되고 버전 관리되는 방식입니다.

### Artifact Service (`BaseArtifactService`)

* **역할:** Artifacts의 실제 저장 및 검색 로직을 담당하는 중앙 구성요소입니다. Artifacts가 *어떻게* 그리고 *어디에* 지속되는지를 정의합니다.  

* **인터페이스:** 추상 기본 클래스 `BaseArtifactService`에 의해 정의됩니다. 모든 구체적인 구현체는 다음 메서드들을 제공해야 합니다:  

    * `Save Artifact`: Artifact 데이터를 저장하고 할당된 버전 번호를 반환합니다.  
    * `Load Artifact`: Artifact의 특정 버전(또는 최신)을 검색합니다.  
    * `List Artifact keys`: 주어진 범위 내에서 Artifacts의 고유 filename들을 나열합니다.  
    * `Delete Artifact`: Artifact를 제거합니다 (구현에 따라 모든 버전을 제거할 수도 있음).  
    * `List versions`: 특정 Artifact filename에 대한 모든 사용 가능한 버전 번호를 나열합니다.

* **구성:** `Runner`를 초기화할 때 artifact service 인스턴스(예: `InMemoryArtifactService`, `GcsArtifactService`)를 제공합니다. `Runner`는 그런 다음 이 서비스를 `InvocationContext`를 통해 agents와 tools에서 사용할 수 있게 만듭니다.

=== "Python"

    ```py
    from google.adk.runners import Runner
    from google.adk.artifacts import InMemoryArtifactService # 또는 GcsArtifactService
    from google.adk.agents import LlmAgent # 모든 agent
    from google.adk.sessions import InMemorySessionService

    # 예시: Artifact Service로 Runner 구성
    my_agent = LlmAgent(name="artifact_user_agent", model="gemini-2.0-flash")
    artifact_service = InMemoryArtifactService() # 구현체 선택
    session_service = InMemorySessionService()

    runner = Runner(
        agent=my_agent,
        app_name="my_artifact_app",
        session_service=session_service,
        artifact_service=artifact_service # 여기에 서비스 인스턴스 제공
    )
    # 이제 이 runner가 관리하는 실행 내의 컨텍스트들이 artifact 메서드들을 사용할 수 있습니다
    ```

=== "Java"
    
    ```java
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.runner.Runner;
    import com.google.adk.sessions.InMemorySessionService;
    import com.google.adk.artifacts.InMemoryArtifactService;
    
    // 예시: Artifact Service로 Runner 구성
    LlmAgent myAgent =  LlmAgent.builder()
      .name("artifact_user_agent")
      .model("gemini-2.0-flash")
      .build();
    InMemoryArtifactService artifactService = new InMemoryArtifactService(); // 구현체 선택
    InMemorySessionService sessionService = new InMemorySessionService();

    Runner runner = new Runner(myAgent, "my_artifact_app", artifactService, sessionService); // 여기에 서비스 인스턴스 제공
    // 이제 이 runner가 관리하는 실행 내의 컨텍스트들이 artifact 메서드들을 사용할 수 있습니다
    ```

### Artifact Data

* **표준 표현:** Artifact 콘텐츠는 LLM 메시지의 부분에 사용되는 것과 동일한 구조인 `google.genai.types.Part` 객체를 사용하여 보편적으로 표현됩니다.  

* **핵심 속성 (`inline_data`):** Artifacts의 경우, 가장 관련성이 높은 속성은 `google.genai.types.Blob` 객체를 포함하는 `inline_data`이며, 여기에는 다음이 포함됩니다:  

    * `data` (`bytes`): Artifact의 원시 바이너리 콘텐츠.  
    * `mime_type` (`str`): 바이너리 데이터의 성격을 설명하는 표준 MIME 타입 문자열 (예: `'application/pdf'`, `'image/png'`, `'audio/mpeg'`). **Artifact를 로드할 때 올바른 해석을 위해 이것이 중요합니다.**

=== "Python"

    ```python
    import google.genai.types as types

    # 예시: 원시 바이트에서 artifact Part 생성
    pdf_bytes = b'%PDF-1.4...' # 원시 PDF 데이터
    pdf_mime_type = "application/pdf"

    # 생성자 사용
    pdf_artifact_py = types.Part(
        inline_data=types.Blob(data=pdf_bytes, mime_type=pdf_mime_type)
    )

    # 편의 클래스 메서드 사용 (동등함)
    pdf_artifact_alt_py = types.Part.from_bytes(data=pdf_bytes, mime_type=pdf_mime_type)

    print(f"Created Python artifact with MIME type: {pdf_artifact_py.inline_data.mime_type}")
    ```
    
=== "Java"

    ```java
    --8<-- "examples/java/snippets/src/main/java/artifacts/ArtifactDataExample.java:full_code"
    ```

### Filename

* **식별자:** 특정 네임스페이스 내에서 artifact를 명명하고 검색하는 데 사용되는 간단한 문자열입니다.  
* **고유성:** Filename은 해당 범위(세션 또는 사용자 네임스페이스) 내에서 고유해야 합니다.  
* **모범 사례:** 설명적인 이름을 사용하고, 파일 확장자를 포함할 수 있습니다 (예: `"monthly_report.pdf"`, `"user_avatar.jpg"`). 확장자 자체는 동작을 결정하지 않으며, `mime_type`이 결정합니다.

### 버전 관리

* **자동 버전 관리:** Artifact service가 버전 관리를 자동으로 처리합니다. `save_artifact`를 호출하면, 서비스가 해당 filename과 범위에 대해 다음 사용 가능한 버전 번호(일반적으로 0에서 시작하여 증가)를 결정합니다.  
* **`save_artifact`에 의해 반환됨:** `save_artifact` 메서드는 새로 저장된 artifact에 할당된 정수 버전 번호를 반환합니다.  
* **검색:**  
  * `load_artifact(..., version=None)` (기본값): Artifact의 *최신* 사용 가능한 버전을 검색합니다.  
  * `load_artifact(..., version=N)`: 특정 버전 `N`을 검색합니다.  
* **버전 나열:** `list_versions` 메서드(서비스에서, 컨텍스트가 아님)를 사용하여 artifact의 모든 기존 버전 번호를 찾을 수 있습니다.

### 네임스페이싱 (Session vs. User)

* **개념:** Artifacts는 특정 세션에 범위를 둘 수도 있고, 애플리케이션 내에서 사용자의 모든 세션에 걸쳐 더 광범위하게 범위를 둘 수도 있습니다. 이 범위 지정은 `filename` 형식에 의해 결정되며 `ArtifactService`에 의해 내부적으로 처리됩니다.  

* **기본값 (Session 범위):** `"report.pdf"`와 같은 일반적인 filename을 사용하면, artifact는 특정 `app_name`, `user_id`, *그리고* `session_id`와 연관됩니다. 해당 정확한 세션 컨텍스트 내에서만 접근 가능합니다.  


* **User 범위 (`"user:"` 접두사):** filename에 `"user:"`를 접두사로 붙이면 (예: `"user:profile.png"`), artifact는 `app_name`과 `user_id`에만 연관됩니다. 앱 내에서 해당 사용자에게 속한 *모든* 세션에서 접근하거나 업데이트할 수 있습니다.


=== "Python"

    ```python
    # 네임스페이스 차이를 보여주는 예시 (개념적)

    # 세션별 artifact filename
    session_report_filename = "summary.txt"

    # 사용자별 artifact filename
    user_config_filename = "user:settings.json"

    # context.save_artifact를 통해 'summary.txt'를 저장할 때,
    # 현재 app_name, user_id, session_id에 연결됩니다.

    # context.save_artifact를 통해 'user:settings.json'을 저장할 때,
    # ArtifactService 구현체는 "user:" 접두사를 인식해야 하며
    # app_name과 user_id에 범위를 두어 해당 사용자의 세션 간에 접근 가능하게 해야 합니다.
    ```

=== "Java"

    ```java
    // 네임스페이스 차이를 보여주는 예시 (개념적)
    
    // 세션별 artifact filename
    String sessionReportFilename = "summary.txt";
    
    // 사용자별 artifact filename
    String userConfigFilename = "user:settings.json"; // "user:" 접두사가 핵심
    
    // context.save_artifact를 통해 'summary.txt'를 저장할 때,
    // 현재 app_name, user_id, session_id에 연결됩니다.
    // artifactService.saveArtifact(appName, userId, sessionId1, sessionReportFilename, someData);
    
    // context.save_artifact를 통해 'user:settings.json'을 저장할 때,
    // ArtifactService 구현체는 "user:" 접두사를 인식해야 하며
    // app_name과 user_id에 범위를 두어 해당 사용자의 세션 간에 접근 가능하게 해야 합니다.
    // artifactService.saveArtifact(appName, userId, sessionId1, userConfigFilename, someData);
    ```

이러한 핵심 개념들이 함께 작동하여 ADK 프레임워크 내에서 바이너리 데이터를 관리하는 유연한 시스템을 제공합니다.

## Artifacts와 상호작용 (Context 객체를 통해)

Agent의 로직 내에서 artifacts와 상호작용하는 주요 방법(특히 콜백이나 도구 내에서)은 `CallbackContext`와 `ToolContext` 객체에서 제공하는 메서드를 통해서입니다. 이 메서드들은 `ArtifactService`에 의해 관리되는 기본 저장소 세부사항을 추상화합니다.

### 전제 조건: `ArtifactService` 구성

Context 객체를 통해 artifact 메서드를 사용하기 전에, `Runner`를 초기화할 때 [`BaseArtifactService` 구현체](#available-implementations)의 인스턴스(예: [`InMemoryArtifactService`](#inmemoryartifactservice) 또는 [`GcsArtifactService`](#gcsartifactservice))를 **반드시** 제공해야 합니다.

=== "Python"

    Python에서는 `Runner`를 초기화할 때 이 인스턴스를 제공합니다.

    ```python
    from google.adk.runners import Runner
    from google.adk.artifacts import InMemoryArtifactService # 또는 GcsArtifactService
    from google.adk.agents import LlmAgent
    from google.adk.sessions import InMemorySessionService

    # Agent 정의
    agent = LlmAgent(name="my_agent", model="gemini-2.0-flash")

    # 원하는 artifact service 인스턴스화
    artifact_service = InMemoryArtifactService()

    # Runner에 제공
    runner = Runner(
        agent=agent,
        app_name="artifact_app",
        session_service=InMemorySessionService(),
        artifact_service=artifact_service # 서비스가 여기에 제공되어야 함
    )
    ```
    `InvocationContext`에 `artifact_service`가 구성되지 않은 경우 (Runner에 전달되지 않은 경우), context 객체에서 `save_artifact`, `load_artifact`, 또는 `list_artifacts`를 호출하면 `ValueError`가 발생합니다.

=== "Java"

    Java에서는 `BaseArtifactService` 구현체를 인스턴스화한 다음, artifacts를 관리하는 애플리케이션 부분에서 접근할 수 있도록 해야 합니다. 이는 종종 의존성 주입을 통해 또는 서비스 인스턴스를 명시적으로 전달하여 수행됩니다.

    ```java
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.artifacts.InMemoryArtifactService; // 또는 GcsArtifactService
    import com.google.adk.runner.Runner;
    import com.google.adk.sessions.InMemorySessionService;
    
    public class SampleArtifactAgent {
    
      public static void main(String[] args) {
    
        // Agent 정의
        LlmAgent agent = LlmAgent.builder()
            .name("my_agent")
            .model("gemini-2.0-flash")
            .build();
    
        // 원하는 artifact service 인스턴스화
        InMemoryArtifactService artifactService = new InMemoryArtifactService();
    
        // Runner에 제공
        Runner runner = new Runner(agent,
            "APP_NAME",
            artifactService, // 서비스가 여기에 제공되어야 함
            new InMemorySessionService());
    
      }
    }
    ```
    Java에서는 artifact 작업을 시도할 때 `ArtifactService` 인스턴스를 사용할 수 없는 경우 (예: `null`), 애플리케이션 구조에 따라 일반적으로 `NullPointerException` 또는 사용자 정의 오류가 발생합니다. 견고한 애플리케이션은 종종 의존성 주입 프레임워크를 사용하여 서비스 생명주기를 관리하고 가용성을 보장합니다.


### 메서드 접근

Artifact 상호작용 메서드는 `CallbackContext` 인스턴스(agent 및 model 콜백에 전달됨)와 `ToolContext` 인스턴스(tool 콜백에 전달됨)에서 직접 사용할 수 있습니다. `ToolContext`가 `CallbackContext`에서 상속된다는 것을 기억하세요.

*   **코드 예시:**

    === "Python"

        ```python
        import google.genai.types as types
        from google.adk.agents.callback_context import CallbackContext # 또는 ToolContext

        async def save_generated_report_py(context: CallbackContext, report_bytes: bytes):
            """생성된 PDF 보고서 바이트를 artifact로 저장합니다."""
            report_artifact = types.Part.from_data(
                data=report_bytes,
                mime_type="application/pdf"
            )
            filename = "generated_report.pdf"

            try:
                version = await context.save_artifact(filename=filename, artifact=report_artifact)
                print(f"Successfully saved Python artifact '{filename}' as version {version}.")
                # 이 콜백 후에 생성된 이벤트는 다음을 포함합니다:
                # event.actions.artifact_delta == {"generated_report.pdf": version}
            except ValueError as e:
                print(f"Error saving Python artifact: {e}. Is ArtifactService configured in Runner?")
            except Exception as e:
                # 잠재적인 저장소 오류 처리 (예: GCS 권한)
                print(f"An unexpected error occurred during Python artifact save: {e}")

        # --- 사용 예시 개념 (Python) ---
        # async def main_py():
        #   callback_context: CallbackContext = ... # 컨텍스트 획득
        #   report_data = b'...' # 이것이 PDF 바이트를 보유한다고 가정
        #   await save_generated_report_py(callback_context, report_data)
        ```

    === "Java"
    
        ```java
        import com.google.adk.agents.CallbackContext;
        import com.google.adk.artifacts.BaseArtifactService;
        import com.google.adk.artifacts.InMemoryArtifactService;
        import com.google.genai.types.Part;
        import java.nio.charset.StandardCharsets;

        public class SaveArtifactExample {

        public void saveGeneratedReport(CallbackContext callbackContext, byte[] reportBytes) {
        // 생성된 PDF 보고서 바이트를 artifact로 저장합니다.
        Part reportArtifact = Part.fromBytes(reportBytes, "application/pdf");
        String filename = "generatedReport.pdf";

            callbackContext.saveArtifact(filename, reportArtifact);
            System.out.println("Successfully saved Java artifact '" + filename);
            // 이 콜백 후에 생성된 이벤트는 다음을 포함합니다:
            // event().actions().artifactDelta == {"generated_report.pdf": version}
        }

        // --- 사용 예시 개념 (Java) ---
        public static void main(String[] args) {
            BaseArtifactService service = new InMemoryArtifactService(); // 또는 GcsArtifactService
            SaveArtifactExample myTool = new SaveArtifactExample();
            byte[] reportData = "...".getBytes(StandardCharsets.UTF_8); // PDF 바이트
            CallbackContext callbackContext; // ... 앱에서 콜백 컨텍스트 획득
            myTool.saveGeneratedReport(callbackContext, reportData);
            // 비동기 특성으로 인해 실제 앱에서는 프로그램이 대기하거나 완료를 처리해야 합니다.
          }
        }
        ```

#### Artifacts 로드

*   **코드 예시:**

    === "Python"

        ```python
        import google.genai.types as types
        from google.adk.agents.callback_context import CallbackContext # 또는 ToolContext

        async def process_latest_report_py(context: CallbackContext):
            """최신 보고서 artifact를 로드하고 데이터를 처리합니다."""
            filename = "generated_report.pdf"
            try:
                # 최신 버전 로드
                report_artifact = await context.load_artifact(filename=filename)

                if report_artifact and report_artifact.inline_data:
                    print(f"Successfully loaded latest Python artifact '{filename}'.")
                    print(f"MIME Type: {report_artifact.inline_data.mime_type}")
                    # report_artifact.inline_data.data (bytes) 처리
                    pdf_bytes = report_artifact.inline_data.data
                    print(f"Report size: {len(pdf_bytes)} bytes.")
                    # ... 추가 처리 ...
                else:
                    print(f"Python artifact '{filename}' not found.")

                # 예시: 특정 버전 로드 (버전 0이 존재하는 경우)
                # specific_version_artifact = await context.load_artifact(filename=filename, version=0)
                # if specific_version_artifact:
                #     print(f"Loaded version 0 of '{filename}'.")

            except ValueError as e:
                print(f"Error loading Python artifact: {e}. Is ArtifactService configured?")
            except Exception as e:
                # 잠재적인 저장소 오류 처리
                print(f"An unexpected error occurred during Python artifact load: {e}")

        # --- 사용 예시 개념 (Python) ---
        # async def main_py():
        #   callback_context: CallbackContext = ... # 컨텍스트 획득
        #   await process_latest_report_py(callback_context)
        ```

    === "Java"

        ```java
        import com.google.adk.artifacts.BaseArtifactService;
        import com.google.genai.types.Part;
        import io.reactivex.rxjava3.core.MaybeObserver;
        import io.reactivex.rxjava3.disposables.Disposable;
        import java.util.Optional;

        public class MyArtifactLoaderService {

            private final BaseArtifactService artifactService;
            private final String appName;

            public MyArtifactLoaderService(BaseArtifactService artifactService, String appName) {
                this.artifactService = artifactService;
                this.appName = appName;
            }

            public void processLatestReportJava(String userId, String sessionId, String filename) {
                // 버전에 대해 Optional.empty()를 전달하여 최신 버전 로드
                artifactService
                        .loadArtifact(appName, userId, sessionId, filename, Optional.empty())
                        .subscribe(
                                new MaybeObserver<Part>() {
                                    @Override
                                    public void onSubscribe(Disposable d) {
                                        // 선택사항: 구독 처리
                                    }

                                    @Override
                                    public void onSuccess(Part reportArtifact) {
                                        System.out.println(
                                                "Successfully loaded latest Java artifact '" + filename + "'.");
                                        reportArtifact
                                                .inlineData()
                                                .ifPresent(
                                                        blob -> {
                                                            System.out.println(
                                                                    "MIME Type: " + blob.mimeType().orElse("N/A"));
                                                            byte[] pdfBytes = blob.data().orElse(new byte[0]);
                                                            System.out.println("Report size: " + pdfBytes.length + " bytes.");
                                                            // ... pdfBytes 추가 처리 ...
                                                        });
                                    }

                                    @Override
                                    public void onError(Throwable e) {
                                        // 잠재적인 저장소 오류 또는 기타 예외 처리
                                        System.err.println(
                                                "An error occurred during Java artifact load for '"
                                                        + filename
                                                        + "': "
                                                        + e.getMessage());
                                    }

                                    @Override
                                    public void onComplete() {
                                        // artifact(최신 버전)를 찾을 수 없는 경우 호출됨
                                        System.out.println("Java artifact '" + filename + "' not found.");
                                    }
                                });

                // 예시: 특정 버전 로드 (예: 버전 0)
                /*
                artifactService.loadArtifact(appName, userId, sessionId, filename, Optional.of(0))
                    .subscribe(part -> {
                        System.out.println("Loaded version 0 of Java artifact '" + filename + "'.");
                    }, throwable -> {
                        System.err.println("Error loading version 0 of '" + filename + "': " + throwable.getMessage());
                    }, () -> {
                        System.out.println("Version 0 of Java artifact '" + filename + "' not found.");
                    });
                */
            }

            // --- 사용 예시 개념 (Java) ---
            public static void main(String[] args) {
                // BaseArtifactService service = new InMemoryArtifactService(); // 또는 GcsArtifactService
                // MyArtifactLoaderService loader = new MyArtifactLoaderService(service, "myJavaApp");
                // loader.processLatestReportJava("user123", "sessionABC", "java_report.pdf");
                // 비동기 특성으로 인해 실제 앱에서는 프로그램이 대기하거나 완료를 처리해야 합니다.
            }
        }
        ```

#### Artifact Filename 나열

*   **코드 예시:**

    === "Python"

        ```python
        from google.adk.tools.tool_context import ToolContext

        def list_user_files_py(tool_context: ToolContext) -> str:
            """사용자를 위한 사용 가능한 artifacts를 나열하는 도구."""
            try:
                available_files = await tool_context.list_artifacts()
                if not available_files:
                    return "You have no saved artifacts."
                else:
                    # 사용자/LLM을 위해 목록 형식화
                    file_list_str = "\n".join([f"- {fname}" for fname in available_files])
                    return f"Here are your available Python artifacts:\n{file_list_str}"
            except ValueError as e:
                print(f"Error listing Python artifacts: {e}. Is ArtifactService configured?")
                return "Error: Could not list Python artifacts."
            except Exception as e:
                print(f"An unexpected error occurred during Python artifact list: {e}")
                return "Error: An unexpected error occurred while listing Python artifacts."

        # 이 함수는 일반적으로 FunctionTool로 래핑됩니다
        # from google.adk.tools import FunctionTool
        # list_files_tool = FunctionTool(func=list_user_files_py)
        ```

    === "Java"

        ```java
        import com.google.adk.artifacts.BaseArtifactService;
        import com.google.adk.artifacts.ListArtifactsResponse;
        import com.google.common.collect.ImmutableList;
        import io.reactivex.rxjava3.core.SingleObserver;
        import io.reactivex.rxjava3.disposables.Disposable;

        public class MyArtifactListerService {

            private final BaseArtifactService artifactService;
            private final String appName;

            public MyArtifactListerService(BaseArtifactService artifactService, String appName) {
                this.artifactService = artifactService;
                this.appName = appName;
            }

            // 도구나 agent 로직에서 호출될 수 있는 예시 메서드
            public void listUserFilesJava(String userId, String sessionId) {
                artifactService
                        .listArtifactKeys(appName, userId, sessionId)
                        .subscribe(
                                new SingleObserver<ListArtifactsResponse>() {
                                    @Override
                                    public void onSubscribe(Disposable d) {
                                        // 선택사항: 구독 처리
                                    }

                                    @Override
                                    public void onSuccess(ListArtifactsResponse response) {
                                        ImmutableList<String> availableFiles = response.filenames();
                                        if (availableFiles.isEmpty()) {
                                            System.out.println(
                                                    "User "
                                                            + userId
                                                            + " in session "
                                                            + sessionId
                                                            + " has no saved Java artifacts.");
                                        } else {
                                            StringBuilder fileListStr =
                                                    new StringBuilder(
                                                            "Here are the available Java artifacts for user "
                                                                    + userId
                                                                    + " in session "
                                                                    + sessionId
                                                                    + ":\n");
                                            for (String fname : availableFiles) {
                                                fileListStr.append("- ").append(fname).append("\n");
                                            }
                                            System.out.println(fileListStr.toString());
                                        }
                                    }

                                    @Override
                                    public void onError(Throwable e) {
                                        System.err.println(
                                                "Error listing Java artifacts for user "
                                                        + userId
                                                        + " in session "
                                                        + sessionId
                                                        + ": "
                                                        + e.getMessage());
                                        // 실제 애플리케이션에서는 사용자/LLM에게 오류 메시지를 반환할 수 있습니다
                                    }
                                });
            }

            // --- 사용 예시 개념 (Java) ---
            public static void main(String[] args) {
                // BaseArtifactService service = new InMemoryArtifactService(); // 또는 GcsArtifactService
                // MyArtifactListerService lister = new MyArtifactListerService(service, "myJavaApp");
                // lister.listUserFilesJava("user123", "sessionABC");
                // 비동기 특성으로 인해 실제 앱에서는 프로그램이 대기하거나 완료를 처리해야 합니다.
            }
        }
        ```

저장, 로드, 나열을 위한 이러한 메서드들은 선택한 백엔드 저장소 구현체에 관계없이 Python의 context 객체를 사용하거나 Java에서 `BaseArtifactService`와 직접 상호작용하든 상관없이 ADK 내에서 바이너리 데이터 지속성을 관리하는 편리하고 일관된 방법을 제공합니다.

## 사용 가능한 구현체

ADK는 다양한 개발 단계와 배포 요구사항에 적합한 다양한 저장소 백엔드를 제공하는 `BaseArtifactService` 인터페이스의 구체적인 구현체를 제공합니다. 이러한 구현체들은 `app_name`, `user_id`, `session_id`, `filename` (포함하여 `user:` 네임스페이스 접두사)을 기반으로 artifact 데이터의 저장, 버전 관리, 검색의 세부사항을 처리합니다.

### InMemoryArtifactService

*   **저장 메커니즘:**
    *   Python: 애플리케이션의 메모리에 보관된 Python 딕셔너리 (`self.artifacts`)를 사용합니다. 딕셔너리 키는 artifact 경로를 나타내고, 값은 `types.Part`의 리스트이며, 각 리스트 요소는 버전입니다.
    *   Java: 메모리에 보관된 중첩된 `HashMap` 인스턴스 (`private final Map<String, Map<String, Map<String, Map<String, List<Part>>>>> artifacts;`)를 사용합니다. 각 레벨의 키는 `appName`, `userId`, `sessionId`, `filename`입니다. 가장 안쪽의 `List<Part>`는 artifact의 버전을 저장하며, 리스트 인덱스는 버전 번호에 해당합니다.
*   **주요 특징:**
    *   **단순성:** 핵심 ADK 라이브러리 외에 외부 설정이나 의존성이 필요하지 않습니다.
    *   **속도:** 작업은 일반적으로 매우 빠릅니다. 메모리 내 맵/딕셔너리 조회와 리스트 조작을 포함하기 때문입니다.
    *   **일시적:** 저장된 모든 artifacts는 애플리케이션 프로세스가 종료될 때 **손실**됩니다. 데이터는 애플리케이션 재시작 간에 지속되지 않습니다.
*   **사용 사례:**
    *   지속성이 필요하지 않은 로컬 개발 및 테스트에 이상적입니다.
    *   artifact 데이터가 애플리케이션의 단일 실행 내에서 순전히 임시적인 단기 데모나 시나리오에 적합합니다.
*   **인스턴스화:**

    === "Python"

        ```python
        from google.adk.artifacts import InMemoryArtifactService

        # 단순히 클래스를 인스턴스화
        in_memory_service_py = InMemoryArtifactService()

        # 그런 다음 Runner에 전달
        # runner = Runner(..., artifact_service=in_memory_service_py)
        ```

    === "Java"

        ```java
        import com.google.adk.artifacts.BaseArtifactService;
        import com.google.adk.artifacts.InMemoryArtifactService;

        public class InMemoryServiceSetup {
            public static void main(String[] args) {
                // 단순히 클래스를 인스턴스화
                BaseArtifactService inMemoryServiceJava = new InMemoryArtifactService();

                System.out.println("InMemoryArtifactService (Java) instantiated: " + inMemoryServiceJava.getClass().getName());

                // 이 인스턴스는 그런 다음 Runner에 제공됩니다.
                // Runner runner = new Runner(
                //     /* other services */,
                //     inMemoryServiceJava
                // );
            }
        }
        ```

### GcsArtifactService


*   **저장 메커니즘:** 지속적인 artifact 저장을 위해 Google Cloud Storage (GCS)를 활용합니다. artifact의 각 버전은 지정된 GCS 버킷 내에서 별도의 객체(blob)로 저장됩니다.
*   **객체 명명 규칙:** 계층적 경로 구조를 사용하여 GCS 객체 이름(blob 이름)을 구성합니다.
*   **주요 특징:**
    *   **지속성:** GCS에 저장된 artifacts는 애플리케이션 재시작과 배포 간에 지속됩니다.
    *   **확장성:** Google Cloud Storage의 확장성과 내구성을 활용합니다.
    *   **버전 관리:** 각 버전을 별개의 GCS 객체로 명시적으로 저장합니다. `GcsArtifactService`의 `saveArtifact` 메서드.
    *   **필요한 권한:** 애플리케이션 환경은 지정된 GCS 버킷에서 읽기 및 쓰기에 대한 적절한 자격 증명(예: Application Default Credentials)과 IAM 권한이 필요합니다.
*   **사용 사례:**
    *   지속적인 artifact 저장이 필요한 프로덕션 환경.
    *   artifacts가 다른 애플리케이션 인스턴스나 서비스 간에 공유되어야 하는 시나리오(동일한 GCS 버킷에 접근하여).
    *   사용자 또는 세션 데이터의 장기 저장 및 검색이 필요한 애플리케이션.
*   **인스턴스화:**

    === "Python"

        ```python
        from google.adk.artifacts import GcsArtifactService

        # GCS 버킷 이름 지정
        gcs_bucket_name_py = "your-gcs-bucket-for-adk-artifacts" # 실제 버킷 이름으로 교체

        try:
            gcs_service_py = GcsArtifactService(bucket_name=gcs_bucket_name_py)
            print(f"Python GcsArtifactService initialized for bucket: {gcs_bucket_name_py}")
            # 환경에 이 버킷에 접근할 수 있는 자격 증명이 있는지 확인하세요.
            # 예: Application Default Credentials (ADC)를 통해

            # 그런 다음 Runner에 전달
            # runner = Runner(..., artifact_service=gcs_service_py)

        except Exception as e:
            # GCS 클라이언트 초기화 중 잠재적인 오류 포착 (예: 인증 문제)
            print(f"Error initializing Python GcsArtifactService: {e}")
            # 오류를 적절히 처리하세요 - InMemory로 폴백하거나 예외를 발생시킬 수 있습니다
        ```

    === "Java"

        ```java
        --8<-- "examples/java/snippets/src/main/java/artifacts/GcsServiceSetup.java:full_code"
        ```

적절한 `ArtifactService` 구현체를 선택하는 것은 애플리케이션의 데이터 지속성, 확장성, 운영 환경에 대한 요구사항에 따라 달라집니다.

## 모범 사례

Artifacts를 효과적이고 유지보수 가능하게 사용하려면:

* **올바른 서비스 선택:** 지속성이 필요하지 않은 빠른 프로토타이핑, 테스트, 시나리오에는 `InMemoryArtifactService`를 사용하세요. 데이터 지속성과 확장성이 필요한 프로덕션 환경에는 `GcsArtifactService`(또는 다른 백엔드를 위한 자체 `BaseArtifactService` 구현)를 사용하세요.  
* **의미 있는 Filename:** 명확하고 설명적인 filename을 사용하세요. 관련 확장자 (`.pdf`, `.png`, `.wav`)를 포함하면 사람들이 `mime_type`이 프로그래밍 방식 처리를 결정하더라도 콘텐츠를 이해하는 데 도움이 됩니다. 임시 vs. 지속적인 artifact 이름에 대한 규칙을 설정하세요.  
* **올바른 MIME 타입 지정:** `save_artifact`를 위한 `types.Part`를 생성할 때 항상 정확한 `mime_type`을 제공하세요. 이것은 나중에 `load_artifact`를 사용하여 `bytes` 데이터를 올바르게 해석하는 애플리케이션이나 도구에 중요합니다. 가능한 경우 표준 IANA MIME 타입을 사용하세요.  
* **버전 관리 이해:** 특정 `version` 인수 없이 `load_artifact()`를 호출하면 artifact의 *최신* 버전을 검색한다는 것을 기억하세요. 로직이 artifact의 특정 과거 버전에 의존하는 경우, 로드할 때 정수 버전 번호를 제공해야 합니다.  
* **네임스페이싱 (`user:`) 의도적으로 사용:** 데이터가 정말로 사용자에게 속하고 해당 사용자의 모든 세션에서 접근 가능해야 하는 경우에만 filename에 `"user:"` 접두사를 사용하세요. 단일 대화나 세션에 특정한 데이터의 경우 접두사 없이 일반적인 filename을 사용하세요.  
* **오류 처리:**  
    * Context 메서드 (`save_artifact`, `load_artifact`, `list_artifacts`)를 호출하기 전에 항상 `artifact_service`가 실제로 구성되어 있는지 확인하세요 – 서비스가 `None`이면 `ValueError`가 발생합니다. 
    * `load_artifact`의 반환 값을 확인하세요. artifact나 버전이 존재하지 않으면 `None`이 됩니다. 항상 `Part`를 반환한다고 가정하지 마세요.  
    * 기본 저장소 서비스, 특히 `GcsArtifactService`에서 예외를 처리할 준비를 하세요 (예: 권한 문제에 대한 `google.api_core.exceptions.Forbidden`, 버킷이 존재하지 않는 경우 `NotFound`, 네트워크 오류).  
* **크기 고려사항:** Artifacts는 일반적인 파일 크기에 적합하지만, 특히 클라우드 저장소를 사용할 때 극도로 큰 파일의 잠재적 비용과 성능 영향을 염두에 두세요. `InMemoryArtifactService`는 많은 큰 artifacts를 저장하면 상당한 메모리를 소비할 수 있습니다. 매우 큰 데이터가 메모리 내 전체 바이트 배열을 전달하는 것보다 직접 GCS 링크나 기타 특수 저장소 솔루션을 통해 처리되는 것이 더 나을 수 있는지 평가하세요.  
* **정리 전략:** `GcsArtifactService`와 같은 지속적 저장소의 경우, artifacts는 명시적으로 삭제될 때까지 남아있습니다. artifacts가 임시 데이터를 나타내거나 제한된 수명을 가지는 경우, 정리를 위한 전략을 구현하세요. 여기에는 다음이 포함될 수 있습니다:  
    * 버킷에 GCS 생명주기 정책 사용.  
    * `artifact_service.delete_artifact` 메서드를 활용하는 특정 도구나 관리 기능 구축 (참고: 안전을 위해 delete는 context 객체를 통해 노출되지 않음).  
    * 필요에 따라 패턴 기반 삭제를 허용하도록 filename을 신중하게 관리.
