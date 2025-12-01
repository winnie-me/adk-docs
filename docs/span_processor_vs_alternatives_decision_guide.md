# SpanProcessor 상속 vs 대안 - 결정 가이드

## 📋 개요

Span에 정보를 추가하거나 수정해야 할 때, 여러 방법이 있습니다. 이 문서는 각 방법의 **장단점**과 **사용 시나리오**를 비교하여 적절한 방법을 선택할 수 있도록 돕습니다.

---

## 🔄 방법별 비교

### 1. SpanProcessor 상속

#### ✅ 장점
- **모든 Span에 자동 적용**: 등록만 하면 모든 Span에 자동으로 적용됨
- **관찰성 레이어 분리**: 비즈니스 로직과 완전히 분리된 관찰성 코드
- **전역 적용 가능**: 애플리케이션 전체에 일관되게 적용
- **Span 완료 시점 활용**: Span이 완전히 완료된 후 처리 가능 (모든 정보 확보)
- **재사용성**: 한 번 작성하면 모든 agent에 적용

#### ❌ 단점
- **복잡도 높음**: 클래스 상속, 구현 필요
- **ReadableSpan 제약**: `on_end()`에서 받는 Span은 읽기 전용 (직접 수정 불가)
- **디버깅 어려움**: 전역 적용되어 문제 발생 시 추적 어려울 수 있음
- **테스트 복잡**: 전체 TracerProvider 설정 필요
- **과도한 공학(Over-engineering)**: 간단한 경우에는 오버킬

#### 📝 사용 시나리오
```
✅ 사용해야 할 때:
  - 모든 Span에 일관된 정보 추가가 필요
  - 애플리케이션 전역에 관찰성 로직 적용 필요
  - Span 완료 후에만 가능한 작업 (예: 전체 실행 시간 기반 분류)
  - 여러 agent에 동일한 로직 적용 필요
  - 관찰성 시스템 통합 (Langfuse, DataDog 등)
  - Span 자체를 수정할 수 없는 상황 (ReadableSpan)
  
❌ 피해야 할 때:
  - 특정 agent에만 적용
  - Span 실행 중에 정보 추가 가능한 경우
  - 간단한 속성 몇 개 추가
  큰 수정 없이 해결 가능한 snippet 수준의 변경
```

---

### 2. Callback 사용 (`before_model_callback`, `after_model_callback`)

#### ✅ 장점
- **간단함**: 함수만 정의하면 됨
- **Agent별 적용**: 특정 agent에만 적용 가능
- **실행 중 접근**: Span이 실행 중이라 수정 가능
- **컨텍스트 접근**: `CallbackContext`로 session state, agent 정보 접근
- **테스트 쉬움**: 단순 함수 테스트
- **명시적**: Agent 정의 시 명확하게 보임

#### ❌ 단점
- **Agent마다 등록 필요**: 여러 agent에 적용하려면 각각 등록
- **비즈니스 로직과 혼재 가능**: Agent 정의에 관찰성 코드 포함
- **타이밍 제약**: LLM 호출 시점에만 호출 (다른 span에는 적용 안 됨)
- **Scope 제한**: LLM 호출 관련 span에만 적용 가능

#### 📝 사용 시나리오
```
✅ 사용해야 할 때:
  - 특정 agent의 LLM 호출에만 정보 추가
  - LLM 요청/응답 기반으로 속성 추가
  - Session state나 agent 정보 활용
  - 간단한 속성 추가 (몇 줄로 해결)
  - LLM 호출 전후에 비즈니스 로직과 관찰성을 함께 처리
  
❌ 피해야 할 때:
  - 모든 Span에 적용 필요
  - Tool 호출 span에도 적용 필요
  - Agent 실행 span에도 적용 필요
  - 전역 관찰성 정책 필요
```

#### 💡 예시 코드
```python
def my_after_model_callback(callback_context, llm_response):
    span = trace.get_current_span()
    if span and span.is_recording():
        # Span 실행 중이라 수정 가능
        span.set_attribute("my.custom才算", "value")
        span.set_attribute("agent.name", callback_context.agent.name)
    return None

agent = Agent(
    name="my_agent",
    model="gemini-2.0-flash",
    after_model_callback=my_after_model_callback  # 간단!
)
```

---

### 3. 직접 `span.set_attribute()` 사용

#### ✅ 장점
- **가장 간단**: 필요한 곳에서 바로 호출
- **즉시 적용**: Span 실행 중에 바로 반영
- **유연성**: 어디서든 호출 가능
- **명확함**: 코드에서 직접적으로 보임

#### ❌ 단점
- **코드 분산**: 여러 곳에 산재 가능
- **일관성 어려움**: 수동으로 관리해야 함
- **누락 가능**: 일부 Span에 적용 안 될 수 있음
- **비즈니스 로직과 혼재**: 관찰성 코드가 비즈니스 코드에 섞임

#### 📝 사용 시나리오
```
✅ 사용해야 할 때:
  - 특정 위치에서만 필요
  - 디버깅 목적
  - 프로토타입/실험 단계
  - 일회성 정보 추가
  
❌ 피해야 할 때:
  - 일관된 정책 필요
  - 여러 곳에서 동일한 작업
  - 프로덕션 코드
```

---

### 4. Span Exporter 커스터마이징

#### ✅ 장점
- **Export 전 최종 처리**: Span을 외부로 보내기 전 마지막 수정 기회
- **일관성**: 모든 Span이 같은 exporter를 거침
- **표준 방식**: OpenTelemetry의 표준 패턴

#### ❌ 단점
- **복잡도**: Exporter 구현/상속 필요
- **Span 수정 불가**: Span은 이미 완료된 상태
- **성능 영향**: Export 경로에서 처리되므로 성능 영향 가능

#### 📝 사용 시나리오
```
✅ 사용해야 할 때:
  - Export 전 데이터 변환/필터링 필요
  - 여러 시스템에 다른 형식으로 export
  - PII 제거, 데이터 마스킹
  
❌ 피해야 할 때:
  - Span 자체에 정보 추가
  - 간단한 속성 추가
```

---

### 5. Plugin 사용

#### ✅ 장점
- **재사용성**: Plugin으로 패키징하여 재사용
- **관심사 분리**: Plugin 시스템을 통한 관리
- **여러 기능 통합**: 관찰성 외 다른 기능과 함께 제공 가능

#### ❌ 단점
- **구조 필요**: Plugin 구조 설계 필요
- **복잡도**: 간단한 경우에는 과함
- **학습곡선**: Plugin 시스템 이해 필요

#### 📝 사용 시나리오
```
✅ 사용해야 할 때:
  - 재사용 가능한 관찰성 기능
  - 여러 기능을 통합한 패키지
  - 오픈소스/공유 목적
  
❌ 피해야 할 때:
  - 간단한 수정
  - 프로젝트 내부용
```

---

## 🎯 decision tree (결정 트리)

```
Span에 정보 추가가 필요한가?
│
├─ 전역(모든 Span)에 적용 필요?
│  │
│  ├─ YES → SpanProcessor 상속 고려
│  │        ├─ Span 완료 후에만 가능? → SpanProcessor.on_end()
│  │        └─ Span 실행 중 가능? → Callback도 고려
│  │
│  └─ NO → 특정 agent/LLM 호출에만?
│           │
│           ├─ YES → Callback 사용 ✅ (가장 간단)
│           │
│           └─ 특정 위치에만?
│              └─ 직접 span.set_attribute() ✅ (간단)
│
└─ Export 전 변환 필요?
   └─ Span Exporter 커스터마이징
```

---

## 📊 Trade-off 비교표

| 기준 | SpanProcessor | Callback | 직접 set_attribute | Span Exporter |
|------|---------------|----------|-------------------|---------------|
| **복잡도** | 높음 ⭐⭐⭐ | 낮음 ⭐ | 매우 낮음 ⭐ | 높음 ⭐⭐⭐ |
| **적용 범위** | 전역 | Agent별 | 위치별 | 전역 |
| **코드 분리** | 완전 분리 ✅ | 부분 분리 | 혼재 ❌ | 완전 분리 ✅ |
| **재사용성** | 높음 ✅ | 중간 | 낮음 | 높음 ✅ |
| **테스트** | 어려움 | 쉬움 ✅ | 매우 쉬움 ✅ | 중간 |
| **Span 수정** | 읽기 전용 | 가능 ✅ | 가능 ✅ | 읽기 전용 |
| **타이밍** | 완료 후 | 실행 중 ✅ | 실행 중 ✅ | Export 시 |
| **유지보수** | 어려움 | 쉬움 ✅ | 어려움 ❌ | 중간 |
| **명시성** | 낮음 | 높음 ✅ | 매우 높음 ✅ | Mom  중간 |

---

## 💡 실제 사례 분석

### 사례 1: Gemini Live API의 LLM 정보 추가

**요구사항**: Gemini Live API에서 `trace_call_llm()`이 호출되지 않아 span에 LLM 정보가 없음

**선택 방법**: **SpanProcessor 상속** ✅

**이유**:
- ✅ 모든 LLM 호출 span에 일관되게 적용 필요
- ✅ Span 완료 후에만 정보 확인 가능 (ReadableSpan)
- ✅ 전역 관찰성 정책
- ✅ 여러 agent에 자동 적용

**대안 검토**:
- ❌ Primitive: 특정 agent만 가능, 모든 agent에 적용하려면 각각 등록 필요
- ❌ 직접 set_attribute: 어디서 호출해야 할지 불명확 (Live API 경로)
- ❌ Span Exporter: Span 정보를 읽어서 처리하지만 수정 불가

---

### 사례 2: 특정 agent의 LLM 호출에 사용자 ID 추가

**요구사항**: 특정 agent의 LLM 호출 span에 사용자 ID 추가

**선택 방법**: **Callback 사용** ✅

**이유**:
- ✅ 특정 agent에만 적용
- ✅ 간단한 구현 (함수 몇 줄)
- ✅ Agent 정의 시 명확히 보임
- ✅ Session state 접근 가능

**코드**:
```python
def add_user_id_callback(callback_context, llm_request):
    span = trace.get_current_span()
    if span and span.is_recording():
        span.set_attribute("user.id", callback_context.state.get("user_id"))
    return None

agent = Agent(
    name="user_agent",
    model="gemini-2.0-flash",
    before_model_callback=add_user_id_callback
)
```

**대안 검토**:
- ❌ SpanProcessor: 과도한 공학 (특정 agent만 적용)
- ✅ Callback: 적절한 수준의 복잡도

---

### 사례 3: 디버깅용 특정 위치에서 속성 추가

**요구사항**: 특정 함수에서 디버깅용 정보 추가

**선택 방법**: **직접 `span.set_attribute()`** ✅

**이유**:
- ✅ 특정 위치에만 필요
- ✅ 가장 간단
- ✅ 명확함

**코드**:
```python
def my_function():
    span = trace.get_current_span()
    if span and span.is_recording():
        span.set_attribute("debug.step", "processing")
    # ... 실제 로직
```

---

## 🎯 결론 및 권장사항

### 1. **간단함 우선 원칙**

```
간단한 수정으로 해결 가능 → Callback 또는 직접 set_attribute
복잡한 전역 정책 필요 → SpanProcessor 상속
```

### 2. **적용 범위 기준**

```
전역 적용 필요 → SpanProcessor
특정 agent/LLM 호출 → Callback
특정 위치 → 직접 set_attribute
```

### 3. **복잡도 vs 기능 트레이드오프**

- **낮은 복잡도 + 간단한 기능**: Callback ✅
- **중간 복잡도 + 전역 기능**: SpanProcessor
- **매우 낮은 복잡도 + 일회성**: 직접 set_attribute ✅

### 4. **최종 체크리스트**

SpanProcessor를 상속해야 할지 결정하기 전:

- [ ] 모든 Span에 적용해야 하나?
- [ ] 여러 agent에 자동 적용이 필요한가?
- [ ] Span 완료 후에만 처리 가능한가?
- [ ] 전역 관찰성 정책인가?
- [ ] 간단한 Callback으로 해결 불가능한가?

**모두 YES이면 SpanProcessor 고려**, 아니면 **Callback부터 시도**

---

## 📚 추가 고려사항

### 성능 영향

- **SpanProcessor**: 모든 Span에 대해 호출되므로 성능 영향 가능 (최적화 중요)
- **Callback**: LLM 호출 시에만 호출 (영향 적음)
- **직접 set_attribute**: 필요 시에만 호출 (영향 거의 없음)

### 유지보수성

- **SpanProcessor**: 전역 적용되므로 변경 시 영향 범위 큼
- **Callback**: Agent별로 관리 가능, 유지보수 쉬움
- **직접 set_attribute**: 코드 분산으로 추적 어려울 수 있음

### 테스트 용이성

- **SpanProcessor**: 전체 TracerProvider 설정 필요
- **Callback**: 단순 함수 테스트
- **직접 set_attribute**: 단위 테스트 쉬움


