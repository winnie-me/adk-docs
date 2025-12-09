# Rewind sessions for agents

<div class="language-support-tag">
  <span class="lst-supported">Supported in ADK</span><span class="lst-python">Python v1.17.0</span>
</div>

## 요약

ADK session Rewind 기능은 session을 이전 request state로 되돌려 실수를 취소하거나, 대안 경로를 탐색하거나, 알려진 좋은 지점에서 프로세스를 재시작할 수 있게 해줍니다.
이 기능은 특정 invocation ID를 지정하여 해당 request와 그 이후의 모든 request를 취소합니다.
Rewind는 session-level state와 artifacts만 복원하며, app-level이나 user-level의 global resources는 복원하지 않습니다.
또한 external dependencies는 관리하지 않으며, atomic transaction을 보장하지 않으므로 active session을 rewind하거나 rewind 중에 session artifacts를 동시에 조작하는 것을 피해야 합니다.

## Session Rewind하기

Session을 rewind할 때, 취소하고 싶은 user request 또는 ***invocation***을 지정하면 시스템이 해당 request와 그 이후의 모든 request를 취소합니다.
예를 들어, 세 개의 request (A, B, C)가 있고 request A의 state로 돌아가고 싶다면, B를 지정하여 request B와 C의 변경사항을 취소합니다.
다음 코드 스니펫과 같이 ***Runner*** 인스턴스의 rewind method를 사용하여 user, session, invocation id를 지정하여 session을 rewind합니다:

```python
# Create runner
runner = InMemoryRunner(
    agent=agent.root_agent,
    app_name=APP_NAME,
)

# Create a session
session = await runner.session_service.create_session(
    app_name=APP_NAME, user_id=USER_ID
)
# call agent with wrapper function "call_agent_async()"
await call_agent_async(
    runner, USER_ID, session.id, "set state color to red"
)
# ... more agent calls ...
events_list = await call_agent_async(
    runner, USER_ID, session.id, "update state color to blue"
)

# get invocation id
rewind_invocation_id=events_list[1].invocation_id

# rewind invocations (state color: red)
await runner.rewind_async(
    user_id=USER_ID,
    session_id=session.id,
    rewind_before_invocation_id=rewind_invocation_id,
)
```

***rewind*** method를 호출하면, 지정한 ***invocation id***의 request *이전* 상태로 ADK가 관리하는 모든 session-level resources가 복원됩니다.
그러나 app-level이나 user-level state 및 artifacts와 같은 global resources는 복원되지 않습니다.
agent session rewind의 완전한 예제는
[rewind_session](https://github.com/google/adk-python/tree/main/contributing/samples/rewind_session)
샘플 코드를 참조하세요.
Rewind 기능의 제한사항에 대한 자세한 내용은 [제한사항](#limitations)을 참조하세요.

## 동작 원리

Rewind 기능은 invocation id로 지정된 rewind point *이전*의 상태로 session의 state와 artifacts를 복원하는 특별한 ***rewind*** request를 생성합니다.
이 접근 방식은 rewind된 request를 포함한 모든 request가 나중에 디버깅, 분석 또는 감사를 위해 로그에 보존된다는 것을 의미합니다.
Rewind 후, 시스템은 AI model에 대한 다음 request를 준비할 때 rewind된 request를 무시합니다.
이 동작은 agent가 사용하는 AI model이 rewind point부터 다음 request까지의 모든 상호작용을 효과적으로 잊어버린다는 것을 의미합니다.

## 제한사항 {#limitations}

Rewind 기능은 agent workflow에서 사용할 때 알아야 할 몇 가지 제한사항이 있습니다:

* **Global agent resources:** App-level과 user-level state 및 artifacts는 rewind 기능에 의해 복원되지 *않습니다*.
  Session-level state와 artifacts만 복원됩니다.
* **External dependencies:** Rewind 기능은 external dependencies를 관리하지 않습니다.
  Agent의 tool이 external systems와 상호작용하는 경우, 해당 systems를 이전 상태로 복원하는 것은 사용자의 책임입니다.
* **Atomicity:** State 업데이트, artifact 업데이트, event persistence는 단일 atomic transaction으로 수행되지 않습니다.
  따라서 불일치를 방지하기 위해 active session을 rewind하거나 rewind 중에 session artifacts를 동시에 조작하는 것을 피해야 합니다.
