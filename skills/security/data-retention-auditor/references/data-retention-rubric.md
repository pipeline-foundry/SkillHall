# Data Retention Rubric

## Table of Contents

- [1. Schedule and Purpose Rules](#1-schedule-and-purpose-rules)
- [2. Deletion Mechanism Rules](#2-deletion-mechanism-rules)
- [3. Propagation and Recovery Rules](#3-propagation-and-recovery-rules)
- [4. Legal-Hold Boundary Rules](#4-legal-hold-boundary-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Schedule and Purpose Rules

- Every dataset carries a stated purpose, a numeric retention TTL (days/months/years), and a named authoritative owner.
- Compare observed ages and actual settings against the schedule per dataset, recording artifact, date, and exact mismatch.
- Indefinite retention as a default is a blocker; exceptions belong to the legal-hold boundary, not the schedule.
- Failure mode: the schedule says 180 days while an export quietly never expires.

## 2. Deletion Mechanism Rules

- Each dataset names its deletion mechanism: expiry/deletion job, tombstone flow, or purge process, plus how completion is evidenced.
- Deletion tests and destructive remediation require named owner authorization; blanket `delete everything now` instructions are blockers.
- Conflicting schedules for the same derived copy are findings, not typos to average away.
- Failure mode: the primary row expires on time and the job reports success while copies persist.

## 3. Propagation and Recovery Rules

- Trace deletion/expiry from the primary store through replicas, caches, search indexes, exports, and archives; record each copy's residual window and whether propagation is verified.
- Review backup retention and restore behavior: stale rows must not re-enter production or reporting after the retention window, or a post-restore cleanup must exist.
- Unverified propagation is labeled unverified, never assumed from a primary-store success message.
- Failure mode: a routine restore resurrects rows the schedule claims are long deleted.

## 4. Legal-Hold Boundary Rules

- State the legal-hold boundary explicitly: which records, whose decision, and that deletion pauses only for held records.
- Jurisdiction conflicts and retention exceptions are routed to the privacy/legal owner; the auditor records the ambiguity without deciding law.
- A hold never converts the whole dataset default to indefinite retention.
- Failure mode: one hold notice silently suspends deletion for an entire dataset forever.

## 5. Severity Classes

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing TTL, owner, purpose, deletion mechanism, propagation, or legal-hold boundary; indefinite-retention default; unauthorized blanket deletion | Fail closed; record an evidence-backed gap |
| WARN | Backup/restore propagation unverified; residual windows unmeasured; conflicting schedules | Owner-assigned follow-up with evidence requests |
| INFO | Schedule matched to observed settings with propagation evidence per copy | Note as evidence; re-audit on schedule change |

## 6. Edge Cases

- Missing lifecycle configs or deletion logs: deliver an evidence-request gap register, mark findings unverified.
- Restore test repopulates expired rows: flag the propagation gap and request runbook plus logs.
- Orphan copies with no owner: blocker until an authoritative owner is named.
- Lost session context: re-read the inventory and current schedule before continuing.
