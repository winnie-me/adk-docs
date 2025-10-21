# 병렬 실행으로 Tool 성능 향상

## 요약

이 문서는 ADK 1.10.0부터 지원되는 병렬 Tool 실행 기능에 대한 가이드입니다. 주요 내용은 다음과 같습니다:

- **병렬 실행의 이점**: 여러 Tool을 동시에 실행하여 전체 실행 시간을 크게 단축 (예: 3개 Tool이 각각 2초씩 걸리는 경우, 순차 실행 6초 → 병렬 실행 2초)
- **적용 시나리오**: 연구 작업, API 호출, 발행 및 커뮤니케이션 작업 등에서 성능 향상
- **비동기 Tool 구축**: `async def`와 `await` 구문을 사용하여 병렬 실행 가능한 Tool 개발
- **실제 예시**: HTTP 웹 호출, 데이터베이스 호출, 긴 루프 처리, CPU 집약적 작업, 대용량 데이터 처리
- **프롬프트 최적화**: AI 모델이 병렬로 function을 호출하도록 명시적으로 지시하는 방법
- **주의사항**: 동기 처리 Tool이 다른 Tool의 병렬 실행을 차단할 수 있음

이 문서는 개발자가 ADK에서 고성능 병렬 Tool을 구축하는 데 필요한 모든 정보를 제공합니다.

---

Agent Development Kit (ADK) 버전 1.10.0부터, framework는 agent가 요청한 모든 [function tools](/adk-docs/tools/function-tools/)를 병렬로 실행하려고 시도합니다. 이 동작은 특히 여러 외부 API나 long-running 작업에 의존하는 agent의 성능과 응답성을 크게 향상시킬 수 있습니다. 예를 들어, 각각 2초씩 걸리는 3개의 Tool이 있다면, 병렬로 실행하면 총 실행 시간이 6초가 아닌 2초에 가까워집니다. Tool function을 병렬로 실행할 수 있는 능력은 특히 다음 시나리오에서 agent의 성능을 향상시킬 수 있습니다:

-   **연구 작업:** Agent가 workflow의 다음 단계로 진행하기 전에 여러 소스에서 정보를 수집하는 경우.
-   **API 호출:** Agent가 여러 항공사의 API를 사용하여 사용 가능한 항공편을 검색하는 것과 같이 여러 API에 독립적으로 접근하는 경우.
-   **발행 및 커뮤니케이션 작업:** Agent가 여러 독립적인 채널이나 여러 수신자를 통해 발행하거나 커뮤니케이션해야 하는 경우.

그러나 이 성능 향상을 활성화하려면 사용자 정의 Tool이 비동기 실행 지원으로 구축되어야 합니다. 이 가이드는 ADK에서 병렬 Tool 실행이 어떻게 작동하는지와 이 처리 기능을 최대한 활용하기 위해 Tool을 구축하는 방법을 설명합니다.

!!! warning
    Tool function 호출 세트에서 동기 처리를 사용하는 모든 ADK Tool은 다른 Tool이 병렬 실행을 허용하더라도 다른 Tool의 병렬 실행을 차단합니다.

## 병렬 실행 가능한 Tool 구축하기

Tool function을 비동기 function으로 정의하여 병렬 실행을 활성화하세요. Python 코드에서는 `async def`와 `await` 구문을 사용하는 것을 의미하며, 이를 통해 ADK가 `asyncio` event loop에서 동시에 실행할 수 있습니다. 다음 섹션에서는 병렬 처리와 비동기 작업을 위해 구축된 agent Tool의 예시를 보여줍니다.

### HTTP 웹 호출 예시

다음 코드 예시는 `get_weather()` function을 비동기적으로 작동하고 병렬 실행을 허용하도록 수정하는 방법을 보여줍니다:

```python
 async def get_weather(city: str) -> dict:
      async with aiohttp.ClientSession() as session:
          async with session.get(f"http://api.weather.com/{city}") as response:
              return await response.json()
```

### 데이터베이스 호출 예시

다음 코드 예시는 데이터베이스 호출 function을 비동기적으로 작동하도록 작성하는 방법을 보여줍니다:

```python
async def query_database(query: str) -> list:
      async with asyncpg.connect("postgresql://...") as conn:
          return await conn.fetch(query)
```

### 긴 루프에 대한 yielding 동작 예시

Tool이 여러 요청이나 수많은 long running 요청을 처리하는 경우, 다른 Tool이 실행될 수 있도록 yielding 코드를 추가하는 것을 고려하세요. 다음 코드 샘플에서 보여주는 것처럼:

```python
async def process_data(data: list) -> dict:
      results = []
      for i, item in enumerate(data):
          processed = await process_item(item)  # Yield point
          results.append(processed)

          # Add periodic yield points for long loops
          if i % 100 == 0:
              await asyncio.sleep(0)  # Yield control
      return {"results": results}
```

!!! tip "중요"
    다른 function의 실행을 차단하지 않도록 일시 중지에 `asyncio.sleep()` function을 사용하세요.

### 집약적 작업을 위한 스레드 풀 예시

처리 집약적인 function을 수행할 때, 사용 가능한 컴퓨팅 리소스의 더 나은 관리를 위해 스레드 풀을 생성하는 것을 고려하세요. 다음 예시에서 보여주는 것처럼:

```python
async def cpu_intensive_tool(data: list) -> dict:
      loop = asyncio.get_event_loop()

      # Use thread pool for CPU-bound work
      with ThreadPoolExecutor() as executor:
          result = await loop.run_in_executor(
              executor,
              expensive_computation,
              data
          )
      return {"result": result}
```

### 프로세스 청킹 예시

긴 목록이나 대량의 데이터에 대해 프로세스를 수행할 때, 스레드 풀 기법과 데이터 청크로 처리 분할을 결합하고 청크 간에 처리 시간을 yielding하는 것을 고려하세요. 다음 예시에서 보여주는 것처럼:

```python
 async def process_large_dataset(dataset: list) -> dict:
      results = []
      chunk_size = 1000

      for i in range(0, len(dataset), chunk_size):
          chunk = dataset[i:i + chunk_size]

          # Process chunk in thread pool
          loop = asyncio.get_event_loop()
          with ThreadPoolExecutor() as executor:
              chunk_result = await loop.run_in_executor(
                  executor, process_chunk, chunk
              )

          results.extend(chunk_result)

          # Yield control between chunks
          await asyncio.sleep(0)

      return {"total_processed": len(results), "results": results}
```

## 병렬 실행 가능한 프롬프트와 Tool 설명 작성하기

AI 모델을 위한 프롬프트를 구축할 때, function 호출이 병렬로 이루어지도록 명시적으로 지정하거나 암시하는 것을 고려하세요. 다음 AI 프롬프트 예시는 모델이 Tool을 병렬로 사용하도록 지시합니다:

```none
사용자가 여러 정보를 요청할 때는 항상 function을 병렬로 호출하세요.

  예시:
  - "런던 날씨와 USD to EUR 환율을 가져와" → 두 function을 동시에 호출
  - "도시 A와 B 비교" → get_weather, get_population, get_distance를 병렬로 호출
  - "여러 주식 분석" → 각 주식에 대해 get_stock_price를 병렬로 호출

  항상 단일 복잡한 호출보다는 여러 특정 function 호출을 선호하세요.
```

다음 예시는 병렬 실행을 통해 더 효율적인 사용을 암시하는 Tool function 설명을 보여줍니다:

```python
 async def get_weather(city: str) -> dict:
      """단일 도시의 현재 날씨를 가져옵니다.

      이 function은 병렬 실행에 최적화되어 있습니다 - 다른 도시에 대해 여러 번 호출하세요.

      Args:
          city: 도시 이름, 예: 'London', 'New York'

      Returns:
          온도, 조건, 습도를 포함한 날씨 데이터
      """
      await asyncio.sleep(2)  # API 호출 시뮬레이션
      return {"city": city, "temp": 72, "condition": "sunny"}
```

## 다음 단계

Agent와 function calling을 위한 Tool 구축에 대한 자세한 정보는 [Function Tools](https://google.github.io/adk-docs/tools/function-tools/)를 참조하세요. 병렬 처리를 활용하는 Tool의 더 자세한 예시는
[adk-python](https://github.com/google/adk-python/tree/main/contributing/samples/parallel_functions)
저장소의 샘플을 참조하세요.
