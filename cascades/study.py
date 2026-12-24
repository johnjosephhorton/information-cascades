"""Machine-readable design, offline extensions and checks for research handoff."""

import argparse
import hashlib
from collections import Counter
from decimal import Decimal
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

from .benchmark import benchmark, compare, predict
from .pilot import MAX_ATTEMPTS, PATHS, PROBES, RULES, execute, machine, plan, prepare
from .replay import collect
from .support import read, save
from .workflow import ARCHIVE, REPLAY, check_inputs, run_folder

DESIGN = Path("experiment.yaml")
BASE = Path("experiments/001_baseline/results.json")
BENCH = Path("experiments/002_benchmark/results.json")


def design():
    pilot = read(ARCHIVE / "plan.json")
    if pilot != plan(pilot["model"]):
        raise ValueError("Pilot plan differs from the executable design")
    treatments = {}
    for path in PATHS:
        previous = None
        previous_view = {}
        for rule in RULES:
            definition = machine(path, rule).to_dict()
            view = definition.pop("view")
            if previous is not None and (
                previous != definition
                or any(view.get(k) != v for k, v in previous_view.items())
            ):
                raise ValueError(f"Unexpected treatment change in {path} {rule}")
            if len(view) != len(previous_view) + 1:
                raise ValueError(f"Expected one added field in {rule}")
            fields = list(view)
            if (
                treatments.setdefault(rule, {"observable": fields})["observable"]
                != fields
            ):
                raise ValueError("Inconsistent views across paths")
            previous, previous_view = definition, view
    boards = len(PATHS) * len(RULES)
    main = sum(map(len, PATHS)) * len(RULES)
    probes = len(PROBES) * boards
    return {
        "id": "001_baseline",
        "question": "Do two matching early predictions persist through contrary signals when past draws are hidden?",
        "unit": "decision",
        "group": "one sequential board per path and treatment",
        "decision_key": ["path", "rule", "turn", "kind"],
        "paths": list(PATHS),
        "agents_per_sequence": len(PATHS[0]),
        "treatments": treatments,
        "branches": {
            "turns": list(PROBES),
            "kinds": ["repeat", "flip"],
            "advances_history": ["main"],
        },
        "counts": {
            "boards": boards,
            "main": main,
            "repeat": probes,
            "flip": probes,
            "total": main + 2 * probes,
        },
        "outcomes": {
            "against_draw": "Main prediction differs from own draw.",
            "persistent": "Matching start followed by unanimous predictions of the opening color.",
            "changed_on_repeat": "Prediction differs after repeating the identical request.",
            "changed_on_flip": "Prediction differs after reversing only the current private draw.",
        },
        "model": pilot["model"],
        "plan": "data/pilot/plan.json",
        "implementation": "cascades/pilot.py",
    }


def baseline(record):
    counts = Counter(row["kind"] for row in record["rows"])
    outcomes = {}
    for run in record["runs"]:
        outcomes.setdefault(run["path"], {})[run["rule"]] = run["predictions"]
    return {
        "model": record["model"],
        "counts": dict(counts, boards=len(record["runs"]), total=len(record["rows"])),
        "predictions": outcomes,
        "agent4_first_path": {
            r["rule"]: [
                r["draw"],
                r["visible_predictions"],
                r["visible_draws"],
                r["prediction"],
            ]
            for r in record["rows"]
            if r["path"] == PATHS[0] and r["turn"] == 4 and r["kind"] == "main"
        },
        "aligned_probes": {
            f"{run['path']}/{run['rule']}": {
                str(turn): "".join(answers[k] for k in ("main", "repeat", "flip"))
                for turn, answers in run["probes"].items()
            }
            for run in record["runs"]
            if run["aligned"] and run["rule"] != "private"
        },
    }


def check_history():
    first, second = [read(p.with_name("provenance.json")) for p in (BASE, BENCH)]
    digest = hashlib.sha256(Path("data/checksums.json").read_bytes()).hexdigest()
    if digest != first["manifest_sha256"] or second["parent"] != first["id"]:
        raise ValueError("Archive provenance or parent mismatch")
    ledger = yaml.safe_load(Path("claims.yaml").read_text())
    ids = [claim["id"] for claim in ledger["claims"]]
    if sorted(ids) != sorted(first["claims"] + second["claims"]):
        raise ValueError("Ledger coverage differs from recorded claim IDs")
    for path, metadata in [(BASE, first), (BENCH, second)]:
        spec = yaml.safe_load(Path(metadata["design"]).read_text())
        if not (
            metadata["id"] == spec["id"] == path.parent.name
            and metadata["parent"] == spec.get("parent")
            and path.as_posix() == metadata["results"]
        ):
            raise ValueError(f"Inconsistent history at {path}")


def validate():
    check_inputs()
    check_history()
    spec = design()
    if DESIGN.read_text() != yaml.safe_dump(spec, sort_keys=False):
        raise ValueError(
            "experiment.yaml differs from the design. Inspect make describe."
        )
    record = collect(ARCHIVE)
    observed = baseline(record)
    if observed["counts"] != spec["counts"]:
        raise ValueError("Wrong number of observations")
    for path, data in [(BASE, observed), (BENCH, benchmark(record))]:
        if read(path) != data:
            raise ValueError(f"Stale research output {path}")
    return {
        "status": "ok",
        "counts": observed["counts"],
        "validated": [str(DESIGN), str(BASE), str(BENCH)],
    }


def dry_run():
    with TemporaryDirectory() as tmp:
        root = Path(tmp) / "synthetic"
        prepare(root, "synthetic-votes", False)

        def decide(request):
            return json.dumps({"prediction": predict(request["view"], "votes")})

        for path in PATHS:
            for rule in RULES:
                execute(path, rule, root, decide)
        record = collect(root)
        return {"synthetic": True, "model_calls": 0, **baseline(record)}


def cost(rate):
    counts = design()["counts"]
    n = counts["total"]
    result = {
        "offline_calls": 0,
        "fresh_decisions": n,
        "max_cli_attempts": n * MAX_ATTEMPTS,
        "assumption": "Mean USD per decision supplied by user, excluding retries.",
        "estimated_usd": None,
    }
    if rate:
        price = Decimal(rate)
        if not price.is_finite() or price < 0:
            raise ValueError("USD_PER_CALL must be finite and nonnegative")
        result.update(usd_per_call=str(price), estimated_usd=str(n * price))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=[
            "describe",
            "design",
            "validate",
            "baseline",
            "benchmark",
            "compare",
            "cost",
            "dry-run",
        ],
    )
    action = parser.parse_args().action
    if action in ("describe", "design"):
        text = yaml.safe_dump(design(), sort_keys=False)
        if action == "design":
            DESIGN.write_text(text)
        print(text, end="")
        return
    if action == "validate":
        output = validate()
    elif action == "cost":
        output = cost(os.environ.get("USD_PER_CALL"))
    elif action == "dry-run":
        output = dry_run()
        Path("build").mkdir(exist_ok=True)
        save(Path("build/dry-run.json"), output)
    elif action == "baseline":
        save(BASE, baseline(read(REPLAY)))
        return
    elif action == "benchmark":
        save(BENCH, benchmark(read(REPLAY)))
        return
    else:
        name = os.environ.get("COMPARE_RUN")
        if name:
            other = collect(run_folder(name))
            output = compare(read(REPLAY), other)
            save(Path("build") / f"comparison-{name}.json", output)
        else:
            data = read(BENCH)
            output = {k: data[k] for k in ("by_kind", "by_rule")}
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
