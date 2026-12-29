---
name: usability-evidence-triangulator
description: "Reconcile conflicting usability evidence from moderated tests, funnel analytics, session replays, and support tickets into a ranked hypothesis ledger before any UX redesign. Use when qualitative feedback and behavioral data disagree about the same user step and the discrepancy must be explained first. Do not use for planning a new moderated usability study from scratch, checking WCAG contrast criteria, or critiquing static visual aesthetics."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Usability Evidence Triangulator

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_usability_triangulation.py` deterministic verifier, `references/usability-triangulation-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

When test participants succeed but real funnel conversion drops, both signals can be true under different conditions. Reconcile sample, context, and task differences before redesigning a single screen.

## Inputs Expected

- Moderated or unmoderated usability test reports: task success rates, participant profiles, task scripts, and timestamps.
- Funnel/step analytics exports with event definitions, filters, and time windows.
- Support tickets, chat logs, or survey verbatims with topic counts and tags.
- Product release/version context and traffic acquisition changes during the measurement windows.

## Abstract Capability Contract

- `read_target` to inspect the supplied source artifacts, briefs, or evidence within scope.
- `run_verifier` to execute `scripts/audit_usability_triangulation.py` and record deterministic findings or pending checks.
- `verify_state` to confirm every stated claim, tag, and numeric value traces to a supplied artifact locator before reporting.
- `emit_report` to deliver the structured ledger matching the Output Contract below.

## Execution Protocol

1. Normalize each evidence stream into comparable scope facts: population sampled (target customers vs recruited panel vs all visitors), device/channel split, product version live during the window, task scenario realism, window dates, and sample size `n`, each with an artifact locator (`E1`, `E2`, ...).
2. Extract overlapping claims about the SAME user step (for example "users cannot find the filter button" vs "only 4% fail the filter task in test") and pair them in a Contradiction Matrix with both values and locators.
3. Classify each divergence using explicit causes: `POPULATION_MISMATCH` (tech-savvy panel participants vs 70% first-time mobile shoppers in the funnel), `ENVIRONMENT_ARTIFACT` (lab desktop prototype vs mobile web modal bug), `DEFINITION_MISMATCH` (funnel drop includes users who finish via help chat, back-button return, or next-day purchase vs strict single-session completion), `TIME_PERIOD_MISMATCH` (funnel covers the pre-release version while the test ran on a new prototype), or `SIGNAL_NOISE` (support volume with no tickets-per-1,000-sessions denominator).
4. Normalize support signals by denominator when traffic or order volume is available: convert raw complaint counts to a rate per 1,000 relevant step starts and flag non-normalized volume trends as `VOLUME_BIAS`.
5. Build competing mechanism hypotheses for remaining unexplained gaps; each hypothesis states its mechanism, evidence FOR, evidence AGAINST, and the observation that would FALSIFY it.
6. Rank hypotheses by Evidence Convergence (independent streams supporting the mechanism after population/window alignment) multiplied by Potential Impact (affected step traffic share); never rank purely by the loudest stakeholder.
7. Recommend a minimal next diagnostic or falsification action per top hypothesis (an exact funnel split by device, a replay sample filter, or a targeted five-person mobile task script) and label unresolved questions `[UNRESOLVED]`.

## Failure Modes / Anti-Patterns

- Redesigning screens from one unverified anecdote or an unnormalized support ticket count alone, with no denominator behind the volume.
- Comparing streams measured on different populations, devices, versions, or windows as if they contradicted each other directly.
- Leaving a claim pair with no divergence classification tag, so the contradiction is asserted but never explained.
- Ranking hypotheses by stakeholder volume (for example 90 forwarded emails from 3 enterprise accounts read as 90% of users) instead of independent accounts, sessions, and aligned streams.
- A hypothesis ledger with no falsifier per hypothesis, so no observation could demote the preferred explanation.
- Interpreting a funnel whose downstream step exceeds its upstream step (double-fired events) as a UX improvement instead of a telemetry failure.
- Leaving `TBD`/`TODO` placeholders or missing denominators implicit in a ledger presented as ready for a redesign decision.

## Worked Example

Raw evidence: "(E1) Moderated test, 2026-09-01 to 09-05: 8 desktop panel participants, 8/8 completed address entry on NEW checkout prototype v2. (E2) August production funnel on OLD checkout v1: address-step completion 41% mobile (130,000 of 200,000 starts) vs 88% desktop. (E3) 640 August support tickets tagged 'checkout address problem', no device split."

Ledger excerpt: Scope & Context Normalization records population, device, version, window, and `n` per stream with locators E1-E3. Contradiction Matrix row 1 classifies E1 vs E2 as `TIME_PERIOD_MISMATCH` plus `POPULATION_MISMATCH` and `ENVIRONMENT_ARTIFACT`: the prototype tested in September is not the version measured in August production, so E1 does not disprove the mobile drop. Row 2 classifies E3 as `VOLUME_BIAS`: 640 / 200,000 = 3.2 tickets per 1,000 checkout starts, with the per-device split `[UNRESOLVED]`. Ranked Hypothesis Ledger H1 (mobile-specific friction on v1) ranks above H2 (`DEFINITION_MISMATCH` from mobile autofill logging), each with FOR, AGAINST, and a falsifier; Next Diagnostic Actions pull the device-split funnel and 30 mobile replays of v1 address exits.

Fixture check: given `fixtures/triangulation-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/triangulation-bad.md` (redesign demanded from conflicting impressions and a deferred reconciliation) it emits `RESULT: FAIL` with `placeholder`, `missing-scope-normalization`, `missing-contradiction-matrix`, `missing-divergence-classification`, `missing-ranked-hypothesis-ledger`, `missing-falsifier`, `missing-next-diagnostic-actions`, `missing-unresolved-marker`, and `missing-evidence-locators` blockers, exit code 1.

## Output Contract

- Scope & Context Normalization table per evidence stream (population, device, version, window, `n`), with an evidence locator per stream.
- Contradiction Matrix: claim pair, values with locators, divergence classification tag, and resolution status.
- Ranked Hypothesis Ledger (H1, H2, ...): mechanism, supporting evidence, counter-evidence, falsifier, and priority rank by convergence multiplied by impact.
- Next Diagnostic Actions with exact splits or scripts, plus `[UNRESOLVED]` open questions with owners where a decision needs them.
- Explicit status tags on every material claim, using the classification tags defined in the Execution Protocol and `[UNRESOLVED]` where evidence is missing.

## Verification Before Finishing

- Run `python scripts/audit_usability_triangulation.py <ledger.md> --format text --dry-run` on the draft ledger and confirm exit code 0 (scope normalization present, contradiction matrix classified, ranked hypotheses carry falsifiers, next diagnostic actions named, `[UNRESOLVED]` markers and evidence locators present, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_usability_triangulation.py`, `references/usability-triangulation-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before redesigning UI based on one unverified anecdote or one unnormalized support ticket count alone. Never fabricate conversion rates, ticket rates, or participant counts; mark missing denominators `[UNRESOLVED]`.

STOP if funnel event tracking is broken or double-firing (a downstream step exceeding its upstream step), flag an instrumentation failure, and route to the analytics instrumentation owner before interpreting any drop-off. ESCALATE to the product manager when a funnel drop-off coincides with pricing, payment, outage, or traffic-mix changes that confound the UX interpretation.

When halting on an unresolved blocker, emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <decision owner and choice>`.

**Degraded mode:** if funnel event definitions are undocumented, inspect the query/filter strings and mark event semantics `[UNVERIFIED]` until the analytics owner confirms; if only dashboard screenshots exist, transcribe visible values as approximate and flag the export request; if participant profiles are unreported, treat representativeness as unknown and do not project task success to general traffic. After lost session context, re-read the active inputs and saved ledger via `read_target`, then confirm state with `verify_state` before changing findings.

## Gotchas

- A loud complaint count is not a rate and not a population share: count independent accounts and affected sessions, and divide by the relevant step starts.
- A survey that can only be triggered by successful users cannot detect the failures it excludes; check the trigger condition before treating survey and funnel as contradictory.