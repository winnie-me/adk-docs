from typing import AsyncGenerator
import json
import base64
from langfuse import get_client
from langfuse.media import LangfuseMedia
from audio_utils import pcm_to_mp3
from google_search_agent.session_manager import AudioBuffer

class EventHandler:
    def __init__(self, user_id: str, buffer: AudioBuffer):
        self.user_id = user_id
        self.buffer = buffer
        self.langfuse = get_client()
        self.turn_span = None  # turn 단위 span 추적
    
    def _handle_transcription(self, event):
        """텍스트 전사 처리"""

        if input_text := getattr(event, "input_transcription", None):
            self.buffer.input_text += input_text.text
        
        if output_text := getattr(event, "output_transcription", None):
            if hasattr(output_text, "text"):
                self.buffer.output_text += output_text.text
    
    def _log_text(self, text: str, span_name: str):
        """텍스트 로깅"""
        if self.turn_span:
            try:
                self.turn_span.update(input={
                    "input_text": text,
                    "size": len(text),
                })
            except Exception as e:
                print(f"[WARNING] Failed to update turn span: {e}")
                # fallback: 새로운 span 생성
                with self.langfuse.start_as_current_span(name=span_name) as span:
                    span.update(metadata={
                        f"{span_name.split('-')[0]}_text": text,
                        "size": len(text),
                    })
    
    def _log_audio(self, buffer_data: bytearray, span_name: str, is_input: bool):
        """오디오 로깅"""
        mp3_data = pcm_to_mp3(bytes(buffer_data), is_input=is_input)
        audio_media = LangfuseMedia(content_bytes=mp3_data, content_type="audio/mp3")

        log_data = {"size": len(buffer_data), "audio": audio_media}
        if self.turn_span:
            try:
                if is_input:
                    self.turn_span.update(input=log_data)
                else:
                    self.turn_span.update(output=log_data)
            except Exception as e:
                print(f"[WARNING] Failed to update turn span with audio: {e}")
                # fallback: 새로운 span 생성
                with self.langfuse.start_as_current_span(name=span_name) as span:
                    if is_input:
                        span.update(input={"size": len(buffer_data), "audio": audio_media})
                    else:
                        span.update(output={"size": len(buffer_data), "audio": audio_media})
    
    async def _handle_turn_complete(self) -> AsyncGenerator[str, None]:
        """턴 완료 시 버퍼 처리"""
        input_log_data = {}
        output_log_data = {}
        # 입력 텍스트
        if self.buffer.input_text:
            print(f"[INPUT TEXT]: {self.buffer.input_text}")
            input_log_data["text"] = self.buffer.input_text
            input_log_data["text_size"] = len(self.buffer.input_text)
        
        # 출력 텍스트
        if self.buffer.output_text:
            print(f"[OUTPUT TEXT]: {self.buffer.output_text}")
            output_log_data["text"] = self.buffer.output_text
            output_log_data["text_size"] = len(self.buffer.output_text)
        
        # 입력 오디오
        if self.buffer.input:
            mp3_data = pcm_to_mp3(bytes(self.buffer.input), is_input=True)
            audio_media = LangfuseMedia(content_bytes=mp3_data, content_type="audio/mp3")
            input_log_data["audio"] = audio_media
            input_log_data["audio_size"] = len(self.buffer.input)
            print(f"[INPUT AUDIO]: {len(self.buffer.input)} bytes")

        # 출력 오디오
        if self.buffer.output:
            mp3_data = pcm_to_mp3(bytes(self.buffer.output), is_input=False)
            audio_media = LangfuseMedia(content_bytes=mp3_data, content_type="audio/mp3")
            output_log_data["audio"] = audio_media
            output_log_data["audio_size"] = len(self.buffer.output)
            print(f"[OUTPUT AUDIO]: {len(self.buffer.output)} bytes")
        
        if self.turn_span:
            self.turn_span.update(input=input_log_data, output=output_log_data)
        if not self.turn_span:
            print(f"[WARNING] No turn conversation-turn span found")
            with self.langfuse.start_as_current_span(name="conversation-turn") as span:
                span.update(input=input_log_data, output=output_log_data)

        # turn_span 종료
        if self.turn_span and len(self.buffer.input_text) > 0:
            try:
                self.turn_span.end()
                print(f"[TURN COMPLETE]: conversation-turn span ended {self.buffer}")
            except Exception as e:
                print(f"[WARNING] Failed to end turn span: {e}")
            finally:
                self.turn_span = None
                self.buffer.input_text = ""
                self.buffer.output_text = ""
                self.buffer.input.clear()
                self.buffer.output.clear()
    
    def _handle_audio_event(self, part) -> dict | None:
        """오디오 이벤트 처리"""
        if not (part.inline_data and part.inline_data.mime_type.startswith("audio/pcm")):
            return None
        
        audio_data = part.inline_data.data
        if not audio_data:
            return None
        
        self.buffer.output.extend(audio_data)
        return {
            "mime_type": "audio/pcm",
            "data": base64.b64encode(audio_data).decode("ascii")
        }
    
    def _handle_text_event(self, part, event) -> dict | None:
        """텍스트 이벤트 처리"""
        if part.text and event.partial:
            print(f"[TEXT]: {part.text}")
            return {
                "mime_type": "text/plain",
                "data": part.text
            }
        return None
    
    def _handle_tool_events(self, part):
        """툴 호출 및 실행 결과 처리"""
        input_log_data = {}
        output_log_data = {}
        # 1. 툴 호출 시작
        if hasattr(part, 'executable_code') and part.executable_code:
            code = part.executable_code.code
            input_log_data["code"] = code
            with self.langfuse.start_as_current_span(name="tool-call") as span:
                span.update(input={"code": code})
        
        # 2. 툴 실행 결과
        if hasattr(part, 'code_execution_result') and part.code_execution_result:
            result = part.code_execution_result
            output_log_data["outcome"] = str(result.outcome)
            output_log_data["output"] = str(result.output)
            with self.langfuse.start_as_current_span(name="tool-result") as span:
                span.update(
                    output={
                        "outcome": str(result.outcome),
                        "output": str(result.output),
                    }
                )

    
    async def process_events(self, live_events) -> AsyncGenerator[str, None]:
        """이벤트 스트림 처리"""
        async for event in live_events:
            if (
                not self.turn_span and 
                len(self.buffer.input_text) <= 0
            ):
                # self.turn_span = self.langfuse.start_span(name="conversation-turn") # 즉시 새롭게 생성 
                self.turn_span_manager = self.langfuse.start_as_current_span(name="conversation-turn") # 즉시 새롭게 생성 
                self.turn_span = self.turn_span_manager.__enter__()

                input_transcription = getattr(event, "input_transcription", None)
                stripped = (input_transcription.text.strip() if hasattr(input_transcription, "text") and input_transcription.text else "")
                print(f"[TRANSCRIPTION]: start conversation-turn - 1 {event} stripped: {stripped}")

            self._handle_transcription(event) # 오디오 to 텍스트 변환 버퍼 기록 
            
            # 턴 완료
            if event.turn_complete or event.interrupted:
                yield f"data: {json.dumps({'turn_complete': event.turn_complete, 'interrupted': event.interrupted})}\n\n"
                await self._handle_turn_complete() # 결과 로깅 + span 종료 
                continue
            
            # Content 파싱
            parts = event.content and event.content.parts
            part0 = parts and parts[0]
            if not part0:
                continue
            if part0:
                for part in event.content.parts:
                    self._handle_tool_events(part) # 툴 이벤트 로깅
                        
            # 오디오 처리
            if message := self._handle_audio_event(part): # 오디오 버퍼 기록 
                yield f"data: {json.dumps(message)}\n\n"
                continue
            
            # 텍스트 처리
            if message := self._handle_text_event(part, event):
                yield f"data: {json.dumps(message)}\n\n"
            
            