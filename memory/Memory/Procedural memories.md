# Procedural memories

## 요약

이 문서는 declarative memories와 대비되는 procedural memories에 대해 설명합니다.
대부분의 memory management 플랫폼은 "what"(사실, 역사, 사용자 데이터)을 추출, 저장, 검색하는 declarative 접근 방식에 최적화되어 있습니다.
반면 procedural memories는 agent의 workflows와 reasoning을 개선하는 메커니즘으로, "how"를 저장하는 것은 정보 검색 문제가 아닌 추론 증강 문제입니다.
Procedural memories 관리는 Extraction, Consolidation, Retrieval의 유사한 고수준 구조를 가지지만 완전히 별개의 전문화된 알고리즘 lifecycle이 필요합니다.
Fine-tuning(RLHF)과 비교하여, procedural memory는 모델 가중치를 변경하는 대신 prompt에 올바른 "playbook"을 동적으로 주입하여 in-context learning을 통해 빠른 온라인 적응을 제공합니다.

---

이 백서는 주로 declarative memories에 초점을 맞추었으며, 이는 현재 상업적 memory 환경을 반영하는 집중입니다.
대부분의 memory management 플랫폼도 이 declarative 접근 방식으로 설계되어 "what"—사실, 역사, 사용자 데이터—을 추출, 저장, 검색하는 데 탁월합니다.

그러나 이러한 시스템은 procedural memories를 관리하도록 설계되지 않았습니다.
이것은 agent의 workflows와 reasoning을 개선하는 메커니즘입니다.
"how"를 저장하는 것은 정보 검색 문제가 아닙니다.
이것은 추론 증강 문제입니다.
이 "knowing how"를 관리하는 것은 유사한 고수준 구조를 가지고 있지만 완전히 별개이고 전문화된 알고리즘 lifecycle이 필요합니다:

1. Extraction: Procedural extraction은 사실이나 의미 있는 정보를 단순히 캡처하는 대신, 성공적인 상호작용에서 재사용 가능한 전략이나 "playbook"을 정제하도록 설계된 전문화된 prompts가 필요합니다.
2. Consolidation: Declarative consolidation이 관련 사실("what")을 병합하는 반면, procedural consolidation은 workflow 자체("how")를 큐레이션합니다.
이것은 새로운 성공적인 방법을 기존 "best practices"와 통합하고, 알려진 계획의 결함 있는 단계를 패치하며, 오래되었거나 비효과적인 절차를 가지치기에 초점을 맞춘 능동적인 로직 관리 프로세스입니다.
3. Retrieval: 목표는 질문에 답하기 위해 데이터를 검색하는 것이 아니라, agent가 복잡한 작업을 실행하는 방법을 안내하는 계획을 검색하는 것입니다.
따라서 procedural memories는 declarative memories와 다른 데이터 schema를 가질 수 있습니다.

Agent가 자신의 로직을 'self-evolve'할 수 있는 이 능력은 자연스럽게 일반적인 적응 방법인 fine-tuning—종종 Reinforcement Learning from Human Feedback (RLHF)를 통해—과의 비교를 초대합니다.
두 프로세스 모두 agent 행동을 개선하는 것을 목표로 하지만, 그들의 메커니즘과 응용은 근본적으로 다릅니다.
Fine-tuning은 모델 가중치를 변경하는 상대적으로 느린 오프라인 훈련 프로세스입니다.
Procedural memory는 prompt에 올바른 "playbook"을 동적으로 주입하여, fine-tuning 없이 in-context learning을 통해 agent를 안내함으로써 빠른 온라인 적응을 제공합니다.
