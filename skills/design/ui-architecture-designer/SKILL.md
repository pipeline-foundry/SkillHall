---
name: ui-architecture-designer
description: Design and restructure web UI layout architecture, visual hierarchy, monochrome-plus-accent design token palettes, responsive grid and table ergonomics, control placement, and anti-clutter discipline. Use when organizing page chrome, placing primary content above the fold, fixing sticky header bloat, eliminating pill soup or horizontal overflow, or defining light and dark theme token contracts. Do not use for backend API design, copywriting, or writing brand legal guidelines.
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# UI Architecture Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_ui_architecture.py` deterministic verifier, `references/ui-architecture-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Structure web interfaces for clarity, low cognitive load, and resilient responsiveness across viewports and themes. Keep primary content above the fold, preserve strict token discipline, and eliminate decorative clutter.

## Inputs Expected

- Target screens, routes, templates, or stylesheet paths in scope.
- Primary user task and content priority order (above-the-fold versus secondary).
- Numeric viewport targets (mobile, tablet, desktop) and supported theme modes.
- Existing design tokens, component primitives, and layout constraints.

## Abstract Capability Contract

- `read_target` to inspect supplied markup, grid rules, and token definitions.
- `run_verifier` to execute `scripts/audit_ui_architecture.py` and record deterministic findings.
- `verify_state` to assert zero page-level overflow, valid token references, and intact semantics.
- `emit_report` to deliver the UI architecture report.

## Protocol

1. State the primary user task, content priority order, and numeric viewport targets before proposing any layout change; treat an unstated breakpoint as a question, not a default.
2. Enforce above-the-fold discipline: keep the core workspace, table, or primary action inside the initial viewport and cap persistent chrome so it never crowds primary content.
3. Define the token contract as a role table with light value, dark value, and one usage rule per role; reserve accent tokens for meaningful state only and forbid ad-hoc hex in component rules.
4. Specify grid and table ergonomics: explicit column priorities, wrapping or truncation rules, and horizontal scroll containment inside a table wrapper rather than at page level.
5. Remove anti-clutter defects: pill soup, redundant nested borders or cards, decorative gradients, and duplicate actions competing at equal weight.
6. Place controls by hierarchy: primary actions consistent, filters adjacent to the content they affect, destructive or rare actions demoted behind clear affordances.
7. Run the verifier and record the raw command with its exit result as verification evidence.

## Failure Modes / Anti-Patterns

- No stated primary task or viewport targets, leaving "responsive" untestable and every layout decision unfalsifiable.
- Persistent chrome exceeding a quarter of the smallest viewport height, pushing primary content below the fold.
- Token bypass: hardcoded hex, rgb, or named colors in component rules, or a single token set claiming to serve both themes.
- Uncontained tables that force page-level horizontal overflow to reach columns.
- Pill soup, nested card clutter, and duplicate primary-weight actions competing within one region.
- Shipping a spec with `TBD`/`TODO` placeholders, a UTF-8 BOM, or no verification evidence.

## Worked Example

Raw brief: "Audit the catalog page; the table overflows on mobile, there are 14 status pills per row, and the header is 280px tall."

Report excerpt:

- Hierarchy: the filter bar and primary table sit above the fold at 375px, 768px, and 1280px.
- Tokens: three roles, each with paired light and dark values.
- Layout: the table moves into a local scroll wrapper with a sticky first column, page-level overflow is eliminated, and 280px of stacked chrome collapses into one compact row.
- Verification: the audit exits 0 on the good fixture.

Fixture check: given `fixtures/ui-architecture-good.md` the audit emits `RESULT: PASS` and exits 0. Given `fixtures/ui-architecture-bad.md` (ad-hoc neon hex, 14 pills per row, unconstrained rows, `TBD` viewport, no above-the-fold statement) it emits `RESULT: FAIL` with `ad-hoc-color`, `placeholder`, `missing-primary-hierarchy`, `missing-token-contract`, `missing-viewport-targets`, and `uncontained-page-overflow` blockers, exit 1.

## Output Contract

```markdown
## UI architecture report

### Hierarchy and viewport summary
- Primary above-the-fold content and numeric breakpoints

### Token and surface plan
| Token role | Light value | Dark value | Usage rule |
|---|---|---|---|

### Layout and control adjustments
| Area | Defect / anti-pattern | Structural fix | Overflow / density check |
|---|---|---|---|

### Verification evidence
- Check: raw command and exit result

### Escalations and risks
- `[ESCALATE]` or `[UNCERTAIN]` items, or `none`

### Next step
- one concrete action
```

## Verification Before Finishing

- Run `python scripts/audit_ui_architecture.py <spec.md> --format text --dry-run` and confirm exit code 0: above-the-fold statement present, at least three token roles with paired light and dark values, at least two numeric viewport targets, overflow contained, no ad-hoc colors, no placeholders.
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_ui_architecture.py`, `references/ui-architecture-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP / Escalate

STOP if the primary user task, content priority order, or viewport targets are missing or ambiguous, and ask rather than inventing a breakpoint.

STOP if the requested change keeps persistent chrome that hides primary content above the fold, relies on page-level horizontal overflow, or uses ad-hoc colors outside the declared token contract.

ESCALATE if resolving density conflicts requires dropping product features or reworking core navigation: `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <refs> | REQUIRED_DECISION: <text>`.

State the rule and the evidence when declining a layout request; never silently rescope.

## Degraded-Mode Fallback

- No browser or visual regression tooling: audit computed spacing, chrome height, and overflow rules statically, mark checks `[UNVERIFIED-LOCAL-RUN]`, and emit exact manual verification commands.
- Narrow output surface: emit tagged lines `AREA: <id> | DEFECT: <type> | FIX: <change> | CHECK: <status>`.
- No existing theme tokens: propose a minimal paired token stub without overwriting unrelated component styles.
- After lost context: re-read the spec and current decisions before editing anything.

## Gotchas

- A token table alone is not a contract; every hex value must live in a role row, or the verifier reports `ad-hoc-color`.
- Reducing overflow by shrinking the viewport target moves the defect rather than containing it; contain it in the wrapper.
- Report structure is a graded artifact: keep the exact section headings from the Output Contract.
