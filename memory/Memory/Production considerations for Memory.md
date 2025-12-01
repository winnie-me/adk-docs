# Production considerations for Memory

## 요약

이 문서는 Memory를 사용하는 agent를 프로토타입에서 프로덕션으로 전환할 때 필요한 엔터프라이즈급 아키텍처 고려사항을 설명합니다.
핵심은 scalability, resilience, security입니다.
사용자 경험을 보호하기 위해 memory processing을 메인 애플리케이션 로직과 분리하는 service-based, non-blocking 접근 방식이 필요합니다.
이는 event-driven 패턴으로, Agent가 데이터를 push하고, Memory manager가 백그라운드에서 처리하며, Memories가 영구 저장되고, Agent가 필요할 때 검색하는 흐름을 따릅니다.
또한 고빈도 이벤트 처리, deadlock/race condition 방지, transient error 처리, multi-region replication 등의 요구사항을 다룹니다.
Privacy와 security 측면에서는 data isolation, ACL, PII redaction, memory poisoning 방지, Model Armor 같은 safeguards, 그리고 procedural memories 공유 시의 exfiltration risk와 anonymization 필요성을 설명합니다.

---

성능 외에도, memory를 사용하는 agent를 프로토타입에서 프로덕션으로 전환하는 것은 엔터프라이즈급 아키텍처 고려사항에 집중할 것을 요구합니다.
이 전환은 scalability, resilience, security에 대한 중요한 요구사항을 도입합니다.
프로덕션급 시스템은 지능뿐만 아니라 엔터프라이즈 수준의 견고함을 위해 설계되어야 합니다.

사용자 경험이 memory generation의 계산 비용이 많이 드는 프로세스에 의해 차단되지 않도록 하기 위해, 견고한 아키텍처는 memory processing을 메인 애플리케이션 로직과 분리해야 합니다.
이것은 event-driven 패턴이지만, 일반적으로 자체 관리 메시지 큐가 아닌 전용 memory service에 대한 직접적인 non-blocking API 호출을 통해 구현됩니다.
흐름은 다음과 같습니다:

1. Agent pushes data: 관련 이벤트(예: 세션 종료) 후, agent 애플리케이션은 memory manager에 non-blocking API 호출을 하여 처리할 원시 소스 데이터(예: 대화 기록)를 "push"합니다.
2. Memory manager processes in the background: Memory manager service는 즉시 요청을 확인하고 generation 작업을 자체 내부 관리 큐에 배치합니다.
그런 다음 비동기적인 무거운 작업을 전적으로 담당합니다: memories를 추출, 통합, 포맷하기 위해 필요한 LLM 호출을 수행합니다.
Manager는 특정 기간의 비활성 기간이 경과할 때까지 이벤트 처리를 지연할 수 있습니다.
3. Memories are persisted: 서비스는 최종 memories—새로운 항목이거나 기존 항목에 대한 업데이트일 수 있음—를 전용 영구 데이터베이스에 기록합니다.
관리형 memory managers의 경우, 저장소가 내장되어 있습니다.
4. Agent retrieves memories: 메인 agent 애플리케이션은 새로운 사용자 상호작용을 위한 context를 검색해야 할 때 이 memory store를 직접 쿼리할 수 있습니다.

이 service-based, non-blocking 접근 방식은 memory pipeline의 실패나 지연 시간이 사용자 대면 애플리케이션에 직접 영향을 미치지 않도록 보장하여 시스템을 훨씬 더 견고하게 만듭니다.
또한 대화 신선도에 이상적인 online (real-time) generation과 역사적 데이터에서 시스템을 채우는 데 유용한 offline (batch) processing 사이의 선택을 알려줍니다.

애플리케이션이 성장함에 따라, memory 시스템은 실패 없이 고빈도 이벤트를 처리해야 합니다.
동시 요청이 주어지면, 여러 이벤트가 동일한 memory를 수정하려고 할 때 시스템이 deadlock이나 race condition을 방지해야 합니다.
Transactional database operations나 optimistic locking을 사용하여 race condition을 완화할 수 있습니다.
그러나 이것은 여러 요청이 동일한 memories를 수정하려고 할 때 큐잉이나 throttling을 도입할 수 있습니다.
견고한 message queue는 대량의 이벤트를 버퍼링하고 memory generation service가 압도되는 것을 방지하는 데 필수적입니다.

Memory service는 또한 transient error(failure handling)에 대해 견고해야 합니다.
LLM 호출이 실패하면, 시스템은 exponential backoff를 사용한 retry 메커니즘을 사용하고 지속적인 실패를 분석을 위해 dead-letter queue로 라우팅해야 합니다.

글로벌 애플리케이션의 경우, memory manager는 낮은 지연 시간과 높은 가용성을 보장하기 위해 내장된 multi-region replication을 가진 데이터베이스를 사용해야 합니다.
Client-side replication은 consolidation이 충돌을 방지하기 위해 데이터의 단일하고 transactionally consistent한 뷰를 필요로 하기 때문에 실현 가능하지 않습니다.
따라서 memory 시스템은 내부적으로 replication을 처리해야 하며, 기본 지식 기반이 전역적으로 일관되도록 보장하면서 개발자에게 단일 논리적 datastore를 제공해야 합니다.

Agent Engine Memory Bank와 같은 관리형 memory 시스템은 이러한 프로덕션 고려사항을 해결하는 데 도움이 되어야 하므로, 핵심 agent 로직에 집중할 수 있습니다.

## Privacy and security risks

Memories는 사용자 데이터에서 파생되고 포함되므로, 엄격한 privacy와 security 제어가 필요합니다.
유용한 비유는 시스템의 memory를 회사를 보호하면서 가치 있는 지식을 보존하는 전문 기록 보관인이 관리하는 안전한 기업 아카이브로 생각하는 것입니다.

이 아카이브의 기본 규칙은 data isolation입니다.
기록 보관인이 서로 다른 부서의 기밀 파일을 혼합하지 않는 것처럼, memory는 사용자 또는 tenant 수준에서 엄격하게 격리되어야 합니다.
한 사용자에게 서비스를 제공하는 agent는 절대 다른 사용자의 memories에 액세스할 수 없어야 하며, 제한적인 Access Control Lists (ACLs)를 사용하여 강제됩니다.
또한 사용자는 자신의 데이터에 대한 프로그래밍 제어를 가져야 하며, memory generation을 옵트아웃하거나 아카이브에서 모든 파일 삭제를 요청할 수 있는 명확한 옵션이 있어야 합니다.

문서를 제출하기 전에, 기록 보관인은 중요한 보안 단계를 수행합니다.
첫째, 그들은 각 페이지를 꼼꼼히 검토하여 민감한 개인 정보(PII)를 편집하여 책임을 만들지 않고 지식이 저장되도록 합니다.
둘째, 기록 보관인은 위조품이나 의도적으로 오해의 소지가 있는 문서를 발견하고 폐기하도록 훈련받습니다—memory poisoning에 대한 보호 장치입니다.
같은 방식으로, 시스템은 장기 memory에 커밋하기 전에 정보를 검증하고 정화하여 악의적인 사용자가 prompt injection을 통해 agent의 지속적인 지식을 손상시키는 것을 방지해야 합니다.
시스템은 장기 memory에 커밋하기 전에 정보를 검증하고 정화하기 위해 Model Armor와 같은 보호 장치를 포함해야 합니다.

또한, procedural memories(agent에게 무언가를 수행하는 방법을 가르치는)와 같이 여러 사용자가 동일한 memories 세트를 공유하는 경우 exfiltration risk가 있습니다.
예를 들어, 한 사용자의 procedural memory가 다른 사용자를 위한 예제로 사용되는 경우—회사 전체에 메모를 공유하는 것처럼—기록 보관인은 먼저 사용자 경계를 넘어 민감한 정보가 유출되는 것을 방지하기 위해 엄격한 anonymization을 수행해야 합니다.
