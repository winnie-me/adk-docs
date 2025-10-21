# Model Context Protocol (MCP)

## 요약

이 문서는 Model Context Protocol (MCP)에 대한 포괄적인 가이드입니다. MCP는 LLM이 외부 애플리케이션, 데이터 소스, 도구와 통신할 수 있도록 하는 오픈 표준입니다. 문서에서는 ADK에서 MCP 도구를 사용하고 소비하는 방법, MCP Toolbox for Databases를 통한 다양한 데이터베이스 지원, FastMCP 서버 활용법, 그리고 Google Cloud Genmedia 서비스를 위한 MCP 서버에 대해 설명합니다.

## Model Context Protocol (MCP)란 무엇인가요?

[Model Context Protocol (MCP)](https://modelcontextprotocol.io/introduction)는
Gemini와 Claude와 같은 Large Language Models (LLMs)이 외부 애플리케이션, 데이터 소스,
그리고 도구와 통신하는 방식을 표준화하기 위해 설계된 오픈 표준입니다. 이를 LLM이
컨텍스트를 얻고, 액션을 실행하며, 다양한 시스템과 상호작용하는 방식을 단순화하는
범용 연결 메커니즘으로 생각해보세요.

## MCP는 어떻게 작동하나요?

MCP는 client-server 아키텍처를 따르며, 데이터(resources), 대화형 템플릿(prompts),
그리고 실행 가능한 함수(tools)가 MCP 서버에 의해 어떻게 노출되고 MCP 클라이언트(LLM 호스트 애플리케이션이나 AI agent일 수 있음)에 의해 소비되는지를 정의합니다.

## ADK의 MCP Tools

ADK는 MCP 서비스를 호출하는 도구를 구축하거나, 다른 개발자나 agent가 당신의 도구와 상호작용할 수 있도록 MCP 서버를 노출하는지 여부에 관계없이, agent에서 MCP 도구를 사용하고 소비하는 데 도움을 줍니다.

ADK를 MCP 서버와 함께 사용하는 데 도움이 되는 코드 샘플과 디자인 패턴은 [MCP Tools 문서](../tools/mcp-tools.md)를 참조하세요:

- **ADK 내에서 기존 MCP 서버 사용**: ADK agent는 MCP 클라이언트 역할을 하여 외부 MCP 서버에서 제공하는 도구를 사용할 수 있습니다.
- **MCP 서버를 통해 ADK 도구 노출**: ADK 도구를 래핑하여 모든 MCP 클라이언트가 접근할 수 있도록 하는 MCP 서버를 구축하는 방법.

## 데이터베이스를 위한 MCP Toolbox

[MCP Toolbox for Databases](https://github.com/googleapis/genai-toolbox)는
백엔드 데이터 소스를 Gen AI agent를 위한 사전 구축된 프로덕션 준비 도구 세트로
안전하게 노출하는 오픈소스 MCP 서버입니다. 이는 범용 추상화 계층으로 작동하여,
ADK agent가 내장 지원을 통해 광범위한 데이터베이스 배열에서 안전하게 쿼리하고,
분석하며, 정보를 검색할 수 있도록 합니다.

MCP Toolbox 서버는 포괄적인 커넥터 라이브러리를 포함하여 agent가 복잡한 데이터 자산과
안전하게 상호작용할 수 있도록 보장합니다.

### 지원되는 데이터 소스

MCP Toolbox는 다음 데이터베이스와 데이터 플랫폼에 대한 즉시 사용 가능한 도구 세트를 제공합니다:

#### Google Cloud

* BigQuery (SQL 실행, 스키마 발견, ML 예측을 위한 도구 포함)
* AlloyDB (PostgreSQL 호환, 표준 쿼리와 자연어 쿼리 모두를 위한 도구)
* Spanner (GoogleSQL과 PostgreSQL 방언 모두 지원)
* Cloud SQL (Cloud SQL for PostgreSQL, Cloud SQL for MySQL, Cloud SQL for SQL Server 전용 지원)
* Firestore
* Bigtable
* Dataplex (데이터 발견 및 메타데이터 검색용)

#### 관계형 및 SQL 데이터베이스

* PostgreSQL (일반)
* MySQL (일반)
* Microsoft SQL Server (일반)
* ClickHouse
* TiDB
* OceanBase
* Firebird
* SQLite

#### NoSQL 및 키-값 저장소
* MongoDB
* Couchbase
* Redis
* Valkey

#### 그래프 데이터베이스

* Neo4j (Cypher 쿼리 및 스키마 검사 도구 포함)
* Dgraph

#### 데이터 플랫폼 및 연합

* Looker (Looker API를 통해 Looks 실행, 쿼리 및 대시보드 구축용)
* Trino (여러 소스에 걸친 연합 쿼리 실행용)

### 문서

ADK를 데이터베이스를 위한 MCP Toolbox와 함께 사용하는 방법에 대한
[MCP Toolbox for Databases](../tools/google-cloud-tools.md#toolbox-tools-for-databases)
문서를 참조하세요. 데이터베이스를 위한 MCP Toolbox 시작하기를 위해서는 블로그 포스트 [Tutorial : MCP Toolbox for Databases - Exposing Big Query Datasets](https://medium.com/google-cloud/tutorial-mcp-toolbox-for-databases-exposing-big-query-datasets-9321f0064f4e)와 Codelab [MCP Toolbox for Databases:Making BigQuery datasets available to MCP clients](https://codelabs.developers.google.com/mcp-toolbox-bigquery-dataset?hl=en#0)도 사용할 수 있습니다.

![GenAI Toolbox](../assets/mcp_db_toolbox.png)

## ADK Agent와 FastMCP 서버
[FastMCP](https://github.com/jlowin/fastmcp)는 모든 복잡한 MCP 프로토콜 세부사항과 서버 관리를 처리하므로, 훌륭한 도구 구축에 집중할 수 있습니다. 이는 고수준이고 Pythonic하게 설계되었으며, 대부분의 경우 함수를 데코레이트하는 것만으로 충분합니다.

Cloud Run에서 실행되는 FastMCP 서버와 함께 ADK를 사용하는 방법에 대한 [MCP Tools 문서](../tools/mcp-tools.md)를 참조하세요.

## Google Cloud Genmedia를 위한 MCP 서버

[MCP Tools for Genmedia Services](https://github.com/GoogleCloudPlatform/vertex-ai-creative-studio/tree/main/experiments/mcp-genmedia)는
Google Cloud 생성형 미디어 서비스—Imagen, Veo, Chirp 3 HD 음성, Lyria 등—를
AI 애플리케이션에 통합할 수 있게 하는 오픈소스 MCP 서버 세트입니다.

Agent Development Kit (ADK)와 [Genkit](https://genkit.dev/)은 이러한 MCP 도구에 대한
내장 지원을 제공하여 AI agent가 생성형 미디어 워크플로우를 효과적으로 오케스트레이션할 수 있게 합니다. 구현 가이드는 [ADK 예제 agent](https://github.com/GoogleCloudPlatform/vertex-ai-creative-studio/tree/main/experiments/mcp-genmedia/sample-agents/adk)와 [Genkit 예제](https://github.com/GoogleCloudPlatform/vertex-ai-creative-studio/tree/main/experiments/mcp-genmedia/sample-agents/genkit)를 참조하세요.
