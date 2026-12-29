# Screen Reader State Audit: Checkout and Assistant Panel

## Dynamic State Inventory

| Transition | Trigger | Announcing element | Politeness | Timing | Focus outcome | Status |
| --- | --- | --- | --- | --- | --- | --- |
| Save success toast | click Save | persistent live region role=status | polite | after insert | focus stays on Save | PASS |
| Validation error | submit | persistent status region + aria-describedby | polite | immediate | async validation does not steal focus | FAIL |
| Streaming assistant text | token chunk | persistent status region | polite | debounced milestones | focus stays in composer | PASS |
| Modal close | Escape or Close | focus restoration handler | n/a | after dialog removal | restore focus to invoking control | FAIL |
| Row deletion | click Delete | persistent status region | polite | after DOM update | focus moves to next list item | PASS |
| Long export | click Export | persistent status region + aria-busy | polite | start and completion | focus stays on Export | FAIL |

## Live Region Semantics

A persistent live region (role=status, aria-live=polite, aria-atomic=true) exists in the DOM before content is injected; no live region is inserted together with its text (`INSERTED_WITH_TEXT` / `MISSING_LIVE_REGION` when absent). Routine updates use polite announcements; assertive role=alert is reserved for urgent blocking errors only (`WRONG_POLITENESS` when assertive is used for routine toasts).

## Timing and Flooding

Streaming chunks are debounced and announced only at milestones or completion rather than every chunk to prevent announcement flooding (`STREAM_NOISE`, `ANNOUNCEMENT_FLOODING`). Rapid toasts queue instead of overwriting each other. Identical repeated messages re-announce after clearing and resetting the live region so the same text is spoken again (`REPEAT_NOT_REANNOUNCED` when not cleared).

## Focus Preservation and Recovery

When a dialog or modal closes, focus is restored to the invoking control (`FOCUS_NOT_RESTORED`, `FOCUS_LOST_TO_BODY`). When a focused row is removed from the DOM, focus moves after the update to a sensible neighbor, next item, previous item, or labeled list container rather than document body. Async validation and toast updates do not steal focus (`FOCUS_STOLEN` if focus moves unexpectedly).

## Loading and Busy States

Long-running operations set aria-busy=true on the affected region and expose a persistent status region announcing loading start and completion; aria-busy is cleared on success or failure (`BUSY_NOT_ANNOUNCED` when absent).

## Remediation Plan

1. Replace the transient error element with a persistent polite status region and wire aria-describedby to the invalid field.
2. Return focus to the invoking button when the dialog closes and move focus to the next list item after row removal.
3. Add aria-busy and start and completion status text to the export flow.
4. Request a manual screen-reader spot check (NVDA or VoiceOver) for timing-dependent behavior; runtime announcement timing remains [UNRESOLVED] until evidenced by that screen-reader spot check.

## Audit Receipt

| Transition | Result | Evidence |
| --- | --- | --- |
| Save success toast | PASS | persistent role=status region in DOM |
| Validation error | FAIL | error element recreated without live region |
| Streaming assistant text | PASS | debounce at milestones verified in code |
| Modal close | FAIL | no focus restoration handler |
| Row deletion | PASS | focus move scheduled after DOM update |
| Long export | FAIL | aria-busy missing during export |

Runtime announcement timing remains [UNRESOLVED] where no screen-reader test evidence exists.
