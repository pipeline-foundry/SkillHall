---
name: mobile-onboarding-designer
description: "Designs a short mobile first-use flow around one early value moment: permission requests at point of need, optional skip, empty/error/retry states and an explicit completion signal. Use when shaping a consumer mobile app's first-run experience or repairing a broken onboarding state path. Do not use for developer CLI or SDK onboarding, lifecycle re-engagement campaigns, or full login and security design."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Mobile Onboarding Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_mobile_onboarding.py` deterministic verifier, `references/mobile-onboarding-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Shape a short mobile first-run path that reaches one early value moment, asks for permissions only at point of need, handles denial and failure, and signals completion explicitly. Use when shaping a consumer mobile app's first-run experience or repairing a broken onboarding state path. Do not use for developer CLI or SDK onboarding, lifecycle re-engagement campaigns, or full login and security design.

## Inputs Expected

- The single first value moment, the target user action, and how completion/success is measured.
- Required permissions, the moment each is needed, its rationale copy, and grant/denied behavior on each platform.
- Existing empty, loading, offline, error, and retry states plus current copy, and any known drop-off or bug symptoms.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_mobile_onboarding.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the first-use flow, state table, completion signal, and verification scenarios with evidence and next actions.

## Execution Protocol

1. Define the single first value moment and how completion is measured; remove every step that does not serve it, targeting three screens or fewer.
2. Draft the shortest path to that moment, with an explicit optional skip to useful content that works without the skipped step.
3. Place each permission at point of need: state the rationale, when it is asked, the denied path, and the settings fallback; never front-load unrelated permissions at launch.
4. Specify empty, loading, offline, error, and retry states with preserved input and no dead loops or blank screens.
5. Define the completion signal and next action; dismissal alone is never counted as success.
6. Check resumability after kill, denial, offline failure, or a later permission grant in device settings.
7. Test the flow against denial (temporary and permanent), offline, zero-data, paid-wall, and interruption scenarios before shipping.

## Failure Modes / Anti-Patterns

- Permission wall at launch: asking for camera, notifications, or contacts before any value is shown, with no rationale or deferred timing.
- Denied permission leads to a blank screen, a loop, or a dead end with no settings fallback, manual alternative, or skip.
- No optional skip, so users who decline an optional step cannot reach useful content.
- Error or offline failure loops on Retry, loses typed/captured input, or blocks local first value behind sign-in or network.
- Completion counted on dismissal or screen view instead of an explicit signal such as the first entry persisting.
- Leaving `TBD`/`TODO` placeholders, unstated permission timing, or unspecified empty/error states in a flow presented as ready.

## Worked Example

Raw brief: "Photo journal app: a new user should capture a first entry within 60 seconds. Camera and notifications may be needed; contacts are not. Handle denial, skip, empty, error, and retry."

Spec excerpt: First value moment: capture and save the first photo entry. Camera permission is requested at point of need, only when the user taps Capture, with a one-line rationale; notifications are deferred until after the first save. If camera permission is denied, show "Camera access is off" with "Open settings", "Choose from library", and "Skip for now", never a blank screen. Empty state: "Take first photo". On error or offline failure, Retry preserves the draft. Completion signal: "First entry saved" (persisted) counts as success; dismissal alone is not success. Verify offline, kill during capture, and a later settings grant resuming at Capture.

Fixture check: given `fixtures/onboarding-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/onboarding-bad.md` (permission wall at launch, denied blank screen, no skip, no empty/error states, no completion signal) it emits `RESULT: FAIL` with `missing-first-value-moment`, `missing-permission-point-of-need`, `missing-denied-permission-path`, `missing-skip-path`, `missing-empty-state`, `missing-error-retry-state`, `missing-completion-signal`, `missing-offline-resume-scenario`, and a `placeholder` blocker for the unresolved `TBD`, exit code 1.

## Output Contract

- Step-by-step first-use flow with entry points, the single first value moment, and an explicit skip path to useful content.
- Permission table: each permission, its point-of-need trigger, rationale, denied path, and settings fallback.
- State table for empty, loading, offline, error, and retry states, including input-preservation behavior.
- Completion signal and measurement definition, plus verification scenarios for denial, offline, interruption, and resume.

## Verification Before Finishing

- Run `python scripts/audit_mobile_onboarding.py <onboarding.md> --format text --dry-run` on the draft spec and confirm exit code 0 (first value moment defined, permissions at point of need with denied paths, skip, empty and error/retry states, completion signal, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_mobile_onboarding.py`, `references/mobile-onboarding-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if the first value moment is undefined, if a permission has no point-of-need trigger or denied path, if the skip path is missing, or if completion cannot be measured distinctly from dismissal; do not expand into lifecycle re-engagement campaigns, developer CLI/SDK onboarding, or full login and security design.

Escalate to platform/legal review when permission policy (especially photo, location, or notification scope) is unclear rather than assuming a grant.

If analytics or drop-off data is unavailable, design from stated constraints and mark performance claims unmeasured; if permission policy is unknown, specify both grant and denial paths and flag the open review item. If an artifact or measurement is unavailable, state that evidence is pending.

**Degraded mode:** if brief details are incomplete, publish a provisional spec listing the missing decisions and assumptions instead of inventing permission scope or success metrics. After lost session context, re-read the supplied brief and current decisions before continuing.

## Gotchas

- A permission asked "just in case" at launch reads as a wall even when the flow is short; ask at the moment its value is clear.
- Skipping onboarding must land on useful content, not on the same empty screen the user was trying to escape.
