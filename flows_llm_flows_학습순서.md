# flows/llm_flows/ 디렉토리 학습 순서 및 핵심 개념

## 📚 추천 학습 순서

### 1단계: 기초 인터페이스 이해
**1. `_base_llm_processor.py`** ⭐ 필수
- **핵심 개념**: 프로세서 패턴의 추상 인터페이스
- **이해 포인트**:
  - `BaseLlmRequestProcessor`: LLM 요청 **전처리** 담당 (요청 수정 가능)
  - `BaseLlmResponseProcessor`: LLM 응답 **후처리** 담당 (응답 분석/변형)
  - 모든 프로세서는 이 인터페이스를 구현
  - `AsyncGenerator[Event, None]` 반환으로 이벤트 생성 가능

---

### 2단계: 기본 요청 구성 이해
**2. `basic.py`**
- **핵심 개념**: LLM 요청의 기본 설정 구성
- **이해 포인트**:
  - 모델 선택 및 설정 복사
  - Live 연결 설정 (응답 모달리티, 음성, 전사 등)
  - 출력 스키마 설정 (도구 없을 때만)

**3. `identity.py`**
- **핵심 개념**: 에이전트 정체성 부여
- **이해 포인트**:
  - 에이전트 이름과 설명을 지시사항으로 추가
  - LLM이 자신이 어떤 에이전트인지 인식

**4. `instructions.py`**
- **핵심 개념**: 다양한 지시사항 처리
- **이해 포인트**:
  - 글로벌 지시사항 (루트 에이전트)
  - 정적 지시사항 (고정된 리스트)
  - 동적 지시사항 (세션 상태 주입 가능)
  - `static_instruction`이 있으면 동적 지시사항은 컨텐츠로 추가

**5. `contents.py`**
- **핵심 개념**: 대화 컨텐츠 구성
- **이해 포인트**:
  - `include_contents == 'default'`: 전체 대화 히스토리 포함
  - 그 외: 현재 턴만 포함
  - 비동기 함수 응답 재정렬 (function_call 바로 다음에 function_response 위치)

**6. `context_cache_processor.py`**
- **핵심 개념**: 컨텍스트 캐싱으로 비용 절감
- **이해 포인트**:
  - 이전 대화 내용 캐싱하여 재사용
  - 세션 이벤트에서 최신 캐시 메타데이터 찾기
  - `invocations_used` 증가하여 캐시 사용 횟수 추적

---

### 3단계: 인증 및 확인 처리
**7. `request_confirmation.py`**
- **핵심 개념**: 도구 실행 전 사용자 확인
- **이해 포인트**:
  - 도구 실행 전 확인이 필요한 경우 처리
  - 사용자 응답을 세션 히스토리에서 찾아 적용

---

### 4단계: 고급 기능 이해
**8. `_code_execution.py`**
- **핵심 개념**: 코드 생성 및 실행 자동화
- **이해 포인트**:
  - **전처리**: 데이터 파일(CSV 등) 추출 및 탐색 코드 자동 생성
  - **후처리**: LLM이 생성한 코드 블록 자동 실행
  - 코드 실행 결과를 LLM 요청에 다시 추가하여 다음 호출에 활용
  - 데이터 파일은 캐시되어 중복 처리 방지

**9. `_nl_planning.py`**
- **핵심 개념**: 자연어 기반 계획 생성
- **이해 포인트**:
  - `BuiltInPlanner`: 모델 내장 thinking 기능 사용
  - `PlanReActPlanner`: 계획 지시사항 추가, 응답에서 계획 추출
  - 계획 내용은 세션 상태로 저장

**10. `_output_schema_processor.py`**
- **핵심 개념**: 도구와 출력 스키마 동시 지원
- **이해 포인트**:
  - 모델은 기본적으로 `output_schema`와 `tools` 동시 지원 안 함
  - `set_model_response` 도구를 추가하여 우회
  - 최종 응답은 이 도구를 통해 구조화된 형식으로 전달

**11. `agent_transfer.py`**
- **핵심 개념**: 에이전트 간 전환
- **이해 포인트**:
  - 전환 가능한 대상: 서브 에이전트, 부모 에이전트, 동급 에이전트
  - `disallow_transfer_to_parent`, `disallow_transfer_to_peers` 옵션으로 제어
  - `transfer_to_agent` 도구를 LLM에게 제공

**12. `functions.py`**
- **핵심 개념**: 함수/도구 호출 처리
- **이해 포인트**:
  - 함수 호출 ID 생성 및 관리 (`adk-` 접두사)
  - 동기/비동기 함수 구분
  - 장기 실행 함수 추적
  - 인증 요청 이벤트 생성
  - 도구 실행 확인 요청 이벤트 생성
  - `handle_function_calls_async`: 일반 모드 함수 호출 처리
  - `handle_function_calls_live`: Live 모드 함수 호출 처리

---

### 5단계: 오디오 및 전사 처리
**13. `audio_cache_manager.py`**
- **핵심 개념**: 오디오 데이터 캐싱 및 저장
- **이해 포인트**:
  - 입력/출력 오디오를 별도 캐시에 저장
  - 컨트롤 이벤트(`turn_complete`, `interrupted` 등) 시 아티팩트 서비스로 플러시
  - 명명 규칙: `artifact://{app}/{user}/{session}/_adk_live/{filename}#{revision}`

**14. `audio_transcriber.py`**
- **핵심 개념**: 오디오를 텍스트로 변환
- **이해 포인트**:
  - Google Cloud Speech-to-Text 사용
  - 같은 화자의 연속 오디오 블롭 병합 (지연 시간 최소화)
  - 화자 순서 보존

**15. `transcription_manager.py`**
- **핵심 개념**: 전사 이벤트 관리
- **이해 포인트**:
  - 입력/출력 전사 이벤트를 세션에 저장
  - 전사 통계 제공

---

### 6단계: 플로우 구현 이해
**16. `base_llm_flow.py`** ⭐ 핵심
- **핵심 개념**: LLM 호출 플로우의 기본 구현
- **이해 포인트**:
  - **일반 모드** (`run_async`): LLM 호출을 반복하여 최종 응답 생성
  - **Live 모드** (`run_live`): WebSocket 연결을 통한 실시간 통신
  - **프로세서 체인**: 요청 프로세서 → LLM 호출 → 응답 프로세서
  - 주요 메서드:
    - `_preprocess_async`: 요청 전처리 (프로세서 + 도구 처리)
    - `_call_llm_async`: LLM 호출 (일반/Live 모드 분기)
    - `_postprocess_async`: 응답 후처리 (프로세서 + 함수 호출 처리)
  - 오디오 캐시 및 전사 이벤트 처리
  - 에이전트 전환 시 하위 에이전트 실행

**17. `single_flow.py`**
- **핵심 개념**: 단일 에이전트용 플로우
- **이해 포인트**:
  - **프로세서 순서가 중요**: 각 프로세서의 실행 순서가 결과에 영향
  - 서브 에이전트 없음 (에이전트 + 도구만 처리)
  - 프로세서 체인 구성이 명확히 정의됨

**18. `auto_flow.py`**
- **핵심 개념**: 에이전트 전환 기능 추가
- **이해 포인트**:
  - `SingleFlow`의 확장
  - `agent_transfer.request_processor` 추가로 에이전트 전환 활성화

---

## 🎯 학습 체크리스트

### 초급 (1-5)
- [ ] 프로세서 패턴 이해
- [ ] 기본 요청 구성 흐름 이해
- [ ] 지시사항 종류 구분
- [ ] 컨텐츠 히스토리 관리 방식

### 중급 (6-12)
- [ ] 코드 실행 자동화 흐름
- [ ] 자연어 계획 처리 방식
- [ ] 도구와 출력 스키마 동시 지원 방법
- [ ] 에이전트 전환 로직
- [ ] 함수 호출 처리 흐름

### 고급 (13-18)
- [ ] 오디오 처리 파이프라인
- [ ] Live 모드 vs 일반 모드 차이
- [ ] 프로세서 체인 실행 순서의 중요성
- [ ] 전체 플로우 흐름 이해

---

## 🔄 프로세서 실행 순서 (SingleFlow 기준)

```
요청 프로세서 (request_processors):
  1. basic                    → 기본 설정
  2. auth_preprocessor        → 인증 전처리
  3. request_confirmation     → 확인 요청
  4. instructions             → 지시사항 추가
  5. identity                 → 식별 정보
  6. contents                 → 컨텐츠 구성
  7. context_cache_processor   → 캐시 설정
  8. _nl_planning             → 계획 지시사항 (contents 이후)
  9. _code_execution          → 코드 실행 전처리 (contents 이후)
  10. _output_schema_processor → 출력 스키마 (마지막)

응답 프로세서 (response_processors):
  1. _nl_planning             → 계획 처리
  2. _code_execution          → 코드 실행
```

---

## 💡 핵심 인사이트

1. **프로세서 패턴**: 모든 기능이 프로세서로 모듈화되어 있어 확장 가능
2. **순서의 중요성**: 프로세서 실행 순서가 결과에 큰 영향
3. **이벤트 기반**: 모든 처리가 이벤트로 기록되어 추적 가능
4. **두 가지 모드**: 일반 모드(반복 호출)와 Live 모드(실시간 스트리밍)
5. **점진적 구성**: 각 프로세서가 요청을 점진적으로 구성

