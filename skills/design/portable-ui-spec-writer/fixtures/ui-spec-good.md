# UI Spec: Account Settings Modal and Primary Button

Status: [PROPOSED] token names pending design-system token export sign-off.

## Reference Baseline and Breakpoints

- Reference artboard width: 1440px desktop; mobile reference width 390px.
- Container max-width: 720px; horizontal padding 24px (1.5rem).
- Root base: 1rem = 16px.
- Breakpoints: mobile < 768px, compact < 480px; stack columns below 768px and reflow the action row below 480px.

## Spacing and Sizing Tokens

| Token | Role | px | rem |
| :--- | :--- | :--- | :--- |
| --space-1 | Icon-to-label gap, compact stack gap | 4px | 0.25rem |
| --space-2 | Field inner padding, sibling gap | 8px | 0.5rem |
| --space-3 | Modal body padding | 16px | 1rem |
| --space-4 | Section gap | 24px | 1.5rem |
| --space-5 | Desktop modal padding | 32px | 2rem |

Radius: 8px (0.5rem); border width: 1px; touch target >= 44px with >= 24px minimum per WCAG 2.2 SC 2.5.8.

## Typography Tokens

| Role | Font family | font-size | rem | line-height | font-weight |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Body | system-ui, sans-serif | 16px (font-size) | 1rem | line-height: 1.5 | font-weight: 400 |
| Label | system-ui, sans-serif | 14px | 0.875rem | line-height: 1.4 | font-weight: 500 |
| Heading | system-ui, sans-serif | 20px | 1.25rem | line-height: 1.25 | font-weight: 600 |

Typography heading scale has letter-spacing 0em to 0.02em on headings.

## Color Roles and Interactive State Matrix

Color roles: surface background #FFFFFF, primary background #1D4ED8, text #111827, border #D1D5DB, error #B91C1C, disabled background #E5E7EB.

Interactive state matrix for primary button and modal fields:

| State | Background | Text | Border | Non-color indicator |
| :--- | :--- | :--- | :--- | :--- |
| default | #1D4ED8 | #FFFFFF | #1D4ED8 | label text |
| hover | #1E40AF | #FFFFFF | #1E40AF | label text |
| focus-visible | #1D4ED8 | #FFFFFF | #1D4ED8 | focus ring + label |
| active/pressed | #1E3A8A | #FFFFFF | #1E3A8A | pressed label |
| disabled | #E5E7EB | #6B7280 | #E5E7EB | disabled label text |
| loading | #1D4ED8 | #FFFFFF | #1D4ED8 | spinner + aria-busy |
| error | #B91C1C | #FFFFFF | #B91C1C | error icon + message |
| selected | #DBEAFE | #111827 | #1D4ED8 | check icon + aria-selected |

Focus ring: color #1D4ED8, thickness 2px, offset 2px.

## Responsive, Overflow, and Localization

- Reflow: below 768px stack form columns; below 480px actions become full width; text columns use min-width: 0 in flex rows.
- Truncation: labels use line-clamp 2 with ellipsis; prefer wrapping with overflow-wrap: break-word; preserve full accessible name on every truncated control.
- Localization: test 30% longer labels and RTL layout; container height auto with min-height so translated status text is never clipped.

## Accessibility and Semantics

- Native button and dialog roles; dialog uses role="dialog" aria-modal="true".
- Accessible name comes from visible label text; icon-only dismiss uses aria-label="Close dialog".
- Keyboard: Tab and Shift+Tab move focus, Enter or Space activates buttons, Escape closes the dialog; focus moves to the first field on open and returns to the trigger on close.
- State mapping: aria-expanded on disclosure controls, aria-selected on tabs, aria-busy during loading.
- Contrast targets: >= 4.5:1 for normal text and >= 3:1 for large text and UI boundaries, marked for verifier audit.

## Assumptions and Evidence

- [ASSUMED] Dialog focus return pattern; designer sign-off required before implementation lock.
- [UNVERIFIED-TOKEN] Token names map to proposed values pending design-system token export.
