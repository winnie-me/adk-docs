from typing import AsyncGenerator
import json
import base64
from google.adk.events.event import Event
from google.genai import types
from langfuse import get_client
from google_search_agent.session_manager import UserContentBuffer

class EventHandler:
    def __init__(self, user_id: str, buffer: UserContentBuffer, is_audio: bool, session_id: str):
        self.user_id = user_id
        self.buffer = buffer
        self.langfuse = get_client()
        self.is_audio = is_audio
        self.turn_span = None  # turn 단위 span 추적
        self.session_id = session_id

    def _handle_transcription(self, event: Event):
        """텍스트 전사 처리"""

        if input_text := getattr(event, "input_transcription", None):
            self.buffer.input_audio_to_text += input_text.text
        
        if output_text := getattr(event, "output_transcription", None):
            if hasattr(output_text, "text"):
                self.buffer.output_audio_to_text += output_text.text
    
    async def _handle_turn_complete(self) -> AsyncGenerator[str, None]:
        """턴 완료 시 버퍼 처리"""
        input_log_data = {}
        output_log_data = {}
        input_text = None
        output_text = None

        if self.is_audio:
            input_text = self.buffer.input_audio_to_text
            output_text = self.buffer.output_audio_to_text
        else:
            input_text = self.buffer.input_text
            output_text = self.buffer.output_text

        # 입력 텍스트 처리 (오디오/텍스트 공통)
        if input_text:
            print(f"[INPUT TEXT]: {input_text}")
            input_log_data["text"] = input_text
            input_log_data["size"] = len(input_text)

        # 출력 텍스트
        if output_text:
            print(f"[OUTPUT TEXT]: {output_text}")
            output_log_data["text"] = output_text
            output_log_data["size"] = len(output_text)

        if self.turn_span:
            self.turn_span.update(input=input_log_data, output=output_log_data)
        # elif not self.turn_span:
            # print(f"[WARNING] No turn conversation-turn span found")
            # self.turn_span = self.langfuse.start_span(name="conversation-turn")
            # self.turn_span.update(input=input_log_data, output=output_log_data)

        # turn_span 종료
        if self.turn_span and ((self.is_audio and len(self.buffer.input_audio_to_text) > 0) or (not self.is_audio and len(self.buffer.input_text) > 0)):
            try:
                self.turn_span.end()
                # print(f"[TURN COMPLETE]: conversation-turn span ended {self.buffer}")
            except Exception as e:
                print(f"[WARNING] Failed to end turn span: {e}")
            finally:
                self.turn_span = None
                self.buffer.clear_all()
    
    def _handle_audio_event(self, part: types.Part) -> dict | None:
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
    
    def _handle_text_event(self, part: types.Part, event: Event) -> dict | None:
        """텍스트 이벤트 처리"""
        if part.text and event.partial:
            # print(f"[TEXT]: {part.text}")
            # print(f"[TEXT] (type): {type(part.text)}")
            self.buffer.output_text += part.text
            return {
                "mime_type": "text/plain",
                "data": part.text
            }
        return None
    
    def _handle_tool_events(self, part: types.Part):
        """툴 호출 및 실행 결과 처리"""
        # 1. 툴 호출 시작
        if hasattr(part, 'executable_code') and part.executable_code:
            code = part.executable_code.code
            span = self.turn_span.start_observation(name="tool-call", as_type="tool")
            span.update(input={"code": code})
            span.end()
        
        # 2. 툴 실행 결과 : live chat 에서는 필요없어 보임 
        # if hasattr(part, 'code_execution_result') and part.code_execution_result:
        #     result = part.code_execution_result
        #     span = self.turn_span.start_span(name="tool-result")
        #     span.update(output={
        #         "outcome": str(result.outcome),
        #         "output": str(result.output),
        #     })
        #     span.end()


    async def process_events(self, live_events: AsyncGenerator[Event, None]) -> AsyncGenerator[str, None]:
        """이벤트 스트림 처리"""
        async for event in live_events:
            event: Event = event

            if not self.turn_span:
                # self.turn_span_manager = self.langfuse.start_as_current_span(name="conversation-turn")
                # self.turn_span = self.turn_span_manager.__enter__()
                self.turn_span = self.langfuse.start_observation(name="conversation-turn", as_type="generation")
                self.turn_span.update_trace(session_id=self.session_id)
                self.turn_span.update_trace(user_id=self.user_id)
                self.turn_span.update(user_id=self.user_id)
                self.langfuse.flush() # 즉시 전송. 확인 후 제거 예정 
                print(f"[TRANSCRIPTION]: start conversation-turn - 1")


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
            if message := self._handle_text_event(part0, event):
                yield f"data: {json.dumps(message)}\n\n"
            
            