---
name: metric-brief-translator
description: "Translates a supplied statistical readout into a five-bullet executive decision brief that keeps sample sizes, uncertainty intervals, and segment-level reversals intact. Use when you already have an experiment readout, cohort table, or model metric comparison and a non-technical leader must decide from it. Do not use for auditing assignment, sample-ratio validity, or peeking (route to data/experiment-analysis-auditor), computing p-values or intervals from raw data, or choosing business strategy on the owner's behalf."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "executive-brief,metric-translation,statistical-literacy,uncertainty-preservation,simpson-paradox"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Metric Brief Translator

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. This package is a judgment playbook graded against `references/metric-brief-rubric.md`. No empirical lift is measured for this revision and no deterministic verifier is bundled: correctness is enforced by the rubric checklist, the input-traced numbers, and the status tags, not by a script.

Translation between statistics and executives loses exactly the qualifiers that matter. Keep effect size separate from uncertainty, give p-values their plain probability meaning, and never let a subgroup reversal hide behind an aggregate average.

## Use when / Do not use for

**Use when** a supplied readout already exists and a leader must act on it: experiment results, cohort or funnel tables, guardrail metrics, model precision/recall comparisons, pricing or churn analyses. The statistics are given; the job is honest compression.

**Do not use for** auditing assignment health, sample-ratio mismatch, or peeking (route to `data/experiment-analysis-auditor`); computing p-values or intervals that were not supplied; writing the analysis plan or designing the test; choosing business strategy or the launch decision itself; general prose editing.

## Inputs

- Supplied readout tables: metric values, sample sizes `n`, effect estimates, confidence intervals, p-values if already computed.
- Metric definitions supplied by the analyst: denominator, unit of analysis, attribution window.
- Segment breakdown with per-segment `n`; predeclared guardrail metrics and their harm thresholds.
- Decision context: the choice the executive faces and the minimum practically important difference (MPID). If the MPID is not supplied, say so; never invent it.

## Capability contract

- `read_target` — inspect the supplied readout, brief, or evidence inside the stated scope.
- `list_workspace` — enumerate supplied tables, ledgers, and prior deliverables.
- `propose_diff` — rewrite overconfident summary sentences into calibrated ones.
- `verify_state` — confirm every number, tag, and claim traces to a supplied artifact locator.
- `emit_report` — deliver the structured output below.

## Protocol

1. **Anchor the headline.** Extract the primary metric comparison with exact denominators, unit, and window (for example conversion 12.4% vs 11.8% on `n=8,200` per arm over 14 days). Every later sentence must reuse these exact figures.
2. **Separate effect from uncertainty.** State the point estimate and both interval bounds in the metric's own units. Never round a bound across zero or across the MPID.
3. **Compare against the MPID twice.** Point estimate against threshold, then interval against threshold. Interval excluding zero but lying entirely below the MPID is `BELOW_PRACTICAL_THRESHOLD`. Interval straddling the MPID is `PRACTICAL_THRESHOLD_UNCERTAIN`.
4. **Translate the p-value correctly.** If a p-value was supplied, describe it as "results at least this extreme are unlikely if there were no effect, at the stated threshold", or simply lean on the interval. Never call it the probability the treatment is better, and never invert it into a success probability.
5. **Hunt for reversals.** Scan the segment table for a qualitative flip: the aggregate wins while a material segment loses. Report it as `SEGMENT_REVERSAL` in the lead bullet with the segment's own numbers and `n`, especially where the arm mixes differ.
6. **Check multiplicity.** Ten or more slices, post-hoc slicing, or a lone significant slice beside non-significant primary results earns `UNADJUSTED_SUBGROUP_HYPOTHESIS` and the word "exploratory". Show the expected false-positive count rather than implying discovery.
7. **Clear the guardrails first.** Any predeclared harm metric outside its threshold is `GUARDRAIL_BREACH`; it outranks a winning primary metric and belongs in bullet 1.
8. **Draft, then trace back.** Write the five bullets, then walk every number back to its readout cell with `verify_state`. Grade the draft against `references/metric-brief-rubric.md` and fix every BLOCKER before emitting.

## Failure Modes / Anti-Patterns

| Anti-pattern | What it looks like | Correct move |
| :--- | :--- | :--- |
| Uncertainty dropped | "Lift of +3.0 pp" with no interval | Quote both bounds in the metric's units |
| p-value as posterior | "p=0.04 means a 96% chance we are right" | Evidence against a null, at the stated threshold |
| Reversal buried | Aggregate win headlined, segment loss in a footnote | `SEGMENT_REVERSAL` in the lead bullet |
| Significance as verdict | "Significant, so launch" | Compare the interval against the MPID |
| Guardrail footnote | Primary win reported, harm metric unmentioned | `GUARDRAIL_BREACH` leads bullet 1 |
| Fishing promoted | "Breakout segment, +18%" from one of 24 slices | `UNADJUSTED_SUBGROUP_HYPOTHESIS`, exploratory only |
| Reassurance rounding | "Risk is basically zero" over a negative bound | State the worst plausible bound |
| Invented threshold | Silently assuming a 1% MPID | `MPID NOT SUPPLIED` and hand the choice back |

## Worked Example

Supplied: signup conversion, 14 days, Control 17.1% (`2,052/12,000`), Treatment 18.0% (`2,160/12,000`), lift +0.9 pp, 95% interval `[+0.1, +1.7]` pp, p = 0.03. MPID supplied by the growth lead: +1.0 pp. Segments: desktop +2.1 pp, mobile -0.4 pp.

1. **Bottom line.** Signup conversion moved from 17.1% (2,052/12,000) to 18.0% (2,160/12,000), +0.9 pp overall, but the gain is not uniform: mobile, the larger surface, moved the other way (`SEGMENT_REVERSAL`).
2. **Effect & uncertainty.** The plausible true lift runs from +0.1 to +1.7 pp, so the readout is consistent with near-nothing and with clearing the bar.
3. **Practical significance.** The +0.9 pp point estimate sits just under the +1.0 pp MPID and the interval straddles it: `PRACTICAL_THRESHOLD_UNCERTAIN`.
4. **Segments.** Desktop +2.1 pp, mobile -0.4 pp; per-segment `n` supplied for both, so the reversal is not a small-slice artefact, though a stratified re-check is still warranted.
5. **Evidence limits & next step.** Do not scale mobile. Ask the experiment analyst for a mix-adjusted aggregate and a mobile-specific interval before any ship decision.

## Output Contract

1. **Five-bullet brief**, always this order: (1) Decision & Bottom Line, (2) Effect & Uncertainty, (3) Practical Significance vs MPID, (4) Segments & Reversals, (5) Evidence Limits & Next Verification Step. Every bullet carries its numbers and `n`.
2. **Uncertainty translation table**: supplied estimate, interval, plain-language range, MPID comparison tag.
3. **Flag block**: every `SEGMENT_REVERSAL`, `UNADJUSTED_SUBGROUP_HYPOTHESIS`, `GUARDRAIL_BREACH`, `BELOW_PRACTICAL_THRESHOLD`, `PRACTICAL_THRESHOLD_UNCERTAIN`, `MPID NOT SUPPLIED` with the exact segment numbers behind it.
4. **Glossary**: one line each for p-value and interval, in the sense actually used in the brief.
5. **Status tags** on every material claim, plus `[UNRESOLVED]` wherever evidence is missing.

## Verification Before Finishing

- Trace every number, bound, and `n` to a supplied readout cell; delete anything untraceable.
- Grade the draft line by line against `references/metric-brief-rubric.md`; zero BLOCKER rows are required for delivery, WARN rows fixed or tagged.
- Confirm the reversed or breached segment is visible in bullet 1, not only later.
- Confirm no sentence states or implies the decision owner's choice for them.
- Confirm the evidence-limits bullet names a concrete next step and its owner.

## STOP / Escalate

- **STOP** when the interval overlaps a materially harmful loss and the stakes are high. Do not write "safe to launch"; put the worst-case bound in front of the decision owner.
- **STOP** when no MPID is supplied and the practical verdict is what the brief turns on. Report the interval, tag `MPID NOT SUPPLIED`, escalate.
- Never recompute p-values or intervals from summary percentages. Recomputing from supplied raw counts is allowed only when labelled as computed.
- Never move `SEGMENT_REVERSAL` into an appendix while the headline cites the aggregate win.
- **ESCALATE** to `data/experiment-analysis-auditor` when the readout contradicts itself (interval excluding its own point estimate, negative or mismatched sample sizes, unequal arm mixes under a randomized claim).
- On an unresolved blocker, emit exactly: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-Mode Fallback and Re-Anchoring

- **No MPID supplied:** report the interval in native units and mark practical significance `MPID NOT SUPPLIED — owner threshold needed`. Never substitute a default.
- **Segment `n` missing:** show the segment percentages with `n not supplied` and tag that segment's strength `[UNRESOLVED]`.
- **Readout already flagged invalid** (peeking, sample-ratio mismatch): stamp the brief header `READOUT VALIDITY FLAGGED` before translating any number.
- **Small context window or terse output budget:** emit the five bullets as plain labelled lines and the flags as `TAG: <flag> | EVIDENCE: <locator>`. Drop the tables, keep the tags.
- **After session compaction or resume:** re-anchor with `read_target` on the supplied readout and the in-progress brief, then run `verify_state` over every figure before changing or re-emitting any finding.
- **No readout at all:** emit nothing. Request the supplied tables; do not reconstruct them from memory or from the executive's description of them.
