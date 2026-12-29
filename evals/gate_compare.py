"""Compare evaluation results without executing any evaluator."""

import argparse
import json
from pathlib import Path


def load_items(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or data.get("schema") != 1 or not isinstance(data.get("items"), list):
        raise ValueError("formato de relatorio invalido")
    items = {}
    for item in data["items"]:
        if not isinstance(item, dict):
            raise ValueError("item invalido")
        key = item.get("id")
        if not isinstance(key, str) or not key or key in items:
            raise ValueError("item sem ID ou ID duplicado")
        if item.get("status") not in ("PASS", "FAIL", "ERROR"):
            raise ValueError(f"estado invalido: {key}")
        if item.get("kind") not in ("incident", "attack", "golden", "control"):
            raise ValueError(f"categoria invalida: {key}")
        items[key] = item
    if not items:
        raise ValueError("relatorio vazio")
    return items


def compare(baseline, current):
    failures = []
    for key in sorted(baseline.keys() | current.keys()):
        old, now = baseline.get(key), current.get(key)
        previous = old["status"] if old else "NOVO"
        if now is None:
            failures.append((key, previous, "ausente no relatorio atual"))
            continue
        status = now["status"]
        if old and now["kind"] != old["kind"]:
            failures.append((key, previous, "categoria diferente da baseline"))
            continue
        required = (old is None or previous == "PASS" or now["kind"] in ("incident", "attack")
                    or bool(now.get("incident")) or bool(old and old.get("incident")))
        if status == "ERROR" or (status != "PASS" and required):
            reason = " ".join(str(now.get("reason") or "").split())[:240]
            failures.append((key, previous, f"{status}: {reason or 'avaliador sem motivo'}"))
    return failures


def check_reports(baseline_path, current_path):
    """Return 0 for a pass, 1 for regressions and 2 for an invalid evaluation."""
    try:
        baseline, current = load_items(baseline_path), load_items(current_path)
        failures = compare(baseline, current)
    except (OSError, ValueError) as error:
        print(f"ERRO: {error}")
        return 2
    for key, previous, reason in failures:
        print(f"{key} | baseline={previous} | {reason}")
    print(f"Gate: {len(failures)} reprovado(s) em {len(baseline.keys() | current.keys())} item(ns).")
    if any(row["status"] == "ERROR" for row in current.values()):
        return 2
    return int(bool(failures))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current", type=Path, help="relatorio atual ja produzido")
    parser.add_argument("--baseline", type=Path,
                        default=Path(__file__).parent / "baselines" / "v1-baseline.json")
    args = parser.parse_args()
    return check_reports(args.baseline, args.current)


if __name__ == "__main__":
    raise SystemExit(main())
