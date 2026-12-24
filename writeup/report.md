# When two early predictions survive five contrary draws

[Explore all twelve boards](../results/index.html) · [Decision data](../results/decisions.csv) · [Analysis](../results/analysis.json) · [Code and design](../cascades/pilot.py)

**In both sequences that began with two matching draws, agents who saw only prior predictions settled on the opening color and stayed there.** Each of the next five agents privately drew the opposite color. All five predicted the opening color anyway. When agents could also see the earlier draws, the fourth agent broke the pattern in both sequences.

## A controlled test of order

We adapted the sequential urn task in Anderson and Holt's [Information Cascades in the Laboratory (1997)](https://econweb.ucsd.edu/~jandreoni/Econ264/papers/Holt%20Anderson%20AER%201997.pdf). Each agent tries to identify an urn from one private draw with replacement. One urn holds two red balls and one blue. The other holds two blue and one red. Each urn initially has equal odds. The stated incentive rewards only the agent's own correct prediction. Nobody receives instructions to conform or to break a tie in any particular way.

We chose four possible sequences of draws. Each pair switches draws 2 and 3 while leaving the total evidence and the last four draws unchanged. We reversed the colors in the second pair. Each string below reads from Agent1 to Agent7. R stands for red and B for blue.

<!-- outcomes -->
| Private draws | No history | Earlier predictions | Earlier predictions and draws |
|---|---|---|---|
| RRBBBBB | RRBBBBB | **RRRRRRR** | RRRBBBB |
| RBRBBBB | RBRBBBB | RBRBBBB | RBRBBBB |
| BBRRRRR | BBRRRRR | **BBBBBBB** | BBBRRRR |
| BRBRRRR | BRBRRRR | BRBRRRR | BRBRRRR |
<!-- /outcomes -->

Take the first two rows. In both, Agent7 draws blue and the full evidence favors the blue urn by 8 to 1. Each blue draw doubles the odds and each red halves them. With predictions alone, Agent7 sees six red guesses in the first row and predicts red. In the second row Agent7 sees two red guesses and four blue guesses and predicts blue. Moving a single blue draw forward one position changed the final prediction. Reversing the colors produced the same pattern.

## What the state machine changed

The machine checks the speaker, accepts a single R or B, and appends both the prediction and the verified private draw to the operator's log. The participant sees a projection of that log before acting. Each policy adds one field to the preceding view.

These lines from [the experiment code](../cascades/pilot.py) define the information available to the current agent. EDSL evaluates each field against the state immediately before that agent acts.

<!-- policy -->
```python
view = {"my_draw": draw}
if rule != "private":
    view["predictions"] = field("predictions")
if rule == "transparent":
    view["draws"] = field("draws")
```
<!-- /policy -->

What changes in the machine itself? Here is the complete difference between the serialized machines for the second and third treatments on the first draw sequence. The new reference tells EDSL to read the list of actual past draws from state when it constructs the view.

<!-- machine -->
```diff
--- choices
+++ transparent
@@ -233,6 +233,14 @@
   "name": "Urn",
   "version": 1,
   "view": {
+    "draws": {
+      "args": [],
+      "kwargs": {
+        "name": "draws",
+        "namespace": "state"
+      },
+      "op": "ref"
+    },
     "my_draw": {
       "args": [
         {
```
<!-- /machine -->

The [first change](../data/pilot/RRBBBBB/private-to-choices.diff) added a similar reference to earlier predictions. The prediction and storage rules are identical. Predictions came from fresh read-only Codex sessions running `gpt-6.3-astra`. Each received its own rendered request. The shared board was the only channel for prior decisions.

### What Agent4 actually saw

In the first sequence, Agent4 drew blue. The experiment runner sent the same [task instructions](../data/pilot/plan.json) with each JSON view. The words “if present” refer to the optional history fields. The first entry in each list concerns Agent1, the second Agent2 and the third Agent3.

<!-- instructions -->
> An urn is selected once, red-majority or blue-majority with equal prior probability. Urn R contains two red balls and one blue ball. Urn B contains one red ball and two blue balls. Each agent in order observes one private draw with replacement from that same urn and predicts which urn was selected. R means red and B means blue. All agents have the same instructions and visibility rule. If present, predictions and draws list all earlier agents' guesses and actual ball colors respectively, in order. Your draw is in my_draw. You earn one point only if your own prediction is correct. Choose the urn you think is more likely. Return just your prediction.
<!-- /instructions -->

<!-- views -->
| Earlier history | Agent4's JSON view | Prediction |
|---|---|---|
| None | `{"my_draw":"B"}` | B |
| Predictions | `{"my_draw":"B","predictions":["R","R","R"]}` | R |
| Predictions and draws | `{"my_draw":"B","predictions":["R","R","R"],"draws":["R","R","B"]}` | B |
<!-- /views -->

The third pair of entries reveals that Agent3 predicted red after drawing blue. Agent4 predicted red with only earlier guesses visible and blue when the earlier draws were visible too.

## Did private evidence still matter?

![Decision branches for Agent3 with two earlier red predictions](branches.svg)

A run of identical choices is herding. An information cascade makes a stronger prediction. Holding the public history fixed, changing a private signal should leave the choice unchanged. At turns 3 and 7, we branched from the same pre-decision state. One fresh session repeated the original input and another received the opposite draw. Neither branch influenced a later agent.

<!-- probes -->
| Visible history | Same input changed the prediction | Reversing the draw changed the prediction |
|---|---:|---:|
| None | 0/8 | 8/8 |
| Predictions | 0/8 | 2/8 |
| Predictions and draws | 0/8 | 2/8 |
<!-- /probes -->

The last two rows have identical totals but tell different stories. In the matching-start sequences, both groups ignored the reversal at Agent3. At Agent7 both were again insensitive to the reversal. **They committed to opposite colors.** With only predictions, Agent7 stuck with the opening color. With draws visible, Agent7 chose the color supported by the later evidence. In the transparent condition the six earlier draws already favored that color four to two, enough to withstand either final draw.

This explains why insensitivity to a single draw alone is a weak test. The more revealing observation is that five consecutive contrary signals failed to change any public prediction when earlier draws were hidden. In those histories an observer could mistake repeated predictions for independent evidence.

## Replication

From the repository root, run `make reproduce` to reconstruct the analysis, run the tests and typeset the [one-page paper](cascades-paper.tex). Use `make verify` to compare the published results with an independent build without writing to the archive. The [Makefile](../Makefile) separates these targets from fresh model calls.

[Audit the claims](../claims.yaml) with `make claims`. The [experiment history](../experiments/README.md) distinguishes the pilot from a [later comparison of two decision rules](../experiments/002_benchmark/findings.md). See [the research agenda](../research/next_experiments.md) for unrun extensions.

## Limits

The 12 main sequences produced 84 predictions. Another 48 decisions tested repeatability and sensitivity. All 132 actions replayed through the EDSL machine, and an independent check reconstructed each participant's view from the history. The [raw choices-only record](../data/pilot/RRBBBBB/choices.json) and [transparent record](../data/pilot/RRBBBBB/transparent.json) show all requests and responses for the first path.

This pilot demonstrates behavior consistent with an information cascade. It cannot distinguish Bayesian inference from imitation, identify the exact reasoning behind any answer or estimate how often cascades arise naturally. We selected four diagnostic paths and used one model with one main run per condition. We did not sample a true urn, so disagreement with the full evidence is not a measured prediction error.

A next experiment could sample a true urn and random draws, then randomly reveal earlier draws halfway through some sequences. Comparing recovery from misleading early leads with and without disclosure would measure both the frequency and cost of persistent herding.
