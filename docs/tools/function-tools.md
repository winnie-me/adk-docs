# Function tools

## 요약

이 문서는 ADK에서 사용자 정의 기능을 구현하기 위한 Function Tools에 대한 포괄적인 가이드입니다. 주요 내용은 다음과 같습니다:

- **Function Tools**: Python/Java function을 Tool로 변환하여 사용자 정의 로직을 agent에 통합하는 기본적인 방법
- **Long Running Function Tools**: 상당한 처리 시간이 필요한 작업을 agent 실행을 차단하지 않고 시작하고 관리하는 Tool
- **Agent-as-a-Tool**: 다른 agent를 Tool로 호출하여 특정 작업을 위임하는 강력한 기능
- **매개변수 정의**: Required, Optional, Variadic 매개변수의 처리 방법
- **반환 타입**: Dictionary/Map 구조화된 응답과 LLM을 위한 명확한 상태 표시
- **Docstring**: Tool의 목적과 사용법을 LLM이 이해할 수 있도록 하는 중요한 설명
- **Tool 간 데이터 전달**: `temp:` 접두사를 사용한 임시 상태 공유

이 문서는 개발자가 ADK에서 효과적이고 강력한 사용자 정의 Tool을 개발하는 데 필요한 모든 정보를 제공합니다.

---

## Function Tools란?

사전 구축된 ADK Tool이 요구사항을 충족하지 않을 때, 사용자 정의 *function tools*를 만들 수 있습니다. Function tool을 구축하면 독점 데이터베이스에 연결하거나 고유한 알고리즘을 구현하는 것과 같은 맞춤형 기능을 만들 수 있습니다.
예를 들어, `myfinancetool`이라는 function tool은 특정 금융 지표를 계산하는 function일 수 있습니다. ADK는 또한 long running function을 지원하므로, 해당 계산에 시간이 걸리더라도 agent는 다른 작업을 계속 진행할 수 있습니다.

ADK는 복잡성과 제어 수준에 따라 각각 적합한 여러 가지 방법으로 function tool을 만들 수 있게 해줍니다:

*  [Function Tools](#function-tool)
*  [Long Running Function Tools](#long-run-tool)
*  [Agents-as-a-Tool](#agent-tool)

## Function Tools {#function-tool}

Python function을 Tool로 변환하는 것은 사용자 정의 로직을 agent에 통합하는 간단한 방법입니다. Function을 agent의 `tools` 목록에 할당하면, framework가 자동으로 이를 `FunctionTool`로 래핑합니다.

### 작동 방식

ADK framework는 Python function의 signature—이름, docstring, 매개변수, type hints, 기본값을 포함—를 자동으로 검사하여 schema를 생성합니다. 이 schema는 LLM이 Tool의 목적, 사용 시기, 필요한 arguments를 이해하는 데 사용됩니다.

### Function Signature 정의하기

잘 정의된 function signature는 LLM이 Tool을 올바르게 사용하는 데 중요합니다.

#### 매개변수

Required 매개변수, optional 매개변수, variadic arguments로 function을 정의할 수 있습니다. 각각의 처리 방법은 다음과 같습니다:

##### Required 매개변수
매개변수는 type hint가 있지만 **기본값이 없는** 경우 **required**로 간주됩니다. LLM은 Tool을 호출할 때 이 argument에 대한 값을 제공해야 합니다.

???+ "예시: Required 매개변수"
    === "Python"
        ```python
        def get_weather(city: str, unit: str):
            """
            지정된 단위로 도시의 날씨를 검색합니다.

            Args:
                city (str): 도시 이름입니다.
                unit (str): 온도 단위로, 'Celsius' 또는 'Fahrenheit'입니다.
            """
            # ... function logic ...
            return {"status": "success", "report": f"Weather for {city} is sunny."}
        ```
    이 예시에서 `city`와 `unit` 모두 필수입니다. LLM이 둘 중 하나 없이 `get_weather`를 호출하려고 하면, ADK는 LLM에게 오류를 반환하여 호출을 수정하도록 요청합니다.

##### 기본값이 있는 Optional 매개변수
**기본값을 제공**하면 매개변수는 **optional**로 간주됩니다. 이는 optional arguments를 정의하는 표준 Python 방식입니다. ADK는 이를 올바르게 해석하고 LLM에게 전송되는 Tool schema의 `required` 필드에 나열하지 않습니다.

???+ "예시: 기본값이 있는 Optional 매개변수"
    === "Python"
        ```python
        def search_flights(destination: str, departure_date: str, flexible_days: int = 0):
            """
            항공편을 검색합니다.

            Args:
                destination (str): 목적지 도시입니다.
                departure_date (str): 원하는 출발 날짜입니다.
                flexible_days (int, optional): 검색을 위한 유연한 일수입니다. 기본값은 0입니다.
            """
            # ... function logic ...
            if flexible_days > 0:
                return {"status": "success", "report": f"Found flexible flights to {destination}."}
            return {"status": "success", "report": f"Found flights to {destination} on {departure_date}."}
        ```
    여기서 `flexible_days`는 optional입니다. LLM은 이를 제공할 수 있지만 필수는 아닙니다.

##### `typing.Optional`을 사용한 Optional 매개변수
`typing.Optional[SomeType]` 또는 `| None` 구문(Python 3.10+)을 사용하여 매개변수를 optional로 표시할 수도 있습니다. 이는 매개변수가 `None`일 수 있음을 나타냅니다. `None`의 기본값과 결합하면 표준 optional 매개변수처럼 동작합니다.

???+ "예시: `typing.Optional`"
    === "Python"
        ```python
        from typing import Optional

        def create_user_profile(username: str, bio: Optional[str] = None):
            """
            새로운 사용자 프로필을 생성합니다.

            Args:
                username (str): 사용자의 고유 사용자명입니다.
                bio (str, optional): 사용자를 위한 짧은 자기소개입니다. 기본값은 None입니다.
            """
            # ... function logic ...
            if bio:
                return {"status": "success", "message": f"Profile for {username} created with a bio."}
            return {"status": "success", "message": f"Profile for {username} created."}
        ```

##### Variadic 매개변수 (`*args`와 `**kwargs`)
다른 목적으로 function signature에 `*args` (가변 위치 arguments)와 `**kwargs` (가변 키워드 arguments)를 포함할 수 있지만, LLM을 위한 Tool schema를 생성할 때 ADK framework에 의해 **무시됩니다**. LLM은 이를 인식하지 못하며 arguments를 전달할 수 없습니다. LLM에서 기대하는 모든 데이터에 대해 명시적으로 정의된 매개변수에 의존하는 것이 가장 좋습니다.

#### 반환 타입

Function Tool의 선호되는 반환 타입은 Python에서는 **dictionary**이고 Java에서는 **Map**입니다. 이를 통해 키-값 쌍으로 응답을 구조화하여 LLM에게 컨텍스트와 명확성을 제공할 수 있습니다. Function이 dictionary가 아닌 타입을 반환하는 경우, framework는 이를 **"result"**라는 단일 키를 가진 dictionary로 자동 래핑합니다.

반환 값을 가능한 한 설명적으로 만드려고 노력하세요. *예를 들어,* 숫자 오류 코드를 반환하는 대신 사람이 읽을 수 있는 설명을 포함하는 "error_message" 키가 있는 dictionary를 반환하세요. **LLM이** 코드 조각이 아닌 결과를 이해해야 한다는 것을 기억하세요. 모범 사례로, 전체 결과(예: "success", "error", "pending")를 나타내기 위해 반환 dictionary에 "status" 키를 포함하여 작업 상태에 대한 명확한 신호를 LLM에게 제공하세요.

#### Docstring

Function의 docstring은 Tool의 **설명** 역할을 하며 LLM에게 전송됩니다. 따라서 잘 작성되고 포괄적인 docstring은 LLM이 Tool을 효과적으로 사용하는 방법을 이해하는 데 중요합니다. Function의 목적, 매개변수의 의미, 예상되는 반환 값을 명확히 설명하세요.

### Tool 간 데이터 전달

Agent가 순차적으로 여러 Tool을 호출할 때, 하나의 Tool에서 다른 Tool로 데이터를 전달해야 할 수 있습니다. 이를 수행하는 권장 방법은 session state에서 `temp:` 접두사를 사용하는 것입니다.

Tool은 `temp:` 변수에 데이터를 쓸 수 있고, 후속 Tool이 이를 읽을 수 있습니다. 이 데이터는 현재 호출에만 사용 가능하며 이후에는 폐기됩니다.

!!! note "공유 호출 컨텍스트"
    단일 agent 턴 내의 모든 Tool 호출은 동일한 `InvocationContext`를 공유합니다. 이는 동일한 임시(`temp:`) state도 공유한다는 의미이며, 이를 통해 데이터를 전달할 수 있습니다.

### 예시

??? "예시"

    === "Python"
    
        이 Tool은 주어진 주식 티커/심볼의 주식 가격을 얻는 Python function입니다.
    
        <u>참고</u>: 이 Tool을 사용하기 전에 `pip install yfinance` 라이브러리가 필요합니다.
    
        ```py
        --8<-- "examples/python/snippets/tools/function-tools/func_tool.py"
        ```
    
        이 Tool의 반환 값은 dictionary로 래핑됩니다.
    
        ```json
        {"result": "$123"}
        ```
    
    === "Java"
    
        이 Tool은 주식 가격의 모의 값을 검색합니다.
    
        ```java
        --8<-- "examples/java/snippets/src/main/java/tools/StockPriceAgent.java:full_code"
        ```
    
        이 Tool의 반환 값은 Map<String, Object>로 래핑됩니다.
    
        ```json
        For input `GOOG`: {"symbol": "GOOG", "price": "1.0"}
        ```

### 모범 사례

Function을 정의할 때 상당한 유연성이 있지만, 단순성이 LLM의 사용성을 향상시킨다는 것을 기억하세요. 다음 가이드라인을 고려하세요:

* **적은 매개변수가 더 좋습니다:** 복잡성을 줄이기 위해 매개변수 수를 최소화하세요.  
* **단순한 데이터 타입:** 가능한 경우 사용자 정의 클래스보다는 `str`과 `int`와 같은 기본 데이터 타입을 선호하세요.  
* **의미 있는 이름:** Function의 이름과 매개변수 이름은 LLM이 Tool을 해석하고 활용하는 방식에 큰 영향을 미칩니다. Function의 목적과 입력의 의미를 명확히 반영하는 이름을 선택하세요. `do_stuff()` 또는 `beAgent()`와 같은 일반적인 이름을 피하세요.
* **병렬 실행을 위해 구축:** 여러 Tool이 실행될 때 비동기 작업을 위해 구축하여 function 호출 성능을 향상시키세요. Tool의 병렬 실행을 활성화하는 방법에 대한 정보는 [병렬 실행으로 Tool 성능 향상](/adk-docs/tools/performance/)을 참조하세요.

## Long Running Function Tools {#long-run-tool}

이 Tool은 agent workflow의 작업 외부에서 처리되고 상당한 처리 시간이 필요하지만 agent의 실행을 차단하지 않고 작업을 시작하고 관리하는 데 도움이 되도록 설계되었습니다. 이 Tool은 `FunctionTool`의 하위 클래스입니다.

`LongRunningFunctionTool`을 사용할 때, function은 long-running 작업을 시작하고 선택적으로 long-running 작업 ID와 같은 **초기 결과**를 반환할 수 있습니다. Long running function tool이 호출되면 agent runner는 agent 실행을 일시 중지하고 agent client가 계속할지 또는 long-running 작업이 완료될 때까지 기다릴지 결정하도록 합니다. Agent client는 long-running 작업의 진행 상황을 쿼리하고 중간 또는 최종 응답을 다시 보낼 수 있습니다. 그러면 agent는 다른 작업을 계속할 수 있습니다. 예를 들어, agent가 작업을 진행하기 전에 인간의 승인이 필요한 human-in-the-loop 시나리오가 있습니다.

!!! warning "경고: 실행 처리"
    Long Running Function Tools는 agent workflow의 일부로 long running 작업을 시작하고 *관리*하는 데 도움이 되도록 설계되었지만, 실제 long 작업을 ***수행***하지는 않습니다.
    완료하는 데 상당한 시간이 필요한 작업의 경우, 작업을 수행할 별도의 서버를 구현해야 합니다.

!!! tip "팁: 병렬 실행"
    구축하는 Tool의 유형에 따라, long running tool을 만드는 것보다 비동기 작업을 위해 설계하는 것이 더 나은 해결책일 수 있습니다.
    자세한 정보는 [병렬 실행으로 Tool 성능 향상](/adk-docs/tools/performance/)을 참조하세요.

### 작동 방식

Python에서는 `LongRunningFunctionTool`로 function을 래핑합니다. Java에서는 Method 이름을 `LongRunningFunctionTool.create()`에 전달합니다.

1. **시작:** LLM이 Tool을 호출하면, function이 long-running 작업을 시작합니다.

2. **초기 업데이트:** Function은 선택적으로 초기 결과(예: long-running 작업 ID)를 반환해야 합니다. ADK framework는 결과를 가져와서 `FunctionResponse` 내에 패키징하여 LLM에게 다시 전송합니다. 이를 통해 LLM이 사용자에게 알릴 수 있습니다(예: 상태, 완료 비율, 메시지). 그런 다음 agent 실행이 종료/일시 중지됩니다.

3. **계속 또는 대기:** 각 agent 실행이 완료된 후. Agent client는 long-running 작업의 진행 상황을 쿼리하고 중간 응답(진행 상황 업데이트용)으로 agent 실행을 계속할지 또는 최종 응답이 검색될 때까지 기다릴지 결정할 수 있습니다. Agent client는 중간 또는 최종 응답을 다음 실행을 위해 agent에게 다시 보내야 합니다.

4. **Framework 처리:** ADK framework가 실행을 관리합니다. Agent client가 보낸 중간 또는 최종 `FunctionResponse`를 LLM에게 전송하여 사용자 친화적인 메시지를 생성합니다.

### Tool 생성하기

Tool function을 정의하고 `LongRunningFunctionTool` 클래스를 사용하여 래핑하세요:

=== "Python"

    ```py
    --8<-- "examples/python/snippets/tools/function-tools/human_in_the_loop.py:define_long_running_function"
    ```

=== "Java"

    ```java
    import com.google.adk.agents.LlmAgent;
    import com.google.adk.tools.LongRunningFunctionTool;
    import java.util.HashMap;
    import java.util.Map;
    
    public class ExampleLongRunningFunction {
    
      // Long Running function을 정의합니다.
      // 환급 승인을 요청합니다.
      public static Map<String, Object> askForApproval(String purpose, double amount) {
        // 티켓 생성 및 알림 전송 시뮬레이션
        System.out.println(
            "Simulating ticket creation for purpose: " + purpose + ", amount: " + amount);
    
        // 티켓 링크와 함께 승인자에게 알림 전송
        Map<String, Object> result = new HashMap<>();
        result.put("status", "pending");
        result.put("approver", "Sean Zhou");
        result.put("purpose", purpose);
        result.put("amount", amount);
        result.put("ticket-id", "approval-ticket-1");
        return result;
      }
    
      public static void main(String[] args) throws NoSuchMethodException {
        // Method를 LongRunningFunctionTool.create에 전달
        LongRunningFunctionTool approveTool =
            LongRunningFunctionTool.create(ExampleLongRunningFunction.class, "askForApproval");
    
        // Agent에 Tool 포함
        LlmAgent approverAgent =
            LlmAgent.builder()
                // ...
                .tools(approveTool)
                .build();
      }
    }
    ```

### 중간 / 최종 결과 업데이트

Agent client는 long running function 호출이 있는 event를 받고 티켓의 상태를 확인합니다. 그런 다음 Agent client는 진행 상황을 업데이트하기 위해 중간 또는 최종 응답을 다시 보낼 수 있습니다. Framework는 이 값(None이더라도)을 LLM에게 다시 보내는 `FunctionResponse`의 내용에 패키징합니다.

??? Tip "Java ADK에만 적용"

    Function Tools와 함께 `ToolContext`를 전달할 때, 다음 중 하나가 참인지 확인하세요:

    * Schema가 function signature에서 ToolContext 매개변수와 함께 전달됩니다:
      ```
      @com.google.adk.tools.Annotations.Schema(name = "toolContext") ToolContext toolContext
      ```
    또는

    * 다음 `-parameters` 플래그가 mvn compiler plugin에 설정됩니다

    ```
    <build>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-compiler-plugin</artifactId>
                <version>3.14.0</version> <!-- 또는 더 새로운 버전 -->
                <configuration>
                    <compilerArgs>
                        <arg>-parameters</arg>
                    </compilerArgs>
                </configuration>
            </plugin>
        </plugins>
    </build>
    ```
    이 제약은 임시적이며 제거될 예정입니다.


=== "Python"

    ```py
    --8<-- "examples/python/snippets/tools/function-tools/human_in_the_loop.py:call_reimbursement_tool"
    ```

=== "Java"

    ```java
    --8<-- "examples/java/snippets/src/main/java/tools/LongRunningFunctionExample.java:full_code"
    ```


??? "Python 완전한 예시: 파일 처리 시뮬레이션"

    ```py
    --8<-- "examples/python/snippets/tools/function-tools/human_in_the_loop.py"
    ```

#### 이 예시의 주요 측면

* **`LongRunningFunctionTool`**: 제공된 method/function을 래핑합니다. Framework는 생성된 업데이트와 최종 반환 값을 순차적인 FunctionResponse로 전송하는 것을 처리합니다.

* **Agent instruction**: LLM이 Tool을 사용하고 사용자 업데이트를 위한 들어오는 FunctionResponse 스트림(진행 상황 vs 완료)을 이해하도록 지시합니다.

* **최종 반환**: Function은 최종 결과 dictionary를 반환하며, 이는 완료를 나타내기 위해 결론적인 FunctionResponse에서 전송됩니다.

## Agent-as-a-Tool {#agent-tool}

이 강력한 기능을 통해 시스템 내의 다른 agent의 기능을 Tool로 호출하여 활용할 수 있습니다. Agent-as-a-Tool을 통해 다른 agent를 호출하여 특정 작업을 수행할 수 있으며, 효과적으로 **책임을 위임**할 수 있습니다. 이는 개념적으로 다른 agent를 호출하고 agent의 응답을 function의 반환 값으로 사용하는 Python function을 만드는 것과 유사합니다.

### Sub-agent와의 주요 차이점

Agent-as-a-Tool과 Sub-Agent를 구분하는 것이 중요합니다.

* **Agent-as-a-Tool:** Agent A가 Agent B를 Tool로 호출할 때(Agent-as-a-Tool 사용), Agent B의 답변이 Agent A에게 **전달됩니다**. 그러면 Agent A가 답변을 요약하고 사용자에게 응답을 생성합니다. Agent A는 제어를 유지하고 향후 사용자 입력을 계속 처리합니다.  

* **Sub-agent:** Agent A가 Agent B를 sub-agent로 호출할 때, 사용자에게 답변하는 책임이 완전히 **Agent B로 이전됩니다**. Agent A는 효과적으로 루프에서 제외됩니다. 모든 후속 사용자 입력은 Agent B가 답변합니다.

### 사용법

Agent를 Tool로 사용하려면 AgentTool 클래스로 agent를 래핑하세요.

=== "Python"

    ```py
    tools=[AgentTool(agent=agent_b)]
    ```

=== "Java"

    ```java
    AgentTool.create(agent)
    ```

### 사용자 정의

`AgentTool` 클래스는 동작을 사용자 정의하기 위해 다음 속성을 제공합니다:

* **skip\_summarization: bool:** True로 설정하면 framework가 Tool agent의 응답에 대한 **LLM 기반 요약을 건너뜁니다**. Tool의 응답이 이미 잘 형식화되어 있고 추가 처리가 필요하지 않을 때 유용할 수 있습니다.

??? "예시"

    === "Python"

        ```py
        --8<-- "examples/python/snippets/tools/function-tools/summarizer.py"
        ```
  
    === "Java"

        ```java
        --8<-- "examples/java/snippets/src/main/java/tools/AgentToolCustomization.java:full_code"
        ```

### 작동 방식

1. `main_agent`가 긴 텍스트를 받으면, instruction이 긴 텍스트에 대해 'summarize' Tool을 사용하라고 지시합니다.  
2. Framework는 'summarize'를 `summary_agent`를 래핑하는 `AgentTool`로 인식합니다.  
3. 뒤에서 `main_agent`는 긴 텍스트를 입력으로 하여 `summary_agent`를 호출합니다.  
4. `summary_agent`는 instruction에 따라 텍스트를 처리하고 요약을 생성합니다.  
5. **`summary_agent`의 응답이 `main_agent`에게 전달됩니다.**  
6. `main_agent`는 요약을 가져와서 사용자에게 최종 응답을 공식화할 수 있습니다(예: "텍스트의 요약은 다음과 같습니다: ...")