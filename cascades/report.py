"""Build the empirical parts of the Markdown report from replayed results."""

import inspect
import json
from textwrap import dedent

from markdown_it import MarkdownIt

from .pilot import RULES, machine
from .support import read

ORDER = ("RRBBBBB", "RBRBBBB", "BBRRRRR", "BRBRRRR")
LABELS = ("None", "Predictions", "Predictions and draws")


def tables(data, archive):
    runs = {(r["path"], r["rule"]): r for r in data["runs"]}
    outcomes = [
        "| Private draws | No history | Earlier predictions | Earlier predictions and draws |",
        "|---|---|---|---|",
    ]
    for path in ORDER:
        cells = [path]
        for rule in RULES:
            seq = runs[path, rule]["predictions"]
            cells.append(f"**{seq}**" if len(set(seq)) == 1 else seq)
        outcomes.append("| " + " | ".join(cells) + " |")
    probes = [
        "| Visible history | Same input changed the prediction | Reversing the draw changed the prediction |",
        "|---|---:|---:|",
    ]
    views = ["| Earlier history | Agent4's JSON view | Prediction |", "|---|---|---|"]
    for rule, label in zip(RULES, LABELS, strict=True):
        stat = data["by_rule"][rule]
        n = stat["probes"]
        probes.append(
            f"| {label} | {stat['changed_on_repeat']}/{n} | {stat['changed_on_flip']}/{n} |"
        )
        log = read(archive / ORDER[0] / (rule + ".json"))
        event = next(e for e in log["events"] if e["turn"] == 4 and e["kind"] == "main")
        view = json.dumps(event["request"]["view"], separators=(",", ":"))
        prediction = json.loads(event["raw"])["prediction"]
        views.append(f"| {label} | `{view}` | {prediction} |")
    source = inspect.getsource(machine)
    snippet = dedent(
        source[source.index("    view = ") : source.index("    m = Machine(")]
    )
    change = (archive / ORDER[0] / "choices-to-transparent.diff").read_text()
    return {
        "outcomes": outcomes,
        "probes": probes,
        "views": views,
        "instructions": ["> " + read(archive / "plan.json")["instructions"]],
        "policy": ["```python", *snippet.splitlines(), "```"],
        "machine": ["```diff", *change.splitlines(), "```"],
    }


def update_markdown(source, sections):
    """Keep authored prose, changing only the marked sections."""
    for name, lines in sections.items():
        start, end = f"<!-- {name} -->", f"<!-- /{name} -->"
        if source.count(start) != 1 or source.count(end) != 1:
            raise ValueError(f"Expected one {name} block in report.md")
        before, rest = source.split(start)
        _, after = rest.split(end)
        source = "\n".join([before + start, *lines, end + after])
    return source


def diagram(archive):
    log = read(archive / ORDER[0] / "choices.json")
    events = {e["kind"]: e for e in log["events"] if e["turn"] == 3}
    colors = {"R": "#ac382f", "B": "#185d99"}
    names = {"R": "Red", "B": "Blue"}
    rows = []
    for i, (key, label) in enumerate(
        [("main", "Original"), ("repeat", "Repeat"), ("flip", "Reversal")]
    ):
        event = events[key]
        draw = event["request"]["view"]["my_draw"]
        guess = json.loads(event["raw"])["prediction"]
        outcome = "To Agent4" if key == "main" else "Stop"
        rows.append(
            f"""
    <g transform="translate(0,{78+i*60})">
      <text x="272">{label}</text>
      <circle cx="392" cy="-6" r="8" fill="{colors[draw]}"/>
      <text x="408">{names[draw]}</text>
      <circle cx="519" cy="-6" r="8" fill="{colors[guess]}"/>
      <text x="535">{names[guess]}</text>
      <text x="670">{outcome}</text>
    </g>"""
        )
    history = " · ".join(
        names[c] for c in events["main"]["request"]["view"]["predictions"]
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="236" viewBox="0 0 800 236" role="img" aria-labelledby="title">
  <title id="title">Agent3's original guess, repeat and reversed draw with earlier predictions fixed</title>
  <rect width="800" height="236" rx="10" fill="#f6f7f4"/>
  <path d="M226 102H774M226 162H774" stroke="#d1dbdc"/>
  <g fill="#193443" font-family="Arial,sans-serif" font-size="18">
    <g font-size="15" font-weight="bold" fill="#116458">
      <text x="36" y="31">Prior predictions</text><text x="272" y="31">Agent3</text>
      <text x="385" y="31">Draw</text><text x="511" y="31">Prediction</text><text x="670" y="31">Next step</text>
    </g>
    <text x="36" y="120">Agents 1 and 2</text><text x="36" y="150" font-weight="bold">{history}</text>
    <path d="M174 132H215V72H251M215 132H251M215 132V192H251" stroke="#476774" stroke-width="2" fill="none"/>
    <path d="M258 72l-10 -5v10zM258 132l-10 -5v10zM258 192l-10 -5v10z" fill="#476774"/>{''.join(rows)}
  </g>
</svg>
"""


def tex_table(data):
    """Keep the PDF's signals and reversal marks tied to the same runs."""
    runs = {(r["path"], r["rule"]): r for r in data["runs"]}
    lines = []
    for path in ORDER:
        if path == ORDER[2]:
            lines.append(r"\addlinespace[2pt]")
        cells = [rf"\seq{{{path}}}"]
        for rule in RULES:
            r = runs[path, rule]
            bits = ["0"] * len(path)
            for k, event in r["probes"].items():
                bits[int(k) - 1] = str(int(event["main"] == event["flip"]))
            cells.append(rf"\pred{{{path}}}{{{r['predictions']}}}{{{''.join(bits)}}}")
        lines.append("&".join(cells) + r"\\")
    return "\\newcommand{\\predictionRows}{%\n" + "\n".join(lines) + "%\n}\n"


def write_markdown(data, archive, writeup):
    md = writeup / "report.md"
    source = update_markdown(md.read_text(), tables(data, archive))
    # This target also holds the author's prose. Replace only after a full write.
    temp = md.with_suffix(".md.tmp")
    temp.write_text(source)
    temp.replace(md)


def write_html(writeup):
    markdown = MarkdownIt("commonmark").enable("table")
    body = markdown.render((writeup / "report.md").read_text())
    template = (writeup / "report.html.in").read_text()
    (writeup / "report.html").write_text(template.replace("__BODY__", body))


def render(data, archive, writeup):
    write_markdown(data, archive, writeup)
    (writeup / "branches.svg").write_text(diagram(archive))
    (writeup / "predictions.tex").write_text(tex_table(data))
    write_html(writeup)
