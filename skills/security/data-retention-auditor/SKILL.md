---
name: data-retention-auditor
description: Review a data inventory, retention schedule, backups, and deletion or recovery propagation for evidence-backed retention gaps. Use when reviewing retention rules against observed settings, tracing deletion through replicas, caches, exports, and backups, or identifying where restored data could outlive policy. Do not use for legal advice, policy authorship, DSAR handling, broad data cataloging, or performing deletions.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Data Retention Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_data_retention.py` deterministic verifier, `references/data-retention-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Identify retention, purpose, and deletion/recovery propagation gaps with cited evidence and owner decisions. Flag gaps; never decide law and never run deletions.

## Inputs Expected

- Written retention policy and schedules with purpose and exception rules.
- Data inventory covering primary, replica, cache, export, and archive stores.
- Backup, snapshot, and restore configuration or test records.
- Deletion-job logs, propagation evidence, legal-hold and retention exceptions.

## Abstract Capability Contract

- `read_target` to inspect the inventory, schedules, configs, and logs supplied.
- `run_verifier` to execute `scripts/audit_data_retention.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the gap register, propagation map, and owner-assigned follow-ups.

## Execution Protocol

1. Scope by dataset, system, and authoritative owner; map each dataset to a stated purpose and retention rule without interpreting law.
2. Compare actual retention settings and observed ages against the schedule; record artifact, date, and exact mismatch.
3. Trace deletion/expiry from the primary store through replicas, caches, indexes, exports, and archives; record residual windows and verification status.
4. Review backup retention and restore behavior, including stale-row re-entry and post-restore cleanup.
5. Check purpose limitation and minimization: no-purpose datasets, overbroad fields, indefinite retention, orphan copies, conflicting schedules.
6. Classify findings confirmed gap, unverified, or policy ambiguity; request missing evidence rather than assuming absence.
7. Produce owner-assigned remediation options and verification tests; require authorization before any deletion or destructive test.

## Failure Modes / Anti-Patterns

- Missing retention TTL, purpose, or named owner for a dataset.
- Indefinite/no-expiry retention used as the schedule default.
- No deletion mechanism, or expiry traced only in the primary store while derived copies persist.
- Backup/restore paths that resurrect expired rows with no post-restore cleanup.
- Missing or unbounded legal-hold boundary; blanket-deletion instructions without owner authorization.
- Unresolved placeholders or unverified propagation presented as confirmed deletion.

## Worked Example

Raw brief: "Our stated rule is 180 days for support tickets. A restore last month repopulated 400-day-old rows, and exports may outlive the schedule. Audit the gaps."

Record excerpt: Dataset purpose, 180-day retention TTL, and named owner recorded. Nightly expiry job with tombstones and log evidence. Deletion propagation covers replica, cache, search index, and export. Backups expire in 35 days and restores run the expiry job afterward. Legal-hold boundary pauses deletion only for held records approved by the privacy owner.

Fixture check: given `fixtures/data-retention-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/data-retention-bad.md` (indefinite retention, no expiry, no owner, blanket deletion) it emits `RESULT: FAIL` with `indefinite-retention`, `unauthorized-blanket-deletion`, `missing-retention-ttl`, `missing-owner`, and `missing-deletion-mechanism` blockers, exit code 1.

## Output Contract

- Gap register: dataset, retention rule, observed evidence, status, residual window, owner.
- Deletion and recovery propagation map with verified and unverified links.
- Prioritized remediation and verification requests, separated from legal conclusions.

## Verification Before Finishing

- Run `python scripts/audit_data_retention.py <retention-record.md> --format text --dry-run` on the record and confirm exit code 0 (numeric TTL, purpose, and owner recorded; deletion mechanism and propagation recorded; legal-hold boundary stated; no indefinite-retention or blanket-deletion blockers; no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_data_retention.py`, `references/data-retention-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and mark provisional when key lifecycle configs, deletion logs, or restore records are missing; list the exact evidence needed. Defer legal interpretation and retention exceptions to the privacy/legal owner. Never run deletion or restore tests without named owner authorization.

**Degraded mode:** deliver an evidence-request gap register from available artifacts, mark unverified findings as such, and provide a propagation checklist owners can complete when system access or logs are unavailable. After lost session context, re-read the inventory, schedule, and current decisions before continuing.

## Gotchas

- A primary-store success message proves nothing about caches, exports, backups, or the next restore.
- The schedule is the claim; observed settings and logs are the evidence. Audit the distance between them.
