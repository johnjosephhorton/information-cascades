# A small Markdown study built with Make

This example uses Python's standard library, Pandoc and pdfLaTeX. Use the project's own toolchain and record the tested versions. Start with the inputs and scripts below. Treat the sample as fictional.

| File | Role |
|---|---|
| `data/raw/outcomes.csv` | One row per assigned unit, with a unique ID and a binary completion flag |
| `src/summarize.py` | Read the CSV given as the first argument and write one summary row per arm to stdout |
| `src/table.py` | Read the summary CSV and write a captioned Markdown table to stdout |
| `writeup/report.md` | Editable narrative, ending with a brief introduction to the table |

## Build graph

The same summary can supply a table, a plot and a numerical check. The sample includes one table. Pandoc appends it at render time, keeping authored prose untouched. When the Markdown itself is the deliverable, include the generated table in a marked block or link it from the source.

```make
.DEFAULT_GOAL := paper
.DELETE_ON_ERROR:
PYTHON ?= python3
SUMMARY := results/completion_by_arm.csv
TABLE := writeup/tables/completion_by_arm.md
PDF := build/paper/report.pdf

.PHONY: paper analyze verify reproduce clean
paper: $(PDF)
analyze: $(SUMMARY)
reproduce: paper
	$(MAKE) verify

$(SUMMARY): data/raw/outcomes.csv src/summarize.py
	mkdir -p "$(@D)"
	$(PYTHON) src/summarize.py "$<" > "$@.tmp" && mv "$@.tmp" "$@"

$(TABLE): $(SUMMARY) src/table.py
	mkdir -p "$(@D)"
	$(PYTHON) src/table.py "$<" > "$@.tmp" && mv "$@.tmp" "$@"

$(PDF): writeup/report.md $(TABLE)
	mkdir -p "$(@D)"
	pandoc --resource-path=writeup --pdf-engine=pdflatex -o "$@" "$<" "$(TABLE)"

verify:
	@set -eu; tmp=$$(mktemp -d); trap 'rm -f "$$tmp/summary" "$$tmp/table"; rmdir "$$tmp"' EXIT; \
	$(PYTHON) src/summarize.py data/raw/outcomes.csv > "$$tmp/summary"; \
	cmp "$$tmp/summary" "$(SUMMARY)"; \
	$(PYTHON) src/table.py "$$tmp/summary" > "$$tmp/table"; \
	cmp "$$tmp/table" "$(TABLE)"

clean:
	rm -f "$(PDF)" "$(SUMMARY).tmp" "$(TABLE).tmp"
```

The example keeps the durable CSV and Markdown table when cleaning. The verification recipe compares freshly computed files against the saved files without rewriting them. Run `make verify` before rebuilding when checking an existing snapshot for drift. Use a separate numerical check for correctness, such as reconciling the number assigned in each arm against the roster.

Add any real dependency to the target that consumes it. For example, if the PDF reads a bibliography and a figure, add both to the PDF prerequisites and pass the bibliography to Pandoc. If a lockfile determines the interpreter environment, give the environment its own target and make the analysis depend on it.

## What the reader should see

A short README can be sufficient.

> Read the report in `writeup/report.md` and the table in `writeup/tables/completion_by_arm.md`. From the root, run `make reproduce` to generate `build/paper/report.pdf` and verify the summary. The build uses the archived observations in `data/raw/outcomes.csv`. See `data/README.md` for the source and inclusion rules.

For a manuscript paragraph, include the comparison and the exact denominator in ordinary prose.

> Seven of ten assigned units completed the task in the reminder arm, compared with five of ten in the comparison arm. The observed difference was 20 percentage points. With only ten units per arm, that estimate is imprecise.

When the underlying figures can change, render the numbers in that paragraph from the same summary as the table.
