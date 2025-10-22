from typing import Dict, Optional
from google.adk.agents import LiveRequestQueue
from google.adk.runners import InMemoryRunner
from google.genai import types
from google.adk.agents.run_config import RunConfig

class UserContentBuffer:
    def __init__(self):
        self.input = bytearray()
        self.output = bytearray()
        self.input_audio_to_text = ""
        self.output_audio_to_text = ""
        self.input_text = ""
        self.output_text = ""

    def clear_all(self):
        self.input.clear()
        self.output.clear()
        self.input_audio_to_text = ""
        self.output_audio_to_text = ""
        self.input_text = ""
        self.output_text = ""

class UserSession:
    def __init__(self, user_id: str, queue: LiveRequestQueue):
        self.user_id = user_id
        self.queue = queue
        self.buffer = UserContentBuffer()
    
    def cleanup(self):
        self.queue.close()

class SessionManager:
    def __init__(self):
        self._sessions: Dict[str, UserSession] = {}
    
    async def create_session(
        self, 
        user_id: str, 
        runner: InMemoryRunner,
        is_audio: bool = False
    ) -> UserSession:
        session = await runner.session_service.create_session(
            app_name=runner.app_name,
            user_id=user_id,
        )
        
        modality = "AUDIO" if is_audio else "TEXT"
        run_config = RunConfig(
            response_modalities=[modality],
            session_resumption=types.SessionResumptionConfig()
        )
        
        queue = LiveRequestQueue()
        user_session = UserSession(user_id, queue)
        self._sessions[user_id] = user_session
        
        return user_session, session, run_config, queue
    
    def get_session(self, user_id: str) -> Optional[UserSession]:
        return self._sessions.get(user_id)
    
    def remove_session(self, user_id: str):
        if session := self._sessions.pop(user_id, None):
            session.cleanup()

# 싱글톤 인스턴스
session_manager = SessionManager()