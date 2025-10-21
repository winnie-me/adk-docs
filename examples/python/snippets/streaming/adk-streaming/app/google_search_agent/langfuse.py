import base64
import logging
import os

from langfuse import get_client
# from openinference.instrumentation.google_adk import GoogleADKInstrumentor

from config.settings import create_settings

settings = create_settings()

# Configure logging for this module
logger = logging.getLogger(__name__)

# from opentelemetry.instrumentation.threading import ThreadingInstrumentor
# from openinference.instrumentation.google_adk import GoogleADKInstrumentor
# from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
# from opentelemetry.sdk import trace as trace_sdk
# from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

# endpoint = "http://127.0.0.1:8000/v1/traces"
# tracer_provider = trace_sdk.TracerProvider()
# tracer_provider.add_span_processor(SimpleSpanProcessor(OTLPSpanExporter(endpoint)))
# Optionally, you can also print the spans to the console.
# tracer_provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
# ThreadingInstrumentor().instrument()
# GoogleADKInstrumentor().instrument()

def setup_langfuse():
    if not settings.use_langfuse:
        return

    # Build Basic Auth header.
    LANGFUSE_AUTH = base64.b64encode(
        f"{settings.langfuse_public_key}:{settings.langfuse_secret_key}".encode()
    ).decode()

    # Configure OpenTelemetry endpoint & headers
    os.environ["OTEL_EXPORTER_OTLP_ENDPOINT"] = (
        settings.langfuse_host + "/api/public/otel"
    )
    os.environ["OTEL_EXPORTER_OTLP_HEADERS"] = f"Authorization=Basic {LANGFUSE_AUTH}"

    langfuse = get_client()

    # Verify connection
    if langfuse.auth_check():
        logger.info("Langfuse client is authenticated and ready!")
    else:
        logger.error("Authentication failed. Please check your credentials and host.")
