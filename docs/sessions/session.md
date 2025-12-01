# Session: 개별 대화 추적

## 요약

이 문서는 ADK의 `Session` 객체에 대해 설명합니다.

`Session`은 사용자와 agent 간의 개별 대화 스레드를 추적하고 관리하는 핵심 객체입니다.


주요 내용:
- **Session 객체 구조**: ID, app_name, userId, events, state, lastUpdateTime 등의 속성
- **SessionService**: Session의 전체 라이프사이클을 관리하는 서비스
- **구현 옵션**: InMemorySessionService, VertexAiSessionService, DatabaseSessionService
- **Session 라이프사이클**: 생성부터 삭제까지의 전체 과정

Session은 대화의 연속성을 보장하고 컨텍스트를 유지하는 핵심 메커니즘으로, agent가 이전 대화 내용을 기억하고 상태를 관리할 수 있게 해줍니다.


---

소개에 이어서 `Session`에 대해 자세히 살펴보겠습니다.
"대화 스레드"라는 개념을 다시 생각해보세요.
모든 텍스트 메시지를 처음부터 시작하지 않는 것처럼, agent는 진행 중인 상호작용에 대한 컨텍스트가 필요합니다.
**`Session`**은 이러한 개별 대화 스레드를 추적하고 관리하도록 특별히 설계된 ADK 객체입니다.


## `Session` 객체

사용자가 agent와 상호작용을 시작하면, 
`SessionService`가 `Session` 객체(`google.adk.sessions.Session`)를 생성합니다.

이 객체는 *해당 특정 채팅 스레드*와 관련된 모든 것을 담고 있는 컨테이너 역할을 합니다.

주요 속성들은 다음과 같습니다:

*   **식별 (`id`, `appName`, `userId`):** 대화에 대한 고유 라벨입니다.

    * `id`: *이 특정* 대화 스레드에 대한 고유 식별자로, 나중에 검색하는 데 필수적입니다.
    SessionService 객체는 여러 `Session`을 처리할 수 있습니다.
    이 필드는 우리가 참조하는 특정 session 객체를 식별합니다.
    예: "test_id_modification".

    * `app_name`: 이 대화가 속한 agent 애플리케이션을 식별합니다.
    예: "id_modifier_workflow".

    *   `userId`: 대화를 특정 사용자와 연결합니다.

*   **기록 (`events`):** 이 특정 스레드 내에서 발생한 모든 상호작용의 연대순 시퀀스입니다.
    (`Event` 객체 – 사용자 메시지, agent 응답, 도구 액션).

*   **Session State (`state`):** *이 특정, 진행 중인 대화에만* 관련된 임시 데이터를 저장하는 공간입니다.
이는 상호작용 중 agent를 위한 스크래치패드 역할을 합니다.
`state`를 사용하고 관리하는 방법은 다음 섹션에서 자세히 다룰 예정입니다.

*   **활동 추적 (`lastUpdateTime`):** 이 대화 스레드에서 마지막으로 이벤트가 발생한 시간을 나타내는 타임스탬프입니다.


### 예제: Session 속성 검토


=== "Python"

       ```py
        from google.adk.sessions import InMemorySessionService, Session
    
        # 속성을 검토하기 위한 간단한 session 생성
        temp_service = InMemorySessionService()
        example_session = await temp_service.create_session(
            app_name="my_app",
            user_id="example_user",
            state={"initial_key": "initial_value"} # State는 초기화될 수 있음
        )

        print(f"--- Session 속성 검토 ---")
        print(f"ID (`id`):                {example_session.id}")
        print(f"애플리케이션 이름 (`app_name`): {example_session.app_name}")
        print(f"사용자 ID (`user_id`):         {example_session.user_id}")
        print(f"상태 (`state`):           {example_session.state}") # 참고: 여기서는 초기 상태만 표시됨
        print(f"이벤트 (`events`):         {example_session.events}") # 처음에는 비어있음
        print(f"마지막 업데이트 (`last_update_time`): {example_session.last_update_time:.2f}")
        print(f"---------------------------------")

        # 정리 (이 예제에서는 선택사항)
        temp_service = await temp_service.delete_session(app_name=example_session.app_name,
                                    user_id=example_session.user_id, session_id=example_session.id)
        print("temp_service의 최종 상태 - ", temp_service)
       ```

*(**참고:** 위에 표시된 상태는 초기 상태일 뿐입니다.
상태 업데이트는 State 섹션에서 논의한 대로 이벤트를 통해 발생합니다.)*


## `SessionService`로 Session 관리

위에서 보았듯이, 일반적으로 `Session` 객체를 직접 생성하거나 관리하지 않습니다.
대신 **`SessionService`**를 사용합니다.
이 서비스는 대화 세션의 전체 라이프사이클을 담당하는 중앙 관리자 역할을 합니다.


핵심 책임은 다음과 같습니다:

*   **새 대화 시작:** 사용자가 상호작용을 시작할 때 새로운 `Session` 객체를 생성합니다.

*   **기존 대화 재개:** agent가 중단된 지점에서 계속할 수 있도록 특정 `Session`을 검색합니다 (ID 사용).

*   **진행 상황 저장:** 세션의 기록에 새로운 상호작용(`Event` 객체)을 추가합니다.

이는 세션 `state`가 업데이트되는 메커니즘이기도 합니다 (`State` 섹션에서 더 자세히 다룸).

*   **대화 목록:** 특정 사용자와 애플리케이션에 대한 활성 세션 스레드를 찾습니다.

*   **정리:** 대화가 끝나거나 더 이상 필요하지 않을 때 `Session` 객체와 관련 데이터를 삭제합니다.


## `SessionService` 구현

ADK는 다양한 `SessionService` 구현을 제공하여 요구사항에 가장 적합한 저장소 백엔드를 선택할 수 있게 합니다:


1.  **`InMemorySessionService`**

    *   **작동 방식:** 모든 세션 데이터를 애플리케이션의 메모리에 직접 저장합니다.

    *   **지속성:** 없음.

    **애플리케이션이 재시작되면 모든 대화 데이터가 손실됩니다.**

    *   **요구사항:** 추가적인 것이 필요하지 않습니다.

    *   **최적 용도:** 빠른 개발, 로컬 테스트, 예제, 그리고 장기 지속성이 필요하지 않은 시나리오입니다.


    === "Python"
    
           ```py
            from google.adk.sessions import InMemorySessionService
            session_service = InMemorySessionService()
           ```


2.  **`VertexAiSessionService`**

    *   **작동 방식:** 세션 관리를 위해 API 호출을 통해 Google Cloud Vertex AI 인프라를 사용합니다.

    *   **지속성:** 예.

    데이터는 [Vertex AI Agent Engine](https://google.github.io/adk-docs/deploy/agent-engine/)을 통해 안정적이고 확장 가능하게 관리됩니다.

    *   **요구사항:**
        *   Google Cloud 프로젝트 (`pip install vertexai`)

        *   이 [단계](https://cloud.google.com/vertex-ai/docs/pipelines/configure-project#storage)에 따라 구성할 수 있는 Google Cloud 저장소 버킷.

        *   이 [튜토리얼](https://google.github.io/adk-docs/deploy/agent-engine/)을 따라 설정할 수 있는 Reasoning Engine 리소스 이름/ID.

        *   Google Cloud 프로젝트가 없고 VertexAiSessionService를 무료로 사용해보고 싶다면, [Session과 Memory를 무료로 사용하는 방법](express-mode.md)을 참조하세요.

    *   **최적 용도:** Google Cloud에 배포된 확장 가능한 프로덕션 애플리케이션, 특히 다른 Vertex AI 기능과 통합할 때.


    === "Python"
    
           ```py
           # 요구사항: pip install google-adk[vertexai]
           # GCP 설정 및 인증 추가
           from google.adk.sessions import VertexAiSessionService

           PROJECT_ID = "your-gcp-project-id"
           LOCATION = "us-central1"
           # 이 서비스와 함께 사용되는 app_name은 Reasoning Engine ID 또는 이름이어야 함
           REASONING_ENGINE_APP_NAME = "projects/your-gcp-project-id/locations/us-central1/reasoningEngines/your-engine-id"

           session_service = VertexAiSessionService(project=PROJECT_ID, location=LOCATION)
           # 서비스 메서드를 호출할 때 REASONING_ENGINE_APP_NAME 사용, 예:
           # session_service = await session_service.create_session(app_name=REASONING_ENGINE_APP_NAME, ...)
           ```


3.  **`DatabaseSessionService`**

    ![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="이 기능은 현재 Python에서 사용 가능합니다. Java 지원은 계획 중입니다."}

    *   **작동 방식:** 관계형 데이터베이스(예: PostgreSQL, MySQL, SQLite)에 연결하여 세션 데이터를 테이블에 지속적으로 저장합니다.

    *   **지속성:** 예.

    데이터는 애플리케이션 재시작 후에도 유지됩니다.

    *   **요구사항:** 구성된 데이터베이스.

    *   **최적 용도:** 직접 관리하는 안정적이고 지속적인 저장소가 필요한 애플리케이션.


    ```py
    from google.adk.sessions import DatabaseSessionService
    # 로컬 SQLite 파일을 사용한 예제:
    db_url = "sqlite:///./my_agent_data.db"
    session_service = DatabaseSessionService(db_url=db_url)
    ```

올바른 `SessionService`를 선택하는 것은 agent의 대화 기록과 임시 데이터가 어떻게 저장되고 지속되는지를 정의하는 핵심입니다.


## Session 라이프사이클

<img src="../../assets/session_lifecycle.png" alt="Session lifecycle">

다음은 대화 턴 중에 `Session`과 `SessionService`가 함께 작동하는 간소화된 흐름입니다:


1.  **시작 또는 재개:** 애플리케이션은 `SessionService`를 사용하여 `create_session` (새 채팅용)을 하거나 기존 세션 ID를 사용해야 합니다.

2.  **컨텍스트 제공:** `Runner`가 적절한 서비스 메서드에서 적절한 `Session` 객체를 가져와서 agent가 해당 Session의 `state`와 `events`에 액세스할 수 있게 합니다.

3.  **Agent 처리:** 사용자가 agent에게 쿼리로 프롬프트를 보냅니다.

agent는 쿼리와 잠재적으로 세션 `state` 및 `events` 기록을 분석하여 응답을 결정합니다.

4.  **응답 및 상태 업데이트:** agent가 응답을 생성합니다 (그리고 잠재적으로 `state`에서 업데이트될 데이터를 플래그로 표시).

`Runner`가 이를 `Event`로 패키징합니다.

5.  **상호작용 저장:** `Runner`가 `session`과 새로운 `event`를 인수로 하여 `sessionService.append_event(session, event)`를 호출합니다.

서비스가 `Event`를 기록에 추가하고 이벤트 내의 정보를 기반으로 저장소에서 세션의 `state`를 업데이트합니다.

세션의 `last_update_time`도 업데이트됩니다.

6.  **다음 턴 준비:** agent의 응답이 사용자에게 전달됩니다.

업데이트된 `Session`이 이제 `SessionService`에 의해 저장되어 다음 턴을 위해 준비됩니다 (일반적으로 현재 세션에서 대화의 연속으로 1단계에서 사이클을 다시 시작).

7.  **대화 종료:** 대화가 끝나면 애플리케이션이 더 이상 필요하지 않은 경우 저장된 세션 데이터를 정리하기 위해 `sessionService.delete_session(...)`을 호출합니다.


이 사이클은 `SessionService`가 각 `Session` 객체와 관련된 기록과 상태를 관리하여 대화 연속성을 보장하는 방법을 보여줍니다.

