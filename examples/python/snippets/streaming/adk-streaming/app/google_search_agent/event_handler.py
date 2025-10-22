from typing import AsyncGenerator
import json
import base64
from langfuse import get_client
from langfuse.media import LangfuseMedia
from audio_utils import pcm_to_mp3  # 기존 함수

class EventHandler:
    def __init__(self, user_id: str, buffer):
        self.user_id = user_id
        self.buffer = buffer
        self.langfuse = get_client()
    
    def _handle_transcription(self, event):
        """텍스트 전사 처리"""
        if input_text := getattr(event, "input_transcription", None):
            self.buffer.input_text += input_text.text
        
        if output_text := getattr(event, "output_transcription", None):
            if hasattr(output_text, "text"):
                self.buffer.output_text += output_text.text
    
    def _log_text(self, text: str, span_name: str):
        """텍스트 로깅"""
        with self.langfuse.start_as_current_span(name=span_name) as span:
            span.update(metadata={
                f"{span_name.split('-')[0]}_text": text,
                "size": len(text),
            })
    
    def _log_audio(self, buffer_data: bytearray, span_name: str, is_input: bool):
        """오디오 로깅"""
        mp3_data = pcm_to_mp3(bytes(buffer_data), is_input=is_input)
        with self.langfuse.start_as_current_span(name=span_name) as span:
            audio_media = LangfuseMedia(content_bytes=mp3_data, content_type="audio/mp3")
            span.update(metadata={
                f"{span_name.split('-')[0]}_audio": audio_media,
                "size": len(buffer_data),
            })
    
    async def _handle_turn_complete(self) -> AsyncGenerator[str, None]:
        """턴 완료 시 버퍼 처리"""
        # 입력 텍스트
        if self.buffer.input_text:
            print(f"[INPUT TEXT]: {self.buffer.input_text}")
            self._log_text(self.buffer.input_text, "text-input")
            self.buffer.input_text = ""
        
        # 출력 텍스트
        if self.buffer.output_text:
            print(f"[OUTPUT TEXT]: {self.buffer.output_text}")
            self._log_text(self.buffer.output_text, "text-output")
            self.buffer.output_text = ""
        
        # 출력 오디오
        if self.buffer.output:
            self._log_audio(self.buffer.output, "audio-output", is_input=False)
            print(f"[OUTPUT AUDIO]: {len(self.buffer.output)} bytes")
            self.buffer.output.clear()
        
        # 입력 오디오
        if self.buffer.input:
            self._log_audio(self.buffer.input, "audio-input", is_input=True)
            print(f"[INPUT AUDIO]: {len(self.buffer.input)} bytes")
            self.buffer.input.clear()
    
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
    
    async def process_events(self, live_events) -> AsyncGenerator[str, None]:
        """이벤트 스트림 처리"""
        async for event in live_events:
            self._handle_transcription(event)
            
            # 턴 완료
            if event.turn_complete or event.interrupted:
                yield f"data: {json.dumps({'turn_complete': event.turn_complete, 'interrupted': event.interrupted})}\n\n"
                await self._handle_turn_complete()
                continue
            
            # Content 파싱
            part = event.content and event.content.parts and event.content.parts[0]
            if not part:
                continue
            
            # 오디오 처리
            if message := self._handle_audio_event(part):
                yield f"data: {json.dumps(message)}\n\n"
                continue
            
            # 텍스트 처리
            if message := self._handle_text_event(part, event):
                yield f"data: {json.dumps(message)}\n\n"