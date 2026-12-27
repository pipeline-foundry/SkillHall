# Detection Rule Audit Rubric

## Table of Contents

- [1. MITRE ATT&CK Mapping](#1-mitre-attack-mapping)
- [2. Logic and Indicator Quality](#2-logic-and-indicator-quality)
- [3. Log Source and Coverage](#3-log-source-and-coverage)
- [4. False Positives and Tuning](#4-false-positives-and-tuning)
- [5. Validation and Rollout](#5-validation-and-rollout)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. MITRE ATT&CK Mapping

- Every rule must map to at least one MITRE ATT&CK tactic and technique (for example `attack.T1110` for brute force).
- Unmapped rules cannot be measured for coverage and count as a coverage blind spot by default.

## 2. Logic and Indicator Quality

- Bare wildcards (`*`, `.*`) and single-value exact matches are brittle indicators: they break on routine change and evade trivially.
- Prefer behavioral conditions: counts over time windows, distinct values, anomalies from baselines.
- Never include defensive-evasion guidance, exploit payloads, or attacker tradecraft in rule commentary.

## 3. Log Source and Coverage

- Sigma rules require a `logsource` block; every field the rule references must exist in the named source.
- Record blind spots as "no log" (no telemetry exists) or "log present, no rule" (telemetry exists, no detection).
- Missing or renamed fields are blocking defects, not tuning notes.

## 4. False Positives and Tuning

- Every rule requires documented false-positive notes with known benign triggers.
- Tuning (exceptions, aggregation, severity changes) must tie to observed triage data, not guesses.
- Exception lists need owners and expiry dates.

## 5. Validation and Rollout

- Every rule needs positive cases (should fire), negative cases (should not fire), and edge cases such as missing fields or delayed ingestion.
- Untested rules are not effective rules; mark them untested.
- Draft, disabled, or deprecated rules must not sit in a production rollout path.
- Rollout decision: ready, ready with tracked gaps, or not ready, with residual risks and re-review triggers.

## 6. Severity Classes

| Class | Meaning |
| :--- | :--- |
| Blocker | Missing logsource, missing MITRE mapping, no validation cases, or draft/disabled status in rollout path |
| High | Broad wildcard indicators or missing false-positive notes |
| Medium | Brittle exact-value indicators without a behavioral fallback |
| Low | Minor documentation or metadata gaps |

## 7. Edge Cases

- Field renamed after deployment → report the rule as broken, not firing; never assume coverage.
- High alert volume on approved scripts → false-positive volume is the defect; keep the hypothesis and fix tuning.
- Rule cannot be parsed or fields cannot be verified → report as unauditable, do not assume it works.
- Severity drift: Critical rule disabled or Informational rule paging → escalate to the detection owner.
