# Sequential agents

## 요약

이 문서는 `SequentialAgent`에 대해 설명합니다. `SequentialAgent`는 하위 Agent들을 리스트에 지정된 순서대로 실행하는 [workflow agent](index.md)입니다.

주요 특징:
- **순차 실행**: 하위 Agent들을 고정된 엄격한 순서로 실행
- **결정론적**: LLM에 의해 구동되지 않아 실행 방식이 예측 가능
- **상태 공유**: 모든 하위 Agent들이 동일한 `InvocationContext`를 공유하여 데이터 전달 가능

사용 사례: 웹페이지 요약, 코드 개발 파이프라인 등 순서가 중요한 작업에 적합합니다.

---

## The `SequentialAgent`

`SequentialAgent`는 리스트에 지정된 순서대로 하위 Agent들을 실행하는 [workflow agent](index.md)입니다.

실행이 고정되고 엄격한 순서로 발생하기를 원할 때 `SequentialAgent`를 사용하세요.

### 예제

* 웹페이지를 요약할 수 있는 Agent를 구축하고 싶고, 두 가지 도구를 사용합니다: `Get Page Contents`와 `Summarize Page`. Agent가 `Summarize Page`를 호출하기 전에 항상 `Get Page Contents`를 호출해야 하므로(아무것도 없이는 요약할 수 없습니다!), `SequentialAgent`를 사용하여 Agent를 구축해야 합니다.

다른 [workflow agents](index.md)와 마찬가지로, `SequentialAgent`는 LLM에 의해 구동되지 않으며, 따라서 실행 방식이 결정론적입니다. 
그렇다고 해서 workflow agents는 실행(즉, 순차적으로)에만 관심이 있고 내부 로직에는 관심이 없습니다. 
workflow agent의 도구나 하위 Agent들은 LLM을 활용할 수도 있고 그렇지 않을 수도 있습니다.

### 작동 방식

`SequentialAgent`의 `Run Async` 메서드가 호출되면 다음 작업을 수행합니다:

1. **반복:** 제공된 순서대로 하위 Agent 리스트를 반복합니다.
2. **하위 Agent 실행:** 리스트의 각 하위 Agent에 대해 하위 Agent의 `Run Async` 메서드를 호출합니다.

![Sequential Agent](../../assets/sequential-agent.png){: width="600"}

### 전체 예제: 코드 개발 파이프라인

간소화된 코드 개발 파이프라인을 고려해보세요:

* **Code Writer Agent:** 사양을 기반으로 초기 코드를 생성하는 LLM Agent입니다.
* **Code Reviewer Agent:** 생성된 코드를 오류, 스타일 문제, 모범 사례 준수에 대해 검토하는 LLM Agent입니다. Code Writer Agent의 출력을 받습니다.
* **Code Refactorer Agent:** 검토된 코드(및 검토자의 의견)를 받아 품질을 개선하고 문제를 해결하기 위해 리팩토링하는 LLM Agent입니다.

이를 위해 `SequentialAgent`가 완벽합니다:

```py
SequentialAgent(sub_agents=[CodeWriterAgent, CodeReviewerAgent, CodeRefactorerAgent])
```

이렇게 하면 코드가 작성되고, *그 다음* 검토되고, *마지막으로* 리팩토링되는 엄격하고 신뢰할 수 있는 순서가 보장됩니다. **각 하위 Agent의 출력은 [Output Key](../llm-agents.md#structuring-data-input_schema-output_schema-output_key)를 통해 state에 저장하여 다음 Agent로 전달됩니다**.

!!! note "공유 호출 컨텍스트"
    `SequentialAgent`는 각 하위 Agent에게 동일한 `InvocationContext`를 전달합니다. 
    이는 모든 Agent가 동일한 세션 상태를 공유한다는 의미이며, 
    임시(`temp:`) 네임스페이스를 포함하여 단일 턴 내에서 단계 간에 데이터를 쉽게 전달할 수 있습니다.

???+ "Code"

    === "Python"
        ```py
        --8<-- "examples/python/snippets/agents/workflow-agents/sequential_agent_code_development_agent.py:init"
        ```

    === "Java"
        ```java
        --8<-- "examples/java/snippets/src/main/java/agents/workflow/SequentialAgentExample.java:init"
        ```

    
