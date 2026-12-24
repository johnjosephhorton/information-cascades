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
	cp -R data results writeup cascades Makefile /export/
	cp build/paper/cascades-paper.pdf /export/writeup/

.PHONY: all reproduce replay analyze dashboard report paper test verify clean help
all: reproduce
reproduce: test paper
	$(PY) -m cascades.workflow verify

replay analyze verify: setup
	$(PY) -m cascades.workflow $@

dashboard: analyze

report: analyze
	$(PY) -m cascades.workflow report

test: setup
	$(PY) -m pytest -q -p no:cacheprovider

paper: report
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
	rm -f build/information-cascades.ep
	rm -f writeup/report.html

help:
	@echo "make [reproduce]   Locked setup, tests, replay, report, PDF and verification"
	@echo "make setup         Install pinned Python and locked dependencies with uv"
	@echo "make verify        Check source integrity and compare fresh outputs without updating them"
	@echo "make replay        Replay every recorded decision through EDSL"
	@echo "make analyze       Generate the CSV, JSON and interactive dashboard"
	@echo "make report        Update the Markdown tables, SVG, TeX table and HTML"
	@echo "make paper         Build the one-page PDF with pdfLaTeX"
	@echo "make test          Run tests without live calls"
	@echo "make container     Build in Docker and run reproduction without a network"
	@echo "make filetree      Create and restore a local EDSL FileTree"
	@echo "make clean         Remove build/ and rendered report HTML only"
	@echo "make live RUN=ID   New, potentially billable Codex experiment (132 decisions)"
	@echo "make resume RUN=ID Continue that experiment from saved actions"
	@echo "make analyze-live RUN=ID  Analyze an existing completed run"

.PHONY: filetree
filetree: reproduce
	$(PY) -m cascades.package
