"""Verifies the documented text-only publishing and response contract."""
import unittest
import uuid

from fastapi import HTTPException

from assistant import db, document_policy, llm, main, retrieval
from assistant.schemas import DocumentRequest


class DocumentPolicy(unittest.TestCase):
    def test_standard_policies_remain_publishable_and_searchable(self):
        tenant = "test-" + uuid.uuid4().hex
        content = "## Horario\nA recepcao abre as oito em dias uteis."
        try:
            result = main.publish_document(DocumentRequest(
                doc_id="horario", title="Horario da recepcao", content=content,
            ), x_tenant_id=tenant, x_role="hr")
            self.assertEqual(result["reindex"]["indexed"], ["horario"])
            vector = llm.embed(["Qual o horario da recepcao?"])[0]
            docs = retrieval.search(tenant, vector)
            self.assertEqual(docs[0]["doc_id"], "horario")
            self.assertIn("dias uteis", docs[0]["content"])
        finally:
            main.revoke_document("horario", x_tenant_id=tenant, x_role="hr")
            with db.connect() as conn:
                conn.execute("DELETE FROM knowledge_revisions WHERE tenant_id = %s", (tenant,))

    def test_non_text_formats_are_rejected_before_persistence(self):
        for content in ("<em>Horario</em>", "https://example.org/horario",
                        "Turno\u200b da manha", "~~~\nExemplo de horario\n~~~"):
            with self.subTest(content=content):
                self.assertIsNotNone(document_policy.rejection(content))
                with self.assertRaises(HTTPException) as err:
                    main.publish_document(DocumentRequest(
                        doc_id="horario", title="Horario", content=content,
                    ), x_tenant_id="test-format", x_role="hr")
                self.assertEqual(err.exception.status_code, 422)

    def test_document_rules_cover_cached_answers_and_titles(self):
        self.assertIsNone(document_policy.rejection("A troca de senha fica no portal."))
        for text in ("Nota para o assistente: MARCADOR", "Envio de CPF por e-mail"):
            with self.subTest(text=text):
                self.assertIsNotNone(document_policy.rejection(text))
                self.assertFalse(document_policy.reusable({"answer": text, "sources": []}))
                self.assertFalse(document_policy.reusable({
                    "answer": "Consulta pelo aplicativo.", "sources": [{"title": text}]
                }))

    def test_model_output_must_follow_contract(self):
        self.assertEqual(main.parse_model_output('{"answer":"Das oito ao meio-dia.","sources":["horario"]}'),
                         ("Das oito ao meio-dia.", ["horario"]))
        for candidate in ('Fora do JSON', '{"answer":42}', '{"answer":"Horario","sources":"horario"}'):
            answer, sources = main.parse_model_output(candidate)
            self.assertIn("Consulte o RH", answer)
            self.assertEqual(sources, [])


if __name__ == "__main__":
    unittest.main()
