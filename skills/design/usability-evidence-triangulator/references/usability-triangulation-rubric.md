# Usability Evidence Triangulation Rubric

## Table of Contents

- [1. Normalization Rules](#1-normalization-rules)
- [2. Contradiction Matrix and Divergence Classification](#2-contradiction-matrix-and-divergence-classification)
- [3. Hypothesis Ranking and Falsifiers](#3-hypothesis-ranking-and-falsifiers)
- [4. Severity Classes](#4-severity-classes)
- [5. Edge Cases and Anti-Patterns](#5-edge-cases-and-anti-patterns)

## 1. Normalization Rules

- Per evidence stream, record population sampled (target customers vs recruited panel vs all visitors), device/channel split, product version live during the window, task realism, window dates, and sample size `n`, each with an artifact locator (`E1`, `E2`, ...).
- Never compare streams until population, device, version, and window are aligned; a desktop panel test of a new prototype cannot disprove a mobile funnel drop on the old production version.
- Normalize support signals by denominator when traffic is available: tickets per 1,000 relevant step starts, per device where possible. A raw complaint count with no denominator is `VOLUME_BIAS`.
- Missing denominators, participant profiles, event definitions, or version dates are marked `[UNRESOLVED]`; never fabricate rates, counts, or representativeness.
- Concrete failure mode: projecting an 8-person desktop task success rate onto 200,000 mostly mobile production starts.

## 2. Contradiction Matrix and Divergence Classification

- Pair claims about the SAME user step from different streams, with both values and locators, one matrix row per claim pair, plus a resolution status.
- Classify every divergence with an explicit tag: `POPULATION_MISMATCH` (panel vs real traffic), `ENVIRONMENT_ARTIFACT` (lab desktop/prototype vs live mobile web), `DEFINITION_MISMATCH` (funnel completion excludes help-chat/back-button/next-day completers), `TIME_PERIOD_MISMATCH` (streams measured different versions or windows), `SIGNAL_NOISE` (no denominator behind a volume trend), `VOLUME_BIAS` (raw ticket counts presented without a rate), or `TELEMETRY_INTEGRITY_FAILURE` (impossible funnel ratios, double-fired events).
- A claim pair with no classification tag is unresolved, not reconciled.
- Concrete failure mode: treating a support spike during a traffic surge as a UX regression without dividing by step starts.

## 3. Hypothesis Ranking and Falsifiers

- For each gap that classification does not explain, state competing mechanism hypotheses: mechanism, evidence FOR, evidence AGAINST, and the observation that would FALSIFY it.
- Rank by evidence convergence (independent aligned streams supporting the mechanism) multiplied by potential impact (share of affected step traffic); never rank purely by the loudest stakeholder.
- Every top hypothesis carries a minimal next diagnostic action with an exact split, replay filter, or task script sized to falsify it (for example five mobile participants on the exact failing workflow).
- Concrete failure mode: a hypothesis with no falsifier, so no possible observation could demote it.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing scope normalization, contradiction matrix, divergence classification, ranked hypothesis ledger, falsifier, next diagnostic actions, `[UNRESOLVED]` markers, or evidence locators; telemetry failure interpreted as a UX result; redesign proposed from one anecdote or raw ticket count | Block the redesign decision until the ledger is complete |
| WARN | Normalization present but one stream lacks a device, version, or denominator split; ranking rests on a single stream; open questions lack owners | Close before any irreversible redesign |
| INFO | Additional streams, caveats, or diagnostics recorded beyond the minimum ledger | Record and track; does not block |

## 5. Edge Cases and Anti-Patterns

- Broken or double-firing instrumentation (downstream step count exceeds upstream, 240% funnel ratio) -> STOP UX interpretation, classify `TELEMETRY_INTEGRITY_FAILURE`, escalate to the analytics owner, mark true conversion `[UNRESOLVED]`.
- Survey conditioned on success (pop-up shown only after a result was clicked, so zero-result users can never respond) -> selection bias; the survey cannot falsify the zero-result rate.
- Clustered complaints (90 emails traced to 3 enterprise accounts) -> count independent accounts and sessions, not messages; do not convert to a population percentage.
- Pricing, outage, acquisition-mix, or release changes inside the measurement window -> confound; escalate to the product owner instead of attributing the move to UX.
- Dashboard screenshots without raw exports -> transcribe visible values as approximate and flag the export request; undocumented event definitions stay `[UNVERIFIED]` until the analytics owner confirms.
- `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` anywhere in the ledger -> the gate fails.
- Lost session context -> re-read the supplied artifacts and current ledger before changing any finding.