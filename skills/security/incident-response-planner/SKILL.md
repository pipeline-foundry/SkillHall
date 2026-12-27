---
name: incident-response-planner
description: "Use when drafting an authorized incident triage, containment, recovery and communications plan with evidence preservation, owners and approval gates. Do not use for offensive tactics, live system changes, forensic execution, legal reporting decisions or contacting external parties; the boundary is a decision-ready plan with authorization gates and no autonomous action."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Incident Response Planner

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_incident_response.py` deterministic verifier, `references/incident-response-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Draft an authorization-gated triage, containment, recovery, and communications plan that preserves evidence and names owners before anyone acts.

## Inputs Expected

- Incident report with observed facts, times, affected systems, and known unknowns.
- Asset, identity, and data classification context relevant to scope.
- Escalation roles, incident commander, legal, privacy, and communications owners, and the authorization matrix.
- Constraints such as legal holds, customer commitments, logging availability, and communication channels.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_incident_response.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the decision-ready plan with evidence, owners, gates, and next actions.

## Execution Protocol

1. Separate confirmed observations from assumptions; assign severity only from the supplied severity matrix and mark unknowns plainly.
2. Define evidence preservation for logs, volatile data, and correspondence, including custodian, collection authorization, chain of custody, and legal-hold notes.
3. Set the triage sequence, owners, backups, and timeboxes, with explicit criteria for escalating to the incident commander, legal, privacy, and communications owners.
4. List containment options with expected disruption, rollback criteria, and named authorization gates; never execute or recommend destructive actions without review.
5. Define recovery validation: staged restoration, integrity checks, monitoring for recurrence, and criteria for closing the incident or continuing containment.
6. Draft internal communications and holding statements with approval routing; external, regulatory, or public contact remains a draft for the authorized legal and communications owner.
7. Record open decisions, evidence gaps, the decision log, and the postmortem schedule so responders can update the plan as facts change.

## Failure Modes / Anti-Patterns

- Severity asserted with no severity matrix, or unknowns quietly treated as facts.
- No named escalation owner or incident commander, so decisions stall or happen by default.
- Containment options with no disruption estimate, rollback criteria, or authorization gate.
- Evidence collected before authorization, breaking chain of custody.
- No communications plan, or external contact drafted as if already approved.
- Closure declared with no recovery validation and no postmortem scheduled.
- Leaving `TBD`/`TODO` placeholders or unnamed owners in a plan presented as ready.

## Worked Example

Raw brief: "API errors spiked overnight, support has tickets, and intrusion is suspected but unconfirmed."

Plan excerpt: Severity matrix places a suspected intrusion at SEV-2. Incident commander named with backup. Evidence preservation under chain of custody with legal hold noted. Containment options carry disruption, rollback criteria, and authorization gates. Recovery is staged restoration with integrity checks. Communications plan routes a holding statement to legal for approval. Postmortem booked within five business days.

Fixture check: given `fixtures/response-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/response-bad.md` (vague report, no owners, no gates, no postmortem) it emits `RESULT: FAIL` with blockers such as `missing-severity-matrix`, `missing-escalation-owner`, `missing-containment`, `missing-communications-plan`, `missing-evidence-preservation`, and `missing-postmortem`, exit code 1.

## Output Contract

- Incident plan with severity rationale, verified facts, assumptions, and decision owners.
- Evidence-preservation schedule with custodians, collection constraints, and legal-hold notes.
- Containment and recovery options with rollback criteria and authorization gates.
- Communications routing matrix, draft internal messages, and the scheduled postmortem; no external contact.

## Verification Before Finishing

- Run `python scripts/audit_incident_response.py <plan.md> --format text --dry-run` on the draft plan and confirm exit code 0 (severity matrix, escalation owner, containment, recovery, communications plan, evidence preservation, and postmortem all present, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_incident_response.py`, `references/incident-response-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate to the authorized incident commander or on-call owner if there is an immediate safety threat or ongoing destructive activity, instead of completing the plan. If the authorization matrix or incident commander is unknown, deliver a provisional plan with gates marked pending. Defer legal reporting, regulatory notification, and external statements to the legal, privacy, and communications owner.

**Degraded mode:** issue a fast triage card covering evidence preservation, escalation contacts, and containment authorization gates while the full plan is pending; separate verified facts from assumptions and list decisions needed. If an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the incident report and current decisions before continuing.

## Gotchas

- A plan with a team alias as escalation owner has no escalation owner; roles need names and backups.
- "Restore service" is not recovery until integrity checks and recurrence monitoring are defined.
