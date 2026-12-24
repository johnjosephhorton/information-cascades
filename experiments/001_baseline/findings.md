# 001 · Disclosure in a sequential urn game

**Completed pilot.** [Design](../../experiment.yaml) · [Run record](provenance.json) · [Results](results.json) · [Paper](../../writeup/report.md)

With only earlier predictions available, both matching starts sustained unanimity through five contrary draws. Moving the first contrary signal one turn earlier eliminated that pattern on both paths. Revealing earlier draws broke unanimity at the fourth decision on both matching starts (C002–C004).

Identical repeats changed no decisions (C005). Reversing the current draw changed two of eight decisions in each public treatment (C006). In the two matching starts, the final choices differed between public treatments even though each was insensitive to the reversal (C007). The next question is whether a simple decision rule also reproduces this behavior.

Use `make experiment EXPERIMENT=001_baseline` for the summary. For a disputed turn, find its path, rule, turn and kind in [the CSV](../../results/decisions.csv), then inspect the matching event in `data/pilot/<path>/<rule>.json`. Each aligned probe triple in the summary orders main, repeat and flip. The Agent4 arrays order own draw, earlier predictions, earlier draws and final guess. An empty history string denotes a hidden field in these arrays.
