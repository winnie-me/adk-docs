# Google Cloud Tools

## 요약

이 문서는 ADK에서 Google Cloud Tools를 사용하는 방법에 대한 포괄적인 가이드입니다. 주요 내용은 다음과 같습니다:

- **Google Cloud Tools의 목적**: Agent를 Google Cloud의 제품 및 서비스에 쉽게 연결할 수 있게 해주는 Tool들
- **Apigee API Hub Tools**: `APIHubToolset`을 사용하여 Apigee API Hub의 문서화된 API를 Tool로 변환
- **Application Integration Tools**: `ApplicationIntegrationToolset`을 사용하여 Enterprise 시스템과의 연결 및 Workflow 자동화
- **Toolbox Tools for Databases**: MCP Toolbox를 사용한 데이터베이스 연결 및 관리
- **지원하는 연결 유형**:
  - Apigee에서 호스팅하는 사용자 정의 API
  - Salesforce, Workday, SAP 등 Enterprise 시스템의 100개 이상의 사전 구축된 커넥터
  - Application Integration을 사용한 자동화 Workflow
  - Spanner, AlloyDB, Postgres 등 데이터베이스 (MCP Toolbox 사용)
- **인증 방법**: API Key, Bearer Token, Service Account, OpenID Connect, OAuth2 지원
- **주의사항**: Python만 지원, Java 지원은 계획 중

이 문서는 개발자가 ADK를 통해 Google Cloud 생태계의 다양한 서비스와 통합하는 데 필요한 모든 정보를 제공합니다.

---

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="This feature is currently available for Python. Java support is planned/ coming soon."}

Google Cloud Tools는 agent를 Google Cloud의 제품 및 서비스에 쉽게 연결할 수 있게 해줍니다. 몇 줄의 코드만으로 이러한 Tool을 사용하여 agent를 다음에 연결할 수 있습니다:

* **Apigee에서 호스팅하는 모든 사용자 정의 API**
* **Salesforce, Workday, SAP와 같은 Enterprise 시스템의 100개 이상의 사전 구축된 커넥터**
* **Application Integration을 사용하여 구축된 자동화 Workflow**
* **MCP Toolbox for Databases를 사용하여 Spanner, AlloyDB, Postgres 등 데이터베이스**

![Google Cloud Tools](../assets/google_cloud_tools.svg)

## Apigee API Hub Tools

**APIHubToolset**을 사용하면 Apigee API Hub의 문서화된 API를 몇 줄의 코드로 Tool로 변환할 수 있습니다. 이 섹션에서는 API에 대한 보안 연결을 위한 인증 설정을 포함한 단계별 지침을 보여줍니다.

**사전 요구사항**

1. [ADK 설치](../get-started/installation.md)
2. [Google Cloud CLI](https://cloud.google.com/sdk/docs/install?db=bigtable-docs#installation_instructions) 설치
3. 문서화된(즉, OpenAPI spec) API가 있는 [Apigee API Hub](https://cloud.google.com/apigee/docs/apihub/what-is-api-hub) 인스턴스
4. 프로젝트 구조 설정 및 필요한 파일 생성

```console
project_root_folder
 |
 `-- my_agent
     |-- .env
     |-- __init__.py
     |-- agent.py
     `__ tool.py
```

### API Hub Toolset 생성

참고: 이 튜토리얼에는 agent 생성이 포함됩니다. 이미 agent가 있다면 이러한 단계의 일부만 따르면 됩니다.

1. APIHubToolset이 API Hub API에서 spec을 가져올 수 있도록 액세스 토큰을 가져오세요. 터미널에서 다음 명령을 실행하세요:

    ```shell
    gcloud auth print-access-token
    # 'ya29....'와 같은 액세스 토큰을 출력합니다
    ```

2. 사용된 계정에 필요한 권한이 있는지 확인하세요. 사전 정의된 역할 `roles/apihub.viewer`를 사용하거나 다음 권한을 할당할 수 있습니다:

    1. **apihub.specs.get (필수)**
    2. apihub.apis.get (선택사항)
    3. apihub.apis.list (선택사항)
    4. apihub.versions.get (선택사항)
    5. apihub.versions.list (선택사항)
    6. apihub.specs.list (선택사항)

3. `APIHubToolset`으로 Tool을 생성하세요. 아래 내용을 `tools.py`에 추가하세요:

    API에 인증이 필요한 경우, Tool에 대한 인증을 구성해야 합니다. 다음 코드 샘플은 API Key를 구성하는 방법을 보여줍니다. ADK는 토큰 기반 인증(API Key, Bearer Token), Service Account, OpenID Connect를 지원합니다. 곧 다양한 OAuth2 Flow 지원을 추가할 예정입니다.

    ```py
    from google.adk.tools.openapi_tool.auth.auth_helpers import token_to_scheme_credential
    from google.adk.tools.apihub_tool.apihub_toolset import APIHubToolset

    # API에 대한 인증을 제공하세요. API에 인증이 필요하지 않은 경우 필수가 아닙니다.
    auth_scheme, auth_credential = token_to_scheme_credential(
        "apikey", "query", "apikey", apikey_credential_str
    )

    sample_toolset = APIHubToolset(
        name="apihub-sample-tool",
        description="Sample Tool",
        access_token="...",  # 1단계에서 생성된 액세스 토큰을 복사하세요
        apihub_resource_name="...", # API Hub 리소스 이름
        auth_scheme=auth_scheme,
        auth_credential=auth_credential,
    )
    ```

    프로덕션 배포의 경우 액세스 토큰 대신 Service Account 사용을 권장합니다. 위의 코드 스니펫에서 `service_account_json=service_account_cred_json_str`을 사용하고 토큰 대신 보안 계정 자격 증명을 제공하세요.

    apihub\_resource\_name의 경우, API에 사용되는 OpenAPI Spec의 특정 ID를 알고 있다면
    `` `projects/my-project-id/locations/us-west1/apis/my-api-id/versions/version-id/specs/spec-id` ``를 사용하세요.
    Toolset이 API에서 사용 가능한 첫 번째 spec을 자동으로 가져오도록 하려면
    `` `projects/my-project-id/locations/us-west1/apis/my-api-id` ``를 사용하세요

4. Agent 파일 Agent.py를 생성하고 생성된 Tool을 agent 정의에 추가하세요:

    ```py
    from google.adk.agents.llm_agent import LlmAgent
    from .tools import sample_toolset

    root_agent = LlmAgent(
        model='gemini-2.0-flash',
        name='enterprise_assistant',
        instruction='사용자를 도와주고, 접근할 수 있는 Tool을 활용하세요',
        tools=sample_toolset.get_tools(),
    )
    ```

5. agent를 노출하도록 `__init__.py`를 구성하세요:

    ```py
    from . import agent
    ```

6. Google ADK Web UI를 시작하고 agent를 테스트하세요:

    ```shell
    # project_root_folder에서 `adk web`을 실행해야 합니다
    adk web
    ```

   그런 다음 [http://localhost:8000](http://localhost:8000)으로 이동하여 Web UI에서 agent를 테스트하세요.

---

## Application Integration Tools

**ApplicationIntegrationToolset**을 사용하면 Integration Connectors의 100개 이상의 사전 구축된 커넥터를 사용하여 Salesforce, ServiceNow, JIRA, SAP 등 Enterprise 애플리케이션에 대한 agent의 안전하고 관리되는 액세스를 원활하게 제공할 수 있습니다.

온프레미스와 SaaS 애플리케이션을 모두 지원합니다. 또한 Application Integration Workflow를 ADK agent에 Tool로 제공하여 기존 Application Integration 프로세스 자동화를 agentic workflow로 변환할 수 있습니다.

### 사전 요구사항


#### 1. ADK 설치

=== "Python"

    최신 버전의 [ADK](../get-started/installation.md)를 설치하세요. ADK의 최신 버전에 대한 정보는 [Agent Development Kit Walkthrough](https://docs.google.com/document/d/1oqXkqX9m5wjWE-rkwp-qO0CGpSEQHBTYAYQcWRf91XU/edit?tab=t.0#heading=h.7k9wrm8jpdug)를 참조하세요.

=== "Java"

    최신 버전의 [ADK](../get-started/installation.md)를 설치하세요. ADK의 최신 버전에 대한 정보는 [Agent Development Kit Walkthrough](https://docs.google.com/document/d/1oqXkqX9m5wjWE-rkwp-qO0CGpSEQHBTYAYQcWRf91XU/edit?tab=t.0#heading=h.7k9wrm8jpdug)를 참조하세요.


#### 2. CLI 설치

=== "Python"

    [Google Cloud CLI](https://cloud.google.com/sdk/docs/install#installation_instructions)를 설치하세요. 기본 자격 증명으로 Tool을 사용하려면 다음 명령을 실행하세요:
    
      ```shell
      gcloud config set project <project-id>
      gcloud auth application-default login
      gcloud auth application-default set-quota-project <project-id>
      ```
    
    `<project-id>`를 Google Cloud 프로젝트의 고유 ID로 교체하세요.
    
=== "Java"

    [Google Cloud CLI](https://cloud.google.com/sdk/docs/install#installation_instructions)를 설치하세요. 기본 자격 증명으로 Tool을 사용하려면 다음 명령을 실행하세요:
    
      ```bash
      gcloud config set project <project-id>
      gcloud auth application-default login
      gcloud auth application-default set-quota-project <project-id>
      ```
    
    `<project-id>`를 Google Cloud 프로젝트의 고유 ID로 교체하세요.


#### 3. Application Integration Workflow 프로비저닝 및 Connection Tool 게시

=== "Python"

    agent와 함께 사용하려는 기존 [Application Integration](https://cloud.google.com/application-integration/docs/overview) Workflow 또는 [Integration Connector](https://cloud.google.com/integration-connectors/docs/overview) 연결을 사용하세요. 새로운 [Application Integration Workflow](https://cloud.google.com/application-integration/docs/setup-application-integration) 또는 [연결](https://cloud.google.com/integration-connectors/docs/connectors/neo4j/configure#configure-the-connector)을 생성할 수도 있습니다.
    
    템플릿 라이브러리에서 [Connection Tool](https://console.cloud.google.com/integrations/templates/connection-tool/locations/global)을 import하고 게시하세요.
    
    **참고**: Integration Connectors의 커넥터를 사용하려면 연결과 같은 지역에서 Application Integration을 프로비저닝해야 합니다.

=== "Java"

    agent와 함께 사용하려는 기존 [Application Integration](https://cloud.google.com/application-integration/docs/overview) Workflow 또는 [Integration Connector](https://cloud.google.com/integration-connectors/docs/overview) 연결을 사용하세요. 새로운 [Application Integration Workflow](https://cloud.google.com/application-integration/docs/setup-application-integration) 또는 [연결](https://cloud.google.com/integration-connectors/docs/connectors/neo4j/configure#configure-the-connector)을 생성할 수도 있습니다.
    
    템플릿 라이브러리에서 [Connection Tool](https://console.cloud.google.com/integrations/templates/connection-tool/locations/global)을 import하고 게시하세요.
    
    **참고**: Integration Connectors의 커넥터를 사용하려면 연결과 같은 지역에서 Application Integration을 프로비저닝하고, 템플릿 라이브러리에서 Connection Tool을 import하고 게시해야 합니다.

#### 4. 프로젝트 구조 생성

=== "Python"

    프로젝트 구조를 설정하고 필요한 파일을 생성하세요.
    
      ```console
      project_root_folder
      |-- .env
      `-- my_agent
          |-- __init__.py
          |-- agent.py
          `__ tools.py
      ```
    
    agent를 실행할 때는 `project\_root_folder`에서 `adk web`을 실행해야 합니다.

=== "Java"

     프로젝트 구조를 설정하고 필요한 파일을 생성하세요.
      
        ```console
          project_root_folder
          |-- my_agent
          |   |-- agent.java
          |   `-- pom.xml
        ```
        
      agent를 실행할 때는 `project\_root_folder`에서 명령을 실행해야 합니다.

#### 5. 역할 및 권한 설정

=== "Python"

    **ApplicationIntegrationToolset**을 설정하는 데 필요한 권한을 얻으려면 프로젝트에서 다음 IAM 역할이 있어야 합니다(Integration Connectors와 Application Integration Workflows 모두 공통):
    
      - `roles/integrations.integrationEditor`
      - `roles/connectors.invoker`
      - `roles/secretmanager.secretAccessor`
    
    **참고:** Agent Engine (AE)의 경우 403 오류가 발생할 수 있으므로 `roles/integrations.integrationInvoker`를 사용하지 마세요. 대신 `roles/integrations.integrationEditor`를 사용하세요.

=== "Java"

    **ApplicationIntegrationToolset**을 설정하는 데 필요한 권한을 얻으려면 프로젝트에서 다음 IAM 역할이 있어야 합니다(Integration Connectors와 Application Integration Workflows 모두 공통):
    
      - `roles/integrations.integrationEditor`
      - `roles/connectors.invoker`
      - `roles/secretmanager.secretAccessor`

    **참고:** Agent Engine (AE)의 경우 403 오류가 발생할 수 있으므로 `roles/integrations.integrationInvoker`를 사용하지 마세요. 대신 `roles/integrations.integrationEditor`를 사용하세요.
    

### Integration Connectors 사용하기

[Integration Connectors](https://cloud.google.com/integration-connectors/docs/overview)를 사용하여 agent를 Enterprise 애플리케이션에 연결하세요.

#### 시작하기 전에

**참고:** *ExecuteConnection* 통합은 일반적으로 주어진 지역에서 Application Integration을 프로비저닝할 때 자동으로 생성됩니다. [통합 목록](https://console.cloud.google.com/integrations/list)에 *ExecuteConnection*이 존재하지 않으면 다음 단계를 따라 생성해야 합니다:

1. Integration Connectors의 커넥터를 사용하려면 **QUICK SETUP**을 클릭하고 연결과 같은 지역에서 [Application Integration을 프로비저닝](https://console.cloud.google.com/integrations)하세요.

   ![Google Cloud Tools](../assets/application-integration-overview.png)
   
   

2. 템플릿 라이브러리의 [Connection Tool](https://console.cloud.google.com/integrations/templates/connection-tool/locations/us-central1) 템플릿으로 이동하여 **USE TEMPLATE**을 클릭하세요.


    ![Google Cloud Tools](../assets/use-connection-tool-template.png)

3. 통합 이름을 *ExecuteConnection*으로 입력하세요(이 정확한 통합 이름만 사용하는 것이 필수입니다). 그런 다음 연결 지역과 일치하는 지역을 선택하고 **CREATE**를 클릭하세요.

4. *Application Integration* 편집기에서 **PUBLISH**를 클릭하여 통합을 게시하세요.


    ![Google Cloud Tools](../assets/publish-integration.png)
   
   
#### Application Integration Toolset 생성

Integration Connectors용 Application Integration Toolset을 생성하려면 다음 단계를 따르세요:

1. `tools.py` 파일에서 `ApplicationIntegrationToolset`으로 Tool을 생성하세요:

    ```py
    from google.adk.tools.application_integration_tool.application_integration_toolset import ApplicationIntegrationToolset

    connector_tool = ApplicationIntegrationToolset(
        project="test-project", # TODO: 연결의 GCP 프로젝트로 교체
        location="us-central1", #TODO: 연결의 위치로 교체
        connection="test-connection", #TODO: 연결 이름으로 교체
        entity_operations={"Entity_One": ["LIST","CREATE"], "Entity_Two": []},#빈 목록은 엔티티의 모든 작업이 지원됨을 의미합니다.
        actions=["action1"], #TODO: 작업으로 교체
        service_account_json='{...}', # 선택사항. Service Account 키의 문자열화된 json
        tool_name_prefix="tool_prefix2",
        tool_instructions="..."
    )
    ```

    **참고:**

    * 기본 자격 증명 대신 사용할 Service Account를 제공할 수 있습니다. [Service Account Key](https://cloud.google.com/iam/docs/keys-create-delete#creating)를 생성하고 Service Account에 올바른 [Application Integration 및 Integration Connector IAM 역할](#prerequisites)을 제공하세요.
    * 연결에 대해 지원되는 엔티티와 작업 목록을 찾으려면 Connectors API를 사용하세요: [listActions](https://cloud.google.com/integration-connectors/docs/reference/rest/v1/projects.locations.connections.connectionSchemaMetadata/listActions) 또는 [listEntityTypes](https://cloud.google.com/integration-connectors/docs/reference/rest/v1/projects.locations.connections.connectionSchemaMetadata/listEntityTypes).


    `ApplicationIntegrationToolset`은 Integration Connectors에 대한 **동적 OAuth2 인증**을 위한 `auth_scheme`과 `auth_credential`을 지원합니다. 이를 사용하려면 `tools.py` 파일에서 다음과 유사한 Tool을 생성하세요:

    ```py
    from google.adk.tools.application_integration_tool.application_integration_toolset import ApplicationIntegrationToolset
    from google.adk.tools.openapi_tool.auth.auth_helpers import dict_to_auth_scheme
    from google.adk.auth import AuthCredential
    from google.adk.auth import AuthCredentialTypes
    from google.adk.auth import OAuth2Auth

    oauth2_data_google_cloud = {
      "type": "oauth2",
      "flows": {
          "authorizationCode": {
              "authorizationUrl": "https://accounts.google.com/o/oauth2/auth",
              "tokenUrl": "https://oauth2.googleapis.com/token",
              "scopes": {
                  "https://www.googleapis.com/auth/cloud-platform": (
                      "View and manage your data across Google Cloud Platform"
                      " services"
                  ),
                  "https://www.googleapis.com/auth/calendar.readonly": "View your calendars"
              },
          }
      },
    }

    oauth_scheme = dict_to_auth_scheme(oauth2_data_google_cloud)

    auth_credential = AuthCredential(
      auth_type=AuthCredentialTypes.OAUTH2,
      oauth2=OAuth2Auth(
          client_id="...", #TODO: client_id로 교체
          client_secret="...", #TODO: client_secret로 교체
      ),
    )

    connector_tool = ApplicationIntegrationToolset(
        project="test-project", # TODO: 연결의 GCP 프로젝트로 교체
        location="us-central1", #TODO: 연결의 위치로 교체
        connection="test-connection", #TODO: 연결 이름으로 교체
        entity_operations={"Entity_One": ["LIST","CREATE"], "Entity_Two": []},#빈 목록은 엔티티의 모든 작업이 지원됨을 의미합니다.
        actions=["GET_calendars/%7BcalendarId%7D/events"], #TODO: 작업으로 교체. 이는 이벤트 목록용입니다
        service_account_json='{...}', # 선택사항. Service Account 키의 문자열화된 json
        tool_name_prefix="tool_prefix2",
        tool_instructions="...",
        auth_scheme=oauth_scheme,
        auth_credential=auth_credential
    )
    ```


2. `agent.py` 파일을 업데이트하고 Tool을 agent에 추가하세요:

    ```py
    from google.adk.agents.llm_agent import LlmAgent
    from .tools import connector_tool

    root_agent = LlmAgent(
        model='gemini-2.0-flash',
        name='connector_agent',
        instruction="사용자를 도와주고, 접근할 수 있는 Tool을 활용하세요",
        tools=[connector_tool],
    )
    ```

3. agent를 노출하도록 `__init__.py`를 구성하세요:

    ```py
    from . import agent
    ```

4. Google ADK Web UI를 시작하고 agent를 사용하세요:

    ```shell
    # project_root_folder에서 `adk web`을 실행해야 합니다
    adk web
    ```

위의 단계를 완료한 후 [http://localhost:8000](http://localhost:8000)으로 이동하여
   `my\_agent` agent(agent 폴더 이름과 동일)를 선택하세요.


### Application Integration Workflows 사용하기

기존 [Application Integration](https://cloud.google.com/application-integration/docs/overview) Workflow를 agent의 Tool로 사용하거나 새로운 것을 생성하세요.


#### 1. Tool 생성

=== "Python"

    `tools.py` 파일에서 `ApplicationIntegrationToolset`으로 Tool을 생성하려면 다음 코드를 사용하세요:
    
      ```py
          integration_tool = ApplicationIntegrationToolset(
              project="test-project", # TODO: 연결의 GCP 프로젝트로 교체
              location="us-central1", #TODO: 연결의 위치로 교체
              integration="test-integration", #TODO: 통합 이름으로 교체
              triggers=["api_trigger/test_trigger"],#TODO: 트리거 ID로 교체. 빈 목록은 통합의 모든 API 트리거를 고려함을 의미합니다.
              service_account_json='{...}', #선택사항. Service Account 키의 문자열화된 json
              tool_name_prefix="tool_prefix1",
              tool_instructions="..."
          )
      ```
      
      **참고:** 기본 자격 증명을 사용하는 대신 Service Account를 제공할 수 있습니다. [Service Account Key](https://cloud.google.com/iam/docs/keys-create-delete#creating)를 생성하고 Service Account에 올바른 [Application Integration 및 Integration Connector IAM 역할](#prerequisites)을 제공하세요. IAM 역할에 대한 자세한 내용은 [사전 요구사항](#prerequisites) 섹션을 참조하세요.

=== "Java"

    `tools.java` 파일에서 `ApplicationIntegrationToolset`으로 Tool을 생성하려면 다음 코드를 사용하세요:
    
      ```java    
          import com.google.adk.tools.applicationintegrationtoolset.ApplicationIntegrationToolset;
          import com.google.common.collect.ImmutableList;
          import com.google.common.collect.ImmutableMap;
      
          public class Tools {
              private static ApplicationIntegrationToolset integrationTool;
              private static ApplicationIntegrationToolset connectionsTool;
      
              static {
                  integrationTool = new ApplicationIntegrationToolset(
                          "test-project",
                          "us-central1",
                          "test-integration",
                          ImmutableList.of("api_trigger/test-api"),
                          null,
                          null,
                          null,
                          "{...}",
                          "tool_prefix1",
                          "...");
      
                  connectionsTool = new ApplicationIntegrationToolset(
                          "test-project",
                          "us-central1",
                          null,
                          null,
                          "test-connection",
                          ImmutableMap.of("Issue", ImmutableList.of("GET")),
                          ImmutableList.of("ExecuteCustomQuery"),
                          "{...}",
                          "tool_prefix",
                          "...");
              }
          }
      ```
    
      **참고:** 기본 자격 증명을 사용하는 대신 Service Account를 제공할 수 있습니다. [Service Account Key](https://cloud.google.com/iam/docs/keys-create-delete#creating)를 생성하고 Service Account에 올바른 [Application Integration 및 Integration Connector IAM 역할](#prerequisites)을 제공하세요. IAM 역할에 대한 자세한 내용은 [사전 요구사항](#prerequisites) 섹션을 참조하세요.

#### 2. Tool을 agent에 추가

=== "Python"

    `agent.py` 파일을 업데이트하고 Tool을 agent에 추가하려면 다음 코드를 사용하세요:
    
      ```py
          from google.adk.agents.llm_agent import LlmAgent
          from .tools import integration_tool, connector_tool
      
          root_agent = LlmAgent(
              model='gemini-2.0-flash',
              name='integration_agent',
              instruction="사용자를 도와주고, 접근할 수 있는 Tool을 활용하세요",
              tools=[integration_tool],
          )
      ```

=== "Java"

    `agent.java` 파일을 업데이트하고 Tool을 agent에 추가하려면 다음 코드를 사용하세요:

    ```java
          import com.google.adk.agent.LlmAgent;
          import com.google.adk.tools.BaseTool;
          import com.google.common.collect.ImmutableList;
        
            public class MyAgent {
                public static void main(String[] args) {
                    // 이전 단계에서 정의된 Tools 클래스라고 가정
                    ImmutableList<BaseTool> tools = ImmutableList.<BaseTool>builder()
                            .add(Tools.integrationTool)
                            .add(Tools.connectionsTool)
                            .build();
        
                    // 마지막으로 자동으로 생성된 Tool로 agent를 생성합니다.
                    LlmAgent rootAgent = LlmAgent.builder()
                            .name("science-teacher")
                            .description("Science teacher agent")
                            .model("gemini-2.0-flash")
                            .instruction(
                                    "사용자를 도와주고, 접근할 수 있는 Tool을 활용하세요."
                            )
                            .tools(tools)
                            .build();
        
                    // 이제 rootAgent를 사용하여 LLM과 상호작용할 수 있습니다
                    // 예를 들어, agent와 대화를 시작할 수 있습니다.
                }
            }
      ```
        
    **참고:** 연결에 대해 지원되는 엔티티와 작업 목록을 찾으려면 다음 Connector API를 사용하세요: `listActions`, `listEntityTypes`.    
      
#### 3. Agent 노출

=== "Python"

    agent를 노출하도록 `__init__.py`를 구성하려면 다음 코드를 사용하세요:
    
      ```py
          from . import agent
      ```

#### 4. Agent 사용

=== "Python"

    Google ADK Web UI를 시작하고 agent를 사용하려면 다음 명령을 사용하세요:
    
      ```shell
          # project_root_folder에서 `adk web`을 실행해야 합니다
          adk web
      ```
    위의 단계를 완료한 후 [http://localhost:8000](http://localhost:8000)으로 이동하여 `my_agent` agent(agent 폴더 이름과 동일)를 선택하세요.
    
=== "Java"

    Google ADK Web UI를 시작하고 agent를 사용하려면 다음 명령을 사용하세요:
    
      ```bash
          mvn install
      
          mvn exec:java \
              -Dexec.mainClass="com.google.adk.web.AdkWebServer" \
              -Dexec.args="--adk.agents.source-dir=src/main/java" \
              -Dexec.classpathScope="compile"
      ```
    
    위의 단계를 완료한 후 [http://localhost:8000](http://localhost:8000)으로 이동하여 `my_agent` agent(agent 폴더 이름과 동일)를 선택하세요.
  
---

## Toolbox Tools for Databases

[MCP Toolbox for Databases](https://github.com/googleapis/genai-toolbox)는 데이터베이스를 위한 오픈 소스 MCP 서버입니다. Enterprise급 및 프로덕션 품질을 염두에 두고 설계되었습니다. 연결 풀링, 인증 등의 복잡성을 처리하여 Tool을 더 쉽고 빠르고 안전하게 개발할 수 있게 해줍니다.

Google의 Agent Development Kit (ADK)는 Toolbox에 대한 내장 지원을 제공합니다. [시작하기](https://googleapis.github.io/genai-toolbox/getting-started) 또는 [구성하기](https://googleapis.github.io/genai-toolbox/getting-started/configure/)에 대한 자세한 정보는 [문서](https://googleapis.github.io/genai-toolbox/getting-started/introduction/)를 참조하세요.

![GenAI Toolbox](../assets/mcp_db_toolbox.png)

### 구성 및 배포

Toolbox는 직접 배포하고 관리하는 오픈 소스 서버입니다. 배포 및 구성에 대한 자세한 지침은 공식 Toolbox 문서를 참조하세요:

* [서버 설치](https://googleapis.github.io/genai-toolbox/getting-started/introduction/#installing-the-server)
* [Toolbox 구성](https://googleapis.github.io/genai-toolbox/getting-started/configure/)

### 클라이언트 SDK 설치

ADK는 Toolbox를 사용하기 위해 `toolbox-core` Python 패키지에 의존합니다. 시작하기 전에 패키지를 설치하세요:

```shell
pip install toolbox-core
```

### Toolbox Tools 로딩

Toolbox 서버가 구성되고 실행 중이면 ADK를 사용하여 서버에서 Tool을 로드할 수 있습니다:

```python
from google.adk.agents import Agent
from toolbox_core import ToolboxSyncClient

toolbox = ToolboxSyncClient("https://127.0.0.1:5000")

# 특정 Tool 세트 로드
tools = toolbox.load_toolset('my-toolset-name'),
# 단일 Tool 로드
tools = toolbox.load_tool('my-tool-name'),

root_agent = Agent(
    ...,
    tools=tools # Agent에 Tool 목록 제공

)
```

### 고급 Toolbox 기능

Toolbox는 데이터베이스용 Gen AI Tool 개발을 위한 다양한 기능을 제공합니다. 자세한 정보는 다음 기능에 대해 더 읽어보세요:

* [인증된 매개변수](https://googleapis.github.io/genai-toolbox/resources/tools/#authenticated-parameters): Tool 입력을 OIDC 토큰의 값에 자동으로 바인딩하여 데이터 누출 가능성 없이 민감한 쿼리를 쉽게 실행할 수 있게 해줍니다
* [인증된 호출](https://googleapis.github.io/genai-toolbox/resources/tools/#authorized-invocations): 사용자의 Auth 토큰을 기반으로 Tool 사용에 대한 액세스를 제한합니다
* [OpenTelemetry](https://googleapis.github.io/genai-toolbox/how-to/export_telemetry/): OpenTelemetry로 Toolbox에서 메트릭과 추적을 가져옵니다
