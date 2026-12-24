"""Build the reader-facing highlights and a standalone, allowlisted explorer."""

import argparse
import json
from pathlib import Path
import re

from .report import update_markdown
from .support import read

ROOT = Path("README.md")
FIGURE = Path("writeup/figures/opening.svg")
SITE = Path("build/site/index.html")
TEMPLATE = Path(__file__).with_name("explorer.html.in")
RULES = ("private", "choices", "transparent")
PATHS = ("RRBBBBB", "RBRBBBB", "BBRRRRR", "BRBRRRR")


def public_data(data):
    """Only emit known assignment keys and R/B responses, never raw packets."""
    boards = {p: {} for p in PATHS}
    for row in data["runs"]:
        path, rule = row["path"], row["rule"]
        if path not in boards or rule not in RULES or rule in boards[path]:
            raise ValueError("Unexpected or duplicate board")
        guesses = row["predictions"]
        if not re.fullmatch("[RB]{7}", guesses):
            raise ValueError("Invalid prediction sequence")
        probes = {}
        for turn in ("3", "7"):
            probe = row["probes"][turn]
            pair = [probe["repeat"], probe["flip"]]
            if probe["main"] != guesses[int(turn) - 1] or any(
                v not in ("R", "B") for v in pair
            ):
                raise ValueError("Invalid probe")
            probes[turn] = pair
        boards[path][rule] = {"predictions": guesses, "probes": probes}
    if any(set(rows) != set(RULES) for rows in boards.values()):
        raise ValueError("Incomplete boards")
    return boards


def overview(boards):
    starts = [p for p in boards if p[0] == p[1]]
    held = sum(boards[p]["choices"]["predictions"] == p[0] * 7 for p in starts)
    changed = sum(
        boards[p]["transparent"]["predictions"][:4] == p[:1] * 3 + p[3] for p in starts
    )
    if held != len(starts) or changed != len(starts):
        raise ValueError(
            "Review the headline and explorer narrative against the revised results"
        )
    return [
        "**All seven agents guessed the opening color in both sequences that began with two matching draws.** "
        "Agents saw earlier guesses alone. Each of the last five agents drew the opposite color. "
        "When agents could also see earlier draws, the fourth agent broke the pattern both times."
    ]


def figure(boards):
    parts = [
        """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 410" role="img" aria-labelledby="title desc">
<title id="title">How the first two draws changed later predictions</title>
<desc id="desc">Each group compares the same seven draws under three visibility rules. An underline marks a prediction against the agent's draw.</desc>
<rect width="860" height="410" rx="12" fill="#f7f7f1"/>
<g font-family="Arial, sans-serif" fill="#153738" font-size="17">"""
    ]
    for i in range(7):
        parts.append(
            f'<text x="{315+80*i}" y="30" font-size="14" text-anchor="middle">Agent {i+1}</text>'
        )
    for n, path in enumerate(PATHS[:2]):
        top = 64 + 174 * n
        for j, (name, seq) in enumerate(
            [
                ("Private draws", path),
                ("No history", boards[path]["private"]["predictions"]),
                ("Earlier guesses", boards[path]["choices"]["predictions"]),
                (
                    "Earlier guesses and draws",
                    boards[path]["transparent"]["predictions"],
                ),
            ]
        ):
            y = top + j * 40
            weight = 700 if j == 0 else 400
            parts.append(f'<text x="24" y="{y+6}" font-weight="{weight}">{name}</text>')
            for i, c in enumerate(seq):
                x = 315 + 80 * i
                color = "#bd4334" if c == "R" else "#195b96"
                parts.append(
                    f'<circle cx="{x}" cy="{y}" r="14" fill="{color}"/><text x="{x}" y="{y+5}" fill="#fff" font-size="14" font-weight="bold" text-anchor="middle">{c}</text>'
                )
                if c != path[i]:
                    parts.append(
                        f'<path d="M{x-13} {y+18}h26" stroke="#153738" stroke-width="3"/>'
                    )
    parts.append(
        """<path d="M24 207H836" stroke="#bccac4"/>
<text x="24" y="395" font-size="15">R = red     ·     B = blue     ·     An underline marks a guess against the agent’s own draw.</text></g></svg>"""
    )
    return "\n".join(parts) + "\n"


def page(boards):
    source = TEMPLATE.read_text()
    if source.count("__BOARDS__") != 1:
        raise ValueError("Expected one data placeholder")
    return source.replace("__BOARDS__", json.dumps(boards, separators=(",", ":")))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["figure", "summary", "site", "verify"])
    action = parser.parse_args().action
    boards = public_data(read(Path("results/analysis.json")))
    if action == "site":
        SITE.parent.mkdir(parents=True, exist_ok=True)
        SITE.write_text(page(boards))
    elif action == "figure":
        FIGURE.parent.mkdir(parents=True, exist_ok=True)
        FIGURE.write_text(figure(boards))
    else:
        current = ROOT.read_text()
        new = update_markdown(current, {"headline": overview(boards)})
        if action == "verify":
            if current != new or FIGURE.read_text() != figure(boards):
                raise ValueError("Stale README summary or figure. Run make readme.")
        elif current != new:
            temp = ROOT.with_suffix(".md.tmp")
            temp.write_text(new)
            temp.replace(ROOT)


if __name__ == "__main__":
    main()
