# Agents

## 요약

이 문서는 Agent Development Kit (ADK)의 핵심 개념인 **Agent**에 대해 설명합니다. ADK에서 Agent는 특정 목표를 달성하기 위해 자율적으로 행동하는 독립적인 실행 단위입니다. 

ADK는 세 가지 주요 Agent 유형을 제공합니다:
- **LLM Agents**: Large Language Model을 핵심 엔진으로 사용하여 자연어 이해, 추론, 계획 수립, 응답 생성 및 동적 의사결정을 수행
- **Workflow Agents**: 다른 Agent들의 실행 흐름을 미리 정의된 패턴(순차, 병렬, 루프)으로 제어하는 특수화된 Agent
- **Custom Agents**: BaseAgent를 직접 확장하여 고유한 운영 로직이나 특수한 통합을 구현하는 Agent

복잡한 애플리케이션에서는 이러한 Agent 유형들을 조합하여 Multi-Agent 시스템을 구축할 수 있습니다.

---

Agent Development Kit (ADK)에서 **Agent**는 특정 목표를 달성하기 위해 자율적으로 행동하도록 설계된 독립적인 실행 단위입니다. Agent는 작업을 수행하고, 사용자와 상호작용하며, 외부 도구를 활용하고, 다른 Agent들과 협력할 수 있습니다.

ADK의 모든 Agent의 기반은 `BaseAgent` 클래스입니다. 이는 기본적인 청사진 역할을 합니다. 기능적인 Agent를 생성하려면 일반적으로 `BaseAgent`를 세 가지 주요 방식 중 하나로 확장하여 지능적 추론부터 구조화된 프로세스 제어까지 다양한 요구사항에 대응합니다.

<img src="../assets/agent-types.png" alt="Types of agents in ADK">

## 핵심 Agent 카테고리

ADK는 정교한 애플리케이션을 구축하기 위한 구별되는 Agent 카테고리를 제공합니다:

1. [**LLM Agents (`LlmAgent`, `Agent`)**](llm-agents.md): 이러한 Agent는 Large Language Model(LLM)을 핵심 엔진으로 활용하여 자연어를 이해하고, 추론하며, 계획을 세우고, 응답을 생성하며, 어떻게 진행할지 또는 어떤 도구를 사용할지 동적으로 결정합니다. 이는 유연하고 언어 중심적인 작업에 이상적입니다. [LLM Agents에 대해 더 알아보기...](llm-agents.md)

2. [**Workflow Agents (`SequentialAgent`, `ParallelAgent`, `LoopAgent`)**](workflow-agents/index.md): 이러한 특수화된 Agent는 LLM을 사용하지 않고 미리 정의된 결정론적 패턴(순차, 병렬, 또는 루프)으로 다른 Agent들의 실행 흐름을 제어합니다. 예측 가능한 실행이 필요한 구조화된 프로세스에 완벽합니다. [Workflow Agents 탐색하기...](workflow-agents/index.md)

3. [**Custom Agents**](custom-agents.md): `BaseAgent`를 직접 확장하여 생성되는 이러한 Agent는 표준 유형에서 다루지 않는 고유한 운영 로직, 특정 제어 흐름, 또는 특수한 통합을 구현할 수 있게 하여 매우 맞춤화된 애플리케이션 요구사항에 대응합니다. [Custom Agents 구축 방법 알아보기...](custom-agents.md)

## 적절한 Agent 유형 선택하기

다음 표는 Agent 유형들을 구별하는 데 도움이 되는 고수준 비교를 제공합니다. 후속 섹션에서 각 유형을 더 자세히 탐색하면서 이러한 구별점이 더 명확해질 것입니다.

| 기능              | LLM Agent (`LlmAgent`)              | Workflow Agent                              | Custom Agent (`BaseAgent` subclass)      |
| :------------------- | :---------------------------------- | :------------------------------------------ |:-----------------------------------------|
| **주요 기능** | 추론, 생성, 도구 사용     | Agent 실행 흐름 제어            | 고유한 로직/통합 구현   |
| **핵심 엔진**  | Large Language Model (LLM)          | 미리 정의된 로직 (순차, 병렬, 루프) | 사용자 정의 코드                              |
| **결정론성**  | 비결정론적 (유연함)        | 결정론적 (예측 가능)                 | 구현에 따라 둘 다 가능   |
| **주요 용도**  | 언어 작업, 동적 의사결정   | 구조화된 프로세스, 오케스트레이션         | 맞춤형 요구사항, 특정 워크플로우|

## Agent들이 함께 작업하기: Multi-Agent 시스템

각 Agent 유형이 고유한 목적을 가지고 있지만, 진정한 힘은 종종 이들을 결합할 때 나타납니다. 복잡한 애플리케이션은 종종 다음과 같은 [multi-agent 아키텍처](multi-agents.md)를 사용합니다:

* **LLM Agents**는 지능적이고 언어 기반의 작업 실행을 처리합니다.
* **Workflow Agents**는 표준 패턴을 사용하여 전체 프로세스 흐름을 관리합니다.
* **Custom Agents**는 고유한 통합에 필요한 특수한 기능이나 규칙을 제공합니다.

이러한 핵심 유형들을 이해하는 것은 ADK로 정교하고 능력 있는 AI 애플리케이션을 구축하는 첫 번째 단계입니다.

---

## 다음 단계

이제 ADK에서 사용 가능한 다양한 Agent 유형에 대한 개요를 파악했으니, 이들이 어떻게 작동하고 효과적으로 사용하는 방법에 대해 더 깊이 알아보세요:

* [**LLM Agents:**](llm-agents.md) 지시사항 설정, 도구 제공, 계획 및 코드 실행과 같은 고급 기능 활성화를 포함하여 Large Language Model로 구동되는 Agent를 구성하는 방법을 탐색하세요.
* [**Workflow Agents:**](workflow-agents/index.md) 구조화되고 예측 가능한 프로세스를 위해 `SequentialAgent`, `ParallelAgent`, `LoopAgent`를 사용하여 작업을 오케스트레이션하는 방법을 학습하세요.
* [**Custom Agents:**](custom-agents.md) 특정 요구사항에 맞춤화된 고유한 로직과 통합을 가진 Agent를 구축하기 위해 `BaseAgent`를 확장하는 원칙을 발견하세요.
* [**Multi-Agents:**](multi-agents.md) 복잡한 문제를 해결할 수 있는 정교하고 협력적인 시스템을 만들기 위해 다양한 Agent 유형을 결합하는 방법을 이해하세요.
* [**Models:**](models.md) 사용 가능한 다양한 LLM 통합과 Agent에 적합한 모델을 선택하는 방법에 대해 학습하세요.
