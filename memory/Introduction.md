# Introduction

## 요약

이 백서는 stateful하고 지능적인 LLM agents를 구축하는 데 있어 Sessions와 Memory의 중요한 역할을 탐구하여, 개발자가 더 강력하고 개인화되며 지속적인 AI 경험을 만들 수 있도록 합니다. Large Language Models (LLMs)이 기억하고, 학습하고, 상호작용을 개인화할 수 있도록 하려면, 개발자는 context window 내에서 정보를 동적으로 조립하고 관리해야 하며, 이 프로세스를 Context Engineering이라고 합니다. 핵심 개념은 다음과 같습니다: Context Engineering은 stateful하고 지능적인 agents를 가능하게 하기 위해 LLM의 context window 내에서 정보를 동적으로 조립하고 관리하는 프로세스입니다. Sessions는 agent와의 전체 대화를 위한 컨테이너로, 대화의 시간순 기록과 agent의 working memory를 보유합니다. Memory는 장기 지속성을 위한 메커니즘으로, 여러 세션에 걸쳐 핵심 정보를 캡처하고 통합하여 LLM agents에 연속적이고 개인화된 경험을 제공합니다.

---

이 백서는 stateful하고 지능적인 LLM agents를 구축하는 데 있어 Sessions와 Memory의 중요한 역할을 탐구하여, 개발자가 더 강력하고 개인화되며 지속적인 AI 경험을 만들 수 있도록 합니다. Large Language Models (LLMs)이 기억하고, 학습하고, 상호작용을 개인화할 수 있도록 하려면, 개발자는 context window 내에서 정보를 동적으로 조립하고 관리해야 하며, 이 프로세스를 Context Engineering이라고 합니다.

이러한 핵심 개념은 아래 백서에서 요약됩니다:

• Context Engineering: Stateful하고 지능적인 agents를 가능하게 하기 위해 LLM의 context window 내에서 정보를 동적으로 조립하고 관리하는 프로세스입니다.
    • Sessions: Agent와의 전체 대화를 위한 컨테이너로, 대화의 시간순 기록과 agent의 working memory를 보유합니다.
• Memory: 장기 지속성을 위한 메커니즘으로, 여러 세션에 걸쳐 핵심 정보를 캡처하고 통합하여 LLM agents에 연속적이고 개인화된 경험을 제공합니다.
