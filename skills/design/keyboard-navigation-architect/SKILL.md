---
name: keyboard-navigation-architect
description: "Designs keyboard interaction for desktop-heavy applications: predictable tab order, scoped shortcuts, roving focus in composite widgets, dialog focus trap and restoration. Use when an existing desktop UI needs a keyboard flow design or focused revision across trees, grids, toolbars, panes and dialogs. Do not use for a full WCAG compliance audit, screen-reader certification, or mobile touch navigation."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Keyboard Navigation Architect

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_keyboard_navigation.py` deterministic verifier, `references/keyboard-navigation-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Specify a predictable keyboard model for desktop app regions, shortcuts, composite widgets and dialogs. Use when an existing desktop UI needs a keyboard flow design or focused revision across trees, grids, toolbars, panes and dialogs. Do not use for a full WCAG compliance audit, screen-reader certification, or mobile touch navigation.

## Inputs Expected

- Screen or component map and current focusable elements, per region and composite widget.
- Existing shortcut list and target OS/platform conventions.
- Dialog, pane, grid, split/merge and asynchronous behaviors, plus known focus bugs or user reports.
- Whether surfaces are virtualized, which item must stay rendered, and any editable fields.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_keyboard_navigation.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the tab order, roving-focus model, scoped shortcuts, dialog/restoration rules, dynamic-focus rules, and test matrix with evidence and next actions.

## Execution Protocol

1. Inventory focusable regions and composite widgets; decide one tab stop per composite and the arrow-key model.
2. Define the primary tab order across toolbar, navigation, content and detail regions, with Escape and back behavior per region.
3. Specify roving tabindex or active-descendant behavior, wrap rules, and what happens when items are virtualized or removed.
4. Design shortcut scopes, modifier choices, conflict handling, help overlay generation, and editable-field suppression.
5. Specify dialog initial focus, focus trap, topmost-layer Escape, and restoration to the trigger or nearest logical target (never the document body).
6. Define focus movement for dynamic changes such as split, merge, delete, and async load.
7. Produce a keyboard-only test matrix covering order, roving focus, shortcuts, editable typing, dialogs, dynamic focus, and conflicts.

## Failure Modes / Anti-Patterns

- One tab stop per grid cell, tree row, or toolbar button, instead of one stop per composite widget with roving focus.
- Arrow keys hijacked for pane resizing or scrolling instead of moving focus inside the owning composite widget.
- Single-letter shortcuts firing while typing in editable fields, or shadowing typed characters.
- Dialog without initial focus or a focus trap; Escape falling through to a global shortcut behind the dialog.
- Focus landing on the document body after dialog close, or lost after split, merge, delete, or virtualized removal.
- Leaving `TBD`/`TODO` placeholders, one tab stop per cell, or deferred dialog/dynamic rules in a spec presented as final.

## Worked Example

Raw brief: "Desktop issue tracker: left project tree, central virtualized issue grid with row actions, right detail pane. Dialogs lose focus on Escape, and a single-letter shortcut fires while typing comments."

Spec excerpt: Tab order: toolbar, project tree, issue grid, detail pane, status bar; one tab stop per region. Tree and grid use roving tabindex; arrow keys move inside the composite, Home/End jump, wrap stated. Scoped shortcuts by scope (global/grid/dialog); single-letter shortcuts suppressed in editable fields. Modal dialog: initial focus on first field, focus trap while open, Escape closes only the topmost dialog, restore focus to the triggering row or nearest logical target. Dynamic split/merge/delete/async/virtualized removal moves focus to the surviving target. Keyboard-only test matrix covers all of the above.

Fixture check: given `fixtures/navigation-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/navigation-bad.md` (tabbable toolbar buttons, paging keys moving panes, shortcuts firing while typing, TBD assignment, no dialog trap or restoration, no dynamic-focus rule, no test matrix) it emits `RESULT: FAIL` with `missing-tab-order`, `missing-roving-focus`, `missing-arrow-key-model`, `missing-shortcut-scopes`, `missing-editable-suppression`, `missing-dialog-focus-trap`, `missing-focus-restoration`, `missing-dynamic-focus`, `missing-test-matrix`, and `placeholder` blockers, exit code 1.

## Output Contract

- Tab order and roving-focus specification per region, including arrow-key, Home/End, and wrap rules for each composite widget.
- Scoped shortcut table with scope, modifier, action, editable-field suppression, and conflict/remapping rules.
- Dialog and dynamic-focus restoration rules: initial focus, focus trap, topmost-layer Escape, restoration target, and split/merge/delete/async behavior.
- Keyboard-only verification matrix covering order, shortcuts, dialogs, dynamic focus, virtualization, and conflicts.

## Verification Before Finishing

- Run `python scripts/audit_keyboard_navigation.py <spec.md> --format text --dry-run` on the draft spec and confirm exit code 0 (tab order, roving-focus and arrow-key models, shortcut scopes with editable suppression, dialog focus trap with restoration, dynamic-focus rule, and test matrix all present, no unresolved placeholders, no UTF-8 BOM).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_keyboard_navigation.py`, `references/keyboard-navigation-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/navigation-good.md`, `fixtures/navigation-bad.md`.

## Stop / Escalate / Degraded Mode

STOP and escalate if platform conventions are unstated and cannot be inferred from the supplied artifacts, if the focusable-element map is missing for an in-scope region, or if a dialog/composite behavior cannot be specified without inventing product behavior; state the assumed convention and mark it for confirmation instead of presenting it as settled. Do not expand into WCAG conformance review or screen-reader testing.

Stop when every in-scope widget has tab, arrow, shortcut, and dialog behavior specified, and the verifier passes on the final spec.

**Degraded mode:** if the UI map is partial, specify the named components and mark unlisted regions out of scope; if shortcuts are undocumented, inventory visible UI affordances and flag conflicts as provisional; if an artifact, test, or measurement is unavailable, state that evidence is pending and do not claim a live or empirical result. After lost session context, re-read the supplied source and current decisions before continuing.

## Gotchas

- A dialog that closes to the document body looks fine with a mouse; only the keyboard-only matrix catches it.
- "Provisionally tabbable" is not a model: every composite gets exactly one tab stop and a stated arrow-key owner.