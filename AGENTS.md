# Continuing the information cascade study

Start with [the question and hypotheses](research/hypotheses.md), [experiment.yaml](experiment.yaml) and the [open experiments](research/next_experiments.md). The main result concerns order and disclosure on four fixed paths. The subsequent benchmark shows why agreement alone cannot identify reasoning.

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
