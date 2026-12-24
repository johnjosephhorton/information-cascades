.DEFAULT_GOAL := reproduce
.DELETE_ON_ERROR:
UV ?= uv
PY := .venv/bin/python
export PYTHONDONTWRITEBYTECODE := 1
export SOURCE_DATE_EPOCH := 1798070400
export TZ := UTC
export LC_ALL := C
export PYTHONUTF8 := 1

.PHONY: setup lock
setup: .venv/.locked

.venv/.locked: uv.lock pyproject.toml .python-version
	$(UV) sync --locked --python "$$(cat .python-version)"
	$(PY) -c "import edsl.sharedstate"
	touch $@

lock:
	$(UV) lock

.PHONY: image container
IMAGE ?= information-cascades:local
image:
	docker build -t "$(IMAGE)" .

container: image
	docker run --rm --network none "$(IMAGE)" make verify
	mkdir -p build/container
	docker run --rm --network none -v "$(CURDIR)/build/container:/export" "$(IMAGE)" make export-container

.PHONY: export-container
export-container: reproduce
	cp -R data results writeup cascades Makefile $(REPLAY) /export/
	cp -R AGENTS.md README.md experiment.yaml claims.yaml research experiments skills /export/
	cp build/paper/cascades-paper.pdf /export/writeup/
	mkdir -p /export/site
	cp build/site/index.html /export/site/

.PHONY: all reproduce replay analyze dashboard report paper test verify clean help
all: reproduce
reproduce: test paper experiments readme site
	$(MAKE) verify

verify: validate claims
	$(PY) -m cascades.readers verify
	$(PY) -m cascades.workflow verify

# Only explicit design edits refresh the checked-in design. Expected claims are authored.
STUDY := $(PY) -m cascades.study
BASELINE := experiments/001_baseline/results.json
BENCHMARK := experiments/002_benchmark/results.json
export USD_PER_CALL COMPARE_RUN
.PHONY: describe design validate dry-run cost claims experiment experiments compare
describe design validate dry-run cost: setup
	@$(STUDY) $@

claims: setup
	@$(PY) skills/research-handoff/scripts/check_claims.py claims.yaml

$(BASELINE): build/replay.json cascades/study.py
	@$(STUDY) baseline

$(BENCHMARK): build/replay.json cascades/study.py cascades/benchmark.py
	@$(STUDY) benchmark

experiments: $(BASELINE) $(BENCHMARK)
EXPERIMENT ?= 001_baseline
ifeq ($(EXPERIMENT),001_baseline)
experiment: $(BASELINE)
	@echo $(BASELINE)
else ifeq ($(EXPERIMENT),002_benchmark)
experiment: $(BENCHMARK)
	@echo $(BENCHMARK)
else
experiment:
	$(error Choose EXPERIMENT=001_baseline or 002_benchmark)
endif

compare: experiments
	@$(STUDY) compare

# Keep the public commands as aliases. Only real files determine freshness.
ARCHIVE := $(wildcard data/pilot data/pilot/* data/pilot/*/*)
REPLAY := build/replay.json
SUMMARY := results/analysis.json
PDF := build/paper/cascades-paper.pdf
WORKFLOW := $(PY) -m cascades.workflow

# GitHub readers can see the overview without running JavaScript or rebuilding.
.PHONY: readme site
readme: writeup/figures/opening.svg
	@$(PY) -m cascades.readers summary

writeup/figures/opening.svg: $(SUMMARY) cascades/readers.py
	$(PY) -m cascades.readers figure

site: build/site/index.html

build/site/index.html: $(SUMMARY) cascades/readers.py cascades/explorer.html.in
	$(PY) -m cascades.readers site

replay: $(REPLAY)
analyze: $(SUMMARY) results/decisions.csv results/index.html
dashboard: results/index.html
report: analyze writeup/report.html writeup/branches.svg writeup/predictions.tex
paper: report $(PDF)

$(REPLAY): .venv/.locked Makefile data/checksums.json $(ARCHIVE) \
           cascades/__init__.py cascades/workflow.py cascades/pilot.py \
           cascades/replay.py cascades/support.py
	$(WORKFLOW) replay

results:
	mkdir -p $@

$(SUMMARY): $(REPLAY) cascades/analyze.py | results
	$(WORKFLOW) summary

results/decisions.csv: $(REPLAY) cascades/analyze.py | results
	$(WORKFLOW) csv

results/index.html: $(SUMMARY) cascades/board.html.in
	$(WORKFLOW) dashboard

# This file contains authored text too. Keep it even on an interrupted build.
.PRECIOUS: writeup/report.md
writeup/report.md: $(SUMMARY) cascades/report.py
	$(WORKFLOW) markdown

writeup/report.html: writeup/report.md writeup/report.html.in cascades/report.py
	$(WORKFLOW) html

writeup/branches.svg: $(REPLAY) cascades/report.py
	$(WORKFLOW) diagram

writeup/predictions.tex: $(SUMMARY) cascades/report.py
	$(WORKFLOW) predictions

test: setup
	$(PY) -m pytest -q -p no:cacheprovider

$(PDF): writeup/cascades-paper.tex writeup/predictions.tex
	@command -v pdflatex >/dev/null || { echo "Install TeX Live or use make container."; exit 1; }
	mkdir -p build/paper
	cd writeup && pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=../build/paper cascades-paper.tex > ../build/paper/pass1.log || { tail -25 ../build/paper/pass1.log; exit 1; }
	cd writeup && pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=../build/paper cascades-paper.tex > ../build/paper/pass2.log || { tail -25 ../build/paper/pass2.log; exit 1; }
	$(PY) -c 'from pypdf import PdfReader; p=PdfReader("build/paper/cascades-paper.pdf"); assert len(p.pages)==1, "Expected one page"'

# No other target invokes a participant or reads Codex credentials.
.PHONY: live resume analyze-live
export MODEL ?= gpt-6.3-astra
export WORKERS ?= 6
export RUN ?= trial-01
live resume analyze-live: setup
	$(PY) -m cascades.workflow $@

clean:
	rm -rf build/paper build/container
	rm -f $(REPLAY) build/information-cascades.ep build/dry-run.json build/comparison-*.json
	rm -f writeup/report.html build/site/index.html

help:
	@echo "make readme        Update the GitHub summary and its tracked figure"
	@echo "make site          Build the standalone explorer locally without publishing"
	@echo "make describe      Show the design derived from the EDSL machines"
	@echo "make design        Explicitly refresh experiment.yaml"
	@echo "make claims        Check claims.yaml against existing results"
	@echo "make validate      Validate design, treatment changes, views and both studies"
	@echo "make dry-run       Exercise synthetic participants without a provider"
	@echo "make cost          Count decisions and estimate USD with USD_PER_CALL"
	@echo "make experiment    Run offline EXPERIMENT=001_baseline or 002_benchmark"
	@echo "make compare       Compare rules, or use COMPARE_RUN=ID for a saved run"
	@echo "make [reproduce]   Locked setup, tests, replay, report, PDF and verification"
	@echo "make setup         Install pinned Python and locked dependencies with uv"
	@echo "make verify        Check source integrity and compare fresh outputs without updating them"
	@echo "make replay        Save the validated decisions in build/replay.json"
	@echo "make analyze       Generate the CSV, JSON and interactive dashboard"
	@echo "make report        Update the Markdown tables, SVG, TeX table and HTML"
	@echo "make paper         Build missing or stale outputs through the PDF"
	@echo "make test          Run tests without live calls"
	@echo "make container     Build in Docker and run reproduction without a network"
	@echo "make filetree      Create and restore a local EDSL FileTree"
	@echo "make clean         Remove the replay cache and build products"
	@echo "make live RUN=ID   New, potentially billable Codex experiment (132 decisions)"
	@echo "make resume RUN=ID Continue that experiment from saved actions"
	@echo "make analyze-live RUN=ID  Analyze an existing completed run"

.PHONY: filetree
filetree: reproduce
	$(PY) -m cascades.package
