---
name: purple-team-exercise-planner
description: Design structured purple-team adversary-emulation exercises and defensive tabletop drills mapping explicit threat hypotheses to expected log telemetry, blue-team detection checkpoints, containment timing targets, safety stop conditions, and prioritized detection-gap backlogs. Use when planning a collaborative red/blue validation sprint, security tabletop exercise, or telemetry readiness drill. Do not use for active live incident response runbooks, writing individual SIEM queries, or unauthorized live exploitation.
license: MIT
metadata:
  version: "1.0.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Purple Team Exercise Planner

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/` deterministic verifier, `references/` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Produce an authorized, bounded exercise plan that links threat hypotheses to telemetry, detection checkpoints, containment targets, safety gates, and a ranked detection-gap backlog. All emulation references are defensive planning constructs with no exploit payloads.

## Inputs Expected

- Written authorization, approved scope (systems, environments, time window), participating red and blue roles, and named exercise owner.
- Threat hypotheses to validate, mapped to defensive tactic and technique identifiers with explicit exclusions.
- Available log sources, telemetry retention constraints, and current detection coverage claims.
- Agreed containment timing targets, rollback procedure, communication channel, and stop-condition authority.

## Abstract Capability Contract

- `read_target` to inspect the authorization brief, scope statement, telemetry inventory, and binding constraints.
- `run_verifier` to execute `scripts/audit_exercise_plan.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observed telemetry from assumptions.
- `emit_report` to deliver the exercise plan, safety gates, and prioritized backlog with evidence and next actions.

## Execution Protocol

1. Confirm written authorization, environment isolation, scope boundaries, out-of-scope assets, observer rules, and the single person empowered to call a halt before designing any scenario.
2. State each threat hypothesis as a testable defensive question: assumed precondition, approved benign emulation action at an abstract level, and the MITRE ATT&CK tactic or technique reference used purely for defensive coverage mapping.
3. For each hypothesis, list expected log telemetry by source, event type, and key fields (identity, host, process, parent process, destination, timestamp), plus collection latency and retention requirements.
4. Define blue-team detection checkpoints: the observable signal, the analytics or alert logic description without query code, the expected alert latency, and the evidence artifact to capture at each checkpoint.
5. Set measurable containment timing targets from first reliable alert to triage acknowledgement, isolation decision, and recovery handoff; separate target values from measured values and mark unmeasured targets as proposed.
6. Specify safety stop conditions with triggers and abort owner: unauthorized asset contact, production data exposure, unintended persistence, telemetry loss, containment failure, or participant safety concern; define the rollback and debrief notification path.
7. Build a run-of-show schedule with pre-brief, execution windows, checkpoint reviews, halt drills, and debrief; keep actions bounded to the approved environment and prohibit credential harvesting or live exploit payloads.
8. Convert missed or delayed checkpoints into a prioritized detection-gap backlog with severity rationale, owner, required telemetry fix, verification test, and target review date; account for every hypothesis against its checkpoints and backlog items.

## Failure Modes / Anti-Patterns

- No written authorization or unnamed halt authority: scenario design must not proceed.
- No red-action to blue-telemetry to expected-alert mapping: checkpoints cannot be verified.
- No rollback or cleanup plan: no way to restore state after emulation.
- Production-scope exercises without isolation guardrails: risk of real business impact.
- Live exploit payloads, credential harvesting, or unauthorized targeting disguised as emulation.
- Treating proposed timing targets as measured results.

## Worked Example

Authorized purple-team validation sprint in isolated staging. Hypothesis H1: a compromised workstation account attempts authenticated access to a segmented application server. Red action (abstract): authenticated service creation or remote-management access from the workstation. Blue telemetry: domain authentication events, hostname and source-IP correlation, service-creation audit records, firewall flow logs, endpoint process lineage. Expected alert: unusual workstation-to-server administrative authentication within five minutes of the event. Checkpoint evidence: alert record with identity context at the blue-team review window. Containment targets (proposed): acknowledge within 10 minutes, isolate source workstation within 25 minutes, restore baseline within 60 minutes. Abort criteria: traffic outside the two named segments, real-user account lockout, loss of log forwarding, unexpected persistence. Halt owner freezes emulation, preserves artifacts, executes rollback. Gap backlog: missing authentication-baseline coverage first, service-creation audit enrichment second, cross-segment flow correlation third; each with owner, regression verification test, and review date.

## Output Contract

- Authorization summary, bounded scope, exclusions, roles, and halt authority.
- Hypothesis-to-telemetry matrix with detection checkpoints, timing targets, and evidence artifacts.
- Safety stop conditions, rollback steps, and run-of-show schedule.
- Prioritized detection-gap backlog with owners, verification tests, and residual risks.
- Explicit list of unverified controls, pending measurements, and re-review triggers.

## Verification Before Finishing

- Run `python scripts/audit_exercise_plan.py <plan.md|plan.json> --format text --dry-run` on the draft plan and confirm exit code 0 (written authorization and kill-switch present, red-action to blue-telemetry to expected-alert mapping complete, rollback/cleanup plan present, no unsafe production scope without guardrails).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_exercise_plan.py`, `references/purple-team-exercise-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

Stop and decline requests for live exploitation, malware, credential collection, or unauthorized targeting of systems; offer a bounded tabletop or benign telemetry simulation instead.

If authorization or safety ownership is ambiguous, pause scenario design, record the specific missing approval, and escalate to the exercise owner rather than assuming consent.

Defer active incident response runbooks to security/incident-response-planner and individual SIEM query authoring to security/detection-rule-auditor.

Escalate proposed production-window exercises, legal or privacy impacts, and third-party system involvement to the appropriate authoritative reviewer.

**Degraded mode:** if telemetry inventory is incomplete, mark affected checkpoints as provisional and list the exact log sources and fields to confirm before execution; if timing targets lack a baseline, label them proposed targets and record them as calibration questions for the debrief. After lost session context, re-read the authorization brief, scope, and current checkpoint decisions before continuing.

## Gotchas

- Proposed containment targets are not measured results; never present them as observed detection performance.
- ATT&CK references in this skill are coverage labels only; never include commands, payloads, or exploitation steps.
- A tabletop discussion is not an authorization for live expansion; treat any scope expansion as a new change request requiring fresh authorization.
