"""Exercise the real dependency graph without TeX, downloads or participant calls."""

import json
import shutil
import subprocess
import sys


def test_incremental_paper(tmp_path):
    for folder in ("cascades", "data"):
        shutil.copytree(folder, tmp_path / folder)
    (tmp_path / "writeup").mkdir()
    for name in (
        "Makefile",
        "uv.lock",
        "pyproject.toml",
        ".python-version",
        "writeup/report.md",
        "writeup/report.html.in",
        "writeup/cascades-paper.tex",
    ):
        shutil.copyfile(name, tmp_path / name)

    # Reuse the environment running the tests in an otherwise empty checkout.
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv/.locked").touch()

    def make(*args):
        result = subprocess.run(
            ["make", f"PY={sys.executable}", "UV=false", *args],
            cwd=tmp_path,
            text=True,
            stdout=subprocess.PIPE,
            check=True,
        )
        return result.stdout

    make("-j2", "report")
    cache = tmp_path / "build/replay.json"
    assert len(json.loads(cache.read_bytes())["rows"]) == 132
    original = cache.stat().st_mtime_ns
    csv = tmp_path / "results/decisions.csv"
    expected_csv = csv.read_bytes()
    csv.unlink()
    make("report")
    assert csv.read_bytes() == expected_csv
    assert cache.stat().st_mtime_ns == original

    # Use a stand-in timestamp for the PDF and ask Make what it would execute.
    pdf = tmp_path / "build/paper/cascades-paper.pdf"
    pdf.parent.mkdir()
    pdf.touch()
    make("-q", str(pdf.relative_to(tmp_path)))
    plan = make("-n", "paper")
    assert "cascades.workflow" not in plan and "pdflatex" not in plan
    plan = make("-n", "-W", "writeup/cascades-paper.tex", "paper")
    assert "cascades.workflow" not in plan and "pdflatex" in plan
    plan = make("-n", "-W", "cascades/board.html.in", "paper")
    assert "workflow dashboard" in plan and "pdflatex" not in plan
    plan = make("-n", "-W", "data/pilot/plan.json", "paper")
    assert "workflow replay" in plan and "pdflatex" in plan
    (tmp_path / "writeup/predictions.tex").unlink()
    plan = make("-n", "paper")
    assert "workflow predictions" in plan and "pdflatex" in plan
    assert "workflow replay" not in plan
