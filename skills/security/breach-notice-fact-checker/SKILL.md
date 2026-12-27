---
name: breach-notice-fact-checker
description: Audit draft customer, employee, or regulator incident notifications against supplied forensic facts to flag premature certainty, unsupported scope claims, and unverified containment statements. Use when you have a draft breach or security incident notice and an evidence fact sheet from incident responders and need claim-by-claim verification before legal and comms review. Do not use for drafting vulnerability advisories, writing post-incident retrospectives, or determining legal notification obligations.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Breach Notice Fact Checker

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/check_breach_notice.py` deterministic verifier, `references/breach-notice-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Early breach notices go wrong when hope is written as fact. Separate what responders proved from what they still suspect, and rewrite certainty claims to match evidence timestamps.

## Inputs Expected

- Draft notification text with locators (customer email, regulator form text, web banner, employee notice).
- Confirmed forensic fact sheet with UTC baseline timestamp, investigation lead, evidence references.
- Scope log: potentially affected versus confirmed-affected data types and estimated counts with ranges.
- Containment and remediation actions completed versus in progress, with verification proof.

## Abstract Capability Contract

- `read_target` to inspect the draft notice and fact sheet within scope.
- `run_verifier` to execute `scripts/check_breach_notice.py` and record deterministic findings or pending checks.
- `verify_state` to confirm every stated claim traces to a supplied artifact locator before reporting.
- `emit_report` to deliver the fact baseline, claim matrix, must-fix edits, and sign-off checklist.

## Execution Protocol

1. Record the fact baseline timestamp; anchor every check to it, never to an unbounded today.
2. Extract every factual claim (type, dates, systems, data categories, exfiltration, counts, attribution, containment) with a draft locator.
3. Classify each claim against the fact sheet: CONFIRMED, PARTIALLY_VERIFIED, HYPOTHESIS_UNCONFIRMED, CONTRADICTED_BY_FACTS, or NOT_IN_FACT_SHEET.
4. Flag overstatement patterns: absolute negatives on partial telemetry, exact counts where the fact sheet gives a range, premature containment, attribution guesses.
5. Draft narrowed rewrites preserving time qualifiers; soften nothing that is confirmed harmful, and add no speculation either.
6. Check mandatory content only against the supplied legal/comms checklist; mark legal-required fields for counsel instead of inventing deadlines.
7. Deliver severity-ranked findings and a clean recommended text; human legal/comms approval is required before sending.

## Failure Modes / Anti-Patterns

- Premature certainty: complete containment or no-exfiltration claims ahead of evidence.
- False precision: point counts published where responders supplied an estimated range.
- Speculative root cause or attacker attribution stated as fact.
- Leaked personal data (addresses, identifiers, sample records) inside the draft notice.
- Understating confirmed harm with vague phrasing; accuracy cuts both ways.
- Missing facts-as-of baseline, incident timeline, or pre-send legal/comms gate.

## Worked Example

Raw brief: "Fact-check this draft notice against the responder fact sheet before we send it: the draft says the incident is contained, no data was taken, and names an exact affected count."

Checked draft excerpt: Facts as of 2026-12-20 14:00 UTC. Timeline distinguishes access start, discovery, and ongoing investigation. Affected scope is stated as an estimated range under investigation. Exfiltration and root cause are recorded as not yet determined. Containment is partial as of the baseline. Pending legal and comms review before sending.

Fixture check: given `fixtures/breach-notice-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/breach-notice-bad.md` (unqualified containment, absolute negative, exact count, speculative attribution, leaked personal data) it emits `RESULT: FAIL` with `unqualified-containment`, `overstated-negative`, `unqualified-affected-count`, `speculative-root-cause`, and `leaked-pii-email` blockers, exit code 1.

## Output Contract

- Fact baseline header: `Facts as of <UTC timestamp>` and evidence-access count.
- Claim verification matrix: claim ID, draft locator and text, fact-sheet locator, verdict tag, severity, narrowed replacement.
- Must-fix versus advisory edit split, with contradicted claims first.
- Counsel and incident-commander sign-off checklist before any send.

## Verification Before Finishing

- Run `python scripts/check_breach_notice.py <draft-notice.md> --format text --dry-run` on the draft and confirm exit code 0 (facts-as-of baseline and timeline present, evidence basis stated, affected scope qualified, no unqualified containment/negative/root-cause claims, no leaked personal data, legal review gate recorded, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/check_breach_notice.py`, `references/breach-notice-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before sending, publishing, or submitting any notification externally; deliver audit and edits only. Never state legal deadlines or liability conclusions as fact. ESCALATE to the incident commander, general counsel, and communications lead when the draft contradicts confirmed exfiltration or ongoing compromise, emitting `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

**Degraded mode:** if the fact sheet lacks timestamps, mark verification time-unanchored and require a timestamped export; quote ranges verbatim; state partial log-coverage limits explicitly in both notice wording and editor notes. After lost session context, re-read the draft and current fact sheet before continuing.

## Gotchas

- Hope is not evidence: the most reassuring sentence in the draft needs the strongest locator.
- A range is not indecision; inventing a point count from it is fabrication.
