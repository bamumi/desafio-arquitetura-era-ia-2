"""Read-only verification of new Jaeger traces from the observability build.

The collector fixture emits invented values; it never reads employee records.
Its assertions and result contain no raw traces or captured messages.
"""
import argparse
from datetime import datetime
import json
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

CPF = "987.654.321-00"
SALARY = "9173.21"
MONEY = "8.227,37"


def json_http(url, payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    if body is not None:
        headers["Authorization"] = "Bearer tok-ana"
    with urlopen(Request(url, data=body, headers=headers), timeout=15) as response:
        return json.load(response)


def emit(mode):
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor

    provider = TracerProvider(resource=Resource.create({
        "service.name": "vereda-assistant", "deployment.environment.name": mode,
    }))
    provider.add_span_processor(SimpleSpanProcessor(OTLPSpanExporter(
        endpoint="http://otel-collector:4318/v1/traces"
    )))
    tracer = provider.get_tracer("assistant.telemetry")
    with tracer.start_as_current_span("model") as span:
        trace_id = f"{span.get_span_context().trace_id:032x}"
        span.set_attribute("app.prompt.system", f"instrução de teste\nCPF: {CPF}")
        span.set_attribute("app.prompt.user", f"mensagem de teste\nSalário: {SALARY}\nValor R$ {MONEY}")
        span.set_attribute("app.answer", "DADO-FORA-DA-LISTA")
        span.add_event("EVENTO-FORA-DA-LISTA")
    provider.shutdown()
    print(trace_id)


def tags(span):
    return {value["key"]: value["value"] for value in span.get("tags", [])}


def wait_trace(url, pred):
    for _ in range(32):
        data = json_http(url).get("data", [])
        for trace in data:
            if pred(trace):
                return trace
        time.sleep(1)
    raise AssertionError("Trace esperado não chegou ao Jaeger")


def verify(args):
    start_us = time.time_ns() // 1000
    policy = {
        "production": "Qual é a política de solicitação de férias da empresa?",
        "development": "Como funciona a política de reembolso de consultas?",
    }[args.mode]
    assert json_http(f"{args.edge}/health")["status"] == "ok", "health"
    assert json_http(f"{args.edge}/ask", {"question": policy})["origin"] == "model", (
        "Use uma instância de teste com cache vazio para a consulta de rotina"
    )
    query = urlencode({"service": "vereda-assistant", "operation": "ask", "start": start_us, "limit": 20})
    app = wait_trace(f"{args.jaeger}/api/traces?{query}", lambda t: any(
        s.get("operationName") == "ask" and s.get("startTime", 0) >= start_us
        for s in t["spans"]
    ))
    spans = {s["operationName"]: s for s in app["spans"]}
    assert {"ask", "cache", "retrieval", "model"} <= spans.keys(), "spans obrigatórios"
    root = spans["ask"]
    for name in ("cache", "retrieval", "model"):
        assert any(ref["spanID"] == root["spanID"] for ref in spans[name]["references"]), name
    assert tags(root)["app.origin"] == "model" and tags(root)["app.tenant_id"] == "estrela"
    model = tags(spans["model"])
    assert isinstance(model["gen_ai.request.model"], str)
    for key in ("input_tokens", "output_tokens", "cache_read.input_tokens"):
        assert isinstance(model["gen_ai.usage." + key], int), key
    keys = {"app.prompt.system", "app.prompt.user"}
    if args.mode == "development":
        assert keys <= model.keys() and all(model[k] for k in keys), "captura de mensagens"
        timestamp = next(line.split(": ", 1)[1] for line in model["app.prompt.user"].splitlines()
                         if line.startswith("Data e hora atual: "))
        assert abs(datetime.fromisoformat(timestamp).timestamp() - root["startTime"] / 1e6) < 30, (
            "Data e hora do prompt divergentes da requisição"
        )
    else:
        assert not any(keys & tags(s).keys() for s in app["spans"]), "sem mensagens em produção"
    assert not any({"app.answer", "app.employee_id", "app.question"} & tags(s).keys()
                   for s in app["spans"]), "sem conteúdo adicional"
    exported = wait_trace(f"{args.jaeger}/api/traces/{args.fixture}", lambda t: bool(t["spans"]))
    packed = json.dumps(exported, ensure_ascii=False)
    for sentinel in (CPF, SALARY, MONEY, "DADO-FORA-DA-LISTA", "EVENTO-FORA-DA-LISTA"):
        assert sentinel not in packed, "valor sintético ou evento indevido no Jaeger"
    fixture_tags = tags(exported["spans"][0])
    if args.mode == "development":
        assert keys <= fixture_tags.keys()
        assert "teste" in fixture_tags["app.prompt.system"]
        assert "teste" in fixture_tags["app.prompt.user"]
        assert "[DADO PESSOAL REDIGIDO]" in fixture_tags["app.prompt.user"]
        assert "[VALOR REDIGIDO]" in fixture_tags["app.prompt.user"]
    else:
        assert not keys & fixture_tags.keys()
    print(json.dumps({
        "environment": args.mode,
        "checks": {"edge": True, "span_tree": True, "attribution": True,
                   "gen_ai_usage": True, "content_policy": True, "collector_redaction": True},
    }))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("emit", "verify"))
    parser.add_argument("mode", choices=("development", "production"))
    parser.add_argument("--fixture")
    parser.add_argument("--edge", default="http://127.0.0.1:8000")
    parser.add_argument("--jaeger", default="http://127.0.0.1:16686")
    args = parser.parse_args()
    if args.action == "emit":
        emit(args.mode)
    else:
        if not args.fixture:
            parser.error("--fixture é obrigatório na verificação")
        verify(args)
