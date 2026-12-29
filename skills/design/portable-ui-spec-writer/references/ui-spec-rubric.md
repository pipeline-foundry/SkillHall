# Portable UI Spec Rubric

## 1. Baseline and Token Extraction

- Reference baseline: state the reference artboard or viewport width in px, container max-width, horizontal padding, grid structure, and breakpoint thresholds (for example mobile < 768px, compact < 480px).
- Spacing and sizing tokens: give an explicit scale with px and rem equivalents, padding per component part, sibling gap, border radius, border width, and touch-target minimums (state whether the >= 44px touch guidance or >= 24px WCAG 2.2 SC 2.5.8 minimum applies).
- Root basis: state the rem conversion assumption explicitly (`1rem = 16px`) or record the design-system override; never leave px/rem conversion ambiguous.
- Typography tokens: font family role or system fallback stack, font size in px and rem, unitless line-height multiplier, numeric font weight, and letter spacing in em when non-zero.
- Color roles: name each surface, text, border, and state color with a concrete hex value or an explicitly tagged proposed token; never invent existing design-system token names.

## 2. Interactive State Matrix and Focus

- Every interactive component must have a complete state matrix covering default, hover, focus-visible, active/pressed, disabled, loading, error, and selected where applicable; explicitly mark a state not applicable instead of omitting it silently.
- Each state names exact background, text/icon, and border values, cursor behavior, and a non-color indicator (icon or text) for error and selected states.
- Focus ring: specify color, thickness in px, and offset in px, plus keyboard-entry behavior for focus-visible.
- Failure mode: a single "button styles" row without per-state values, or color-only error/selected cues.

## 3. Responsive, Overflow, and Localization

- Describe reflow rules per breakpoint: column stacking, full-width controls, order changes, and which regions may shrink; specify `min-width: 0` behavior for flex/grid text columns.
- Specify truncation rules explicitly: line-clamp count versus wrap versus ellipsis, and confirm the full accessible name remains available when visual text is truncated.
- Localization: require testing with at least 30% longer labels and RTL layout; forbid fixed heights that clip translated status text (flag `I18N_CLIP_RISK` when mockup geometry forces clipping).

## 4. Accessibility Semantics

- State intended role or native semantic element (button, link, dialog, tablist) and accessible name source (visible text versus aria-label).
- Map keyboard interaction (Tab/Shift+Tab, Enter/Space, Arrow keys, Escape) and state attributes (aria-expanded, aria-selected, aria-busy, aria-modal) plus focus management on overlay open and close.
- State contrast targets: >= 4.5:1 normal text and >= 3:1 large text or UI boundaries, marked for verifier audit; never claim WCAG conformance without an audit.
- Failure mode: div+role without keyboard or focus behavior, or an overlay without focus return.

## 5. Portability and Evidence Hygiene

- Deliverable is a vendor-neutral spec in Markdown token tables and prose rules; JSX, Vue, Svelte, SwiftUI, or other framework component code blocks are out of scope and blocked.
- Mark unconfirmed values with explicit status tags: `[ASSUMED]`, `[PROPOSED]`, `[UNVERIFIED-TOKEN]`, or `APPROX_FROM_SCREENSHOT`; include the confirmation owner or required source.
- Unresolved placeholders (TBD, TODO, FIXME, XXX, PLACEHOLDER) anywhere in the deliverable fail the gate; UTF-8 BOM is rejected.
- Failure mode: screenshot-estimated hexes presented as exact design-system tokens, or code smuggled into the handoff.

## 6. Severity Classes

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | UTF-8 BOM; unresolved TBD/TODO/FIXME/XXX/PLACEHOLDER; missing breakpoint baseline, spacing/typography tokens, rem basis, color roles, state matrix, focus ring, accessibility semantics, responsive reflow, overflow rules, or localization rules; framework component code block | Fail closed, exit code 1, spec not ready for handoff |
| WARN | Missing state marked not applicable; unstated not-applicable rationale; missing owner on a status-tagged assumption; contrast target stated without audit evidence | Resolve before implementation lock |
| INFO | Suggested token ordering or table formatting preferences | Non-blocking editorial note |

## 7. Anti-Patterns

- "Nice padding", "blue highlight", "rounded corners" without numbers.
- Fixed component height with hidden overflow and single-line clamp on status text that breaks under translation.
- Contrast claims without measured ratios; states shown only in prose with no per-state color values.
- Exact brand token names asserted from a compressed screenshot or memory without a token export.

## 8. Edge Cases

- Lossy screenshot only: tag approximate values `APPROX_FROM_SCREENSHOT` and request a design-token export before claiming exact tokens.
- Missing font metrics: specify a system fallback stack, relative scale, and wrapping risk note.
- Large component inventory: emit a shared base token table once, then component-level state sections.
- Missing interaction states in mockup: emit neutral defaults tagged `[ASSUMED]` and require designer sign-off.
- Lost session context: re-read supplied artifacts and the saved spec, then re-run the verifier before revising findings.
