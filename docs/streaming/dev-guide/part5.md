# Part 5: 오디오, 이미지 및 비디오 사용 방법

## 요약

이 문서는 ADK의 Live API 통합에서 오디오, 이미지, 비디오 기능을 포괄적으로 다룹니다.
프로덕션 수준의 멀티모달 스트리밍 애플리케이션을 구축하는 데 필요한 모든 정보를 제공합니다.
### 주요 내용

#### 오디오 처리

- **입력 형식**: 16-bit PCM, 16kHz 샘플 레이트, 모노 채널
- **출력 형식**: 16-bit PCM, 24kHz 샘플 레이트 (Native Audio 모델), 모노 채널
- **클라이언트 구현**: AudioWorklet을 사용한 실시간 오디오 캡처 및 재생, Float32↔PCM16 변환, 바이너리 WebSocket 스트리밍
- **스트리밍 패턴**: 청크 기반 연속 스트리밍, 지연 시간 최적화 전략

#### 이미지 및 비디오 처리

- **형식**: JPEG 프레임 기반 처리 (HLS/mp4 대신)
- **사양**: 768x768 픽셀 해상도, 1 FPS 권장 최대값
- **클라이언트 구현**: MediaDevices API를 사용한 웹캠 캡처, Canvas 프레임 캡처, Base64 인코딩
- **사용 사례**: 정적 이미지 분석, 저속 비디오 프레임 처리 (실시간 동작 인식에는 부적합)

#### 오디오 모델 아키텍처

- **Native Audio 모델**: 엔드투엔드 오디오 처리, 자연스러운 운율, 확장된 음성 라이브러리, 자동 언어 감지, Proactivity 및 Affective Dialog 지원
- **Half-Cascade 모델**: Native 오디오 입력 + TTS 출력, TEXT 응답 모달리티 지원, 명시적 언어 제어, 검증된 프로덕션 안정성
- **모델 선택 가이드**: 플랫폼별 가용성, 아키텍처별 특징, 환경 변수를 통한 유연한 구성

#### 오디오 전사

- **기본 동작**: 입력 및 출력 오디오 전사가 기본적으로 활성화됨
- **구성 옵션**: 입력/출력 전사를 개별적으로 활성화/비활성화 가능
- **이벤트 구조**: `Event.input_transcription`, `Event.output_transcription` 필드로 전달
- **멀티 에이전트**: `sub_agents`가 있는 에이전트에서는 자동 활성화 (비활성화 불가)

#### 음성 구성 (Speech Config)

- **에이전트 레벨**: `Gemini` 인스턴스에 `speech_config` 설정하여 에이전트별 음성 지정
- **세션 레벨**: `RunConfig`에 `speech_config` 설정하여 모든 에이전트에 기본 음성 적용
- **우선순위**: 에이전트 레벨 구성이 세션 레벨보다 우선
- **사용 가능한 음성**: Half-Cascade 모델은 8개 음성, Native Audio 모델은 확장된 목록 (TTS 서비스 포함)

#### VAD (Voice Activity Detection)

- **기본 동작**: 모든 Live API 모델에서 기본적으로 활성화됨
- **자동 턴 제어**: 음성 시작/종료 자동 감지, 자연스러운 대화 흐름
- **수동 제어**: Push-to-talk, 클라이언트 측 VAD 등 특정 시나리오에서 비활성화 가능
- **클라이언트 측 VAD**: RMS 기반 음성 감지, CPU/네트워크 오버헤드 감소, 활동 신호 조정

#### Proactivity 및 Affective Dialog

- **Proactive Audio**: 명시적 프롬프트 없이 제안 제공, 관련 없는 입력 무시, 컨텍스트 기반 요구 예측
- **Affective Dialog**: 음성 톤 및 콘텐츠의 감정적 신호 감지 및 적응, 공감적 응답 제공
- **플랫폼 호환성**: Native Audio 모델에서만 지원 (Gemini Live API)
- **사용 사례**: 고객 서비스 봇, 자연스러운 대화형 AI 애플리케이션

### 학습 목표

이 파트를 완료하면 다음을 수행할 수 있습니다:

- Live API의 오디오 형식 요구사항을 이해하고 올바르게 구현
- Native Audio와 Half-Cascade 모델의 차이를 이해하고 적절한 모델 선택
- 클라이언트 측에서 AudioWorklet을 사용하여 오디오 캡처 및 재생 구현
- 이미지 및 비디오 프레임을 JPEG 형식으로 처리하고 전송
- 오디오 전사 기능을 활용하여 실시간 자막 및 접근성 기능 구현
- 에이전트별 또는 세션별로 음성 구성 설정
- VAD를 사용하거나 비활성화하여 대화 턴 제어 관리
- Native Audio 모델의 고급 기능(Proactivity, Affective Dialog) 활용

---

이 섹션은 ADK의 Live API 통합에서 오디오, 이미지 및 비디오 기능을 다루며, 지원되는 모델, 오디오 모델 아키텍처, 사양, 음성 및 비디오 기능 구현을 위한 모범 사례를 포함합니다.
## 오디오 사용 방법

Live API의 오디오 기능은 양방향 오디오 스트리밍을 통해 초 단위 미만의 지연 시간으로 자연스러운 음성 대화를 가능하게 합니다.
이 섹션에서는 형식 요구사항, 스트리밍 모범 사례, 클라이언트 측 구현 패턴을 포함하여 모델에 오디오 입력을 보내고 오디오 응답을 받는 방법을 다룹니다.
### 오디오 입력 전송

**오디오 형식 요구사항:**

`send_realtime()`을 호출하기 전에 오디오 데이터가 올바른 형식인지 확인하세요:

- **형식**: 16-bit PCM (signed integer)
- **샘플 레이트**: 16,000 Hz (16kHz)
- **채널**: Mono (단일 채널)

ADK는 오디오 형식 변환을 수행하지 않습니다.
잘못된 형식으로 오디오를 전송하면 품질 저하나 오류가 발생합니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L141-L145" target="_blank">main.py:141-145</a>'
audio_blob = types.Blob(
    mime_type="audio/pcm;rate=16000",
    data=audio_data
)
live_request_queue.send_realtime(audio_blob)
```

#### 오디오 입력 전송 모범 사례

1.
**청크 스트리밍**: 낮은 지연 시간을 위해 작은 청크로 오디오를 전송하세요.
지연 시간 요구사항에 따라 청크 크기를 선택하세요:

    - **초저지연** (실시간 대화): 10-20ms 청크 (~320-640 bytes @ 16kHz)
    - **균형** (권장): 50-100ms 청크 (~1600-3200 bytes @ 16kHz)
    - **낮은 오버헤드**: 100-200ms 청크 (~3200-6400 bytes @ 16kHz)

    최적의 성능을 위해 세션 전체에서 일관된 청크 크기를 사용하세요.
예: 100ms @ 16kHz = 16000 samples/sec × 0.1 sec × 2 bytes/sample = 3200 bytes.
2.
**즉시 전달**: ADK의 `LiveRequestQueue`는 각 청크를 병합하거나 배치 처리하지 않고 즉시 전달합니다.
지연 시간 및 대역폭 요구사항을 충족하는 청크 크기를 선택하세요.
다음 청크를 보내기 전에 모델 응답을 기다리지 마세요.
3.
**연속 처리**: 모델은 턴별이 아닌 연속적으로 오디오를 처리합니다.
자동 VAD가 활성화된 경우(기본값), 연속적으로 스트리밍하고 API가 음성을 감지하도록 하세요.
4.
**활동 신호**: 수동 턴 제어를 위해 VAD를 명시적으로 비활성화한 경우에만 `send_activity_start()` / `send_activity_end()`를 사용하세요.
VAD는 기본적으로 활성화되어 있으므로 대부분의 애플리케이션에서는 활동 신호가 필요하지 않습니다.
#### 클라이언트에서 오디오 입력 처리

브라우저 기반 애플리케이션에서 마이크 오디오를 캡처하여 서버로 전송하려면 AudioWorklet 프로세서와 함께 Web Audio API를 사용해야 합니다.
bidi-demo는 마이크 입력을 캡처하고, 필요한 16-bit PCM 형식으로 16kHz에서 변환하며, WebSocket 서버로 연속적으로 스트리밍하는 방법을 보여줍니다.
**아키텍처:**

1.
**오디오 캡처**: 16kHz 샘플 레이트로 마이크에 액세스하기 위해 Web Audio API 사용
2.
**오디오 처리**: AudioWorklet 프로세서가 실시간으로 오디오 프레임 캡처
3.
**형식 변환**: Float32Array 샘플을 16-bit PCM으로 변환
4.
**WebSocket 스트리밍**: WebSocket을 통해 서버로 PCM 청크 전송

```javascript title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/audio-recorder.js#L7-L58" target="_blank">audio-recorder.js:7-58</a>'
// Start audio recorder worklet
export async function startAudioRecorderWorklet(audioRecorderHandler) {
    // Create an AudioContext with 16kHz sample rate
    // This matches the Live API's required input format (16-bit PCM @ 16kHz)
    const audioRecorderContext = new AudioContext({ sampleRate: 16000 });

    // Load the AudioWorklet module that will process audio in real-time
    // AudioWorklet runs on a separate thread for low-latency, glitch-free audio processing
    const workletURL = new URL("./pcm-recorder-processor.js", import.meta.url);
    await audioRecorderContext.audioWorklet.addModule(workletURL);

    // Request access to the user's microphone
    // channelCount: 1 requests mono audio (single channel) as required by Live API
    micStream = await navigator.mediaDevices.getUserMedia({
        audio: { channelCount: 1 }
    });
    const source = audioRecorderContext.createMediaStreamSource(micStream);

    // Create an AudioWorkletNode that uses our custom PCM recorder processor
    // This node will capture audio frames and send them to our handler
    const audioRecorderNode = new AudioWorkletNode(
        audioRecorderContext,
        "pcm-recorder-processor"
    );

    // Connect the microphone source to the worklet processor
    // The processor will receive audio frames and post them via port.postMessage
    source.connect(audioRecorderNode);
    audioRecorderNode.port.onmessage = (event) => {
        // Convert Float32Array to 16-bit PCM format required by Live API
        const pcmData = convertFloat32ToPCM(event.data);

        // Send the PCM data to the handler (which will forward to WebSocket)
        audioRecorderHandler(pcmData);
    };
    return [audioRecorderNode, audioRecorderContext, micStream];
}

// Convert Float32 samples to 16-bit PCM
function convertFloat32ToPCM(inputData) {
    // Create an Int16Array of the same length
    const pcm16 = new Int16Array(inputData.length);
    for (let i = 0; i < inputData.length; i++) {
        // Web Audio API provides Float32 samples in range [-1.0, 1.0]
        // Multiply by 0x7fff (32767) to convert to 16-bit signed integer range [-32768, 32767]
        pcm16[i] = inputData[i] * 0x7fff;
    }
    // Return the underlying ArrayBuffer (binary data) for efficient transmission
    return pcm16.buffer;
}
```

```javascript title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/pcm-recorder-processor.js#L1-L19" target="_blank">pcm-recorder-processor.js:1-19</a>'
// pcm-recorder-processor.js - AudioWorklet processor for capturing audio
class PCMProcessor extends AudioWorkletProcessor {
    constructor() {
        super();
    }

    process(inputs, outputs, parameters) {
        if (inputs.length > 0 && inputs[0].length > 0) {
            // Use the first channel (mono)
            const inputChannel = inputs[0][0];
            // Copy the buffer to avoid issues with recycled memory
            const inputCopy = new Float32Array(inputChannel);
            this.port.postMessage(inputCopy);
        }
        return true;
    }
}

registerProcessor("pcm-recorder-processor", PCMProcessor);
```

```javascript title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/app.js#L865-L874" target="_blank">app.js:865-874</a>'
// Audio recorder handler - called for each audio chunk
function audioRecorderHandler(pcmData) {
    if (websocket && websocket.readyState === WebSocket.OPEN && is_audio) {
        // Send audio as binary WebSocket frame (more efficient than base64 JSON)
        websocket.send(pcmData);
        console.log("[CLIENT TO AGENT] Sent audio chunk: %s bytes", pcmData.byteLength);
    }
}
```

**주요 구현 세부사항:**

1.
**16kHz 샘플 레이트**: Live API 요구사항과 일치하도록 AudioContext를 `sampleRate: 16000`으로 생성해야 합니다.
최신 브라우저는 이 레이트를 지원합니다.
2.
**모노 오디오**: Live API가 모노 입력을 기대하므로 단일 채널 오디오(`channelCount: 1`)를 요청하세요.
이는 대역폭과 처리 오버헤드를 줄입니다.
3.
**AudioWorklet 처리**: AudioWorklet은 메인 JavaScript 스레드와 별도의 스레드에서 실행되어 UI를 차단하지 않고 낮은 지연 시간, 오류 없는 오디오 처리를 보장합니다.
4.
**Float32 to PCM16 변환**: Web Audio API는 [-1.0, 1.0] 범위의 Float32Array 값으로 오디오를 제공합니다.
16-bit signed integer PCM으로 변환하려면 32767 (0x7fff)을 곱하세요.
5.
**바이너리 WebSocket 프레임**: JSON에서 base64 인코딩하는 대신 WebSocket 바이너리 프레임을 통해 ArrayBuffer로 PCM 데이터를 직접 전송하세요.
이는 대역폭을 약 33% 줄이고 인코딩/디코딩 오버헤드를 제거합니다.
6.
**연속 스트리밍**: AudioWorklet `process()` 메서드는 정기적으로 자동 호출됩니다(일반적으로 16kHz에서 한 번에 128 샘플).
이는 스트리밍을 위한 일관된 청크 크기를 제공합니다.
이 아키텍처는 낮은 지연 시간의 오디오 캡처와 서버로의 효율적인 전송을 보장하며, 서버는 이를 `LiveRequestQueue.send_realtime()`을 통해 ADK Live API로 전달합니다.
### 오디오 출력 수신

`response_modalities=["AUDIO"]`가 구성되면 모델은 이벤트 스트림에서 `inline_data` 부분으로 오디오 데이터를 반환합니다.
**오디오 형식 요구사항:**

모델은 다음 형식으로 오디오를 출력합니다:

- **형식**: 16-bit PCM (signed integer)
- **샘플 레이트**: Native Audio 모델의 경우 24,000 Hz (24kHz)
- **채널**: Mono (단일 채널)
- **MIME Type**: `audio/pcm;rate=24000`

오디오 데이터는 재생 또는 추가 처리를 위해 준비된 원시 PCM 바이트로 도착합니다.
다른 샘플 레이트나 형식이 필요한 경우가 아니면 추가 변환이 필요하지 않습니다.
**오디오 출력 수신:**

```python
from google.adk.agents.run_config import RunConfig, StreamingMode

# 오디오 출력을 위한 구성
run_config = RunConfig(
    response_modalities=["AUDIO"],  # 오디오 응답에 필요
    streaming_mode=StreamingMode.BIDI
)

# 모델로부터 오디오 출력 처리
async for event in runner.run_live(
    user_id="user_123",
    session_id="session_456",
    live_request_queue=live_request_queue,
    run_config=run_config
):
    # 이벤트는 여러 부분(텍스트, 오디오 등)을 포함할 수 있음
    if event.content and event.content.parts:
        for part in event.content.parts:
            # 오디오 데이터는 audio/pcm MIME 타입의 inline_data로 도착
            if part.inline_data and part.inline_data.mime_type.startswith("audio/pcm"):
                # 데이터는 이미 원시 바이트로 디코딩됨 (24kHz, 16-bit PCM, mono)
                audio_bytes = part.inline_data.data

                # 클라이언트로 오디오를 스트리밍하는 로직
                await stream_audio_to_client(audio_bytes)

                # 또는 파일로 저장
                # with open("output.pcm", "ab") as f:
                #     f.write(audio_bytes)
```

!!! note "자동 Base64 디코딩"

    Live API 와이어 프로토콜은 오디오 데이터를 base64 인코딩된 문자열로 전송합니다.
google.genai 타입 시스템은 Pydantic의 base64 직렬화 기능(`val_json_bytes='base64'`)을 사용하여 API 응답을 역직렬화할 때 base64 문자열을 자동으로 바이트로 디코딩합니다.
`part.inline_data.data`에 액세스하면 사용 준비가 된 바이트를 받습니다—수동 base64 디코딩이 필요하지 않습니다.
#### 클라이언트에서 오디오 이벤트 처리

bidi-demo는 다른 아키텍처 접근 방식을 사용합니다: 서버에서 오디오를 처리하는 대신 모든 이벤트(오디오 데이터 포함)를 WebSocket 클라이언트로 전달하고 브라우저에서 오디오 재생을 처리합니다.
이 패턴은 관심사를 분리합니다—서버는 ADK 이벤트 스트리밍에 집중하고 클라이언트는 Web Audio API를 사용하여 미디어 재생을 처리합니다.
```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L182-L190" target="_blank">main.py:182-190</a>'
# The bidi-demo forwards all events (including audio) to the WebSocket client
async for event in runner.run_live(
    user_id=user_id,
    session_id=session_id,
    live_request_queue=live_request_queue,
    run_config=run_config
):
    event_json = event.model_dump_json(exclude_none=True, by_alias=True)
    await websocket.send_text(event_json)
```

**데모 구현 (클라이언트 - JavaScript):**

클라이언트 측 구현에는 세 가지 구성 요소가 포함됩니다: WebSocket 메시지 처리, AudioWorklet을 사용한 오디오 플레이어 설정, 그리고 AudioWorklet 프로세서 자체입니다.
```javascript title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/app.js#L544-L673" target="_blank">app.js:544-673</a>'
// 1. WebSocket Message Handler
// Handle content events (text or audio)
if (adkEvent.content && adkEvent.content.parts) {
    const parts = adkEvent.content.parts;

    for (const part of parts) {
        // Handle inline data (audio)
        if (part.inlineData) {
            const mimeType = part.inlineData.mimeType;
            const data = part.inlineData.data;

            // Check if this is audio PCM data and the audio player is ready
            if (mimeType && mimeType.startsWith("audio/pcm") && audioPlayerNode) {
                // Decode base64 to ArrayBuffer and send to AudioWorklet for playback
                audioPlayerNode.port.postMessage(base64ToArray(data));
            }
        }
    }
}

// Decode base64 audio data to ArrayBuffer
function base64ToArray(base64) {
    // Convert base64url to standard base64 (RFC 4648 compliance)
    // base64url uses '-' and '_' instead of '+' and '/', which are URL-safe
    let standardBase64 = base64.replace(/-/g, '+').replace(/_/g, '/');

    // Add padding '=' characters if needed
    // Base64 strings must be multiples of 4 characters
    while (standardBase64.length % 4) {
        standardBase64 += '=';
    }

    // Decode base64 string to binary string using browser API
    const binaryString = window.atob(standardBase64);
    const len = binaryString.length;
    const bytes = new Uint8Array(len);
    // Convert each character code (0-255) to a byte
    for (let i = 0; i < len; i++) {
        bytes[i] = binaryString.charCodeAt(i);
    }
    // Return the underlying ArrayBuffer (binary data)
    return bytes.buffer;
}
```

```javascript title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/audio-player.js#L5-L24" target="_blank">audio-player.js:5-24</a>'
// 2. Audio Player Setup
// Start audio player worklet
export async function startAudioPlayerWorklet() {
    // Create an AudioContext with 24kHz sample rate
    // This matches the Live API's output audio format (16-bit PCM @ 24kHz)
    // Note: Different from input rate (16kHz) - Live API outputs at higher quality
    const audioContext = new AudioContext({
        sampleRate: 24000
    });

    // Load the AudioWorklet module that will handle audio playback
    // AudioWorklet runs on audio rendering thread for smooth, low-latency playback
    const workletURL = new URL('./pcm-player-processor.js', import.meta.url);
    await audioContext.audioWorklet.addModule(workletURL);

    // Create an AudioWorkletNode using our custom PCM player processor
    // This node will receive audio data via postMessage and play it through speakers
    const audioPlayerNode = new AudioWorkletNode(audioContext, 'pcm-player-processor');

    // Connect the player node to the audio destination (speakers/headphones)
    // This establishes the audio graph: AudioWorklet → AudioContext.destination
    audioPlayerNode.connect(audioContext.destination);

    return [audioPlayerNode, audioContext];
}
```

```javascript title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/pcm-player-processor.js#L5-L76" target="_blank">pcm-player-processor.js:5-76</a>'
// 3. AudioWorklet Processor (Ring Buffer)
// AudioWorklet processor that buffers and plays PCM audio
class PCMPlayerProcessor extends AudioWorkletProcessor {
    constructor() {
        super();

        // Initialize ring buffer (24kHz x 180 seconds = ~4.3 million samples)
        // Ring buffer absorbs network jitter and ensures smooth playback
        this.bufferSize = 24000 * 180;
        this.buffer = new Float32Array(this.bufferSize);
        this.writeIndex = 0;  // Where we write new audio data
        this.readIndex = 0;   // Where we read for playback

        // Handle incoming messages from main thread
        this.port.onmessage = (event) => {
            // Reset buffer on interruption (e.g., user interrupts model response)
            if (event.data.command === 'endOfAudio') {
                this.readIndex = this.writeIndex; // Clear the buffer by jumping read to write position
                return;
            }

            // Decode Int16 array from incoming ArrayBuffer
            // The Live API sends 16-bit PCM audio data
            const int16Samples = new Int16Array(event.data);

            // Add audio data to ring buffer for playback
            this._enqueue(int16Samples);
        };
    }

    // Push incoming Int16 data into ring buffer
    _enqueue(int16Samples) {
        for (let i = 0; i < int16Samples.length; i++) {
            // Convert 16-bit integer to float in [-1.0, 1.0] required by Web Audio API
            // Divide by 32768 (max positive value for signed 16-bit int)
            const floatVal = int16Samples[i] / 32768;

            // Store in ring buffer at current write position
            this.buffer[this.writeIndex] = floatVal;
            // Move write index forward, wrapping around at buffer end (circular buffer)
            this.writeIndex = (this.writeIndex + 1) % this.bufferSize;

            // Overflow handling: if write catches up to read, move read forward
            // This overwrites oldest unplayed samples (rare, only under extreme network delay)
            if (this.writeIndex === this.readIndex) {
                this.readIndex = (this.readIndex + 1) % this.bufferSize;
            }
        }
    }

    // Called by Web Audio system automatically ~128 samples at a time
    // This runs on the audio rendering thread for precise timing
    process(inputs, outputs, parameters) {
        const output = outputs[0];
        const framesPerBlock = output[0].length;

        for (let frame = 0; frame < framesPerBlock; frame++) {
            // Write samples to output buffer (mono to stereo)
            output[0][frame] = this.buffer[this.readIndex]; // left channel
            if (output.length > 1) {
                output[1][frame] = this.buffer[this.readIndex]; // right channel (duplicate for stereo)
            }

            // Move read index forward unless buffer is empty (underflow protection)
            if (this.readIndex != this.writeIndex) {
                this.readIndex = (this.readIndex + 1) % this.bufferSize;
            }
            // If readIndex == writeIndex, we're out of data - output silence (0.0)
        }

        return true; // Keep processor alive (return false to terminate)
    }
}

registerProcessor('pcm-player-processor', PCMPlayerProcessor);
```

**주요 구현 패턴:**

1.
**Base64 디코딩**: 서버는 JSON에서 base64 인코딩된 문자열로 오디오 데이터를 전송합니다.
클라이언트는 AudioWorklet에 전달하기 전에 ArrayBuffer로 디코딩해야 합니다.
표준 base64와 base64url 인코딩을 모두 처리하세요.
2.
**24kHz 샘플 레이트**: Live API 출력 형식과 일치하도록 AudioContext를 `sampleRate: 24000`으로 생성해야 합니다(16kHz 입력과 다름).
3.
**링 버퍼 아키텍처**: 가변 네트워크 지연을 처리하고 부드러운 재생을 보장하기 위해 순환 버퍼를 사용하세요.
버퍼는 Float32 샘플을 저장하고 가장 오래된 데이터를 덮어써서 오버플로를 처리합니다.
4.
**PCM16 to Float32 변환**: Live API는 16-bit signed integer를 전송합니다.
Web Audio API에서 요구하는 [-1.0, 1.0] 범위의 Float32로 변환하려면 32768로 나누세요.
5.
**모노 to 스테레오**: 프로세서는 스테레오 출력을 위해 모노 오디오를 왼쪽 및 오른쪽 채널 모두에 복제하여 모든 오디오 장치와의 호환성을 보장합니다.
6.
**인터럽션 처리**: 인터럽션 이벤트에서 `endOfAudio` 명령을 보내 `readIndex = writeIndex`를 설정하여 버퍼를 지우고 오래된 오디오 재생을 방지합니다.
이 아키텍처는 네트워크 지터와 인터럽션을 우아하게 처리하면서 부드럽고 낮은 지연 시간의 오디오 재생을 보장합니다.
## 이미지 및 비디오 사용 방법

ADK Bidi-streaming에서 이미지와 비디오는 모두 JPEG 프레임으로 처리됩니다.
HLS, mp4 또는 H.264를 사용하는 일반적인 비디오 스트리밍과 달리, ADK는 정적 이미지와 비디오 프레임 모두를 개별 JPEG 이미지로 전송하는 간단한 프레임별 이미지 처리 접근 방식을 사용합니다.
**이미지/비디오 사양:**

- **형식**: JPEG (`image/jpeg`)
- **프레임 레이트**: 초당 1 프레임(1 FPS) 권장 최대값
- **해상도**: 768x768 픽셀 (권장)

```python title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L161-L176" target="_blank">main.py:161-176</a>'
# Decode base64 image data
image_data = base64.b64decode(json_message["data"])
mime_type = json_message.get("mimeType", "image/jpeg")

# Send image as blob
image_blob = types.Blob(
    mime_type=mime_type,
    data=image_data
)
live_request_queue.send_realtime(image_blob)
```

**적합하지 않은 용도:**

- **실시간 비디오 동작 인식** - 1 FPS는 빠른 움직임이나 동작을 캡처하기에는 너무 느림
- **라이브 스포츠 분석 또는 모션 추적** - 빠르게 움직이는 대상에 대한 시간적 해상도 부족

**이미지 처리 사용 사례 예시:**

[Shopper's Concierge 데모](https://youtu.be/LwHPYyw7u6U?si=lG9gl9aSIuu-F4ME&t=40)에서 애플리케이션은 `send_realtime()`을 사용하여 사용자가 업로드한 이미지를 전송합니다.
에이전트는 이미지에서 컨텍스트를 인식하고 전자상거래 사이트에서 관련 항목을 검색합니다.
<div class="video-grid">
  <div class="video-item">
    <div class="video-container">
<iframe width="560" height="315" src="https://www.youtube.com/embed/LwHPYyw7u6U?si=lG9gl9aSIuu-F4ME&amp;start=40" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>
    </div>
  </div>
</div>

### 클라이언트에서 이미지 입력 처리

브라우저 기반 애플리케이션에서 사용자의 웹캠에서 이미지를 캡처하여 서버로 전송하려면 MediaDevices API를 사용하여 카메라에 액세스하고, 프레임을 캔버스에 캡처한 다음 JPEG 형식으로 변환해야 합니다.
bidi-demo는 카메라 미리보기 모달을 열고, 단일 프레임을 캡처하며, base64 인코딩된 JPEG로 WebSocket 서버에 전송하는 방법을 보여줍니다.
**아키텍처:**

1.
**카메라 액세스**: `navigator.mediaDevices.getUserMedia()`를 사용하여 웹캠에 액세스
2.
**비디오 미리보기**: `<video>` 요소에 라이브 카메라 피드 표시
3.
**프레임 캡처**: 비디오 프레임을 `<canvas>`에 그리기 및 JPEG로 변환
4.
**Base64 인코딩**: 전송을 위해 캔버스를 base64 데이터 URL로 변환
5.
**WebSocket 전송**: JSON 메시지로 서버에 전송

```javascript title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/app.js#L689-731" target="_blank">app.js:689-731</a>'
// 1.
Opening Camera Preview
// Open camera modal and start preview
async function openCameraPreview() {
    try {
        // Request access to the user's webcam with 768x768 resolution
        cameraStream = await navigator.mediaDevices.getUserMedia({
            video: {
                width: { ideal: 768 },
                height: { ideal: 768 },
                facingMode: 'user'
            }
        });

        // Set the stream to the video element
        cameraPreview.srcObject = cameraStream;

        // Show the modal
        cameraModal.classList.add('show');

    } catch (error) {
        console.error('Error accessing camera:', error);
        addSystemMessage(`Failed to access camera: ${error.message}`);
    }
}

// Close camera modal and stop preview
function closeCameraPreview() {
    // Stop the camera stream
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }

    // Clear the video source
    cameraPreview.srcObject = null;

    // Hide the modal
    cameraModal.classList.remove('show');
}
```

```javascript title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/app.js#L734-L802" target="_blank">app.js:734-802</a>'
// 2.
Capturing and Sending Image
// Capture image from the live preview
function captureImageFromPreview() {
    if (!cameraStream) {
        addSystemMessage('No camera stream available');
        return;
    }

    try {
        // Create canvas to capture the frame
        const canvas = document.createElement('canvas');
        canvas.width = cameraPreview.videoWidth;
        canvas.height = cameraPreview.videoHeight;
        const context = canvas.getContext('2d');

        // Draw current video frame to canvas
        context.drawImage(cameraPreview, 0, 0, canvas.width, canvas.height);

        // Convert canvas to data URL for display
        const imageDataUrl = canvas.toDataURL('image/jpeg', 0.85);

        // Display the captured image in the chat
        const imageBubble = createImageBubble(imageDataUrl, true);
        messagesDiv.appendChild(imageBubble);

        // Convert canvas to blob for sending to server
        canvas.toBlob((blob) => {
            // Convert blob to base64 for sending to server
            const reader = new FileReader();
            reader.onloadend = () => {
                // Remove data:image/jpeg;base64, prefix
                const base64data = reader.result.split(',')[1];
                sendImage(base64data);
            };
            reader.readAsDataURL(blob);
        }, 'image/jpeg', 0.85);

        // Close the camera modal
        closeCameraPreview();

    } catch (error) {
        console.error('Error capturing image:', error);
        addSystemMessage(`Failed to capture image: ${error.message}`);
    }
}

// Send image to server
function sendImage(base64Image) {
    if (websocket && websocket.readyState === WebSocket.OPEN) {
        const jsonMessage = JSON.stringify({
            type: "image",
            data: base64Image,
            mimeType: "image/jpeg"
        });
        websocket.send(jsonMessage);
        console.log("[CLIENT TO AGENT] Sent image");
    }
}
```

**주요 구현 세부사항:**

1.
**768x768 해상도**: 권장 사양과 일치하도록 768x768의 이상적인 해상도를 요청하세요.
브라우저는 가장 가까운 사용 가능한 해상도를 제공합니다.
2.
**사용자 향 카메라**: `facingMode: 'user'` 제약 조건은 모바일 장치에서 전면 카메라를 선택하며, 셀카 캡처에 적합합니다.
3.
**캔버스 프레임 캡처**: 라이브 비디오 스트림에서 단일 프레임을 캡처하기 위해 `canvas.getContext('2d').drawImage()`를 사용하세요.
이는 현재 비디오 프레임의 정적 스냅샷을 생성합니다.
4.
**JPEG 압축**: `toDataURL()` 및 `toBlob()`의 두 번째 매개변수는 품질(0.0 ~ 1.0)입니다.
0.85를 사용하면 파일 크기를 관리 가능하게 유지하면서 좋은 품질을 제공합니다.
5.
**이중 출력**: 코드는 즉각적인 UI 표시를 위한 데이터 URL과 효율적인 base64 인코딩을 위한 blob을 모두 생성하여 반응형 사용자 피드백을 위한 패턴을 보여줍니다.
6.
**리소스 정리**: 카메라를 닫을 때 항상 `getTracks().forEach(track => track.stop())`를 호출하여 하드웨어 리소스를 해제하고 카메라 표시등을 끄세요.
7.
**Base64 인코딩**: FileReader는 blob을 데이터 URL(`data:image/jpeg;base64,<data>`)로 변환합니다.
쉼표로 분할하고 두 번째 부분을 가져와 접두사 없이 base64 데이터만 가져옵니다.
이 구현은 미리보기, 단일 프레임 캡처 및 Live API에서 처리하기 위한 서버로의 효율적인 전송을 포함한 사용자 친화적인 카메라 인터페이스를 제공합니다.
### 커스텀 비디오 스트리밍 도구 지원

ADK는 스트리밍 세션 중에 비디오 프레임을 처리하기 위한 특수 도구 지원을 제공합니다.
동기적으로 실행되는 일반 도구와 달리, 스트리밍 도구는 모델이 응답을 계속 생성하는 동안 비동기적으로 비디오 프레임을 생성할 수 있습니다.
**스트리밍 도구 라이프사이클:**

1.
**시작**: 모델이 호출할 때 ADK가 비동기 생성기 함수를 호출
2.
**스트리밍**: 함수가 `AsyncGenerator`를 통해 결과를 지속적으로 생성
3.
**중지**: ADK는 다음 경우에 생성기 작업을 취소합니다:
   - 모델이 제공한 `stop_streaming()` 함수를 호출할 때
   - 세션이 종료될 때
   - 오류가 발생할 때

**중요**: 모델이 스트리밍 작업을 명시적으로 중지할 수 있도록 `stop_streaming(function_name: str)` 함수를 도구로 제공해야 합니다.
비디오 프레임을 처리하고 모델에 생성하는 커스텀 비디오 스트리밍 도구를 구현하려면 [Streaming Tools 문서](https://google.github.io/adk-docs/streaming/streaming-tools/)를 참조하세요.
## 오디오 모델 아키텍처 이해

Live API로 음성 애플리케이션을 구축할 때 가장 중요한 결정 중 하나는 올바른 오디오 모델 아키텍처를 선택하는 것입니다.
Live API는 오디오 처리를 위해 두 가지 근본적으로 다른 유형의 모델을 지원합니다: **Native Audio**와 **Half-Cascade**.
이러한 모델 아키텍처는 오디오 입력을 처리하고 오디오 출력을 생성하는 방식이 다르며, 이는 응답 자연스러움, 도구 실행 안정성, 지연 시간 특성 및 전체 사용 사례 적합성에 직접적인 영향을 미칩니다.
이러한 아키텍처를 이해하면 자연스러운 대화형 AI, 프로덕션 안정성 또는 특정 기능 가용성을 우선시하는지에 관계없이 애플리케이션 요구사항에 따라 정보에 입각한 모델 선택 결정을 내리는 데 도움이 됩니다.
### Native Audio 모델

모델이 중간 텍스트 변환 없이 오디오 입력을 처리하고 오디오 출력을 직접 생성하는 완전히 통합된 엔드투엔드 오디오 모델 아키텍처입니다.
이 접근 방식은 자연스러운 운율로 더 인간적인 음성을 가능하게 합니다.
| Audio Model Architecture | Platform | Model | Notes |
|-------------------|----------|-------|-------|
| Native Audio | Gemini Live API | [gemini-2.5-flash-native-audio-preview-09-2025](https://ai.google.dev/gemini-api/docs/models#gemini-2.5-flash-live) |Publicly available|
| Native Audio | Vertex AI Live API | [gemini-live-2.5-flash-preview-native-audio-09-2025](https://cloud.google.com/vertex-ai/generative-ai/docs/models/gemini/2-5-flash-live-api) | Public preview |

**주요 특징:**

- **엔드투엔드 오디오 처리**: 중간에 텍스트로 변환하지 않고 오디오 입력을 처리하고 오디오 출력을 직접 생성
- **자연스러운 운율**: 더 인간적인 음성 패턴, 억양 및 감정 표현력 생성
- **확장된 음성 라이브러리**: 모든 half-cascade 음성과 Text-to-Speech (TTS) 서비스의 추가 음성 지원
- **자동 언어 감지**: 명시적 구성 없이 대화 컨텍스트에서 언어 결정
- **고급 대화 기능**:
  - **[Affective dialog](#proactivity-and-affective-dialog)**: 감정적 신호를 감지하여 입력 표현 및 톤에 맞게 응답 스타일 조정
  - **[Proactive audio](#proactivity-and-affective-dialog)**: 응답 시점을 능동적으로 결정하고, 제안을 제공하거나 관련 없는 입력을 무시할 수 있음
  - **Dynamic thinking**: 사고 요약 및 동적 사고 예산 지원
- **AUDIO 전용 응답 모달리티**: `RunConfig`로 TEXT 응답 모달리티를 지원하지 않아 초기 응답 시간이 느려짐

### Half-Cascade 모델

Native 오디오 입력 처리와 text-to-speech (TTS) 출력 생성을 결합한 하이브리드 아키텍처입니다.
일부 문서에서는 "Cascaded" 모델이라고도 합니다.
오디오 입력은 네이티브로 처리되지만 응답은 먼저 텍스트로 생성된 다음 음성으로 변환됩니다.
이 분리는 프로덕션 환경에서 더 나은 안정성과 더 강력한 도구 실행을 제공합니다.
| Audio Model Architecture | Platform | Model | Notes |
|-------------------|----------|-------|-------|
| Half-Cascade | Gemini Live API | [gemini-2.0-flash-live-001](https://ai.google.dev/gemini-api/docs/models#gemini-2.0-flash-live) | Will be deprecated on December 09, 2025 |
| Half-Cascade | Vertex AI Live API | [gemini-live-2.5-flash](https://cloud.google.com/vertex-ai/generative-ai/docs/models/gemini/2-5-flash#2.5-flash) | Private GA, not publicly available |

**주요 특징:**

- **하이브리드 아키텍처**: Native 오디오 입력 처리와 TTS 기반 오디오 출력 생성 결합
- **TEXT 응답 모달리티 지원**: AUDIO 외에 `RunConfig`로 TEXT 응답 모달리티를 지원하여 텍스트 전용 사용 사례에 대해 훨씬 빠른 응답 가능
- **명시적 언어 제어**: `speech_config.language_code`를 통한 수동 언어 코드 구성 지원
- **검증된 TTS 품질**: 일관된 오디오 출력을 위해 검증된 text-to-speech 기술 활용
- **지원되는 음성**: Puck, Charon, Kore, Fenrir, Aoede, Leda, Orus, Zephyr (8개의 사전 구축된 음성)

### 모델 이름 처리 방법

ADK 애플리케이션을 구축할 때 사용할 모델을 지정해야 합니다.
권장 접근 방식은 모델 구성에 환경 변수를 사용하는 것으로, 모델 가용성과 명명이 시간이 지남에 따라 변경되더라도 유연성을 제공합니다.
**권장 패턴:**

```python
import os
from google.adk.agents import Agent

# 합리적인 기본값으로 환경 변수 사용
agent = Agent(
    name="my_agent",
    model=os.getenv("DEMO_AGENT_MODEL", "gemini-2.5-flash-native-audio-preview-09-2025"),
    tools=[...],
    instruction="..."
)
```

**환경 변수를 사용하는 이유:**

- **모델 가용성 변경**: 모델이 정기적으로 출시, 업데이트 및 사용 중단됨 (예: `gemini-2.0-flash-live-001`은 2025년 12월 9일에 사용 중단 예정)
- **플랫폼별 이름**: Gemini Live API와 Vertex AI Live API는 동일한 기능에 대해 다른 모델 명명 규칙을 사용
- **쉬운 전환**: `.env` 파일을 업데이트하여 코드를 수정하지 않고 모델 변경
- **환경별 구성**: 개발, 스테이징 및 프로덕션에 대해 다른 모델 사용

**Configuration in `.env` file:**

```bash
# For Gemini Live API (publicly available)
DEMO_AGENT_MODEL=gemini-2.5-flash-native-audio-preview-09-2025

# For Vertex AI Live API (if using Vertex AI)
# DEMO_AGENT_MODEL=gemini-live-2.5-flash-preview-native-audio-09-2025
```

**올바른 모델 선택:**

1.
**플랫폼 선택**: Gemini Live API(공개) 또는 Vertex AI Live API(엔터프라이즈) 중 결정
2.
**아키텍처 선택**:
   - 고급 기능이 있는 자연스러운 대화형 AI의 경우 Native Audio
   - 도구 실행이 있는 프로덕션 안정성의 경우 Half-Cascade
3.
**현재 가용성 확인**: 위의 모델 테이블과 공식 문서 참조
4.
**환경 변수 구성**: `.env` 파일에서 `DEMO_AGENT_MODEL` 설정 (참조: [`agent.py:11-16`](https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/google_search_agent/agent.py#L11-L16) 및 [`main.py:83-96`](https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/main.py#L83-L96))

### Live API 모델 호환성 및 가용성

Live API 모델 호환성 및 가용성에 대한 최신 정보는 다음을 참조하세요:

- **Gemini Live API 모델**: [Gemini 모델 문서](https://ai.google.dev/gemini-api/docs/models/gemini) 참조
- **Vertex AI Live API 모델**: [Vertex AI 모델 문서](https://cloud.google.com/vertex-ai/generative-ai/docs/learn/models) 참조

프로덕션에 배포하기 전에 항상 공식 문서에서 모델 가용성 및 기능 지원을 확인하세요.
## 오디오 전사

Live API는 사용자 입력과 모델 출력 모두에 대해 음성을 텍스트로 자동 변환하는 내장 오디오 전사 기능을 제공합니다.
이를 통해 외부 전사 서비스가 필요 없고 실시간 자막, 대화 로깅 및 접근성 기능을 사용할 수 있습니다.
ADK는 `RunConfig`를 통해 이러한 기능을 노출하여 오디오 방향 중 하나 또는 둘 다에 대해 전사를 활성화할 수 있습니다.
!!! note "출처"

    [Gemini Live API - Audio transcriptions](https://ai.google.dev/gemini-api/docs/live-guide#audio-transcriptions)

**구성:**

```python
from google.genai import types
from google.adk.agents.run_config import RunConfig

# 기본 동작: 오디오 전사는 기본적으로 활성화됨
# 입력 및 출력 전사가 자동으로 구성됨
run_config = RunConfig(
    response_modalities=["AUDIO"]
    # input_audio_transcription은 기본적으로 AudioTranscriptionConfig()
    # output_audio_transcription은 기본적으로 AudioTranscriptionConfig()
)

# 전사를 명시적으로 비활성화:
run_config = RunConfig(
    response_modalities=["AUDIO"],
    input_audio_transcription=None,   # 사용자 입력 전사를 명시적으로 비활성화
    output_audio_transcription=None   # 모델 출력 전사를 명시적으로 비활성화
)

# 입력 전사만 활성화 (출력 비활성화):
run_config = RunConfig(
    response_modalities=["AUDIO"],
    input_audio_transcription=types.AudioTranscriptionConfig(),  # 명시적으로 활성화 (기본값과 중복)
    output_audio_transcription=None  # 명시적으로 비활성화
)

# 출력 전사만 활성화 (입력 비활성화):
run_config = RunConfig(
    response_modalities=["AUDIO"],
    input_audio_transcription=None,  # 명시적으로 비활성화
    output_audio_transcription=types.AudioTranscriptionConfig()  # 명시적으로 활성화 (기본값과 중복)
)
```

**이벤트 구조:**

전사는 `Event` 객체의 `types.Transcription` 객체로 전달됩니다:

```python
from dataclasses import dataclass
from typing import Optional
from google.genai import types

@dataclass
class Event:
    content: Optional[Content]  # 오디오/텍스트 콘텐츠
    input_transcription: Optional[types.Transcription]  # 사용자 음성 → 텍스트
    output_transcription: Optional[types.Transcription]  # 모델 음성 → 텍스트
    # ... 기타 필드
```

!!! note "더 알아보기"

    전체 Event 구조는 [Part 3: The Event Class](part3.md#the-event-class)를 참조하세요.
각 `Transcription` 객체에는 두 가지 속성이 있습니다:
- **`.text`**: 전사된 텍스트 (문자열)
- **`.finished`**: 전사가 완료되었는지(True) 또는 부분적인지(False)를 나타내는 부울

**전사 전달 방식:**

전사는 콘텐츠 부분이 아닌 이벤트 스트림의 별도 필드로 도착합니다.
전사 데이터에 액세스할 때 항상 방어적 null 검사를 사용하세요:

**전사 처리:**

```python
from google.adk.runners import Runner

# ... runner 설정 코드 ...

async for event in runner.run_live(...):
    # 사용자 음성 전사 (입력 오디오에서)
    if event.input_transcription:  # 첫 번째 확인: 전사 객체 존재
        # 전사 텍스트 및 상태 액세스
        user_text = event.input_transcription.text
        is_finished = event.input_transcription.finished

        # 두 번째 확인: 텍스트가 None이 아니고 비어 있지 않음
        # 이는 전사가 진행 중이거나 비어 있는 경우를 처리
        if user_text and user_text.strip():
            print(f"User said: {user_text} (finished: {is_finished})")

            # 자막 업데이트 로직
            update_caption(user_text, is_user=True, is_final=is_finished)

    # 모델 음성 전사 (출력 오디오에서)
    if event.output_transcription:  # 첫 번째 확인: 전사 객체 존재
        model_text = event.output_transcription.text
        is_finished = event.output_transcription.finished

        # 두 번째 확인: 텍스트가 None이 아니고 비어 있지 않음
        # 이는 전사가 진행 중이거나 비어 있는 경우를 처리
        if model_text and model_text.strip():
            print(f"Model said: {model_text} (finished: {is_finished})")

            # 자막 업데이트 로직
            update_caption(model_text, is_user=False, is_final=is_finished)
```

!!! tip "전사 Null 검사 모범 사례"

    전사에 대해 항상 두 단계 null 검사를 사용하세요:

    1.
전사 객체가 존재하는지 확인 (`if event.input_transcription`)
    2.
텍스트가 비어 있지 않은지 확인 (`if user_text and user_text.strip()`)

    이 패턴은 `None` 값으로 인한 오류를 방지하고 비어 있을 수 있는 부분 전사를 처리합니다.
### 클라이언트에서 오디오 전사 처리

웹 애플리케이션에서 전사 이벤트는 서버에서 브라우저로 전달되고 UI에 렌더링되어야 합니다.
bidi-demo는 서버가 모든 ADK 이벤트(전사 이벤트 포함)를 WebSocket 클라이언트로 전달하고, 클라이언트가 부분 전사와 완료된 전사를 구분하는 시각적 표시가 있는 음성 버블로 전사를 표시하는 패턴을 보여줍니다.
**아키텍처:**

1.
**서버 측**: WebSocket을 통해 전사 이벤트 전달 (이전 섹션에서 이미 표시됨)
2.
**클라이언트 측**: WebSocket에서 `inputTranscription` 및 `outputTranscription` 이벤트 처리
3.
**UI 렌더링**: 타이핑 표시기가 있는 부분 전사 표시, `finished: true`일 때 최종화

```javascript title='Demo implementation: <a href="https://github.com/google/adk-samples/blob/main/python/agents/bidi-demo/app/static/js/app.js#L438-L525" target="_blank">app.js:438-525</a>'
// Handle input transcription (user's spoken words)
if (adkEvent.inputTranscription && adkEvent.inputTranscription.text) {
    const transcriptionText = adkEvent.inputTranscription.text;
    const isFinished = adkEvent.inputTranscription.finished;

    if (transcriptionText) {
        if (currentInputTranscriptionId == null) {
            // Create new transcription bubble
            currentInputTranscriptionId = Math.random().toString(36).substring(7);
            currentInputTranscriptionElement = createMessageBubble(
                transcriptionText,
                true,  // isUser
                !isFinished  // isPartial
            );
            currentInputTranscriptionElement.id = currentInputTranscriptionId;
            currentInputTranscriptionElement.classList.add("transcription");
            messagesDiv.appendChild(currentInputTranscriptionElement);
        } else {
            // Update existing transcription bubble
            if (currentOutputTranscriptionId == null && currentMessageId == null) {
                // Accumulate input transcription text (Live API sends incremental pieces)
                const existingText = currentInputTranscriptionElement
                    .querySelector(".bubble-text").textContent;
                const cleanText = existingText.replace(/\.\.\.$/, '');
                const accumulatedText = cleanText + transcriptionText;
                updateMessageBubble(
                    currentInputTranscriptionElement,
                    accumulatedText,
                    !isFinished
                );
            }
        }

        // If transcription is finished, reset the state
        if (isFinished) {
            currentInputTranscriptionId = null;
            currentInputTranscriptionElement = null;
        }
    }
}

// Handle output transcription (model's spoken words)
if (adkEvent.outputTranscription && adkEvent.outputTranscription.text) {
    const transcriptionText = adkEvent.outputTranscription.text;
    const isFinished = adkEvent.outputTranscription.finished;

    if (transcriptionText) {
        // Finalize any active input transcription when model starts responding
        if (currentInputTranscriptionId != null && currentOutputTranscriptionId == null) {
            const textElement = currentInputTranscriptionElement
                .querySelector(".bubble-text");
            const typingIndicator = textElement.querySelector(".typing-indicator");
            if (typingIndicator) {
                typingIndicator.remove();
            }
            currentInputTranscriptionId = null;
            currentInputTranscriptionElement = null;
        }

        if (currentOutputTranscriptionId == null) {
            // Create new transcription bubble for model
            currentOutputTranscriptionId = Math.random().toString(36).substring(7);
            currentOutputTranscriptionElement = createMessageBubble(
                transcriptionText,
                false,  // isUser
                !isFinished  // isPartial
            );
            currentOutputTranscriptionElement.id = currentOutputTranscriptionId;
            currentOutputTranscriptionElement.classList.add("transcription");
            messagesDiv.appendChild(currentOutputTranscriptionElement);
        } else {
            // Update existing transcription bubble
            const existingText = currentOutputTranscriptionElement
                .querySelector(".bubble-text").textContent;
            const cleanText = existingText.replace(/\.\.\.$/, '');
            updateMessageBubble(
                currentOutputTranscriptionElement,
                cleanText + transcriptionText,
                !isFinished
            );
        }

        // If transcription is finished, reset the state
        if (isFinished) {
            currentOutputTranscriptionId = null;
            currentOutputTranscriptionElement = null;
        }
    }
}
```

**주요 구현 패턴:**

1.
**증분 텍스트 누적**: Live API는 여러 청크로 전사를 전송할 수 있습니다.
기존 콘텐츠에 새 조각을 추가하여 텍스트를 누적하세요:
   ```javascript
   const accumulatedText = cleanText + transcriptionText;
   ```

2.
**부분 vs 완료 상태**: `finished` 플래그를 사용하여 타이핑 표시기를 표시할지 여부를 결정:
   - `finished: false` → 타이핑 표시기 표시 (예: "...")
   - `finished: true` → 타이핑 표시기 제거, 버블 최종화

3.
**버블 상태 관리**: ID를 사용하여 입력 및 출력에 대해 현재 전사 버블을 별도로 추적합니다.
새로운 전사를 시작할 때만 새 버블을 생성:
   ```javascript
   if (currentInputTranscriptionId == null) {
       // 새 버블 생성
   } else {
       // 기존 버블 업데이트
   }
   ```

4.
**턴 조정**: 모델이 응답을 시작할 때(첫 번째 출력 전사 도착) 활성 입력 전사를 최종화하여 겹치는 업데이트를 방지합니다.
이 패턴은 스트리밍 업데이트, 턴 전환 및 사용자에 대한 시각적 피드백을 적절히 처리하여 부드러운 실시간 전사 표시를 보장합니다.
### 멀티 에이전트 전사 요구사항

멀티 에이전트 시나리오(`sub_agents`가 있는 에이전트)의 경우, ADK는 `RunConfig` 설정과 관계없이 자동으로 오디오 전사를 활성화합니다.
이 자동 동작은 텍스트 전사가 에이전트 간에 대화 컨텍스트를 전달하는 데 사용되는 에이전트 전송 기능에 필요합니다.
**자동 활성화 동작:**

에이전트에 `sub_agents`가 정의되어 있으면, ADK의 `run_live()` 메서드는 **명시적으로 `None`으로 설정하더라도** 입력 및 출력 오디오 전사를 자동으로 활성화합니다.
이는 다음 에이전트에 텍스트 컨텍스트를 제공하여 에이전트 전송이 올바르게 작동하도록 보장합니다.
**이것이 중요한 이유:**

1.
**비활성화 불가**: 멀티 에이전트 시나리오에서 전사를 끌 수 없음
2.
**기능에 필요**: 텍스트 컨텍스트 없이는 에이전트 전송이 작동하지 않음
3.
**개발자에게 투명**: 전사 이벤트가 자동으로 사용 가능
4.
**데이터 처리 계획**: 애플리케이션이 처리해야 하는 전사 이벤트를 받게 됨

**구현 세부사항:**

자동 활성화는 다음 두 조건이 모두 충족될 때 `Runner.run_live()`에서 발생합니다:
- 에이전트에 `sub_agents`가 정의됨
- `LiveRequestQueue`가 제공됨 (양방향 스트리밍 모드)

!!! note "출처"

    [`runners.py:1236-1253`](https://github.com/google/adk-python/blob/main/src/google/adk/runners.py#L1236-L1253)

## 음성 구성 (Speech Config)

Live API는 오디오 응답을 생성할 때 모델이 어떻게 들리는지 사용자 정의할 수 있는 음성 구성 기능을 제공합니다.
ADK는 두 가지 수준에서 음성 구성을 지원합니다: **에이전트 레벨** (에이전트별 음성 설정) 및 **세션 레벨** (RunConfig를 통한 전역 음성 설정).
이를 통해 다른 에이전트가 다른 음성으로 말할 수 있는 정교한 멀티 에이전트 시나리오와 일관된 음성 특성을 가진 단일 에이전트 애플리케이션을 모두 가능하게 합니다.
!!! note "출처"

    [Gemini Live API - Capabilities Guide](https://ai.google.dev/gemini-api/docs/live-guide)

### 에이전트 레벨 구성

음성 설정이 포함된 커스텀 `Gemini` LLM 인스턴스를 생성한 다음 해당 인스턴스를 `Agent`에 전달하여 에이전트별로 `speech_config`를 구성할 수 있습니다.
이는 서로 다른 에이전트가 서로 다른 페르소나나 역할을 나타내는 멀티 에이전트 워크플로우에서 특히 유용합니다.
**구성:**

```python
from google.genai import types
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.tools import google_search

# Create a Gemini instance with custom speech config
custom_llm = Gemini(
    model="gemini-2.5-flash-native-audio-preview-09-2025",
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name="Puck"
            )
        ),
        language_code="en-US"
    )
)

# Pass the Gemini instance to the agent
agent = Agent(
    model=custom_llm,
    tools=[google_search],
    instruction="You are a helpful assistant."
)
```

### RunConfig 레벨 구성

세션의 모든 에이전트에 기본 음성 구성을 적용하기 위해 RunConfig에서 `speech_config`를 설정할 수도 있습니다.
단일 에이전트 애플리케이션이나 모든 에이전트에서 일관된 음성을 원할 때 유용합니다.
**구성:**

```python
from google.genai import types
from google.adk.agents.run_config import RunConfig

run_config = RunConfig(
    response_modalities=["AUDIO"],
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name="Kore"
            )
        ),
        language_code="en-US"
    )
)
```

### 구성 우선순위

에이전트 레벨(`Gemini` 인스턴스를 통해)과 세션 레벨(`RunConfig`를 통해) 모두에서 `speech_config`가 제공되면, **에이전트 레벨 구성이 우선순위를 가집니다**.
이를 통해 RunConfig에서 기본 음성을 설정하면서 특정 에이전트에 대해 이를 재정의할 수 있습니다.
**우선순위 규칙:**

1.
**Gemini 인스턴스에 `speech_config`가 있음**: Gemini의 음성 구성을 사용 (최우선 순위)
2.
**RunConfig에 `speech_config`가 있음**: RunConfig의 음성 구성을 사용
3.
**둘 다 지정되지 않음**: Live API 기본 음성 사용 (최하위 우선순위)

**예제:**

```python
from google.genai import types
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.agents.run_config import RunConfig
from google.adk.tools import google_search

# Create Gemini instance with custom voice
custom_llm = Gemini(
    model="gemini-2.5-flash-native-audio-preview-09-2025",
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name="Puck"  # Agent-level: highest priority
            )
        )
    )
)

# Agent uses the Gemini instance with custom voice
agent = Agent(
    model=custom_llm,
    tools=[google_search],
    instruction="You are a helpful assistant."
)

# RunConfig with default voice (will be overridden by agent's Gemini config)
run_config = RunConfig(
    response_modalities=["AUDIO"],
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name="Kore"  # This is overridden for the agent above
            )
        )
    )
)
```

### 멀티 에이전트 음성 구성

멀티 에이전트 워크플로우의 경우, 서로 다른 `speech_config` 값을 가진 별도의 `Gemini` 인스턴스를 생성하여 서로 다른 에이전트에 서로 다른 음성을 할당할 수 있습니다.
이를 통해 각 에이전트가 고유한 음성 개성을 가진 더 자연스럽고 구별 가능한 대화를 만들 수 있습니다.
**멀티 에이전트 예제:**

```python
from google.genai import types
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.agents.run_config import RunConfig

# Customer service agent with a friendly voice
customer_service_llm = Gemini(
    model="gemini-2.5-flash-native-audio-preview-09-2025",
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name="Aoede"  # Friendly, warm voice
            )
        )
    )
)

customer_service_agent = Agent(
    name="customer_service",
    model=customer_service_llm,
    instruction="You are a friendly customer service representative."
)

# Technical support agent with a professional voice
technical_support_llm = Gemini(
    model="gemini-2.5-flash-native-audio-preview-09-2025",
    speech_config=types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(
                voice_name="Charon"  # Professional, authoritative voice
            )
        )
    )
)

technical_support_agent = Agent(
    name="technical_support",
    model=technical_support_llm,
    instruction="You are a technical support specialist."
)

# Root agent that coordinates the workflow
root_agent = Agent(
    name="root_agent",
    model="gemini-2.5-flash-native-audio-preview-09-2025",
    instruction="Coordinate customer service and technical support.",
    sub_agents=[customer_service_agent, technical_support_agent]
)

# RunConfig without speech_config - each agent uses its own voice
run_config = RunConfig(
    response_modalities=["AUDIO"]
)
```

이 예제에서 고객 서비스 에이전트가 말할 때 사용자는 "Aoede" 음성을 듣습니다.
기술 지원 에이전트가 인계받으면 사용자는 "Charon" 음성을 듣습니다.
이를 통해 더 매력적이고 자연스러운 멀티 에이전트 경험을 만들 수 있습니다.
### 구성 매개변수

**`voice_config`**: 오디오 생성에 사용할 사전 구축된 음성을 지정
- 중첩된 `VoiceConfig` 및 `PrebuiltVoiceConfig` 객체를 통해 구성
- `voice_name`: 사전 구축된 음성의 문자열 식별자 (예: "Kore", "Puck", "Charon")

**`language_code`**: 음성 합성을 위한 ISO 639 언어 코드 (예: "en-US", "ja-JP")
- 합성된 음성의 언어 및 지역 억양을 결정
- **모델별 동작:**
  - **Half-Cascade 모델**: TTS 출력에 지정된 `language_code` 사용
  - **Native Audio 모델**: `language_code`를 무시하고 대화 컨텍스트에서 자동으로 언어를 결정할 수 있음.
지원 여부는 모델별 문서를 참조하세요.
### 사용 가능한 음성

사용 가능한 음성은 모델 아키텍처에 따라 다릅니다.
특정 모델에 사용 가능한 음성을 확인하려면:
- 전체 목록은 [Gemini Live API 문서](https://ai.google.dev/gemini-api/docs/live-guide)를 참조하세요
- 프로덕션에 배포하기 전에 개발 환경에서 음성 구성을 테스트하세요
- 지원되지 않는 음성인 경우 Live API가 오류를 반환합니다

**Half-cascade 모델**은 다음 음성을 지원합니다:
- Puck
- Charon
- Kore
- Fenrir
- Aoede
- Leda
- Orus
- Zephyr

**Native Audio 모델**은 모든 half-cascade 음성과 Text-to-Speech (TTS) 서비스의 추가 음성을 포함하는 확장된 음성 목록을 지원합니다.
Native Audio 모델에서 지원하는 전체 음성 목록은:
- [Gemini Live API 문서](https://ai.google.dev/gemini-api/docs/live-guide#available-voices)를 참조하세요
- 또는 Native Audio 모델도 지원하는 [Text-to-Speech 음성 목록](https://cloud.google.com/text-to-speech/docs/voices)을 확인하세요

확장된 음성 목록은 half-cascade 모델과 비교하여 음성 특성, 억양 및 언어에 대한 더 많은 옵션을 제공합니다.
### 플랫폼 가용성

음성 구성은 두 플랫폼 모두에서 지원되지만, 음성 가용성은 다를 수 있습니다:

**Gemini Live API:**

- ✅ 문서화된 음성 옵션으로 완전히 지원됨
- ✅ Half-cascade 모델: 8개 음성 (Puck, Charon, Kore, Fenrir, Aoede, Leda, Orus, Zephyr)
- ✅ Native Audio 모델: 확장된 음성 목록 ([문서](https://ai.google.dev/gemini-api/docs/live-guide) 참조)

**Vertex AI Live API:**

- ✅ 음성 구성 지원됨
- ⚠️ **플랫폼별 차이**: 음성 가용성이 Gemini Live API와 다를 수 있음
- ⚠️ **검증 필요**: 지원되는 음성의 현재 목록은 [Vertex AI 문서](https://cloud.google.com/vertex-ai/generative-ai/docs/live-api)를 확인하세요

**모범 사례**: 개발 중에는 항상 대상 플랫폼에서 선택한 음성 구성을 테스트하세요.
플랫폼/모델 조합에서 음성이 지원되지 않는 경우, Live API는 연결 시점에 오류를 반환합니다.
### 중요 사항

- **모델 호환성**: 음성 구성은 오디오 출력 기능이 있는 Live API 모델에서만 사용 가능
- **구성 수준**: 에이전트 레벨(`Gemini(speech_config=...)`를 통해) 또는 세션 레벨(`RunConfig(speech_config=...)`)에서 `speech_config`를 설정할 수 있습니다.
에이전트 레벨 구성이 우선순위를 가집니다.
- **에이전트 레벨 사용법**: 에이전트별로 음성을 구성하려면 `speech_config`가 포함된 `Gemini` 인스턴스를 생성하고 `Agent(model=gemini_instance)`에 전달하세요
- **기본 동작**: 어느 수준에서도 `speech_config`가 지정되지 않으면 Live API는 기본 음성을 사용합니다
- **Native Audio 모델**: 대화 컨텍스트를 기반으로 자동으로 언어를 결정하며, 명시적 `language_code`는 지원되지 않을 수 있음
- **음성 가용성**: 특정 음성 이름은 모델에 따라 다를 수 있음.
선택한 모델에서 지원되는 음성은 현재 Live API 문서를 참조하세요

!!! note "더 알아보기"

    전체 RunConfig 참조는 [Part 4: Understanding RunConfig](part4.md)를 참조하세요.
## Voice Activity Detection (VAD)

Voice Activity Detection (VAD)는 사용자가 말하기 시작하고 멈추는 시점을 자동으로 감지하여 수동 제어 없이 자연스러운 턴 제어를 가능하게 하는 Live API 기능입니다.
VAD는 모든 Live API 모델에서 **기본적으로 활성화**되어 있으며, 모델이 감지된 음성 활동을 기반으로 대화 턴을 자동으로 관리할 수 있게 합니다.
!!! note "출처"

    [Gemini Live API - Voice Activity Detection](https://ai.google.dev/gemini-api/docs/live-guide#voice-activity-detection-vad)

### VAD 작동 방식

VAD가 활성화된 경우(기본값), Live API는 자동으로:

1.
**음성 시작 감지**: 사용자가 말하기 시작하는 시점을 식별
2.
**음성 종료 감지**: 사용자가 말을 멈추는 시점을 인식 (자연스러운 일시정지)
3.
**턴 제어 관리**: 사용자가 말을 마치면 모델이 응답할 수 있도록 허용
4.
**인터럽션 처리**: 주고받는 대화를 통한 자연스러운 대화 흐름 활성화

이를 통해 사용자가 말하고 있거나 말을 마쳤을 때 수동으로 신호를 보낼 필요가 없는 핸즈프리, 자연스러운 대화 경험을 만듭니다.
### VAD를 비활성화해야 하는 경우

다음 시나리오에서 자동 VAD를 비활성화해야 합니다:

- **Push-to-talk 구현**: 애플리케이션이 오디오를 보내야 하는 시점을 수동으로 제어하는 경우 (예: 시끄러운 환경이나 크로스톡이 있는 방의 오디오 상호작용 앱)
- **클라이언트 측 음성 감지**: 연속 오디오 스트리밍으로 인한 CPU 및 네트워크 오버헤드를 줄이기 위해 클라이언트 측 VAD를 사용하여 서버에 활동 신호를 보내는 애플리케이션
- **특정 UX 패턴**: 사용자가 말을 마쳤을 때 수동으로 표시해야 하는 디자인

VAD를 비활성화하면(기본적으로 활성화됨), 대화 턴을 제어하기 위해 수동 활동 신호(`ActivityStart`/`ActivityEnd`)를 사용해야 합니다.
수동 턴 제어에 대한 자세한 내용은 [Part 2: Activity Signals](part2.md#activity-signals)를 참조하세요.
### VAD 구성

**기본 동작 (VAD 활성화, 구성 불필요):**

```python
from google.adk.agents.run_config import RunConfig

# VAD는 기본적으로 활성화됨 - 명시적 구성 불필요
run_config = RunConfig(
    response_modalities=["AUDIO"]
)
```

**자동 VAD 비활성화 (수동 턴 제어 활성화):**

```python
from google.genai import types
from google.adk.agents.run_config import RunConfig

run_config = RunConfig(
    response_modalities=["AUDIO"],
    realtime_input_config=types.RealtimeInputConfig(
        automatic_activity_detection=types.AutomaticActivityDetection(
            disabled=True  # 자동 VAD 비활성화
        )
    )
)
```

### 클라이언트 측 VAD 예제

음성 지원 애플리케이션을 구축할 때 CPU 및 네트워크 오버헤드를 줄이기 위해 클라이언트 측 Voice Activity Detection (VAD)를 구현할 수 있습니다.
이 패턴은 브라우저 기반 VAD와 수동 활동 신호를 결합하여 서버로 오디오를 보낼 시점을 제어합니다.
**아키텍처:**

1.
**클라이언트 측**: 브라우저가 Web Audio API(AudioWorklet과 RMS 기반 VAD)를 사용하여 음성 활동 감지
2.
**신호 조정**: 음성이 감지되면 `activity_start` 전송, 음성이 멈추면 `activity_end` 전송
3.
**오디오 스트리밍**: 활성 음성 기간 동안에만 오디오 청크 전송
4.
**서버 구성**: 클라이언트가 감지를 처리하므로 자동 VAD 비활성화

#### 서버 측 구성

**구성:**

```python
from fastapi import FastAPI, WebSocket
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.agents.live_request_queue import LiveRequestQueue
from google.genai import types

# Configure RunConfig to disable automatic VAD
run_config = RunConfig(
    streaming_mode=StreamingMode.BIDI,
    response_modalities=["AUDIO"],
    realtime_input_config=types.RealtimeInputConfig(
        automatic_activity_detection=types.AutomaticActivityDetection(
            disabled=True  # Client handles VAD
        )
    )
)
```

#### WebSocket 업스트림 작업

**구현:**

```python
async def upstream_task(websocket: WebSocket, live_request_queue: LiveRequestQueue):
    """Receives audio and activity signals from client."""
    try:
        while True:
            # Receive JSON message from WebSocket
            message = await websocket.receive_json()

            if message.get("type") == "activity_start":
                # Client detected voice - signal the model
                live_request_queue.send_activity_start()

            elif message.get("type") == "activity_end":
                # Client detected silence - signal the model
                live_request_queue.send_activity_end()

            elif message.get("type") == "audio":
                # Stream audio chunk to the model
                import base64
                audio_data = base64.b64decode(message["data"])
                audio_blob = types.Blob(
                    mime_type="audio/pcm;rate=16000",
                    data=audio_data
                )
                live_request_queue.send_realtime(audio_blob)

    except WebSocketDisconnect:
        live_request_queue.close()
```

#### 클라이언트 측 VAD 구현

**구현:**

```javascript
// vad-processor.js - AudioWorklet processor for voice detection
class VADProcessor extends AudioWorkletProcessor {
    constructor() {
        super();
        this.threshold = 0.05;  // Adjust based on environment
    }

    process(inputs, outputs, parameters) {
        const input = inputs[0];
        if (input && input.length > 0) {
            const channelData = input[0];
            let sum = 0;

            // Calculate RMS (Root Mean Square)
            for (let i = 0; i < channelData.length; i++) {
                sum += channelData[i] ** 2;
            }
            const rms = Math.sqrt(sum / channelData.length);

            // Signal voice detection status
            this.port.postMessage({
                voice: rms > this.threshold,
                rms: rms
            });
        }
        return true;
    }
}
registerProcessor('vad-processor', VADProcessor);
```

#### 클라이언트 측 조정

**VAD 신호 조정:**

```javascript
// Main application logic
let isSilence = true;
let lastVoiceTime = 0;
const SILENCE_TIMEOUT = 2000;  // 2 seconds of silence before sending activity_end

// Set up VAD processor
const vadNode = new AudioWorkletNode(audioContext, 'vad-processor');
vadNode.port.onmessage = (event) => {
    const { voice, rms } = event.data;

    if (voice) {
        // Voice detected
        if (isSilence) {
            // Transition from silence to speech - send activity_start
            websocket.send(JSON.stringify({ type: "activity_start" }));
            isSilence = false;
        }
        lastVoiceTime = Date.now();
    } else {
        // No voice detected - check if silence timeout exceeded
        if (!isSilence && Date.now() - lastVoiceTime > SILENCE_TIMEOUT) {
            // Sustained silence - send activity_end
            websocket.send(JSON.stringify({ type: "activity_end" }));
            isSilence = true;
        }
    }
};

// Set up audio recorder to stream chunks
audioRecorderNode.port.onmessage = (event) => {
    const audioData = event.data;  // Float32Array

    // Only send audio when voice is detected
    if (!isSilence) {
        // Convert to PCM16 and send to server
        const pcm16 = convertFloat32ToPCM(audioData);
        const base64Audio = arrayBufferToBase64(pcm16);

        websocket.send(JSON.stringify({
            type: "audio",
            mime_type: "audio/pcm;rate=16000",
            data: base64Audio
        }));
    }
};
```

**주요 구현 세부사항:**

1.
**RMS 기반 음성 감지**: AudioWorklet 프로세서는 음성 활동을 감지하기 위해 오디오 샘플의 Root Mean Square (RMS)를 계산합니다.
RMS는 음성과 침묵을 구별할 수 있는 간단하지만 효과적인 오디오 에너지 측정값을 제공합니다.
2.
**조정 가능한 임계값**: `threshold` 값(예제에서는 0.05)은 환경에 따라 조정할 수 있습니다.
낮은 임계값은 더 민감하지만(조용한 음성을 감지하지만 배경 소음에서도 트리거될 수 있음), 높은 임계값은 더 큰 음성이 필요합니다.
3.
**침묵 타임아웃**: 음성의 자연스러운 일시정지 중에 턴이 조기에 종료되는 것을 방지하기 위해 `activity_end`를 보내기 전에 타임아웃(예: 2000ms)을 사용하세요.
이를 통해 더 자연스러운 대화 흐름을 만듭니다.
4.
**상태 관리**: 침묵과 음성 간의 전환을 감지하기 위해 `isSilence` 상태를 추적합니다.
침묵→음성 전환 시에만 `activity_start`를 보내고, 지속적인 침묵 후에만 `activity_end`를 보냅니다.
5.
**조건부 오디오 스트리밍**: 대역폭을 줄이기 위해 `!isSilence`일 때만 오디오 청크를 보냅니다.
대화의 음성-침묵 비율에 따라 네트워크 트래픽의 약 50-90%를 절약할 수 있습니다.
6.
**AudioWorklet 스레드 분리**: VAD 프로세서는 오디오 렌더링 스레드에서 실행되어 메인 스레드 JavaScript 실행이나 네트워크 지연의 영향을 받지 않고 실시간 성능을 보장합니다.
#### 클라이언트 측 VAD의 이점

이 패턴은 여러 가지 장점을 제공합니다:

- **CPU 및 네트워크 오버헤드 감소**: 연속적인 침묵이 아닌 활성 음성 기간 동안에만 오디오 전송
- **더 빠른 응답**: 서버 왕복 없이 즉시 로컬 감지
- **더 나은 제어**: 클라이언트 환경에 따라 VAD 민감도 미세 조정

!!! note "활동 신호 타이밍"

    클라이언트 측 VAD와 함께 수동 활동 신호를 사용할 때:

    - 첫 번째 오디오 청크를 보내기 **전에** 항상 `activity_start`를 보내세요
    - 마지막 오디오 청크를 보낸 **후에** 항상 `activity_end`를 보내세요
    - 모델은 `activity_start`와 `activity_end` 신호 사이의 오디오만 처리합니다
    - 잘못된 타이밍은 모델이 오디오를 무시하거나 예상치 못한 동작을 일으킬 수 있습니다

## Proactivity 및 Affective Dialog

Live API는 더 자연스럽고 컨텍스트 인식 상호작용을 가능하게 하는 고급 대화 기능을 제공합니다.
**Proactive audio**는 모델이 응답 시점을 지능적으로 결정하고, 명시적인 프롬프트 없이 제안을 제공하거나 관련 없는 입력을 무시할 수 있게 합니다.
**Affective dialog**는 모델이 음성 톤과 콘텐츠의 감정적 신호를 감지하고 적응하여 더 공감적인 상호작용을 위해 응답 스타일을 조정할 수 있게 합니다.
이러한 기능은 현재 Native Audio 모델에서만 지원됩니다.
!!! note "출처"

    [Gemini Live API - Proactive audio](https://ai.google.dev/gemini-api/docs/live-guide#proactive-audio) | [Affective dialog](https://ai.google.dev/gemini-api/docs/live-guide#affective-dialog)

**구성:**

```python
from google.genai import types
from google.adk.agents.run_config import RunConfig

run_config = RunConfig(
    # Model can initiate responses without explicit prompts
    proactivity=types.ProactivityConfig(proactive_audio=True),

    # Model adapts to user emotions
    enable_affective_dialog=True
)
```

**Proactivity:**

활성화되면 모델은 다음을 수행할 수 있습니다:

- 요청 없이 제안 제공
- 능동적으로 후속 정보 제공
- 관련 없거나 주제에서 벗어난 입력 무시
- 컨텍스트를 기반으로 사용자 요구 예측

**Affective Dialog:**

모델은 음성 톤과 콘텐츠의 감정적 신호를 분석하여:

- 사용자 감정 감지 (좌절, 행복, 혼란 등)
- 그에 따라 응답 스타일과 톤 조정
- 고객 서비스 시나리오에서 공감적인 응답 제공
- 감지된 감정을 기반으로 격식 조정

**실용적인 예제 - 고객 서비스 봇**:

```python
from google.genai import types
from google.adk.agents.run_config import RunConfig, StreamingMode

# Configure for empathetic customer service
run_config = RunConfig(
    response_modalities=["AUDIO"],
    streaming_mode=StreamingMode.BIDI,

    # Model can proactively offer help
    proactivity=types.ProactivityConfig(proactive_audio=True),

    # Model adapts to customer emotions
    enable_affective_dialog=True
)

# Example interaction (illustrative - actual model behavior may vary):
# Customer: "I've been waiting for my order for three weeks..."
# [Model may detect frustration in tone and adapt response]
# Model: "I'm really sorry to hear about this delay. Let me check your order
#        status right away. Can you provide your order number?"
#
# [Proactivity in action]
# Model: "I see you previously asked about shipping updates. Would you like
#        me to set up notifications for future orders?"
#
# Note: Proactive and affective behaviors are probabilistic. The model's
# emotional awareness and proactive suggestions will vary based on context,
# conversation history, and inherent model variability.
```

### 플랫폼 호환성

이러한 기능은 **모델별**이며 플랫폼에 영향을 미칩니다:

**Gemini Live API:**

- ✅ `gemini-2.5-flash-native-audio-preview-09-2025` (Native Audio 모델)에서 지원됨
- ❌ `gemini-live-2.5-flash-preview` (Half-Cascade 모델)에서 지원되지 않음

**Vertex AI Live API:**

- ❌ `gemini-live-2.5-flash` (Half-Cascade 모델)에서 현재 지원되지 않음
- ⚠️ **플랫폼별 차이**: Proactivity 및 Affective Dialog는 Native Audio 모델이 필요하며, 현재는 Gemini Live API에서만 사용 가능

**핵심 인사이트**: 애플리케이션에 Proactive Audio 또는 Affective Dialog 기능이 필요한 경우, Native Audio 모델과 함께 Gemini Live API를 사용해야 합니다.
어느 플랫폼의 Half-Cascade 모델도 이러한 기능을 지원하지 않습니다.
**Proactivity 테스트**:

능동적 동작이 작동하는지 확인하려면:

1.
**열린 컨텍스트 생성**: 질문 없이 정보 제공
    ```text
    User: "I'm planning a trip to Japan next month."
    Expected: Model offers suggestions, asks follow-up questions
    ```

2.
**감정적 응답 테스트**:
    ```text
    User: [frustrated tone] "This isn't working at all!"
    Expected: Model acknowledges emotion, adjusts response style
    ```

3.
**프롬프트 없는 응답 모니터링**:
    - 모델이 가끔 관련 정보를 제공해야 함
    - 진정으로 관련 없는 입력을 무시해야 함
    - 컨텍스트를 기반으로 사용자 요구를 예측해야 함

**비활성화해야 하는 경우**:

다음의 경우 Proactivity/Affective Dialog를 비활성화하는 것을 고려하세요:
- **공식/전문 컨텍스트**: 감정적 적응이 부적절한 경우
- **고정밀 작업**: 예측 가능성이 중요한 경우
- **접근성 애플리케이션**: 일관된 동작이 예상되는 경우
- **테스트/디버깅**: 결정론적 동작이 필요한 경우

## 요약

이 파트에서는 오디오, 이미지 및 비디오 기능에 중점을 두고 ADK Bidi-streaming 애플리케이션에서 멀티모달 기능을 구현하는 방법을 배웠습니다.
오디오 사양 및 형식 요구사항을 다루었고, Native Audio와 Half-Cascade 아키텍처의 차이점을 탐구했으며, LiveRequestQueue 및 Events를 통해 오디오 스트림을 보내고 받는 방법을 검토했고, 오디오 전사, Voice Activity Detection, Proactive/Affective Dialog와 같은 고급 기능에 대해 배웠습니다.
이제 적절한 오디오 처리를 통해 자연스러운 음성 지원 AI 경험을 구축하는 방법, 시각적 컨텍스트를 위한 비디오 스트리밍 구현 방법, 플랫폼 기능에 따라 모델별 기능을 구성하는 방법을 이해했습니다.
ADK의 멀티모달 스트리밍 기능에 대한 이 포괄적인 이해를 바탕으로 텍스트, 오디오, 이미지 및 비디오를 원활하게 처리하는 프로덕션 준비 애플리케이션을 구축할 수 있습니다—다양한 사용 사례에서 풍부하고 대화형 AI 경험을 만듭니다.
**축하합니다!** ADK Bidi-streaming 개발자 가이드를 완료했습니다.
이제 Google의 Agent Development Kit를 사용하여 프로덕션 준비가 된 실시간 스트리밍 AI 애플리케이션을 구축하는 방법에 대한 포괄적인 이해를 갖추었습니다.
← [Previous: Part 4 - Understanding RunConfig](part4.md)
