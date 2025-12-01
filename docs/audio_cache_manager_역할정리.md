# AudioCacheManager 클래스 및 함수 역할 정리

## 개요
`audio_cache_manager.py` 파일은 라이브 스트리밍 플로우에서 오디오 데이터의 캐싱 및 관리를 담당하는 모듈입니다.

---

## 클래스 목록

### 1. AudioCacheManager
**역할**: 라이브 스트리밍 플로우를 위한 오디오 캐싱 및 플러시 관리자

**주요 책임**:
- 입력/출력 오디오 데이터의 메모리 캐싱
- 캐시된 오디오를 아티팩트 서비스로 플러시 (저장)
- 캐시 상태 통계 제공

**의존성**:
- `InvocationContext`: 실행 컨텍스트 (캐시 저장소 포함)
- `ArtifactService`: 오디오 파일 저장 서비스
- `Event`: 세션에 추가할 이벤트 객체

---

### 2. AudioCacheConfig
**역할**: 오디오 캐싱 동작을 위한 설정 클래스

**주요 책임**:
- 캐시 크기 및 지속 시간 제한 설정
- 자동 플러시 임계값 설정

**설정 항목**:
- `max_cache_size_bytes`: 최대 캐시 크기 (기본값: 10MB)
- `max_cache_duration_seconds`: 최대 캐시 지속 시간 (기본값: 300초 = 5분)
- `auto_flush_threshold`: 자동 플러시 청크 임계값 (기본값: 100개)

---

## AudioCacheManager 메서드 상세

### `__init__(config: AudioCacheConfig | None = None)`
**역할**: 오디오 캐시 매니저 인스턴스 초기화

**동작**:
- 설정 객체를 받아 저장하거나, 없으면 기본 설정 객체 생성

**파라미터**:
- `config`: 오디오 캐싱 동작을 위한 설정 (선택사항)

---

### `cache_audio(invocation_context, audio_blob, cache_type) -> None`
**역할**: 사용자 입력 또는 모델 출력 오디오 데이터를 메모리 캐시에 저장

**동작 흐름**:
1. `cache_type`에 따라 입력/출력 캐시 선택
2. 캐시가 없으면 초기화
3. 타임스탬프와 역할 정보를 포함한 `RealtimeCacheEntry` 생성
4. 캐시 리스트에 추가
5. 디버그 로그 기록

**파라미터**:
- `invocation_context`: 현재 실행 컨텍스트 (캐시 저장소 포함)
- `audio_blob`: 캐시할 오디오 데이터 (Blob 객체)
- `cache_type`: 캐시 타입 ('input' 또는 'output')

**예외**:
- `ValueError`: `cache_type`이 'input' 또는 'output'이 아닐 때

**저장 위치**:
- 입력 오디오: `invocation_context.input_realtime_cache`
- 출력 오디오: `invocation_context.output_realtime_cache`

---

### `flush_caches(invocation_context, flush_user_audio=True, flush_model_audio=True) -> None`
**역할**: 메모리 캐시에 저장된 오디오를 아티팩트 서비스로 플러시 (영구 저장)

**동작 흐름**:
1. 사용자 오디오 캐시가 있고 `flush_user_audio=True`이면 플러시
2. 모델 오디오 캐시가 있고 `flush_model_audio=True`이면 플러시
3. 플러시 성공 시 캐시 초기화하여 메모리 확보

**파라미터**:
- `invocation_context`: 오디오 캐시를 포함한 실행 컨텍스트
- `flush_user_audio`: 입력(사용자) 오디오 캐시를 플러시할지 여부 (기본값: True)
- `flush_model_audio`: 출력(모델) 오디오 캐시를 플러시할지 여부 (기본값: True)

**결과물**:
- 오디오 파일이 아티팩트 서비스에 저장됨
- 세션에 파일 참조 이벤트가 추가됨
- 파일 URI 형식: `artifact://{app_name}/{user_id}/{session_id}/_adk_live/{filename}#{revision_id}`

---

### `_flush_cache_to_services(invocation_context, audio_cache, cache_type) -> bool`
**역할**: 오디오 캐시 엔트리 리스트를 아티팩트 서비스로 실제 플러시 수행 (내부 메서드)

**동작 흐름**:
1. 아티팩트 서비스 및 캐시 유효성 검사
2. 여러 오디오 청크를 하나의 파일로 결합
3. 타임스탬프 기반 파일명 생성
4. 아티팩트 서비스에 저장
5. 세션 참조를 위한 이벤트 생성

**파라미터**:
- `invocation_context`: 실행 컨텍스트
- `audio_cache`: 플러시할 오디오 캐시 엔트리 리스트
- `cache_type`: 캐시 타입 식별자 ('input_audio' 또는 'output_audio')

**반환값**:
- 성공 시: `True` (또는 Event 객체 - 타입 힌트 불일치 주의)
- 실패 시: `False`

**처리 과정**:
- 여러 청크를 하나의 바이너리 데이터로 결합
- 파일명: `adk_live_audio_storage_{cache_type}_{timestamp}.{확장자}`
- 아티팩트 서비스에 저장 후 리비전 ID 받음
- 세션 서비스를 위한 아티팩트 참조 URI 생성
- 이벤트 객체 생성 (세션에 추가될 정보 포함)

---

### `get_cache_stats(invocation_context) -> dict[str, int]`
**역할**: 현재 캐시 상태에 대한 통계 정보를 반환

**동작**:
- 입력/출력 캐시의 청크 개수 및 바이트 수 계산
- 전체 통계 정보 딕셔너리 반환

**파라미터**:
- `invocation_context`: 실행 컨텍스트

**반환값**: 통계 딕셔너리
```python
{
    'input_chunks': int,      # 입력 오디오 청크 개수
    'output_chunks': int,     # 출력 오디오 청크 개수
    'input_bytes': int,        # 입력 오디오 총 바이트 수
    'output_bytes': int,       # 출력 오디오 총 바이트 수
    'total_chunks': int,       # 전체 청크 개수
    'total_bytes': int,        # 전체 바이트 수
}
```

**용도**:
- 캐시 상태 모니터링
- 메모리 사용량 확인
- 디버깅 및 로깅

---

## AudioCacheConfig 메서드 상세

### `__init__(max_cache_size_bytes, max_cache_duration_seconds, auto_flush_threshold)`
**역할**: 오디오 캐시 설정 초기화

**파라미터**:
- `max_cache_size_bytes`: 자동 플러시 전 최대 캐시 크기 (바이트, 기본값: 10MB)
- `max_cache_duration_seconds`: 캐시에 데이터를 유지할 최대 지속 시간 (초, 기본값: 300초)
- `auto_flush_threshold`: 자동 플러시를 트리거하는 청크 수 (기본값: 100개)

**저장되는 속성**:
- `max_cache_size_bytes`: 최대 캐시 크기 제한
- `max_cache_duration_seconds`: 최대 캐시 지속 시간
- `auto_flush_threshold`: 자동 플러시 임계값

---

## 데이터 흐름 요약

1. **캐싱 단계**: 
   - `cache_audio()` 호출 → 메모리 캐시에 저장 (`RealtimeCacheEntry` 리스트)

2. **플러시 단계**:
   - `flush_caches()` 호출 → `_flush_cache_to_services()` 내부 호출
   - 여러 청크 결합 → 아티팩트 서비스 저장 → 세션 이벤트 생성 → 캐시 초기화

3. **모니터링**:
   - `get_cache_stats()` 호출 → 캐시 상태 통계 확인

---

## 주요 특징

- **입출력 분리**: 사용자 입력과 모델 출력을 별도 캐시로 관리
- **비동기 처리**: 플러시 작업은 비동기로 수행하여 블로킹 방지
- **에러 처리**: 플러시 실패 시 에러 로그 기록 및 False 반환
- **메모리 관리**: 플러시 성공 후 즉시 캐시 초기화하여 메모리 확보

---

## 주의사항

1. **타입 불일치**: `_flush_cache_to_services()` 메서드는 `bool`을 반환한다고 명시되어 있지만, 실제로는 `Event` 객체를 반환합니다.

2. **비디오 미지원**: 현재는 오디오 데이터만 지원하며, 비디오 데이터는 아직 지원되지 않습니다.

3. **아티팩트 서비스 필수**: 플러시 작업은 `artifact_service`가 설정되어 있어야 정상 동작합니다.

