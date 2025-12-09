# Google ADK 라이브러리 클래스 다이어그램

## 주요 클래스 상속 관계

```mermaid
classDiagram
    %% Agent 계층
    class BaseAgent {
        +str name
        +str description
        +BaseAgent parent_agent
        +list[BaseAgent] sub_agents
        +run_async()
        +run_live()
        +find_agent()
        +clone()
    }
    
    class LlmAgent {
        +Union[str, BaseLlm] model
        +str instruction
        +str global_instruction
        +list[ToolUnion] tools
        +BasePlanner planner
        +BaseCodeExecutor code_executor
        +canonical_model()
        +canonical_instruction()
    }
    
    class LangGraphAgent {
        +CompiledGraph graph
        +str instruction
    }
    
    class LoopAgent {
        +Optional[int] max_iterations
    }
    
    class SequentialAgent {
    }
    
    class ParallelAgent {
    }
    
    class RemoteA2aAgent {
    }
    
    %% Config 계층
    class BaseAgentConfig {
        +str agent_class
        +str name
        +str description
        +list[AgentRefConfig] sub_agents
    }
    
    class LlmAgentConfig {
        +str model
        +str instruction
        +bool disallow_transfer_to_parent
        +bool disallow_transfer_to_peers
        +list[ToolConfig] tools
    }
    
    class LoopAgentConfig {
        +Optional[int] max_iterations
    }
    
    class SequentialAgentConfig {
    }
    
    class ParallelAgentConfig {
    }
    
    %% Runner 계층
    class Runner {
        +str app_name
        +BaseAgent agent
        +BaseArtifactService artifact_service
        +BaseSessionService session_service
        +BaseMemoryService memory_service
        +run()
        +run_async()
        +run_live()
    }
    
    class InMemoryRunner {
    }
    
    %% Tool 계층
    class BaseTool {
        <<abstract>>
        +str name
        +str description
        +bool is_long_running
        +run_async()
        +_get_declaration()
    }
    
    %% LLM 계층
    class BaseLlm {
        <<abstract>>
        +str model
        +generate_content_async()
        +supported_models()
    }
    
    %% Flow 계층
    class BaseLlmFlow {
        <<abstract>>
        +run_async()
        +run_live()
    }
    
    %% 상속 관계
    BaseAgent <|-- LlmAgent
    BaseAgent <|-- LangGraphAgent
    BaseAgent <|-- LoopAgent
    BaseAgent <|-- SequentialAgent
    BaseAgent <|-- ParallelAgent
    BaseAgent <|-- RemoteA2aAgent
    
    BaseAgentConfig <|-- LlmAgentConfig
    BaseAgentConfig <|-- LoopAgentConfig
    BaseAgentConfig <|-- SequentialAgentConfig
    BaseAgentConfig <|-- ParallelAgentConfig
    
    Runner <|-- InMemoryRunner
    
    %% 관계
    LlmAgent --> BaseLlm : uses
    LlmAgent --> BaseTool : uses
    LlmAgent --> BaseLlmFlow : uses
    LlmAgent --> BasePlanner : uses
    LlmAgent --> BaseCodeExecutor : uses
    LlmAgent --> LlmAgentConfig : config_type
    
    Runner --> BaseAgent : manages
    Runner --> BaseArtifactService : uses
    Runner --> BaseSessionService : uses
    Runner --> BaseMemoryService : uses
    
    BaseAgent --> BaseAgentConfig : config_type
```

## 주요 클래스 설명

### Agent 계층
- **BaseAgent**: 모든 에이전트의 기본 클래스. 에이전트 트리 구조와 실행 메서드를 제공합니다.
- **LlmAgent**: LLM 기반 에이전트로, 가장 일반적으로 사용되는 에이전트 타입입니다.
- **LangGraphAgent**: LangGraph를 사용하는 에이전트입니다.
- **LoopAgent**: 서브 에이전트를 루프로 실행하는 에이전트입니다.
- **SequentialAgent**: 서브 에이전트를 순차적으로 실행하는 에이전트입니다.
- **ParallelAgent**: 서브 에이전트를 병렬로 실행하는 에이전트입니다.
- **RemoteA2aAgent**: A2A 프로토콜을 사용하는 원격 에이전트입니다.

### Config 계층
- **BaseAgentConfig**: 모든 에이전트 설정의 기본 클래스입니다.
- 각 에이전트 타입에 대응하는 Config 클래스가 존재합니다.

### Runner 계층
- **Runner**: 에이전트를 실행하고 세션, 아티팩트, 메모리 서비스를 관리합니다.
- **InMemoryRunner**: 테스트 및 개발용 인메모리 구현입니다.

### Tool 계층
- **BaseTool**: 모든 도구의 기본 추상 클래스입니다.

### LLM 계층
- **BaseLlm**: 모든 LLM 모델의 기본 추상 클래스입니다.

### Flow 계층
- **BaseLlmFlow**: LLM 호출을 관리하는 플로우의 기본 추상 클래스입니다.

