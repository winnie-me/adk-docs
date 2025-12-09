# Context Engineering

## 요약

이 문서는 AI agent 개발에서 context 관리의 중요성과 Google Agent Development Kit (ADK)의 context engineering 접근 방식을 설명합니다.
기존의 단순한 context window 확장 방식의 한계(비용, 지연시간, 신호 저하, 물리적 한계)를 지적하고, 
ADK가 context를 "컴파일된 뷰(compiled view)"로 취급하는 설계 철학을 제시합니다.
ADK의 context 아키텍처는 세 가지 핵심 원칙(저장소와 표현의 분리, 명시적 변환, 기본 범위 지정)을 기반으로 하며, Structure(계층적 모델), Relevance(관련성 관리), Multi-agent context(다중 에이전트 context)의 세 가지 기둥으로 구성됩니다.
각 섹션에서는 Working Context, Session, Memory, Artifacts의 역할과 Flows/Processors 파이프라인, Context Compaction, Context Caching 등의 메커니즘을 상세히 설명합니다.

---

AI agent 개발의 풍경은 빠르게 변화하고 있습니다.
우리는 단일 턴 챗봇 프로토타이핑을 넘어섰습니다.
오늘날 조직들은 장기 작업을 처리하기 위해 정교하고 자율적인 agent를 배포하고 있습니다: 워크플로우 자동화, 심층 연구 수행, 복잡한 코드베이스 유지 관리.

그러한 야망은 즉시 병목 현상에 부딪힙니다: context.

Agent가 더 오래 실행될수록 추적해야 하는 정보의 양—채팅 기록, tool 출력, 외부 문서, 중간 추론—이 폭발적으로 증가합니다.
일반적인 "해결책"은 foundation model의 점점 더 큰 context window에 의존하는 것이었습니다.
하지만 단순히 agent에게 텍스트를 붙여넣을 수 있는 더 많은 공간을 제공하는 것은 단일 확장 전략이 될 수 없습니다.
(**"foundation model"이 갑자기 등장한 것이 아니라, agent가 사용하는 기본 LLM을 지칭하는 용어로 자연스럽게 사용되었습니다.)

신뢰할 수 있고 효율적이며 디버깅 가능한 프로덕션 수준의 agent를 구축하기 위해 업계는 새로운 분야를 탐구하고 있습니다:

Context engineering — context를 자체 아키텍처, 라이프사이클 및 제약 조건을 가진 일급 시스템으로 취급하는 것.

복잡한 단일 또는 다중 agent 시스템을 확장한 경험을 바탕으로, 
우리는 Google Agent Development Kit (ADK)의 context stack을 설계하고 발전시켜 해당 분야를 지원합니다.
ADK는 실제 시스템에서 활성 context engineering을 달성 가능하게 만들기 위해 구축된 오픈 소스, 다중 agent 네이티브 프레임워크입니다.

## The scaling bottleneck

큰 context window는 context 관련 문제를 도와주지만 모든 context 관련 문제를 해결하지는 못합니다.
실제로, 모든 것을 하나의 거대한 prompt에 추가하는 단순한 패턴은 세 가지 압력 하에서 무너집니다:

1. Cost and latency spirals: 
Model 비용과 time-to-first-token은 context 크기에 따라 빠르게 증가합니다.
원시 기록과 장황한 tool 페이로드를 window에 "쏟아붓는" 것은 agent를 금지적으로 느리고 비싸게 만듭니다.

2. Signal degradation ("lost in the middle"): 
관련 없는 로그, 오래된 tool 출력 또는 사용 중단된 상태로 가득 찬 context window는 model을 산만하게 만들 수 있으며, 
즉각적인 지시보다는 과거 패턴에 집착하게 만듭니다.
견고한 의사 결정을 보장하기 위해 관련 정보의 밀도를 최대화해야 합니다.

3. Physical limits: 
전체 RAG 결과, 중간 artifacts 및 긴 대화 추적을 포함하는 실제 워크로드는 결국 가장 큰 고정 window도 오버플로우합니다.
더 많은 token을 문제에 던지는 것은 시간을 사지만 곡선의 형태를 바꾸지는 않습니다.
확장하려면 context가 표현되고 관리되는 방식을 변경해야 하며, 단일 호출에 얼마나 많은 것을 집어넣을 수 있는지뿐만 아니라 변경해야 합니다.

## The design thesis: context as a compiled view

이전 세대의 agent 프레임워크에서 context는 변경 가능한 문자열 버퍼처럼 취급되었습니다.
ADK는 다른 논제를 중심으로 구축되었습니다: Context는 더 풍부한 상태 저장 시스템 위의 컴파일된 뷰입니다.

그 관점에서:

- Sessions, memory, artifacts (files)는 소스입니다—상호작용과 그 데이터의 전체 구조화된 상태입니다.
- Flows와 processors는 컴파일러 파이프라인입니다—해당 상태를 변환하는 일련의 패스입니다.
- Working context는 이 한 번의 호출을 위해 LLM에 전송하는 컴파일된 뷰입니다.

이 정신 모델을 채택하면 context engineering은 prompt 체조를 중단하고 시스템 엔지니어링처럼 보이기 시작합니다.
표준 시스템 질문을 물어야 합니다: 중간 표현은 무엇인가?
어디에 compaction을 적용하는가?
변환을 어떻게 관찰 가능하게 만드는가?

ADK의 아키텍처는 세 가지 설계 원칙을 통해 이러한 질문에 답합니다:

1. Separate storage from presentation: 
우리는 지속 가능한 상태(Sessions)와 호출당 뷰(working context)를 구분합니다.
이를 통해 저장소 스키마와 prompt 형식을 독립적으로 발전시킬 수 있습니다.

2. Explicit transformations: 
Context는 임시 문자열 연결이 아닌 명명되고 순서가 지정된 processors를 통해 구축됩니다.
이것은 "컴파일" 단계를 관찰 가능하고 테스트 가능하게 만듭니다.

3. Scope by default: 
모든 model 호출과 sub-agent는 필요한 최소 context를 봅니다.
Agent는 기본적으로 범람하는 대신 tool을 통해 명시적으로 더 많은 정보에 도달해야 합니다.

ADK의 계층적 구조, 관련성 메커니즘 및 다중 agent handoff 의미론—는 본질적으로 이 "컴파일러" 논제와 세 가지 원칙의 적용입니다:

- Structure – 정보가 저장되는 방식과 model이 보는 것을 분리하는 계층적 모델입니다.
- Relevance – 지금 무엇이 중요한지 결정하는 agentic 및 인간 제어입니다.
- Multi-agent context – agent 간에 올바른 context 조각을 전달하기 위한 명시적 의미론입니다.

다음 섹션에서는 이러한 기둥을 차례로 살펴봅니다.

## 1. Structure: The tiered model

대부분의 초기 agent 시스템은 암묵적으로 단일 context window를 가정합니다.
ADK는 다른 방향으로 갑니다.
저장소와 표현을 분리하고 context를 고유한 작업을 가진 별개의 레이어로 구성합니다:

- Working context – 이 model 호출을 위한 즉각적인 prompt: 
system instructions, agent identity, 선택된 기록, tool 출력, 선택적 memory 결과 및 artifacts에 대한 참조입니다.
- Session – 상호작용의 지속 가능한 로그: 
모든 사용자 메시지, agent 응답, tool 호출, tool 결과, 제어 신호 및 오류를 구조화된 Event 객체로 캡처합니다.
- Memory – 단일 session을 초과하는 장기 지속 가능하고 검색 가능한 지식: 
사용자 기본 설정 및 과거 대화입니다.
- Artifacts – session 또는 사용자와 연결된 큰 바이너리 또는 텍스트 데이터(파일, 로그, 이미지)로, 
prompt에 붙여넣는 대신 이름과 버전으로 주소 지정됩니다.

### 1.1 Working context as a recomputed view

각 호출에 대해 ADK는 기본 상태에서 Working Context를 다시 구축합니다.
instructions와 identity로 시작하여 선택된 Session events를 가져오고 선택적으로 memory 결과를 첨부합니다.
이 뷰는 일시적입니다(호출 후 버려짐), 구성 가능합니다(저장소를 마이그레이션하지 않고 형식을 변경할 수 있음), model-agnostic입니다.

이 유연성은 컴파일러 뷰의 첫 번째 승리입니다: "prompt"를 하드코딩하는 것을 중단하고 반복할 수 있는 파생 표현으로 취급하기 시작합니다.

### 1.2 Flows and processors: context processing as a pipeline

저장소와 표현을 분리하면 하나를 다른 것으로 "컴파일"하는 기계가 필요합니다.
ADK에서 모든 LLM 기반 agent는 순서가 지정된 processors 목록을 유지하는 LLM Flow에 의해 지원됩니다.

(단순화된) SingleFlow는 다음과 같을 수 있습니다:

```python
self.request_processors += [
    basic.request_processor,
    auth_preprocessor.request_processor,
    request_confirmation.request_processor,
    instructions.request_processor,
    identity.request_processor,
    contents.request_processor,
    context_cache_processor.request_processor,
    planning.request_processor,
    code_execution.request_processor,
    output_schema_processor.request_processor,
]

self.response_processors += [
    planning.response_processor,
    code_execution.response_processor,
]
```

이러한 flows는 context를 컴파일하는 ADK의 기계입니다.
순서가 중요합니다: 각 processor는 이전 단계의 출력을 기반으로 구축됩니다.
이것은 사용자 정의 필터링, compaction 전략, 캐싱 및 다중 agent 라우팅을 위한 자연스러운 삽입 지점을 제공합니다.
더 이상 거대한 "prompt 템플릿"을 다시 작성하는 것이 아닙니다.
단순히 processors를 추가하거나 재정렬하는 것입니다.

### 1.3 Session and events: structured, language-agnostic history

ADK Session은 대화 또는 워크플로우 인스턴스의 확정적인 상태를 나타냅니다.
구체적으로, session 메타데이터(ID, 앱 이름)에 대한 컨테이너, 구조화된 변수에 대한 상태 스크래치패드, 그리고 가장 중요한—chronological Events 목록 역할을 합니다.

원시 prompt 문자열을 저장하는 대신, ADK는 모든 상호작용—사용자 메시지, agent 응답, tool 호출, 결과, 제어 신호 및 오류—를 강력하게 타입이 지정된 Event 레코드로 캡처합니다.
이 구조적 선택은 세 가지 뚜렷한 이점을 제공합니다:

Model agnosticism: 저장 형식이 prompt 형식과 분리되어 있으므로 기본 model을 교체할 수 있습니다.
Rich operations: compaction, time-travel debugging 및 memory ingestion과 같은 다운스트림 구성 요소는 불투명한 텍스트를 구문 분석하는 대신 풍부한 event stream에서 작동할 수 있습니다.
Observability: 정확한 상태 전환 및 작업을 검사할 수 있도록 분석을 위한 자연스러운 표면을 제공합니다.
이 session과 working context 사이의 다리는 contents processor입니다.
세 가지 중요한 단계를 실행하여 Session을 working context의 기록 부분으로 변환하는 무거운 작업을 수행합니다:

Selection: 관련 없는 events, 부분 events 및 model에 도달하지 않아야 하는 프레임워크 노이즈를 제거하도록 event stream을 필터링합니다.
Transformation: 나머지 events를 사용 중인 특정 model API에 대한 올바른 역할(user/assistant/tool) 및 주석을 가진 Content 객체로 평탄화합니다.
Injection: 형식이 지정된 기록을 llm_request.contents에 작성하여 다운스트림 processors—및 model 자체—가 깨끗하고 일관된 대화 추적을 받도록 보장합니다.
이 아키텍처에서 Session은 ground truth입니다.
working context는 시간이 지남에 따라 개선하고 최적화할 수 있는 계산된 투영일 뿐입니다.

### 1.4 Context compaction and filtering at the session layer

원시 events를 무기한으로 계속 추가하면 지연 시간과 token 사용량이 필연적으로 통제 불가능하게 증가합니다.
ADK의 Context Compaction 기능은 Session 레이어에서 이 문제를 공격합니다.

구성 가능한 임계값(예: 호출 횟수)에 도달하면 ADK는 비동기 프로세스를 트리거합니다.
sliding window—compaction intervals 및 overlapping size로 정의됨—에 걸쳐 오래된 events를 요약하기 위해 LLM을 사용하고 결과 요약을 "compaction" 작업을 가진 새 event로 Session에 다시 작성합니다.
중요하게도, 이것은 시스템이 요약된 원시 events를 잘라내거나 우선순위를 낮출 수 있게 합니다.

compaction이 Event stream 자체에서 작동하기 때문에 이점이 다운스트림으로 캐스케이드됩니다:

Scalability: Sessions는 극도로 오래 실행되는 대화에 대해서도 물리적으로 관리 가능하게 유지됩니다.
Clean views: contents processor는 쿼리 시간에 복잡한 로직이 필요 없이 이미 compacted된 기록에서 자동으로 작동합니다.
Decoupling: agent 코드나 템플릿 로직의 단일 라인도 건드리지 않고 compaction prompts 및 전략을 조정할 수 있습니다.
이것은 긴 context에 대한 확장 가능한 라이프사이클을 만듭니다.
엄격하게 규칙 기반 감소의 경우, ADK는 형제 작업—Filtering—를 제공하며, 여기서 사전 구축된 플러그인은 model에 도달하기 전에 결정론적 규칙을 기반으로 context를 전역적으로 삭제하거나 트리밍할 수 있습니다.

### 1.5 Context caching

최신 model은 context caching(prefix caching)을 지원하며, 이를 통해 추론 엔진이 호출 간에 attention 계산을 재사용할 수 있습니다.
ADK의 "Session"(저장소)과 "Working Context"(뷰)의 분리는 이 최적화를 위한 자연스러운 기질을 제공합니다.

아키텍처는 context window를 두 영역으로 효과적으로 나눕니다:

Stable prefixes: System instructions, agent identity 및 장기 지속 가능한 요약입니다.
Variable suffixes: 최신 사용자 턴, 새로운 tool 출력 및 작은 증분 업데이트입니다.
ADK flows와 processors가 명시적이기 때문에 cache-friendliness를 엄격한 설계 제약 조건으로 취급할 수 있습니다.
파이프라인을 주문하여 자주 재사용되는 세그먼트를 context window 앞부분에서 안정적으로 유지하면서 고도로 동적인 콘텐츠를 끝쪽으로 밀어낼 수 있습니다.
이 엄격함을 강제하기 위해 system prompts에 대한 불변성을 보장하는 primitive인 static instruction을 도입하여 cache prefix가 호출 전반에 걸쳐 유효하게 유지되도록 했습니다.

이것은 전체 스택에 걸쳐 시스템 작업으로 작동하는 context engineering의 주요 예입니다: model이 보는 것뿐만 아니라 하드웨어가 기본 tensor 작업을 다시 계산해야 하는 빈도를 최적화하고 있습니다.

## 2. Relevance: Agentic management of what matters now

구조가 확립되면 핵심 과제는 관련성으로 이동합니다: 계층적 context 아키텍처가 주어지면, 지금 model의 활성 window에 어떤 특정 정보가 속하는가?

ADK는 인간 도메인 지식과 agentic 의사 결정 간의 협력을 통해 이에 답합니다.
하드코딩된 규칙에만 의존하는 것은 비용 효율적이지만 경직적입니다.
agent가 모든 것을 탐색하도록 하는 것에만 의존하는 것은 유연하지만 금지적으로 비싸고 불안정합니다.

최적의 Working Context는 둘 사이의 협상입니다.
인간 엔지니어는 아키텍처를 정의합니다—데이터가 어디에 있는지, 어떻게 요약되는지, 어떤 필터가 적용되는지.
그런 다음 Agent는 지능을 제공하여 즉각적인 사용자 요청을 충족하기 위해 특정 memory 블록이나 artifacts에 "도달"할 시기를 동적으로 결정합니다.

### 2.1 Artifacts: externalizing large state

초기 agent 구현은 종종 "context dumping" 함정에 빠집니다: 큰 페이로드—5MB CSV, 거대한 JSON API 응답 또는 전체 PDF 전사—를 채팅 기록에 직접 배치합니다.
이것은 session에 영구적인 세금을 만듭니다.
모든 후속 턴이 해당 페이로드를 끌어당겨 중요한 지시를 묻고 비용을 부풀립니다.

ADK는 큰 데이터를 Artifacts로 취급하여 이를 해결합니다: ArtifactService에 의해 관리되는 명명되고 버전이 지정된 바이너리 또는 텍스트 객체입니다.

개념적으로 ADK는 큰 데이터에 handle pattern을 적용합니다.
큰 데이터는 prompt가 아닌 artifact store에 있습니다.
기본적으로 agent는 request processor를 통해 가벼운 참조(이름 및 요약)만 봅니다.
agent가 질문에 답하기 위해 원시 데이터가 필요할 때—그리고 그때만—LoadArtifactsTool을 사용합니다.
이 작업은 콘텐츠를 Working Context에 일시적으로 로드합니다.

중요하게도, ADK는 ephemeral expansion을 지원합니다.
model 호출 또는 작업이 완료되면 artifact는 기본적으로 working context에서 언로드됩니다.
이것은 "모든 prompt에 5MB의 노이즈"를 정확한 주문형 리소스로 바꿉니다.
데이터는 거대할 수 있지만 context window는 여전히 lean합니다.

### 2.2 Memory: long-term knowledge, retrieved on demand

Artifacts가 개별적이고 큰 객체를 처리하는 곳에서, ADK의 Memory 레이어는 단일 session을 초과하는 장기 지속 가능하고 의미론적 지식을 관리합니다—사용자 기본 설정, 과거 결정 및 도메인 사실.

우리는 두 가지 원칙을 중심으로 MemoryService를 설계했습니다: memory는 검색 가능해야 하며(영구적으로 고정되지 않음), 검색은 agent 지시적이어야 합니다.

MemoryService는 데이터—종종 완료된 Sessions에서—를 vector 또는 keyword corpus로 수집합니다.
그런 다음 agent는 두 가지 뚜렷한 패턴을 통해 이 지식에 액세스합니다:

Reactive recall: agent는 지식 격차("사용자의 식이 제한은 무엇인가?")를 인식하고 명시적으로 load_memory_tool을 호출하여 corpus를 검색합니다.
Proactive recall: 시스템은 pre-processor를 사용하여 최신 사용자 입력을 기반으로 유사성 검색을 실행하고, model이 호출되기 전에 preload_memory_tool을 통해 가능성이 높은 관련 스니펫을 주입합니다.
이 접근 방식은 "context stuffing" 안티 패턴을 "memory-based" 워크플로우로 대체합니다.
agent는 이전에 가졌던 모든 대화의 무게를 지니는 대신 현재 단계에 필요한 정확한 스니펫을 회상합니다.

## 3. Multi-agent context: who sees what, when

단일 agent 시스템은 context 팽창으로 어려움을 겪습니다.
다중 agent 시스템은 이를 증폭시킵니다.
루트 agent가 전체 기록을 sub-agent에 전달하고, 해당 sub-agent가 동일한 작업을 수행하면 context 폭발을 트리거합니다.
token 수가 급증하고 sub-agent는 관련 없는 대화 기록으로 혼란스러워집니다.

agent가 다른 agent를 호출할 때마다 ADK는 callee가 보는 것을 명시적으로 범위를 지정할 수 있게 합니다—아마도 최신 사용자 쿼리와 하나의 artifact만—대부분의 조상 기록을 억제하면서.

### 3.1 Two multi-agent interaction patterns

높은 수준에서 ADK는 다중 agent 상호작용을 두 가지 뚜렷한 아키텍처 패턴으로 매핑합니다.

첫 번째는 Agents as Tools입니다.
여기서 루트 agent는 특수화된 agent를 엄격하게 함수로 취급합니다: 집중된 prompt로 호출하고, 결과를 얻고, 계속 진행합니다.
callee는 특정 지시와 필요한 artifacts만 봅니다—기록 없음.

두 번째는 Agent Transfer (Hierarchy)입니다.
여기서 제어는 대화를 계속하기 위해 sub-agent에 완전히 전달됩니다.
sub-agent는 Session에 대한 뷰를 상속받고 워크플로우를 구동할 수 있으며, 자체 tool을 호출하거나 체인을 따라 더 아래로 제어를 전달할 수 있습니다.

### 3.2 Scoped handoffs for agent transfer

Handoff 동작은 callee의 include_contents와 같은 노브에 의해 제어되며, 이는 루트 agent에서 sub-agent로 얼마나 많은 context가 흐르는지 결정합니다.
기본 모드에서 ADK는 호출자의 working context의 전체 내용을 전달합니다—sub-agent가 전체 기록에서 진정으로 이익을 얻을 때 유용합니다.
none 모드에서 sub-agent는 이전 기록을 보지 않습니다.
구성한 새 prompt만 받습니다(예: 최신 사용자 턴과 몇 가지 tool 호출 및 응답).
특수화된 agent는 기본적으로 거대한 전사를 상속받는 대신 필요한 최소 context를 얻습니다.

sub-agent의 context도 processors를 통해 구축되기 때문에 이러한 handoff 규칙은 단일 agent 호출과 동일한 flow 파이프라인에 연결됩니다.
별도의 다중 agent 기계 레이어가 필요하지 않습니다.
기존 context 컴파일러가 볼 수 있는 업스트림 상태의 양을 변경하는 것뿐입니다.

### 3.3 Translating conversations for agent transfer

Foundation model은 고정된 역할 스키마에서 작동합니다: system, user 및 assistant.
그들은 "Assistant A"와 "Assistant B"를 기본적으로 이해하지 못합니다.

ADK가 제어를 전달할 때, 새로운 agent가 일관된 working context를 보도록 기존 대화를 종종 재구성해야 합니다.
새로운 agent가 이전 agent의 "Assistant" 메시지 스트림을 단순히 보면, 자신이 해당 작업을 수행했다고 환각을 일으킬 것입니다.

이를 방지하기 위해 ADK는 handoff 중에 활성 번역을 수행합니다:

Narrative casting: 이전 "Assistant" 메시지는 새로운 agent의 자체 출력으로 나타나는 대신 narrative context로 재캐스팅될 수 있습니다(예: 역할 수정 또는 [For context]: Agent B said...와 같은 태그 주입).
Action attribution: 다른 agent의 tool 호출은 표시되거나 요약되어 새로운 agent가 자체 기능과 실행을 혼동하지 않고 결과에 대해 작동합니다.
효과적으로, ADK는 sub-agent의 관점에서 새로운 Working Context를 구축하면서 Session의 사실적 기록을 보존합니다.
이것은 각 agent가 "Assistant" 역할을 가정할 수 있도록 정확성을 보장하면서 더 넓은 시스템의 기록을 자신에게 잘못 귀속시키지 않습니다.

## Conclusion

우리가 agent가 더 긴 수평선을 다루도록 밀어붙일 때, "context 관리"는 더 이상 "문자열 조작"을 의미할 수 없습니다.
저장소 및 계산과 함께 아키텍처 관심사로 취급되어야 합니다.

ADK의 context 아키텍처—계층적 저장소, 컴파일된 뷰, 파이프라인 처리 및 엄격한 범위 지정—는 이 도전에 대한 우리의 답변입니다.
이것은 agent를 흥미로운 프로토타입에서 확장 가능하고 신뢰할 수 있는 프로덕션 시스템으로 이동하는 데 필요한 엄격한 시스템 엔지니어링을 캡슐화합니다.
