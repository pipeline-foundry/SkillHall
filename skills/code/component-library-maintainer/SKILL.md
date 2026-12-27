---
name: component-library-maintainer
description: "Maintain reusable public UI components by governing the props contract, closed variant enums, state semantics, accessibility and design-token contracts, deprecation, and consumer migration. Use when adding or changing a shared component contract and rolling it out safely. Do not use for brand styling, page-specific layout, choosing route rendering, or auditing application-level state ownership."
license: MIT
compatibility: "agentskills.io/v1; Python 3.10+ stdlib verifier, no network"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "component-api,variants,state-semantics,keyboard-contract,deprecation"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Component Library Maintainer

Define or audit a public component contract that consumers can depend on: typed props, closed variants, explicit states, an accessibility contract, token-bound visuals, and a deprecation path. Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- Current component implementation, exported prop types, and the published documentation page.
- Design tokens or theme source for colour, spacing, radius, and typography.
- Consumer inventory: which product surfaces use the component and how.
- Test coverage available: unit tests, Storybook stories, snapshot and visual regression runs.

## Abstract Capability Contract

- `read_target` to inspect the component contract, prop types, and stories.
- `run_verifier` to execute `scripts/audit_component_api.py` and record deterministic findings.
- `verify_state` to separate documented behaviour from implemented behaviour.
- `emit_report` to deliver the graded contract review and the minimal change set.

## Protocol

1. Enumerate the exported props and their types; flag anything untyped or undocumented as part of the public surface by accident.
2. Collapse boolean appearance flags into a single closed variant enum and a size enum; state the allowed values explicitly.
3. Write the state matrix: default, hover, focus-visible, active, disabled, loading, error, empty. State behavior per state, not only color.
4. Write the accessibility contract: semantic element, ARIA attributes, concrete keys handled, focus-visible ring, and contrast target.
5. Bind visual values to design tokens; list any hardcoded value as a defect.
6. State the compatibility policy (semver, breaking-change rule) and the deprecation window with a named replacement and migration snippet.
7. Confirm coverage: a story per documented variant and state, plus snapshot or visual regression in CI.
8. Run the verifier and grade every open item.

## Failure Modes / Anti-Patterns

- Independent boolean appearance flags producing an untestable cross product.
- Untyped props (`any`) presented as temporary.
- Accessibility declared out of scope while the component ships.
- Prop rename or removal in a minor release with no deprecation window.
- Loading conflated with disabled, so the button looks available during a request.
- Hardcoded hex colours or pixel spacing that bypass the token layer.
- Placeholders (`TBD`, `TODO`, `FIXME`) in a published prop table.

## Worked Example

Raw request: "Add a danger style to Button and rename `isPrimary` to `variant`."

Contract output: `variant: "primary" | "secondary" | "ghost" | "danger"` as a closed enum; `isPrimary` deprecated for one minor release with a development-mode warning naming `variant`, plus a codemod; state matrix extended with the danger variant in default, hover, focus-visible, disabled, and loading; danger contrast measured at 4.6:1 against the surface with the focus ring at 3.2:1; stories and visual regression snapshots added for the new variant; semver minor for the addition, major only when `isPrimary` is eventually removed.

Fixture check: `fixtures/component-api-good.md` passes with exit code 0. `fixtures/component-api-bad.md` fails with `missing-props-contract`, `untyped-props`, `a11y-dismissed`, `breaking-without-deprecation`, `boolean-variant-explosion`, `missing-state-semantics`, `missing-visual-contract`, and `missing-deprecation-policy` blockers, exit code 1.

## Output Contract

- Prop contract table: name, type, allowed values, default, and whether it is public.
- Variant and state matrix with behavior per cell.
- Accessibility contract: element, ARIA attributes, keys handled, focus ring, contrast ratio.
- Compatibility and deprecation plan with replacement names and migration steps.
- Graded findings (BLOCKER / WARN / INFO) tied to consumer impact.

## Verification Before Finishing

- Run `python scripts/audit_component_api.py fixtures/component-api-good.md --format text --dry-run` and confirm exit code 0.
- Run `python scripts/audit_component_api.py fixtures/component-api-bad.md --format json --dry-run` and confirm exit code 1 with the blocker list above.
- Confirm every documented variant has a story and a snapshot entry; list any gap.
- Confirm `references/component-api-rubric.md`, `fixtures/trigger-suite.json`, and `fixtures/eval-suite.json` exist before citing them.

## STOP / Escalate Rules

STOP and escalate when:

- The component is already consumed by more than one team and a breaking rename is requested without a compatibility window; that is a release decision, not an API edit.
- Accessibility acceptance criteria are absent and no design or accessibility owner is available to define them.
- A variant conflicts with the design system (the token set has no matching colour); do not invent a token.

Do not use this skill for page layout, brand styling, or route rendering decisions.

## Degraded-Mode Fallback

- If only screenshots are available, audit the visual and accessibility contract and mark every props claim as unverified.
- If the verifier cannot run, apply `references/component-api-rubric.md` manually and state that the deterministic gate did not execute.
- If only part of the consumer inventory is known, list unknown consumers as an explicit blast-radius gap.
- After lost session context, re-read the prop contract and open findings before continuing.
