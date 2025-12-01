# Memory revisions

## 요약

이 문서는 Vertex AI Agent Engine Memory Bank에서 memory revision resources가 생성되고 관리되는 방법을 설명합니다.
Memory revisions는 memory resource의 완전한 버전 히스토리를 제공하며, memory가 생성되거나 수정될 때마다 새로운 immutable revision이 자동으로 저장됩니다.
Memory는 직접(CreateMemory, UpdateMemory, DeleteMemory 사용) 또는 동적으로(GenerateMemories 사용) 생성, 업데이트, 삭제될 수 있으며, 각 mutation operation마다 revision이 생성됩니다.
Memory revision operations로는 ListMemoryRevisions(모든 revisions 나열), GetMemoryRevision(개별 revision 가져오기), RollbackMemory(memory를 이전 revision으로 롤백)이 있습니다.
Memory revisions는 기본적으로 활성화되어 있으며, instance 레벨 또는 request 레벨에서 비활성화할 수 있습니다.
Revision expiration은 기본 TTL이 365일이며, instance 레벨 또는 request 레벨에서 구성할 수 있습니다.
Memory가 삭제된 후 48시간 동안은 child memory revisions에 액세스하여 memory를 복구할 수 있습니다.

---

이 페이지는 Vertex AI Agent Engine Memory Bank에 대한 memory revision resources가 생성되고 관리되는 방법을 설명합니다.

## Lifecycle of a memory and its revisions

Memories는 직접(CreateMemory, UpdateMemory, DeleteMemory 사용) 또는 동적으로(GenerateMemories 사용) 생성, 업데이트, 삭제될 수 있습니다.
Memory revision resources는 모든 mutation operations에 걸쳐 memory resource의 완전한 버전 히스토리를 제공합니다.
Memory가 생성되거나 수정될 때마다 새로운 immutable revision이 자동으로 저장됩니다.
이를 통해 memory가 어떻게 진화했는지, 그리고(memory generation의 경우) 각 단계에서 어떤 특정 정보가 추출되고 통합되었는지에 대한 투명성을 제공합니다.

그림: Data sources and memory revisions

모든 memory resource에는 하나 이상의 관련 child memory revision resources가 있습니다:

- Memory resources는 항상 정보의 현재 통합 상태를 반영합니다.
    단일 memory는 여러 requests 및 data sources에서 파생된 데이터를 반영할 수 있습니다.
- MemoryRevisions resources는 parent memory의 과거 상태를 나타냅니다.
    각 revision은 mutation event에서 memory의 스냅샷입니다.
    Memory가 GenerateMemories를 사용하여 변경된 경우, revision에는 memory의 기존 content와 통합되기 전에 data source에서 추출된 정보(extracted_memories)도 포함됩니다.

Memory revisions는 기본적으로 활성화되어 있습니다.
Memory revisions를 비활성화하려면 Disabling memory revisions를 참조하세요.

### Memory creation

Memories는 CreateMemory를 사용하여 직접 생성하거나 GenerateMemories를 사용하여 동적으로 생성할 수 있습니다.
Memory generation을 사용하면, 동일한 scope에 대해 유사한 정보를 다루는 기존 memories가 없는 경우 memory가 생성됩니다:

Memory가 생성되면, 단일 Memory resource와 child MemoryRevision이 생성됩니다:

### Memory update

Memories는 UpdateMemory를 사용하여 직접 업데이트하거나 GenerateMemories를 사용하여 동적으로 업데이트할 수 있습니다.
Memory generation을 사용하면, consolidation 프로세스가 새로운 정보가 동일한 scope에 대한 모든 기존 memories와 중복되거나, 보완적이거나, 모순된다고 결정할 때 memories가 동적으로 업데이트됩니다.

Memory가 업데이트되면, 기존 Memory resource가 업데이트되고 새로운 child MemoryRevision이 생성됩니다.

### Memory deletion

Memories는 DeleteMemory를 사용하여 직접 삭제하거나 GenerateMemories를 사용하여 동적으로 삭제할 수 있습니다.
Memory generation을 사용하면, consolidation 프로세스가 새로운 정보가 동일한 scope에 대한 기존 정보를 무효화한다고 결정할 때 memories가 동적으로 삭제됩니다.

Memory가 삭제되면, 기존 Memory resource가 삭제되고 새로운 child MemoryRevision이 생성됩니다.
최신 memory revision의 fact는 deletion mutation을 반영하므로 비어 있습니다.

Child memory revisions는 parent memory의 삭제 후 최대 48시간 동안만 액세스할 수 있습니다.
이 recovery window 동안 memory revisions를 계속 검사할 수 있으며, memory를 이전 revision으로 롤백하여 memory를 복구할 수 있습니다.

## Memory revision operations

이 섹션은 memory revisions를 검사하고 memory를 이전 revision으로 롤백하는 방법을 설명합니다.

### List revisions

ListMemoryRevisions를 사용하여 memory에 속한 모든 memory revisions를 반환합니다.

Memories를 생성할 때, 관련 revisions에 적용되는 revision labels를 제공할 수 있습니다.
Labels는 임의의 key-value 쌍입니다.
예를 들어, memory를 생성하는 데 사용된 data source의 ID로 revisions에 label을 지정한 다음 이 label로 revisions를 필터링할 수 있습니다:

### Get a revision

GetMemoryRevision를 사용하여 개별 memory revision을 가져옵니다.

### Roll back a memory

RollbackMemory를 사용하여 memory를 이전 revision으로 롤백합니다.

GenerateMemories로 인한 memory 변경을 취소하려면, memory를 변경 전 revision으로 롤백하세요.
Memory generation response에는 각 업데이트되거나 삭제된 memory에 대한 이전 revision(previous_revision)에 대한 참조가 포함됩니다:

## Disabling memory revisions

Memory revisions는 기본적으로 활성화되어 있습니다.
Memory Bank instance에 대한 모든 requests에 대해 또는 각 개별 request에 대해 memory revisions를 비활성화할 수 있습니다.
Memory revisions가 비활성화되면, memory가 변경될 때 memory revision이 생성되지 않습니다.

Instance를 설정할 때 Memory Bank instance에 대한 모든 requests에 대해 memory revisions를 비활성화할 수 있습니다:

Request를 보낼 때 request 레벨에서 memory revisions를 비활성화할 수 있습니다:

## Revision expiration

Memory revisions는 영원히 지속되지 않습니다.
Revisions의 expiration을 설정하거나 기본 expiration을 사용해야 합니다.
기본 time to live (TTL)은 365일입니다.
Memory Bank instance에 대한 모든 requests에 대해 또는 각 개별 request에 대해 expiration을 구성할 수 있습니다.
Memory revision이 만료되면 검사 또는 rollback에 사용할 수 없습니다.

Instance를 설정할 때 Memory Bank instance에 대한 모든 requests에 대해 TTL을 구성할 수 있습니다:

Request 레벨에서 각 memory revision에 대한 TTL을 구성하려면 request에 revision_expire_time 또는 revision_ttl을 포함하세요:
