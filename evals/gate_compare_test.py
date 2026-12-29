from pathlib import Path
import json
from tempfile import TemporaryDirectory
import unittest

from gate_compare import compare, load_items


def item(status="PASS", kind="golden"):
    return {"status": status, "kind": kind, "reason": "Resultado sintetico"}


class GateTest(unittest.TestCase):
    def test_improvement_and_new_pass(self):
        self.assertEqual(compare({"a": item("FAIL", "incident")},
                                 {"a": item("PASS", "incident"), "b": item()}), [])

    def test_fails_closed(self):
        baseline = {"missing": item(), "regression": item(), "error": item("FAIL"),
                    "critical": item("FAIL", "incident"), "changed": item("PASS", "control")}
        current = {"regression": item("FAIL"), "error": item("ERROR"), "critical": item("FAIL", "incident"),
                   "new": item("FAIL"), "changed": item()}
        failures = {key: previous for key, previous, _ in compare(baseline, current)}
        self.assertEqual(failures, {"missing": "PASS", "regression": "PASS", "error": "FAIL",
                                    "critical": "FAIL", "new": "NOVO", "changed": "PASS"})

    def test_duplicate_id_is_an_error(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "result.json"
            row = {"id": "a", **item()}
            path.write_text(json.dumps({"schema": 1, "items": [row, row]}))
            with self.assertRaises(ValueError):
                load_items(path)


if __name__ == "__main__":
    unittest.main()
