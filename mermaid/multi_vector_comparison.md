"""
Multi-Vector ANN vs Multiple Single-Vector Index 조합 비교

이 문서는 GCP Vector Search에서 multi-vector를 지원하지 않는 상황에서
여러 single-vector index를 조합하는 방식과 진정한 multi-vector ANN의 차이를 설명합니다.
"""

"""
## 핵심 차이점

### 1. Multi-Vector ANN (이론적 방식)

**동작 방식:**
- 하나의 쿼리에서 여러 벡터를 동시에 입력으로 받음
- 모든 벡터를 통합적으로 고려하여 유사도 계산
- 단일 검색 작업으로 최적의 결과 반환

**유사도 계산:**
```
distance = f(vector1, vector2, vector3, ...)  # 모든 벡터를 동시에 고려
```

**예시:**
- 이미지의 여러 영역 벡터를 동시에 고려
- 문서의 여러 섹션 벡터를 통합적으로 비교
- 곡의 오디오/가사/메타데이터 벡터를 동시에 매칭

**장점:**
- 벡터 간 상호 관계를 고려한 최적화된 검색
- 단일 검색 작업으로 효율적
- 일관된 유사도 점수

**단점:**
- GCP Vector Search에서 지원하지 않음
- 구현 복잡도가 높음

---

### 2. Multiple Single-Vector Index 조합 (현재 방식)

**동작 방식:**
- 각 벡터를 별도의 index에 저장
- 각 index를 독립적으로 검색
- 검색 결과를 후처리로 조합 (RRF, 가중 평균 등)

**유사도 계산:**
```
distance1 = f1(vector1)  # Index 1에서 독립 검색
distance2 = f2(vector2)  # Index 2에서 독립 검색
distance3 = f3(vector3)  # Index 3에서 독립 검색

final_distance = combine(distance1, distance2, distance3)  # 후처리 조합
```

**예시:**
- Content index에서 초기 검색
- Audio index에서 reranking
- Lyric index에서 reranking
- 결과를 RRF나 가중 평균으로 조합

**장점:**
- GCP Vector Search에서 구현 가능
- 각 index를 독립적으로 최적화 가능
- 유연한 조합 전략 사용 가능

**단점:**
- 여러 번의 검색 작업 필요 (latency 증가)
- 벡터 간 상호 관계를 직접적으로 고려하지 못함
- 조합 알고리즘에 따라 결과가 달라질 수 있음

---

## 구체적인 차이 예시

### 시나리오: 곡 검색
- Query: "신나는 발라드" (오디오 특성과 가사 특성이 모두 중요)

#### Multi-Vector ANN (이론적)
```python
# 하나의 쿼리로 모든 벡터를 동시에 고려
query_vectors = {
    "audio": audio_vector,
    "lyric": lyric_vector,
    "content": content_vector
}

# 단일 검색으로 최적 결과 반환
results = multi_vector_search(
    query_vectors=query_vectors,
    # 내부적으로 모든 벡터를 통합하여 유사도 계산
    # 예: audio와 lyric이 모두 "신나는 발라드"와 유사한 곡을 우선순위로
)
```

#### Multiple Index 조합 (현재 방식)
```python
# Step 1: Content index에서 초기 검색
content_results = search_content_index(content_vector, k=1000)

# Step 2: 각 index에서 독립적으로 reranking
audio_results = search_audio_index(
    audio_vector, 
    candidate_ids=content_results,  # 후보 제한
    k=100
)

lyric_results = search_lyric_index(
    lyric_vector,
    candidate_ids=content_results,  # 후보 제한
    k=100
)

# Step 3: 결과 조합 (RRF 또는 가중 평균)
final_results = combine_results(
    audio_results, 
    lyric_results,
    method="rrf"  # 또는 "weighted_average"
)
```

---

## 의미론적 차이

### Multi-Vector ANN
- **의미**: "오디오와 가사를 동시에 고려했을 때 가장 유사한 곡"
- **예시**: 오디오는 약간 다르지만 가사가 매우 유사한 경우도 높은 점수
- **특징**: 벡터 간 상호 보완 관계를 자연스럽게 반영

### Multiple Index 조합
- **의미**: "오디오로 본 유사도와 가사로 본 유사도를 조합한 곡"
- **예시**: 오디오 점수와 가사 점수를 각각 계산 후 평균
- **특징**: 각 관점의 독립적인 평가를 조합

---

## 성능 및 정확도 차이

### Multi-Vector ANN
- **검색 횟수**: 1회
- **Latency**: 낮음 (단일 검색)
- **정확도**: 벡터 간 관계를 고려하여 더 정확할 수 있음
- **구현**: 복잡 (GCP에서 미지원)

### Multiple Index 조합
- **검색 횟수**: N회 (N = index 개수)
- **Latency**: 높음 (여러 검색 + 조합 시간)
- **정확도**: 조합 알고리즘에 의존
- **구현**: 간단 (현재 가능)

---

## 실제 사용 시 고려사항

### 1. 조합 알고리즘 선택
- **RRF (Reciprocal Rank Fusion)**: 순위 기반 조합
- **가중 평균**: 거리 기반 조합
- **Max/Min**: 최고/최저 점수 선택

### 2. 후보 필터링
- 초기 검색으로 후보를 제한하면 효율적
- 하지만 초기 검색에서 놓치는 항목이 있을 수 있음

### 3. 가중치 튜닝
- 각 index의 중요도에 따라 가중치 조정 필요
- 도메인 지식 기반으로 최적화

---

## 결론

**Multi-Vector ANN과 Multiple Index 조합은 근본적으로 다른 접근 방식입니다:**

1. **Multi-Vector ANN**: 벡터 간 관계를 통합적으로 고려하는 단일 검색
2. **Multiple Index 조합**: 각 벡터를 독립적으로 평가 후 조합하는 다중 검색

GCP Vector Search의 제약으로 인해 현재는 Multiple Index 조합 방식을 사용해야 하지만,
이는 Multi-Vector ANN의 완전한 대체재는 아닙니다. 다만, 적절한 조합 알고리즘과 가중치 튜닝을 통해
비슷한 효과를 얻을 수 있습니다.
"""

# 실제 구현 예시 비교
class MultiVectorComparison:
    """
    Multi-Vector ANN과 Multiple Index 조합의 차이를 보여주는 예시
    """

    @staticmethod
    def theoretical_multi_vector_ann(
        query_vectors: Dict[str, List[float]],
        index: "MultiVectorIndex",  # 가상의 multi-vector index
    ) -> List[str]:
        """
        이론적인 Multi-Vector ANN (GCP에서 지원하지 않음)
        
        모든 벡터를 동시에 고려하여 단일 검색으로 최적 결과 반환
        """
        # 이론적으로는 다음과 같이 동작:
        # - 모든 query 벡터를 통합하여 유사도 계산
        # - 벡터 간 상호 관계를 고려
        # - 단일 검색 작업
        
        # 실제 구현 불가능 (GCP 미지원)
        pass

    @staticmethod
    async def multiple_index_combination(
        query_vectors: Dict[str, List[float]],
        content_index: "VectorSearch",
        audio_index: "VectorSearch",
        lyric_index: "VectorSearch",
    ) -> List[str]:
        """
        실제 구현 가능한 Multiple Index 조합 방식
        
        각 벡터를 독립적으로 검색 후 조합
        """
        # Step 1: 각 index에서 독립 검색
        content_results = await content_index.find_neighbors(
            query_vectors["content"], k=1000
        )
        
        audio_results = await audio_index.find_neighbors(
            query_vectors["audio"], k=100
        )
        
        lyric_results = await lyric_index.find_neighbors(
            query_vectors["lyric"], k=100
        )
        
        # Step 2: 결과 조합 (RRF 예시)
        combined = combine_with_rrf(
            [content_results, audio_results, lyric_results]
        )
        
        return combined

    @staticmethod
    def combine_with_rrf(results_list: List[List[Dict]]) -> List[str]:
        """
        RRF (Reciprocal Rank Fusion)로 결과 조합
        
        각 결과의 순위를 기반으로 점수 계산
        """
        # RRF 점수 계산
        scores = {}
        k = 60  # RRF 상수
        
        for results in results_list:
            for rank, item in enumerate(results, start=1):
                item_id = item["id"]
                if item_id not in scores:
                    scores[item_id] = 0
                scores[item_id] += 1 / (k + rank)
        
        # 점수 기준 정렬
        sorted_items = sorted(
            scores.items(), 
            key=lambda x: x[1], 
            reverse=True
        )
        
        return [item_id for item_id, _ in sorted_items]


