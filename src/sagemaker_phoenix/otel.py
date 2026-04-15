"""OTEL auto-instrumentation for Bedrock + Phoenix.

Import this module BEFORE any boto3/botocore imports to enable automatic
tracing of Bedrock LLM calls. Traces are sent to the local Phoenix instance.

Usage in a notebook:
    import sagemaker_phoenix.otel   # auto-instruments on import
    import boto3                    # now traced automatically

Usage in an app:
    from sagemaker_phoenix.otel import init
    init()                          # explicit init if preferred

Environment variables:
    OTEL_EXPORTER_OTLP_ENDPOINT  Override the OTLP endpoint
                                 (defaults to http://localhost:6006)
    OTEL_SERVICE_NAME            Service name in traces
                                 (defaults to "sagemaker-notebook")
    PHOENIX_PORT                 Phoenix port if non-default
"""

import os

_initialized = False


def init():
    """Initialize OTEL tracing with Phoenix as the backend.

    Safe to call multiple times — only initializes once.
    """
    global _initialized
    if _initialized:
        return
    _initialized = True

    phoenix_port = os.environ.get("PHOENIX_PORT", "6006")
    endpoint = os.environ.get(
        "OTEL_EXPORTER_OTLP_ENDPOINT",
        f"http://localhost:{phoenix_port}",
    )

    try:
        from opentelemetry import trace
        from opentelemetry._logs import set_logger_provider
        from opentelemetry.exporter.otlp.proto.http._log_exporter import OTLPLogExporter
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk._logs import LoggerProvider
        from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
        from opentelemetry.sdk.resources import Resource
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor

        resource = Resource.create({
            "service.name": os.environ.get("OTEL_SERVICE_NAME", "sagemaker-notebook"),
        })

        # Traces
        tracer_provider = TracerProvider(resource=resource)
        tracer_provider.add_span_processor(
            BatchSpanProcessor(OTLPSpanExporter(endpoint=f"{endpoint}/v1/traces"))
        )
        trace.set_tracer_provider(tracer_provider)

        # Logs (GenAI message events — prompts/completions)
        logger_provider = LoggerProvider(resource=resource)
        logger_provider.add_log_record_processor(
            BatchLogRecordProcessor(OTLPLogExporter(endpoint=f"{endpoint}/v1/logs"))
        )
        set_logger_provider(logger_provider)

        # Auto-instrument botocore (covers Bedrock, S3, etc.)
        try:
            from opentelemetry.instrumentation.botocore import BotocoreInstrumentor
            BotocoreInstrumentor().instrument()
        except ImportError:
            pass

    except ImportError as e:
        import warnings
        warnings.warn(
            f"sagemaker-phoenix: OTEL instrumentation not available ({e}). "
            "Install with: pip install sagemaker-phoenix",
            stacklevel=2,
        )


# Auto-initialize on import
init()
