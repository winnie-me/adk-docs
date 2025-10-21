# Events

## 요약

ADK의 **Events**는 Agent Development Kit 내에서 정보 흐름의 기본 단위입니다. 초기 사용자 입력부터 최종 응답까지, 그리고 그 사이의 모든 단계를 포함하여 agent의 상호작용 생명주기 동안 발생하는 모든 중요한 사건을 나타냅니다.

**주요 특징:**
- 불변(immutable) 레코드로 특정 시점의 agent 실행을 표현
- 사용자 메시지, agent 응답, 도구 요청, 도구 결과, 상태 변경, 제어 신호, 오류를 캡처
- `google.adk.events.Event` 클래스의 인스턴스 (Python) 또는 `com.google.adk.events.Event` 클래스의 인스턴스 (Java)

**핵심 구성요소:**
- `content`: 실제 메시지/데이터 (텍스트, function call/response)
- `actions`: 부작용 신호 (state/artifact 변경, 제어 흐름)
- `author`: 이벤트 생성자 ('user' 또는 agent 이름)
- `invocation_id`: 전체 상호작용 실행의 ID
- `id`: 특정 이벤트의 고유 ID

**주요 역할:**
- **통신:** UI, Runner, agents, LLM, tools 간의 표준 메시지 형식
- **상태/Artifact 변경 신호:** SessionService가 지속성을 보장하기 위해 사용
- **제어 흐름:** 다음 agent 실행이나 루프 종료를 결정하는 신호
- **히스토리 & 관찰성:** 상호작용의 완전한 시간순 기록 제공

**이벤트 유형:**
- 사용자 입력, Agent 텍스트 응답, 도구 호출 요청, 도구 결과, 상태/Artifact 업데이트, 제어 신호

---

Events are the fundamental units of information flow within the Agent Development Kit (ADK). They represent every significant occurrence during an agent's interaction lifecycle, from initial user input to the final response and all the steps in between. Understanding events is crucial because they are the primary way components communicate, state is managed, and control flow is directed.

## Events가 무엇이고 왜 중요한가

ADK의 `Event`는 agent 실행의 특정 지점을 나타내는 불변 레코드입니다. 사용자 메시지, agent 응답, 도구 사용 요청(function calls), 도구 결과, 상태 변경, 제어 신호, 오류를 캡처합니다.

=== "Python"
    기술적으로는 `google.adk.events.Event` 클래스의 인스턴스로, 기본 `LlmResponse` 구조를 기반으로 하여 필수적인 ADK 특정 메타데이터와 `actions` 페이로드를 추가합니다.

    ```python
    # Event의 개념적 구조 (Python)
    # from google.adk.events import Event, EventActions
    # from google.genai import types

    # class Event(LlmResponse): # 단순화된 뷰
    #     # --- LlmResponse 필드들 ---
    #     content: Optional[types.Content]
    #     partial: Optional[bool]
    #     # ... 기타 응답 필드들 ...

    #     # --- ADK 특정 추가사항들 ---
    #     author: str          # 'user' 또는 agent 이름
    #     invocation_id: str   # 전체 상호작용 실행의 ID
    #     id: str              # 이 특정 이벤트의 고유 ID
    #     timestamp: float     # 생성 시간
    #     actions: EventActions # 부작용 및 제어에 중요
    #     branch: Optional[str] # 계층 구조 경로
    #     # ...
    ```

=== "Java"
    Java에서는 `com.google.adk.events.Event` 클래스의 인스턴스입니다. 또한 기본 응답 구조를 기반으로 하여 필수적인 ADK 특정 메타데이터와 `actions` 페이로드를 추가합니다.

    ```java
    // Event의 개념적 구조 (Java - com.google.adk.events.Event.java 참조)
    // 제공된 com.google.adk.events.Event.java를 기반으로 한 단순화된 뷰
    // public class Event extends JsonBaseModel {
    //     // --- LlmResponse와 유사한 필드들 ---
    //     private Optional<Content> content;
    //     private Optional<Boolean> partial;
    //     // ... errorCode, errorMessage와 같은 기타 응답 필드들 ...

    //     // --- ADK 특정 추가사항들 ---
    //     private String author;         // 'user' 또는 agent 이름
    //     private String invocationId;   // 전체 상호작용 실행의 ID
    //     private String id;             // 이 특정 이벤트의 고유 ID
    //     private long timestamp;        // 생성 시간 (epoch milliseconds)
    //     private EventActions actions;  // 부작용 및 제어에 중요
    //     private Optional<String> branch; // 계층 구조 경로
    //     // ... turnComplete, longRunningToolIds 등 기타 필드들
    // }
    ```

Events는 여러 핵심 이유로 ADK 운영의 중심입니다:

1.  **통신:** 사용자 인터페이스, `Runner`, agents, LLM, tools 간의 표준 메시지 형식 역할을 합니다. 모든 것이 `Event`로 흐릅니다.

2.  **상태 & Artifact 변경 신호:** Events는 상태 수정을 위한 지시사항을 전달하고 artifact 업데이트를 추적합니다. `SessionService`는 이러한 신호를 사용하여 지속성을 보장합니다. Python에서는 `event.actions.state_delta`와 `event.actions.artifact_delta`를 통해 변경사항이 신호됩니다.

3.  **제어 흐름:** `event.actions.transfer_to_agent` 또는 `event.actions.escalate`와 같은 특정 필드들이 프레임워크를 지시하는 신호 역할을 하며, 다음에 실행될 agent나 루프가 종료되어야 하는지를 결정합니다.

4.  **히스토리 & 관찰성:** `session.events`에 기록된 이벤트 시퀀스는 상호작용의 완전하고 시간순인 히스토리를 제공하며, 디버깅, 감사, agent 동작의 단계별 이해에 매우 유용합니다.

본질적으로, 사용자의 쿼리부터 agent의 최종 답변까지의 전체 프로세스는 `Event` 객체의 생성, 해석, 처리를 통해 조율됩니다.


## Events 이해하고 사용하기

개발자로서, 주로 `Runner`에서 생성되는 이벤트 스트림과 상호작용하게 됩니다. 이벤트에서 정보를 이해하고 추출하는 방법은 다음과 같습니다:

!!! Note
    특정 매개변수나 메서드 이름은 SDK 언어에 따라 약간씩 다를 수 있습니다 (예: Python의 `event.content()`, Java의 `event.content().get().parts()`). 자세한 내용은 언어별 API 문서를 참조하세요.

### 이벤트 출처와 유형 식별

다음을 확인하여 이벤트가 무엇을 나타내는지 빠르게 결정하세요:

*   **누가 보냈는가? (`event.author`)**
    *   `'user'`: 최종 사용자로부터 직접 입력을 나타냅니다.
    *   `'AgentName'`: 특정 agent의 출력이나 액션을 나타냅니다 (예: `'WeatherAgent'`, `'SummarizerAgent'`).
*   **주요 페이로드는 무엇인가? (`event.content` 및 `event.content.parts`)**
    *   **텍스트:** 대화 메시지를 나타냅니다. Python의 경우 `event.content.parts[0].text`가 존재하는지 확인하세요. Java의 경우 `event.content()`가 존재하고, `parts()`가 존재하며 비어있지 않고, 첫 번째 부분의 `text()`가 존재하는지 확인하세요.
    *   **도구 호출 요청:** `event.get_function_calls()`를 확인하세요. 비어있지 않으면 LLM이 하나 이상의 도구를 실행하도록 요청하고 있습니다. 리스트의 각 항목에는 `.name`과 `.args`가 있습니다.
    *   **도구 결과:** `event.get_function_responses()`를 확인하세요. 비어있지 않으면 이 이벤트는 도구 실행의 결과를 전달합니다. 각 항목에는 `.name`과 `.response`(도구가 반환한 딕셔너리)가 있습니다. *참고:* 히스토리 구조화를 위해 `content` 내부의 `role`은 종종 `'user'`이지만, 이벤트 `author`는 일반적으로 도구 호출을 요청한 agent입니다.

*   **스트리밍 출력인가? (`event.partial`)**
    LLM으로부터의 불완전한 텍스트 청크인지를 나타냅니다.
    *   `True`: 더 많은 텍스트가 따라올 것입니다.
    *   `False` 또는 `None`/`Optional.empty()`: 콘텐츠의 이 부분은 완료되었습니다 (`turn_complete`도 false인 경우 전체 턴이 완료되지 않았을 수 있음).

    ```python
    # 의사코드: 기본 이벤트 식별 (Python)
    # async for event in runner.run_async(...):
    #     print(f"Event from: {event.author}")
    #
    #     if event.content and event.content.parts:
    #         if event.get_function_calls():
    #             print("  Type: Tool Call Request")
    #         elif event.get_function_responses():
    #             print("  Type: Tool Result")
    #         elif event.content.parts[0].text:
    #             if event.partial:
    #                 print("  Type: Streaming Text Chunk")
    #             else:
    #                 print("  Type: Complete Text Message")
    #         else:
    #             print("  Type: Other Content (e.g., code result)")
    #     elif event.actions and (event.actions.state_delta or event.actions.artifact_delta):
    #         print("  Type: State/Artifact Update")
    #     else:
    #         print("  Type: Control Signal or Other")
    ```

=== "Java"
    ```java
    // 의사코드: 기본 이벤트 식별 (Java)
    // import com.google.genai.types.Content;
    // import com.google.adk.events.Event;
    // import com.google.adk.events.EventActions;

    // runner.runAsync(...).forEach(event -> { // 동기 스트림이나 반응형 스트림이라고 가정
    //     System.out.println("Event from: " + event.author());
    //
    //     if (event.content().isPresent()) {
    //         Content content = event.content().get();
    //         if (!event.functionCalls().isEmpty()) {
    //             System.out.println("  Type: Tool Call Request");
    //         } else if (!event.functionResponses().isEmpty()) {
    //             System.out.println("  Type: Tool Result");
    //         } else if (content.parts().isPresent() && !content.parts().get().isEmpty() &&
    //                    content.parts().get().get(0).text().isPresent()) {
    //             if (event.partial().orElse(false)) {
    //                 System.out.println("  Type: Streaming Text Chunk");
    //             } else {
    //                 System.out.println("  Type: Complete Text Message");
    //             }
    //         } else {
    //             System.out.println("  Type: Other Content (e.g., code result)");
    //         }
    //     } else if (event.actions() != null &&
    //                ((event.actions().stateDelta() != null && !event.actions().stateDelta().isEmpty()) ||
    //                 (event.actions().artifactDelta() != null && !event.actions().artifactDelta().isEmpty()))) {
    //         System.out.println("  Type: State/Artifact Update");
    //     } else {
    //         System.out.println("  Type: Control Signal or Other");
    //     }
    // });
    ```

### 핵심 정보 추출

이벤트 유형을 알면 관련 데이터에 접근할 수 있습니다:

*   **텍스트 콘텐츠:**
    텍스트에 접근하기 전에 항상 콘텐츠와 부분의 존재를 확인하세요. Python에서는 `text = event.content.parts[0].text`입니다.

*   **Function Call 세부사항:**
    
    === "Python"
        ```python
        calls = event.get_function_calls()
        if calls:
            for call in calls:
                tool_name = call.name
                arguments = call.args # 이것은 보통 딕셔너리입니다
                print(f"  Tool: {tool_name}, Args: {arguments}")
                # 애플리케이션이 이를 기반으로 실행을 디스패치할 수 있습니다
        ```
    === "Java"

        ```java
        import com.google.genai.types.FunctionCall;
        import com.google.common.collect.ImmutableList;
        import java.util.Map;
    
        ImmutableList<FunctionCall> calls = event.functionCalls(); // Event.java에서
        if (!calls.isEmpty()) {
          for (FunctionCall call : calls) {
            String toolName = call.name().get();
            // args는 Optional<Map<String, Object>>
            Map<String, Object> arguments = call.args().get();
                   System.out.println("  Tool: " + toolName + ", Args: " + arguments);
            // 애플리케이션이 이를 기반으로 실행을 디스패치할 수 있습니다
          }
        }
        ```

*   **Function Response 세부사항:**
    
    === "Python"
        ```python
        responses = event.get_function_responses()
        if responses:
            for response in responses:
                tool_name = response.name
                result_dict = response.response # 도구가 반환한 딕셔너리
                print(f"  Tool Result: {tool_name} -> {result_dict}")
        ```
    === "Java"

        ```java
        import com.google.genai.types.FunctionResponse;
        import com.google.common.collect.ImmutableList;
        import java.util.Map; 

        ImmutableList<FunctionResponse> responses = event.functionResponses(); // Event.java에서
        if (!responses.isEmpty()) {
            for (FunctionResponse response : responses) {
                String toolName = response.name().get();
                Map<String, String> result= response.response().get(); // 응답을 가져오기 전에 확인
                System.out.println("  Tool Result: " + toolName + " -> " + result);
            }
        }
        ```

*   **식별자:**
    *   `event.id`: 이 특정 이벤트 인스턴스의 고유 ID.
    *   `event.invocation_id`: 이 이벤트가 속한 전체 사용자-요청-최종-응답 주기의 ID. 로깅과 추적에 유용합니다.

### Actions와 부작용 감지

`event.actions` 객체는 발생했거나 발생해야 하는 변경사항을 신호합니다. 접근하기 전에 항상 `event.actions`와 그 필드/메서드가 존재하는지 확인하세요.

*   **상태 변경:** 이 이벤트를 생성한 단계 동안 세션 상태에서 수정된 키-값 쌍의 컬렉션을 제공합니다.
    
    === "Python"
        `delta = event.actions.state_delta` (`{key: value}` 쌍의 딕셔너리).
        ```python
        if event.actions and event.actions.state_delta:
            print(f"  State changes: {event.actions.state_delta}")
            # 필요시 로컬 UI나 애플리케이션 상태 업데이트
        ```
    === "Java"
        `ConcurrentMap<String, Object> delta = event.actions().stateDelta();`

        ```java
        import java.util.concurrent.ConcurrentMap;
        import com.google.adk.events.EventActions;

        EventActions actions = event.actions(); // event.actions()가 null이 아니라고 가정
        if (actions != null && actions.stateDelta() != null && !actions.stateDelta().isEmpty()) {
            ConcurrentMap<String, Object> stateChanges = actions.stateDelta();
            System.out.println("  State changes: " + stateChanges);
            // 필요시 로컬 UI나 애플리케이션 상태 업데이트
        }
        ```

*   **Artifact 저장:** 어떤 artifacts가 저장되었고 새로운 버전 번호(또는 관련 `Part` 정보)를 나타내는 컬렉션을 제공합니다.
    
    === "Python"
        `artifact_changes = event.actions.artifact_delta` (`{filename: version}` 딕셔너리).
        ```python
        if event.actions and event.actions.artifact_delta:
            print(f"  Artifacts saved: {event.actions.artifact_delta}")
            # UI가 artifact 목록을 새로고침할 수 있습니다
        ```
    === "Java"
        `ConcurrentMap<String, Part> artifactChanges = event.actions().artifactDelta();`
        
        ```java
        import java.util.concurrent.ConcurrentMap;
        import com.google.genai.types.Part;
        import com.google.adk.events.EventActions;

        EventActions actions = event.actions(); // event.actions()가 null이 아니라고 가정
        if (actions != null && actions.artifactDelta() != null && !actions.artifactDelta().isEmpty()) {
            ConcurrentMap<String, Part> artifactChanges = actions.artifactDelta();
            System.out.println("  Artifacts saved: " + artifactChanges);
            // UI가 artifact 목록을 새로고침할 수 있습니다
            // filename과 Part 세부사항을 얻기 위해 artifactChanges.entrySet()을 반복
        }
        ```

*   **제어 흐름 신호:** 불린 플래그나 문자열 값을 확인하세요:
    
    === "Python"
        *   `event.actions.transfer_to_agent` (문자열): 제어가 명명된 agent로 전달되어야 합니다.
        *   `event.actions.escalate` (불린): 루프가 종료되어야 합니다.
        *   `event.actions.skip_summarization` (불린): 도구 결과가 LLM에 의해 요약되지 않아야 합니다.
        ```python
        if event.actions:
            if event.actions.transfer_to_agent:
                print(f"  Signal: Transfer to {event.actions.transfer_to_agent}")
            if event.actions.escalate:
                print("  Signal: Escalate (terminate loop)")
            if event.actions.skip_summarization:
                print("  Signal: Skip summarization for tool result")
        ```
    === "Java"
        *   `event.actions().transferToAgent()` (`Optional<String>` 반환): 제어가 명명된 agent로 전달되어야 합니다.
        *   `event.actions().escalate()` (`Optional<Boolean>` 반환): 루프가 종료되어야 합니다.
        *   `event.actions().skipSummarization()` (`Optional<Boolean>` 반환): 도구 결과가 LLM에 의해 요약되지 않아야 합니다.

        ```java
        import com.google.adk.events.EventActions;
        import java.util.Optional;

        EventActions actions = event.actions(); // event.actions()가 null이 아니라고 가정
        if (actions != null) {
            Optional<String> transferAgent = actions.transferToAgent();
            if (transferAgent.isPresent()) {
                System.out.println("  Signal: Transfer to " + transferAgent.get());
            }

            Optional<Boolean> escalate = actions.escalate();
            if (escalate.orElse(false)) { // 또는 escalate.isPresent() && escalate.get()
                System.out.println("  Signal: Escalate (terminate loop)");
            }

            Optional<Boolean> skipSummarization = actions.skipSummarization();
            if (skipSummarization.orElse(false)) { // 또는 skipSummarization.isPresent() && skipSummarization.get()
                System.out.println("  Signal: Skip summarization for tool result");
            }
        }
        ```

### 이벤트가 "최종" 응답인지 결정하기

내장된 헬퍼 메서드 `event.is_final_response()`를 사용하여 턴에 대한 agent의 완전한 출력으로 표시하기에 적합한 이벤트를 식별하세요.

*   **목적:** 최종 사용자 대면 메시지에서 중간 단계들(도구 호출, 부분 스트리밍 텍스트, 내부 상태 업데이트)을 필터링합니다.
*   **언제 `True`인가?**
    1.  이벤트가 도구 결과(`function_response`)를 포함하고 `skip_summarization`이 `True`인 경우.
    2.  이벤트가 `is_long_running=True`로 표시된 도구에 대한 도구 호출(`function_call`)을 포함하는 경우. Java에서는 `longRunningToolIds` 리스트가 비어있지 않은지 확인하세요: 
        *   `event.longRunningToolIds().isPresent() && !event.longRunningToolIds().get().isEmpty()`가 `true`인 경우.
    3.  또는, 다음 **모든** 조건이 충족되는 경우:
        *   Function calls가 없음 (`get_function_calls()`가 비어있음).
        *   Function responses가 없음 (`get_function_responses()`가 비어있음).
        *   부분 스트림 청크가 아님 (`partial`이 `True`가 아님).
        *   추가 처리/표시가 필요할 수 있는 코드 실행 결과로 끝나지 않음.
*   **사용법:** 애플리케이션 로직에서 이벤트 스트림을 필터링하세요.

    === "Python"
        ```python
        # 의사코드: 애플리케이션에서 최종 응답 처리 (Python)
        # full_response_text = ""
        # async for event in runner.run_async(...):
        #     # 필요시 스트리밍 텍스트 누적...
        #     if event.partial and event.content and event.content.parts and event.content.parts[0].text:
        #         full_response_text += event.content.parts[0].text
        #
        #     # 최종, 표시 가능한 이벤트인지 확인
        #     if event.is_final_response():
        #         print("\n--- Final Output Detected ---")
        #         if event.content and event.content.parts and event.content.parts[0].text:
        #              # 스트림의 최종 부분인 경우, 누적된 텍스트 사용
        #              final_text = full_response_text + (event.content.parts[0].text if not event.partial else "")
        #              print(f"Display to user: {final_text.strip()}")
        #              full_response_text = "" # 누적기 재설정
        #         elif event.actions and event.actions.skip_summarization and event.get_function_responses():
        #              # 필요시 원시 도구 결과 표시 처리
        #              response_data = event.get_function_responses()[0].response
        #              print(f"Display raw tool result: {response_data}")
        #         elif hasattr(event, 'long_running_tool_ids') and event.long_running_tool_ids:
        #              print("Display message: Tool is running in background...")
        #         else:
        #              # 해당하는 경우 기타 유형의 최종 응답 처리
        #              print("Display: Final non-textual response or signal.")
        ```
    === "Java"
        ```java
        // 의사코드: 애플리케이션에서 최종 응답 처리 (Java)
        import com.google.adk.events.Event;
        import com.google.genai.types.Content;
        import com.google.genai.types.FunctionResponse;
        import java.util.Map;

        StringBuilder fullResponseText = new StringBuilder();
        runner.run(...).forEach(event -> { // 이벤트 스트림이라고 가정
             // 필요시 스트리밍 텍스트 누적...
             if (event.partial().orElse(false) && event.content().isPresent()) {
                 event.content().flatMap(Content::parts).ifPresent(parts -> {
                     if (!parts.isEmpty() && parts.get(0).text().isPresent()) {
                         fullResponseText.append(parts.get(0).text().get());
                    }
                 });
             }
        
             // 최종, 표시 가능한 이벤트인지 확인
             if (event.finalResponse()) { // Event.java의 메서드 사용
                 System.out.println("\n--- Final Output Detected ---");
                 if (event.content().isPresent() &&
                     event.content().flatMap(Content::parts).map(parts -> !parts.isEmpty() && parts.get(0).text().isPresent()).orElse(false)) {
                     // 스트림의 최종 부분인 경우, 누적된 텍스트 사용
                     String eventText = event.content().get().parts().get().get(0).text().get();
                     String finalText = fullResponseText.toString() + (event.partial().orElse(false) ? "" : eventText);
                     System.out.println("Display to user: " + finalText.trim());
                     fullResponseText.setLength(0); // 누적기 재설정
                 } else if (event.actions() != null && event.actions().skipSummarization().orElse(false)
                            && !event.functionResponses().isEmpty()) {
                     // 필요시 원시 도구 결과 표시 처리,
                     // 특히 finalResponse()가 다른 조건으로 인해 true였거나
                     // finalResponse()와 관계없이 건너뛴 요약 결과를 표시하려는 경우
                     Map<String, Object> responseData = event.functionResponses().get(0).response().get();
                     System.out.println("Display raw tool result: " + responseData);
                 } else if (event.longRunningToolIds().isPresent() && !event.longRunningToolIds().get().isEmpty()) {
                     // 이 경우는 event.finalResponse()에 의해 처리됩니다
                     System.out.println("Display message: Tool is running in background...");
                 } else {
                     // 해당하는 경우 기타 유형의 최종 응답 처리
                     System.out.println("Display: Final non-textual response or signal.");
                 }
             }
         });
        ```

이벤트의 이러한 측면을 주의 깊게 검토함으로써, ADK 시스템을 통해 흐르는 풍부한 정보에 적절히 반응하는 견고한 애플리케이션을 구축할 수 있습니다.

## 이벤트가 흐르는 방식: 생성과 처리

이벤트는 다양한 지점에서 생성되고 프레임워크에 의해 체계적으로 처리됩니다. 이 흐름을 이해하면 액션과 히스토리가 어떻게 관리되는지 명확해집니다.

*   **생성 소스:**
    *   **사용자 입력:** `Runner`는 일반적으로 초기 사용자 메시지나 대화 중간 입력을 `author='user'`인 `Event`로 래핑합니다.
    *   **Agent 로직:** Agents (`BaseAgent`, `LlmAgent`)는 응답을 전달하거나 액션을 신호하기 위해 명시적으로 `yield Event(...)` 객체를 생성합니다 (`author=self.name` 설정).
    *   **LLM 응답:** ADK 모델 통합 레이어는 원시 LLM 출력(텍스트, function calls, 오류)을 호출한 agent가 작성한 `Event` 객체로 변환합니다.
    *   **도구 결과:** 도구가 실행된 후, 프레임워크는 `function_response`를 포함하는 `Event`를 생성합니다. `author`는 일반적으로 도구를 요청한 agent이고, LLM 히스토리를 위해 `content` 내부의 `role`은 `'user'`로 설정됩니다.


*   **처리 흐름:**
    1.  **Yield/Return:** 이벤트가 생성되고 소스에 의해 yield(Python)되거나 return/emit(Java)됩니다.
    2.  **Runner 수신:** agent를 실행하는 메인 `Runner`가 이벤트를 수신합니다.
    3.  **SessionService 처리:** `Runner`가 이벤트를 구성된 `SessionService`에 전송합니다. 이것은 중요한 단계입니다:
        *   **델타 적용:** 서비스는 `event.actions.state_delta`를 `session.state`에 병합하고 `event.actions.artifact_delta`를 기반으로 내부 레코드를 업데이트합니다. (참고: 실제 artifact *저장*은 일반적으로 `context.save_artifact`가 호출되었을 때 더 일찍 발생했습니다).
        *   **메타데이터 완료:** 존재하지 않는 경우 고유한 `event.id`를 할당하고, `event.timestamp`를 업데이트할 수 있습니다.
        *   **히스토리에 지속:** 처리된 이벤트를 `session.events` 리스트에 추가합니다.
    4.  **외부 Yield:** `Runner`가 처리된 이벤트를 호출 애플리케이션(예: `runner.run_async`를 호출한 코드)으로 외부에 yield(Python)하거나 return/emit(Java)합니다.

이 흐름은 상태 변경과 히스토리가 각 이벤트의 통신 콘텐츠와 함께 일관되게 기록되도록 보장합니다.


## 일반적인 이벤트 예시 (설명적 패턴)

스트림에서 볼 수 있는 일반적인 이벤트들의 간결한 예시들입니다:

*   **사용자 입력:**
    ```json
    {
      "author": "user",
      "invocation_id": "e-xyz...",
      "content": {"parts": [{"text": "Book a flight to London for next Tuesday"}]}
      // actions는 보통 비어있음
    }
    ```
*   **Agent 최종 텍스트 응답:** (`is_final_response() == True`)
    ```json
    {
      "author": "TravelAgent",
      "invocation_id": "e-xyz...",
      "content": {"parts": [{"text": "Okay, I can help with that. Could you confirm the departure city?"}]},
      "partial": false,
      "turn_complete": true
      // actions는 state delta 등을 가질 수 있음
    }
    ```
*   **Agent 스트리밍 텍스트 응답:** (`is_final_response() == False`)
    ```json
    {
      "author": "SummaryAgent",
      "invocation_id": "e-abc...",
      "content": {"parts": [{"text": "The document discusses three main points:"}]},
      "partial": true,
      "turn_complete": false
    }
    // ... 더 많은 partial=True 이벤트들이 따라옴 ...
    ```
*   **도구 호출 요청 (LLM에 의해):** (`is_final_response() == False`)
    ```json
    {
      "author": "TravelAgent",
      "invocation_id": "e-xyz...",
      "content": {"parts": [{"function_call": {"name": "find_airports", "args": {"city": "London"}}}]}
      // actions는 보통 비어있음
    }
    ```
*   **도구 결과 제공 (LLM에게):** (`is_final_response()`는 `skip_summarization`에 따라 다름)
    ```json
    {
      "author": "TravelAgent", // Author는 호출을 요청한 agent
      "invocation_id": "e-xyz...",
      "content": {
        "role": "user", // LLM 히스토리를 위한 Role
        "parts": [{"function_response": {"name": "find_airports", "response": {"result": ["LHR", "LGW", "STN"]}}}]
      }
      // actions는 skip_summarization=True를 가질 수 있음
    }
    ```
*   **상태/Artifact 업데이트만:** (`is_final_response() == False`)
    ```json
    {
      "author": "InternalUpdater",
      "invocation_id": "e-def...",
      "content": null,
      "actions": {
        "state_delta": {"user_status": "verified"},
        "artifact_delta": {"verification_doc.pdf": 2}
      }
    }
    ```
*   **Agent 전송 신호:** (`is_final_response() == False`)
    ```json
    {
      "author": "OrchestratorAgent",
      "invocation_id": "e-789...",
      "content": {"parts": [{"function_call": {"name": "transfer_to_agent", "args": {"agent_name": "BillingAgent"}}}]},
      "actions": {"transfer_to_agent": "BillingAgent"} // 프레임워크에 의해 추가됨
    }
    ```
*   **루프 에스컬레이션 신호:** (`is_final_response() == False`)
    ```json
    {
      "author": "CheckerAgent",
      "invocation_id": "e-loop...",
      "content": {"parts": [{"text": "Maximum retries reached."}]}, // 선택적 콘텐츠
      "actions": {"escalate": true}
    }
    ```

## 추가 컨텍스트와 이벤트 세부사항

핵심 개념을 넘어서, 특정 사용 사례에 중요한 컨텍스트와 이벤트에 대한 몇 가지 구체적인 세부사항들이 있습니다:

1.  **`ToolContext.function_call_id` (도구 액션 연결):**
    *   LLM이 도구(FunctionCall)를 요청할 때, 그 요청에는 ID가 있습니다. 도구 함수에 제공되는 `ToolContext`에는 이 `function_call_id`가 포함됩니다.
    *   **중요성:** 이 ID는 인증과 같은 액션을 이를 시작한 특정 도구 요청에 연결하는 데 중요합니다. 특히 한 턴에 여러 도구가 호출되는 경우에 그렇습니다. 프레임워크는 내부적으로 이 ID를 사용합니다.

2.  **상태/Artifact 변경사항이 기록되는 방식:**
    *   `CallbackContext`나 `ToolContext`를 사용하여 상태를 수정하거나 artifact를 저장할 때, 이러한 변경사항은 즉시 지속적 저장소에 기록되지 않습니다.
    *   대신, 이들은 `EventActions` 객체 내의 `state_delta`와 `artifact_delta` 필드를 채웁니다.
    *   이 `EventActions` 객체는 변경 후 생성된 *다음 이벤트*(예: agent의 응답이나 도구 결과 이벤트)에 첨부됩니다.
    *   `SessionService.append_event` 메서드는 들어오는 이벤트에서 이러한 델타를 읽고 세션의 지속적 상태와 artifact 레코드에 적용합니다. 이는 변경사항이 이벤트 스트림에 시간순으로 연결되도록 보장합니다.

3.  **상태 범위 접두사 (`app:`, `user:`, `temp:`):**
    *   `context.state`를 통해 상태를 관리할 때, 선택적으로 접두사를 사용할 수 있습니다:
        *   `app:my_setting`: 전체 애플리케이션과 관련된 상태를 제안합니다 (지속적인 `SessionService` 필요).
        *   `user:user_preference`: 세션에 걸쳐 특정 사용자와 관련된 상태를 제안합니다 (지속적인 `SessionService` 필요).
        *   `temp:intermediate_result` 또는 접두사 없음: 일반적으로 현재 호출에 대한 세션별 또는 임시 상태입니다.
    *   기본 `SessionService`는 지속성을 위해 이러한 접두사가 어떻게 처리되는지 결정합니다.

4.  **오류 이벤트:**
    *   `Event`는 오류를 나타낼 수 있습니다. `event.error_code`와 `event.error_message` 필드(`LlmResponse`에서 상속됨)를 확인하세요.
    *   오류는 LLM(예: 안전 필터, 리소스 제한)에서 발생할 수 있거나, 도구가 치명적으로 실패하는 경우 프레임워크에 의해 패키징될 수 있습니다. 일반적인 도구별 오류에 대해서는 도구 `FunctionResponse` 콘텐츠를 확인하세요.
    ```json
    // 예시 오류 이벤트 (개념적)
    {
      "author": "LLMAgent",
      "invocation_id": "e-err...",
      "content": null,
      "error_code": "SAFETY_FILTER_TRIGGERED",
      "error_message": "Response blocked due to safety settings.",
      "actions": {}
    }
    ```

이러한 세부사항들은 이벤트 스트림 내에서 도구 인증, 상태 지속성 범위, 오류 처리와 관련된 고급 사용 사례에 대한 더 완전한 그림을 제공합니다.

## 이벤트 작업을 위한 모범 사례

ADK 애플리케이션에서 이벤트를 효과적으로 사용하려면:

*   **명확한 저작권:** 사용자 정의 agent를 구축할 때, 히스토리에서 agent 액션의 올바른 귀속을 보장하세요. 프레임워크는 일반적으로 LLM/도구 이벤트에 대해 저작권을 올바르게 처리합니다.
    
    === "Python"
        `BaseAgent` 서브클래스에서 `yield Event(author=self.name, ...)`를 사용하세요.
    === "Java"
        사용자 정의 agent 로직에서 `Event`를 구성할 때, 예를 들어 author를 설정하세요: `Event.builder().author(this.getAgentName()) // ... .build();`

*   **의미적 콘텐츠 & 액션:** 핵심 메시지/데이터(텍스트, function call/response)에는 `event.content`를 사용하세요. 부작용(상태/artifact 델타)이나 제어 흐름(`transfer`, `escalate`, `skip_summarization`) 신호에는 `event.actions`를 특별히 사용하세요.
*   **멱등성 인식:** `SessionService`가 `event.actions`에서 신호된 상태/artifact 변경사항을 적용할 책임이 있다는 것을 이해하세요. ADK 서비스는 일관성을 목표로 하지만, 애플리케이션 로직이 이벤트를 재처리하는 경우 잠재적인 다운스트림 효과를 고려하세요.
*   **`is_final_response()` 사용:** 완전하고 사용자 대면 텍스트 응답을 식별하기 위해 애플리케이션/UI 레이어에서 이 헬퍼 메서드에 의존하세요. 그 로직을 수동으로 복제하지 마세요.
*   **히스토리 활용:** 세션의 이벤트 리스트는 주요 디버깅 도구입니다. 실행을 추적하고 문제를 진단하기 위해 저자, 콘텐츠, 액션의 시퀀스를 검토하세요.
*   **메타데이터 사용:** 단일 사용자 상호작용 내의 모든 이벤트를 상관시키기 위해 `invocation_id`를 사용하세요. 특정하고 고유한 발생을 참조하기 위해 `event.id`를 사용하세요.

이벤트를 명확한 목적을 가진 구조화된 메시지로 취급하는 것이 ADK에서 복잡한 agent 동작을 구축, 디버깅, 관리하는 핵심입니다.