---
name: usability-test-planner
description: "Plans task-based usability tests with neutral moderation, participant criteria, explicit success and failure definitions, observation capture, and privacy handling. Use when preparing a moderated or unmoderated usability session for a flow or prototype and defining how evidence will be judged. Do not use for running statistical surveys, checkout-specific audits, or claiming findings before sessions occur."
license: MIT
compatibility: "Python 3.10+ stdlib for the deterministic verifier; no network or third-party packages"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "design"
  tags: "usability-testing,moderation,research-planning,participant-recruitment,privacy,task-design"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Usability Test Planner

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_usability_test_plan.py` deterministic verifier, `references/usability-test-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Create a task-based usability test plan that can be run neutrally and analyzed against predefined success criteria without overclaiming before sessions occur.

## Use When / Do Not Use For

- **Use when** preparing a moderated or unmoderated usability session for a flow, prototype, or product slice; defining participant criteria, task scenarios, success/partial/failure definitions, neutral moderation, observation capture, and privacy handling; or piloting and auditing a draft usability test plan.
- **Do not use for** running statistical surveys or quantitative benchmarking, checkout-specific or accessibility compliance audits, software implementation of recording tools, or claiming findings before the planned sessions are run.

## Inputs Expected

- Prototype, flow, or product slice to test and the research questions or study objectives.
- Target user criteria, recruitment constraints, screening questions, and session format.
- Recording, consent, storage, and data-retention constraints, including whether sessions are recorded.
- Available moderation and observation roles, note-taker fields, and issue severity taxonomy.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_usability_test_plan.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the test plan, tasks, moderation guide, privacy protocol, and open questions with evidence and next actions.

## Execution Protocol

1. Load `references/usability-test-rubric.md` for the BLOCKER / WARN / INFO taxonomy, failure modes, and edge cases.
2. Translate research questions into realistic task scenarios with a starting state, goal, and no UI hints, control names, or forbidden vocabulary.
3. Define session format and logistics, participant criteria, screening questions, and recruit mix; exclude internal or expert users unless the plan explains why.
4. Define success, partial success, and failure for each task using observable evidence, not only time or preference; state the saved final state or goal evidence captured.
5. Write a neutral moderation guide: think-aloud prompt, consistent verbatim task wording, non-leading probes, and rules for when to intervene and how hints are logged.
6. Plan observation capture: note-taker fields, severity or issue categories, and how contradicting evidence will be recorded alongside confirming evidence.
7. Specify consent, recording decision, anonymization, secure storage, and retention; offer participation without recording where applicable and do not collect unnecessary personal data.
8. Pilot the tasks and revise ambiguous wording; state that findings are not empirical until the planned sessions are actually run, and list untested paths and open questions with owners.
9. Run `python scripts/audit_usability_test_plan.py <plan.md> --format text --dry-run` and resolve every BLOCKER before handoff.

## Failure Modes / Anti-Patterns

- Task wording gives away the UI path or names controls ("Click the Settings tab, then open Billing") instead of stating a realistic goal.
- Leading probes or ease-rating questions during a task instead of neutral think-aloud prompts and post-task ratings.
- No participant criteria, screening questions, or explicit exclusion of internal and expert users.
- Missing success, partial-success, or failure definitions, so moderator hints are silently counted as success.
- No intervention rules, observation fields, severity categories, or rule for recording contradicting evidence.
- Claiming a success rate or findings before the planned sessions occur; leaving `TBD`/`TODO`/`FIXME` placeholders or UTF-8 BOMs in a plan presented for pilot or approval.
- Recording without consent, collecting unnecessary personal data, or omitting storage, anonymization, and retention rules.

## Worked Example

Raw brief: "Plan three moderated tasks to test a prototype for creating a team workspace and inviting members. The prototype has no billing screens. Participants are small-business admins. Include success definitions and one neutrality rule."

Plan excerpt: Research questions ask whether small-business admins can create a workspace and invite members unaided. Session format is 45-minute moderated remote sessions with five participants, a moderator, and a note-taker. Participant criteria require small-business admins who manage teams, with screening questions and exclusion of internal employees and experts. Task scenarios state goals verbatim ("You want to set up a workspace for your team...") with a starting dashboard state and no UI hints; billing is listed as an untested path because the prototype lacks billing screens. Success is completing the goal unaided with the saved final state; partial success is completing after one neutral moderator hint; failure is not reaching the goal, abandoning, or needing more than one hint. Neutral moderation uses a think-aloud prompt and non-leading probes, with intervention rules limiting hints to one and logging each hint. Observation capture defines note-taker fields and Critical/Major/Minor severity categories, plus a rule to record contradicting evidence. Consent covers participation and separate screen/audio recording with an option to join without recording; identifiers are anonymized, storage is access-controlled, and retention is 30 days followed by deletion. A pilot with two colleagues precedes real sessions, findings are marked not empirical until sessions run, and the billing question carries an owner.

Fixture check: given `fixtures/usability-plan-good.md` the verifier emits `RESULT: PASS`, exit code 0. Given `fixtures/usability-plan-bad.md` (no research questions, criteria, tasks, success/failure definitions, moderation neutrality, observation plan, consent, anonymization, storage, retention, pilot, or empirical-honesty statement; leading task wording and premature findings; placeholders) it emits `RESULT: FAIL` with the corresponding BLOCKER findings, exit code 1.

## Output Contract

- Test plan with research questions, session format, logistics, and participant criteria with screening questions.
- Task scenarios with starting state, goal, and explicit success, partial-success, and failure definitions.
- Neutral moderation guide, verbatim wording, non-leading probes, and intervention/hint rules.
- Observation capture fields, severity categories, and contradicting-evidence rule.
- Consent, recording decision, anonymization, secure storage, retention, pilot notes, untested paths, and open questions with owners.
- Verifier result and remaining WARN/INFO advisories with owners.

## Verification Before Finishing

- Run `python scripts/audit_usability_test_plan.py <plan.md> --format text --dry-run` on the draft plan and confirm exit code 0 (no BLOCKERs: research questions, session format, participant criteria, task scenarios, success/partial/failure definitions, neutral moderation, intervention rules, observation capture, consent, recording decision, anonymization, secure storage, retention, pilot, empirical honesty, no UTF-8 BOM, no unresolved placeholders, no affirmative anti-patterns).
- Re-run with `--format json` for a machine-readable finding list; triage WARN and INFO advisories with their owners.
- Confirm every path cited here exists on disk: `scripts/audit_usability_test_plan.py`, `references/usability-test-rubric.md`, `fixtures/usability-plan-good.md`, `fixtures/usability-plan-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP / Escalate / Degraded Mode

STOP and escalate when the research questions, participant population, prototype slice, or consent/recording constraints are unresolved, or when a draft plan asks the team to report success rates before sessions run: list the exact open questions with owners and mark the affected sections provisional rather than inventing criteria. Treat a failing verifier run as a blocker, not a handable plan. Escalate any request to record without consent, scrape participant profiles, or present findings as empirical before sessions.

**Degraded mode:** if a complete prototype is unavailable, test a clearly bounded slice and list untested paths (for example billing) instead of waiting for the full build; if moderated sessions or recording are unavailable, use an unmoderated remote format or notes-only capture with explicit limits and an option to participate without recording; if analysis capacity is missing, predefine a lightweight evidence log and mark conclusions provisional until review; if an artifact, test, or measurement is unavailable, state that evidence is pending and never claim a live or empirical result. After lost session context, re-read the supplied brief, current plan decisions, and open questions before continuing.

## Gotchas

- A plan that asks participants "How easy was that?" during a task cannot measure unaided findability; move subjective ratings to after task completion.
- A pilot with colleagues is not valid study evidence; label it as non-empirical and exclude it from findings.
