"""Checks against the observed pilot. No participant calls."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from cascades import pilot, workflow
from cascades.analyze import replay
from cascades.report import update_markdown


def test_observed_probes_and_replay(monkeypatch):
    def forbid(*args, **kwargs):
        pytest.fail("Unexpected participant process")

    monkeypatch.setattr(subprocess, "run", forbid)
    summary, rows = replay(workflow.ARCHIVE)
    assert len(rows) == 132
    assert len(summary["runs"]) == 12
    for rule, changed, opposed in zip(pilot.RULES, (8, 2, 2), (0, 10, 2), strict=True):
        arm = summary["by_rule"][rule]
        assert arm["main"] == 28
        assert arm["changed_on_repeat"] == 0
        assert arm["probes"] == 8
        assert arm["changed_on_flip"] == changed
        assert arm["against_draw"] == opposed


def test_integrity_check_rejects_edits(tmp_path, monkeypatch):
    shutil.copytree("data", tmp_path / "data")
    monkeypatch.chdir(tmp_path)
    workflow.check_inputs()
    (workflow.ARCHIVE / "plan.json").write_text("{}")
    with pytest.raises(ValueError, match="plan.json"):
        workflow.check_inputs()


def test_report_preserves_authored_text():
    original = "Intro\n<!-- probes -->\nold\n<!-- /probes -->\nConclusion"
    assert update_markdown(original, {"probes": ["new"]}) == original.replace(
        "old", "new"
    )
    with pytest.raises(ValueError):
        update_markdown(original, {"missing": []})


def test_live_run_isolated_from_archive(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("RUN", "../data/pilot")
    with pytest.raises(ValueError):
        workflow.live("live")
    monkeypatch.setenv("RUN", "trial")
    monkeypatch.setenv("WORKERS", "2")
    monkeypatch.setenv("MODEL", "stub")
    calls = []

    def stub(req, model):
        calls.append(req)
        return json.dumps({"prediction": req["view"]["my_draw"]})

    monkeypatch.setattr(pilot, "model_action", stub)
    workflow.live("live")
    assert (Path("runs/trial/results/index.html")).is_file()
    with pytest.raises(FileExistsError):
        workflow.live("live")
    workflow.live("resume")
    workflow.live("analyze-live")
    assert len(calls) == 132
