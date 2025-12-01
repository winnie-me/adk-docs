"""
Langfuse용 커스텀 Span Processor
Gemini Live API에서 trace_call_llm이 호출되지 않는 문제를 해결하기 위해
LLM 호출 정보를 span에 직접 기록합니다.
"""

import logging
from opentelemetry.sdk.trace import SpanProcessor
from opentelemetry.sdk.trace import ReadableSpan
from opentelemetry import trace

logger = logging.getLogger(__name__)


class LangfuseCustomSpanProcessor(SpanProcessor):
    """Gemini Live API의 LLM 호출 정보를 Langfuse에 전달하는 커스텀 processor"""
    
    def on_start(self, span, parent_context):
        """span 시작 시 처리"""
        pass
    
    def on_end(self, span: ReadableSpan):
        """span 종료 시 Langfuse가 기대하는 형태로 속성 추가"""
        if not span.is_recording():
            return
        
        # 'call_llm' span에 대해서만 커스텀 처리
        if span.name == 'call_llm':
            self._enrich_llm_span(span)
    
    def _enrich_llm_span(self, span: ReadableSpan):
        """call_llm span에 Langfuse가 필요한 정보 추가"""
        try:
            # Langfuse는 gen_ai.* 속성을 사용하여 LLM 호출을 인식함
            # Gemini Live API의 경우, 이 정보들이 누락될 수 있으므로
            # span attributes에서 찾거나 기본값 설정
            
            # 기존에 이미 기록된 속성 확인
            span_attributes = dict(span.attributes) if span.attributes else {}
            
            # LLM 호출 관련 필수 속성 확인 및 추가
            if 'gen_ai.request.model' not in span_attributes:
                # model 정보가 없으면 기본값 설정
                span.set_attribute('gen_ai.request.model', 'gemini-live-2.5-flash-preview')
            
            if 'gen_ai.system' not in span_attributes:
                span.set_attribute('gen_ai.system', 'gcp.vertex.agent')
                span.set_attribute('gen_ai.operation.name', 'call_llm')
            
            # Gemini Live API 플래그 추가
            span.set_attribute('langfuse.api_type', 'live')
            span.set_attribute('gcp.vertex.agent.live_mode', True)
            
        except Exception as e:
            logger.error(f"Error enriching LLM span: {e}", exc_info=True)
    
    def shutdown(self, timeout_millis: int = None):
        """cleanup"""
        pass
    
    def force_flush(self, timeout_millis: int = None):
        """force flush"""
        pass


def setup_langfuse_with_custom_spans():
    """Langfuse 설정 + 커스텀 span processor 추가"""
    from langfuse import get_client
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry import trace
    import os
    import base64
    
    # Langfuse OTLP 엔드포인트 설정
    LANGFUSE_AUTH = base64.b64encode(
        f"{os.getenv('LANGFUSE_PUBLIC_KEY')}:{os.getenv('LANGFUSE_SECRET_KEY')}".encode()
    ).decode()
    
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = (
        os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com") + "/api/public/otel"
    )
    os.environ["OTEL_EXPORTER_OTLP_HEADERS"] = f"Authorization=Basic {LANGFUSE_AUTH}"
    
    # TracerProvider 설정
    provider = TracerProvider()
    
    # Langfuse OTLP exporter
    langfuse_exporter = OTLPSpanExporter()
    provider.add_span_processor(BatchSpanProcessor(langfuse_exporter))
    
    # 커스텀 span processor 추가 (먼저 실행되도록)
    provider.add_span_processor(LangfuseCustomSpanProcessor())
    
    trace.set_tracer_provider(provider)
    
    # Langfuse 클라이언트 확인
    langfuse = get_client()
    if langfuse.auth_check():
        logger.info("Langfuse with custom span processor is ready!")
    else:
        logger.error("Langfuse authentication failed.")
    
    return langfuse
