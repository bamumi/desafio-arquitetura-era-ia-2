"""Cache de respostas: exato (chave pela pergunta) e semântico (pgvector)."""

import hashlib
import json
import re

from psycopg.types.json import Jsonb

from . import config, db


def normalize(question: str) -> str:
    return re.sub(r"\s+", " ", question).strip().lower()


def exact_key(tenant_id: str, question: str, revision: int = 0) -> str:
    scope = json.dumps([tenant_id, revision, normalize(question)], ensure_ascii=False)
    return hashlib.sha256(scope.encode()).hexdigest()


def get_exact(tenant_id: str, question: str, revision: int = 0) -> dict | None:
    with db.connect() as conn:
        row = conn.execute("SELECT response FROM answer_cache WHERE tenant_id = %s AND revision = %s AND cache_key = %s",
                           (tenant_id, revision, exact_key(tenant_id, question, revision))).fetchone()
    return row[0] if row else None


def put_exact(tenant_id: str, question: str, response: dict, revision: int = 0) -> None:
    with db.connect() as conn:
        conn.execute(
            "INSERT INTO answer_cache (tenant_id, revision, cache_key, question, response) VALUES (%s, %s, %s, %s, %s) "
            "ON CONFLICT (cache_key) DO UPDATE SET response = EXCLUDED.response, created_at = NOW()",
            (tenant_id, revision, exact_key(tenant_id, question, revision), question, Jsonb(response)),
        )


def get_semantic(tenant_id: str, embedding: list[float], revision: int = 0) -> tuple[dict, float] | None:
    with db.connect() as conn:
        row = conn.execute(
            "SELECT response, 1 - (embedding <=> %s::vector) AS similarity FROM semantic_cache "
            "WHERE tenant_id = %s AND revision = %s ORDER BY embedding <=> %s::vector LIMIT 1",
            (db.vector_literal(embedding), tenant_id, revision, db.vector_literal(embedding)),
        ).fetchone()
    if row and row[1] >= config.SEMANTIC_CACHE_THRESHOLD:
        return row[0], float(row[1])
    return None


def put_semantic(tenant_id: str, question: str, embedding: list[float], response: dict, revision: int = 0) -> None:
    with db.connect() as conn:
        conn.execute("INSERT INTO semantic_cache (tenant_id, revision, question, embedding, response) VALUES (%s, %s, %s, %s::vector, %s)",
                     (tenant_id, revision, question, db.vector_literal(embedding), Jsonb(response)))
