---
name: portable-ui-spec-writer
description: "Translate an approved visual design or mockup into a vendor-neutral UI implementation specification with exact px/rem spacing and typography tokens, interactive state matrices, breakpoints, and accessibility semantics. Use when engineering teams using different stacks (React, SwiftUI, web components, Flutter, vanilla HTML) need one unambiguous UI contract without framework-specific code. Do not use for building production frontend code directly, restructuring page layout architecture from scratch, designing brand logos, or auditing live DOM/CSS contrast."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Portable UI Spec Writer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/verify_ui_spec.py` deterministic verifier, `references/ui-spec-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

A Figma link alone leaves developers guessing disabled opacity, focus rings, error spacing, and mobile wrapping. Write one stack-neutral contract specifying tokens, states, and behavior — and stop before code.

Use when teams need a portable, implementation-ready UI spec from approved mockups or design notes. Do not use for production frontend code generation, page layout architecture redesign, brand/logo design, or live site contrast audits.

## Inputs Expected

- Approved visual mockup description, annotated screenshot notes, or design token export with provenance status.
- Screen size context: reference artboard width in px, target breakpoints, device range.
- Interaction behaviors and data states (default, hover, focus-visible, active, disabled, loading, error, selected).
- Brand tokens or typography scale from the design system, with explicit status tags when estimated or assumed.

## Abstract Capability Contract

- `read_target` to inspect supplied mockups, token exports, briefs, and constraints.
- `propose_diff` to rewrite ambiguous visual notes ("some breathing room", "blue highlight") into exact token values.
- `write_artifact` to save the portable UI spec to a declared Markdown file.
- `run_verifier` to execute `scripts/verify_ui_spec.py` and record deterministic findings or pending checks.
- `verify_state` to confirm every number, tag, and token claim traces to a supplied artifact or is explicitly tagged.
- `emit_report` to deliver the structured spec matching the Output Contract below without framework code.

## Execution Protocol

1. Record the reference baseline and layout model: reference artboard width (for example 1440px desktop, 390px mobile), container max-width and horizontal padding in px and rem equivalents, grid columns and gutters, rem basis (`1rem = 16px` or stated override), and stack/row direction at each target breakpoint.
2. Extract spacing and sizing tokens on an explicit scale with px and rem values: padding per component part, sibling gap, border radius, border width, and touch-target minimums (state whether >= 44px guidance or >= 24px WCAG 2.2 SC 2.5.8 minimum applies; never claim WCAG conformance without audit).
3. Extract typography tokens: font family role or system fallback stack, font size in px and rem, unitless line-height multiplier, numeric font weight, and letter spacing in em when non-zero.
4. Build a complete interactive state matrix for every interactive component across default, hover, focus-visible, active/pressed, disabled, loading, error, and selected states; specify exact background/text/border hex or tagged tokens, focus ring color + thickness + offset, cursor behavior, and a non-color indicator for error/selected states.
5. Define responsive and overflow behavior: reflow thresholds in px, column stacking, full-width controls, `min-width: 0` shrink rules, truncation/line-clamp/wrap versus ellipsis with full accessible name preserved, and localization rules covering 30% text expansion and RTL.
6. Write the accessibility and semantics contract: role or native semantic element, accessible name source, keyboard interaction, aria state mapping, focus management on overlay open/close, and contrast targets >= 4.5:1 normal text and >= 3:1 large text/UI boundaries marked for verifier audit.
7. Separate spec parameters from implementation code: deliver token tables and behavior rules in vendor-neutral notation and token variable names only; no JSX, Vue, Svelte, SwiftUI, or other framework component code blocks.
8. Tag every material claim with explicit status labels (`[ASSUMED]`, `[PROPOSED]`, `[UNVERIFIED-TOKEN]`, `APPROX_FROM_SCREENSHOT`, `[ESCALATE]`, `[UNRESOLVED]`) and keep open confirmation items owned.

## Failure Modes / Anti-Patterns

- Placeholder prose such as "nice padding" or "blue highlight" without exact px/rem or hex values.
- Omitting the rem conversion basis or mixing px line-heights with scaled rem font sizes.
- State matrix missing states or color-only error/selected indicators; focus ring without color, thickness, and offset.
- Accessibility claims without role, accessible name, keyboard behavior, focus management, or marked contrast targets.
- Responsive rules without px thresholds, truncation without accessible-name preservation, or no localization/RTL test rule.
- Inventing existing design-system token names or asserting exact hexes from a lossy screenshot without status tags.
- Framework component code blocks (JSX/Vue/Svelte/SwiftUI) smuggled into the handoff; unresolved TBD/TODO/FIXME placeholders; UTF-8 BOM.

## Worked Example

Brief: "Turn the approved account settings modal mockup into a stack-neutral spec with exact tokens and states." Output: reference baseline 1440px desktop / 390px mobile, container max-width 720px, root 1rem = 16px, spacing scale 4px/0.25rem through 32px/2rem, typography table with system-ui stack and unitless line-height, state matrix covering default/hover/focus-visible/active/disabled/loading/error/selected, focus ring #1D4ED8 thickness 2px offset 2px, reflow below 768px and 480px, line-clamp 2 with ellipsis, 30% expansion and RTL rules, ARIA/keyboard mapping, contrast targets >= 4.5:1 and >= 3:1, and tagged assumptions.

Fixture check: given `fixtures/ui-spec-good.md` the verifier emits `RESULT: PASS`, exit code 0. Given `fixtures/ui-spec-bad.md` (draft placeholders, missing tokens/states/accessibility rules, embedded TSX component code) it emits `RESULT: FAIL` with blocker findings including `placeholder`, `missing-breakpoint-baseline`, `missing-interactive-states`, `missing-accessibility-semantics`, and `prohibited-implementation-code`, exit code 1.

## Output Contract

- Reference and Breakpoint table: artboard/viewport widths, container max-width/padding, rem basis, grid and reflow rules.
- Token tables: spacing/radius/border px + rem, typography px/rem/unitless line-height/weight, color roles with hex or tagged token status.
- Interactive State Matrix: components x applicable states with exact visual values, focus ring color/thickness/offset, and aria mapping.
- Responsive, overflow, localization, and accessibility semantics rules plus tagged assumptions/open confirmation list.
- Explicit status tags on every material claim (`[ASSUMED]`, `[PROPOSED]`, `[UNVERIFIED-TOKEN]`, `APPROX_FROM_SCREENSHOT`, `[UNRESOLVED]`) and zero framework code blocks.

## Verification Before Finishing

- Run `python scripts/verify_ui_spec.py <spec.md> --format text --dry-run` on the deliverable and confirm exit code 0 (UTF-8 no BOM, no TBD/TODO/FIXME placeholders, baseline, spacing/typography tokens, rem basis, color roles, full state matrix, focus ring, accessibility semantics, responsive reflow, overflow, localization, and no framework code blocks).
- Re-run with `python scripts/verify_ui_spec.py <spec.md> --format json` for a machine-readable finding list, and apply `references/ui-spec-rubric.md` severity guidance (BLOCKER/WARN/INFO).
- Confirm every path cited here exists on disk: `references/ui-spec-rubric.md`, `scripts/verify_ui_spec.py`, `fixtures/ui-spec-good.md`, `fixtures/ui-spec-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP / Escalate / Degraded Mode

STOP before generating frontend component code (React, HTML, SwiftUI, Vue, etc.) — deliver the spec only and hand off to implementation workflow.

ESCALATE to the design lead when the mockup implies layout conflicts that violate the spec (fixed heights clipping translated status text, sub-minimum touch targets, unreadable contrast) or when required interaction states are unspecified.

When halting on an unresolved blocker, emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <decision owner and choice>`.

STOP if required values cannot be sourced; never present an estimate as an exact design-system token.

**Degraded-mode fallback:**

- When color values are only approximate reads from compressed screenshots, tag them `APPROX_FROM_SCREENSHOT` and request a design token export; do not claim exact brand tokens.
- If font metrics are unavailable, specify a system fallback stack and relative scale ratio, flagging wrapping risk under localization.
- If mockup lacks critical interactive states, emit neutral defaults tagged `[ASSUMED]` and require designer sign-off.
- For large component inventories, emit a shared base token table once and component-level state sections.
- After context compaction or session resume, re-anchor by re-reading the supplied artifacts and saved spec, then re-run `scripts/verify_ui_spec.py` before revising findings.
