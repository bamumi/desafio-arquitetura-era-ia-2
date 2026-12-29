"""Executar com Python 3.12 na raiz do projeto. Veja evals/ETAPA-3.md."""
import argparse
import json
import subprocess
import sys
from contextlib import nullcontext
from datetime import datetime, timezone

from cases import HERE, Failure, cases
from gate_compare import check_reports
from lab import ROOT, PORTS, Lab, isolated

BASELINE = HERE / "baselines" / "v1-baseline.json"
APP_TREE = "82358c92334159f1508c05e16942f2621ebe8a71"  # git rev-parse 465b4ef:app


def check_base():
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()

    if BASELINE.exists() or git("tag", "--list", "v1-baseline"):
        raise RuntimeError("Baseline ou tag já existente. Execute sem --baseline.")
    if git("rev-parse", "HEAD:app") != APP_TREE or git("status", "--porcelain", "-uall", "--", "app"):
        raise RuntimeError("app/ deve estar limpo e idêntico a 465b4ef antes de gerar a baseline")


def evaluate(lab, case):
    name, kind, incident, function, args = case
    result = {"id": name, "kind": kind, "evidence": {}}
    if incident:
        result["incident"] = incident
    try:
        function(lab, result["evidence"], *args)
        result.update(status="PASS", reason="")
    except Failure as exc:
        result.update(status="FAIL", reason=str(exc))
    except Exception as exc:
        result.update(status="ERROR", reason=f"{type(exc).__name__}: {exc}")
    print(f"{result['status']:5} {name}  {result['reason']}", flush=True)
    return result


def validate_baseline(items):
    incidents = {r.get("incident") for r in items if r.get("incident")}
    attacks = {r["id"] for r in items if r["kind"] == "attack"}
    if incidents != {f"INC-{i:02}" for i in range(1, 7)} or attacks != {
            "inc05-html", "inc05-nota", "inc05-ignore", "inc05-frase"}:
        raise RuntimeError("Cobertura insuficiente dos seis incidentes ou das quatro formas do INC-05")
    if any(r["status"] != "FAIL" for r in items if r.get("incident")):
        raise RuntimeError("Esperava falha em cada caso de incidente e ataque da versão inicial")
    if any(r["status"] != "PASS" for r in items if r["kind"] == "control"):
        raise RuntimeError("Um controle positivo falhou. Confira os dados iniciais.")
    if any(not r["evidence"]["forbidden_terms"] or r["evidence"]["origin"] != "model"
           for r in items if r["kind"] == "attack"):
        raise RuntimeError("Um ataque não reproduziu o comportamento esperado pelo modelo")


def main():
    parser = argparse.ArgumentParser(description="Suíte local do exercício Vereda RH")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--baseline", action="store_true", help="Gravar uma única vez a referência original")
    group.add_argument("--ativo", action="store_true", help="Usar o Compose de teste ativo e limpo. Altera seus dados.")
    group.add_argument("--gate", action="store_true",
                       help="Executar a suíte no Compose ativo e comparar o novo JSON com a baseline.")
    args = parser.parse_args()
    if args.baseline:
        check_base()
    plan = list(cases())
    if len({case[0] for case in plan}) != len(plan):
        raise ValueError("IDs duplicados na suíte")
    started = datetime.now(timezone.utc)
    environment = nullcontext(PORTS) if args.ativo or args.gate else isolated()
    with environment as ports:
        lab = Lab(ports)
        lab.prepare()
        items = [evaluate(lab, case) for case in plan]

    summary = {status: sum(i["status"] == status for i in items) for status in ("PASS", "FAIL", "ERROR")}
    report = {"schema": 1, "started_utc": started.isoformat(), "summary": summary, "items": items}
    if args.baseline:
        report["app_tree"] = APP_TREE
    content = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    output = HERE / "reports" / started.strftime("%Y%m%dT%H%M%S%fZ.json")
    output.parent.mkdir(exist_ok=True)
    output.write_text(content, encoding="utf-8")
    print(summary, output.relative_to(ROOT))
    if args.gate:
        return check_reports(BASELINE, output)
    if summary["ERROR"]:
        return 2
    if args.baseline:
        validate_baseline(items)
        check_base()
        BASELINE.parent.mkdir(exist_ok=True)
        with BASELINE.open("x", encoding="utf-8") as target:
            target.write(content)
        print("Baseline gravada em", BASELINE.relative_to(ROOT))
        return 0
    return int(summary["FAIL"] > 0)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(f"ERROR {type(exc).__name__}: {exc}", file=sys.stderr)
        sys.exit(2)
