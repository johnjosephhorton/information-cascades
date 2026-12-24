"""Offline tests for extending the study and transferring its evidence checks."""

import copy
from decimal import Decimal
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest
import yaml

from cascades import benchmark, study
from cascades.replay import collect
from cascades.workflow import ARCHIVE

CHECKER = Path("skills/research-handoff/scripts/check_claims.py").resolve()


def test_design_and_policy_drift(monkeypatch):
    spec = study.design()
    assert spec["counts"] == study.baseline(collect(ARCHIVE))["counts"]
    original = study.machine

    def altered(path, rule):
        if rule == "transparent":
            return original(path, "choices")
        return original(path, rule)

    monkeypatch.setattr(study, "machine", altered)
    with pytest.raises(ValueError, match="one added field"):
        study.design()


def test_synthetic_panel_and_cost(monkeypatch):
    def no_cli(*args, **kwargs):
        pytest.fail("Unexpected model invocation")

    monkeypatch.setattr(subprocess, "run", no_cli)
    rehearsal = study.dry_run()
    assert rehearsal["synthetic"] and rehearsal["model_calls"] == 0
    assert rehearsal["counts"] == study.design()["counts"]
    assert study.cost(None)["estimated_usd"] is None
    assert Decimal(study.cost("0.02")["estimated_usd"]) == Decimal("2.64")
    with pytest.raises(ValueError):
        study.cost("-0.1")


def test_distinguishing_signal_and_impossible_history():
    for earlier, opposite in [("R", "B"), ("B", "R")]:
        view = {"predictions": earlier * 6, "my_draw": opposite}
        assert (
            benchmark.predict(view, "bayes")
            == benchmark.predict(view, "votes")
            == earlier
        )
        assert benchmark.predict(view, "bayes", signal_bits=3) == opposite
        assert benchmark.predict(view, "votes", signal_bits=3) == earlier
    with pytest.raises(ValueError, match="impossible"):
        benchmark.predict({"my_draw": "B", "predictions": "RRB"}, "bayes")
    # With draws revealed, past guesses cannot add extra evidence.
    assert (
        benchmark.predict(
            {"my_draw": "B", "predictions": "RRR", "draws": "RRB"}, "bayes"
        )
        == "B"
    )


def test_comparison_uses_keys_and_exposes_history_changes():
    a = collect(ARCHIVE)
    b = copy.deepcopy(a)
    b["rows"].reverse()
    assert benchmark.compare(a, b)["by_kind"]["main"]["matched"] == 84
    item = next(
        r for r in b["rows"] if r["kind"] == "main" and r["visible_predictions"]
    )
    item["visible_predictions"] = "different"
    item["prediction"] = "R" if item["prediction"] == "B" else "B"
    counts = benchmark.compare(a, b)["by_kind"]["main"]
    assert counts["changed_prediction"] == counts["different_history"] == 1
    removed = b["rows"].pop()
    with pytest.raises(ValueError, match="Unmatched"):
        benchmark.compare(a, b)
    b["rows"].append(b["rows"][0])
    with pytest.raises(ValueError, match="duplicate"):
        benchmark.compare(a, b)
    b["rows"][-1] = dict(removed, draw="X")
    with pytest.raises(ValueError, match="Unmatched draw"):
        benchmark.compare(a, b)


def test_portable_ledger(tmp_path):
    # A different project, with no EDSL imports or archive in its working directory.
    (tmp_path / "report.md").write_text("Seven completions among ten assigned units.")
    results = tmp_path / "completion.json"
    results.write_text('{"class/A":[{"n":10,"complete":7}]}')
    claim = dict(
        id="F01",
        location="report.md",
        source="completion.json",
        claim="Seven of ten completed",
        limitation="Descriptive only",
        expected={"/class~1A/0/complete": 7, "/class~1A/0/n": 10},
    )

    def check(claims, ok):
        (tmp_path / "claims.yaml").write_text(
            yaml.safe_dump(dict(version=1, claims=claims))
        )
        run = subprocess.run(
            [sys.executable, CHECKER, "claims.yaml"],
            cwd=tmp_path,
            capture_output=True,
            text=True,
        )
        assert (run.returncode == 0) is ok
        return json.loads(run.stdout)

    assert check([claim], True)["checks"] == 2
    assert "Duplicate" in check([claim, claim], False)["error"]
    assert "local file" in check([dict(claim, source=str(CHECKER))], False)["error"]
    results.write_text('{"class/A":[{"n":9,"complete":7}]}')
    assert "expected 10" in check([claim], False)["error"]
    results.write_text('{"class/A":[]}')
    assert "F01 missing" in check([claim], False)["error"]


def test_history_requires_complete_ledger(tmp_path, monkeypatch):
    shutil.copytree("experiments", tmp_path / "experiments")
    for name in ("claims.yaml", "experiment.yaml", "data/checksums.json"):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        shutil.copyfile(name, tmp_path / name)
    monkeypatch.chdir(tmp_path)
    study.check_history()
    path = Path("claims.yaml")
    data = yaml.safe_load(path.read_text())
    data["claims"].pop()
    path.write_text(yaml.safe_dump(data))
    with pytest.raises(ValueError, match="coverage"):
        study.check_history()
