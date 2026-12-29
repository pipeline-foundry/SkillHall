# Keyboard Navigation Specification: desktop issue tracker

Tab order: global toolbar, then project tree, then issue grid, then detail pane, then status bar. One tab stop per region and per composite widget. Escape returns from the detail pane to the grid.
Composite widgets: the project tree and the issue grid use roving tabindex, with one tab stop each and the active item kept rendered and visible.
Arrow keys: arrow keys move focus inside the active composite widget (Left/Right/Up/Down), Home/End jump to the first/last item, and wrap rules are stated per widget. Arrow keys are not hijacked inside editable text fields.
Shortcut scopes: a scoped shortcut table lists each shortcut with its scope (global, grid, or dialog), modifier, and action.
Editable suppression: single-letter shortcuts are suppressed in editable fields; shortcuts are ignored while typing in a text input and requires a modifier chord there.
Dialog focus: a modal dialog traps focus with a focus trap while it is open; initial focus goes to the first field in the dialog.
Escape and restoration: Escape closes only the topmost dialog; on close, restore focus to the triggering control, or to the nearest logical target if the trigger was removed, never to the document body.
Dynamic focus: for dynamic changes (split, merge, delete, async load, virtualized removal), focus moves to the surviving logical target and the active row stays visible.
Test matrix: the keyboard-only test matrix covers tab order, roving tabindex and wrap, shortcut scopes, typing in editable fields, dialog Escape and cancel, and split/merge/delete focus movement.