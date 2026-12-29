# UI Architecture Spec - Catalog Workspace

## Hierarchy and viewport summary

- Primary task: find and act on catalog rows.
- The compact filter bar and primary table sit above the fold at every declared breakpoint.
- Viewport targets: 375px mobile, 768px tablet, 1280px desktop.

## Token and surface plan

| Token role | Light value | Dark value | Usage rule |
|---|---|---|---|
| --surface-base | #ffffff | #0f1115 | Page canvas |
| --ink-primary | #111827 | #f3f4f6 | Body text and table data |
| --accent-status | #15803d | #4ade80 | Semantic success state only |

No raw color values appear in component rules outside this table.

## Layout and control adjustments

| Area | Defect | Structural fix | Overflow / density check |
|---|---|---|---|
| Table wrapper | Wide table | Table contained in a local scroll wrapper with sticky first column | Page-level overflow contained inside the wrapper |
| Filter bar | Toolbar competes with content | Single compact row, sticky inside the wrapper only | No page-level overflow |

## Verification evidence

- Check: python scripts/audit_ui_architecture.py fixtures/ui-architecture-good.md --format text
- Result: exit code 0, blockers=0.
