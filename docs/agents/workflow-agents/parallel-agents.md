# Parallel agents

## 요약

이 문서는 `ParallelAgent`에 대해 설명합니다. 
`ParallelAgent`는 하위 Agent들을 *동시에* 실행하는 [workflow agent](index.md)입니다. 
독립적으로 수행할 수 있는 작업이 있는 워크플로우의 속도를 극적으로 향상시킵니다.

주요 특징:
- **동시 실행**: 하위 Agent들을 병렬로 실행
- **독립적 실행**: 각 하위 Agent가 독립적인 실행 브랜치에서 작동
- **결정론적**: LLM에 의해 구동되지 않아 실행 방식이 예측 가능

사용 사례: 멀티 소스 데이터 검색, 무거운 계산, 웹 연구 등 독립적이고 리소스 집약적인 작업에 적합합니다.

---

`ParallelAgent`는 하위 Agent들을 *동시에* 실행하는 [workflow agent](index.md)입니다. 
독립적으로 수행할 수 있는 작업이 있는 워크플로우의 속도를 극적으로 향상시킵니다.

`ParallelAgent` 사용 시기: 
속도를 우선시하고 독립적이고 리소스 집약적인 작업을 포함하는 시나리오에서 `ParallelAgent`는 효율적인 병렬 실행을 촉진합니다. 
**하위 Agent들이 의존성 없이 작동할 때, 작업을 동시에 수행할 수 있어** 전체 처리 시간을 크게 단축합니다.

다른 [workflow agents](index.md)와 마찬가지로, `ParallelAgent`는 LLM에 의해 구동되지 않으며, 따라서 실행 방식이 결정론적입니다. 
그렇다고 해서 workflow agents는 실행(즉, 하위 Agent들을 병렬로 실행)에만 관심이 있고 내부 로직에는 관심이 없습니다. 
workflow agent의 도구나 하위 Agent들은 LLM을 활용할 수도 있고 그렇지 않을 수도 있습니다.

### 예제

이 접근 방식은 멀티 소스 데이터 검색이나 무거운 계산과 같은 작업에 특히 유용하며, 병렬화가 상당한 성능 향상을 가져다줍니다. 
중요한 것은 이 전략이 동시에 실행되는 Agent들 간의 공유 상태나 직접적인 정보 교환에 대한 본질적인 필요가 없다고 가정한다는 것입니다.

### 작동 방식

`ParallelAgent`의 `run_async()` 메서드가 호출되면:

1. **동시 실행:** `sub_agents` 리스트에 있는 *각* 하위 Agent의 `run_async()` 메서드를 *동시에* 시작합니다. 
이는 모든 Agent들이 (대략적으로) 동시에 실행을 시작한다는 의미입니다.

2. **독립적 브랜치:** 각 하위 Agent는 자체 실행 브랜치에서 작동합니다. 
실행 중에는 이러한 브랜치들 간에 **대화 기록이나 상태의 자동 공유가 *없습니다***.

3. **결과 수집:** `ParallelAgent`는 병렬 실행을 관리하고, 일반적으로 각 하위 Agent가 완료된 후 각 하위 Agent의 결과에 액세스할 수 있는 방법을 제공합니다
(예: 결과 또는 이벤트 목록을 통해). 결과의 순서는 결정론적이지 않을 수 있습니다.

### 독립적 실행과 상태 관리

`ParallelAgent` 내의 하위 Agent들이 독립적으로 실행된다는 것을 이해하는 것이 *중요*합니다. 
이러한 Agent들 간에 통신이나 데이터 공유가 *필요*하다면 명시적으로 구현해야 합니다. 

가능한 접근 방식은 다음과 같습니다:

* **공유 `InvocationContext`:** 각 하위 Agent에게 공유 `InvocationContext` 객체를 전달할 수 있습니다. 
이 객체는 공유 데이터 저장소 역할을 할 수 있습니다. 
그러나 경쟁 조건을 피하기 위해 이 공유 컨텍스트에 대한 동시 액세스를 신중하게 관리해야 합니다(예: 락 사용).

* **외부 상태 관리:** 공유 상태를 관리하고 Agent들 간의 통신을 촉진하기 위해 외부 데이터베이스, 메시지 큐 또는 다른 메커니즘을 사용합니다.

* **후처리:** 각 브랜치에서 결과를 수집한 다음, 데이터를 조정하는 로직을 구현합니다.

![Parallel Agent](../../assets/parallel-agent.png){: width="600"}

### 전체 예제: 병렬 웹 연구

여러 주제를 동시에 연구하는 것을 상상해보세요:

1. **Researcher Agent 1:** "재생 가능한 에너지원"을 연구하는 `LlmAgent`입니다.
2. **Researcher Agent 2:** "전기 자동차 기술"을 연구하는 `LlmAgent`입니다.
3. **Researcher Agent 3:** "탄소 포집 방법"을 연구하는 `LlmAgent`입니다.

    ```py
    ParallelAgent(sub_agents=[ResearcherAgent1, ResearcherAgent2, ResearcherAgent3])
    ```

이러한 연구 작업들은 독립적입니다. 
`ParallelAgent`를 사용하면 순차적으로 실행하는 것과 비교하여 동시에 실행할 수 있어 총 연구 시간을 크게 단축할 수 있습니다. 
각 Agent의 결과는 완료 후 별도로 수집됩니다.

???+ "Full Code"

    === "Python"
        ```py
         --8<-- "examples/python/snippets/agents/workflow-agents/parallel_agent_web_research.py:init"
        ```
    === "Java"
        ```java
         --8<-- "examples/java/snippets/src/main/java/agents/workflow/ParallelResearchPipeline.java:full_code"
        ```
