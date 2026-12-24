# Information cascades in EDSL

Can two early predictions outweigh five later private signals? Seven agents predict which of two urns produced a sequence of draws. We change which parts of the shared state they see, then replay selected turns with the private draw reversed.

[Read the report](writeup/report.md) · [Explore the boards locally](results/index.html) · [Inspect the decisions](results/decisions.csv) · [See the state machine](cascades/pilot.py)

## Reproduce the pilot

Run all commands from the repository root. The default workflow uses saved decisions and needs no API key or Codex installation. Initial setup downloads dependencies.

**With GNU Make and Docker**, run

```sh
make container
```

This builds a pinned Linux environment, verifies the checked-in outputs, then runs the tests, analysis and paper build with networking disabled. Allow several GB for TeX and fonts. Open `build/container/writeup/report.html`, `build/container/writeup/cascades-paper.pdf` or `build/container/results/index.html`. The container leaves the source checkout unchanged.

**With GNU Make, uv and TeX Live**, run

```sh
make verify
make
```

We used uv 0.11.13. Make installs Python 3.12.7 and the dependencies in `uv.lock` into a local virtual environment. The PDF needs pdfLaTeX with TikZ, newtx, Inconsolata and the packages in the [Dockerfile](Dockerfile). TeX distributions can produce different PDF bytes. Use the container for a consistent typesetting environment. Without TeX, run `make test` and `make report` after `make verify`.

| Target | Effect |
|---|---|
| `make setup` | Create the locked Python environment. |
| `make verify` | Check archive hashes, replay in memory and compare freshly generated results and report sections to the checkout without updating them. |
| `make test` | Exercise the rules, recorded decisions, failure paths and interrupted runs without model calls. |
| `make replay` | Apply all archived actions to new EDSL machines and check what every agent saw. |
| `make analyze` | Regenerate `results/decisions.csv`, `analysis.json` and the interactive `index.html`. |
| `make report` | Run analysis, update marked sections in `writeup/report.md` and build the SVG, LaTeX table and `writeup/report.html`. |
| `make paper` | Run the report build, typeset twice and check that `build/paper/cascades-paper.pdf` is one page. |
| `make reproduce` or `make` | Run tests, rebuild the study through the PDF and verify the regenerated files. |
| `make filetree` | Reproduce, package the tracked study and rendered HTML and PDF as `build/information-cascades.ep`, then restore and byte-check every file. Requires a Git checkout. No upload. |
| `make clean` | Remove the built paper, container exports, FileTree package and rendered report HTML. Preserve the archive, checked-in outputs, environment and live runs. |

## From the archive to the report

The [plan](data/pilot/plan.json) fixes four draw paths, three information policies, seven turns and two probe positions. Each of the 12 sequences contributes seven main decisions and four independent probes. Only the main decisions advance the shared history.

1. [The runner](cascades/pilot.py) rebuilds each machine and compares its definition, rendered requests, accepted actions and final state to the saved log. The [machine diffs](data/pilot/RRBBBBB/choices-to-transparent.diff) show how a policy changes the information available to an agent.
2. [The analysis](cascades/analyze.py) reconstructs each view independently from earlier decisions. In the CSV, `kind` distinguishes the main action, a repeated request and a reversed private signal. Compare rows with the same `path`, `rule` and `turn`. Only turns 3 and 7 have branches.
3. [The report builder](cascades/report.py) reads the analysis and archive. Edit the prose in [writeup/report.md](writeup/report.md) directly. Make replaces only the sections delimited by paired HTML comments. The [one-page paper](writeup/cascades-paper.tex) shares the generated prediction table.

The pilot originated in the EDSL shared-state experiments and was archived as Expected Parrot FileTree `a42ee5a5-f990-4d1d-a92c-19ec1598e4bc`. All necessary records are in [data/pilot](data/pilot), with a [SHA-256 manifest](data/checksums.json). The source dependency pins [EDSL revision cb04f6c](https://github.com/expectedparrot/edsl/tree/cb04f6c6eac38cf62ac64a98809aefcb548e7435). Reproduction requires no sibling repositories or access to the original FileTree. Use `make lock` only when intentionally changing dependencies.

## Collect new decisions

These optional targets use an authenticated Codex CLI on the host. A new study requests 132 decisions and can incur charges. Failed subprocesses may retry. The original model was `gpt-6.3-astra`. Set `MODEL` to an available model if necessary and use the same name on resume. A fresh sample can yield different predictions.

```sh
make live RUN=trial-01 MODEL=gpt-6.3-astra WORKERS=6
```

Each participant receives a JSON request in a fresh session. Independent boards can run concurrently. Decisions within a board are sequential. The runner saves each accepted action in `runs/trial-01/` and analyzes the completed run under `runs/trial-01/results/`. A new run requires an unused label. To continue an interrupted experiment or analyze a completed one, use the corresponding target.

```sh
make resume RUN=trial-01 MODEL=gpt-6.3-astra WORKERS=6
make analyze-live RUN=trial-01
```

Live runs are ignored by Git and kept separate from the archived study and its report.
