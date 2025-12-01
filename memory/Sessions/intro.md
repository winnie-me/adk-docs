# Sessions

## 요약

이 문서는 Context Engineering의 기초 요소인 Session에 대해 설명합니다. Session은 단일 연속 대화에 대한 즉각적인 대화 기록과 working memory를 캡슐화합니다. 각 session은 특정 사용자에 연결된 자체 포함된 기록으로, agent가 context를 유지하고 단일 대화 범위 내에서 일관된 응답을 제공할 수 있게 합니다. Session은 두 가지 핵심 구성 요소를 포함합니다: 시간순 기록(events)과 agent의 working memory(state). Events는 대화의 구성 요소로, user input, agent response, tool call, tool output 등이 있습니다. Session은 또한 state를 포함할 수 있으며, 이는 현재 대화와 관련된 임시 구조화된 데이터를 보유합니다. 프로덕션 환경에서는 stateless이므로, 대화 기록을 영구 저장소에 저장하여 연속적인 사용자 경험을 유지해야 합니다.

---

Context Engineering의 기초 요소는 session입니다. 이것은 단일 연속 대화에 대한 즉각적인 대화 기록과 working memory를 캡슐화합니다. 각 session은 특정 사용자에 연결된 자체 포함된 기록입니다. Session은 agent가 context를 유지하고 단일 대화 범위 내에서 일관된 응답을 제공할 수 있게 합니다. 사용자는 여러 sessions를 가질 수 있지만, 각각은 특정 상호작용의 고유하고 분리된 로그로 작동합니다. 모든 session은 두 가지 핵심 구성 요소를 포함합니다: 시간순 기록(events)과 agent의 working memory(state).

Events는 대화의 구성 요소입니다. 일반적인 유형의 events는 다음과 같습니다: user input(사용자로부터의 메시지(텍스트, 오디오, 이미지 등)), agent response(사용자에 대한 agent의 답변), tool call(외부 tool이나 API를 사용하기로 한 agent의 결정), 또는 tool output(tool call에서 반환된 데이터로, agent가 추론을 계속하는 데 사용).

대화 기록을 넘어서, Session은 종종 state—구조화된 "working memory" 또는 스크래치패드—를 포함합니다. 이것은 쇼핑 카트에 어떤 항목이 있는지와 같이 현재 대화와 관련된 임시 구조화된 데이터를 보유합니다.

대화가 진행됨에 따라, agent는 session에 추가 events를 추가합니다. 또한, agent의 로직을 기반으로 state를 변경할 수 있습니다.

Events의 구조는 Gemini API에 전달되는 Content 객체 목록과 유사합니다. 여기서 role과 parts를 가진 각 항목은 대화에서 한 턴—또는 하나의 Event—을 나타냅니다.

Snippet 1: Example multi-turn call to Gemini

```py
contents = [ 
 { 
 "role": "user", 
 "parts": [ {"text": "What is the capital of France?"} ] 
 }, { 
 "role": "model", 
 "parts": [ {"text": "The capital of France is Paris."} ] 
 } 
] 
response = client.models.generate_content( 
 model="gemini-2.5-flash", 
 contents=contents 
)
```

프로덕션 agent의 실행 환경은 일반적으로 stateless입니다. 즉, 요청이 완료된 후 정보를 유지하지 않습니다. 결과적으로, 연속적인 사용자 경험을 유지하기 위해 대화 기록을 영구 저장소에 저장해야 합니다. In-memory 저장소는 개발에 적합하지만, 프로덕션 애플리케이션은 sessions를 안정적으로 저장하고 관리하기 위해 견고한 데이터베이스를 활용해야 합니다. 예를 들어, Agent Engine Sessions와 같은 관리형 솔루션에 대화 기록을 저장할 수 있습니다.
