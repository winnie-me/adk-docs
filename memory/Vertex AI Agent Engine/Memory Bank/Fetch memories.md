# Fetch memories

## 요약

이 문서는 Memory Bank에서 생성되고 업로드된 memories를 가져오는(fetch) 방법을 설명합니다.
Memory Bank에서 memories를 가져오는 방법에는 세 가지가 있습니다: Get memory(단일 memory의 전체 내용 가져오기), List memories(Memory Bank의 모든 memories 나열), Retrieve memories(scope-based retrieval을 사용하여 memories 검색).
RetrieveMemories를 사용하면 특정 scope에 대한 memories를 검색할 수 있으며, similarity search를 사용하여 가장 유사한 memories만 검색하거나, scope 내의 모든 memories를 검색할 수 있습니다.
Memory의 scope는 memory가 생성될 때 정의되며 변경할 수 없습니다.
Agent Development Kit agent가 Memory Bank를 사용하도록 구성된 경우, agent가 RetrieveMemories 호출을 조율하므로 직접 호출할 필요가 없습니다.

---

이 페이지는 Memory Bank에서 생성되고 업로드된 memories를 가져오는 방법을 설명합니다.
Memory Bank 구성, 생성 및 사용의 전체 워크플로는 Quickstart with REST API를 참조하세요.

> Note: Agent Development Kit agent가 Memory Bank를 사용하도록 구성한 경우, agent가 RetrieveMemories 호출을 조율하므로 memories를 검색하기 위해 직접 호출할 필요가 없습니다.

생성된 memories를 가져오는 다음 옵션이 있습니다:

- Get memory: Vertex AI SDK를 사용하여 단일 memory의 전체 내용을 가져옵니다.

- List memories: Vertex AI SDK 또는 Google Cloud console을 사용하여 memories를 나열합니다.

- Retrieve memories: Vertex AI SDK를 사용하여 scope-based memory retrieval을 사용하여 memories를 검색합니다.
    Similarity search를 사용하여 memories를 검색하거나 scope 내의 모든 memories를 검색합니다.

## Get memory

GetMemories를 사용하여 단일 memory의 전체 내용을 가져옵니다:

## List memories

ListMemories를 사용하여 Memory Bank의 모든 memories를 가져옵니다.

## Fetch memories using scope-based retrieval

RetrieveMemories를 사용하여 특정 scope에 대한 memories를 검색할 수 있습니다.
검색 요청과 정확히 동일한 scope(순서와 무관)를 가진 memories만 반환됩니다.
예를 들어, {"user_id": "123"}을 사용하여 특정 사용자에 대해 범위가 지정된 모든 memories를 검색할 수 있습니다.
memories가 반환되지 않으면, Memory Bank에 제공된 scope에 대한 memories가 없습니다.

Memory의 scope는 memory가 생성되거나 생성될 때 정의되며 변경할 수 없습니다.

RetrieveMemories를 사용하여 특정 scope에 대해 다음 작업을 수행할 수 있습니다:

- Retrieve memories using similarity search
- Retrieve all memories

### Retrieve memories using similarity search

특정 scope에 대해 많은 memories가 있는 경우, similarity search parameters를 제공하여 similarity search를 사용하여 가장 유사한 memories만 검색할 수 있습니다.
Memory Bank는 similarity search를 수행할 때 요청과 정확히 동일한 scope를 가진 memories만 고려합니다.
Similarity search는 memories의 facts와 요청의 search query 간의 embedding vectors를 비교합니다.

반환된 memories는 가장 유사한 것(가장 짧은 Euclidean distance)부터 가장 덜 유사한 것(가장 긴 Euclidean distance)까지 정렬됩니다:

### Retrieve all memories

Similarity search parameters가 제공되지 않으면, RetrieveMemories는 현재 대화와의 유사성과 관계없이 제공된 scope를 가진 모든 memories를 반환합니다.
