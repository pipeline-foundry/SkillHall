# Button Component Contract

## Public props contract

```ts
interface ButtonProps {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
  disabled?: boolean;
  loading?: boolean;
  fullWidth?: boolean;
  onPress: (event: PressEvent) => void;
  children: React.ReactNode;
}
```

The public API surface is these eight props. Nothing else is exported; internal styles are not public.

## Allowed variants: primary, secondary, ghost, danger, sm, md, lg

Variant is a single closed enum, not a set of boolean flags, so the test matrix stays four appearances times three sizes.

## State matrix

| State | Semantics |
| :--- | :--- |
| default | enabled, focusable, announces its label |
| hover | token-driven background change, no layout shift |
| focus-visible | 2px offset ring using the focus token |
| disabled | not focusable, no press event, aria-disabled=true |
| loading | disabled during the request, spinner replaces the icon, label unchanged |
| error | renders an inline error slot, keeps the label |

## Accessibility contract

Rendered as a native `<button>`, so Enter and Space activate it. Escape does not apply. Focus ring is visible at 3:1 contrast minimum against the surface. `aria-disabled` mirrors disabled state, aria-busy is set while loading, and every icon-only usage requires an aria-label. Keyboard activation is verified in a test with the keyboard only. WCAG 2.2 AA contrast for label and focus indicator.

## Visual contract

Colors, radii, spacing, and typography come from design token references only: no hardcoded hex values, no magic pixel numbers. Height is driven by the space scale, so theming changes propagate without component edits. Visual regression snapshots exist for every variant and size.

## Compatibility policy

Semantic versioning applies: adding an optional prop is minor, renaming or removing a prop is major, and any major change requires a deprecation window of at least one minor release with a runtime warning in development builds.

## Deprecation and migration

Deprecated props keep working for one minor release and emit a console warning naming the replacement. The migration guide lists the before and after snippet per deprecated prop, and an automated codemod rewrites the simple cases.

## Visual coverage

Storybook stories exist for every variant, size, and state combination that the matrix declares. Snapshot and visual regression tests run in CI on both themes.
