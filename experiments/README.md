# Experiment history

| ID | Parent | Status | Evidence | Rebuild |
|---|---|---|---|---|
| [001_baseline](001_baseline/findings.md) | None | Completed pilot | Archived Codex decisions, C001–C008 | `make experiment EXPERIMENT=001_baseline` |
| [002_benchmark](002_benchmark/findings.md) | 001 | Completed post hoc analysis | Both rules agreed throughout, C009 | `make experiment EXPERIMENT=002_benchmark` |

The baseline uses the [root design](../experiment.yaml) and original evidence in `data/pilot/`. Each directory holds a provenance record, generated results and findings. The benchmark has its own [analysis design](002_benchmark/design.yaml). See [proposals](../research/next_experiments.md) for unrun ideas.

For each new attempt, record an ID, parent, design change, status, exact commands, sources, environment, expected and observed counts, cost if known, deviations, outcomes and limits. For a failed attempt, keep the last completed stage, diagnostic and recovery decision. Record nulls even when they change no headline. Keep private responses out of shared artifacts unless authorized.
