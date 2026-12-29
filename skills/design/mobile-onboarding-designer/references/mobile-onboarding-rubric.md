# Mobile Onboarding Rubric

## Table of Contents

- [1. First-Value and Flow-Length Rules](#1-first-value-and-flow-length-rules)
- [2. Permission Timing and Denial Rules](#2-permission-timing-and-denial-rules)
- [3. Skip, Empty, Error, and Retry State Rules](#3-skip-empty-error-and-retry-state-rules)
- [4. Completion, Offline, and Resume Rules](#4-completion-offline-and-resume-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. First-Value and Flow-Length Rules

- One explicit first value moment: the earliest action whose result is useful, named and measurable (for example the first entry saved).
- The shortest path serves that moment; target three screens or fewer and remove steps that do not serve it.
- Account creation, notifications, and unrelated permissions must not block the first value moment.
- Concrete failure mode: a multi-screen tour or sign-in wall before any value, with success measured as "finished the tour".

## 2. Permission Timing and Denial Rules

- Each permission is asked at point of need: at the moment its value is clear, with a one-line rationale tied to that action.
- Never front-load unrelated permissions at launch (camera, notifications, contacts, photo library) "just in case".
- Denied path specified per permission: dedicated denied state, "Open settings" fallback when the OS will not re-prompt, a manual alternative where possible, and no blank screen or loop.
- Distinguish temporary denial (re-ask in context later) from permanent denial (settings only); a later settings grant resumes at the blocked action.
- Concrete failure mode: denied camera permission renders a blank camera screen with no retry, alternative, or way forward.

## 3. Skip, Empty, Error, and Retry State Rules

- Optional skip: an explicit skip affordance on optional steps, landing on useful content (sample, empty state with a clear next action), never on a dead end.
- Empty state specified for zero-data first run: what the user sees and the single clear next action.
- Error/offline state specified: what failed, preserved input (draft, typed text, scan cursor), and a Retry that makes progress instead of looping.
- Loading/progress state where work is asynchronous, shown honestly (counts or indeterminate), not a fake percentage.
- Concrete failure mode: offline sign-in failure loops on Retry, loses typed input, and offers no way to create local content first.

## 4. Completion, Offline, and Resume Rules

- Completion signal defined explicitly and measurably (first entry persisted, first backup finished); dismissal or screen view alone is never success.
- Next action after completion stated (what the user does next, optional deferred prompts such as notifications after first save).
- Offline behavior specified: local-first value where possible, "Continue offline" style recovery, and deferred sync noted.
- Resumability: app kill, denial, or interruption mid-flow restores progress; a later permission grant returns to the blocked action.
- Verification scenarios named: temporary and permanent denial, offline/airplane mode, zero-data, kill during capture, later settings grant.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No first value moment; permission not at point of need; no denied-permission path; no skip; no empty state; no error/retry state; no completion signal; no offline/resume scenario; unresolved TBD/TODO/FIXME or UTF-8 BOM | Fail-closed: do not present the spec as ready; fix before handoff |
| WARN | Flow exceeds three screens without justification; permission rationale copy missing; progress shown as a fake percentage; deferred prompts (notifications) still asked before first save | Fix or justify in the spec before handoff |
| INFO | Analytics events unnamed; tone/copy polish pending; platform-specific permission copy to confirm with platform review | Track as noted follow-ups; do not block on them alone |

## 6. Edge Cases

- Temporary vs permanent denial -> re-ask in context for temporary; settings fallback and manual alternative for permanent.
- Later settings grant -> resume at the blocked action, not at the start of onboarding.
- Offline first run -> reach local value first; sign-in and sync deferred, input preserved.
- Zero-data account -> useful empty state with one clear next action, not a blank screen.
- Dismissal without value -> not completion; the signal fires only when the value persists.
- Lost session context -> re-read the brief and current decisions before continuing.
