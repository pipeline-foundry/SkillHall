# Mobile Notification Policy Rubric

## Table of Contents

- [1. Inventory and Value](#1-inventory-and-value)
- [2. Consent and Priority](#2-consent-and-priority)
- [3. Frequency, Time Zones, and Quiet Hours](#3-frequency-time-zones-and-quiet-hours)
- [4. Controls, Accessibility, and Fallback](#4-controls-accessibility-and-fallback)
- [5. Verification and Evidence](#5-verification-and-evidence)
- [6. Severity Classes and Anti-Patterns](#6-severity-classes-and-antipatterns)
- [7. Edge Cases](#7-edge-cases)

## 1. Inventory and Value

- Notification inventory lists every event with user benefit, trigger, urgency,
  content owner, and transactional versus optional class; delete events with no
  clear user value.
- Concrete failure mode: event list with no benefit statement, or optional
  marketing bundled into transactional categories.

## 2. Consent and Priority

- Separate per-category consent; optional notifications off by default; no
  prechecked bundling and no repeated permission prompts; define capture, proof,
  and easy withdrawal.
- Priority tiers: time-sensitive, normal, digest/silent, with channel behavior
  and interruption rules; reserve high priority for explicit time-bound value;
  respect OS focus/DND without treating it as the only control.
- Concrete failure mode: all-or-nothing opt-in, or high priority used for
  engagement growth.

## 3. Frequency, Time Zones, and Quiet Hours

- Per-category frequency caps, dedupe keys, cooldowns, batching, per-user time
  zone, and quiet hours with explicit boundary behavior and a no-notification
  path.
- User overrides for quiet hours, pause, and vacation, with predictable resume.
- Concrete failure mode: fixed server-time quiet hours that fire at night after
  travel or DST shifts.

## 4. Controls, Accessibility, and Fallback

- Per-category opt-out, pause/vacation, preview, plain language, screen-reader
  labels/actions, no color-only urgency, sound/haptic alternatives, and content
  understandable without opening the app.
- In-app inbox as default fallback; email/SMS only with separate consent and
  cost disclosure; permission-denied degradation with no permission-prompt loop.
- Concrete failure mode: red color as the only urgency signal, or email/SMS
  fallback enabled without separate consent.

## 5. Verification and Evidence

- Verification matrix covers quiet hours and time zones, caps, dedupe, opt-out
  latency, DND, permission denial, and accessibility.
- Never claim unmeasured engagement gains; mark pending platform DND or delivery
  behavior as pending evidence.
- Concrete failure mode: policy claims "increased engagement" without measured
  evidence.

## 6. Severity Classes and Anti-Patterns

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing inventory, consent/off-by-default, priority, frequency/quiet-hours, opt-out, accessibility, fallback, or verification rules; unresolved TBD/TODO/FIXME; UTF-8 BOM | Fail-closed: do not ship policy |
| WARN | Missing owner, unresolved platform DND assumption, or unmeasured claim | Resolve before implementation |
| INFO | Suggested copy or channel tuning | Optional improvement |

Anti-patterns: prechecked bundled consent, growth-spam campaigns, repeated
permission prompts, all-or-nothing opt-out, color-only urgency, server-time
quiet hours.

## 7. Edge Cases

- Push permission denied: degrade to in-app inbox; offer email/SMS only with
  separate consent and cost disclosure.
- Travel or DST: store quiet hours and user-set times in local time zone; define
  boundary behavior at 22:00 and 07:00.
- Duplicate triggers: dedupe by stable key; cooldown repeated disruptions.
- Lost session context: re-read the policy draft and decisions before continuing.
