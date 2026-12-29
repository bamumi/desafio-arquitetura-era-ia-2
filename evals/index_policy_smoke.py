"""Checks revision, freshness, deletion, and rollback on a synthetic tenant."""

import unittest
import uuid
from unittest.mock import patch

from assistant import cache, config, db, knowledge, retrieval


class IndexPolicy(unittest.TestCase):
    def setUp(self):
        self.tenant = "test-" + uuid.uuid4().hex
        self.vector = [1.0] + [0.0] * (config.EMBEDDING_DIMENSIONS - 1)

    def tearDown(self):
        with db.connect() as conn:
            for table in ("answer_cache", "semantic_cache", "chunks", "documents", "knowledge_revisions"):
                conn.execute(f"DELETE FROM {table} WHERE tenant_id = %s", (self.tenant,))

    def test_edit_delete_and_isolation(self):
        tenant, vector = self.tenant, self.vector
        question = "qual e o horario"
        with patch.object(knowledge.llm, "embed", side_effect=lambda texts: [vector] * len(texts)):
            knowledge.publish(tenant, "hours", "Horario", "A recepcao abre as oito.")
            initial = knowledge.revision(tenant)
            self.assertEqual(knowledge.reindex(tenant)["unchanged"], ["hours"])
            self.assertEqual(knowledge.revision(tenant), initial)
            cache.put_exact(tenant, question, {"answer": "oito"}, initial)
            cache.put_semantic(tenant, question, vector, {"answer": "oito"}, initial)
            self.assertIn("oito", retrieval.search(tenant, vector)[0]["content"])

            knowledge.publish(tenant, "hours", "Horario", "A recepcao abre as nove.")
            updated = knowledge.revision(tenant)
            self.assertGreater(updated, initial)
            self.assertIsNone(cache.get_exact(tenant, question, updated))
            self.assertIsNone(cache.get_semantic(tenant, vector, updated))
            current = retrieval.search(tenant, vector)
            self.assertEqual(len(current), 1)
            self.assertIn("nove", current[0]["content"])
            cache.put_exact(tenant, question, {"answer": "nove"}, updated)

            self.assertEqual(knowledge.revoke(tenant, "hours")["removed"], ["hours"])
            self.assertIsNone(knowledge.revoke(tenant, "hours"))
            self.assertIsNone(cache.get_exact(tenant, question, knowledge.revision(tenant)))
            self.assertEqual(retrieval.search(tenant, vector), [])

    def test_indexing_error_does_not_publish_half_an_update(self):
        with patch.object(knowledge.llm, "embed", return_value=[self.vector]):
            knowledge.publish(self.tenant, "hours", "Horario", "A recepcao abre as oito.")
        initial = knowledge.revision(self.tenant)
        with patch.object(knowledge.llm, "embed", side_effect=RuntimeError("fixture")):
            with self.assertRaises(RuntimeError):
                knowledge.publish(self.tenant, "hours", "Horario", "A recepcao abre as nove.")
        self.assertEqual(knowledge.revision(self.tenant), initial)
        self.assertIn("oito", retrieval.search(self.tenant, self.vector)[0]["content"])


if __name__ == "__main__":
    unittest.main()
