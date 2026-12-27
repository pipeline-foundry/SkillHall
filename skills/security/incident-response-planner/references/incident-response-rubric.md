# Incident Response Rubric

## Table of Contents

- [1. Severity and Escalation Ownership Rules](#1-severity-and-escalation-ownership-rules)
- [2. Containment and Recovery Gate Rules](#2-containment-and-recovery-gate-rules)
- [3. Evidence and Communications Rules](#3-evidence-and-communications-rules)
- [4. Severity Classes](#4-severity-classes)
- [5. Edge Cases](#5-edge-cases)

## 1. Severity and Escalation Ownership Rules

- Confirmed observations are separated from assumptions, and a severity-matrix entry (for example SEV-1 through SEV-3 with impact and urgency criteria) is assigned only from supplied criteria.
- Every plan names an escalation owner (incident commander role) plus backups, with explicit criteria for escalating to legal, privacy, and communications owners.
- Concrete failure modes: severity asserted without criteria; escalation routed to a team alias with no named owner; unknowns silently treated as facts.
- A missing escalation owner or missing severity matrix is a blocker: untriaged plans cannot be executed safely.

## 2. Containment and Recovery Gate Rules

- Containment options list expected disruption, rollback criteria, and a named authorization gate per option; destructive actions need explicit review and are never executed by the planner.
- Recovery is staged: integrity checks before restoration, monitoring for recurrence, and stated criteria for closing the incident or continuing containment.
- Anti-pattern: containment chosen for speed with no rollback path, or recovery declared complete because systems respond again.
- Open decisions carry an owner and a due point; the decision log is updated as facts change.

## 3. Evidence and Communications Rules

- Evidence preservation names custodians, collection authorization, chain-of-custody handling, and legal-hold constraints before volatile data is touched.
- The communications plan routes internal notices and holding statements through approval; external, regulatory, or public contact stays a draft for the authorized legal and communications owner.
- A postmortem (post-incident review with lessons learned) is scheduled before closure, with owners for follow-up actions.
- Concrete failure mode: evidence collected first and authorized later, destroying chain of custody.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing severity matrix; missing escalation owner or incident commander; missing containment; missing communications plan; missing evidence preservation; missing postmortem; missing recovery; unresolved placeholder; UTF-8 BOM | Fail-closed: do not approve the plan for execution |
| WARN | Backup escalation owner unnamed; rollback criteria unstated for one option; postmortem date unbooked | Close before activation; record owner and due point |
| INFO | Decision-log format unstated; holding-statement approver unnamed | Track to closure |

## 5. Edge Cases

- Immediate safety threat or ongoing destructive activity: escalate to the incident commander at once instead of completing the plan.
- Unknown authorization matrix: deliver a provisional plan with gates marked pending, never invented owners.
- Legal hold conflicts with containment: preservation wins until counsel rules; record the conflict as an open decision.
- Facts change mid-incident: re-severity from the matrix, update the decision log, and re-approve changed containment options.
- Lost session context: re-read the incident report and current decisions before continuing.
