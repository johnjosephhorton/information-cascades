# 002 · Can the pilot distinguish counting votes from updating beliefs?

**Completed post hoc comparison.** [Design](design.yaml) · [Run record](provenance.json) · [Decision scores](results.json) · [Implementation](../../cascades/benchmark.py)

Both rules matched all 84 main decisions, 24 repeats and 24 reversals (C009). Neither rule received hidden information. We scored each agent at the history in its archived request. A benchmark prediction never replaced an earlier agent’s actual prediction.

## Why the rules agree

Suppose the first two guesses were red. With equal priors and a tie broken toward the private signal, each of those guesses reveals a red draw. Red is now favored 4 to 1. A private blue draw would reduce those odds to 2 to 1, so the third Bayesian agent predicts red either way. The third prediction therefore provides no new information. The same argument applies to each subsequent red guess.

A vote counter continues counting every red guess. With six public reds and one private blue, it still predicts red. The two rules imply different weights on the history but the same answer. When draws are visible, both rules count the actual draws once. With no history, both follow the single signal.

The tie rule is an analyst assumption. The participants received no tie instruction. Exact agreement on these deliberately selected histories cannot identify the agents’ reasoning or estimate performance on new paths. An impossible history under the deterministic Bayesian rule stops the scorer.

## What would separate them?

Give the final agent a more informative signal. After six red predictions, a blue signal worth three ordinary signals outweighs a two-unit lead but leaves a six-vote lead intact. See [the proposed contrast](../../research/next_experiments.md#003--vary-the-strength-of-the-final-signal). No new participant responses were collected.
