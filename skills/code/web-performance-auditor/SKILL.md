---
name: web-performance-auditor
description: "Audit a measured web performance deliverable into an evidence-backed report: field and lab evidence, per-metric budgets for LCP, INP, and CLS, attributed bottlenecks, prioritised fixes, and a before/after verification plan. Use when a trace, RUM export, or clearly measured symptom exists. Do not use for speculative score chasing, backend query tuning alone, component API maintenance, or drafting marketing claims about speed."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "web-performance,lcp,cls,inp,field-data"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Web Performance Auditor

Audit a measured web performance deliverable into an evidence-backed report. Layer-1 static contract with verifier-backed depth: a deterministic report verifier (`scripts/audit_performance_report.py`), a domain rubric (`references/web-performance-audit-rubric.md`), and fixture oracle pairs. Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Use when / Do not use for

Use when:

- A field (RUM) export, lab trace, waterfall capture, or clearly measured symptom exists and needs attribution.
- A performance report or remediation plan must be accepted, rejected, or repaired before shipping.
- Field and lab disagree and a gated decision has to be made.

Do not use for:

- Speculative score chasing with no measurement, or picking a launch score target.
- Backend query tuning, cache policy design, or rendering-architecture selection as the primary task.
- Component API maintenance, visual design review, or marketing copy about speed.

## Inputs Expected

- Metric definition, percentile, population, cohort, and whether evidence is field (RUM) or lab.
- Trace or waterfall for the affected page and interaction, with artifact identifier and throttling profile.
- Metric budgets with numbers and units, or the authority that sets them.
- Resource, script, font, banner, consent, and third-party constraints.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_performance_report.py` against the draft report and record deterministic blockers.
- `verify_state` to preserve provenance and distinguish observed, inferred, and estimated statements.
- `emit_report` to deliver evidence, budgets, attributed findings, prioritised fixes, and the verification plan.

## Execution Protocol

1. Classify the evidence before proposing a cause: field (RUM) versus lab (trace), with percentile, cohort, and date range named.
2. Record a numeric budget for LCP, INP, and CLS, and for TTFB when the symptom is server-side; write the measured value beside each budget.
3. Identify the LCP element and separate TTFB, resource discovery and load, and render delay before naming a cause.
4. Walk the critical request chain and mark render-blocking styles, scripts, fonts, and late-discovered resources.
5. Attribute CLS to injected content without a reserved box versus font swap reflow, and INP to concrete handlers, hydration, or third-party work.
6. Rank fixes by measured contribution and mechanism; keep supplied numbers only and label derived numbers as estimates.
7. Specify before-and-after verification: which metric, which cohort, which window, and which guardrails protect consent, ads, analytics, and accessibility.
8. Run the verifier, resolve every blocker, and state missing evidence explicitly rather than inventing numbers.

## Failure Modes / Anti-Patterns

- No field or lab evidence statement: the report is unverifiable and must not be accepted.
- A metric named without a numeric budget, so no pass/fail decision is possible.
- No percentile or device segment, making the population behind the number unknown.
- Collapsing two CLS sources into one cause, or crediting fonts while an unreserved banner also shifts layout.
- Fixes ordered by preference instead of measured contribution.
- Guarantee language about a score or a savings percentage without re-measurement.
- Unresolved placeholders, or a verification plan deferred to a later revision.

## Worked Example

Input: field p75 mobile LCP is 3.9 s for a checkout landing page. The hero is a CSS background image in a render-blocking stylesheet that also carries footer rules, and a tag manager loads before the hero request. CLS is 0.19 after a banner injection, and INP is 420 ms on add-to-cart.

Report excerpt: evidence is field RUM (mobile p75, 30-day window) with a supporting lab trace. Budgets: LCP 2.5 s, INP 200 ms, CLS 0.10; measured 3.9 s, 420 ms, 0.19. Findings: hero is late because it is undiscovered until the stylesheet resolves; CLS has two independent sources, an unreserved injected banner and a font swap; INP is delayed by a hydrate-time long task plus analytics serialisation in the tap handler. Fixes in contribution order: discoverable hero image, critical CSS split, reserved banner box with fallback font metrics, deferred analytics. Verification: re-measure field p75 for the same cohort for 14 days with the desktop cohort as control.

Fixture check: given `fixtures/report-good.md` the verifier emits `RESULT: PASS`, exit code 0. Given `fixtures/report-bad.md` (no budgets, no percentile, no cohort, deferred numbers, guarantee claim) it emits `RESULT: FAIL` with `missing-field-evidence`, `missing-lab-evidence`, `missing-percentile`, `missing-device-segment`, `missing-metric-lcp`, `missing-metric-inp`, `missing-metric-cls`, `missing-prioritization`, `missing-verification-plan`, `placeholder`, and `unsupported-guarantee-claim` blockers, exit code 1.

## Output Contract

- Evidence statement naming source type (field or lab), percentile, cohort, window, and artifact identifier.
- Metric budget table with measured value, budget, and gap for LCP, INP, CLS, and TTFB when in scope.
- Attributed bottleneck list, each with mechanism, evidence reference, and confidence.
- Prioritised remediation with mechanism per fix, estimate labels where numbers are derived, and guardrails.
- Verification plan: what to re-measure, on which cohort, over which window, and which regression guardrails apply.
- Open items with owners, and an explicit statement of missing evidence.

## Verification Before Finishing

- Run `python scripts/audit_performance_report.py <report.md> --format text --dry-run` and confirm exit code 0: field and lab evidence present, percentile and device segment named, LCP/INP/CLS each carrying a numeric budget, prioritisation and verification plan present, no unresolved placeholders.
- Re-run with `--format json` for a machine-readable finding list.
- Smoke-test the oracle pair: `fixtures/report-good.md` must exit 0 and `fixtures/report-bad.md` must exit 1.
- Cross-check each finding against `references/web-performance-audit-rubric.md` before circulation.
- Confirm every path cited here exists on disk: `scripts/audit_performance_report.py`, `references/web-performance-audit-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/report-good.md`, `fixtures/report-bad.md`.

## Stop / Escalate / Degraded Mode

STOP and escalate when the symptom has no metric definition, percentile, cohort, or reproducible path: return a measurement plan instead of a causal claim.

STOP before recommending changes that alter consent, ads, analytics, or sign-in behaviour without product review, and refuse to assert a score or a savings percentage that has not been re-measured.

ESCALATE when field and lab populations cannot be related and a ranking decision depends on relating them.

**Degraded mode:** with no field data, issue a lab-only diagnosis labelled provisional and specify the lightweight RUM attribution to add. With only a score, provide a measurement checklist and no causal claim. When an artifact or measurement is unavailable, state that evidence is pending instead of estimating a value. After lost session context, re-read the supplied evidence and current decisions before continuing.

## Gotchas

- A lab improvement with unchanged field numbers is not a proven fix; keep the two evidence tracks separate in the report.
- A metric average hides the tail that users feel; always report the percentile, not the mean.