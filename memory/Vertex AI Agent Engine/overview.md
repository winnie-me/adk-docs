# Vertex AI Agent Engine 개요

## 요약

이 문서는 Vertex AI Agent Engine에 대한 종합 개요를 제공합니다. 
Vertex AI Agent Engine은 Vertex AI Platform의 일부로, 개발자가 프로덕션 환경에서 AI agent를 배포, 관리, 확장할 수 있게 하는 서비스 세트입니다. 
주요 서비스로는 Runtime, Quality and evaluation, Example Store, Sessions, Memory Bank, Code Execution이 있으며, 각각 개별적으로 또는 조합하여 사용할 수 있습니다. 
Agent Engine은 프로덕션에서 agent를 확장하기 위한 인프라를 처리하여 개발자가 애플리케이션 생성에 집중할 수 있도록 합니다. 
또한 다양한 Python framework 지원, Enterprise security 기능, Express mode 지원, 그리고 client-based SDK로의 마이그레이션에 대한 정보를 포함합니다.

---

Vertex AI Agent Engine을 시작하는 예제를 보려면 다음 환경 중 하나에서 "Building and Deploying an Agent with" 노트북을 실행하세요:

Vertex AI Agent Engine은 Vertex AI Platform의 일부로, 개발자가 프로덕션 환경에서 AI agent를 배포, 관리, 확장할 수 있게 하는 서비스 세트입니다. Agent Engine은 프로덕션에서 agent를 확장하기 위한 인프라를 처리하여 개발자가 애플리케이션 생성에 집중할 수 있도록 합니다. Vertex AI Agent Engine은 개별적으로 또는 조합하여 사용할 수 있는 다음 서비스를 제공합니다:

- Runtime:
    - 관리형 runtime과 end-to-end 관리 기능으로 agent를 배포하고 확장합니다.
    - 시스템 종속성을 위한 build-time installation script로 agent의 container image를 커스터마이징합니다.
    - VPC-SC 준수 및 인증 및 IAM 구성을 포함한 보안 기능을 사용합니다.
    - function calling과 같은 모델 및 도구에 액세스합니다.
    - 다양한 Python framework와 Agent2Agent open protocol을 사용하여 구축된 agent를 배포합니다.
    - Google Cloud Trace(OpenTelemetry 지원), Cloud Monitoring, Cloud Logging으로 agent 동작을 이해합니다.

- Quality and evaluation (Preview): 통합된 Gen AI Evaluation service로 agent 품질을 평가하고 Gemini model training runs로 agent를 최적화합니다.

- Example Store (Preview): few-shot examples를 저장하고 동적으로 검색하여 agent 성능을 향상시킵니다.

- Sessions (Preview): Agent Engine Sessions를 사용하면 사용자와 agent 간의 개별 상호작용을 저장하여 대화 context에 대한 확정적인 소스를 제공합니다.

- Memory Bank (Preview): Agent Engine Memory Bank를 사용하면 sessions에서 정보를 저장하고 검색하여 agent 상호작용을 개인화할 수 있습니다.

- Code Execution (Preview): Agent Engine Code Execution을 사용하면 agent가 안전하고 격리된 관리형 sandbox 환경에서 코드를 실행할 수 있습니다.

그림: Vertex AI Agent Engine conceptual overview

Vertex AI Agent Engine은 AI agent를 발견, 구축, 배포하기 위한 기능 세트인 Vertex AI Agent Builder의 일부입니다.

> Note: Vertex AI Agent Engine의 이름이 시간에 따라 변경되었기 때문에, API reference의 리소스 이름은 하위 호환성을 유지하기 위해 ReasoningEngine입니다.

## Vertex AI Agent Engine에서 생성 및 배포

> Note: Vertex AI Agent Engine을 사용한 간소화된 IDE 기반 개발 및 배포 경험을 위해서는 agent-starter-pack을 고려하세요. 즉시 사용 가능한 템플릿, 실험을 위한 내장 UI를 제공하며, 배포, 운영, 평가, 커스터마이징, 관찰 가능성을 단순화합니다.

Vertex AI Agent Engine에서 agent를 구축하는 워크플로는 다음과 같습니다:

Steps  Description
1. Set up the environment
Google project를 설정하고 Vertex AI SDK for Python의 최신 버전을 설치합니다.
2. Develop an agent
Vertex AI Agent Engine에 배포할 수 있는 agent를 개발합니다.
3. Deploy the agent
Vertex AI Agent Engine 관리형 runtime에 agent를 배포합니다.
4. Use the agent
API 요청을 보내서 agent를 쿼리합니다.
5. Manage the deployed agent
Vertex AI Agent Engine에 배포한 agent를 관리하고 삭제합니다.

다음 다이어그램으로 단계가 설명됩니다:

그림: Create and deploy an agent

## 지원되는 framework

다음 표는 Vertex AI Agent Engine이 다양한 agent framework에 대해 제공하는 지원 수준을 설명합니다:

Support level  Agent frameworks
- Custom template: Custom template을 조정하여 framework에서 Vertex AI Agent Engine으로의 배포를 지원할 수 있습니다.
    - CrewAI, custom frameworks
- Vertex AI SDK integration: Vertex AI Agent Engine은 Vertex AI SDK 및 문서에서 framework별 관리형 template을 제공합니다.
    - AG2, LlamaIndex
- Full integration: 기능이 framework, Vertex AI Agent Engine, 더 넓은 Google Cloud ecosystem 전반에서 작동하도록 통합됩니다.
    - Agent Development Kit (ADK), LangChain, LangGraph

## Agent Starter Pack로 프로덕션에 배포

Agent Starter Pack은 Vertex AI Agent Engine을 위해 구축된 프로덕션 준비가 된 generative AI agent template 모음입니다. Agent Starter Pack은 다음을 제공합니다:

- Pre-built agent templates: ReAct, RAG, multi-agent 및 기타 template.
- Interactive playground: agent를 테스트하고 상호작용합니다.
- Automated infrastructure: 간소화된 리소스 관리를 위해 Terraform을 사용합니다.
- CI/CD pipelines: Cloud Build를 활용한 자동화된 배포 워크플로.
- Observability: Cloud Trace 및 Cloud Logging에 대한 내장 지원.

시작하려면 Quickstart를 참조하세요.

## 사용 사례

end-to-end 예제로 Vertex AI Agent Engine에 대해 알아보려면 다음 리소스를 참조하세요:

Use Case  Description  Links

1. Build agents by connecting to public APIs
    - Convert between currencies.

통화 환전 앱에 연결하는 함수를 생성하여 모델이 "오늘 유로에서 달러로의 환율은 얼마인가요?"와 같은 쿼리에 정확한 답변을 제공할 수 있도록 합니다.

Links: Vertex AI SDK for Python notebook - Intro to Building and Deploying an Agent with Vertex AI Agent Engine

- Designing a community solar project.

잠재적 위치를 식별하고, 관련 정부 기관 및 공급업체를 조회하며, 위성 이미지와 지역 및 건물의 태양광 잠재력을 검토하여 태양광 패널을 설치할 최적의 위치를 찾습니다.

Links: Vertex AI SDK for Python notebook - Building and Deploying a Google Maps API Agent with Vertex AI Agent Engine

2. Build agents by connecting to databases

AlloyDB 및 Cloud SQL for PostgreSQL과의 통합.

Links: Blog post - Announcing LangChain on Vertex AI Agent Builder for AlloyDB and Cloud SQL for PostgreSQL

Links: Vertex AI SDK for Python notebook - Deploying a RAG Application with Cloud SQL for PostgreSQL to Vertex AI Agent Engine

Links: Vertex AI SDK for Python notebook - Deploying a RAG Application with AlloyDB for PostgreSQL to Vertex AI Agent Engine

데이터베이스의 데이터에 액세스하는 도구로 agent를 구축합니다.
Links: Vertex AI SDK for Python notebook - Deploying an Agent with Vertex AI Agent Engine and MCP Toolbox for Databases

자연어를 사용하여 구조화된 데이터 저장소를 쿼리하고 이해합니다.
Links: Vertex AI SDK for Python notebook - Building a Conversational Search Agent with Vertex AI Agent Engine and RAG on Vertex AI Search

자연어를 사용하여 graph database를 쿼리하고 이해합니다
Links: Blog post - GenAI GraphRAG and AI agents using Vertex AI Agent Engine with LangChain and Neo4j

자연어를 사용하여 vector store를 쿼리하고 이해합니다
Links: Blog post - Simplify GenAI RAG with MongoDB Atlas and Vertex AI Agent Engine

3. Build agents with Agent Development Kit

Agent Development Kit을 사용하여 agent를 구축하고 배포합니다.
Links: Agent Development Kit -- Deploy to Vertex AI Agent Engine

Express Mode로 통화 변환.
통화 환전 앱에 연결하는 함수를 생성하여 모델이 "오늘 유로에서 달러로의 환율은 얼마인가요?"와 같은 쿼리에 정확한 답변을 제공할 수 있도록 하고, Vertex AI Express mode로 청구 없이 Agent Engine에 배포합니다.
Links: Vertex AI SDK for Python notebook - Deploy to Vertex AI Agent Engine in Vertex AI Express Mode.

Vertex AI express mode에서 청구 없이 Vertex AI Agent Engine Sessions 및 Memory Bank로 context를 관리합니다.
Links: Agent Development Kit -- Vertex AI Agent Engine Sessions and Memory Bank in Vertex AI express mode.

> Vertex AI Express Mode: Vertex AI Express Mode는 Google Cloud 프로젝트 없이도 API 키만으로 Vertex AI Agent Engine의 Sessions와 Memory Bank를 무료로 체험할 수 있는 제한된 티어입니다.

4. Build agents with OSS frameworks

OneTwo open-source framework를 사용하여 agent를 구축하고 배포합니다.
Links: Blog post - OneTwo and Vertex AI Agent Engine: exploring advanced AI agent development on Google Cloud

LangGraph open-source framework를 사용하여 agent를 구축하고 배포합니다.
Links: Vertex AI SDK for Python notebook - Building and Deploying a LangGraph Application with Vertex AI Agent Engine

5. Debugging and optimizing agents

OpenTelemetry 및 Cloud Trace를 사용하여 agent를 구축하고 추적합니다.
Links: Vertex AI SDK for Python notebook - Debugging and Optimizing Agents: A Guide to Tracing in Vertex AI Agent Engine

6. Build multi-agent systems with A2A protocol (preview)

framework에 관계없이 다른 agent와 통신하고 협업하는 상호 운용 가능한 agent를 구축합니다.
자세한 내용은 A2A protocol documentation을 참조하세요.

## Enterprise security

Vertex AI Agent Engine은 enterprise security 요구사항을 충족하고, 조직의 보안 정책을 준수하며, 보안 모범 사례를 따르는 데 도움이 되는 여러 기능을 지원합니다. 다음 기능이 지원됩니다:

- VPC Service Controls: Vertex AI Agent Engine은 VPC Service Controls를 지원하여 데이터 보안을 강화하고 데이터 유출 위험을 완화합니다. VPC Service Controls가 구성되면, 배포된 agent는 BigQuery API, Cloud SQL Admin API, Vertex AI API와 같은 Google API 및 서비스에 대한 안전한 액세스를 유지하여 정의된 perimeter 내에서 원활한 작동을 확인합니다. 중요한 것은, VPC Service Controls가 모든 공용 인터넷 액세스를 효과적으로 차단하여 데이터 이동을 승인된 네트워크 경계로 제한하고 enterprise security posture를 크게 향상시킵니다.

> Note: VPC-SC 환경에서 Vertex AI Agent Engine을 사용하는 경우, perimeter에 ingress rule을 생성하여 Reasoning Engine Service Agent(service-PROJECT_NUMBER@gcp-sa-aiplatform-re.iam.gserviceaccount.com)에서 storage.googleapis.com service 및 artifactregistry.googleapis.com service로의 ingress를 허용해야 합니다.

- Private Service Connect interface: Vertex AI Agent Engine Runtime의 경우, PSC-I를 사용하면 agent가 사용자의 VPC에서 개인적으로 호스팅되는 서비스와 상호작용할 수 있습니다. 자세한 내용은 Using Private Service Connect interface with Vertex AI Agent Engine을 참조하세요.

- Customer-managed encryption keys (CMEK): Vertex AI Agent Engine은 CMEK를 지원하여 자체 encryption key로 데이터를 보호하며, Google Cloud에서 데이터를 보호하는 key에 대한 소유권과 완전한 제어를 제공합니다. 자세한 내용은 Agent Engine CMEK를 참조하세요.

- Data residency (DRZ): Vertex AI Agent Engine은 Data residency (DRZ)를 지원하여 모든 데이터(at rest 및 in use)가 지정된 지역 내에 저장되도록 보장합니다.

- HIPAA: Vertex AI Platform의 일부로서, Vertex AI Agent Engine은 HIPAA workload를 지원합니다.

- Access Transparency: Access Transparency는 Google 직원이 콘텐츠에 액세스할 때 수행하는 작업을 캡처하는 로그를 제공합니다. Vertex AI Agent Engine에 대해 Access Transparency를 활성화하는 방법에 대한 자세한 내용은 Access Transparency in Vertex AI를 참조하세요.

다음 표는 각 Agent Engine service에 대해 지원되는 enterprise security 기능을 보여줍니다:
표:

## Express mode 지원

Vertex AI Agent Engine은 express mode의 Vertex AI를 지원합니다. 이를 통해 Google Cloud project를 생성하지 않고도 Vertex AI Agent Engine을 사용할 수 있습니다.

Express mode에서 Vertex AI Agent Engine은 다음을 지원합니다:

- (Free or paid tier) Agent의 client side development 중에 Vertex AI express mode를 사용하면 API key를 사용하여 Vertex AI Studio의 모델에 액세스할 수 있습니다.

- (Free or paid tier) Express mode에서 ReasoningEngine instance를 생성할 수 있으며, 이를 통해 Session 및 Memory Bank service를 사용할 수 있습니다.

- 다음 방법을 사용하여 Vertex AI Agent Engine에 agent를 배포할 수 있습니다:

    - (Free or paid tier) From source files: Cloud Storage bucket을 사용하지 않고 로컬 source code에서 직접 agent를 배포합니다.

    - (Paid tier only) From an agent object: Express mode 계정에서 billing을 활성화해야 합니다. 이는 agent object에서 배포하려면 agent code 및 artifacts를 저장하기 위한 Cloud Storage bucket이 필요하고, Cloud Storage는 billing이 있는 express mode가 필요하기 때문입니다.

> Note: Express mode의 Vertex AI는 일반 Google Cloud project와 다른 quota를 가집니다. Vertex AI Agent Engine express mode quota 정보는 Express mode quota and system limits를 참조하세요.

## Client-based SDK로의 마이그레이션

Vertex AI SDK for Python 내의 agent_engines module은 다음 주요 이유로 client-based design으로 리팩토링되고 있습니다:

- Google ADK 및 Google Gen AI SDK와 canonical type representations에서 정렬합니다. 이는 다양한 SDK 간에 데이터 타입을 표현하는 일관되고 표준화된 방법을 보장하여 상호 운용성을 단순화하고 변환 오버헤드를 줄입니다.
- Multi-project multi-location 애플리케이션에서 Google Cloud parameter의 client-level scoping을 위해. 이를 통해 애플리케이션이 각 client instance를 특정 project 및 location 설정으로 구성하여 다양한 Google Cloud project 및 지리적 위치에 걸친 리소스와의 상호작용을 관리할 수 있습니다.
- Vertex AI Agent Engine service의 discoverability 및 cohesiveness 개선

> Note: google-cloud-aiplatform의 1.112.0 이전 버전을 사용 중인 경우, client-based Vertex AI SDK for Python로 마이그레이션하는 방법에 대한 지침은 Agent Engine SDK migration guide를 참조하세요.
