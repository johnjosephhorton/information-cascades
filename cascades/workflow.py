"""Make entry points for the fixed study, verification and independent live runs."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory

from .analyze import analyze, summarize, write_csv, write_dashboard
from .pilot import run
from .replay import collect
from .report import diagram, render, tex_table, write_html, write_markdown
from .support import read, save

ARCHIVE = Path("data/pilot")
REPLAY = Path("build/replay.json")
OUTPUT = Path("results")
SUMMARY = OUTPUT / "analysis.json"
PAPER = Path("writeup")


def check_inputs():
    expected = read(Path("data/checksums.json"))
    actual = {
        f.relative_to(ARCHIVE).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
        for f in ARCHIVE.rglob("*")
        if f.is_file()
    }
    changed = sorted(
        k for k in actual.keys() | expected.keys() if actual.get(k) != expected.get(k)
    )
    if changed:
        raise ValueError(f"Pilot archive differs from its manifest: {changed}")


def verify():
    # Build in a sibling of results/ so relative log links are identical.
    with TemporaryDirectory(dir=".") as temp:
        fresh = Path(temp)
        data = analyze(ARCHIVE, fresh)
        for name in ("report.md", "report.html.in"):
            shutil.copyfile(PAPER / name, fresh / name)
        render(data, ARCHIVE, fresh)
        for folder, names in (
            (OUTPUT, ("index.html", "analysis.json", "decisions.csv")),
            (PAPER, ("report.md", "branches.svg", "predictions.tex")),
        ):
            for name in names:
                if (folder / name).read_bytes() != (fresh / name).read_bytes():
                    raise ValueError(
                        f"Stale output: {folder / name}. Run make clean && make report."
                    )
    print(
        f"Verified {len(data['runs'])} sequences and {data['events']} decisions. Results and report data match."
    )


def run_folder(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name):
        raise ValueError("Specify a run label such as RUN=trial-01")
    return Path("runs") / name


def live(action):
    folder = run_folder(os.environ.get("RUN", ""))
    if action != "analyze-live":
        workers = int(os.environ["WORKERS"])
        if workers < 1:
            raise ValueError("WORKERS must be positive")
        run(folder, os.environ["MODEL"], workers, resume=action == "resume")
    analyze(folder, folder / "results")
    print(folder / "results/index.html")


def build_replay():
    check_inputs()
    record = collect(ARCHIVE)
    REPLAY.parent.mkdir(parents=True, exist_ok=True)
    save(REPLAY, record)
    print(f"Saved {len(record['runs'])} sequences and {len(record['rows'])} decisions.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=[
            "replay",
            "summary",
            "csv",
            "dashboard",
            "markdown",
            "diagram",
            "predictions",
            "html",
            "verify",
            "live",
            "resume",
            "analyze-live",
        ],
    )
    action = parser.parse_args().action
    if action in ("live", "resume", "analyze-live"):
        live(action)
    elif action == "verify":
        check_inputs()
        verify()
    elif action == "replay":
        build_replay()
    elif action == "summary":
        save(SUMMARY, summarize(read(REPLAY)))
    elif action == "csv":
        write_csv(read(REPLAY)["rows"], OUTPUT)
    elif action == "dashboard":
        write_dashboard(read(SUMMARY), ARCHIVE, OUTPUT)
    elif action == "markdown":
        write_markdown(read(SUMMARY), ARCHIVE, PAPER)
    elif action == "diagram":
        (PAPER / "branches.svg").write_text(diagram(ARCHIVE))
    elif action == "predictions":
        (PAPER / "predictions.tex").write_text(tex_table(read(SUMMARY)))
    elif action == "html":
        write_html(PAPER)


if __name__ == "__main__":
    main()
