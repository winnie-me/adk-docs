# Google ADK 프레임워크 주요 컴포넌트 및 의존성 그래프

## 컴포넌트 의존성 그래프

```mermaid
graph TB
    %% 핵심 실행 컴포넌트
    Runner[Runner<br/>실행 관리자]
    InMemoryRunner[InMemoryRunner<br/>인메모리 실행]
    
    %% 에이전트 계층
    BaseAgent[BaseAgent<br/>기본 에이전트]
    LlmAgent[LlmAgent<br/>LLM 에이전트]
    LangGraphAgent[LangGraphAgent<br/>LangGraph 에이전트]
    LoopAgent[LoopAgent<br/>루프 에이전트]
    SequentialAgent[SequentialAgent<br/>순차 에이전트]
    ParallelAgent[ParallelAgent<br/>병렬 에이전트]
    RemoteA2aAgent[RemoteA2aAgent<br/>원격 A2A 에이전트]
    
    %% 플로우 계층
    BaseLlmFlow[BaseLlmFlow<br/>기본 LLM 플로우]
    AutoFlow[AutoFlow<br/>자동 플로우]
    SingleFlow[SingleFlow<br/>단일 플로우]
    
    %% 모델 계층
    BaseLlm[BaseLlm<br/>기본 LLM]
    GoogleLlm[GoogleLlm<br/>Google LLM]
    AnthropicLlm[AnthropicLlm<br/>Anthropic LLM]
    LiteLlm[LiteLlm<br/>Lite LLM]
    LLMRegistry[LLMRegistry<br/>LLM 레지스트리]
    BaseLlmConnection[BaseLlmConnection<br/>LLM 연결]
    GeminiLlmConnection[GeminiLlmConnection<br/>Gemini 연결]
    
    %% 도구 시스템
    BaseTool[BaseTool<br/>기본 도구]
    FunctionTool[FunctionTool<br/>함수 도구]
    BaseToolset[BaseToolset<br/>도구셋]
    ToolContext[ToolContext<br/>도구 컨텍스트]
    
    %% 플러그인 시스템
    BasePlugin[BasePlugin<br/>기본 플러그인]
    PluginManager[PluginManager<br/>플러그인 관리자]
    
    %% 서비스 계층
    BaseSessionService[BaseSessionService<br/>세션 서비스]
    InMemorySessionService[InMemorySessionService<br/>인메모리 세션]
    BaseMemoryService[BaseMemoryService<br/>메모리 서비스]
    InMemoryMemoryService[InMemoryMemoryService<br/>인메모리 메모리]
    VertexAiMemoryBankService[VertexAiMemoryBankService<br/>Vertex AI 메모리]
    VertexAiRagMemoryService[VertexAiRagMemoryService<br/>Vertex AI RAG]
    BaseArtifactService[BaseArtifactService<br/>아티팩트 서비스]
    InMemoryArtifactService[InMemoryArtifactService<br/>인메모리 아티팩트]
    GcsArtifactService[GcsArtifactService<br/>GCS 아티팩트]
    BaseCredentialService[BaseCredentialService<br/>인증 서비스]
    
    %% 이벤트 시스템
    Event[Event<br/>이벤트]
    EventActions[EventActions<br/>이벤트 액션]
    LlmResponse[LlmResponse<br/>LLM 응답]
    LlmRequest[LlmRequest<br/>LLM 요청]
    
    %% 컨텍스트
    InvocationContext[InvocationContext<br/>호출 컨텍스트]
    CallbackContext[CallbackContext<br/>콜백 컨텍스트]
    ReadonlyContext[ReadonlyContext<br/>읽기 전용 컨텍스트]
    Session[Session<br/>세션]
    
    %% 코드 실행기
    BaseCodeExecutor[BaseCodeExecutor<br/>기본 코드 실행기]
    BuiltInCodeExecutor[BuiltInCodeExecutor<br/>내장 코드 실행기]
    VertexAiCodeExecutor[VertexAiCodeExecutor<br/>Vertex AI 코드 실행기]
    ContainerCodeExecutor[ContainerCodeExecutor<br/>컨테이너 코드 실행기]
    
    %% 플래너
    BasePlanner[BasePlanner<br/>기본 플래너]
    
    %% 인증 시스템
    AuthTool[AuthTool<br/>인증 도구]
    AuthHandler[AuthHandler<br/>인증 핸들러]
    CredentialManager[CredentialManager<br/>자격 증명 관리자]
    
    %% 평가 시스템
    BaseEvalService[BaseEvalService<br/>기본 평가 서비스]
    LocalEvalService[LocalEvalService<br/>로컬 평가 서비스]
    AgentEvaluator[AgentEvaluator<br/>에이전트 평가자]
    
    %% 의존성 관계
    Runner --> BaseAgent
    Runner --> BaseSessionService
    Runner --> BaseMemoryService
    Runner --> BaseArtifactService
    Runner --> BaseCredentialService
    Runner --> PluginManager
    Runner --> Event
    Runner --> InvocationContext
    Runner --> Session
    
    InMemoryRunner -.->|상속| Runner
    InMemoryRunner --> InMemorySessionService
    InMemoryRunner --> InMemoryMemoryService
    InMemoryRunner --> InMemoryArtifactService
    
    BaseAgent --> Event
    BaseAgent --> InvocationContext
    BaseAgent --> CallbackContext
    
    LlmAgent -.->|상속| BaseAgent
    LlmAgent --> BaseLlmFlow
    LlmAgent --> BaseLlm
    LlmAgent --> BaseTool
    LlmAgent --> BasePlanner
    LlmAgent --> BaseCodeExecutor
    LlmAgent --> LlmRequest
    LlmAgent --> LlmResponse
    
    LangGraphAgent -.->|상속| BaseAgent
    LoopAgent -.->|상속| BaseAgent
    SequentialAgent -.->|상속| BaseAgent
    ParallelAgent -.->|상속| BaseAgent
    RemoteA2aAgent -.->|상속| BaseAgent
    
    BaseLlmFlow --> BaseLlm
    BaseLlmFlow --> BaseLlmConnection
    BaseLlmFlow --> LlmRequest
    BaseLlmFlow --> LlmResponse
    BaseLlmFlow --> Event
    BaseLlmFlow --> InvocationContext
    BaseLlmFlow --> BaseTool
    BaseLlmFlow --> BaseToolset
    
    AutoFlow -.->|상속| BaseLlmFlow
    SingleFlow -.->|상속| BaseLlmFlow
    
    BaseLlm --> LlmRequest
    BaseLlm --> LlmResponse
    BaseLlm --> BaseLlmConnection
    
    GoogleLlm -.->|상속| BaseLlm
    AnthropicLlm -.->|상속| BaseLlm
    LiteLlm -.->|상속| BaseLlm
    
    BaseLlmConnection --> LlmRequest
    BaseLlmConnection --> LlmResponse
    GeminiLlmConnection -.->|상속| BaseLlmConnection
    
    LLMRegistry --> BaseLlm
    
    BaseTool --> ToolContext
    BaseTool --> LlmRequest
    FunctionTool -.->|상속| BaseTool
    BaseToolset --> BaseTool
    BaseToolset --> ToolContext
    
    BasePlugin --> Event
    BasePlugin --> LlmRequest
    BasePlugin --> LlmResponse
    BasePlugin --> BaseTool
    BasePlugin --> InvocationContext
    BasePlugin --> CallbackContext
    
    PluginManager --> BasePlugin
    
    BaseSessionService --> Session
    BaseSessionService --> Event
    InMemorySessionService -.->|상속| BaseSessionService
    
    BaseMemoryService --> MemoryEntry
    InMemoryMemoryService -.->|상속| BaseMemoryService
    VertexAiMemoryBankService -.->|상속| BaseMemoryService
    VertexAiRagMemoryService -.->|상속| BaseMemoryService
    
    BaseArtifactService --> types.Part
    InMemoryArtifactService -.->|상속| BaseArtifactService
    GcsArtifactService -.->|상속| BaseArtifactService
    
    Event -.->|상속| LlmResponse
    Event --> EventActions
    Event --> InvocationContext
    
    InvocationContext --> Session
    InvocationContext --> BaseAgent
    InvocationContext --> BaseSessionService
    InvocationContext --> BaseMemoryService
    InvocationContext --> BaseArtifactService
    InvocationContext --> BaseCredentialService
    InvocationContext --> PluginManager
    InvocationContext --> LiveRequestQueue
    
    CallbackContext --> InvocationContext
    CallbackContext --> EventActions
    
    ReadonlyContext --> InvocationContext
    
    BaseCodeExecutor --> CodeExecutorContext
    BuiltInCodeExecutor -.->|상속| BaseCodeExecutor
    VertexAiCodeExecutor -.->|상속| BaseCodeExecutor
    ContainerCodeExecutor -.->|상속| BaseCodeExecutor
    
    BasePlanner --> LlmRequest
    
    AuthTool -.->|상속| BaseTool
    AuthHandler --> AuthTool
    CredentialManager --> BaseCredentialService
    
    BaseEvalService --> Event
    LocalEvalService -.->|상속| BaseEvalService
    AgentEvaluator --> BaseEvalService
    
    %% 스타일링
    classDef coreComponent fill:#e1f5ff,stroke:#01579b,stroke-width:3px
    classDef agentComponent fill:#fff4e1,stroke:#e65100,stroke-width:2px
    classDef serviceComponent fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef modelComponent fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    classDef toolComponent fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef eventComponent fill:#e0f2f1,stroke:#004d40,stroke-width:2px
    
    class Runner,InMemoryRunner coreComponent
    class BaseAgent,LlmAgent,LangGraphAgent,LoopAgent,SequentialAgent,ParallelAgent,RemoteA2aAgent agentComponent
    class BaseSessionService,InMemorySessionService,BaseMemoryService,InMemoryMemoryService,VertexAiMemoryBankService,VertexAiRagMemoryService,BaseArtifactService,InMemoryArtifactService,GcsArtifactService,BaseCredentialService serviceComponent
    class BaseLlm,GoogleLlm,AnthropicLlm,LiteLlm,LLMRegistry,BaseLlmConnection,GeminiLlmConnection,BaseLlmFlow,AutoFlow,SingleFlow modelComponent
    class BaseTool,FunctionTool,BaseToolset,ToolContext,BaseCodeExecutor,BuiltInCodeExecutor,VertexAiCodeExecutor,ContainerCodeExecutor,BasePlanner,AuthTool toolComponent
    class Event,EventActions,LlmResponse,LlmRequest,InvocationContext,CallbackContext,ReadonlyContext,Session eventComponent
```

## 컴포넌트 계층 구조

```mermaid
graph TD
    subgraph "실행 계층 (Execution Layer)"
        Runner[Runner]
        InMemoryRunner[InMemoryRunner]
    end
    
    subgraph "에이전트 계층 (Agent Layer)"
        BaseAgent[BaseAgent]
        LlmAgent[LlmAgent]
        LangGraphAgent[LangGraphAgent]
        LoopAgent[LoopAgent]
        SequentialAgent[SequentialAgent]
        ParallelAgent[ParallelAgent]
        RemoteA2aAgent[RemoteA2aAgent]
    end
    
    subgraph "플로우 계층 (Flow Layer)"
        BaseLlmFlow[BaseLlmFlow]
        AutoFlow[AutoFlow]
        SingleFlow[SingleFlow]
    end
    
    subgraph "모델 계층 (Model Layer)"
        BaseLlm[BaseLlm]
        GoogleLlm[GoogleLlm]
        AnthropicLlm[AnthropicLlm]
        LiteLlm[LiteLlm]
        BaseLlmConnection[BaseLlmConnection]
        GeminiLlmConnection[GeminiLlmConnection]
    end
    
    subgraph "도구 계층 (Tool Layer)"
        BaseTool[BaseTool]
        FunctionTool[FunctionTool]
        BaseToolset[BaseToolset]
        BaseCodeExecutor[BaseCodeExecutor]
        BasePlanner[BasePlanner]
        AuthTool[AuthTool]
    end
    
    subgraph "서비스 계층 (Service Layer)"
        BaseSessionService[BaseSessionService]
        BaseMemoryService[BaseMemoryService]
        BaseArtifactService[BaseArtifactService]
        BaseCredentialService[BaseCredentialService]
    end
    
    subgraph "플러그인 계층 (Plugin Layer)"
        BasePlugin[BasePlugin]
        PluginManager[PluginManager]
    end
    
    subgraph "이벤트 계층 (Event Layer)"
        Event[Event]
        EventActions[EventActions]
        LlmResponse[LlmResponse]
        LlmRequest[LlmRequest]
    end
    
    subgraph "컨텍스트 계층 (Context Layer)"
        InvocationContext[InvocationContext]
        CallbackContext[CallbackContext]
        ReadonlyContext[ReadonlyContext]
        Session[Session]
    end
    
    Runner --> BaseAgent
    Runner --> BaseSessionService
    Runner --> BaseMemoryService
    Runner --> BaseArtifactService
    Runner --> BaseCredentialService
    Runner --> PluginManager
    
    BaseAgent --> BaseLlmFlow
    BaseAgent --> Event
    BaseAgent --> InvocationContext
    
    LlmAgent --> BaseLlm
    LlmAgent --> BaseTool
    LlmAgent --> BasePlanner
    LlmAgent --> BaseCodeExecutor
    
    BaseLlmFlow --> BaseLlm
    BaseLlmFlow --> BaseLlmConnection
    BaseLlmFlow --> LlmRequest
    BaseLlmFlow --> LlmResponse
    BaseLlmFlow --> Event
    BaseLlmFlow --> BaseTool
    
    BaseLlm --> BaseLlmConnection
    BaseLlm --> LlmRequest
    BaseLlm --> LlmResponse
    
    BaseTool --> ToolContext
    BaseTool --> LlmRequest
    
    BasePlugin --> Event
    BasePlugin --> LlmRequest
    BasePlugin --> LlmResponse
    BasePlugin --> BaseTool
    
    Event --> LlmResponse
    Event --> EventActions
    
    InvocationContext --> Session
    InvocationContext --> BaseAgent
    InvocationContext --> BaseSessionService
    InvocationContext --> BaseMemoryService
    InvocationContext --> BaseArtifactService
    InvocationContext --> BaseCredentialService
    InvocationContext --> PluginManager
```

## 데이터 흐름 그래프

```mermaid
graph LR
    subgraph "입력"
        UserInput[사용자 입력]
        Config[설정]
    end
    
    subgraph "Runner"
        Runner[Runner]
        RunConfig[RunConfig]
    end
    
    subgraph "Agent"
        Agent[Agent]
        AgentConfig[AgentConfig]
    end
    
    subgraph "Flow"
        Flow[BaseLlmFlow]
        Preprocess[전처리]
        Postprocess[후처리]
    end
    
    subgraph "Model"
        LLM[BaseLlm]
        Connection[BaseLlmConnection]
    end
    
    subgraph "Tool"
        Tool[BaseTool]
        Toolset[BaseToolset]
    end
    
    subgraph "Service"
        SessionService[SessionService]
        MemoryService[MemoryService]
        ArtifactService[ArtifactService]
    end
    
    subgraph "Event"
        Event[Event]
        LlmRequest[LlmRequest]
        LlmResponse[LlmResponse]
    end
    
    subgraph "Output"
        EventStream[Event Stream]
        Session[Session]
    end
    
    UserInput --> Runner
    Config --> Runner
    Runner --> Agent
    Runner --> SessionService
    Runner --> MemoryService
    Runner --> ArtifactService
    
    Agent --> Flow
    Agent --> Tool
    Agent --> AgentConfig
    
    Flow --> Preprocess
    Preprocess --> LlmRequest
    LlmRequest --> LLM
    LLM --> Connection
    Connection --> LlmResponse
    LlmResponse --> Postprocess
    Postprocess --> Event
    
    Tool --> Toolset
    Tool --> LlmRequest
    Tool --> Event
    
    Event --> EventStream
    Event --> SessionService
    SessionService --> Session
    MemoryService --> Session
    
    style UserInput fill:#e1f5ff
    style EventStream fill:#e8f5e9
    style Session fill:#e8f5e9
```

## 주요 컴포넌트 설명

### 1. 실행 계층 (Execution Layer)
- **Runner**: 에이전트 실행을 관리하는 핵심 컴포넌트
- **InMemoryRunner**: 테스트 및 개발용 인메모리 구현

### 2. 에이전트 계층 (Agent Layer)
- **BaseAgent**: 모든 에이전트의 기본 클래스
- **LlmAgent**: LLM 기반 에이전트 (가장 일반적)
- **LangGraphAgent**: LangGraph를 사용하는 에이전트
- **LoopAgent, SequentialAgent, ParallelAgent**: 서브 에이전트 실행 방식에 따른 변형
- **RemoteA2aAgent**: A2A 프로토콜을 사용하는 원격 에이전트

### 3. 플로우 계층 (Flow Layer)
- **BaseLlmFlow**: LLM 호출을 관리하는 기본 플로우
- **AutoFlow**: 자동 에이전트 전환 지원
- **SingleFlow**: 단일 에이전트 실행

### 4. 모델 계층 (Model Layer)
- **BaseLlm**: 모든 LLM의 기본 클래스
- **GoogleLlm, AnthropicLlm, LiteLlm**: 다양한 LLM 제공자 구현
- **BaseLlmConnection**: LLM 연결 관리
- **LLMRegistry**: LLM 등록 및 관리

### 5. 도구 계층 (Tool Layer)
- **BaseTool**: 모든 도구의 기본 클래스
- **FunctionTool**: 함수를 도구로 변환
- **BaseToolset**: 도구 그룹 관리
- **BaseCodeExecutor**: 코드 실행기
- **BasePlanner**: 계획 수립 도구

### 6. 서비스 계층 (Service Layer)
- **BaseSessionService**: 세션 관리
- **BaseMemoryService**: 메모리 관리 (RAG 지원)
- **BaseArtifactService**: 아티팩트 저장
- **BaseCredentialService**: 인증 정보 관리

### 7. 플러그인 계층 (Plugin Layer)
- **BasePlugin**: 플러그인 기본 클래스
- **PluginManager**: 플러그인 관리 및 실행

### 8. 이벤트 계층 (Event Layer)
- **Event**: 대화 이벤트
- **EventActions**: 이벤트 액션 (전환, 상태 변경 등)
- **LlmRequest/LlmResponse**: LLM 요청/응답

### 9. 컨텍스트 계층 (Context Layer)
- **InvocationContext**: 호출 컨텍스트 (모든 서비스 참조)
- **CallbackContext**: 콜백 컨텍스트
- **ReadonlyContext**: 읽기 전용 컨텍스트
- **Session**: 세션 데이터

## 의존성 규칙

1. **상위 계층 → 하위 계층**: 실행 계층이 에이전트 계층에 의존
2. **에이전트 → 플로우 → 모델**: 에이전트가 플로우를 사용하고, 플로우가 모델을 사용
3. **플러그인은 모든 계층에 접근**: 플러그인은 이벤트, 요청, 응답을 수정 가능
4. **서비스는 독립적**: 각 서비스는 독립적으로 구현 가능
5. **이벤트 중심 아키텍처**: 모든 통신은 Event를 통해 이루어짐

