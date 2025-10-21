# Third Party Tools

## 요약

이 문서는 ADK에서 Third Party Tools를 통합하는 방법에 대한 포괄적인 가이드입니다. 주요 내용은 다음과 같습니다:

- **Third Party Tools의 목적**: CrewAI, LangChain 등 다른 AI Agent Framework의 Tool을 ADK에 원활하게 통합하여 개발 시간 단축 및 기존 Tool 재사용 가능
- **LangChain Tools 통합**: `LangchainTool` wrapper를 사용하여 LangChain 생태계의 Tool을 ADK agent에 통합
- **CrewAI Tools 통합**: `CrewaiTool` wrapper를 사용하여 CrewAI 라이브러리의 Tool을 ADK agent에 통합
- **실제 사용 예시**: 
  - Tavily Search API를 사용한 웹 검색 (LangChain)
  - Serper API를 사용한 뉴스 검색 (CrewAI)
- **통합 과정**: Install Dependencies → API Key 설정 → Import → Instantiate & Wrap → Add to Agent의 5단계 프로세스
- **주의사항**: Python만 지원, Java 지원은 계획 중

이 문서는 개발자가 ADK의 확장성을 활용하여 다양한 Third Party Tools를 효과적으로 통합하는 데 필요한 모든 정보를 제공합니다.

---

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="This feature is currently available for Python. Java support is planned/ coming soon."}

ADK는 **매우 확장 가능하도록 설계되어 CrewAI와 LangChain과 같은 다른 AI Agent Framework의 Tool을 원활하게 통합**할 수 있습니다. 이 상호 운용성은 개발 시간을 단축하고 기존 Tool을 재사용할 수 있게 해주기 때문에 중요합니다.

## 1. LangChain Tools 사용하기

ADK는 LangChain 생태계의 Tool을 agent에 통합하기 위한 `LangchainTool` wrapper를 제공합니다.

### 예시: LangChain의 Tavily Tool을 사용한 웹 검색

[Tavily](https://tavily.com/)는 AI agent와 같은 애플리케이션에서 사용하기 위한 실시간 검색 결과에서 도출된 답변을 반환하는 검색 API를 제공합니다.

1. [ADK 설치 및 설정](../get-started/installation.md) 가이드를 따르세요.

2. **의존성 설치:** 필요한 LangChain 패키지가 설치되어 있는지 확인하세요. 예를 들어, Tavily 검색 Tool을 사용하려면 특정 의존성을 설치하세요:

    ```bash
    pip install langchain_community tavily-python
    ```

3. [Tavily](https://tavily.com/) API KEY를 획득하고 환경 변수로 내보내세요.

    ```bash
    export TAVILY_API_KEY=<REPLACE_WITH_API_KEY>
    ```

4. **Import:** ADK에서 `LangchainTool` wrapper와 사용하려는 특정 `LangChain` Tool(예: `TavilySearchResults`)을 import하세요.

    ```py
    from google.adk.tools.langchain_tool import LangchainTool
    from langchain_community.tools import TavilySearchResults
    ```

5. **인스턴스화 및 래핑:** LangChain Tool의 인스턴스를 생성하고 `LangchainTool` 생성자에 전달하세요.

    ```py
    # LangChain Tool 인스턴스화
    tavily_tool_instance = TavilySearchResults(
        max_results=5,
        search_depth="advanced",
        include_answer=True,
        include_raw_content=True,
        include_images=True,
    )

    # ADK용 LangchainTool로 래핑
    adk_tavily_tool = LangchainTool(tool=tavily_tool_instance)
    ```

6. **Agent에 추가:** 정의 중에 agent의 `tools` 목록에 래핑된 `LangchainTool` 인스턴스를 포함하세요.

    ```py
    from google.adk import Agent

    # 래핑된 Tool을 포함하여 ADK agent 정의
    my_agent = Agent(
        name="langchain_tool_agent",
        model="gemini-2.0-flash",
        description="TavilySearch를 사용하여 질문에 답변하는 Agent입니다.",
        instruction="인터넷을 검색하여 질문에 답변할 수 있습니다. 무엇이든 물어보세요!",
        tools=[adk_tavily_tool] # 래핑된 Tool을 여기에 추가
    )
    ```

### 전체 예시: Tavily Search

위의 단계들을 결합하여 LangChain Tavily 검색 Tool을 사용하는 agent를 생성하고 실행하는 전체 코드입니다.

```py
--8<-- "examples/python/snippets/tools/third-party/langchain_tavily_search.py"
```

## 2. CrewAI Tools 사용하기

ADK는 CrewAI 라이브러리의 Tool을 통합하기 위한 `CrewaiTool` wrapper를 제공합니다.

### 예시: CrewAI의 Serper API를 사용한 웹 검색

[Serper API](https://serper.dev/)는 프로그래밍 방식으로 Google Search 결과에 액세스할 수 있게 해줍니다. 이를 통해 AI agent와 같은 애플리케이션이 실시간 Google 검색(뉴스, 이미지 등 포함)을 수행하고 웹 페이지를 직접 스크래핑할 필요 없이 구조화된 데이터를 받을 수 있습니다.

1. [ADK 설치 및 설정](../get-started/installation.md) 가이드를 따르세요.

2. **의존성 설치:** 필요한 CrewAI Tools 패키지를 설치하세요. 예를 들어, SerperDevTool을 사용하려면:

    ```bash
    pip install crewai-tools
    ```

3. [Serper API KEY](https://serper.dev/)를 획득하고 환경 변수로 내보내세요.

    ```bash
    export SERPER_API_KEY=<REPLACE_WITH_API_KEY>
    ```

4. **Import:** ADK에서 `CrewaiTool`과 원하는 CrewAI Tool(예: `SerperDevTool`)을 import하세요.

    ```py
    from google.adk.tools.crewai_tool import CrewaiTool
    from crewai_tools import SerperDevTool
    ```

5. **인스턴스화 및 래핑:** CrewAI Tool의 인스턴스를 생성하세요. 이를 `CrewaiTool` 생성자에 전달하세요. **중요하게도, ADK wrapper에 name과 description을 제공해야 합니다.** 이는 ADK의 기본 모델이 Tool을 언제 사용할지 이해하는 데 사용됩니다.

    ```py
    # CrewAI Tool 인스턴스화
    serper_tool_instance = SerperDevTool(
        n_results=10,
        save_file=False,
        search_type="news",
    )

    # ADK용 CrewaiTool로 래핑, name과 description 제공
    adk_serper_tool = CrewaiTool(
        name="InternetNewsSearch",
        description="Serper를 사용하여 최신 뉴스 기사를 특별히 검색합니다.",
        tool=serper_tool_instance
    )
    ```

6. **Agent에 추가:** agent의 `tools` 목록에 래핑된 `CrewaiTool` 인스턴스를 포함하세요.

    ```py
    from google.adk import Agent
 
    # ADK agent 정의
    my_agent = Agent(
        name="crewai_search_agent",
        model="gemini-2.0-flash",
        description="Serper 검색 Tool을 사용하여 최신 뉴스를 찾는 Agent입니다.",
        instruction="최신 뉴스를 찾아드릴 수 있습니다. 어떤 주제에 관심이 있으신가요?",
        tools=[adk_serper_tool] # 래핑된 Tool을 여기에 추가
    )
    ```

### 전체 예시: Serper API

위의 단계들을 결합하여 CrewAI Serper API 검색 Tool을 사용하는 agent를 생성하고 실행하는 전체 코드입니다.

```py
--8<-- "examples/python/snippets/tools/third-party/crewai_serper_search.py"
```
