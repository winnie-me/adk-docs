# Testing your Agents

## 📋 요약

이 문서는 ADK agent를 배포하기 전에 테스트하는 방법에 대한 가이드입니다. 개발 환경에서 agent를 테스트하는 가장 쉬운 방법은 ADK API server를 사용하는 것입니다.

### 주요 내용:

**1. 로컬 테스트**:
- ADK API server 실행 (`adk api_server`)
- 세션 생성 및 관리
- `/run` 또는 `/run_sse` 엔드포인트를 통한 쿼리 전송

**2. API 엔드포인트**:
- **세션 관리**: 생성, 조회, 삭제
- **Agent 실행**: 단일 응답 (`/run`) 및 스트리밍 (`/run_sse`)
- **유틸리티**: 사용 가능한 agent 목록 조회

**3. 테스트 방법**:
- cURL 명령어를 통한 API 테스트
- Base64 인코딩된 파일 전송
- 토큰 레벨 스트리밍 활성화

**4. 디버깅 도구**:
- Swagger UI를 통한 인터랙티브 API 문서
- Comet Opik 통합을 통한 관찰성 도구

**5. 배포 준비**:
- Agent Engine 또는 Cloud Run 배포 옵션

이 가이드를 통해 agent가 의도한 대로 작동하는지 확인하고 배포 전에 철저히 테스트할 수 있습니다.

---

Before you deploy your agent, you should test it to ensure that it is working as
intended. The easiest way to test your agent in your development environment is
to use the ADK API server.

=== "Python"

    ```py
    adk api_server
    ```

=== "Java"

    포트 번호를 업데이트해야 합니다.

    ```java
    mvn compile exec:java \
         -Dexec.args="--adk.agents.source-dir=src/main/java/agents --server.port=8080"
    ```
    Java에서는 Dev UI와 API server가 함께 번들로 제공됩니다.

이 명령어는 로컬 웹 서버를 시작하며, 여기서 cURL 명령어를 실행하거나 API 요청을 보내서 agent를 테스트할 수 있습니다.

!!! tip "고급 사용법 및 디버깅"

    사용 가능한 모든 엔드포인트, 요청/응답 형식, 디버깅 팁(인터랙티브 API 문서 사용법 포함)에 대한 완전한 참조는 아래의 **ADK API Server 가이드**를 참조하세요.

## 로컬 테스트

로컬 테스트는 로컬 웹 서버를 시작하고, 세션을 생성하고, agent에게 쿼리를 보내는 것을 포함합니다. 먼저 올바른 작업 디렉토리에 있는지 확인하세요:

```console
parent_folder/
└── my_sample_agent/
    └── agent.py (or Agent.java)
```

**로컬 서버 시작**

다음으로, 위에 나열된 명령어를 사용하여 로컬 서버를 시작하세요.

출력은 다음과 유사하게 나타날 것입니다:

=== "Python"

    ```shell
    INFO:     Started server process [12345]
    INFO:     Waiting for application startup.
    INFO:     Application startup complete.
    INFO:     Uvicorn running on http://localhost:8000 (Press CTRL+C to quit)
    ```

=== "Java"

    ```shell
    2025-05-13T23:32:08.972-06:00  INFO 37864 --- [ebServer.main()] o.s.b.w.embedded.tomcat.TomcatWebServer  : Tomcat started on port 8080 (http) with context path '/'
    2025-05-13T23:32:08.980-06:00  INFO 37864 --- [ebServer.main()] com.google.adk.web.AdkWebServer          : Started AdkWebServer in 1.15 seconds (process running for 2.877)
    2025-05-13T23:32:08.981-06:00  INFO 37864 --- [ebServer.main()] com.google.adk.web.AdkWebServer          : AdkWebServer application started successfully.
    ```

서버가 이제 로컬에서 실행 중입니다. 모든 후속 명령어에서 올바른 **_포트 번호_**를 사용해야 합니다.

**새 세션 생성**

API 서버가 여전히 실행 중인 상태에서 새 터미널 창이나 탭을 열고 다음을 사용하여 agent와 새 세션을 생성하세요:

```shell
curl -X POST http://localhost:8000/apps/my_sample_agent/users/u_123/sessions/s_123 \
  -H "Content-Type: application/json" \
  -d '{"state": {"key1": "value1", "key2": 42}}'
```

무엇이 일어나고 있는지 분석해보겠습니다:

* `http://localhost:8000/apps/my_sample_agent/users/u_123/sessions/s_123`: 이것은 agent 폴더의 이름인 `my_sample_agent` agent에 대해 사용자 ID (`u_123`)와 세션 ID (`s_123`)에 대한 새 세션을 생성합니다. `my_sample_agent`를 agent 폴더의 이름으로 교체할 수 있습니다. `u_123`을 특정 사용자 ID로, `s_123`을 특정 세션 ID로 교체할 수 있습니다.
* `{"state": {"key1": "value1", "key2": 42}}`: 이것은 선택사항입니다. 세션을 생성할 때 agent의 기존 상태(dict)를 사용자 정의하는 데 사용할 수 있습니다.

세션이 성공적으로 생성되었다면 세션 정보를 반환해야 합니다. 출력은 다음과 유사하게 나타날 것입니다:

```json
{"id":"s_123","appName":"my_sample_agent","userId":"u_123","state":{"key1":"value1","key2":42},"events":[],"lastUpdateTime":1743711430.022186}
```

!!! info

    정확히 같은 사용자 ID와 세션 ID로 여러 세션을 생성할 수 없습니다. 시도하면 다음과 같은 응답을 볼 수 있습니다:
    `{"detail":"Session already exists: s_123"}`. 이를 해결하려면 해당 세션(예: `s_123`)을 삭제하거나 다른 세션 ID를 선택할 수 있습니다.

**쿼리 전송**

agent에게 POST를 통해 쿼리를 보내는 두 가지 방법이 있습니다: `/run` 또는 `/run_sse` 경로를 통해.

* `POST http://localhost:8000/run`: 모든 이벤트를 목록으로 수집하고 한 번에 목록을 반환합니다. 대부분의 사용자에게 적합합니다 (확실하지 않다면 이것을 사용하는 것을 권장합니다).
* `POST http://localhost:8000/run_sse`: Server-Sent-Events로 반환되며, 이는 이벤트 객체의 스트림입니다. 이벤트가 사용 가능해지는 즉시 알림을 받고 싶은 사용자에게 적합합니다. `/run_sse`와 함께 `streaming`을 `true`로 설정하여 토큰 레벨 스트리밍을 활성화할 수도 있습니다.

**`/run` 사용**

```shell
curl -X POST http://localhost:8000/run \
-H "Content-Type: application/json" \
-d '{
"app_name": "my_sample_agent",
"user_id": "u_123",
"session_id": "s_123",
"new_message": {
    "role": "user",
    "parts": [{
    "text": "Hey whats the weather in new york today"
    }]
}
}'
```

`/run`을 사용하면 동시에 모든 이벤트의 전체 출력을 목록으로 볼 수 있으며, 다음과 유사하게 나타날 것입니다:

```json
[{"content":{"parts":[{"functionCall":{"id":"af-e75e946d-c02a-4aad-931e-49e4ab859838","args":{"city":"new york"},"name":"get_weather"}}],"role":"model"},"invocationId":"e-71353f1e-aea1-4821-aa4b-46874a766853","author":"weather_time_agent","actions":{"stateDelta":{},"artifactDelta":{},"requestedAuthConfigs":{}},"longRunningToolIds":[],"id":"2Btee6zW","timestamp":1743712220.385936},{"content":{"parts":[{"functionResponse":{"id":"af-e75e946d-c02a-4aad-931e-49e4ab859838","name":"get_weather","response":{"status":"success","report":"The weather in New York is sunny with a temperature of 25 degrees Celsius (41 degrees Fahrenheit)."}}}],"role":"user"},"invocationId":"e-71353f1e-aea1-4821-aa4b-46874a766853","author":"weather_time_agent","actions":{"stateDelta":{},"artifactDelta":{},"requestedAuthConfigs":{}},"id":"PmWibL2m","timestamp":1743712221.895042},{"content":{"parts":[{"text":"OK. The weather in New York is sunny with a temperature of 25 degrees Celsius (41 degrees Fahrenheit).\n"}],"role":"model"},"invocationId":"e-71353f1e-aea1-4821-aa4b-46874a766853","author":"weather_time_agent","actions":{"stateDelta":{},"artifactDelta":{},"requestedAuthConfigs":{}},"id":"sYT42eVC","timestamp":1743712221.899018}]
```

**`/run_sse` 사용**

```shell
curl -X POST http://localhost:8000/run_sse \
-H "Content-Type: application/json" \
-d '{
"app_name": "my_sample_agent",
"user_id": "u_123",
"session_id": "s_123",
"new_message": {
    "role": "user",
    "parts": [{
    "text": "Hey whats the weather in new york today"
    }]
},
"streaming": false
}'
```

토큰 레벨 스트리밍을 활성화하기 위해 `streaming`을 `true`로 설정할 수 있으며, 이는 응답이 여러 청크로 반환되고 출력이 다음과 유사하게 나타날 것을 의미합니다:


```shell
data: {"content":{"parts":[{"functionCall":{"id":"af-f83f8af9-f732-46b6-8cb5-7b5b73bbf13d","args":{"city":"new york"},"name":"get_weather"}}],"role":"model"},"invocationId":"e-3f6d7765-5287-419e-9991-5fffa1a75565","author":"weather_time_agent","actions":{"stateDelta":{},"artifactDelta":{},"requestedAuthConfigs":{}},"longRunningToolIds":[],"id":"ptcjaZBa","timestamp":1743712255.313043}

data: {"content":{"parts":[{"functionResponse":{"id":"af-f83f8af9-f732-46b6-8cb5-7b5b73bbf13d","name":"get_weather","response":{"status":"success","report":"The weather in New York is sunny with a temperature of 25 degrees Celsius (41 degrees Fahrenheit)."}}}],"role":"user"},"invocationId":"e-3f6d7765-5287-419e-9991-5fffa1a75565","author":"weather_time_agent","actions":{"stateDelta":{},"artifactDelta":{},"requestedAuthConfigs":{}},"id":"5aocxjaq","timestamp":1743712257.387306}

data: {"content":{"parts":[{"text":"OK. The weather in New York is sunny with a temperature of 25 degrees Celsius (41 degrees Fahrenheit).\n"}],"role":"model"},"invocationId":"e-3f6d7765-5287-419e-9991-5fffa1a75565","author":"weather_time_agent","actions":{"stateDelta":{},"artifactDelta":{},"requestedAuthConfigs":{}},"id":"rAnWGSiV","timestamp":1743712257.391317}
```
**`/run` 또는 `/run_sse`를 사용하여 base64 인코딩된 파일로 쿼리 전송**

```shell
curl -X POST http://localhost:8000/run \
--H 'Content-Type: application/json' \
--d '{
   "appName":"my_sample_agent",
   "userId":"u_123",
   "sessionId":"s_123",
   "newMessage":{
      "role":"user",
      "parts":[
         {
            "text":"Describe this image"
         },
         {
            "inlineData":{
               "displayName":"my_image.png",
               "data":"iVBORw0KGgoAAAANSUhEUgAAAgAAAAIACAYAAAD0eNT6AAAACXBIWXMAAAsTAAALEwEAmpw...",
               "mimeType":"image/png"
            }
         }
      ]
   },
   "streaming":false
}'
```

!!! info

    `/run_sse`를 사용하는 경우, 이벤트가 사용 가능해지는 즉시 각 이벤트를 볼 수 있습니다.

## 통합

ADK는 [Callbacks](../callbacks/index.md)를 사용하여 서드파티 관찰성 도구와 통합합니다. 이러한 통합은 agent 호출 및 상호작용의 상세한 추적을 캡처하며, 이는 동작 이해, 문제 디버깅 및 성능 평가에 중요합니다.

* [Comet Opik](https://github.com/comet-ml/opik)은 [ADK를 네이티브로 지원](https://www.comet.com/docs/opik/tracing/integrations/adk)하는 오픈소스 LLM 관찰성 및 평가 플랫폼입니다.

## Agent 배포

이제 agent의 로컬 작동을 확인했으므로 agent 배포로 넘어갈 준비가 되었습니다! agent를 배포하는 몇 가지 방법이 있습니다:

* [Agent Engine](../deploy/agent-engine.md)에 배포하여 Google Cloud의 Vertex AI에서 관리형 서비스로 ADK agent를 배포하는 가장 쉬운 방법입니다.
* [Cloud Run](../deploy/cloud-run.md)에 배포하여 Google Cloud의 서버리스 아키텍처를 사용하여 agent를 확장하고 관리하는 방법을 완전히 제어할 수 있습니다.


## ADK API Server

ADK API Server는 agent를 RESTful API를 통해 노출하는 사전 패키지된 [FastAPI](https://fastapi.tiangolo.com/) 웹 서버입니다. 이는 로컬 테스트 및 개발을 위한 주요 도구로, 배포하기 전에 agent와 프로그래밍 방식으로 상호작용할 수 있게 해줍니다.

## 서버 실행

서버를 시작하려면 프로젝트의 루트 디렉토리에서 다음 명령어를 실행하세요:

```shell
adk api_server
```

기본적으로 서버는 `http://localhost:8000`에서 실행됩니다. 서버가 시작되었음을 확인하는 출력을 볼 수 있습니다:

```shell
INFO:     Uvicorn running on http://localhost:8000 (Press CTRL+C to quit)
```

## 인터랙티브 API 문서로 디버깅

API 서버는 Swagger UI를 사용하여 인터랙티브 API 문서를 자동으로 생성합니다. 이는 엔드포인트 탐색, 요청 형식 이해, 브라우저에서 직접 agent 테스트에 매우 유용한 도구입니다.

인터랙티브 문서에 액세스하려면 API 서버를 시작하고 웹 브라우저에서 [http://localhost:8000/docs](http://localhost:8000/docs)로 이동하세요.

모든 사용 가능한 API 엔드포인트의 완전하고 인터랙티브한 목록을 볼 수 있으며, 매개변수, 요청 본문 및 응답 스키마에 대한 상세 정보를 보기 위해 확장할 수 있습니다. "Try it out"을 클릭하여 실행 중인 agent에게 라이브 요청을 보낼 수도 있습니다.

## API 엔드포인트

다음 섹션들은 agent와 상호작용하기 위한 주요 엔드포인트를 자세히 설명합니다.

!!! note "JSON 명명 규칙"
    - **요청 본문**은 필드 이름에 `snake_case`를 사용해야 합니다 (예: `"app_name"`).
    - **응답 본문**은 필드 이름에 `camelCase`를 사용합니다 (예: `"appName"`).

### 유틸리티 엔드포인트

#### 사용 가능한 Agent 목록

서버에서 발견한 모든 agent 애플리케이션 목록을 반환합니다.

*   **방법:** `GET`
*   **경로:** `/list-apps`

**예시 요청**
```shell
curl -X GET http://localhost:8000/list-apps
```

**예시 응답**
```json
["my_sample_agent", "another_agent"]
```

---

### 세션 관리

세션은 특정 사용자의 agent와의 상호작용에 대한 상태와 이벤트 기록을 저장합니다.

#### 세션 생성 또는 업데이트

새 세션을 생성하거나 기존 세션을 업데이트합니다. 주어진 ID로 세션이 이미 존재하는 경우, 해당 상태는 제공된 새 상태로 덮어쓰여집니다.

*   **방법:** `POST`
*   **경로:** `/apps/{app_name}/users/{user_id}/sessions/{session_id}`

**요청 본문**
```json
{
  "state": {
    "key1": "value1",
    "key2": 42
  }
}
```

**예시 요청**
```shell
curl -X POST http://localhost:8000/apps/my_sample_agent/users/u_123/sessions/s_abc \
  -H "Content-Type: application/json" \
  -d '{"state": {"visit_count": 5}}'
```

**예시 응답**
```json
{"id":"s_abc","appName":"my_sample_agent","userId":"u_123","state":{"visit_count":5},"events":[],"lastUpdateTime":1743711430.022186}
```

#### 세션 조회

특정 세션의 세부 정보를 조회하며, 현재 상태와 관련된 모든 이벤트를 포함합니다.

*   **방법:** `GET`
*   **경로:** `/apps/{app_name}/users/{user_id}/sessions/{session_id}`

**예시 요청**
```shell
curl -X GET http://localhost:8000/apps/my_sample_agent/users/u_123/sessions/s_abc
```

**예시 응답**
```json
{"id":"s_abc","appName":"my_sample_agent","userId":"u_123","state":{"visit_count":5},"events":[...],"lastUpdateTime":1743711430.022186}
```

#### 세션 삭제

세션과 관련된 모든 데이터를 삭제합니다.

*   **방법:** `DELETE`
*   **경로:** `/apps/{app_name}/users/{user_id}/sessions/{session_id}`

**예시 요청**
```shell
curl -X DELETE http://localhost:8000/apps/my_sample_agent/users/u_123/sessions/s_abc
```

**예시 응답**
성공적인 삭제는 `204 No Content` 상태 코드와 함께 빈 응답을 반환합니다.

---

### Agent 실행

이러한 엔드포인트는 agent에게 새 메시지를 보내고 응답을 받는 데 사용됩니다.

#### Agent 실행 (단일 응답)

agent를 실행하고 실행이 완료된 후 생성된 모든 이벤트를 단일 JSON 배열로 반환합니다.

*   **방법:** `POST`
*   **경로:** `/run`

**요청 본문**
```json
{
  "app_name": "my_sample_agent",
  "user_id": "u_123",
  "session_id": "s_abc",
  "new_message": {
    "role": "user",
    "parts": [
      { "text": "What is the capital of France?" }
    ]
  }
}
```

**예시 요청**
```shell
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "my_sample_agent",
    "user_id": "u_123",
    "session_id": "s_abc",
    "new_message": {
      "role": "user",
      "parts": [{"text": "What is the capital of France?"}]
    }
  }'
```

#### Agent 실행 (스트리밍)

agent를 실행하고 [Server-Sent Events (SSE)](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)를 사용하여 생성되는 대로 이벤트를 클라이언트에게 스트리밍합니다.

*   **방법:** `POST`
*   **경로:** `/run_sse`

**요청 본문**
요청 본문은 `/run`과 동일하며, 추가적인 선택적 `streaming` 플래그가 있습니다.
```json
{
  "app_name": "my_sample_agent",
  "user_id": "u_123",
  "session_id": "s_abc",
  "new_message": {
    "role": "user",
    "parts": [
      { "text": "What is the weather in New York?" }
    ]
  },
  "streaming": true
}
```
- `streaming`: (선택사항) 모델 응답에 대한 토큰 레벨 스트리밍을 활성화하려면 `true`로 설정합니다. 기본값은 `false`입니다.

**예시 요청**
```shell
curl -X POST http://localhost:8000/run_sse \
  -H "Content-Type: application/json" \
  -d '{
    "app_name": "my_sample_agent",
    "user_id": "u_123",
    "session_id": "s_abc",
    "new_message": {
      "role": "user",
      "parts": [{"text": "What is the weather in New York?"}]
    },
    "streaming": false
  }'
```
