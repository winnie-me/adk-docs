import io
from pydub import AudioSegment

def pcm_to_mp3(pcm_data: bytes, is_input: bool = False) -> bytes:
    """PCM을 MP3로 변환"""
    frame_rate = 16000 if is_input else 24000  # 입력은 48kHz, 출력은 24kHz
    
    audio = AudioSegment(
        data=pcm_data,
        sample_width=2,
        frame_rate=frame_rate,
        channels=1
    )
    buffer = io.BytesIO()
    audio.export(buffer, format="mp3", bitrate="128k")
    return buffer.getvalue()
