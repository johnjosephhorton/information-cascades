# Open experiments

These are proposals. No additional participant calls have been made. Call counts describe one complete panel before retries. Use a price per call from relevant measured usage to budget any new collection.

## 003 · Vary the strength of the final signal

[002](../experiments/002_benchmark/findings.md) found zero disagreements between two candidate decision rules. The priority is to create a situation where they predict different answers.

Hold six prior red guesses fixed. Tell the final agent that the earlier agents had ordinary signals with accuracy 2/3 and a common rule of maximizing posterior success given earlier guesses, breaking ties toward their own signal. Disclose that the final signal is generated separately. Randomly assign its accuracy to 2/3 or 8/9. Present a blue signal in both cases. Reverse all colors for the paired comparison. Prior odds are equal. State explicitly that the supplied histories and draws are diagnostic cases.

| Earlier guesses | Opposing signal | Bayesian prediction | Weighted vote prediction |
|---|---|---|---|
| RRRRRR | Blue, odds 2 to 1 | Red | Red |
| RRRRRR | Blue, odds 8 to 1 | Blue | Red |
| BBBBBB | Red, odds 2 to 1 | Blue | Blue |
| BBBBBB | Red, odds 8 to 1 | Red | Blue |

The Bayesian public lead is two log-base-two units. Counting each vote gives six. The opposing signal subtracts one or three units. Both alternatives weight the new signal by its stated reliability. Check these cases synthetically before any paid run.

Use four terminal requests per replicate. Fix the number of replicates, model, prompt variants and seed schedule before collection. Measure the change in the share choosing the opposing color. Add comprehension checks in a separate sample. A switch toward the stronger signal alone cannot identify exact Bayesian reasoning. These cases test conditional decisions, with no new seven-agent chains.

## Other extensions

| Proposal | Intervention and outcome | Identification risk and control | Requests per panel |
|---|---|---|---|
| 004 Delayed disclosure | Reveal all previous draws from turn 5. Measure first departure from a misleading lead | Fork the same four boards just before turn 5. Compare both continuations with identical remaining draws | 4 × (4 + 2 × 3) = 40 main calls |
| 005 Model comparison | Change only model. Compare flip rates and final choices | Replay matched requests to isolate individual response differences. Separate these from new endogenous histories | 132 per model |
| 006 Longer boards | Continue four paths by four contrary signals. Measure persistence through turn 11 | Keep the first seven requests fixed and label right-censored durations | 4 × 3 × 11 = 132 main calls per fresh panel |
| 007 Confidence disclosure | Collect a guess and confidence, then randomize whether the next agent sees confidence | Eliciting confidence itself can change responses. Use identical elicitation in both arms | 4 × 2 × 7 = 56 main calls |
| 008 Natural incidence | Sample a true urn and draws. Randomize disclosure and measure final accuracy | Use matched paths, log assignment probabilities and plan board-level inference | 14 main calls per paired path |

Before implementing a proposal, register its concrete plan and data destination in a new experiment directory. Record deviations and inconclusive results there.
