# OpenTelemetry SDK Trace 모듈 (`__init__.py`) - 클래스 및 함수 역할 정리

## 📋 개요

이 파일은 OpenTelemetry Python SDK의 추적(tracing) 기능을 구현하는 핵심 모듈입니다.
Span의 ***생명주기(lifecycle)***와 ***처리(processing)***를 담당합니다.

---

## 🔑 핵심 클래스

### 1. `SpanProcessor` (92-140줄)

**역할:** Span의 시작(start)과 종료(end) 시점에 호출되는 hook 인터페이스

```python
class SpanProcessor:
    """Span의 start와 end 메서드 호출 시 hook을 제공하는 인터페이스
    
    SpanProcessor는 TracerProvider.add_span_processor()를 통해 등록되며,
    등록된 순서대로 호출됩니다.
    """
    
    def on_start(self, span, parent_context):
        """Span이 시작될 때 호출됨
        
        Args:
            span: 방금 시작된 Span 객체 (아직 실행 중, 수정 가능)
            parent_context: 이 Span의 부모 컨텍스트
        
        주의:
            - 동기적으로 호출되므로 blocking하거나 예외를 던지면 안됨
            - Span은 아직 시작 단계이므로 일부 정보가 아직 없을 수 있음
        """
        pass
    
    def on_end(self, span: ReadableSpan):
        """Span이 종료될 때 호출됨
        
        Args:
            span: 방금 종료된 ReadableSpan 객체 (읽기 전용, 수정 불가능)
        
        주의:
            - 동기적으로 호출되므로 blocking하거나 예외를 던지면 안됨
            - 이 시점에서 Span은 이미 종료되어 ReadableSpan (읽기 전용)
            - 모든 Span 정보가 완성된 상태
            - Span을 직접 수정할 수는 없지만, Span Exporter를 통해 추가 정보 전달 가능
        """
        pass
    
    def shutdown(self):
        """TracerProvider가 종료될 때 호출됨"""
        pass
    
    def force_flush(self, timeout_millis):
        """아직 export되지 않은 모든 종료된 Span을 export 요청
        
        Returns:
            timeout 내에 export 완료하면 True, 아니면 False
        """
        pass
```

**커스터마이징 방법:**
- `SpanProcessor`를 상속하여 `on_start()` 또는 `on_end()`를 override
- Span의 라이프사이클 이벤트를 감지하여 원하는 작업 수행 가능
- 예: Langfuse에 LLM 호출 정보 전달, span 정보 보강 등

---

### 2. `SynchronousMultiSpanProcessor` (144-205줄)

**역할:** 여러 `SpanProcessor`를 순차적으로(동기적으로) 실행하는 구현체

```python
class SynchronousMultiSpanProcessor(SpanProcessor):
    """여러 SpanProcessor를 순차적으로 실행하는 구현체
    
    등록된 순서대로 SpanProcessor들을 호출합니다.
    """
    
    def __init__(self):
        self._span_processors = ()  # tuple로 저장 (불변성 보장)
        self._lock = threading.Lock()  # thread-safe
    
    def add_span_processor(self, span_processor):
        """SpanProcessor 추가"""
        # 락을 사용하여 thread-safe하게 추가
    
    def on_start(self, span, parent_context):
        """등록된 모든 SpanProcessor의 on_start를 순차 호출"""
        for sp in self._span_processors:
            sp.on_start(span, parent_context=parent_context)
    
    def on_end(self, span):
        """등록된 모든 SpanProcessor의 on_end를 순차 호출"""
        for sp in self._span_processors:
            sp.on_end(span)
```

**특징:**
- 순차 실행: 한 SpanProcessor가 끝나야 다음 호출
- 안전성: 예외 발생 시에도 다음 processor는 계속 실행
- 기본 구현: `TracerProvider`의 기본 `active_span_processor`

---

### 3. `ConcurrentMultiSpanProcessor` (208-291줄)

**역할:** 여러 `SpanProcessor`를 병렬로 실행하는 구현체

```python
class ConcurrentMultiSpanProcessor(SpanProcessor):
    """여러 SpanProcessor를 병렬 LOT 로 실행하는 구현체
    
    ThreadPoolExecutor를 사용하여 여러 SpanProcessor를 동시에 실행합니다.
    """
    
    def __init__(self, num_threads=2):
        self._span_processors = ()
        self._executor = ThreadPoolExecutor(max_workers=num_threads)
    
    def on_start(self, span, parent_context):
        """등록된 모든 SpanProcessor의 on_start를 병렬 호출"""
        # executor.submit()으로 각 processor를 병렬 실행
```

**특징:**
- 병렬 실행: 여러 SpanProcessor를 동시에 실행
- 성능: 여러 exporter를 사용할 때 유용
- 비용: 스레드 풀 사용으로 오버헤드 증가

---

### 4. `ReadableSpan` (369-565줄)

**역할:** Span의 읽기 전용(read-only) 뷰를 제공하는 클래스

```python
class ReadableSpan:
    """Span의 읽기 전용 접근을 제공하는 클래스
    
    사용자가 직접 생성하면 안 되며, Tracer를 통해 자동으로 생성됩니다.
    Span이 종료된 후 SpanProcessor.on_end()에 전달되는 형태입니다.
    """
    
    @property
    def name(self) -> str:
        """Span의 이름"""
        return self._name
    
    @property
    def attributes(self) -> Mapping:
        """Span의 속성 (읽기 전용)"""
        return MappingProxyType(self._attributes or {})
    
    @property
    def events(self) -> Sequence[Event]:
        """Span에 기록된 이벤트들"""
        return tuple(event for event in self._events)
    
    @property
    def start_time(self) -> Optional[int]:
        """Span 시작 시각 (나노초)"""
        return self._start_time
    
    @property
    def end_time(self) -> Optional[int]:
        """Span 종료 시각 (나노초)"""
        return self._end_time
    
    def is_recording(self) -> bool:
        """Span이 아직 기록 중인지 (end_time이 None이면 True)"""
        return self._end_time is None
```

**특징:**
- 읽기 전용: Span의 수정 불가능한 snapshot
- 완성된 정보: 모든 Span 데이터가 포함됨
- `SpanProcessor.on_end()`에 전달됨

---

### 5. `Span` (736-1043줄)

**역할:** 실제 Span 구현체 (실행 중인 Span, 수정 가능)

```python
class Span(trace_api.Span, ReadableSpan):
    staircase"""Span 구현체 - 실행 중인 Span을 나타냄
    
    사용자는 직접 생성하지 않고 Tracer를 통해 생성해야 합니다.
    """
    
    def __init__(self, name, context, span_processor, ...):
        """Span 초기화
        
        Args:
            name: 이 Span이 나타내는 작업의 이름
            span_processor: 이 Span의 시작/종료를 처리할 SpanProcessor
            limits: Span의 제한사항 (속성 개수, 이벤트 개수 등)
        """
        self._span_processor = span_processor  # SpanProcessor 참조
        self._attributes = BoundedAttributes(...)  # 제한된 속성 컨테이너
        self._events = BoundedList(...)  # 제한된 이벤트 리스트
        self._links = BoundedList(...)  # 제한된 링크 리스트
    
    def start(self, start_time, parent_context):
        """Span 시작
        
        - start_time 기록
        - SpanProcessor.on_start() 호출
        """
        self._start_time = start_time or time_ns()
        self._span_processor.on_start(self, parent_context=parent_context)
    
    def end(self, end_time):
        """Span 종료
        
        - end_time 기록
        - SpanProcessor.on_end() 호출 (ReadableSpan 전달)
        """
        self._end_time = end_time or time_ns()
        self._span_processor.on_end(self._readable_span())  # ReadableSpan으로 변환
    
    def set_attribute(self, key, value):
        """Span 실행 중에 속성 추가 (종료 후에는 불가능)"""
        if self._end_time is not None:
            logger.warning("Setting attribute on ended span.")
            return
        self._attributes[key] = value
    
    def add_event(self, name, attributes, timestamp):
        """Span 실행 중에 이벤트 추가"""
        # ...
```

**특징:**
- 수정 가능: 실행 중에 속성, 이벤트, 링크 추가 가능
- 제한사항: `BoundedAttributes`, `BoundedList`로 제한
- 종료 후: `ReadableSpan`으로 변환되어 `SpanProcessor.on_end()`에 전달

---

### 6. `Tracer` No. 1053-1181줄)

**역할:** Span을 생성하는 팩토리 클래스

```python
class Tracer(trace_api.Tracer):
    """Span을 생성하는 팩토리 클래스"""
    
    def __init__(self, sampler, resource, span_processor, ...):
        """Tracer 초기화
        
        Args:
            sampler: Span을 샘플링할지 결정하는 Sampler
            span_processor: 생성된 Span의 시작/종료를 처리할 SpanProcessor
            id_generator: Trace ID와 Span ID를 생성하는 생성기
        """
        self.span_processor = span_processor
        self.sampler = sampler
        self.id_generator = id_generator
    
    def start_span(self, name, context, ...):
        """새로운 Span 생성
        
        과정:
        1. 부모 Span 컨텍스트 확인
        2. Trace ID 결정 (부모가 있으면 부모의 Trace ID 사용)
        3. Sampler가 샘플링 결정
        4. Span 생성 (샘플링된 경우) 또는 NoOpSpan (샘플링 안 된 경우)
        5. span.start() 호출 → SpanProcessor.on_start() 호출
        
        Returns:
            Span 또는 NoOpSpan
        """
        # ...
        span = _Span(...)
        span.start(start_time=start_time, parent_context=context)
        return span
    
    def start_as_current_span(self, name, ...):
        """현재 컨텍스트에 Span 생성하고 활성화
        
        Context Manager로 사용:
        with tracer.start_as_current_span("operation") as span:
            # span이 현재 활성 span
            span.set_attribute("key", "value")
        """
        span = self.start_span(...)
        with trace_api.use_span(span) as span:
            yield span
```

**특징:**
- Span 생성:要在생성과 생명주기 관리
- 샘플링: Sampler를 통해 일부 Span만 기록
- 컨텍스트 관리: 현재 활성 Span 추적

---

### 7. `TracerProvider` (1184-1305줄)

**역할:** Tracer를 생성하고 관리하는 최상위 클래스

```python
class TracerProvider(trace_api.TracerProvider):
    """Tracer를 생성하고 관리하는 최상위 클래스
    
    OpenTelemetry 추적 시스템의 진입점입니다.
    """
    
    def __init__(self, sampler, resource, active_span_processor, ...):
        """TracerProvider 초기화
        
        Args:
            active_span_processor: Span의 시작/종료를 처리할 SpanProcessor
                                   (SynchronousMultiSpanProcessor 또는 ConcurrentMultiSpanProcessor)
            sampler: Span 샘플링 전략
            resource: 텔레메트리 생성자 정보
        """
        self._active_span_processor = active_span_processor or SynchronousMultiSpanProcessor()
        self.sampler = sampler or sampling._get_from_env_or_default()
    
    def get_tracer(self, instrumenting_module_name, ...):
        """Tracer 생성 및 반환
        
        Args:
            instrumenting_module_name: 계측하는 모듈 이름 (예: "gcp.vertex.agent")
        
        Returns:
            Tracer 인스턴스
        """
        return Tracer(
            self.sampler,
            self.resource,
            self._active_span_processor,  # 모든 Tracer가 같은 SpanProcessor 공유
            ...
        )
    
    def add_span_processor(self, span_processor: SpanProcessor):
        """새로운 SpanProcessor 등록
        
        등록된 순서대로 SpanProcessor가 호출됩니다.
        
        예:
            provider.add_span_processor(CustomSpanProcessor())
            provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
        """
        self._active_span_processor.add_span_processor(span_processor)
    
    def shutdown(self):
        """모든 SpanProcessor 종료"""
        self._active_span_processor.shutdown()
    
    def force_flush(self, timeout_millis):
        """모든 SpanProcessor에 flush 요청"""
        return self._active_span_processor.force_flush(timeout_millis)
```

**특징:**
- 중앙 관리: 모든 Tracer와 SpanProcessor 통합 관리
- SpanProcessor 등록: `add_span_processor()`로 커스텀 processor 추가
- 생명주기: `shutdown()`, `force_flush()` 제공

---

## 🔄 Span 라이프사이클 흐름

```
1. TracerProvider.get_tracer("module") 
   → Tracer 생성

2. Tracer.start_span("operation")
   → Span 생성 (아직 시작 전)

3. Span.start()
   → SpanProcessor.on_start(span) 호출 ✅
   → Span 시작 시간 기록

4. [Span 실행 중]
   → span.set_attribute(...)
   → span.add_event(...)

5. Span.end()
   → Span 종료 시간 기록
   → SpanProcessor.on_end(ReadableSpan) 호출 ✅ ← 커스터마이징 지점!
   → Span을 ReadableSpan으로 변환 (읽기 전용)

6. SpanProcessor.on_end() 내에서
   → Span 정보 읽기
   → Span Exporter에 전달
   → 추가 로깅/모니터링
```

---

## 💡 SpanProcessor 상속의 실제 의미

### Q: "Span 로깅의 라이프사이클을 커스터마이징한다"는 의미가 맞나요?

**A: 맞습니다!** 하지만 더 정확하게는:

1. ✅ **Span의 시작/종료 시점에 원하는 작업 수행**
   - `on_start()`: Span 시작 시 속성 추가, 로깅 등
   - `on_end()`: Span 종료 시 정보 분석, 다른 시스템에 전달 등

2. ✅ **Span 정보를 읽어서 처리**
   - ReadableSpan의 모든 정보 접근 가능
   - Span 속성, 이벤트, 시작/종료 시간 등

3. ⚠️ **Span 자체를 직접 수정할 수는 없음**
   - `on_end()`에서 받는 `ReadableSpan`은 읽기 전용
   - 하지만 Span Exporter를 통해 최종 export 정보를 보강 가능

4. ✅ **Span 기반으로 추가 작업 수행**
   - Langfuse 같은 외부 시스템에 정보 전달
   - 로깅, 모니터링, 알림 등

### 실제 예시 (Gemini Live API)

```python
class LangfuseCustomSpanProcessor(SpanProcessor):
    def on_end(self, span: ReadableSpan):
        """Span이 종료될 때 LLM 호출 정보를 Langfuse에 전달"""
        if span.name == 'call_llm':
            # Span 정보 읽기
            attrs = dict(span.attributes)
            
            # Span에는 LLM 정보가 없을 수 있음 (Gemini Live API)
            # 하지만 여기서 추가 정보를 다른 시스템에 전달 가능
            langfuse_client.record(
                model=attrs.get('gen_ai.request.model', 'gemini-live'),
                # ...
            )
```

**결론:** SpanProcessor 상속은 "Span 라이프사이클 이벤트에 반응하여 원하는 작업을 수행"하는 것!


