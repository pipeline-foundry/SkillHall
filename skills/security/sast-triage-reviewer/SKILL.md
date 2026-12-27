---
name: sast-triage-reviewer
description: Triage SAST, DAST, and OWASP static-analysis alert backlogs by verifying data-flow reachability and trust-boundary exposure to separate exploitable true positives from false positives, deduplicating shared root causes, and sequencing minimal verified fixes with regression tests. Use when clearing noisy security scanner findings, prioritizing AppSec PR alerts, or documenting justified false-positive suppressions. Do not use for reconciling third-party dependency CVE applicability, scanning raw repositories for leaked secrets, greenfield architecture threat modeling, or writing weaponized exploit payloads.
license: MIT
metadata:
  version: "1.0.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# SAST Triage Reviewer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/` deterministic verifier, `references/` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Produce a provenance-preserving triage ledger that converts scanner alerts into reachable true positives, root-cause clusters, minimal verified fixes, and justified suppressions. Analysis is defensive and uses no weaponized payloads.

## Inputs Expected

- Bounded alert batch with stable alert IDs, scanner name and version, rule or CWE identifier, OWASP category, file, line, and reported severity.
- Relevant source files, call sites, framework configuration, and route or entrypoint definitions.
- Trust-boundary map, authentication and authorization guards, validation, encoding, and sanitizer implementations.
- Repository suppression policy, release constraints, and regression-test harness availability.

## Abstract Capability Contract

- `read_target` to inspect the alert export, source context, and binding triage constraints.
- `run_verifier` to execute `scripts/audit_sast_triage.py` and record deterministic findings or pending checks.
- `verify_state` to preserve alert provenance and distinguish verified reachability from assumptions.
- `emit_report` to deliver the triage ledger, fix sequence, and suppression rationale with evidence and next actions.

## Execution Protocol

1. Bound the batch and inventory every alert with its stable ID, rule metadata, location, and scanner version; record the disposition set up front: true positive, duplicate, false positive, or needs evidence.
2. For each alert, trace the tainted source through assignments, wrappers, and helpers to the sink; note each validation, encoding, parameterization, or framework escaping step encountered along the path.
3. Identify the trust boundaries crossed from entrypoint to sink, including untrusted request fields, stored data, inter-service messages, and privileged internal callers; distinguish attacker-controlled values from trusted configuration.
4. Confirm reachability from a real entrypoint using route definitions, guards, feature flags, and build conditions; classify false positives caused by dead code, unreachable branches, sanitized flows, or scanner model gaps with specific evidence.
5. Deduplicate alerts that share one root cause, helper, or sink into a canonical finding with all child alert IDs preserved; never drop an alert ID without a recorded disposition.
6. Rank canonical findings by verified reachability, trust-boundary exposure, and realistic defensive impact within the OWASP category; place unverified high-severity alerts in a separate evidence-needed queue rather than asserting exploitability.
7. Specify minimal fixes at the boundary: parameterized queries, context-aware output encoding, server-side authorization checks, safe deserialization configuration, or explicit allowlists; prefer local corrections over bulk rule suppressions.
8. Pair each fix with a deterministic regression test using benign representative inputs, a positive functional test, and a static re-scan acceptance criterion; document justified suppressions with rationale, scope, owner, and review expiry.

## Failure Modes / Anti-Patterns

- Unverified dismissal of Critical or High findings without rationale or evidence.
- Missing sink-to-source dataflow proof for any disposition.
- Missing CWE identifier or file:line anchor for a finding.
- Blanket suppression pragmas (`# noqa`, `# nosec`) without ticket or justification.
- Blanket rule suppressions or edited scanner thresholds to clear a backlog.
- Dropping alert IDs without a recorded disposition.

## Worked Example

SAST batch: A1 flags request query parameters reaching SQL string concatenation in a helper called from an authenticated search route; A2 flags the same helper from an internal scheduled job with constant arguments; A3 flags a stored value rendered in a template with context-aware HTML escaping. A1 is a true positive: untrusted query field flows into concatenated SQL across the HTTP-to-database trust boundary; canonical finding CF-1, child A1; fix: parameterized query binding at the helper boundary; regression test pairs benign query input with a positive functional assertion and static re-scan. A2 is a duplicate of CF-1: same helper root cause, constant internal arguments show no attacker-controlled path; child alert ID retained with duplicate disposition. A3 is a false positive: stored value crosses the database-to-template boundary but context-aware HTML escaping is applied in the rendering path; evidence cites the escaping call and template context; rule not suppressed. Ranking: CF-1 first by verified reachability and trust-boundary exposure. Evidence-needed queue empty; every disposition carries an owner.

## Output Contract

- Triage ledger mapping every input alert ID to exactly one disposition with evidence and owner.
- Verified data-flow and trust-boundary rationale for each true positive and false positive.
- Root-cause clusters with canonical finding IDs and deduplicated child alert IDs.
- Prioritized minimal fixes, paired regression tests, and re-scan acceptance criteria.
- Justified suppressions with expiry, plus an evidence-needed queue and residual risks.

## Verification Before Finishing

- Run `python scripts/audit_sast_triage.py <report.md|report.sarif> --format text --dry-run` on the triage report and confirm exit code 0 (Critical/High dismissals carry rationale and evidence, sink-to-source dataflow proof present, CWE plus file:line anchors present, no blanket `# noqa`/`# nosec` without ticket or justification).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_sast_triage.py`, `references/sast-triage-review-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

Stop and decline requests for working exploit payloads, weaponized proof-of-concept code, or attacks against systems; provide reachability reasoning and defensive test criteria instead.

If source context, callers, or configuration are missing, mark the alert as needs evidence rather than guessing reachability or issuing a suppression.

Do not apply blanket rule suppressions or edit scanner thresholds to clear a backlog; escalate disputed rule behavior to the AppSec owner with reproducible evidence.

Defer third-party dependency CVE applicability to security/cve-scope-reconciler, secret scanning to security/secret-leak-scanner, and architecture threat modeling to security/threat-model-facilitator.

**Degraded mode:** if call-graph or entrypoint context is incomplete, classify affected alerts as needs evidence and list the exact files or configuration to inspect; if the test harness is unavailable, specify the exact regression tests and expected assertions as open verification items. After lost session context, re-read the alert export and recorded dispositions before continuing.

## Gotchas

- Dead code and unreachable routes justify a false-positive disposition only with file references as evidence, not rule silence.
- Autoescaping in one rendering context does not cover all contexts; flag JSON or attribute contexts lacking context-aware encoding as true positives.
- Never produce weaponized input strings or proof-of-concept exploits to "prove" a finding.
