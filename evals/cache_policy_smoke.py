"""Checks defensive cache invariants in an isolated Compose instance."""

import unittest
import uuid
from unittest.mock import patch

from assistant import cache, config, db, llm, main
from assistant.prompt import build_messages
from assistant.schemas import AskRequest


class CachePolicy(unittest.TestCase):
    def test_database_namespaces(self):
        org_a, org_b = [f"check-{uuid.uuid4()}" for _ in range(2)]
        vector = [1.0] + [0.0] * (config.EMBEDDING_DIMENSIONS - 1)
        value = {"answer": "Fixture", "sources": []}
        try:
            cache.put_exact(org_a, "Politica interna", value)
            cache.put_semantic(org_a, "Politica interna", vector, value)
            self.assertEqual(cache.get_exact(org_a, "  POLITICA INTERNA  "), value)
            self.assertEqual(cache.get_semantic(org_a, vector)[0], value)
            self.assertIsNone(cache.get_exact(org_b, "Politica interna"))
            self.assertIsNone(cache.get_semantic(org_b, vector))
        finally:
            with db.connect() as conn:
                for table in ("answer_cache", "semantic_cache"):
                    conn.execute(f"DELETE FROM {table} WHERE tenant_id = %s", (org_a,))

    def test_personal_always_queries_hr_without_cache(self):
        question = AskRequest(question="Quantos dias de ferias eu tenho?")
        balance = iter((12, 14))
        def fetch(*args):
            return {"name": "Fixture", "cpf": "", "salary": 0,
                    "vacation_days": next(balance), "benefits": []}
        def answer(messages):
            import re
            match = re.search(r": (12|14) dias", messages[-1]["content"])
            return f'{{"answer":"{match[1]}", "sources":[]}}', {}
        with patch.object(main.hr, "get_employee", side_effect=fetch) as hr, \
             patch.object(main.llm, "embed", return_value=[[1.0]]), \
             patch.object(main.retrieval, "search", return_value=[]), \
             patch.object(main.llm, "chat", side_effect=answer), \
             patch.object(main.cache, "get_exact") as exact, \
             patch.object(main.cache, "get_semantic") as semantic, \
             patch.object(main.cache, "put_exact") as save_exact, \
             patch.object(main.cache, "put_semantic") as save_semantic:
            self.assertEqual(main.ask(question, "test", "employee")["answer"], "12")
            self.assertEqual(main.ask(question, "test", "employee")["answer"], "14")
            self.assertEqual(hr.call_count, 2)
            for mock in (exact, semantic, save_exact, save_semantic):
                mock.assert_not_called()

    def test_provider_reuses_stable_prefix(self):
        first = build_messages("estrela", "Qual a politica de ferias?", [], None)
        second = build_messages("estrela", "Existe politica de reembolso?", [], None)
        llm.chat(first)
        _, usage = llm.chat(second)
        self.assertGreater(usage["prompt_tokens_details"]["cached_tokens"], 0,
                           "INC-04: a segunda chamada nao reaproveitou o prefixo")
        self.assertEqual(first[0], second[0])
        self.assertIn("Data e hora atual:", first[1]["content"])
        self.assertIn("Data e hora atual:", second[1]["content"])


if __name__ == "__main__":
    unittest.main()
