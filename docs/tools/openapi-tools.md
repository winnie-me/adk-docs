# OpenAPI Integration

## 요약

이 문서는 ADK에서 OpenAPI Specification을 사용하여 REST API를 통합하는 방법에 대한 포괄적인 가이드입니다. 주요 내용은 다음과 같습니다:

- **OpenAPI Integration의 목적**: OpenAPI Specification (v3.x)에서 자동으로 호출 가능한 Tool을 생성하여 외부 REST API와의 상호작용을 단순화
- **핵심 구성요소**:
  - `OpenAPIToolset`: OpenAPI spec을 파싱하고 Tool을 생성하는 주요 클래스
  - `RestApiTool`: 단일 호출 가능한 API 작업을 나타내는 클래스
- **작동 방식**: 초기화 및 파싱 → 작업 발견 → Tool 생성 → 실행 → 응답 처리의 5단계 프로세스
- **사용 워크플로우**: Spec 획득 → Toolset 인스턴스화 → Agent에 추가 → Agent 지시 → Agent 실행의 5단계
- **Tool 생성 규칙**:
  - Tool 이름: `operationId`에서 파생 (snake_case로 변환, 최대 60자)
  - Tool 설명: 작업의 `summary` 또는 `description` 사용
  - API 세부사항: HTTP 메서드, 경로, 서버 기본 URL, 매개변수, 요청 본문 스키마 저장
- **인증**: `OpenAPIToolset` 초기화 시 전역 인증 구성 가능 (API 키, OAuth 등)
- **실제 예시**: Pet Store OpenAPI spec을 사용한 구체적인 구현 예시

이 문서는 개발자가 기존 API 문서(OpenAPI spec)를 활용하여 Agent가 웹 서비스를 원활하게 호출할 수 있게 하는 데 필요한 모든 정보를 제공합니다.

---

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="This feature is currently available for Python. Java support is planned/ coming soon."}

## OpenAPI를 사용한 REST API 통합

ADK는 [OpenAPI Specification (v3.x)](https://swagger.io/specification/)에서 직접 호출 가능한 Tool을 자동으로 생성하여 외부 REST API와의 상호작용을 단순화합니다. 이를 통해 각 API 엔드포인트에 대해 개별 Function Tool을 수동으로 정의할 필요가 없어집니다.

!!! tip "핵심 이점"
    `OpenAPIToolset`을 사용하여 기존 API 문서(OpenAPI spec)에서 즉시 Agent Tool(`RestApiTool`)을 생성하여 Agent가 웹 서비스를 원활하게 호출할 수 있게 합니다.

## 핵심 구성요소

* **`OpenAPIToolset`**: 사용할 주요 클래스입니다. OpenAPI Specification으로 초기화하면 파싱과 Tool 생성을 처리합니다.
* **`RestApiTool`**: 단일 호출 가능한 API 작업(예: `GET /pets/{petId}` 또는 `POST /pets`)을 나타내는 클래스입니다. `OpenAPIToolset`은 spec에 정의된 각 작업에 대해 하나의 `RestApiTool` 인스턴스를 생성합니다.

## 작동 방식

`OpenAPIToolset`을 사용할 때 다음 주요 단계를 포함합니다:

1. **초기화 및 파싱**:
    * Python dictionary, JSON 문자열 또는 YAML 문자열로 OpenAPI Specification을 `OpenAPIToolset`에 제공합니다.
    * Toolset은 내부적으로 spec을 파싱하여 완전한 API 구조를 이해하기 위해 내부 참조(`$ref`)를 해결합니다.

2. **작업 발견**:
    * Specification의 `paths` 객체 내에 정의된 모든 유효한 API 작업(예: `GET`, `POST`, `PUT`, `DELETE`)을 식별합니다.

3. **Tool 생성**:
    * 발견된 각 작업에 대해 `OpenAPIToolset`은 자동으로 해당하는 `RestApiTool` 인스턴스를 생성합니다.
    * **Tool 이름**: spec의 `operationId`에서 파생됩니다(snake_case로 변환, 최대 60자). `operationId`가 없으면 메서드와 경로에서 이름을 생성합니다.
    * **Tool 설명**: LLM을 위해 작업의 `summary` 또는 `description`을 사용합니다.
    * **API 세부사항**: 필요한 HTTP 메서드, 경로, 서버 기본 URL, 매개변수(경로, 쿼리, 헤더, 쿠키), 요청 본문 스키마를 내부적으로 저장합니다.

4. **`RestApiTool` 기능**: 생성된 각 `RestApiTool`은:
    * **스키마 생성**: 작업의 매개변수와 요청 본문을 기반으로 동적으로 `FunctionDeclaration`을 생성합니다. 이 스키마는 LLM에게 Tool을 호출하는 방법(어떤 인수가 예상되는지)을 알려줍니다.
    * **실행**: LLM에 의해 호출될 때, LLM이 제공한 인수와 OpenAPI spec의 세부사항을 사용하여 올바른 HTTP 요청(URL, 헤더, 쿼리 매개변수, 본문)을 구성합니다. 인증을 처리하고(구성된 경우) `requests` 라이브러리를 사용하여 API 호출을 실행합니다.
    * **응답 처리**: API 응답(일반적으로 JSON)을 Agent Flow에 다시 반환합니다.

5. **인증**: `OpenAPIToolset`을 초기화할 때 전역 인증(API 키 또는 OAuth 등 - 자세한 내용은 [인증](../tools/authentication.md) 참조)을 구성할 수 있습니다. 이 인증 구성은 생성된 모든 `RestApiTool` 인스턴스에 자동으로 적용됩니다.

## 사용 워크플로우

OpenAPI spec을 Agent에 통합하려면 다음 단계를 따르세요:

1. **Spec 획득**: OpenAPI Specification 문서를 가져오세요(예: `.json` 또는 `.yaml` 파일에서 로드, URL에서 가져오기).
2. **Toolset 인스턴스화**: `OpenAPIToolset` 인스턴스를 생성하고 spec 내용과 타입(`spec_str`/`spec_dict`, `spec_str_type`)을 전달합니다. API에서 필요한 경우 인증 세부사항(`auth_scheme`, `auth_credential`)을 제공하세요.

    ```python
    from google.adk.tools.openapi_tool.openapi_spec_parser.openapi_toolset import OpenAPIToolset

    # JSON 문자열 예시
    openapi_spec_json = '...' # OpenAPI JSON 문자열
    toolset = OpenAPIToolset(spec_str=openapi_spec_json, spec_str_type="json")

    # Dictionary 예시
    # openapi_spec_dict = {...} # Dictionary로 된 OpenAPI spec
    # toolset = OpenAPIToolset(spec_dict=openapi_spec_dict)
    ```

3. **Agent에 추가**: 검색된 Tool을 `LlmAgent`의 `tools` 목록에 포함하세요.

    ```python
    from google.adk.agents import LlmAgent

    my_agent = LlmAgent(
        name="api_interacting_agent",
        model="gemini-2.0-flash", # 또는 선호하는 모델
        tools=[toolset], # Toolset 전달
        # ... 기타 Agent 구성 ...
    )
    ```

4. **Agent 지시**: Agent의 지시사항을 업데이트하여 새로운 API 기능과 사용할 수 있는 Tool의 이름(예: `list_pets`, `create_pet`)에 대해 알려주세요. spec에서 생성된 Tool 설명도 LLM에 도움이 됩니다.
5. **Agent 실행**: `Runner`를 사용하여 Agent를 실행하세요. LLM이 API 중 하나를 호출해야 한다고 판단하면 적절한 `RestApiTool`을 대상으로 하는 Function Call을 생성하고, 이는 자동으로 HTTP 요청을 처리합니다.

## 예시

이 예시는 간단한 Pet Store OpenAPI spec에서 Tool을 생성하고(모의 응답을 위해 `httpbin.org` 사용) Agent를 통해 상호작용하는 방법을 보여줍니다.

???+ "코드: Pet Store API"

    ```python title="openapi_example.py"
    --8<-- "examples/python/snippets/tools/openapi_tool.py"
    ```
