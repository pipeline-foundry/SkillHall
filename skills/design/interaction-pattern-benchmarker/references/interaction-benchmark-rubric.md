# Interaction Benchmark Rubric

## Table of Contents

- [1. Canonical Task Script](#1-canonical-task-script)
- [2. Evidence Coverage Discipline](#2-evidence-coverage-discipline)
- [3. Comparison Matrix Dimensions](#3-comparison-matrix-dimensions)
- [4. Archetypes and Tradeoffs](#4-archetypes-and-tradeoffs)
- [5. Recommendation Rules](#5-recommendation-rules)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. Canonical Task Script

- The report names one canonical micro-task every product is measured against, phrased as user actions (for example "apply two filters, remove one, then clear all"), never as a vague theme such as "filtering UX".
- Step counting rules are stated once and applied uniformly: what counts as a click, a keystroke, a typed field, and a hover.
- Each product entry carries a version or evidence label so a later reader can re-check the same capture.
- Failure mode: products measured against different goals, so step counts are not comparable.

## 2. Evidence Coverage Discipline

- Every product receives exactly one coverage label: `EVIDENCE_COMPLETE` (target steps plus edge states captured), `EVIDENCE_PARTIAL` (happy path only), or `EVIDENCE_MISSING` (listed without a usable flow).
- Unobserved states are tagged `[UNVERIFIED]`; behaviours that a capture cannot show (screen-reader output, arrow-key handling, timing) are tagged `NOT_OBSERVED`.
- Absence of a visual cue in a mouse-driven capture is not evidence of absence in the product; a missing focus ring never proves keyboard navigation is unsupported.
- Failure mode: happy-path screenshots silently promoted to full coverage, or missing states written up as absent behaviours.

## 3. Comparison Matrix Dimensions

- The matrix covers, per product: step count for the canonical task, active-state feedback, error-prevention mechanism, recovery or undo path with duration when shown, progressive-disclosure choice, and observed keyboard cues.
- Undo or toast durations are quoted only when a timestamp or copy proves them; otherwise `NOT_OBSERVED`.
- Confirmation friction is classified (type-to-confirm, generic confirm, inline validation, disabled-invalid options, post-action undo, none) rather than described as "a modal".
- Failure mode: a matrix of adjectives ("clean", "modern") with no measurable dimension.

## 4. Archetypes and Tradeoffs

- Products are grouped into mechanism archetypes (friction-before versus recovery-after, immediate apply versus staged apply), not into vendor-name lists.
- Each archetype states the cost it creates: accidental-action rate against expert speed, discoverability against screen clutter, forgiveness against irreversibility.
- Failure mode: descriptive inventory with no tradeoff sentence, so the reader cannot choose.

## 5. Recommendation Rules

- Options are tied to our stated constraints: risk severity, task frequency, device, keyboard reliance, accessibility target.
- Benchmark evidence supports an option; a majority count is never presented as a mandate. When our risk profile differs from the sample, the difference is named explicitly.
- Cross-domain transfers (expert trading terminal to annual consumer action) are marked invalid unless the compensating mechanisms transfer too.
- Every assumption is tagged `[ASSUMED]`; every open dependency is tagged `[UNRESOLVED]`; the report ends with one small validation step before build.
- Failure mode: "four of five products do X, so we must do X" applied to a high-stakes or differently-shaped task.

## 6. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing canonical task, missing coverage labels, fewer than three evidenced products without `LIMITED_SAMPLE_BENCHMARK`, missing tradeoff or recommendation, untagged unverified claims, majority-mandate reasoning, unsupported negative accessibility claim, unresolved placeholder | Report is unusable for a decision; fail closed |
| WARN | Undo duration asserted without a visible timestamp; assumption wording left untagged; matrix dimension described but not measured | Fix before circulation |
| INFO | Sample composition notes, suggested follow-up evidence, naming suggestions | Reader context only |

## 7. Edge Cases

- Two evidenced products out of six asked for: label `LIMITED_SAMPLE_BENCHMARK`, keep observed counts, mark the rest `[UNVERIFIED]`.
- Accessibility column empty across all products: emit `NOT_OBSERVED` and escalate to an accessibility specialist when the flow is high-risk.
- Desktop-only evidence against a mobile target: separate desktop tradeoffs from mobile implications and flag transferability.
- Lost session context: re-read the deliverable and evidence ledger before changing any count.
