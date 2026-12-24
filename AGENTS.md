# Continuing the information cascade study

Start with [the question and hypotheses](research/hypotheses.md), [experiment.yaml](experiment.yaml) and the [open experiments](research/next_experiments.md). The main result concerns order and disclosure on four fixed paths. The subsequent benchmark shows why agreement alone cannot identify reasoning.

## Write for the right reader

Use `README.md` as the short research article for GitHub visitors. Aim for 300–500 words. Lead with the central comparison, embed the main figure and link to the full report, explorer, paper and data. Keep setup to a single reproduction command. Use `writeup/report.md` for the full study and this guide for operational detail.

Run `make readme` to regenerate the figure and the marked data summary from `results/analysis.json`. Keep authored text outside the markers. Run `make site` to generate the standalone explorer in `build/site/index.html`. The public site uses only a selected set of decision fields and works without network requests. The full research board in `results/index.html` also links to the decision logs. Review the generated page before a release.

The [live explorer](https://john-joseph-horton.com/information-cascades/) is served from the separate `gh-pages` branch. To update it after authorization, run `make reproduce`, scan the output for credentials, and inspect the controls on mobile and desktop. In a clean checkout of `gh-pages`, replace only `index.html` with the verified file from `build/site/`. Review that diff, commit and push that branch, then compare the served HTML with the local build. Publishing is separate from reproduction. The repository and site are public. Keep unreviewed records and secrets out of all branches.

## Write up a result

- Edit the main report in [writeup/report.md](writeup/report.md). Keep authored prose outside paired comment markers. Change the generator in `cascades/report.py` to revise a generated block, the SVG or the TeX table. Use `make report` to refresh the Markdown and HTML.
- The one-page paper has its own source in `writeup/cascades-paper.tex`. Check its prose against the report when results change. Run `make paper` and inspect `build/paper/cascades-paper.pdf` for overflow and legibility.
- Save tabular and machine-readable outputs in `results/`. Put an extension's design, provenance, findings and results together in `experiments/<id>/`. Use stable names and relative links from the manuscript, such as `../results/decisions.csv`. Keep scratch products under `build/`.
- Give the unit and denominator for each estimate. Distinguish main decisions from repeats and reversals. Label retrospective analyses and synthetic examples. Run `make reproduce` before delivery and inspect the Git diff for unintended changes to raw data or unrelated outputs.

## Choose the shortest path

| Goal | Command | Evidence |
|---|---|---|
| Inspect the executable design | `make describe` | Observable fields extracted from each EDSL machine |
| Audit a reported number | `make claims` | [Claims and JSON pointers](claims.yaml) checked against saved files |
| Audit the entire study before edits | `make verify` | Independent replay, both experiments, ledger and generated report sections |
| Rehearse with a deterministic participant | `make dry-run` | `build/dry-run.json`, marked synthetic |
| Inspect model fit | `make compare` | [Scores by action and probe kind](experiments/002_benchmark/results.json) |
| Compare another completed pilot | `make compare COMPARE_RUN=trial-01` | `build/comparison-trial-01.json`, including how many histories differ |
| Rebuild and verify | `make reproduce` | Tests, paper, both experiments and independent checks |

Use GNU Make and uv. Only paper generation requires TeX. `make container` runs the full reproduction in Docker. The first setup downloads dependencies. For a stale result, inspect the diff before rebuilding. Use `make clean && make reproduce` to force a fresh offline build.

## Trace a decision

[Claim C006](claims.yaml) uses both `changed_on_flip` and `probes` under each rule in [analysis.json](results/analysis.json). Match rows of [decisions.csv](results/decisions.csv) on path, rule and turn. Compare the main guess with the flip and use repeat as the identical-input check. The same rows correspond to events in [an example log](data/pilot/RRBBBBB/choices.json). Only the main action advances history. Turns 3 and 7 are positions, and each treatment contributes eight paired cases.

## Extend the work

1. Read the [design decisions](research/design_decisions.md) and [limits](research/limitations.md). Pick a new ID under `experiments/` and name its parent. Record the hypothesis, contrast, outcome, tie handling and stopping rule before collecting observations. Label retrospective analyses explicitly.
2. Keep `data/pilot/`, its checksum manifest and the original plan fixed. For a new treatment, write a separate builder beside `cascades/pilot.py`, reuse the baseline machine where possible and save the serialized diff. Check what the participant actually sees with an independent reconstruction like `cascades/replay.py`. Changing the baseline constants in place invalidates replay.
3. Exercise the extension offline with synthetic decisions and a case that would fail under the old policy. Preserve turn order, branch isolation, response validation and history matching unless the change is the intervention. Give new outputs concrete Make targets and include new inputs in the Docker context.
4. Save provenance, results and findings, including nulls or failures. Add independently reviewed expectations to `claims.yaml` and the new IDs to provenance. A failing claim is evidence to investigate. Never refresh expected values automatically. Check the original study still reproduces.

## Cost and permissions

`make cost` counts decisions. Supply `USD_PER_CALL` only with a defensible estimate. `make live` and `make resume` invoke Codex and can incur charges. Use them only for authorized collection with an agreed model and budget. Use a unique RUN for each fresh trial. Keep raw trials under ignored `runs/` until reviewed. Replaying an archive never requires credentials or fresh decisions.

## Build and maintenance reference

Consult the [machine-derived design](experiment.yaml), [claims ledger](claims.yaml), [experiment history](experiments/README.md) and [next experiments](research/next_experiments.md). The [research-handoff skill](skills/research-handoff/SKILL.md) gives agents reusable conventions for organizing files, writing the report and rebuilding it from saved inputs.

| Command | Purpose |
|---|---|
| `make describe` | Inspect the executable policies and workload. Use `make design` to refresh the YAML explicitly. |
| `make claims` | Check the existing JSON files against 33 expectations across nine claims. |
| `make validate` | Replay the archive and check design and experiment results. |
| `make dry-run` | Run a synthetic panel offline and save `build/dry-run.json`. |
| `make cost` | Count calls. Pass an estimated mean cost with `USD_PER_CALL` to estimate spending before retries. |
| `make experiment EXPERIMENT=002_benchmark` | Build one offline study. The default ID is `001_baseline`. |
| `make compare` | Compare the two fixed rules with observed decisions. Set `COMPARE_RUN` to a saved trial label for a matched comparison with the pilot. |

The original report covers the pilot. The [subsequent analysis](experiments/002_benchmark/findings.md) explains why two different decision rules match all the observed choices. The ledger checks structured evidence. Read the linked interpretation and caveats when using a result.

### Download the paper

Open [the workflow runs](https://github.com/johnjosephhorton/information-cascades/actions/workflows/reproduce.yml), select a successful run and download `cascades-paper.pdf` under **Artifacts**. GitHub keeps the PDF for the repository’s configured artifact retention period.

### Reproduce the pilot

Run all commands from the repository root. The default workflow uses saved decisions and needs no API key or Codex installation. Initial setup downloads dependencies.

**With GNU Make and Docker**, run

```sh
make container
```

This builds a pinned Linux environment, verifies the checked-in outputs, then runs the tests, analysis and paper build with networking disabled. Allow several GB for TeX and fonts. Open `build/container/writeup/report.html`, `build/container/writeup/cascades-paper.pdf` or `build/container/results/index.html`. The standalone explorer is at `build/container/site/index.html`. The verified replay is saved in `build/container/replay.json`. The container leaves tracked files unchanged.

**With GNU Make, uv and TeX Live**, run

```sh
make paper
```

We used uv 0.11.13. Make installs Python 3.12.7 and the dependencies in `uv.lock` into a local virtual environment. The PDF needs pdfLaTeX with TikZ, newtx, Inconsolata and the packages in the [Dockerfile](Dockerfile). TeX distributions can produce different PDF bytes. Use the container for a consistent typesetting environment. Without TeX, run `make test` and `make report` after `make verify`.

### Incremental builds

Run `make paper` from a fresh checkout or after an edit. Each stage saves its output. Make compares file timestamps, so a second run with no changes does nothing. Use `make -n paper` to preview the work.

```text
data/pilot/ + data/checksums.json
└── build/replay.json
    ├── results/decisions.csv
    ├── writeup/branches.svg
    └── results/analysis.json
        ├── results/index.html
        ├── writeup/report.md → writeup/report.html
        └── writeup/predictions.tex + writeup/cascades-paper.tex
            └── build/paper/cascades-paper.pdf
```

Changing the LaTeX source only reruns typesetting. Editing the Markdown prose updates the HTML. Deleting the prediction table rebuilds that table and the PDF from saved analysis. A change to a pilot log triggers the checksum check before replay. If an input is missing or altered, the build stops without requesting new decisions.

The Make version bundled with macOS can miss changes within a single second. If an editor preserves timestamps or two saves happen that quickly, use `make -W writeup/cascades-paper.tex paper` to treat that input as changed. Substitute any other input path as needed.

Keep `writeup/report.md` as the editable manuscript. Make refreshes its marked sections when the analysis or report code changes. Use `make verify` for an independent comparison against the original recordings, or `make clean && make paper` for a full rebuild.

| Target | Effect |
|---|---|
| `make setup` | Create the locked Python environment. |
| `make verify` | Check archive hashes, replay in memory and compare freshly generated results and report sections to the checkout without updating them. |
| `make test` | Exercise the rules, recorded decisions, failure paths and interrupted runs without model calls. |
| `make replay` | Validate all actions and views against new EDSL machines and save the 12 runs and 132 decision rows in `build/replay.json`. |
| `make analyze` | Regenerate `results/decisions.csv`, `analysis.json` and the interactive `index.html`. |
| `make report` | Run analysis, update marked sections in `writeup/report.md` and build the SVG, LaTeX table and `writeup/report.html`. |
| `make paper` | Update stale or missing outputs. When the PDF needs a rebuild, typeset twice and check that `build/paper/cascades-paper.pdf` is one page. |
| `make reproduce` or `make` | Run tests, update the study through the PDF and independently verify the results. |
| `make filetree` | Reproduce, package the tracked study and rendered HTML and PDF as `build/information-cascades.ep`, then restore and byte-check every file. Requires a Git checkout. No upload. |
| `make clean` | Remove the replay cache, built paper, container exports, FileTree package and rendered report HTML. Preserve the archive, checked-in outputs, environment and live runs. |

### From the archive to the report

The [plan](data/pilot/plan.json) fixes four draw paths, three information policies, seven turns and two probe positions. Each of the 12 sequences contributes seven main decisions and four independent probes. Only the main decisions advance the shared history.

1. [The runner](cascades/pilot.py) rebuilds each machine and compares its definition, rendered requests, accepted actions and final state to the saved log. The [machine diffs](data/pilot/RRBBBBB/choices-to-transparent.diff) show how a policy changes the information available to an agent.
2. [The replay](cascades/replay.py) reconstructs each view independently from earlier decisions. [The analysis](cascades/analyze.py) summarizes the validated records by information policy. In the CSV, `kind` distinguishes the main action, a repeated request and a reversed private signal. Compare rows with the same `path`, `rule` and `turn`. Only turns 3 and 7 have branches.
3. [The report builder](cascades/report.py) reads the analysis and archive. Edit the prose in [writeup/report.md](writeup/report.md) directly. Make replaces only the sections delimited by paired HTML comments. The [one-page paper](writeup/cascades-paper.tex) shares the generated prediction table.

The pilot originated in the EDSL shared-state experiments and was archived as Expected Parrot FileTree `a42ee5a5-f990-4d1d-a92c-19ec1598e4bc`. All necessary records are in [data/pilot](data/pilot), with a [SHA-256 manifest](data/checksums.json). The source dependency pins [EDSL revision cb04f6c](https://github.com/expectedparrot/edsl/tree/cb04f6c6eac38cf62ac64a98809aefcb548e7435). Reproduction requires no sibling repositories or access to the original FileTree. Use `make lock` only when intentionally changing dependencies.

### Collect new decisions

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
