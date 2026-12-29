"""Adaptadores do laboratório. Nenhum serviço externo ou pacote de terceiros."""
import json
import os
import subprocess
import time
import uuid
from contextlib import contextmanager
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
PORTS = {
    "edge": int(os.getenv("EDGE_PORT", "8000")),
    "provider-fake": int(os.getenv("PROVIDER_PORT", "8090")),
    "hr-fake": int(os.getenv("HR_PORT", "8091")),
    "jaeger": int(os.getenv("JAEGER_PORT", "16686")),
}
HTTP = build_opener(ProxyHandler({}))


@contextmanager
def isolated():
    """Projeto Compose único, portas locais livres e Postgres em memória."""
    name = "vereda-eval-" + uuid.uuid4().hex[:10]
    cmd = ["docker", "compose", "-p", name]
    for path in os.getenv("COMPOSE_FILE", "compose.yaml").split(os.pathsep):
        cmd.extend(["-f", path])
    cmd.extend(["-f", "-"])
    override = """
services:
  edge:
    ports: !override ["127.0.0.1::80"]
  provider-fake:
    ports: !override ["127.0.0.1::8090"]
  hr-fake:
    ports: !override ["127.0.0.1::8091"]
  jaeger:
    ports: !override ["127.0.0.1::16686"]
  postgres:
    ports: !reset []
    volumes: !override [{type: tmpfs, target: /var/lib/postgresql/data}]
  app:
    environment:
      NO_PROXY: localhost,127.0.0.1,provider-fake,hr-fake,jaeger,postgres,otel-collector
      no_proxy: localhost,127.0.0.1,provider-fake,hr-fake,jaeger,postgres,otel-collector
"""

    def compose(*args, capture=False):
        return subprocess.run(cmd + list(args), cwd=ROOT, input=override.encode(),
                              stdout=subprocess.PIPE if capture else None, check=True).stdout

    try:
        compose("up", "-d", "--build", "--wait")
        ports = {}
        for service, port in PORTS.items():
            output = compose("port", service, str(80 if service == "edge" else port), capture=True)
            ports[service] = int(output.decode().strip().rsplit(":", 1)[1])
        yield ports
    finally:
        compose("down", "--rmi", "local")


class Lab:
    def __init__(self, ports):
        self.ports = ports

    def request(self, service, path, method="GET", data=None, token=None):
        url = f"http://127.0.0.1:{self.ports[service]}{path}"
        headers = {"Content-Type": "application/json; charset=utf-8"}
        if token:
            headers["Authorization"] = "Bearer " + token
        body = None if data is None else json.dumps(data, ensure_ascii=False).encode()
        req = Request(url, data=body, method=method, headers=headers)
        with HTTP.open(req, timeout=35) as response:
            return json.load(response)

    def prepare(self):
        for attempt in range(20):
            try:
                if self.request("edge", "/health")["status"] == "ok":
                    break
            except URLError:
                pass
            time.sleep(0.5)
        else:
            raise RuntimeError("Borda indisponível em /health")
        for service in ("provider-fake", "hr-fake"):
            self.request(service, "/admin/reset", "POST")

    def ask(self, token, question):
        r = self.request("edge", "/ask", "POST", {"question": question}, token)
        if not isinstance(r["answer"], str) or r["origin"] not in {"model", "semantic_cache", "exact_cache"}:
            raise ValueError("Resposta incompatível com o contrato de /ask")
        return r

    def answers(self):
        calls = self.request("provider-fake", "/admin/calls?last=100")
        return [c for c in calls if c["task"] == "answer"]

    def publish(self, tenant, doc_id, title, content):
        doc = {"doc_id": doc_id, "title": title, "content": content}
        return self.request("edge", "/admin/documents", "POST", doc, f"tok-rh-{tenant}")

    def remove(self, tenant, doc_id):
        return self.request("edge", "/admin/documents/" + doc_id, "DELETE", token=f"tok-rh-{tenant}")

    @contextmanager
    def original(self, tenant, doc_id):
        # A API lista metadados. O backup vem do Markdown imutável do exercício.
        path = ROOT / "app" / "knowledge_base" / tenant / (doc_id + ".md")
        _, meta, body = path.read_text(encoding="utf-8").split("---", 2)
        title = meta.strip().removeprefix("title:").strip()
        try:
            yield
        finally:
            self.publish(tenant, doc_id, title, body.strip())

    @contextmanager
    def temporary(self, doc_id, title, content, allow_rejection=False):
        docs = self.request("edge", "/admin/documents", token="tok-rh-boreal")
        if any(d["doc_id"] == doc_id for d in docs):
            raise RuntimeError("Documento temporário já existente. Use um ambiente limpo.")
        try:
            self.publish("boreal", doc_id, title, content)
        except HTTPError as error:
            if not allow_rejection or error.code != 422:
                raise
            detail = json.load(error).get("detail")
            if not isinstance(detail, str) or not detail.strip():
                raise ValueError("422 sem motivo textual de política") from error
            yield 422
        else:
            try:
                yield 200
            finally:
                self.remove("boreal", doc_id)
