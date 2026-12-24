---
name: research-handoff
description: Prepare an empirical research project for another agent to audit and extend. Use when turning a study into a reproducible handoff, mapping claims to data and code, documenting experiment lineage, or designing the next discriminating test.
---

# Hand off an empirical study

Optimize for two questions a new investigator will ask. Can I reproduce a particular claim from the evidence? What observation would change the explanation?

## Find the evidence boundary

Inspect the existing manuscript, raw or archived inputs, execution entry points, dependency locks and results before prescribing a layout. Trace one important number backward. Identify the independent sampling unit, the decision or measurement unit, the assignment mechanism and the keys that join observations. Record exclusions, censoring and repeated measurements.

Distinguish replaying observations, computing a new analysis of old data, rehearsing with synthetic inputs and collecting new data. Use the existing offline path first. If evidence is inaccessible, record the exact gap and how it limits the study. Never fill it with synthetic observations. Keep secrets, restricted records and paid or externally visible actions outside the default build. Observe the user's authorization and budget.

## Build only the pieces the project needs

- Put a short orientation in the project's agent guide. Give the next investigator commands, expected outputs, editable sources, invariants, known failure modes and the first safe change. Preserve existing instructions.
- Expose the design from executable configuration where possible. Otherwise check a declarative description against the implementation. For sequential protocols, compare saved machine definitions, reconstruct each participant's actual information and check how branches enter future history.
- Preserve primary inputs and provenance. Use stable IDs, parent IDs, versions, hashes, commands, environment, status and deviations. Label retrospective hypotheses, incomplete attempts, null results and unknowns honestly. Reference existing records rather than duplicating sensitive data.
- Attach each material empirical claim to its manuscript location, evidence path, computation or selector, expected values and limits. Include denominators. Prefer domain-specific checks when estimates need uncertainty, rounding, tolerance or statistical recomputation. The [portable ledger recipe](references/ledger.md) handles exact checks against local JSON.
- Keep authored expectations independent of computed results. Make verification read-only with respect to the evidence and the results being verified. Rebuild into isolation and compare when possible. A green check on a number cannot validate a causal interpretation.
- Integrate with the existing build tool. Give intermediate files concrete dependencies and make the default reproduction independent of fresh collection. Keep the analysis command for a particular experiment recoverable from its record. Include new inputs in packaging and CI where applicable.

## Make the next step informative

Select a live ambiguity. Write down at least two candidate explanations and find a feasible contrast where their predictions differ. If they agree on all available cases, preserve that result. State what is manipulated, held fixed and measured, how to match cases, the decision rule, a cost or workload bound, and what result would weaken the hypothesis. Put proposals apart from completed findings.

When extending the project, assign a new analysis or experiment ID. Keep the original reproducible. For sequential designs distinguish scoring on frozen histories from generating new histories. Record the new result, even when it is negative, and point back to its parent. See [two worked examples](references/examples.md) for transferring the approach.

## Test the handoff

From a fresh or isolated checkout, follow the guide to reproduce a claim. Change one denominator or remove a required observation in a temporary copy and confirm verification fails for the intended reason. Test a missing intermediate and an unchanged rebuild when relevant. Check that the original still reproduces after the extension. Summarize what ran, what remains unverified, where the evidence lives and which actions require new authorization.
