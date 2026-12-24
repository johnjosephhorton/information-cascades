---
name: research-handoff
description: Use when an agent writes up research, organizes study files, or makes a report reproducible. Organize a reader-facing GitHub README, full research report, agent instructions, figures and reproducible builds.
---

# Research writeup and housekeeping

Leave a readable report and a project that someone else can rebuild from its root. Start by reading the local instructions, README, build file and current manuscript. Follow the user's requested format and existing project conventions. Use the defaults below for gaps. For a prose-only task, focus on the manuscript and its sources. Create directories only when there is something to put in them.

## Write for three readers

| File | Reader | Job |
|---|---|---|
| `README.md` | Someone arriving on GitHub | Tell the short version of the study in about two minutes. |
| `writeup/report.md` | Someone evaluating the research | Give the full design, evidence, methods, interpretation, citations and limitations. |
| `AGENTS.md` | Someone maintaining the project | Document editable sources, generated files, dependencies, commands, expected outputs, validation and recovery. |

## Make the README a short research article

Aim for 300–500 words excluding exhibits. A visitor should understand the question and finding without opening another file or running code.

1. Use a descriptive title. Ask the question in one or two sentences. Give the answer immediately, with its magnitude, denominator and most important qualification.
2. Show one informative figure near the top when available. Use a tracked, GitHub-renderable image, relative path, meaningful alt text and a caption that explains how to read it. Keep the central finding visible without JavaScript.
3. Explain what you did and what you learned in plain language. Include the design detail that makes the comparison informative and the limit that most affects interpretation.
4. Link to the full report, PDF, interactive explorer and data where available. Check what readers can actually open. GitHub's file view displays HTML source. Use a working site URL for an interactive experience or explain how to open a local file.
5. End with prerequisites and one reproduction command. Link to `AGENTS.md` for the file map, full command reference, build graph, troubleshooting and instructions for new runs.

Write the short and long versions separately. Reuse the same computed values and exhibits. When useful, provide `make readme` to update only marked empirical sections and the main figure. Verify that regeneration preserves authored text and that both versions agree on units, denominators and scope.

For a reader-facing website, generate a static, self-contained explorer from the same saved results. Give it a dedicated target such as `make site`. Keep the public payload limited to reviewed files. Check authorization, sensitive data, access settings and credential exposure before publishing. Verify the deployed page and its controls on desktop and mobile.

## Put each file in one predictable place

| Path from the project root | What belongs there |
|---|---|
| `Makefile` and dependency files | Entry points, runtime version and lockfile. Keep commands runnable from the root. |
| `data/raw/` | Original inputs or archived responses. Preserve their contents and original identifiers. |
| `data/README.md` | Sources, retrieval dates, units, keys, exclusions, access restrictions and how to obtain missing inputs. |
| `src/` or the project package | Scripts that prepare data, calculate estimates, draw figures and render the report. |
| `build/` | Regenerable intermediate files, logs, temporary TeX files and rendered deliverables such as `build/paper/report.pdf`. |
| `results/` | Reusable, machine-readable outputs such as `completion_by_arm.csv` and `estimates.json`. |
| `writeup/figures/`, `writeup/tables/` | Generated exhibits referenced by the manuscript. Keep editable artwork or templates separate. |
| `writeup/references.bib` | Bibliography when the renderer uses citation keys. Otherwise link sources in the text. |

Use descriptive, stable names such as `completion_by_arm.csv` and `completion_by_arm.pdf`. Let the renderer number exhibits. Use Git for revisions and separate run IDs for distinct collections. For example, save a new collection under `runs/2026-12-24_pilot_01/` with its inputs, configuration, raw responses and run metadata. Keep repository links relative to the file containing them. From `writeup/report.md`, use `figures/completion.png` and `../results/completion.csv`.

## Write the full report

1. Give the study a descriptive title. Open with the question, the answer and its most important qualification. Assume the reader has no chat history.
2. Explain what was observed, when, how the sample was constructed and what each comparison measures. Distinguish observations, simulations and illustrative examples. Report missing data and exclusions that change the denominator.
3. Give estimates with units, sample sizes, denominators and uncertainty where appropriate. Refer to each exhibit in the text. Captions should identify the population, comparison, units and any symbols a reader needs to interpret it.
4. Separate findings from interpretation. State material limitations. Cite sources near the claims they support. Close with the command that regenerates the report and a relative link to the underlying results.
5. Keep each document’s prose in its own editable source. Generate repeated values, tables and plots from saved results. If a program updates Markdown in place, restrict it to marked blocks, fail on missing or duplicate markers, and preserve everything outside them. Document any separately authored short paper or appendix.

## Make the build repeatable

- Use the project's build system. For a new computational study, expose the workflow through Make. Give each expensive intermediate a real file target and list the inputs, code, configuration and templates it reads. Create output directories in the recipe. Keep command aliases phony.
- Make `make paper` build the requested final format and every missing or stale prerequisite. A prose edit should only rerender the document. A second unchanged build should do no analysis. Use `make reproduce` for the full build and checks. Provide `make verify` when there are saved results to compare independently. See the [worked Make example](references/examples.md).
- Pin dependencies and document any system tools, fonts, environment variables and initial downloads. Save seeds, model names, actual prompts, parameters, input versions and raw responses where applicable. Record unknowns. A seed alone cannot reproduce a hosted model response.
- Keep network collection, paid inference and publishing behind explicit commands. Default builds use saved inputs. If an input is unavailable, report its expected path and the affected outputs. Never silently substitute a new sample.
- Track prose, code, configuration, dependency locks and shareable inputs or retrieval instructions. Track exhibits needed to read Markdown directly. Ignore caches, credentials, private records, scratch files and disposable builds. Limit `clean` to known generated files. Preserve observations, run history and authored text.
- If the project already maintains a claims ledger, follow its checks. An [optional JSON checker](references/ledger.md) is available for exact numerical comparisons.

## Before handing it over

- Build from a clean checkout or an isolated copy using the documented command. Check a missing intermediate and an unchanged second build. Compare a headline number and denominator with the saved results.
- Open the delivered format. Check links, citations, image paths, table widths, figure labels and page breaks. Verify that the intended files are included in the checkout or package. For CI delivery, confirm that the artifact can be downloaded.
- Inspect the diff for accidental edits, secrets, absolute local paths and stray generated files. Give the user the report location, rebuild command, checks performed and any remaining limitations. Keep the final message short.
