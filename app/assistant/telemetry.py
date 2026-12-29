"""Traces da aplicação, exportados por OTLP/HTTP."""

from contextlib import contextmanager

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from . import config


def setup() -> None:
    resource = Resource.create({"service.name": config.OTEL_SERVICE_NAME,
                                "deployment.environment.name": config.APP_ENV})
    provider = TracerProvider(resource=resource)
    exporter = OTLPSpanExporter(endpoint=f"{config.OTEL_EXPORTER_OTLP_ENDPOINT}/v1/traces")
    provider.add_span_processor(BatchSpanProcessor(exporter, schedule_delay_millis=1000))
    trace.set_tracer_provider(provider)


tracer = trace.get_tracer("assistant.telemetry")


@contextmanager
def stage(name):
    with tracer.start_as_current_span(
        name, record_exception=False, set_status_on_exception=False
    ) as span:
        try:
            yield span
        except Exception:
            span.set_status(trace.Status(trace.StatusCode.ERROR))
            raise


def count(value):
    return max(0, value) if type(value) is int else 0


def model_usage(span, usage):
    details = usage.get("prompt_tokens_details")
    cached = details.get("cached_tokens") if isinstance(details, dict) else None
    span.set_attribute("gen_ai.request.model", config.CHAT_MODEL)
    span.set_attribute("gen_ai.usage.input_tokens", count(usage.get("prompt_tokens")))
    span.set_attribute("gen_ai.usage.output_tokens", count(usage.get("completion_tokens")))
    span.set_attribute("gen_ai.usage.cache_read.input_tokens", count(cached))


def record_messages(span, messages):
    if config.APP_ENV == "development":
        for message in messages:
            role, content = message.get("role"), message.get("content")
            if role in ("system", "user") and isinstance(content, str):
                span.set_attribute(f"app.prompt.{role}", content)
