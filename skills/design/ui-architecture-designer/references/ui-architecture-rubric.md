# UI Architecture Rubric

Severity classes: BLOCKER (fails the gate, exit 1), WARN (resolve or explicitly accept), INFO (track only).

## 1. Hierarchy and Above-the-Fold Rules

- BLOCKER: no stated primary user task or content priority order; a layout cannot be audited without it.
- BLOCKER: primary content (workspace, table, primary action) is not placed inside the initial viewport at declared breakpoints.
- BLOCKER: persistent chrome (header, banner, toolbar) consumes more than 25% of the smallest declared viewport height.
- WARN: chrome height stated without a measured pixel budget per breakpoint.
- Concrete failure mode: a 280px stacked sticky header on a 720px viewport hides the primary table.

## 2. Design Token Contract Rules

- BLOCKER: no token role table mapping role to light value, dark value, and usage rule.
- BLOCKER: raw hex, rgb, or named colors appear in component rules outside the token table (ad-hoc color bypass).
- BLOCKER: one token set serves both themes with no separate light and dark values.
- WARN: accent tokens applied to decoration rather than state (success, warning, danger, focus).
- WARN: monochrome scale has fewer than three ink tiers (primary, muted, border).
- Concrete failure mode: cards styled with neon hex and no theme tokens; no dark equivalent exists.

## 3. Responsive Grid and Table Ergonomics

- BLOCKER: no declared viewport targets; "responsive" without numeric breakpoints is untestable.
- BLOCKER: wide tables not contained; page-level horizontal overflow is required to reach columns.
- BLOCKER: column priority, wrapping, or truncation rules absent, so narrow viewports lose data silently.
- WARN: table wrapper scroll region lacks a visible affordance or sticky first column.
- WARN: keyboard reachability of row actions and filters unstated.
- Concrete failure mode: uncontained rows push the document wider than a 390px viewport.

## 4. Anti-Clutter and Control Placement

- WARN: pill soup — more than three adjacent status pills per row with no priority grouping.
- WARN: redundant nested card or border layers that add depth without information.
- WARN: duplicate action triggers rendered at equal visual weight in one region.
- WARN: destructive or rare actions placed at primary emphasis beside safe actions.
- INFO: decorative gradients or floating chrome that serve no task.
- Concrete failure mode: fourteen color-coded badges per row, each competing for attention.

## 5. Deliverable Integrity Rules

- BLOCKER: unresolved placeholders (TBD, TODO, FIXME, XXX, PLACEHOLDER) anywhere in the spec.
- BLOCKER: file is not valid UTF-8 or carries a byte-order mark.
- BLOCKER: no verification evidence section naming the check and its raw result.
- WARN: verification evidence cites a check without a command or observed exit status.
- Concrete failure mode: a report marked complete whose token table still reads TBD.

## 6. Edge Cases

- Viewport target missing and request silent: STOP and ask; never invent a breakpoint.
- Requested change removes a product feature to gain space: escalate; never silently cut scope.
- Source markup has no theme tokens at all: propose a minimal paired token stub; never overwrite unrelated component styles.
- Two rules conflict (dense table vs. padding budget): follow the primary user task and record the trade-off.
- Verification tooling unavailable: mark checks unverified locally and emit exact manual commands.
- After lost context: reload the spec and current decisions before editing.
