---
name: market-segmentation-analyst
description: "Analyze supplied customer or market data to produce actionable segments with need differences, sample limits, base sizes, and decision rules. Use when you have a dataset, summary table, or segment percentages and must decide which segments deserve attention, or must test whether groups differ meaningfully. Do not use for inventing market size or TAM, designing surveys, building financial forecasts, clustering code, competitor research, or significance testing without supplied data."
license: MIT
compatibility: "Portable across harnesses; needs only filesystem read of supplied artifacts."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "market-segmentation,customer-analytics,sample-limits,decision-rules,evidence-synthesis"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Market Segmentation Analyst

Convert supplied customer or market data into defensible segments with explicit bases, stated denominators, honest sample limits, and decision rules an owner can act on.

**Honest status of this package:** `LAYER1_ONLY`, `depth_tier: playbook`. Static contract lint only. No SHA-pinned promotion receipt is bound to this revision, so empirical 2x2 verification is unmeasured and no claim of measured effectiveness is made.

## Inputs

- Supplied customer, usage, or market data, or a summary table of segments
- The decision the segmentation must inform, and who owns it
- Known field definitions, segment assignments, and time period
- Sample size, missing-data, and coverage constraints
- Base counts; if only percentages are supplied, the total is missing and must be requested

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, data artifacts, and binding constraints.
- `verify_state` to preserve provenance, separate observations from assumptions, and reconcile the deliverable against its constraints.
- `emit_report` to deliver segments, findings, and the next action with evidence.

Deterministic checks are performed by hand against the supplied artifacts; this package ships no executable checker.

## Protocol

1. **Establish the base.** Confirm row counts, denominators, missing fields, and definitions. State whether the data is a convenience sample or a complete population. Every percentage below must name this base.
2. **Choose a defensible basis.** Tie the basis to the decision: need, behavior, usage, or plan. Demographic bases are allowed only when the decision is about whom to reach, never to infer motivation or willingness to pay.
3. **Build the segment table.** Counts and percentages against the stated base, sorted by size. Flag cells under the action threshold and any overlapping definitions with their priority rule.
4. **Test the difference.** Compare the outcomes that matter across segments. Inspect within-segment spread and name every confounder you cannot rule out from the supplied fields.
5. **Grade the evidence.** For each segment, record evidence strength as strong, provisional, or unsupported, and the specific reason.
6. **Write decision rules.** Each retained segment gets: the segment, the action, the observable threshold that triggers it, and what would change the decision.
7. **Name the validation step.** A holdout slice, targeted interviews, or one missing field, with an owner and a threshold.
8. **Refuse sizing.** Do not compute market size, TAM, or demand forecasts from segment shares. State what measurement would be needed instead.

## Failure Modes and Anti-Patterns

- **Base-of-one growth.** A rate computed from one or two accounts is an anecdote. Report counts, not percentages.
- **Denominator drift.** The base changes between the table and the narrative. Pin one base and reuse it.
- **Prevalence overreach.** Sample shares read as market shares. Say "of these N accounts", never "of the market".
- **Confounder laundering.** Two attributes move together and the joint effect is presented as one driver. Name the confounder and the cross-tab required.
- **Basis shopping.** Choosing whichever column is easiest to split rather than the one the decision needs.
- **Provisional promoted silently.** A small cell is quietly treated as validated because the story is attractive.
- **Decimal theater.** Precision is asserted beyond what the cell size supports; keep it at the count level.
- **Orphan validation.** A holdout is recommended with no owner, threshold, or data request.
- **Forced three-segment story.** Dominant-group data is split arbitrarily to look analytical.

Use `references/segmentation-evidence-rubric.md` for severity grading: it marks which violations are BLOCKER, WARN, or INFO, and carries the full quality checklist and edge cases.

## Worked Example

Input: 500 self-serve accounts. 320 use one template with fewer than 2 projects; 140 use 3+ templates with 3-10 projects; 40 create 20+ projects on the free plan and file 70% of support tickets. Decision: who gets a new automation feature first.

Output:

| Segment | Count | Share of 500 | Evidence | Limit |
| :--- | :--- | :--- | :--- | :--- |
| Low-usage single-template | 320 | 64% | strong | behavior only, no need stated |
| Active multi-template | 140 | 28% | strong | none material |
| High-volume free users | 40 | 8% | provisional | 40 cells; too small for prevalence |

Decision rule: pilot automation with the 140 active multi-template accounts first, because their behavior already spans multiple templates; escalate to all accounts only if pilot adoption exceeds the pre-agreed threshold. Treat the 40 high-volume free users as a support-burden signal, not an opportunity size, and interview 8-10 of them before any upgrade offer. No willingness to pay is inferred from usage. Validation: a holdout of the 140 before rollout, owned by the product lead.

## Output Contract

Deliver all of the following:

1. **Base statement** — population or convenience sample, row count, and every exclusion applied.
2. **Segment table** — segment name, count, percentage of the stated base, basis, and overlap rule where definitions overlap.
3. **Evidence grading** — strong, provisional, or unsupported, with the reason for each grade.
4. **Limits and confounders** — cell-size limits, unresolved confounders, and missing fields.
5. **Decision rules** — segment, action, observable trigger, and what would change the decision.
6. **Validation step** — the holdout or data request, with owner and threshold.
7. **Explicit refusals** — anything not claimed, such as market size, forecast, or causal effect.

## Verification Before Finishing

Check the deliverable against `references/segmentation-evidence-rubric.md` and confirm:

- Every percentage carries its base and base count; counts appear beside percentages.
- Cells under the action threshold are labeled provisional and still reported.
- No growth rate, churn rate, or ranking rests on fewer than 5 accounts in either period.
- Basis is tied to the decision, with no inferred willingness to pay or psychographics.
- Confounders are named and unresolved ones are marked unresolved.
- Every retained segment carries a decision rule with an observable trigger.
- No market size, TAM, or forecast was produced from segment shares.
- The validation step has an owner, a threshold, and a concrete data request.

If any line fails, state which check failed and downgrade the affected claim to provisional rather than shipping it.

## STOP and Escalation

- **Stop and escalate** when no data is supplied: deliver a measurement plan and the exact data request instead of inventing segments.
- **Stop and escalate** when only percentages are supplied with no total count or base definition: request the count before ranking anything.
- **Stop and escalate** when the requested output requires significance testing, clustering, or forecasting: state that it is out of scope for this protocol and hand it to a statistical owner.
- **Stop and escalate** when segment definitions changed between periods, making trend claims untraceable.
- Otherwise finish only when the segment table carries counts, shares, limits, and a decision rule for each retained segment.

## Degraded-Mode Fallback

- Without data, emit a segmentation plan: required fields, base definition, action threshold, and decision owners.
- With partial summary data, produce provisional segments and list every unverified assumption beside the segment it affects.
- If a computation, holdout, or interview could not be performed, record it as pending; never claim a measured result.
- After lost context, re-read the supplied artifacts and current decision before continuing; do not reconstruct counts from memory.
- Always state the honest tier: `LAYER1_ONLY` playbook depth, empirical effectiveness unmeasured.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
