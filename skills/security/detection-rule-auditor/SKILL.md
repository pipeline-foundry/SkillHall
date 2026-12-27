---
name: detection-rule-auditor
description: Audit SIEM and EDR detection rules (Sigma, YARA, KQL, and JSON rule packs) and log-source coverage against threat hypotheses for telemetry blind spots, brittle static indicators, false-positive alert fatigue, missing required log fields, and untested validation cases. Use when reviewing detection rules before production rollout, tuning noisy SOC alerts, or mapping log coverage gaps. Do not use for auditing PII redaction in application logs, general service observability SLOs, or crafting defensive-evasion malware.
license: MIT
metadata:
  version: "1.0.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Detection Rule Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/` deterministic verifier, `references/` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Audit defensive detection rules and their log-source coverage against explicit threat hypotheses, so blind spots, brittle logic, and untested alert paths are surfaced before production rollout.

## Inputs Expected

- Detection rules under review in native form (Sigma, YARA, KQL, or JSON rule packs) plus rule names, severities, and owners.
- Threat hypotheses each rule claims to cover, with MITRE ATT&CK tactic and technique mapping where available.
- Log-source inventory: sources feeding the SIEM or EDR, fields present per source, ingestion latency, and known gaps.
- Tuning history, false-positive examples, suppression or exception lists, and alert triage outcomes.
- Validation evidence: test events, replay results, or exercise records showing each rule firing and not firing as intended.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_detection_rules.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver rule-by-rule verdicts, coverage maps, and tuning recommendations with evidence and next actions.

## Execution Protocol

1. Restate each rule as a testable hypothesis: the malicious behavior it intends to detect, the telemetry it depends on, and the expected alert outcome. Flag rules whose intent cannot be stated in one sentence.
2. Verify every field the rule logic references is present in the named log sources, fresh, and correctly typed; list missing or renamed fields as blocking defects.
3. Map coverage against the hypothesis set (MITRE ATT&CK tactics and techniques) and inventory telemetry blind spots; separate "no log" gaps from "log present, no rule" gaps.
4. Review rule logic for brittle static indicators: hardcoded usernames, exact strings, or one-host literals that break on routine change. Recommend behavioral or threshold-based conditions; never write evasion guidance.
5. Assess false-positive and alert-fatigue risk: require benign explanations, exception hygiene, and expected firing volume; tie tuning to observed triage data rather than guesses.
6. Verify validation cases: positive cases (should fire), negative cases (should not fire), and edge cases such as missing fields or delayed ingestion. Mark rules with no validation evidence as untested, not effective.
7. Check operational readiness: ownership, runbook or triage notes, suppression expiry, severity consistency, and change control for rollout. Record residual blind spots with owners and planned telemetry or rule work.
8. Issue a rollout decision: ready, ready with tracked gaps, or not ready, with residual risks and triggers for re-review.

## Failure Modes / Anti-Patterns

- Bare wildcards (`*`, `.*`) or single-value exact matches that match everything or break on routine change.
- Rules with no MITRE ATT&CK tactic/technique mapping: coverage is unmeasurable by default.
- No documented false-positive notes: guaranteed alert fatigue in production.
- Missing `logsource` or data-source declaration: the rule cannot run against any telemetry.
- No test cases (positive, negative, edge): the rule is untested, not effective.
- Draft, disabled, or deprecated status in a production rollout path; severity drift such as a Critical rule silently disabled.

## Worked Example

Sigma rule intended to detect password spraying matches one fixed username string plus a count threshold over Windows Security logs (`AccountName`, `EventID`). Defect: the brittle static username misses spraying against other accounts and breaks on rename. Fix: behavioral count of distinct `AccountName` values per source within a time window. Required fields are present, so no missing-field blocker. Blind spot: VPN gateway logs lack the same fields—a "no log" gap. False-positive risk: service-account lockout storms; recommend aggregation and suppression with expiry. Validation cases still needed: positive failed-logon burst, negative single-user typo burst, edge case of missing `AccountName` and delayed ingestion. Verdict: not ready until the static indicator is behavioral and validation evidence exists.

## Output Contract

- Rule-by-rule verdicts: hypothesis, required fields checked, logic risks, false-positive risk, validation status per rule.
- Coverage map: hypotheses or techniques covered, blind spots split into missing-log versus missing-rule, with owners.
- Tuning recommendations: concrete logic, threshold, exception, or severity changes with the evidence behind each.
- Validation plan: positive, negative, and edge test cases still to run, with expected outcomes.
- Rollout decision: ready, ready with tracked gaps, or not ready, with residual risks and triggers for re-review.

## Verification Before Finishing

- Run `python scripts/audit_detection_rules.py <rule.yml|dir> --format text --dry-run` on the rule pack and confirm exit code 0 (no broad wildcards, MITRE mapping present, false-positive notes present, logsource/test cases present, no draft/disabled drift).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_detection_rules.py`, `references/detection-rule-audit-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

Stop and decline any request to craft defensive-evasion malware, disable detections on production systems, or blind a SOC; provide defensive coverage analysis instead.

If log-source inventory or field definitions are unavailable, mark coverage conclusions as provisional and list the exact inventory items required to confirm them.

Do not certify that an environment is "fully covered"; escalate residual-risk acceptance to the detection owner or SOC lead with the gap list attached.

If a rule cannot be parsed or its required fields cannot be verified, report it as unauditable rather than assuming it works.

**Degraded mode:** if validation evidence is unavailable, specify the exact test events and expected observations as open items; do not claim effectiveness. If log inventory is incomplete, audit against stated assumptions and mark every field-presence conclusion provisional. After lost session context, re-read the supplied source and current decisions before continuing.

## Gotchas

- A field renamed after deployment breaks the rule silently; report it as broken rather than assuming coverage.
- Alert fatigue is usually a tuning defect, not a detection defect: keep the hypothesis, fix exceptions and aggregation.
- Never write evasion guidance or payloads into rule comments; rule text is defensive telemetry analysis only.
