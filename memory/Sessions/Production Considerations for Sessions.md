# Production Considerations for Sessions

## 요약

이 문서는 agent를 프로덕션 환경으로 이동할 때 session management 시스템이 고려해야 할 사항을 설명합니다. 핵심 고려사항은 security and privacy, data integrity, performance 세 가지 영역으로 나뉩니다. Security and Privacy 측면에서는 Strict Isolation이 가장 중요한 보안 원칙이며, ACL을 통해 사용자 간 session 데이터 접근을 방지해야 합니다. PII는 저장소에 기록되기 전에 redact해야 하며, Model Armor와 같은 도구를 사용하여 민감한 데이터가 영구 저장되지 않도록 해야 합니다. Data Integrity and Lifecycle Management에서는 TTL 정책을 구현하여 비활성 sessions를 자동 삭제하고, 명확한 data retention policy가 필요합니다. 또한 operations가 deterministic order로 session history에 추가되어야 합니다. Performance and Scalability 측면에서는 session 데이터가 모든 사용자 상호작용의 "hot path"에 있으므로 읽기/쓰기가 매우 빠르야 하며, 지연 시간을 완화하기 위해 전송되는 데이터 크기를 줄이는 것이 중요합니다.

---

Agent를 프로덕션 환경으로 이동할 때, session management 시스템은 간단한 로그에서 견고한 엔터프라이즈급 서비스로 진화해야 합니다. 핵심 고려사항은 세 가지 중요한 영역으로 나뉩니다: security and privacy, data integrity, performance. Agent Engine Sessions와 같은 관리형 session store는 이러한 프로덕션 요구사항을 해결하도록 특별히 설계되었습니다.

## Security and Privacy

Session 내에 포함된 민감한 정보를 보호하는 것은 협상할 수 없는 요구사항입니다. Strict Isolation이 가장 중요한 보안 원칙입니다. Session은 단일 사용자가 소유하며, 시스템은 한 사용자가 다른 사용자의 session 데이터에 절대 액세스할 수 없도록 엄격한 격리를 강제해야 합니다(즉, ACL을 통해). Session store에 대한 모든 요청은 session의 소유자에 대해 인증되고 승인되어야 합니다.

Personally Identifiable Information (PII)를 처리하는 모범 사례는 session 데이터가 저장소에 기록되기 전에 redact하는 것입니다. 이것은 잠재적인 데이터 유출의 위험과 "blast radius"를 크게 줄이는 근본적인 보안 조치입니다. Model Armor와 같은 도구를 사용하여 민감한 데이터가 영구 저장되지 않도록 보장함으로써, GDPR 및 CCPA와 같은 privacy 규정 준수를 단순화하고 사용자 신뢰를 구축합니다.

## Data Integrity and Lifecycle Management

프로덕션 시스템은 session 데이터가 시간이 지남에 따라 어떻게 저장되고 유지되는지에 대한 명확한 규칙이 필요합니다. Sessions는 영원히 살아있어서는 안 됩니다. Time-to-Live (TTL) 정책을 구현하여 비활성 sessions를 자동으로 삭제하여 저장 비용을 관리하고 데이터 관리 오버헤드를 줄일 수 있습니다. 이것은 sessions가 보관되거나 영구적으로 삭제되기 전에 얼마나 오래 보관되어야 하는지를 정의하는 명확한 data retention policy가 필요합니다.

또한, 시스템은 operations가 deterministic order로 session history에 추가되도록 보장해야 합니다. 이벤트의 올바른 시간순 시퀀스를 유지하는 것은 대화 로그의 무결성에 기본적입니다.

## Performance and Scalability

Session 데이터는 모든 사용자 상호작용의 "hot path"에 있어 성능이 주요 관심사입니다. Session 기록을 읽고 쓰는 것은 반응적인 사용자 경험을 보장하기 위해 매우 빠르게 수행되어야 합니다. Agent runtimes는 일반적으로 stateless이므로, 전체 session 기록이 매 턴 시작 시 중앙 데이터베이스에서 검색되어 네트워크 전송 지연 시간이 발생합니다.

지연 시간을 완화하기 위해 전송되는 데이터의 크기를 줄이는 것이 중요합니다. 핵심 최적화는 agent에 보내기 전에 session 기록을 필터링하거나 압축하는 것입니다. 예를 들어, 대화의 현재 상태에 더 이상 필요하지 않은 오래되고 관련 없는 function call outputs를 제거할 수 있습니다. 다음 섹션은 긴 context 대화를 효과적으로 관리하기 위해 기록을 압축하는 여러 전략을 자세히 설명합니다.
