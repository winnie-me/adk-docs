# LlmRequest 클래스 및 함수 역할 정리

## 개요
`llm_request.py` 파일은 LLM(대규모 언어 모델) 요청을 구성하고 관리하는 모듈입니다. 도구(tools), 출력 스키마, 시스템 지시사항 등을 모델에 전달할 수 있도록 지원합니다.

---

## 함수 목록

### `_find_tool_with_function_declarations(llm_request: LlmRequest) -> Optional[types.Tool]`
**역할**: LlmRequest에서 function_declarations를 가진 기존 Tool을 찾는 헬퍼 함수

**동작**:
- 요청 객체의 config.tools 리스트를 순회
- function_declarations 속성을 가진 첫 번째 Tool 객체를 반환
- 없으면 None 반환

**파라미터**:
- `llm_request`: 검색할 LLM 요청 객체

**반환값**:
- `types.Tool`: function_declarations를 가진 Tool 객체
- `None`: 해당하는 Tool이 없는 경우

**사용 목적**:
- 여러 도구의 함수 선언을 하나의 Tool 객체에 병합하기 위함
- 도구 추가 시 기존 Tool에 선언을 추가하는지 새로 생성하는지 결정

---

## 클래스 상세

### LlmRequest
**역할**: LLM 요청을 구성하고 관리하는 Pydantic BaseModel 기반 클래스

**주요 책임**:
- LLM 요청 구성 및 관리
- 도구(tools) 추가 및 관리
- 시스템 지시사항 추가
- 출력 스키마 설정
- 컨텍스트 캐시 관리

**속성**:

#### `model: Optional[str]`
- 모델 이름
- 사용할 LLM 모델을 지정

#### `contents: list[types.Content]`
- 모델에 전송할 컨텐츠 목록
- 기본값: 빈 리스트

#### `config: types.GenerateContentConfig`
- 콘텐츠 생성 요청을 위한 추가 설정
- 시스템 지시사항, 온도, 최대 토큰 수 등 포함
- 주의: tools는 여기에 설정하지 않아야 함

#### `live_connect_config: types.LiveConnectConfig`
- 라이브 연결 설정
- 실시간 스트리밍 관련 설정

#### `tools_dict: dict[str, BaseTool]`
- 도구 딕셔너리
- 도구 이름을 키로 하여 도구 인스턴스 저장
- 직렬화 시 제외됨 (exclude=True)
- 함수 호출 시 실제 도구 인스턴스를 찾기 위해 사용

#### `cache_config: Optional[ContextCacheConfig]`
- 이 요청에 대한 컨텍스트 캐시 설정
- 캐시 활성화/비활성화 및 캐시 설정 관리

#### `cache_metadata: Optional[CacheMetadata]`
- 이전 요청의 캐시 메타데이터
- 캐시 관리에 사용됨
- 캐시 히트/미스, 캐시 키 등 정보 포함

---

## LlmRequest 메서드 상세

### `append_instructions(instructions: Union[list[str], types.Content]) -> list[types.Content]`
**역할**: 시스템 지시사항에 지시사항을 추가

**특징**:
- 모델 API는 system_instruction이 문자열이어야 함
- 비텍스트 파트(이미지, 파일 등)는 참조로 처리하고 별도의 user content로 반환

**파라미터**:
- `instructions`: 추가할 지시사항
  - `list[str]`: 문자열 리스트
  - `types.Content`: 컨텐츠 객체 (텍스트 + 비텍스트 파트 포함 가능)

**반환값**:
- `list[types.Content]`: 비텍스트 파트가 있는 경우 해당 파트들로 구성된 user contents 리스트
- 빈 리스트: 그 외의 경우

**처리 흐름**:

1. **Content 객체인 경우**:
   ```
   입력: Content 객체 (텍스트 + 이미지/파일 등)
   
   처리:
   - 텍스트 파트 → system_instruction에 추가
   - 인라인 데이터 → 참조 생성 → user content로 변환
   - 파일 데이터 → 참조 생성 → user content로 변환
   
   출력:
   - system_instruction에 텍스트와 참조 추가됨
   - 비텍스트 파트는 user contents로 반환
   ```

2. **문자열 리스트인 경우**:
   ```
   입력: ['instruction1', 'instruction2', ...]
   
   처리:
   - 모든 문자열을 \n\n으로 연결
   - 기존 system_instruction에 추가 또는 새로 설정
   
   출력:
   - system_instruction 업데이트됨
   - 빈 리스트 반환
   ```

**참조 생성 방식**:
- 인라인 데이터: `[Reference to inline binary data: inline_data_0 (type: image/png)]`
- 파일 데이터: `[Reference to file data: file_data_0 (URI: ..., type: ...)]`
- 참조 ID는 순차적으로 생성 (`inline_data_0`, `file_data_1`, ...)

**예외**:
- `TypeError`: instructions가 `list[str]` 또는 `types.Content`가 아닌 경우
- `logging.warning`: system_instruction이 문자열이 아닌 경우 (계속 진행)

---

### `append_tools(tools: list[BaseTool]) -> None`
**역할**: 요청에 도구(tools)를 추가

**동작 흐름**:
1. 각 도구에서 함수 선언 추출
2. 도구 인스턴스를 `tools_dict`에 저장
3. 함수 선언들을 `config.tools`에 추가
   - 기존에 function_declarations를 가진 Tool이 있으면 해당 Tool에 추가
   - 없으면 새로운 Tool 객체 생성

**파라미터**:
- `tools`: 추가할 도구 리스트 (`BaseTool` 인스턴스들)

**처리 상세**:
```
1. 도구 리스트 순회
   - 각 도구의 _get_declaration() 호출
   - 선언이 있으면 declarations 리스트에 추가
   - tools_dict[tool.name] = tool 저장

2. declarations가 있는 경우:
   - config.tools가 None이면 빈 리스트로 초기화
   - 기존 Tool에 function_declarations가 있는지 확인
   - 있으면: 기존 Tool의 function_declarations에 추가
   - 없으면: 새로운 Tool 객체 생성하여 추가
```

**도구 저장 위치**:
- `tools_dict`: 실제 도구 인스턴스 (함수 호출 시 사용)
- `config.tools`: 함수 선언 (모델에 전달)

**용도**:
- LLM이 함수를 호출할 수 있도록 함수 선언 제공
- 실제 함수 호출 시 도구 인스턴스를 찾기 위한 매핑 제공

---

### `set_output_schema(base_model: type[BaseModel]) -> None`
**역할**: 요청에 대한 출력 스키마를 설정

**기능**:
- Pydantic BaseModel을 사용하여 모델의 출력 형식을 구조화
- 출력은 JSON 형식으로 반환됨

**파라미터**:
- `base_model`: 출력 스키마로 설정할 Pydantic BaseModel 타입

**설정 내용**:
- `config.response_schema`: BaseModel 타입 설정
- `config.response_mime_type`: "application/json" 설정

**사용 예시**:
```python
class UserInfo(BaseModel):
    name: str
    age: int

request = LlmRequest(...)
request.set_output_schema(UserInfo)
# 모델의 출력이 UserInfo 형식의 JSON으로 구조화됨
```

---

## 데이터 흐름 요약

### 1. 도구 추가 흐름
```
append_tools([tool1, tool2])
  ↓
함수 선언 추출 → declarations 리스트
  ↓
tools_dict에 도구 인스턴스 저장
  ↓
config.tools에 function_declarations 추가
  ↓
모델에 함수 선언 전달
```

### 2. 지시사항 추가 흐름 (Content 객체)
```
append_instructions(Content 객체)
  ↓
파트별 처리:
  - 텍스트 → system_instruction
  - 이미지/파일 → 참조 생성 → user content
  ↓
system_instruction 업데이트
contents에 user contents 추가
```

### 3. 지시사항 추가 흐름 (문자열 리스트)
```
append_instructions(['str1', 'str2'])
  ↓
문자열들을 \n\n으로 연결
  ↓
system_instruction에 추가/설정
```

### 4. 출력 스키마 설정 흐름
```
set_output_schema(BaseModel)
  ↓
response_schema = BaseModel
response_mime_type = "application/json"
  ↓
모델 출력이 구조화된 JSON으로 반환
```

---

## 주요 특징

### 1. 유연한 지시사항 처리
- 문자열 리스트와 Content 객체 모두 지원
- 비텍스트 파트 자동 처리 (참조 생성)

### 2. 도구 관리 최적화
- 함수 선언은 하나의 Tool 객체에 병합하여 효율성 향상
- 도구 인스턴스는 딕셔너리로 빠른 조회 가능

### 3. 타입 안전성
- Pydantic BaseModel 사용으로 데이터 검증
- 타입 힌트를 통한 명확한 인터페이스

### 4. 캐시 지원
- 컨텍스트 캐시 설정 및 메타데이터 관리
- 이전 요청의 캐시 정보 활용

---

## 주의사항

### 1. system_instruction 타입
- 문자열 타입만 지원
- 다른 타입인 경우 경고 로그만 기록하고 계속 진행

### 2. tools 설정
- `config.tools`를 직접 설정하지 말고 `append_tools()` 사용
- `append_tools()`가 내부적으로 `config.tools` 관리

### 3. 비텍스트 파트 처리
- 시스템 지시사항은 문자열이어야 하므로 비텍스트 파트는 참조로 처리
- 실제 데이터는 user contents로 별도 전달

### 4. 직렬화
- `tools_dict`는 직렬화 시 제외됨 (exclude=True)
- 요청 객체 직렬화 시 도구 인스턴스는 포함되지 않음

---

## 사용 예시

### 기본 사용
```python
request = LlmRequest(model="gemini-1.5-pro")
request.append_instructions(["당신은 도움이 되는 AI입니다."])
request.set_output_schema(UserInfo)
```

### 도구 추가
```python
weather_tool = WeatherTool()
calendar_tool = CalendarTool()

request.append_tools([weather_tool, calendar_tool])
# tools_dict에 저장되고 config.tools에 함수 선언 추가됨
```

### 복합 컨텐츠 추가
```python
content = types.Content(
    role="user",
    parts=[
        types.Part.from_text("이 이미지를 분석해주세요."),
        types.Part(inline_data=types.Blob(...))  # 이미지
    ]
)

user_contents = request.append_instructions(content)
# system_instruction: "이 이미지를 분석해주세요. [Reference to inline binary data: inline_data_0 ...]"
# contents에 실제 이미지가 포함된 user content 추가됨
```




