# Agent 평가의 필요성

## 요약

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="This feature is currently available for Python. Java support is planned/ coming soon."}

**Agent 평가의 중요성:**
LLM agent는 확률적 특성으로 인해 전통적인 "pass/fail" 테스트로는 충분하지 않습니다. 대신 최종 출력과 agent의 trajectory(해결 과정) 모두에 대한 정성적 평가가 필요합니다.

**평가 대상:**
1. **Trajectory 및 도구 사용 평가:** agent가 해결책에 도달하기 위해 취하는 단계, 도구 선택, 전략, 접근 방식의 효율성 분석
2. **최종 응답 평가:** agent의 최종 출력의 품질, 관련성, 정확성 평가

**ADK의 두 가지 평가 방법:**
- **Test 파일 방식:** 단일 세션을 나타내는 개별 테스트 파일 (단위 테스트용)
- **Evalset 파일 방식:** 복잡한 다중 턴 대화를 시뮬레이션하는 전용 데이터셋 (통합 테스트용)

**평가 실행 방법:**
1. **웹 UI (`adk web`):** 대화형 웹 인터페이스를 통한 평가
2. **프로그래밍 방식 (`pytest`):** 테스트 파이프라인에 통합
3. **CLI (`adk eval`):** 명령줄에서 직접 평가 실행

**주요 평가 메트릭:**
- `tool_trajectory_avg_score`: 도구 사용 trajectory의 정확성 (기본값: 1.0)
- `response_match_score`: 최종 응답의 유사성 (기본값: 0.8, ROUGE 메트릭 사용)

**활용 사례:**
- 프로토타입에서 프로덕션 준비 AI agent로 발전
- agent의 의사결정 과정과 추론 프로세스 이해
- 실시간 배포에서 agent 동작 모니터링

---

![python_only](https://img.shields.io/badge/Currently_supported_in-Python-blue){ title="This feature is currently available for Python. Java support is planned/ coming soon."}

In traditional software development, unit tests and integration tests provide confidence that code functions as expected and remains stable through changes. These tests provide a clear "pass/fail" signal, guiding further development. However, LLM agents introduce a level of variability that makes traditional testing approaches insufficient.

모델의 확률적 특성으로 인해, 결정론적인 "pass/fail" 어설션은 agent 성능 평가에 종종 적합하지 않습니다. 대신 최종 출력과 agent의 trajectory(해결책에 도달하기 위해 취한 단계의 순서) 모두에 대한 정성적 평가가 필요합니다. 이는 agent의 의사결정 품질, 추론 과정, 최종 결과를 평가하는 것을 포함합니다.

이것은 설정하기 위해 많은 추가 작업처럼 보일 수 있지만, 평가 자동화에 대한 투자는 빠르게 보상을 받습니다. 프로토타입을 넘어서 진행하려는 경우, 이는 강력히 권장되는 모범 사례입니다.

![intro_components.png](../assets/evaluate_agent.png)

## Agent 평가 준비

Agent 평가를 자동화하기 전에, 명확한 목표와 성공 기준을 정의하세요:

* **성공 정의:** agent에게 성공적인 결과란 무엇인가?  
* **중요한 작업 식별:** agent가 반드시 수행해야 하는 필수 작업은 무엇인가?  
* **관련 메트릭 선택:** 성능을 측정하기 위해 추적할 메트릭은 무엇인가?

이러한 고려사항은 평가 시나리오 생성에 안내하고 실제 배포에서 agent 동작의 효과적인 모니터링을 가능하게 합니다.

## 무엇을 평가할까?

프로토타입과 프로덕션 준비 AI agent 사이의 격차를 해소하기 위해, 견고하고 자동화된 평가 프레임워크가 필수적입니다. 생성 모델 평가와 달리, 여기서는 주로 최종 출력에 초점을 맞추는 반면, agent 평가는 의사결정 과정에 대한 더 깊은 이해를 요구합니다. Agent 평가는 두 가지 구성요소로 나눌 수 있습니다:

1. **Trajectory 및 도구 사용 평가:** agent가 해결책에 도달하기 위해 취하는 단계를 분석하며, 도구 선택, 전략, 접근 방식의 효율성을 포함합니다.  
2. **최종 응답 평가:** agent의 최종 출력의 품질, 관련성, 정확성을 평가합니다.

Trajectory는 agent가 사용자에게 반환하기 전에 취한 단계의 목록일 뿐입니다. 우리는 이를 agent가 취했을 것으로 예상하는 단계 목록과 비교할 수 있습니다.

### Trajectory 및 도구 사용 평가

사용자에게 응답하기 전에, agent는 일반적으로 일련의 액션을 수행하는데, 이를 'trajectory'라고 부릅니다. 용어를 명확히 하기 위해 사용자 입력을 세션 히스토리와 비교하거나, 정책 문서를 조회하거나, 지식 베이스를 검색하거나, 티켓을 저장하기 위해 API를 호출할 수 있습니다. 이를 액션의 'trajectory'라고 부릅니다. Agent의 성능을 평가하려면 실제 trajectory를 예상되거나 이상적인 것과 비교해야 합니다. 이 비교는 agent의 프로세스에서 오류와 비효율성을 드러낼 수 있습니다. 예상 trajectory는 ground truth를 나타냅니다 -- agent가 취해야 할 것으로 예상하는 단계 목록입니다.

예를 들어:

```python
# Trajectory 평가는 다음을 비교합니다
expected_steps = ["determine_intent", "use_tool", "review_results", "report_generation"]
actual_steps = ["determine_intent", "use_tool", "review_results", "report_generation"]
```

여러 ground-truth 기반 trajectory 평가가 존재합니다:

1. **정확한 일치:** 이상적인 trajectory와 완벽한 일치를 요구합니다.  
2. **순서대로 일치:** 올바른 순서로 올바른 액션을 요구하며, 추가 액션을 허용합니다.  
3. **순서 무관 일치:** 어떤 순서로든 올바른 액션을 요구하며, 추가 액션을 허용합니다.  
4. **정밀도:** 예측된 액션의 관련성/정확성을 측정합니다.  
5. **재현율:** 예측에서 얼마나 많은 필수 액션이 캡처되는지 측정합니다.  
6. **단일 도구 사용:** 특정 액션의 포함을 확인합니다.

올바른 평가 메트릭을 선택하는 것은 agent의 특정 요구사항과 목표에 따라 달라집니다. 예를 들어, 고위험 시나리오에서는 정확한 일치가 중요할 수 있지만, 더 유연한 상황에서는 순서대로 일치 또는 순서 무관 일치가 충분할 수 있습니다.

## ADK에서 평가가 작동하는 방식

ADK는 사전 정의된 데이터셋과 평가 기준에 대해 agent 성능을 평가하는 두 가지 방법을 제공합니다. 개념적으로는 유사하지만, 처리할 수 있는 데이터 양이 다르며, 이는 일반적으로 각각의 적절한 사용 사례를 결정합니다.

### 첫 번째 접근법: Test 파일 사용

이 접근법은 각각 단일하고 간단한 agent-모델 상호작용(세션)을 나타내는 개별 테스트 파일을 생성하는 것을 포함합니다. 활발한 agent 개발 중에 가장 효과적이며, 단위 테스트의 한 형태로 작동합니다. 이러한 테스트는 빠른 실행을 위해 설계되었으며 간단한 세션 복잡성에 집중해야 합니다. 각 테스트 파일은 단일 세션을 포함하며, 이는 여러 턴으로 구성될 수 있습니다. 턴은 사용자와 agent 간의 단일 상호작용을 나타냅니다. 각 턴은 다음을 포함합니다:

-   `User Content`: 사용자가 발행한 쿼리.
-   `Expected Intermediate Tool Use Trajectory`: 사용자 쿼리에 올바르게 응답하기 위해 agent가 수행할 것으로 예상하는 도구 호출.
-   `Expected Intermediate Agent Responses`: 최종 답변을 생성하기 위해 이동하면서 agent(또는 하위 agent)가 생성하는 자연어 응답입니다. 이러한 자연어 응답은 일반적으로 다중 agent 시스템의 산물로, 루트 agent가 목표를 달성하기 위해 하위 agent에 의존하는 경우입니다. 이러한 중간 응답은 최종 사용자에게 관심이 있을 수도 없을 수도 있지만, 시스템의 개발자/소유자에게는 agent가 최종 응답을 생성하기 위해 올바른 경로를 거쳤다는 확신을 제공하므로 매우 중요합니다.
-   `Final Response`: agent로부터 예상되는 최종 응답.

파일에 `evaluation.test.json`과 같은 어떤 이름이든 부여할 수 있습니다. 프레임워크는 `.test.json` 접미사만 확인하며, 파일명의 앞부분은 제약이 없습니다. 테스트 파일은 공식 Pydantic 데이터 모델에 의해 지원됩니다. 두 가지 주요 스키마 파일은
[Eval Set](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_set.py)과
[Eval Case](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_case.py)입니다.
다음은 몇 가지 예시가 포함된 테스트 파일입니다:

*(참고: 설명 목적으로 주석이 포함되어 있으며, JSON이 유효하려면 제거해야 합니다.)*

```json
# 이 문서를 읽기 쉽게 만들기 위해 일부 필드가 제거되었습니다.
{
  "eval_set_id": "home_automation_agent_light_on_off_set",
  "name": "",
  "description": "이것은 Agent의 `x` 동작을 단위 테스트하는 데 사용되는 eval set입니다",
  "eval_cases": [
    {
      "eval_id": "eval_case_id",
      "conversation": [
        {
          "invocation_id": "b7982664-0ab6-47cc-ab13-326656afdf75", # 호출에 대한 고유 식별자.
          "user_content": { # 이 호출에서 사용자가 제공한 콘텐츠. 이것이 쿼리입니다.
            "parts": [
              {
                "text": "침실에서 device_2를 끄세요."
              }
            ],
            "role": "user"
          },
          "final_response": { # 벤치마크의 참조 역할을 하는 agent의 최종 응답.
            "parts": [
              {
                "text": "device_2 상태를 off로 설정했습니다."
              }
            ],
            "role": "model"
          },
          "intermediate_data": {
            "tool_uses": [ # 시간 순서대로 도구 사용 trajectory.
              {
                "args": {
                  "location": "Bedroom",
                  "device_id": "device_2",
                  "status": "OFF"
                },
                "name": "set_device_info"
              }
            ],
            "intermediate_responses": [] # 중간 하위 agent 응답.
          },
        }
      ],
      "session_input": { # 초기 세션 입력.
        "app_name": "home_automation_agent",
        "user_id": "test_user",
        "state": {}
      },
    }
  ],
}
```

테스트 파일은 폴더로 구성할 수 있습니다. 선택적으로 폴더에는 평가 기준을 지정하는 `test_config.json` 파일도 포함할 수 있습니다.

#### Pydantic 스키마로 지원되지 않는 테스트 파일을 마이그레이션하는 방법은?

참고: 테스트 파일이 [EvalSet](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_set.py) 스키마 파일을 준수하지 않는 경우, 이 섹션이 관련이 있습니다.

기존 `*.test.json` 파일을 Pydantic 지원 스키마로 마이그레이션하려면 `AgentEvaluator.migrate_eval_data_to_new_schema`를 사용하세요.

이 유틸리티는 현재 테스트 데이터 파일과 선택적 초기 세션 파일을 가져와서 새 형식으로 직렬화된 데이터가 포함된 단일 출력 JSON 파일을 생성합니다. 새 스키마가 더 응집력이 있으므로, 기존 테스트 데이터 파일과 초기 세션 파일 모두 무시(또는 제거)할 수 있습니다.

### 두 번째 접근법: Evalset 파일 사용

Evalset 접근법은 agent-모델 상호작용을 평가하기 위해 "evalset"이라는 전용 데이터셋을 활용합니다. 테스트 파일과 유사하게, evalset은 예시 상호작용을 포함합니다. 그러나 evalset은 여러 개의 잠재적으로 긴 세션을 포함할 수 있어 복잡한 다중 턴 대화를 시뮬레이션하는 데 이상적입니다. 복잡한 세션을 표현할 수 있는 능력으로 인해, evalset은 통합 테스트에 적합합니다. 이러한 테스트는 더 광범위한 특성으로 인해 일반적으로 단위 테스트보다 덜 자주 실행됩니다.

Evalset 파일은 각각 고유한 세션을 나타내는 여러 "eval"을 포함합니다. 각 eval은 하나 이상의 "턴"으로 구성되며, 여기에는 사용자 쿼리, 예상 도구 사용, 예상 중간 agent 응답, 참조 응답이 포함됩니다. 이러한 필드는 테스트 파일 접근법에서와 동일한 의미를 가집니다. 각 eval은 고유한 이름으로 식별됩니다. 또한 각 eval은 관련된 초기 세션 상태를 포함합니다.

Evalset을 수동으로 생성하는 것은 복잡할 수 있으므로, 관련 세션을 캡처하고 쉽게 evalset 내의 eval로 변환하는 데 도움이 되는 UI 도구가 제공됩니다. 아래에서 평가를 위한 웹 UI 사용에 대해 자세히 알아보세요. 다음은 두 개의 세션을 포함하는 예시 evalset입니다. Eval set 파일은 공식 Pydantic 데이터 모델에 의해 지원됩니다. 두 가지 주요 스키마 파일은
[Eval Set](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_set.py)과
[Eval Case](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_case.py)입니다.

!!! warning
    이 evalset 평가 방법은 유료 서비스인 [Vertex Gen AI Evaluation Service API](https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/evaluation) 사용이 필요합니다.

*(참고: 설명 목적으로 주석이 포함되어 있으며, JSON이 유효하려면 제거해야 합니다.)*

```json
# 이 문서를 읽기 쉽게 만들기 위해 일부 필드가 제거되었습니다.
{
  "eval_set_id": "eval_set_example_with_multiple_sessions",
  "name": "여러 세션이 있는 Eval set",
  "description": "이 eval set은 eval set이 하나 이상의 세션을 가질 수 있다는 것을 보여주는 예시입니다.",
  "eval_cases": [
    {
      "eval_id": "session_01",
      "conversation": [
        {
          "invocation_id": "e-0067f6c4-ac27-4f24-81d7-3ab994c28768",
          "user_content": {
            "parts": [
              {
                "text": "무엇을 할 수 있나요?"
              }
            ],
            "role": "user"
          },
          "final_response": {
            "parts": [
              {
                "text": "다양한 크기의 주사위를 굴리고 숫자가 소수인지 확인할 수 있습니다."
              }
            ],
            "role": null
          },
          "intermediate_data": {
            "tool_uses": [],
            "intermediate_responses": []
          },
        },
      ],
      "session_input": {
        "app_name": "hello_world",
        "user_id": "user",
        "state": {}
      },
    },
    {
      "eval_id": "session_02",
      "conversation": [
        {
          "invocation_id": "e-92d34c6d-0a1b-452a-ba90-33af2838647a",
          "user_content": {
            "parts": [
              {
                "text": "19면 주사위를 굴려주세요"
              }
            ],
            "role": "user"
          },
          "final_response": {
            "parts": [
              {
                "text": "17이 나왔습니다."
              }
            ],
            "role": null
          },
          "intermediate_data": {
            "tool_uses": [],
            "intermediate_responses": []
          },
        },
        {
          "invocation_id": "e-bf8549a1-2a61-4ecc-a4ee-4efbbf25a8ea",
          "user_content": {
            "parts": [
              {
                "text": "10면 주사위를 두 번 굴리고 9가 소수인지 확인해주세요"
              }
            ],
            "role": "user"
          },
          "final_response": {
            "parts": [
              {
                "text": "주사위에서 4와 7이 나왔고, 9는 소수가 아닙니다.\n"
              }
            ],
            "role": null
          },
          "intermediate_data": {
            "tool_uses": [
              {
                "id": "adk-1a3f5a01-1782-4530-949f-07cf53fc6f05",
                "args": {
                  "sides": 10
                },
                "name": "roll_die"
              },
              {
                "id": "adk-52fc3269-caaf-41c3-833d-511e454c7058",
                "args": {
                  "sides": 10
                },
                "name": "roll_die"
              },
              {
                "id": "adk-5274768e-9ec5-4915-b6cf-f5d7f0387056",
                "args": {
                  "nums": [
                    9
                  ]
                },
                "name": "check_prime"
              }
            ],
            "intermediate_responses": [
              [
                "data_processing_agent",
                [
                  {
                    "text": "10면 주사위를 두 번 굴렸습니다. 첫 번째는 5, 두 번째는 3이 나왔습니다.\n"
                  }
                ]
              ]
            ]
          },
        }
      ],
      "session_input": {
        "app_name": "hello_world",
        "user_id": "user",
        "state": {}
      },
    }
  ],
}
```

#### Pydantic 스키마로 지원되지 않는 eval set 파일을 마이그레이션하는 방법은?

참고: eval set 파일이 [EvalSet](https://github.com/google/adk-python/blob/main/src/google/adk/evaluation/eval_set.py) 스키마 파일을 준수하지 않는 경우, 이 섹션이 관련이 있습니다.

eval set 데이터를 누가 유지 관리하는지에 따라 두 가지 경로가 있습니다:

1.  **ADK UI에서 유지 관리되는 Eval set 데이터** ADK UI를 사용하여 Eval set 데이터를 유지 관리하는 경우 *추가 작업이 필요하지 않습니다*.

2.  **Eval set 데이터가 수동으로 개발되고 유지 관리되며 ADK eval CLI에서 사용됨** 마이그레이션 도구가 개발 중이며, 그때까지 ADK eval CLI 명령어는 이전 형식의 데이터를 계속 지원합니다.

### 평가 기준

평가 기준은 evalset에 대해 agent의 성능이 어떻게 측정되는지를 정의합니다. 다음 메트릭이 지원됩니다:

* `tool_trajectory_avg_score`: 이 메트릭은 평가 중 agent의 실제 도구 사용을 `expected_tool_use` 필드에 정의된 예상 도구 사용과 비교합니다. 각 일치하는 도구 사용 단계는 점수 1을 받고, 불일치는 점수 0을 받습니다. 최종 점수는 이러한 일치의 평균으로, 도구 사용 trajectory의 정확성을 나타냅니다.  
* `response_match_score`: 이 메트릭은 agent의 최종 자연어 응답을 `reference` 필드에 저장된 예상 최종 응답과 비교합니다. 두 응답 간의 유사성을 계산하기 위해 [ROUGE](https://en.wikipedia.org/wiki/ROUGE_\(metric\)) 메트릭을 사용합니다.

평가 기준이 제공되지 않으면 다음 기본 구성이 사용됩니다:

* `tool_trajectory_avg_score`: 기본값 1.0으로, 도구 사용 trajectory에서 100% 일치를 요구합니다.  
* `response_match_score`: 기본값 0.8로, agent의 자연어 응답에서 작은 오차 범위를 허용합니다.

다음은 사용자 정의 평가 기준을 지정하는 `test_config.json` 파일의 예시입니다:

```json
{
  "criteria": {
    "tool_trajectory_avg_score": 1.0,
    "response_match_score": 0.8
  }
}
```

## ADK로 평가 실행하는 방법

개발자로서 다음과 같은 방법으로 ADK를 사용하여 agent를 평가할 수 있습니다:

1. **웹 기반 UI (`adk web`):** 웹 기반 인터페이스를 통해 agent를 대화형으로 평가합니다.  
2. **프로그래밍 방식 (`pytest`)**: `pytest`와 테스트 파일을 사용하여 테스트 파이프라인에 평가를 통합합니다.  
3. **명령줄 인터페이스 (`adk eval`)**: 명령줄에서 직접 기존 평가 세트 파일에 대해 평가를 실행합니다.

### 1. `adk web` - 웹 UI를 통해 평가 실행

웹 UI는 agent를 대화형으로 평가하고, 평가 데이터셋을 생성하며, agent 동작을 자세히 검사할 수 있는 대화형 방법을 제공합니다.

#### 1단계: 테스트 케이스 생성 및 저장

1. `adk web <path_to_your_agents_folder>`를 실행하여 웹 서버를 시작하세요.
2. 웹 인터페이스에서 agent를 선택하고 상호작용하여 세션을 생성하세요.
3. 인터페이스 오른쪽의 **Eval** 탭으로 이동하세요.
4. 새 eval set을 생성하거나 기존 것을 선택하세요.
5. **"Add current session"**을 클릭하여 대화를 새로운 평가 케이스로 저장하세요.

#### 2단계: 테스트 케이스 보기 및 편집

케이스가 저장되면, 목록에서 ID를 클릭하여 검사할 수 있습니다. 변경하려면 **Edit current eval case** 아이콘(연필)을 클릭하세요. 이 대화형 뷰를 통해 다음을 할 수 있습니다:

* **수정**: 테스트 시나리오를 개선하기 위해 agent 텍스트 응답을 수정합니다.
* **삭제**: 대화에서 개별 agent 메시지를 삭제합니다.
* **삭제**: 더 이상 필요하지 않은 경우 전체 평가 케이스를 삭제합니다.

![adk-eval-case.gif](../assets/adk-eval-case.gif)

#### 3단계: 사용자 정의 메트릭으로 평가 실행

1. evalset에서 하나 이상의 테스트 케이스를 선택하세요.
2. **Run Evaluation**을 클릭하세요. **EVALUATION METRIC** 대화상자가 나타납니다.
3. 대화상자에서 슬라이더를 사용하여 다음의 임계값을 구성하세요:
    * **Tool trajectory avg score**
    * **Response match score**
4. **Start**를 클릭하여 사용자 정의 기준을 사용하여 평가를 실행하세요. 평가 히스토리는 각 실행에 사용된 메트릭을 기록합니다.

![adk-eval-config.gif](../assets/adk-eval-config.gif)

#### 4단계: 결과 분석

실행이 완료된 후, 결과를 분석할 수 있습니다:

* **실행 실패 분석**: **Pass** 또는 **Fail** 결과를 클릭하세요. 실패의 경우, `Fail` 레이블 위에 마우스를 올리면 **실제 vs 예상 출력**의 나란히 비교와 실패를 일으킨 점수를 볼 수 있습니다.

### Trace View로 디버깅

ADK 웹 UI에는 agent 동작을 디버깅하기 위한 강력한 **Trace** 탭이 포함되어 있습니다. 이 기능은 평가 중에만 사용할 수 있는 것이 아니라 모든 agent 세션에서 사용할 수 있습니다.

**Trace** 탭은 agent의 실행 흐름을 검사하는 상세하고 대화형 방법을 제공합니다. 추적은 사용자 메시지별로 자동으로 그룹화되어 이벤트 체인을 쉽게 따라갈 수 있습니다.

각 추적 행은 대화형입니다:

* 추적 행 위에 **마우스를 올리면** 채팅 창에서 해당 메시지가 강조표시됩니다.
* 추적 행을 **클릭하면** 네 개의 탭이 있는 상세 검사 패널이 열립니다:
    * **Event**: 원시 이벤트 데이터.
    * **Request**: 모델에 전송된 요청.
    * **Response**: 모델로부터 받은 응답.
    * **Graph**: 도구 호출과 agent 로직 흐름의 시각적 표현.

![adk-trace1.gif](../assets/adk-trace1.gif)
![adk-trace2.gif](../assets/adk-trace2.gif)

추적 뷰의 파란색 행은 해당 상호작용에서 이벤트가 생성되었음을 나타냅니다. 이러한 파란색 행을 클릭하면 하단 이벤트 세부사항 패널이 열려 agent의 실행 흐름에 대한 더 깊은 통찰을 제공합니다.

### 2. `pytest` - 프로그래밍 방식으로 테스트 실행

**`pytest`**를 사용하여 통합 테스트의 일부로 테스트 파일을 실행할 수도 있습니다.

#### 예시 명령어

```shell
pytest tests/integration/
```

#### 예시 테스트 코드

다음은 단일 테스트 파일을 실행하는 `pytest` 테스트 케이스의 예시입니다:

```py
from google.adk.evaluation.agent_evaluator import AgentEvaluator
import pytest

@pytest.mark.asyncio
async def test_with_single_test_file():
    """세션 파일을 통해 agent의 기본 능력을 테스트합니다."""
    await AgentEvaluator.evaluate(
        agent_module="home_automation_agent",
        eval_dataset_file_path_or_dir="tests/integration/fixture/home_automation_agent/simple_test.test.json",
    )
```

이 접근법을 통해 agent 평가를 CI/CD 파이프라인이나 더 큰 테스트 스위트에 통합할 수 있습니다. 테스트에 대한 초기 세션 상태를 지정하려면 세션 세부사항을 파일에 저장하고 이를 `AgentEvaluator.evaluate` 메서드에 전달할 수 있습니다.

### 3. `adk eval` - CLI를 통해 평가 실행

명령줄 인터페이스(CLI)를 통해 eval set 파일의 평가를 실행할 수도 있습니다. 이는 UI에서 실행되는 것과 동일한 평가를 실행하지만, 자동화에 도움이 됩니다. 즉, 이 명령어를 정기적인 빌드 생성 및 검증 프로세스의 일부로 추가할 수 있습니다.

다음은 명령어입니다:

```shell
adk eval \
    <AGENT_MODULE_FILE_PATH> \
    <EVAL_SET_FILE_PATH> \
    [--config_file_path=<PATH_TO_TEST_JSON_CONFIG_FILE>] \
    [--print_detailed_results]
```

예를 들어:

```shell
adk eval \
    samples_for_testing/hello_world \
    samples_for_testing/hello_world/hello_world_eval_set_001.evalset.json
```

각 명령줄 인수에 대한 세부사항은 다음과 같습니다:

* `AGENT_MODULE_FILE_PATH`: "agent"라는 이름의 모듈을 포함하는 `__init__.py` 파일의 경로입니다. "agent" 모듈은 `root_agent`를 포함합니다.  
* `EVAL_SET_FILE_PATH`: 평가 파일(들)의 경로입니다. 하나 이상의 eval set 파일 경로를 지정할 수 있습니다. 각 파일에 대해 모든 eval이 기본적으로 실행됩니다. eval set에서 특정 eval만 실행하려면 먼저 eval 이름의 쉼표로 구분된 목록을 생성한 다음 콜론 `:`으로 구분하여 eval set 파일 이름에 접미사로 추가하세요.
* 예를 들어: `sample_eval_set_file.json:eval_1,eval_2,eval_3`  
  `이것은 sample_eval_set_file.json에서 eval_1, eval_2, eval_3만 실행합니다`  
* `CONFIG_FILE_PATH`: 구성 파일의 경로입니다.  
* `PRINT_DETAILED_RESULTS`: 콘솔에 상세한 결과를 출력합니다.
