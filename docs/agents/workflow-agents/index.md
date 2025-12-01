# Workflow Agents

## 요약

이 문서는 "*workflow agents*"에 대해 소개합니다 - **하위 Agent들의 실행 흐름을 제어하는 특수화된 Agent들**입니다.

Workflow Agents는 ADK에서 **하위 Agent들의 실행 흐름을 오케스트레이션하기 위해** 설계된 특수화된 구성 요소입니다. 이들의 주요 역할은 다른 Agent들이 *어떻게*, *언제* 실행될지 관리하여 프로세스의 제어 흐름을 정의하는 것입니다.

ADK는 세 가지 핵심 Workflow Agent 유형을 제공합니다:
- **Sequential Agents**: 하위 Agent들을 순차적으로 실행
- **Loop Agents**: 특정 종료 조건이 충족될 때까지 하위 Agent들을 반복 실행
- **Parallel Agents**: 여러 하위 Agent들을 병렬로 실행

Workflow Agents는 미리 정의된 로직을 기반으로 작동하여 결정론적이고 예측 가능한 실행 패턴을 제공합니다.

---  

Workflow Agents는 ADK에서 **하위 Agent들의 실행 흐름을 오케스트레이션하기 위해** 설계된 특수화된 구성 요소입니다. 
이들의 주요 역할은 다른 Agent들이 *어떻게*, *언제* 실행될지 관리하여 프로세스의 제어 흐름을 정의하는 것입니다.

동적 추론과 의사결정을 위해 Large Language Model을 사용하는 [LLM Agents](../llm-agents.md)와 달리, Workflow Agents는 **미리 정의된 로직**을 기반으로 작동합니다. 
이들은 오케스트레이션 자체에 대해 LLM을 참조하지 않고 유형(예: 순차, 병렬, 루프)에 따라 실행 순서를 결정합니다. 
이는 **결정론적이고 예측 가능한 실행 패턴**을 결과로 가져옵니다.

ADK는 세 가지 핵심 Workflow Agent 유형을 제공하며, 각각은 고유한 실행 패턴을 구현합니다:

<div class="grid cards" markdown>

- :material-console-line: **Sequential Agents**

    ---

    하위 Agent들을 **순차적으로** 하나씩 실행합니다.

    [:octicons-arrow-right-24: 자세히 알아보기](sequential-agents.md)

- :material-console-line: **Loop Agents**

    ---

    특정 종료 조건이 충족될 때까지 하위 Agent들을 **반복적으로** 실행합니다.

    [:octicons-arrow-right-24: 자세히 알아보기](loop-agents.md)

- :material-console-line: **Parallel Agents**

    ---

    여러 하위 Agent들을 **병렬로** 실행합니다.

    [:octicons-arrow-right-24: 자세히 알아보기](parallel-agents.md)

</div>

## Workflow Agents를 사용하는 이유는?

Workflow Agents는 일련의 작업이나 Agent들이 어떻게 실행될지에 대한 명시적 제어가 필요할 때 필수적입니다. 이들은 다음을 제공합니다:

* **예측 가능성:** Agent 유형과 설정에 따라 실행 흐름이 보장됩니다.
* **신뢰성:** 작업이 필요한 순서나 패턴으로 일관되게 실행되도록 보장합니다.
* **구조:** 명확한 제어 구조 내에서 Agent들을 구성하여 복잡한 프로세스를 구축할 수 있게 합니다.

Workflow Agent가 제어 흐름을 결정론적으로 관리하는 동안, 이들이 오케스트레이션하는 하위 Agent들은 지능적인 LLM Agent 인스턴스를 포함하여 모든 유형의 Agent가 될 수 있습니다. 
이를 통해 구조화된 프로세스 제어와 유연한 LLM 기반 작업 실행을 결합할 수 있습니다.
