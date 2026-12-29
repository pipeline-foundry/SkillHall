# Keyboard Navigation Rubric

## Table of Contents

- [1. Tab Order Rules](#1-tab-order-rules)
- [2. Composite Widget and Arrow-Key Rules](#2-composite-widget-and-arrow-key-rules)
- [3. Shortcut Scope and Editable-Suppression Rules](#3-shortcut-scope-and-editable-suppression-rules)
- [4. Dialog, Escape, and Focus-Restoration Rules](#4-dialog-escape-and-focus-restoration-rules)
- [5. Dynamic Focus and Test-Matrix Rules](#5-dynamic-focus-and-test-matrix-rules)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. Tab Order Rules

- Primary tab order is stated region by region (toolbar, navigation, content, detail, status) and follows logical/visual order.
- One tab stop per composite widget or region; never one tab stop per grid cell, tree row, or toolbar button.
- Escape and back behavior are stated per region, and the topmost layer wins before any global shortcut runs.
- Concrete failure mode: tab order silently follows source/DOM order after a layout change, so split panes reorder focus unpredictably.
- Anti-pattern: every cell or row is tabbable while arrow keys are also specified for the same widget.

## 2. Composite Widget and Arrow-Key Rules

- Each composite widget (tree, grid, toolbar, splitter, listbox) names one model: roving tabindex or active-descendant.
- Arrow keys move within the composite; Home/End and wrap/no-wrap rules are stated; activation keys (Enter/Space) are stated.
- The active item stays rendered and visible under virtualization; removal of the active item has a stated fallback target.
- Concrete failure mode: arrow keys resize panes or scroll the page instead of moving focus inside the widget that owns focus.
- Anti-pattern: `tabindex="0"` on every item in a composite, forcing dozens of Tab stops through one widget.

## 3. Shortcut Scope and Editable-Suppression Rules

- Every shortcut is listed with its scope (global, region/grid, dialog, widget), modifier, and action in one table.
- Shortcuts are suppressed or ignored in editable fields (text inputs, textareas, contenteditable); there, a modifier chord or scoped command is required.
- Single-letter shortcuts never fire while the user is typing; multi-key sequences cannot be shadowed by typing the same letters.
- Conflicts are detected before save when remapping is offered; the help overlay is generated from the same shortcut map, not a duplicate list.
- Concrete failure mode: typing "n" or "k" in a comment field triggers navigation or opens a palette.
- Anti-pattern: hijacking arrow keys, Space, or Enter inside editable text fields for pane or grid actions.

## 4. Dialog, Escape, and Focus-Restoration Rules

- A dialog names its initial focus target and traps focus inside the modal while it is the topmost layer.
- Escape closes only the topmost dialog/popover, then restores focus; it never falls through to a global shortcut behind the dialog.
- On close, focus is restored to the triggering control; if that control is gone, focus moves to the nearest logical target, never the document body.
- Non-modal popovers state whether Tab leaves them, and where focus lands when they close.
- Concrete failure mode: after Escape, focus lands on the document body and Tab restarts at browser chrome.
- Anti-pattern: saving no trigger element, so restoration is guessed from whatever happens to be focused at close time.

## 5. Dynamic Focus and Test-Matrix Rules

- Focus movement is specified for dynamic changes: split, merge, delete, async load, and virtualized removal.
- The surviving-or-nearest logical target is named for each dynamic case; focus never moves to a removed or hidden element.
- A keyboard-only test matrix covers tab order, roving focus and wrap, shortcut scopes, editable suppression, dialog trap/Escape/restoration, and dynamic split/merge/delete.
- `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` anywhere in the spec: the spec fails verification.
- Concrete failure mode: focus is lost after splitting a pane or deleting the focused row, with no stated destination.
- Anti-pattern: testing with a mouse, or only happy-path Tab, and claiming keyboard support.

## 6. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing tab order, roving-focus model, arrow-key model, shortcut scopes, editable suppression, dialog focus trap, focus restoration, dynamic-focus rule, or test matrix; unresolved placeholders; UTF-8 BOM | Fail-closed: verifier exits 1, spec is not shippable |
| WARN | Help overlay not generated from the shortcut map; remapping conflict check unstated; wrap rules unstated for one widget; platform convention assumed without confirmation | Fix before ship; state the assumption explicitly if deferred |
| INFO | Naming of regions, shortcut mnemonic rationale, or future remapping ideas | Track, do not block |

## 7. Edge Cases

- Trigger removed while its dialog is open: restore to the nearest logical target (row, pane header, region), never the document body.
- Virtualized grid with 1,000 rows: keep the active row in the DOM and scrolled into view after arrow navigation.
- Shortcut pressed while typing in an editable field: suppress it; the typed character goes to the field.
- Nested dialogs or popovers: Escape closes only the topmost layer and restores focus one level at a time.
- Split/merge/delete of the focused pane: move focus to the new pane header or the surviving pane, per the stated rule.
- Lost session context: re-read the supplied spec and current decisions before continuing.