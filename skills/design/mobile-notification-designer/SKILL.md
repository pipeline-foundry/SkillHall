---
name: mobile-notification-designer
description: "Use when designing user-consented mobile notifications, including priority, frequency caps, quiet hours, opt-out controls, accessibility, and fallback channels. Do not use for sending pushes, writing growth-spam campaigns, or implementing push delivery infrastructure. It produces a notification policy and verification matrix, not live sends or backend code."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  category: "design"
  tags: "mobile-notifications,notification-consent,quiet-hours,frequency-caps,accessible-notifications,opt-out-design"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Mobile Notification Designer

Honest status: Layer-1 static contract with verifier-backed depth
(`scripts/audit_notification_policy.py` deterministic verifier,
`references/notification-policy-rubric.md` domain rubric, `fixtures/` oracle
suites). Empirical effectiveness is unmeasured; this revision carries no
empirical verification badge.

Design useful, consented mobile notifications with explicit priority, frequency,
quiet-hour, accessibility, and fallback rules. Use when defining a notification
policy for a mobile app or auditing one before implementation. Do not use for
live push sends, growth-spam campaigns, or push delivery backend code.

## Inputs Expected

- User journeys and candidate notification events with user value
- Consent assumptions and audience needs, including transactional versus optional content
- Platform capabilities, known constraints, accessibility needs, and fallback needs
- Desired controls: categories, pause, frequency, quiet hours, and opt-out

## Abstract Capability Contract

- `read_target` to inspect the supplied policy draft, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_notification_policy.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance, distinguish observations from assumptions, and confirm the deliverable against constraints.
- `emit_report` to deliver the notification policy, verification matrix, and next actions with evidence.

## Protocol

1. Build a notification inventory: for each event name user benefit, trigger, urgency, content owner, and transactional versus optional class; delete events with no clear user value.
2. Separate consent by category: optional notifications off by default, no prechecked bundling, no repeated permission prompts; define consent capture, proof, and easy withdrawal.
3. Assign priority tiers (time-sensitive, normal, digest/silent) with channel behavior and interruption rules; reserve high priority for explicit time-bound value and respect OS focus/DND without making it the only control.
4. Set frequency policy: per-category caps, dedupe keys, cooldowns, batching, per-user time zone, quiet hours with boundary behavior, user overrides, pause/vacation, and a no-notification path.
5. Design controls and accessibility: per-category opt-out, pause/vacation, preview, plain language, screen-reader labels/actions, no color-only urgency, sound/haptic alternatives, and content understandable without opening the app.
6. Define fallback and verification: in-app inbox as default fallback; email/SMS only with separate consent and cost disclosure; permission-denied degradation without permission-prompt loops; verification matrix covering quiet hours, time zones, caps, dedupe, opt-out latency, DND, denial, and accessibility; never claim unmeasured engagement gains.

## Failure Modes / Anti-Patterns

- Prechecked bundled consent, optional notifications on by default, or repeated permission prompts.
- High priority or red color used for growth engagement instead of explicit time-bound value.
- Missing frequency caps, dedupe/cooldown, quiet hours, per-user time zone, or boundary behavior.
- All-or-nothing opt-out with no per-category opt-out, pause, vacation, or no-notification path.
- Color-only urgency, no screen-reader labels/actions, or content unreadable without opening the app.
- Missing in-app inbox fallback, email/SMS without separate consent/cost disclosure, or permission-denied loop.
- Unresolved TBD/TODO/FIXME placeholders or unmeasured engagement claims.

## Worked Example

Raw brief: "A habit tracker sends optional reminders, weekly summaries, and
coaching tips; push permission may be denied; content must work with screen
readers."

Policy excerpt: Notification inventory lists each event with user benefit,
trigger, urgency, content owner, and transactional versus optional class.
Consent: per-category opt-in; optional coaching tips off by default, never
prechecked; consent proof and easy withdrawal. Priority: reminders normal,
weekly summaries digest, coaching semi-silent; high priority reserved for
explicit time-bound value; respect DND. Frequency: per-category caps, dedupe,
cooldowns, local time-zone quiet hours with boundary behavior at 22:00 and
07:00, pause/vacation, no-notification path. Accessibility: screen-reader
labels/actions, no color-only urgency, sound/haptic alternatives. Fallback:
in-app inbox; permission-denied degradation; email/SMS only with separate
consent and cost disclosure. Verification matrix covers quiet hours, travel,
caps, dedupe, opt-out latency, DND, denial, and accessibility.

Fixture check: given `fixtures/notification-policy-good.md` the verifier emits
`RESULT: PASS`, exit code 0. Given `fixtures/notification-policy-bad.md`
(prechecked all-on onboarding, server-time 08:00 sends, no quiet hours/pause,
red color only, TBD/TODO) it emits `RESULT: FAIL` with blockers, exit code 1.

## Output Contract

- Notification inventory tying each event to user benefit, trigger, urgency, content owner, transactional versus optional class, consent state, and priority.
- Policy table for consent/off-by-default, priority tiers/channel behavior, frequency caps, dedupe/cooldown, quiet hours/time zones/boundaries, pause/vacation, and per-category opt-out.
- Accessibility and fallback specification plus verification matrix for permission denial, DND, caps, dedupe, opt-out latency, and accessibility.

## Verification Before Finishing

- Run `python scripts/audit_notification_policy.py <policy.md> --format text --dry-run` and confirm exit code 0: inventory, consent/off-by-default, priority, frequency/quiet-hours, opt-out/pause, accessibility, fallback, and verification matrix present; no placeholders or UTF-8 BOM.
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every cited path exists: `scripts/audit_notification_policy.py`, `references/notification-policy-rubric.md`, `fixtures/notification-policy-good.md`, `fixtures/notification-policy-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP / Escalate / Degraded-Mode Fallback

STOP and escalate if consent is assumed, optional notifications default on,
frequency/quiet-hour rules are absent, accessibility is unaddressed, fallback
is missing, or the policy targets spam/growth manipulation; do not send pushes
or write delivery backend code; hand off to implementation owners.

**Degraded-mode fallback:** route important updates to an in-app inbox or pull
model and keep optional push off until consent and preferences exist. If push
permission is denied, degrade to in-app or independently consented email/SMS
and never loop permission prompts. If an artifact, test, or measurement is
unavailable, state that evidence is pending and mark platform DND behavior
pending; do not claim a live or empirical result. After lost session context,
re-read the policy draft and current decisions before continuing.
