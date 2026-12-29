# Screen Reader State Audit Rubric

## Table of Contents

- [1. Dynamic State Inventory](#1-dynamic-state-inventory)
- [2. Live Region Semantics](#2-live-region-semantics)
- [3. Timing and Flooding](#3-timing-and-flooding)
- [4. Focus Preservation and Recovery](#4-focus-preservation-and-recovery)
- [5. Busy and Loading States](#5-busy-and-loading-states)
- [6. Remediation, Receipt, and Evidence](#6-remediation-receipt-and-evidence)
- [7. Severity Classes](#7-severity-classes)
- [8. Anti-Patterns and Edge Cases](#8-anti-patterns-and-edge-cases)

## 1. Dynamic State Inventory

- Inventory every async transition (loading, success toast, inline validation
  error, streaming text, progress, dialog open and close, item removal).
- Record trigger, announcing element, politeness, timing, focus outcome, and
  `PASS` / `FAIL` / `[UNRESOLVED]` status per transition.
- Concrete failure mode: async feedback paths exist with no inventory, so a
  state is silently unannounced.

## 2. Live Region Semantics

- Require a persistent live region already in the DOM before text is injected;
  inserting a region together with its text is often missed
  (`INSERTED_WITH_TEXT`, `MISSING_LIVE_REGION`).
- Name the semantics: `role=status` or `role=alert`, `aria-live`,
  `aria-atomic`; connect visible errors with `aria-describedby`.
- Polite is the default for routine updates; assertive or `role=alert` is
  reserved for urgent blocking errors (`WRONG_POLITENESS`).
- Concrete failure mode: a toast div appended with its text, or assertive used
  for routine updates.

## 3. Timing and Flooding

- Clear, reset, or toggle a live region between identical repeated messages so
  the same text re-announces (`REPEAT_NOT_REANNOUNCED`).
- Debounce streaming token updates and announce only at milestones or
  completion, not every chunk (`STREAM_NOISE`).
- Queue or coalesce rapid toasts so they do not overwrite each other or flood
  speech (`ANNOUNCEMENT_FLOODING`).
- Concrete failure mode: a polite live region rewritten on every chunk and
  duplicate error text never cleared.

## 4. Focus Preservation and Recovery

- Dialogs restore focus to the invoking control on close
  (`FOCUS_NOT_RESTORED`); focus must not fall to `document.body`
  (`FOCUS_LOST_TO_BODY`).
- On row deletion, move focus after the DOM update to a neighbor, next or
  previous item, or labeled list container, never a detached node.
- Async validation and announcements must not steal focus (`FOCUS_STOLEN`).
- Concrete failure mode: modal unmount leaves focus on body, or re-render drops
  focus mid-request.

## 5. Busy and Loading States

- Long operations expose `aria-busy` and persistent status text announcing loading start and completion, cleared on success or failure (`BUSY_NOT_ANNOUNCED`).
- Spinners or skeletons must not hide status text from the accessibility tree.
- Concrete failure mode: spinner replaces button text with no `aria-busy`,
  `role=status`, or status text.

## 6. Remediation, Receipt, and Evidence

- Provide a remediation plan per finding: element, ARIA or live-region change,
  timing change, and focus handler.
- Emit an audit receipt with per-transition status and evidence, using
  `PASS` / `FAIL` / `[UNRESOLVED]`.
- Static markup cannot prove runtime announcement timing: mark unverified
  runtime behavior `[UNRESOLVED]` and request a manual screen-reader spot
  check (for example NVDA or VoiceOver).
- Concrete failure mode: claiming timing is verified from static markup alone,
  or shipping `TBD` / `TODO` / `FIXME` placeholders or a UTF-8 BOM.

## 7. Severity Classes

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing inventory, live-region semantics or persistence, politeness policy, flooding or repeat controls, focus recovery, busy state, remediation plan, receipt, runtime `[UNRESOLVED]` honesty, or manual screen-reader request; unresolved `TBD`/`TODO`/`FIXME`; UTF-8 BOM | Fail-closed: verifier exits 1 |
| WARN | Missing per-transition evidence locator, queue detail, or remediation owner | Resolve before delivery |
| INFO | Suggested status wording or manual test script | Optional improvement |

## 8. Anti-Patterns and Edge Cases

- Anti-patterns: assertive for routine updates, live region inserted with text, per-token announcements, no clearing for repeated errors, focus dropped to body, focus stolen by validation.
- Static-markup-only input: audit declared live regions and mark timing `[UNRESOLVED]`.
- Unknown framework render timing: document the assumption and request a manual screen-reader spot check instead of guessing.
- Visible association missing: flag the gap and specify `aria-describedby` wiring.
- Lost session context: re-read the audit draft and decisions before editing findings.
