# Exact checks against JSON

Use [check_claims.py](../scripts/check_claims.py) with Python 3 and PyYAML. It reads local files and writes one JSON receipt to stdout. Exit code 0 means the declared checks passed. A nonzero exit means the ledger, evidence or expected values need inspection.

Use this format when the analysis already emits stable JSON. In the fictional example, place the ledger at the project root. All referenced files must exist beneath that root.

```yaml
version: 1
claims:
  - id: C001
    location: writeup/report.md#completion
    claim: Seven of ten assigned units finished.
    source: results/counts.json
    expected:
      /assigned: 10
      /finished: 7
    limitation: Completion alone cannot establish an effect.
```

Given a repository containing the skill under `skills/`, a Make target can use

```make
.PHONY: claims
claims:
	$(PY) skills/research-handoff/scripts/check_claims.py claims.yaml
```

Use the actual path to the script when installed elsewhere. Pin its dependency in the project's environment if adopting it. Paths use JSON Pointer syntax. Escape a literal slash with `~1` and a tilde with `~0`. List positions start at zero. Prefer stable named keys to row numbers. Quote YAML keys and values that might otherwise parse as booleans, numbers or dates. Match exact JSON types. For percentages include numerator and denominator, specifying the denominator population in the text. For floating estimates use a separate project-owned statistical check with an explicit tolerance.

The checker rejects duplicate IDs, missing files, invalid paths and mismatches. It checks that a manuscript file exists but does not verify the anchor, interpret prose, derive estimates from raw records or detect an entirely omitted claim. Audit coverage independently. Keep expectations under review and run the original study's independent validation alongside the ledger. Do not auto-accept new numbers after a failure.
