# Types of memory

## 요약

이 문서는 Memory의 다양한 유형과 분류 방법을 설명합니다. Memory는 정보가 저장되는 방식과 캡처된 방식에 따라 분류할 수 있으며, content와 metadata로 구성됩니다. 정보 유형 측면에서는 declarative memories("knowing what")와 procedural memories("knowing how")로 구분됩니다. Organization patterns에는 Collections, Structured User Profile, "Rolling Summary"가 있습니다. Storage architectures는 vector databases(의미적 유사성 기반 검색)와 knowledge graphs(엔티티 관계 네트워크)로 구분되며, hybrid 접근 방식도 가능합니다. Creation mechanisms는 explicit/implicit, internal/external로 구분됩니다. Memory scope는 User-Level, Session-Level, Application-level로 나뉩니다. Multimodal memory는 소스가 multimodal인지, 또는 content가 multimodal인지에 따라 구분됩니다.

---

Agent의 memory는 정보가 저장되는 방식과 캡처된 방식에 따라 분류할 수 있습니다. 이러한 다양한 유형의 memory는 사용자와 그들의 요구에 대한 풍부하고 맥락적인 이해를 만들기 위해 함께 작동합니다. 모든 유형의 memories에 걸쳐, memories는 예측적이 아닌 기술적이라는 규칙이 적용됩니다.

"Memory"는 memory manager에 의해 반환되고 agent가 context로 사용하는 원자적 context 조각입니다. 정확한 schema는 다를 수 있지만, 단일 memory는 일반적으로 두 가지 주요 구성 요소로 구성됩니다: content와 metadata.

Content는 소스 데이터(즉, 세션의 원시 대화)에서 추출된 memory의 본질입니다. 중요한 것은, content는 framework-agnostic하도록 설계되어 모든 agent가 쉽게 수용할 수 있는 간단한 데이터 구조를 사용한다는 것입니다. Content는 structured 또는 unstructured 데이터일 수 있습니다. 
Structured memories는 일반적으로 dictionary나 JSON과 같은 범용 형식으로 저장되는 정보를 포함합니다. 그 schema는 일반적으로 특정 framework가 아닌 개발자에 의해 정의됩니다. 예를 들어, {"seat_preference": "Window"}입니다. 
Unstructured memories는 더 긴 상호작용, 이벤트, 또는 주제의 본질을 캡처하는 자연어 설명입니다. 예를 들어, "The user prefers a window seat."입니다.

- Content
    - 소스 데이터(즉, 세션의 원시 대화)에서 추출된 memory의 본질
    - framework-agnostic하도록 설계되어 모든 agent가 쉽게 수용할 수 있는 간단한 데이터 구조를 사용
    - structured 또는 unstructured 데이터
        - Structured memories: dictionary나 JSON과 같은 범용 형식으로 저장되는 정보. schema는 일반적으로 특정 framework가 아닌 개발자가 정의
        - Unstructured memories: 더 긴 상호작용, 이벤트, 또는 주제의 본질을 캡처하는 자연어 설명

Metadata는 memory에 대한 context를 제공하며, 일반적으로 간단한 문자열로 저장됩니다. 이것은 memory의 고유 식별자, memory의 "소유자"에 대한 식별자, 그리고 memory의 content나 데이터 소스를 설명하는 레이블을 포함할 수 있습니다.

- Metadata
    - memory에 대한 context를 제공. 일반적으로 간단한 문자열
    - 포함 정보 예시
        - memory의 고유 식별자, 
        - memory의 "소유자"에 대한 식별자, 
        - 그리고 memory의 content나 데이터 소스를 설명하는 레이블

## Types of information

기본 구조를 넘어서, memories는 그들이 나타내는 지식의 근본적인 유형에 따라 분류할 수 있습니다. 이 구분은 agent가 memories를 사용하는 방법을 이해하는 데 중요하며, 인지 과학에서 파생된 두 가지 주요 기능적 범주로 memory를 분리합니다: declarative memories("knowing what")와 procedural memories("knowing how").

Declarative memory는 agent의 사실, 수치, 이벤트에 대한 지식입니다. Agent가 명시적으로 진술하거나 "선언"할 수 있는 모든 정보입니다. Memory가 "what" 질문에 대한 답변이라면, 그것은 declarative입니다. 이 범주는 일반적인 세계 지식(Semantic)과 특정 사용자 사실(Entity/Episodic)을 모두 포함합니다.

- Declarative memory
    - agent의 사실, 수치, 이벤트에 대한 지식. Agent가 명시적으로 진술하거나 "선언"할 수 있는 모든 정보
        - ex. "what" 질문에 대한 답변
    - 일반적인 세계 지식(Semantic)과 특정 사용자 사실(Entity/Episodic)을 모두 포함

Procedural memory는 agent의 기술과 workflows에 대한 지식입니다. 작업을 올바르게 수행하는 방법을 암묵적으로 시연함으로써 agent의 행동을 안내합니다. Memory가 여행을 예약하기 위한 올바른 tool calls 시퀀스와 같은 "how" 질문에 답하는 데 도움이 된다면, 그것은 procedural입니다.

- Procedural memory
    - agent의 기술과 workflows에 대한 지식. 작업을 올바르게 수행하는 방법을 암묵적으로 시연함으로써 agent의 행동을 안내함
        - ex. 여행을 예약하기 위한 올바른 tool calls 시퀀스와 같은 "how" 질문

## Organization patterns

Memory가 생성되면, 다음 질문은 그것을 어떻게 구성할 것인가입니다. Memory managers는 일반적으로 memories를 구성하기 위해 다음 패턴 중 하나 이상을 사용합니다: Collections, Structured User Profile, 또는 "Rolling Summary". 패턴은 개별 memories가 서로 그리고 사용자와 어떻게 관련되는지를 정의합니다.

Collections 패턴은 단일 사용자에 대한 여러 개의 자체 포함된 자연어 memories로 content를 구성합니다. 각 memory는 고유한 이벤트, 요약, 또는 관찰이지만, 단일 고수준 주제에 대해 컬렉션에 여러 memories가 있을 수 있습니다. Collections는 특정 목표나 주제와 관련된 더 크고 덜 구조화된 정보 풀을 저장하고 검색할 수 있게 합니다.

- Collections 패턴
    - 단일 사용자에 대한 여러 개의 자체 포함된 자연어 memories로 content를 구성
    - 각 memory는 고유한 이벤트, 요약, 또는 관찰이지만, 단일 고수준 주제에 대해 컬렉션에 여러 memories가 있을 수 있음
    - Collections는 특정 목표나 주제와 관련된 더 크고 덜 구조화된 정보 풀을 저장하고 검색할 수 있게 함

Structured user profile 패턴은 memories를 사용자에 대한 핵심 사실 세트로 구성합니다. 새로운 안정적인 정보로 지속적으로 업데이트되는 연락처 카드와 같습니다. 이름, 선호도, 계정 세부 정보와 같은 필수적이고 사실적인 정보를 빠르게 조회하도록 설계되었습니다.

- Structured user profile 패턴
    - memories를 사용자에 대한 핵심 사실 세트로 구성
    - 새로운 안정적인 정보로 지속적으로 업데이트되는 연락처 카드와 같음
    - 이름, 선호도, 계정 세부 정보와 같은 필수적이고 사실적인 정보를 빠르게 조회하도록 설계됨

Structured user profile과 달리, "rolling" summary 패턴은 모든 정보를 전체 사용자-agent 관계의 자연어 요약을 나타내는 단일하고 진화하는 memory로 통합합니다. 새로운 개별 memories를 만드는 대신, manager는 이 하나의 마스터 문서를 지속적으로 업데이트합니다. 이 패턴은 긴 Sessions를 압축하는 데 자주 사용되며, 전체 token 수를 관리하면서 중요한 정보를 보존합니다.

- "rolling" summary 패턴
    - 모든 정보를 전체 사용자-agent 관계의 자연어 요약을 나타내는 단일하고 진화하는 memory로 통합합니다
    - 새로운 개별 memories를 만드는 대신, manager는 이 하나의 마스터 문서를 지속적으로 업데이트합니다
    - 이 패턴은 긴 Sessions를 압축하는 데 자주 사용되며, 전체 token 수를 관리하면서 중요한 정보를 보존함

## Storage architectures

또한, storage architecture는 agent가 memories를 얼마나 빠르고 지능적으로 검색할 수 있는지를 결정하는 중요한 결정입니다. Architecture 선택은 agent가 개념적으로 유사한 아이디어를 찾거나, 구조화된 관계를 이해하거나, 또는 둘 다에서 탁월한지 여부를 정의합니다.

Memories는 일반적으로 vector databases 및/또는 knowledge graphs에 저장됩니다. Vector databases는 query와 개념적으로 유사한 memories를 찾는 데 도움이 됩니다. Knowledge graphs는 memories를 엔티티와 그들의 관계 네트워크로 저장합니다.

- Vector databases
    - 정확한 키워드가 아닌 semantic similarity를 기반으로 retrieval을 가능하게 합니다
    - Memories는 embedding vectors로 변환되며, 데이터베이스는 사용자의 query에 가장 가까운 개념적 일치를 찾습니다
    - 이것은 context와 의미가 핵심인 구조화되지 않은 자연어 memories를 검색하는 데 탁월합니다(즉, "atomic facts").

- Knowledge graphs
    - memories를 엔티티(노드)와 그들의 관계(엣지)의 네트워크로 저장하는 데 사용됩니다
    - Retrieval은 이 그래프를 순회하여 직접 및 간접 연결을 찾는 것을 포함하며, agent가 서로 다른 사실이 어떻게 연결되는지 추론할 수 있게 합니다
    - 구조화된 관계형 쿼리와 데이터 내의 복잡한 연결을 이해하는 데 이상적입니다

Vector databases는 가장 일반적인 접근 방식으로, 정확한 키워드가 아닌 semantic similarity를 기반으로 retrieval을 가능하게 합니다. Memories는 embedding vectors로 변환되며, 데이터베이스는 사용자의 query에 가장 가까운 개념적 일치를 찾습니다. 이것은 context와 의미가 핵심인 구조화되지 않은 자연어 memories를 검색하는 데 탁월합니다(즉, "atomic facts").

Knowledge graphs는 memories를 엔티티(노드)와 그들의 관계(엣지)의 네트워크로 저장하는 데 사용됩니다. Retrieval은 이 그래프를 순회하여 직접 및 간접 연결을 찾는 것을 포함하며, agent가 서로 다른 사실이 어떻게 연결되는지 추론할 수 있게 합니다. 구조화된 관계형 쿼리와 데이터 내의 복잡한 연결을 이해하는 데 이상적입니다(즉, "knowledge triples").

두 방법을 hybrid 접근 방식으로 결합할 수 있습니다. knowledge graph의 구조화된 엔티티를 vector embeddings로 풍부하게 만듭니다. 이것은 시스템이 관계형 및 의미 검색을 동시에 수행할 수 있게 합니다. 이것은 그래프의 구조화된 추론과 vector database의 미묘하고 개념적인 검색을 제공하여 양쪽의 장점을 제공합니다.

## Creation mechanisms

또한 memories를 생성된 방식, 정보가 파생된 방식을 포함하여 분류할 수 있습니다. Explicit memories는 사용자가 agent에게 무언가를 기억하라는 직접 명령을 줄 때 생성됩니다(예: "Remember my anniversary is October 26th"). 반면, implicit memories는 agent가 직접 명령 없이 대화에서 정보를 추론하고 추출할 때 생성됩니다(예: "My anniversary is next week. Can you help me find a gift for my partner?").

- memories를 생성된 방식, 정보가 파생된 방식을 포함하여 분류
    - Explicit memories: 사용자가 agent에게 무언가를 기억하라는 직접 명령을 줄 때 생성됩니다(예: "Remember my anniversary is October 26th")
    - implicit memories: agent가 직접 명령 없이 대화에서 정보를 추론하고 추출할 때 생성됩니다(예: "My anniversary is next week. Can you help me find a gift for my partner?")

Memories는 또한 memory extraction 로직이 agent framework 내부에 있는지 외부에 있는지에 따라 구별될 수 있습니다. Internal memory는 agent framework에 직접 구축된 memory management를 의미합니다. 시작하기에는 편리하지만 고급 기능이 부족한 경우가 많습니다. Internal memory는 외부 저장소를 사용할 수 있지만, memories를 생성하는 메커니즘은 agent 내부에 있습니다.

- memory extraction 로직이 agent framework 내부에 있는지 외부에 있는지에 따라 구별
    - Internal memory
        - agent framework에 직접 구축된 memory management를 의미함
        - 시작하기에는 편리하지만 고급 기능이 부족한 경우가 많습니다
        - 외부 저장소를 사용할 수 있지만, memories를 생성하는 메커니즘은 agent 내부에 있습니다.

    - External Memory
        - memory management에 전념하는 별도의 전문화된 서비스(예: Agent Engine Memory Bank, Mem0, Zep)를 사용하는 것을 포함합니다. 
            - Agent framework는 이 외부 서비스에 API 호출을 하여 memories를 저장, 검색, 처리합니다. 
        - 이 접근 방식은 semantic search, entity extraction, 자동 요약과 같은 더 정교한 기능을 제공하여 memory management의 복잡한 작업을 목적에 맞게 구축된 도구로 오프로드합니다.

External Memory는 memory management에 전념하는 별도의 전문화된 서비스(예: Agent Engine Memory Bank, Mem0, Zep)를 사용하는 것을 포함합니다. Agent framework는 이 외부 서비스에 API 호출을 하여 memories를 저장, 검색, 처리합니다. 이 접근 방식은 semantic search, entity extraction, 자동 요약과 같은 더 정교한 기능을 제공하여 memory management의 복잡한 작업을 목적에 맞게 구축된 도구로 오프로드합니다.

## Memory scope

- memory가 설명하는 대상이 누구인지 또는 무엇인지에 따라 scope를 구별할 수 있습니다. 
    - 이것은 memories를 집계하고 검색하는 데 사용하는 엔티티(즉, 사용자, 세션, 또는 애플리케이션)에 영향을 미칩니다.

User-Level scope는 가장 일반적인 구현으로, 각 개인에 대한 연속적이고 개인화된 경험을 만들도록 설계되었습니다. 
예를 들어, "the User prefers the middle seat."입니다.
Memories는 특정 user ID에 연결되며 모든 세션에 걸쳐 지속되어, agent가 그들의 선호도와 역사에 대한 장기적인 이해를 구축할 수 있게 합니다.

- User-Level scope
    - 가장 일반적인 구현으로, 각 개인에 대한 연속적이고 개인화된 경험을 만들도록 설계되었습니다.
    - 예를 들어, "the User prefers the middle seat."입니다.
    - Memories는 특정 user ID에 연결되며 모든 세션에 걸쳐 지속되어, agent가 그들의 선호도와 역사에 대한 장기적인 이해를 구축할 수 있게 합니다.


Session-Level scope는 긴 대화의 압축을 위해 설계되었습니다. 
예를 들어, "the User is shopping for tickets between New York and Paris between November 7, 2025 and November 14, 2025. They prefer direct flights and the middle seat"입니다. 
이것은 단일 세션에서 추출된 인사이트의 지속적인 기록을 만들어, agent가 장황하고 token이 많은 기록을 간결한 핵심 사실 세트로 대체할 수 있게 합니다. 
중요한 것은, 이 memory는 원시 session log와 구별된다는 것입니다. 이것은 대화 자체가 아닌 대화에서 처리된 인사이트만 포함하며, 그 context는 해당 특정 세션에 격리됩니다.

- Session-Level scope
    - 긴 대화의 압축을 위해 설계되었습니다.
    - 예를 들어, "the User is shopping for tickets between New York and Paris between November 7, 2025 and November 14, 2025. They prefer direct flights and the middle seat"입니다.
    - 이것은 단일 세션에서 추출된 인사이트의 지속적인 기록을 만들어, agent가 장황하고 token이 많은 기록을 간결한 핵심 사실 세트로 대체할 수 있게 합니다.
    - 중요한 것은, 이 memory는 원시 session log와 구별된다는 것입니다. 이것은 대화 자체가 아닌 대화에서 처리된 인사이트만 포함하며, 그 context는 해당 특정 세션에 격리됩니다.

Application-level scope(또는 global context)는 애플리케이션의 모든 사용자가 액세스할 수 있는 memories입니다. 예를 들어, "The codename XYZ refers to the project…."입니다. 이 scope는 공유 context를 제공하거나, 시스템 전체 정보를 브로드캐스트하거나, 공통 지식의 baseline을 설정하는 데 사용됩니다. Application-level memories의 일반적인 사용 사례는 procedural memories입니다. 이것은 agent에 대한 "how-to" 지침을 제공합니다. Memories는 일반적으로 모든 사용자에 대한 agent의 추론을 돕기 위한 것입니다. 사용자 간 데이터 유출을 방지하기 위해 이러한 memories에서 모든 민감한 content를 정화하는 것이 중요합니다.

- Application-level scope(또는 global context)
    - 애플리케이션의 모든 사용자가 액세스할 수 있는 memories입니다.
    - 예를 들어, "The codename XYZ refers to the project…."입니다.
    - 이 scope는 공유 context를 제공하거나, 시스템 전체 정보를 브로드캐스트하거나, 공통 지식의 baseline을 설정하는 데 사용됩니다.
    - Application-level memories의 일반적인 사용 사례는 procedural memories입니다. 이것은 agent에 대한 "how-to" 지침을 제공합니다. Memories는 일반적으로 모든 사용자에 대한 agent의 추론을 돕기 위한 것입니다. 사용자 간 데이터 유출을 방지하기 위해 이러한 memories에서 모든 민감한 content를 정화하는 것이 중요합니다.

## Multimodal memory

"Multimodal memory"는 agent가 이미지, 비디오, 오디오와 같은 비텍스트 정보를 처리하는 방법을 설명하는 중요한 개념입니다. 핵심은 memory가 파생된 데이터(그 소스)와 memory가 저장되는 데이터(그 content)를 구별하는 것입니다.

Multimodal source에서의 memory는 가장 일반적인 구현입니다. Agent는 다양한 데이터 유형—텍스트, 이미지, 오디오—을 처리할 수 있지만, 생성하는 memory는 해당 소스에서 파생된 텍스트 인사이트입니다. 예를 들어, agent는 사용자의 음성 메모를 처리하여 memories를 만들 수 있습니다. 오디오 파일 자체를 저장하지 않습니다. 대신, 오디오를 전사하고 "User expressed frustration about the recent shipping delay."와 같은 텍스트 memory를 생성합니다.

Multimodal Content를 가진 Memory는 memory 자체가 비텍스트 미디어를 포함하는 더 고급 접근 방식입니다. Agent는 단순히 content를 설명하지 않습니다. content를 직접 저장합니다. 예를 들어, 사용자가 이미지를 업로드하고 "Remember this design for our logo."라고 말할 수 있습니다. Agent는 사용자의 요청에 연결된 이미지 파일을 직접 포함하는 memory를 생성합니다.

대부분의 현대적인 memory managers는 텍스트 content를 생성하면서 multimodal sources를 처리하는 데 초점을 맞춥니다. 이것은 특정 memory에 대한 이미지나 오디오와 같은 구조화되지 않은 바이너리 데이터를 생성하고 검색하는 것이 전문화된 모델, 알고리즘, 인프라를 필요로 하기 때문입니다. 모든 입력을 공통의 검색 가능한 형식인 텍스트로 변환하는 것이 훨씬 더 간단합니다.

예를 들어, Agent Engine Memory Bank를 사용하여 multimodal input에서 memories를 생성할 수 있습니다. 출력 memories는 content에서 추출된 텍스트 인사이트가 됩니다:

Snippet 5: Example memory generation API call for Agent Engine Memory Bank

```py
from google.genai import types 
client = vertexai.Client(project=..., location=...) 
response = client.agent_engines.memories.generate( 
name=agent_engine_name, 
direct_contents_source={ 
 "events": [ 
 { 
 "content": types.Content( 
 role="user", 
 parts=[ 
 types.Part.from_text( 
 "This is context about the multimodal input." ), 
  types.Part.from_bytes( 
data=CONTENT_AS_BYTES, 
mime_type=MIME_TYPE 
 ), 
 types.Part.from_uri( 
file_uri="file/path/to/content", 
mime_type=MIME_TYPE 
 ) 
])}]}, 
scope={"user_id": user_id} 
)
```

다음 섹션은 memory generation의 메커니즘을 검토하며, 소스 데이터에서 새로운 정보를 추출하는 것과 기존 memory corpus와 해당 정보를 통합하는 두 가지 핵심 단계를 자세히 설명합니다.
