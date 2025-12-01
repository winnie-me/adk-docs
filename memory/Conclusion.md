# Conclusion

## 요약

이 백서는 Context Engineering의 두 가지 핵심 구성 요소인 Sessions와 Memory에 초점을 맞춰 탐구했습니다.
단순한 대화 턴에서 지속적이고 실행 가능한 지능으로의 여정은 이 실천에 의해 지배되며, 대화 기록, memories, 외부 지식을 포함한 모든 필요한 정보를 LLM의 context window에 동적으로 조립하는 것을 포함합니다.
이 전체 프로세스는 즉각적인 Session과 장기 Memory라는 두 가지 구별되지만 상호 연결된 시스템 간의 상호작용에 의존합니다.
Session은 "현재"를 관리하며 단일 대화를 위한 낮은 지연 시간의 시간순 컨테이너 역할을 합니다.
주요 도전 과제는 성능과 보안이며, 낮은 지연 시간 액세스와 엄격한 격리가 필요합니다.
Memory는 장기 개인화의 엔진이며 여러 세션에 걸친 지속성을 위한 핵심 메커니즘입니다.
RAG를 넘어서 agent를 사용자에 대한 전문가로 만듭니다.
Memory는 extraction, consolidation, retrieval을 담당하는 능동적인 LLM 기반 ETL 파이프라인으로, 대화 기록에서 가장 중요한 정보를 정제합니다.

---

이 백서는 Context Engineering의 학문을 탐구했으며, 두 가지 핵심 구성 요소인 Sessions와 Memory에 초점을 맞췄습니다.
단순한 대화 턴에서 지속적이고 실행 가능한 지능으로의 여정은 이 실천에 의해 지배됩니다.
이는 대화 기록, memories, 외부 지식을 포함한 모든 필요한 정보를 LLM의 context window에 동적으로 조립하는 것을 포함합니다.
이 전체 프로세스는 두 가지 구별되지만 상호 연결된 시스템인 즉각적인 Session과 장기 Memory 간의 상호작용에 의존합니다.

Session은 "현재"를 관리하며, 단일 대화를 위한 낮은 지연 시간의 시간순 컨테이너 역할을 합니다.
주요 도전 과제는 성능과 보안이며, 낮은 지연 시간 액세스와 엄격한 격리가 필요합니다.
Context window overflow와 지연 시간을 방지하기 위해, Session의 기록 또는 단일 요청 페이로드 내에서 content를 압축하기 위해 token-based truncation이나 recursive summarization과 같은 추출 기법을 사용해야 합니다.
또한, 보안이 가장 중요하며, session 데이터가 지속되기 전에 PII redaction을 요구합니다.

Memory는 장기 개인화의 엔진이며 여러 세션에 걸친 지속성을 위한 핵심 메커니즘입니다.
이것은 RAG(agent를 사실에 대한 전문가로 만드는)를 넘어서 agent를 사용자에 대한 전문가로 만듭니다.
Memory는 extraction, consolidation, retrieval을 담당하는 능동적인 LLM 기반 ETL 파이프라인으로, 대화 기록에서 가장 중요한 정보를 정제합니다.
Extraction을 통해, 시스템은 가장 중요한 정보를 핵심 memory 포인트로 정제합니다.
이를 따르는 consolidation은 이 새로운 정보를 기존 corpus와 큐레이션하고 통합하며, 충돌을 해결하고 중복 데이터를 삭제하여 일관된 지식 기반을 보장합니다.
빠른 사용자 경험을 유지하기 위해, memory generation은 agent가 응답한 후 비동기 백그라운드 프로세스로 실행되어야 합니다.
Provenance를 추적하고 memory poisoning과 같은 위험에 대한 보호 장치를 사용함으로써, 개발자는 사용자와 함께 진정으로 학습하고 성장하는 신뢰할 수 있고 적응적인 assistants를 구축할 수 있습니다.
