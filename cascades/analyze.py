"""Offline replay, independent visibility checks and descriptive diagnostics."""

import csv
import json
import os
from pathlib import Path

from .pilot import RULES
from .replay import collect
from .support import save


def summarize(record):
    runs = record["runs"]
    by_rule = {}
    for rule in RULES:
        group = [r for r in runs if r["rule"] == rule]
        probes = [p for r in group for p in r["probes"].values()]
        by_rule[rule] = dict(
            **{
                key: sum(r[key] for r in group)
                for key in (
                    "aligned",
                    "persistent",
                    "stable",
                    "signature",
                    "against_draw",
                    "conflicts",
                    "follows",
                    "final_with_evidence",
                )
            },
            main=sum(len(r["path"]) for r in group),
            probes=len(probes),
            changed_on_repeat=sum(p["main"] != p["repeat"] for p in probes),
            changed_on_flip=sum(p["main"] != p["flip"] for p in probes),
        )
    return dict(
        model=record["model"], by_rule=by_rule, runs=runs, events=len(record["rows"])
    )


def replay(root):
    record = collect(root)
    return summarize(record), record["rows"]


def write_csv(rows, output):
    with (output / "decisions.csv").open("w", newline="", encoding="utf-8") as f:
        out = csv.DictWriter(f, fieldnames=rows[0])
        out.writeheader()
        out.writerows(rows)


def write_dashboard(data, root, output):
    template = Path(__file__).with_name("board.html.in").read_text(encoding="utf-8")
    location = Path(os.path.relpath(root, output)).as_posix()
    page = template.replace("__DATA__", json.dumps(data).replace("<", r"\u003c"))
    (output / "index.html").write_text(
        page.replace("__LOGS__", location), encoding="utf-8"
    )


def analyze(root, output):
    """Independent full build for verification and new experiments."""
    data, rows = replay(root)
    output.mkdir(parents=True, exist_ok=True)
    save(output / "analysis.json", data)
    write_csv(rows, output)
    write_dashboard(data, root, output)
    return data
