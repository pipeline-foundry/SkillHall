---
name: screen-reader-state-auditor
description: "Audit dynamic UI updates such as async toasts, streaming text, live regions, validation errors, loading states, and dialogs for screen-reader announcement timing, polite-versus-assertive choice, flooding, and focus preservation. Use when reviewing client-rendered UI code or an audit deliverable spec where asynchronous state changes, streaming output, validation messages, or dialogs must be announced to screen readers without flooding or losing focus. Do not use for static WCAG markup audits of headings, labels, and contrast (route to design/wcag-a11y-auditor), visual layout accessibility review (route to design/ux-accessibility-auditor), keyboard-only navigation architecture (route to design/keyboard-navigation-architect), or visual host-toast animation (route to code/host-feedback-animator)."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  category: "design"
  tags: "screen-reader,live-regions,aria-live,focus-recovery,dynamic-a11y"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Screen Reader State Auditor

Honest status: Layer-1 static contract with verifier-backed depth
(`scripts/audit_screen_reader_state.py` deterministic verifier,
`references/screen-reader-state-rubric.md` domain rubric, `fixtures/` oracle
suites). Empirical effectiveness is unmeasured; this revision carries no
empirical verification badge.

Screen readers only announce what the accessibility tree observes at the right
time; audit live-region role and atomicity, update timing, announcement
flooding, and focus recovery after DOM removal, not just static ARIA attributes.

## Inputs Expected

- UI component or page code handling async updates (toasts, validation,
  streaming, loading, dialogs) and rendered DOM snapshots or behavior notes
- Framework render timing details and async state transition sequences
- Screen-reader test notes if available (NVDA, JAWS, VoiceOver)
- Existing audit deliverable draft when reviewing or upgrading a report

## Abstract Capability Contract

- `read_target` to inspect the supplied source artifacts, briefs, or evidence within scope.
- `run_verifier` to execute `scripts/audit_screen_reader_state.py` and record deterministic findings or pending checks.
- `verify_state` to confirm every stated claim, tag, and numeric value traces to a supplied artifact locator before reporting.
- `emit_report` to deliver the structured audit matching the Output Contract below.

## Execution Protocol

1. Inventory Dynamic States: list every async state transition (loading,
   success toast, inline validation error, streaming text, progress, dialog
   open and close, item removal) and the element meant to announce it; mark
   unannounced states `[UNRESOLVED]`.
2. Check Live Region Existence and Semantics: verify a persistent live region
   exists in the DOM before content is injected because regions inserted
   together with text are often missed; check role status or alert, polite
   versus assertive, aria-atomic, and association of visible errors via
   aria-describedby; flag `MISSING_LIVE_REGION`, `INSERTED_WITH_TEXT`, or
   `WRONG_POLITENESS`.
3. Audit Update Timing and Flooding: check that message containers are cleared
   or reset between announcements so identical repeated messages re-announce,
   that streaming tokens are debounced or announced only on completion or
   milestones rather than every chunk, and that rapid toasts do not overwrite
   each other; flag `ANNOUNCEMENT_FLOODING`, `REPEAT_NOT_REANNOUNCED`, or
   `STREAM_NOISE`.
4. Audit Focus Preservation and Recovery: verify dialogs restore focus to the
   invoking control on close, removing or re-rendering the focused element
   moves focus to a sensible container or neighbor instead of document body,
   and async validation does not steal focus; flag `FOCUS_LOST_TO_BODY`,
   `FOCUS_NOT_RESTORED`, or `FOCUS_STOLEN`.
5. Check Loading and Busy States: verify aria-busy or an equivalent status is
   announced for long operations and cleared on completion or failure, and that
   disabled or skeleton states do not hide status text from assistive
   technology; flag `BUSY_NOT_ANNOUNCED`.
6. Write the Remediation Plan: for each finding specify the element, ARIA or
   live-region change, timing change, or focus-management handler; keep polite
   announcements for routine updates and reserve assertive for urgent errors;
   request a manual screen-reader spot check for timing-dependent behavior.
7. Emit the Audit Receipt: per-transition table with announcing element,
   politeness, timing, focus outcome, and status `PASS` / `FAIL` /
   `[UNRESOLVED]`; mark runtime announcement timing `[UNRESOLVED]` where no
   screen-reader test evidence exists.

## Failure Modes / Anti-Patterns

- Adding a live region together with its text, or relying on static markup
  with no persistent region (`MISSING_LIVE_REGION`, `INSERTED_WITH_TEXT`).
- Using assertive or role alert for routine toasts and streaming updates
  (`WRONG_POLITENESS`).
- Updating a polite region on every token chunk or letting rapid toasts
  overwrite each other (`STREAM_NOISE`, `ANNOUNCEMENT_FLOODING`).
- Repeating identical error text without clearing or resetting the region
  (`REPEAT_NOT_REANNOUNCED`).
- Removing a focused dialog or list row and dropping focus to body, failing to
  restore focus on dialog close, or stealing focus during validation
  (`FOCUS_LOST_TO_BODY`, `FOCUS_NOT_RESTORED`, `FOCUS_STOLEN`).
- Hiding spinner status from assistive technology with no aria-busy or status
  text (`BUSY_NOT_ANNOUNCED`), claiming timing is verified from static markup
  alone, or leaving `TBD` / `TODO` / `FIXME` placeholders.

## Worked Example

Raw brief: save success toast inserted with its text, streaming assistant output
updating a polite region per token, modal close removing the focused button,
and identical validation error shown twice without clearing.

Audit excerpt: persistent status region role=status with aria-live=polite and
aria-atomic=true exists before injection; assertive role=alert reserved for
urgent blocking errors. Streaming updates debounced to milestones or completion;
identical repeated messages re-announce after clearing the region. Dialog close
restores focus to the invoking control; focused row removal moves focus to the
next list item or labeled list container, never document body; async validation
does not steal focus. Long export sets aria-busy and announces loading start
and completion. Remediation plan lists the element, ARIA, timing, and focus
changes; runtime announcement timing remains `[UNRESOLVED]` until a manual
screen-reader spot check is evidenced.

Fixture check: given `fixtures/state-audit-good.md` the verifier emits
`RESULT: PASS`, exit code 0. Given `fixtures/state-audit-bad.md` (no
inventory, no live-region semantics, no focus or busy checks, placeholders) it
emits `RESULT: FAIL` with blockers, exit code 1.

## Output Contract

- Dynamic State Inventory (transition, trigger, announcing element, politeness, timing, focus outcome, status)
- Live region and ARIA findings (`MISSING_LIVE_REGION`, `INSERTED_WITH_TEXT`, `WRONG_POLITENESS`)
- Timing findings (`ANNOUNCEMENT_FLOODING`, `REPEAT_NOT_REANNOUNCED`, `STREAM_NOISE`, `BUSY_NOT_ANNOUNCED`)
- Focus findings (`FOCUS_LOST_TO_BODY`, `FOCUS_NOT_RESTORED`, `FOCUS_STOLEN`) and remediation plan
- Audit Receipt with `PASS` / `FAIL` / `[UNRESOLVED]` per transition
- Explicit status tags on every material claim (and `[UNRESOLVED]` where evidence is missing)

## Verification Before Finishing

- Run `python scripts/audit_screen_reader_state.py <audit.md> --format text --dry-run` on the deliverable and confirm exit code 0: inventory, live-region semantics and persistence, aria-atomic, politeness policy, flooding/streaming/repeat controls, focus recovery, busy state, remediation plan, audit receipt, runtime `[UNRESOLVED]` honesty, no placeholders, and no UTF-8 BOM.
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every cited path exists on disk: `scripts/audit_screen_reader_state.py`, `references/screen-reader-state-rubric.md`, `fixtures/state-audit-good.md`, `fixtures/state-audit-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP / Escalate / Degraded-Mode Fallback

STOP and flag `MISSING_LIVE_REGION` or `INSERTED_WITH_TEXT` when async
feedback is injected without a persistent live region. Never claim
screen-reader behavior is verified from static markup alone when timing
matters; mark unverified runtime behavior `[UNRESOLVED]` and request a
screen-reader spot check. Do not recommend aria-live assertive for routine or
streaming updates; reserve it for urgent errors. Do not hide or remove visible
status text in a way that removes it from visual users. When halting on an
unresolved blocker, emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <decision owner and choice>`.

**Degraded-mode fallback:** if only static markup is supplied without async
code, audit declared live regions and mark timing behavior `[UNRESOLVED]`. If
framework render timing is unknown, document assumptions and request a
screen-reader spot check. If visible error text association is absent, flag the
semantic gap and list the needed `aria-describedby` wiring. If an artifact or
test evidence is unavailable, state that evidence is pending rather than
inventing a result. After context compaction or session resume, re-anchor via
`read_target` on the active inputs and saved deliverable, then confirm state
with `verify_state` before changing findings.
