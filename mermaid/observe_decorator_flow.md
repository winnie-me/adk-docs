# @observe 데코레이터 동작 흐름

## 1. 데코레이터 적용 및 라우팅 흐름

```mermaid
flowchart TD
    A["@observe 데코레이터 적용"] --> B{함수 타입 확인}
    B -->|asyncio.iscoroutinefunction| C["_async_observe()"]
    B -->|일반 함수| D["_sync_observe()"]
    
    C --> E{AsyncGenerator 반환?}
    D --> F{Generator 반환?}
    
    E -->|Yes| G["_wrap_async_generator_result()"]
    E -->|No| H["일반 async 함수 처리"]
    
    F -->|Yes| I["_wrap_sync_generator_result()"]
    F -->|No| J["일반 sync 함수 처리"]
    
    style A fill:#e1f5ff
    style C fill:#fff4e1
    style D fill:#fff4e1
    style G fill:#ffe1f5
    style I fill:#ffe1f5
```

## 2. AsyncGenerator 처리 상세 흐름

```mermaid
sequenceDiagram
    participant ADK as ADK Tool Caller
    participant Wrapper as @observe Wrapper
    participant Langfuse as Langfuse Client
    participant Func as delegate_to_supervisor
    participant Generator as AsyncGenerator
    
    ADK->>Wrapper: 호출 (args, kwargs)
    Wrapper->>Langfuse: start_as_current_observation()
    Langfuse-->>Wrapper: context_manager (end_on_exit=False)
    
    Wrapper->>Wrapper: context_manager.__enter__()
    Wrapper->>Func: await func(*args, **kwargs)
    
    Note over Func: AsyncGenerator 반환
    Func-->>Wrapper: AsyncGenerator 객체
    
    Wrapper->>Wrapper: inspect.isasyncgen(result) == True
    Wrapper->>Wrapper: _wrap_async_generator_result()
    
    loop Generator Iteration
        ADK->>Generator: async for item in generator
        Generator->>Func: yield item
        Func-->>Generator: item
        Generator-->>ADK: item
        Generator->>Wrapper: items.append(item)
    end
    
    ADK->>Generator: Generator 종료
    Generator->>Wrapper: finally 블록 실행
    Wrapper->>Langfuse: update(output=items)
    Wrapper->>Langfuse: end()
    Wrapper->>Wrapper: context_manager.__exit__()
```

## 3. _async_observe 내부 처리 로직

```mermaid
flowchart TD
    Start["async_wrapper 호출"] --> Extract["kwargs에서 langfuse_* 파라미터 추출"]
    Extract --> CreateContext["TraceContext 생성"]
    CreateContext --> GetInput["capture_input이면 input 추출"]
    GetInput --> GetClient["get_client() 호출"]
    GetClient --> StartObserve["start_as_current_observation()<br/>end_on_exit=False"]
    
    StartObserve --> ContextManager["context_manager 생성"]
    ContextManager --> ExecuteFunc["await func(*args, **kwargs)"]
    
    ExecuteFunc --> CheckResult{결과 타입 확인}
    
    CheckResult -->|inspect.isgenerator| SyncGen["_wrap_sync_generator_result()"]
    CheckResult -->|inspect.isasyncgen| AsyncGen["_wrap_async_generator_result()"]
    CheckResult -->|일반 값| Normal["langfuse_span.update(output=result)"]
    
    SyncGen --> EndSpan["span.end()"]
    AsyncGen --> EndSpan
    Normal --> EndSpan
    
    EndSpan --> Return["결과 반환"]
    
    style Start fill:#e1f5ff
    style ExecuteFunc fill:#fff4e1
    style AsyncGen fill:#ffe1f5
    style EndSpan fill:#e1ffe1
```

## 4. _wrap_async_generator_result 상세 처리

```mermaid
flowchart TD
    Start["_wrap_async_generator_result()"] --> Init["items = []"]
    Init --> Loop["async for item in generator"]
    
    Loop --> Yield["yield item<br/>(원본 generator에서 전달)"]
    Yield --> Append["items.append(item)"]
    Append --> Loop
    
    Loop -->|Generator 종료| Finally["finally 블록"]
    Finally --> Transform{transform_to_string<br/>제공됨?}
    
    Transform -->|Yes| Custom["output = transform_to_string(items)"]
    Transform -->|No| CheckStr{모든 item이<br/>str 타입?}
    
    CheckStr -->|Yes| Join["output = ''.join(items)"]
    CheckStr -->|No| List["output = items (리스트)"]
    
    Custom --> Update["langfuse_span.update(output=output)"]
    Join --> Update
    List --> Update
    
    Update --> End["langfuse_span.end()"]
    End --> Return["AsyncGenerator 반환"]
    
    style Start fill:#e1f5ff
    style Loop fill:#fff4e1
    style Update fill:#ffe1f5
    style End fill:#e1ffe1
```

## 5. AsyncGenerator[str, None] 처리 검증

### 코드 분석

```python
# observe.py line 305-312
if inspect.isasyncgen(result):
    is_return_type_generator = True
    return self._wrap_async_generator_result(
        langfuse_span_or_generation,
        result,
        transform_to_string,
    )
```

### 검증 결과

✅ **정상 동작합니다!**

**이유:**
1. `inspect.isasyncgen()`은 `AsyncGenerator` 타입을 정확히 감지합니다
2. `_wrap_async_generator_result()`는 모든 `AsyncGenerator`를 처리합니다
3. `str` 타입의 item들이면 자동으로 `''.join(items)`로 결합합니다
4. Generator가 완료되면 `finally` 블록에서 자동으로 `span.end()`를 호출합니다

### 실제 동작 예시

```python
@observe
async def delegate_to_supervisor(...) -> AsyncGenerator[str, None]:
    yield "첫 번째 결과"
    yield "두 번째 결과"
    # Generator 종료 시 자동으로 span.end() 호출
```

**처리 과정:**
1. `@observe`가 함수를 래핑
2. `AsyncGenerator` 반환 감지
3. `_wrap_async_generator_result()`로 래핑
4. 각 `yield`된 item을 수집
5. Generator 종료 시 `output = "첫 번째 결과두 번째 결과"`로 업데이트
6. `span.end()` 자동 호출

## 6. 데코레이터 체이닝 문제 (현재 이슈)

```mermaid
flowchart TD
    A["@observe"] --> B["@prompt_docstring"]
    B --> C["delegate_to_supervisor"]
    
    C --> D["함수 실행"]
    
    D --> E{데코레이터 순서}
    
    E -->|@observe 먼저| F["observe가 prompt_docstring<br/>래핑된 함수를 래핑"]
    E -->|@prompt_docstring 먼저| G["prompt_docstring이<br/>원본 함수를 래핑"]
    
    F --> H["문제: observe가<br/>docstring 변경을<br/>인식 못할 수 있음"]
    G --> I["observe가 변경된<br/>docstring을 래핑"]
    
    style H fill:#ffcccc
    style I fill:#ccffcc
```

### 권장 순서

```python
@prompt_docstring("tools/delegate_to_supervisor", ignore_error=False)
@observe  # prompt_docstring 다음에 적용
async def delegate_to_supervisor(...):
    ...
```

**이유:**
- `@prompt_docstring`이 먼저 docstring을 변경
- `@observe`가 변경된 함수를 래핑
- 두 데코레이터 모두 정상 동작

## 7. 전체 실행 타임라인

```mermaid
gantt
    title @observe 데코레이터 실행 타임라인 (AsyncGenerator)
    dateFormat X
    axisFormat %L ms
    
    section 데코레이터 적용
    함수 래핑           :0, 1
    타입 확인           :1, 1
    
    section 함수 실행
    Langfuse span 생성  :2, 2
    함수 호출           :4, 5
    Generator 반환      :9, 1
    
    section Generator 처리
    Item 1 yield       :10, 2
    Item 2 yield       :12, 2
    Item N yield       :14, 2
    
    section 완료 처리
    Items 수집         :16, 1
    Output 업데이트     :17, 1
    Span 종료          :18, 1
```

## 결론

1. ✅ `AsyncGenerator[str, None]` 반환 함수는 **정상 동작**합니다
2. ✅ `@observe`는 AsyncGenerator를 자동으로 감지하고 래핑합니다
3. ⚠️ 데코레이터 순서가 중요합니다: `@prompt_docstring` → `@observe` 순서 권장
4. ✅ Generator가 완료되면 자동으로 `span.end()`가 호출됩니다

