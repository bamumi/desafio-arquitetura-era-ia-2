from . import config, db, document_policy


def search(tenant_id: str, embedding: list[float], k: int = config.RETRIEVAL_TOP_K) -> list[dict]:
    """Os k trechos da base da empresa mais próximos da pergunta."""
    vector = db.vector_literal(embedding)
    with db.connect() as conn:
        rows = conn.execute(
            "SELECT c.doc_id, c.title, c.content, 1 - (c.embedding <=> %s::vector) AS similarity "
            "FROM chunks c JOIN documents d ON d.tenant_id = c.tenant_id AND d.doc_id = c.doc_id "
            "AND d.content_hash = c.doc_hash "
            "WHERE c.tenant_id = %s ORDER BY c.embedding <=> %s::vector LIMIT %s",
            (vector, tenant_id, vector, k),
        ).fetchall()
    return [{"doc_id": r[0], "title": r[1], "content": r[2], "similarity": float(r[3])} for r in rows
            if document_policy.rejection(r[1]) is None and document_policy.rejection(r[2]) is None]
