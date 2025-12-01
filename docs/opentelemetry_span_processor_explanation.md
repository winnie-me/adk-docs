# OpenTelemetry SpanProcessor 상속 및 Span 라이프사이클 커스터마이징

## SpanProcessor를 상속하여 재정의하는 의미

### 1. Span 로깅의 라이프사이클 커스터마이징 - 맞습니다!

**SpanProcessor를 상속한다는 것은 span의 라이프사이클에 훅(hook)을 걸어서 커스터마이징한다는 의미입니다.**

### 2. Span 라이프사이클

```
Span 생성 → start() → [실행 중] → end() → SpanProcessor.on_end() → Export
                    ↑                        ↑
              SpanProcessor.on_start()    커스터마이징 지점
```

### 3. SpanProcessor의 역할

```python
class SpanProcessor:
    """Span의 시작(start)과 종료(end) 시점에 호출되는 hook 인터페이스"""
    
    def on_start(self, span, parent_context):
        """Span이 시작될 때 호출됨
        - span에 속성 추가 가능
        - span 이름 변경 가능
        - 하지만 span은 아직 종료되지 않았으므로 완전한 정보가 없을 수 있음
        """
        pass
    
    def on_end(self, span: ReadableSpan):
        """Span이 종료될 때 호출됨
        - span의 모든 정보가 완성된 상태 (ReadableSpan)
        - span에 최종 속성 추가 가능
        - span을 외부로 export하기 전에 정보를 보강할 수 있음
        - 이 시점에서 span은 이미 종료되어 수정 불가능 (읽기 전용)
        """
        pass
```

### 4. 실제 사용 예시 (Gemini Live API)

**문제:** Gemini Live API에서 `trace_call_llm()`이 호출되지 않아 span에 LLM 정보가 없음

**해결:** SpanProcessor를 상속하여 `on_end()`에서 정보 보강

```python
class LangfuseCustomSpanProcessor(SpanProcessor):
    def on_end(self, span: ReadableSpan):
        """span이 종료될 때 호출되어 LLM 정보를 추가"""
        if span.name == 'call_llm':
            # span은 이미 종료되어 ReadableSpan (읽기 전용)
            # 하지만 우리가 할 수 있는 것:
            # 1. span의 속성을 읽어서 분석
            # 2. 다른 시스템에 정보 전달
            # 3. 로깅/모니터링
            # 4. span exporter에 추가 정보 전달
            
            # 주의: ReadableSpan은 수정 불가능
            # 따라서 span 자체는 수정할 수 없지만,
            # Span Exporter를 통해 전달되는 정보를 보강할 수 있음
            pass
```

### 5. 핵심 포인트

#### ✅ 가능한 것:
- Span의 라이프사이클 이벤트 감지 (start/end)
- Span 정보 읽기 및 분석
- Span 기반으로 다른 시스템에 정보 전달
- 로깅/모니터링 시스템과 통합

#### ❌ 제한사항:
- `on_end()`에서 받는 `ReadableSpan`은 읽기 전용
- Span 자체를 직접 수정할 수 없음
- 하지만 Span Exporter를 통해 최종 export되는 정보를 보강할 수 있음

### 6. 실제 구현 패턴

#### 패턴 1: Span Exporter를 함께 사용

```python
class CustomSpanProcessor(SpanProcessor):
    def __init__(self, exporter):
        self.exporter = exporter
    
    def on_end(self, span: ReadableSpan):
        # span 정보를 읽어서 exporter에 전달하기 전에 처리
        enriched_span = self._enrich(span)
        self.exporter.export([enriched_span])
```

#### 패턴 2: Span 속성을 SpanProcessor에서 읽어서 처리

```python
class LangfuseCustomSpanProcessor(SpanProcessor):
    def on_end(self, span: ReadableSpan):
        if span.name == 'call_llm':
            # span의 속성을 읽어서
            attrs = dict(span.attributes)
            
            # Langfuse API에 직접 정보 전달
            langfuse_client.record_llm_call(
                model=attrs.get('gen_ai.request.model'),
                # ...
            )
```

### 7. Span 라이프사이클 커스터마이징의 실제 의미

**"Span 로깅의 라이프사이클을 커스터마이징한다"는 것은:**

1. ✅ **Span의 시작/종료 시점에 원하는 작업을 수행**할 수 있다
2. ✅ **Span의 정보를 읽어서 다른 시스템에 전달**할 수 있다
3. ✅ **Span 기반으로 추가적인 로깅/모니터링**을 할 수 있다
4. ⚠️ **Span 자체를 직접 수정할 수는 없지만**, Span Exporter를 통해 최종 결과를 보강할 수 있다

### 8. ADK에서의 활용

ADK에서는:
- `tracer.start_as_current_span('call_llm')` → Span 생성
- Span 실행 중...
- `span.end()` → Span 종료
- **이때 `SpanProcessor.on_end()`가 호출됨** ← 여기서 커스터마이징 가능!

따라서 Gemini Live API에서 `trace_call_llm()`이 호출되지 않아도:
- Span은 생성되고 종료됨
- `SpanProcessor.on_end()`에서 span을 감지하여 Langfuse에 필요한 정보를 추가로 전달할 수 있음


