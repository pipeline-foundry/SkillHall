# Breach Notice Fact Rubric

## Table of Contents

- [1._baseline and Timeline Rules](#1-baseline-and-timeline-rules)
- [2. Scope and Count Rules](#2-scope-and-count-rules)
- [3. Containment and Negative-Claim Rules](#3-containment-and-negative-claim-rules)
- [4. Attribution and Root-Cause Rules](#4-attribution-and-root-cause-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Baseline and Timeline Rules

- Anchor every check to a fact baseline: `Facts as of YYYY-MM-DD HH:MM UTC` from the latest responder fact sheet, never an unbounded `today`.
- The draft must carry an incident timeline distinguishing incident start, discovery, containment steps, and notification drafting. Undated urgency is a blocker.
- Each factual claim maps to a fact-sheet locator classified CONFIRMED, PARTIALLY_VERIFIED, HYPOTHESIS_UNCONFIRMED, CONTRADICTED_BY_FACTS, or NOT_IN_FACT_SHEET.
- Failure mode: a notice written against Tuesday's facts is sent against Thursday's investigation.

## 2. Scope and Count Rules

- Affected-record counts keep the fact sheet's qualifier: an estimated range stays a range; a point count requires confirmed enumeration.
- Separate potentially affected from confirmed affected, and access from exfiltration, in both wording and counts.
- Personal data of affected individuals never appears in the draft itself: no real email addresses, no government identifiers, no sample records.
- Failure mode: `1,000–5,000 estimated` is published as an exact figure and quoted back as fact.

## 3. Containment and Negative-Claim Rules

- Containment claims carry an as-of qualifier and a partial/complete status tied to evidence. Present-perfect `contained` without that qualifier is a blocker.
- Negative universals (`no data was exfiltrated`) require stated log coverage. Partial telemetry means a scoped negative, not an absolute one.
- Confirmed harm is never softened into vague phrasing either; accuracy cuts both ways.
- Failure mode: incomplete egress logs are silently upgraded into proof nothing left.

## 4. Attribution and Root-Cause Rules

- Root cause and attacker attribution stay hypotheses until responders confirm them; speculative attribution stated as fact is a blocker.
- Unknowns are written calmly and explicitly: what is confirmed, what is not yet determined, what happens next.
- Legal deadlines, regulator thresholds, and liability conclusions are never asserted by the checker; they are routed to counsel and marked for legal verification.
- Failure mode: a guessed actor or cause becomes the public record and constrains the investigation.

## 5. Severity Classes

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing facts-as-of baseline or timeline; unqualified exact affected count; unqualified containment; absolute no-exfiltration claim; speculative root cause stated as fact; leaked personal data in draft; missing pre-send legal/comms gate | Fail closed; do not send; escalate contradicted facts |
| WARN | Coverage limits unstated; partially verified claims without sample bounds; stale fact-sheet timestamp | Narrow wording before release |
| INFO | Claim matrix complete with locators, qualifiers, and counsel sign-off recorded | Note as evidence for the send decision |

## 6. Edge Cases

- Fact sheet without timestamps: mark verification time-unanchored and require a timestamped export before release.
- Partial log retention (for example 72 hours): state the coverage limit in the notice wording itself.
- Range-based counts: quote the range verbatim and explain its basis only as supplied.
- Understated confirmed harm is flagged symmetrically with overstatement.
- Lost session context: re-read the draft and current fact sheet before continuing.
