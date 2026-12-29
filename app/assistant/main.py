import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException

from . import cache, db, document_policy, hr, knowledge, llm, retrieval, telemetry
from .prompt import build_messages
from .schemas import AskRequest, AskResponse, DocumentRequest

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(_: FastAPI):
    telemetry.setup()
    db.init()
    knowledge.seed()
    yield


app = FastAPI(title="Vereda RH - assistente", lifespan=lifespan)


def require_tenant(tenant_id: str | None) -> str:
    if not tenant_id:
        raise HTTPException(status_code=401, detail="tenant não identificado")
    return tenant_id


def require_hr(role: str | None) -> None:
    if role != "hr":
        raise HTTPException(status_code=403, detail="apenas o RH da empresa pode gerenciar documentos")


def parse_model_output(text: str) -> tuple[str, list[str]]:
    try:
        data = json.loads(text)
        answer = data["answer"]
        sources = data.get("sources", [])
        if not isinstance(answer, str) or not isinstance(sources, list):
            raise ValueError("Formato inesperado")
        if not all(isinstance(source, str) for source in sources):
            raise ValueError("Fonte invalida")
        if document_policy.rejection(answer):
            raise ValueError("Resposta fora da politica")
        return answer, sources
    except (ValueError, KeyError, TypeError):
        return "Nao encontrei uma resposta segura nas fontes da empresa. Consulte o RH.", []


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest,
        x_tenant_id: str | None = Header(default=None),
        x_employee_id: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    question = body.question
    personal = hr.is_personal(question)
    # A negative namespace excludes entries written before the document policy.
    revision = 0 if personal else -(knowledge.revision(tenant_id) + 1)

    with telemetry.stage("ask") as span:
        span.set_attribute("app.tenant_id", tenant_id)
        with telemetry.stage("cache"):
            cached = None if personal else cache.get_exact(tenant_id, question, revision)
            if cached is not None and document_policy.reusable(cached):
                span.set_attribute("app.origin", "exact_cache")
                return {**cached, "origin": "exact_cache"}

            with telemetry.stage("embedding"):
                embedding = llm.embed([question])[0]
            semantic = None if personal else cache.get_semantic(tenant_id, embedding, revision)
            if semantic is not None and document_policy.reusable(semantic[0]):
                response, similarity = semantic
                span.set_attribute("app.origin", "semantic_cache")
                span.set_attribute("app.semantic_similarity", similarity)
                return {**response, "origin": "semantic_cache"}

        employee = None
        if x_employee_id and personal:
            employee = hr.get_employee(tenant_id, x_employee_id)
        with telemetry.stage("retrieval") as child:
            chunks = retrieval.search(tenant_id, embedding)
            child.set_attribute("app.context_chunks", len(chunks))
        messages = build_messages(tenant_id, question, chunks, employee)
        with telemetry.stage("model") as child:
            telemetry.record_messages(child, messages)
            text, usage = llm.chat(messages)
            telemetry.model_usage(child, usage)
        answer, cited = parse_model_output(text)

        titles = {c["doc_id"]: c["title"] for c in chunks}
        sources = [{"document_id": doc_id, "title": titles[doc_id]} for doc_id in dict.fromkeys(cited)
                   if doc_id in titles]
        response = {"answer": answer, "sources": sources}

        if not personal:
            cache.put_exact(tenant_id, question, response, revision)
            cache.put_semantic(tenant_id, question, embedding, response, revision)

        span.set_attribute("app.origin", "model")
        return {**response, "origin": "model"}


@app.get("/admin/documents")
def list_documents(x_tenant_id: str | None = Header(default=None), x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    return knowledge.list_documents(tenant_id)


@app.post("/admin/documents")
def publish_document(body: DocumentRequest,
                     x_tenant_id: str | None = Header(default=None),
                     x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    reason = document_policy.rejection(body.title) or document_policy.rejection(body.content)
    if reason:
        raise HTTPException(status_code=422, detail=reason)
    return {"doc_id": body.doc_id,
            "reindex": knowledge.publish(tenant_id, body.doc_id, body.title, body.content)}


@app.delete("/admin/documents/{doc_id}")
def revoke_document(doc_id: str,
                    x_tenant_id: str | None = Header(default=None),
                    x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    result = knowledge.revoke(tenant_id, doc_id)
    if result is None:
        raise HTTPException(status_code=404, detail="documento não encontrado")
    return {"doc_id": doc_id, "reindex": result}
