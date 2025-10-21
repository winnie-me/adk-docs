# Streaming Tools

## 📋 요약

이 문서는 ADK의 Streaming Tools 기능에 대한 가이드입니다. 이 기능은 스트리밍(라이브) agent/API에서만 지원됩니다.

### 주요 내용:

**1. Streaming Tools 개념**:
- 도구(함수)가 중간 결과를 agent에게 스트리밍할 수 있게 함
- agent가 중간 결과에 실시간으로 반응 가능
- 주식 가격 모니터링, 비디오 스트림 변화 감지 등 활용

**2. 구현 요구사항**:
- 비동기 함수 (`async` Python 함수)
- `AsyncGenerator` 반환 타입
- `yield`를 통한 중간 결과 전달

**3. 지원하는 유형**:
- **Simple type**: 비디오/오디오가 아닌 스트림 입력 처리
- **Video streaming tools**: 비디오 스트림 입력 처리 (비디오 스트리밍에서만 작동)

**4. 주요 기능**:
- 실시간 모니터링 및 알림
- 스트리밍 중단 기능 (`stop_streaming`)
- 비디오 프레임 분석 및 사람 수 카운팅

이 기능을 통해 실시간 데이터 모니터링과 반응형 AI 시스템을 구축할 수 있습니다.

---

!!! info

    이는 스트리밍(라이브) agent/API에서만 지원됩니다.

Streaming tools는 도구(함수)가 중간 결과를 agent에게 스트리밍할 수 있게 하고, agent가 이러한 중간 결과에 반응할 수 있게 합니다.
예를 들어, 주식 가격의 변화를 모니터링하고 agent가 그에 반응하도록 할 수 있습니다. 또 다른 예로는 agent가 비디오 스트림을 모니터링하고, 비디오 스트림에 변화가 있을 때 agent가 변화를 보고하도록 할 수 있습니다.

Streaming tool을 정의하려면 다음을 준수해야 합니다:

1.  **비동기 함수:** 도구는 `async` Python 함수여야 합니다.
2.  **AsyncGenerator 반환 타입:** 함수는 `AsyncGenerator`를 반환하도록 타입이 지정되어야 합니다. `AsyncGenerator`의 첫 번째 타입 매개변수는 `yield`하는 데이터의 타입입니다 (예: 텍스트 메시지의 경우 `str`, 구조화된 데이터의 경우 커스텀 객체). 생성자가 `send()`를 통해 값을 받지 않는 경우 두 번째 타입 매개변수는 일반적으로 `None`입니다.


우리는 두 가지 유형의 streaming tools를 지원합니다:
- Simple type. 이는 비디오/오디오가 아닌 스트림(adk web 또는 adk runner에 공급하는 스트림)만을 입력으로 받는 한 유형의 streaming tools입니다.
- Video streaming tools. 이는 비디오 스트리밍에서만 작동하며 비디오 스트림(adk web 또는 adk runner에 공급하는 스트림)이 이 함수에 전달됩니다.

이제 주식 가격 변화와 비디오 스트림 변화를 모니터링할 수 있는 agent를 정의해보겠습니다. 

```python
import asyncio
from typing import AsyncGenerator

from google.adk.agents import LiveRequestQueue
from google.adk.agents.llm_agent import Agent
from google.adk.tools.function_tool import FunctionTool
from google.genai import Client
from google.genai import types as genai_types


async def monitor_stock_price(stock_symbol: str) -> AsyncGenerator[str, None]:
  """주어진 stock_symbol의 가격을 연속적이고 스트리밍하며 비동기적으로 모니터링합니다."""
  print(f"{stock_symbol}의 주식 가격 모니터링을 시작합니다!")

  # 주식 가격 변화를 모의로 구현해보겠습니다.
  await asyncio.sleep(4)
  price_alert1 = f"{stock_symbol}의 가격이 300입니다"
  yield price_alert1
  print(price_alert1)

  await asyncio.sleep(4)
  price_alert1 = f"{stock_symbol}의 가격이 400입니다"
  yield price_alert1
  print(price_alert1)

  await asyncio.sleep(20)
  price_alert1 = f"{stock_symbol}의 가격이 900입니다"
  yield price_alert1
  print(price_alert1)

  await asyncio.sleep(20)
  price_alert1 = f"{stock_symbol}의 가격이 500입니다"
  yield price_alert1
  print(price_alert1)


# 비디오 스트리밍의 경우, `input_stream: LiveRequestQueue`는 ADK가 비디오 스트림을 전달하기 위해 필요한 예약된 키 매개변수입니다.
async def monitor_video_stream(
    input_stream: LiveRequestQueue,
) -> AsyncGenerator[str, None]:
  """비디오 스트림에 몇 명의 사람이 있는지 모니터링합니다."""
  print("monitor_video_stream을 시작합니다!")
  client = Client(vertexai=False)
  prompt_text = (
      "이 이미지에서 사람의 수를 세어주세요. 숫자로만 응답해주세요."
  )
  last_count = None
  while True:
    last_valid_req = None
    print("모니터링 루프를 시작합니다")

    # 이 루프를 사용하여 최신 이미지를 가져오고 오래된 것들을 버립니다
    while input_stream._queue.qsize() != 0:
      live_req = await input_stream.get()

      if live_req.blob is not None and live_req.blob.mime_type == "image/jpeg":
        last_valid_req = live_req

    # 유효한 이미지를 찾았다면 처리합니다
    if last_valid_req is not None:
      print("큐에서 가장 최근 프레임을 처리합니다")

      # blob의 데이터와 mime 타입을 사용하여 이미지 파트를 생성합니다
      image_part = genai_types.Part.from_bytes(
          data=last_valid_req.blob.data, mime_type=last_valid_req.blob.mime_type
      )

      contents = genai_types.Content(
          role="user",
          parts=[image_part, genai_types.Part.from_text(prompt_text)],
      )

      # 제공된 이미지와 프롬프트를 기반으로 콘텐츠를 생성하기 위해 모델을 호출합니다
      response = client.models.generate_content(
          model="gemini-2.0-flash-exp",
          contents=contents,
          config=genai_types.GenerateContentConfig(
              system_instruction=(
                  "당신은 도움이 되는 비디오 분석 assistant입니다. 이 이미지나 비디오에서 사람의 수를 셀 수 있습니다. 숫자로만 응답해주세요."
              )
          ),
      )
      if not last_count:
        last_count = response.candidates[0].content.parts[0].text
      elif last_count != response.candidates[0].content.parts[0].text:
        last_count = response.candidates[0].content.parts[0].text
        yield response
        print("응답:", response)

    # 새로운 이미지를 확인하기 전에 대기합니다
    await asyncio.sleep(0.5)


# 요청 시 ADK가 streaming tools를 중지할 수 있도록 이 정확한 함수를 사용하세요.
# 예를 들어, `monitor_stock_price`를 중지하고 싶다면, agent는 stop_streaming(function_name=monitor_stock_price)로 이 함수를 호출할 것입니다.
def stop_streaming(function_name: str):
  """스트리밍을 중지합니다

  Args:
    function_name: 중지할 스트리밍 함수의 이름입니다.
  """
  pass


root_agent = Agent(
    model="gemini-2.0-flash-exp",
    name="video_streaming_agent",
    instruction="""
      당신은 모니터링 agent입니다. 제공된 도구/함수를 사용하여 비디오 모니터링과 주식 가격 모니터링을 할 수 있습니다.
      사용자가 비디오 스트림을 모니터링하고 싶을 때,
      monitor_video_stream 함수를 사용하여 그렇게 할 수 있습니다. monitor_video_stream이
      알림을 반환하면 사용자에게 알려야 합니다.
      사용자가 주식 가격을 모니터링하고 싶을 때는 monitor_stock_price를 사용할 수 있습니다.
      너무 많은 질문을 하지 마세요. 너무 말이 많지 마세요.
    """,
    tools=[
        monitor_video_stream,
        monitor_stock_price,
        FunctionTool(stop_streaming),
    ]
)
```

테스트할 수 있는 몇 가지 샘플 쿼리들입니다:
- $XYZ 주식의 주식 가격을 모니터링하는 것을 도와주세요.
- 비디오 스트림에 몇 명의 사람이 있는지 모니터링하는 것을 도와주세요.
