# Component Library API Rubric

## Table of Contents

- [1. Public API Surface](#1-public-api-surface)
- [2. Variants and State Semantics](#2-variants-and-state-semantics)
- [3. Accessibility, Visuals, and Compatibility](#3-accessibility-visuals-and-compatibility)
- [4. Severity Classes](#4-severity-classes)
- [5. Anti-Patterns](#5-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Public API Surface

- The contract states the exported props in a typed form and nothing more. Internal style props and DOM passthrough are not public surface unless documented.
- Props are typed. `any` on a public prop removes the compiler from the contract and every consumer becomes the first test.
- Renaming or removing a prop is a major change with a deprecation window; "the old names were ugly" is not a migration plan.
- Every deprecated prop keeps working for at least one minor release with a warning that names its replacement, plus a migration snippet or codemod.

## 2. Variants and State Semantics

- Appearance is a single closed enum (`variant: "primary" | "secondary"`), never a set of independent boolean flags. Three booleans already give eight combinations, most of them invalid and none of them tested.
- The allowed variant list is small enough that visual regression can cover it. A matrix of more than about a dozen cells needs a documented subset.
- The state matrix names every state a consumer can observe: default, hover, focus-visible, active, disabled, loading, error, empty. Each state states its behaviour, not just its colour.
- `loading` and `disabled` are distinct: loading blocks interaction during a request, disabled means the action is unavailable. Conflating them produces buttons that appear enabled while a request runs.

## 3. Accessibility, Visuals, and Compatibility

- Accessibility is a contract, not a follow-up: semantic element, ARIA attributes, keyboard keys handled (Enter, Space, Escape, arrows where relevant), focus-visible ring, and contrast ratio.
- Interactive components name concrete key handling. "Accessible" with no key list is unverifiable.
- Visual values come from design tokens; hardcoded hex or pixel values block theming and drift from the design system.
- Compatibility follows semantic versioning with a stated breaking-change policy, and CI enforces the API surface snapshot.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No props contract; untyped props; accessibility dismissed; breaking rename with no deprecation; no state semantics | Block the release; consumers will break |
| WARN | Boolean-flag variant explosion; variant matrix too large to test; missing visual or snapshot coverage; migration guide absent | Resolve before promoting the component as stable |
| INFO | Stories missing for a rare state; token file reference unstated; API surface snapshot absent | Track to closure |

## 5. Anti-Patterns

- `isLoading`/`isPrimary`/`isSmall` booleans instead of `variant` and `size` enums.
- `props: any` "for now", which becomes permanent.
- Accessibility deferred to a later release while the component ships to production.
- Renaming props in a minor release and calling it a cleanup.
- Colour values copied from a design file instead of referencing tokens.
- Placeholders (`TBD`, `TODO`, `FIXME`) in a published prop table.

## 6. Edge Cases

- Icon-only usage: an aria-label is mandatory; a test must fail when it is missing.
- Composition via slots or children: document which children are styled and which are passed through untouched.
- Form integration: report the disabled, invalid, and submitting states to the parent form, not only to the DOM.
- RTL and long labels: state the layout behaviour rather than leaving it to chance.
- Deprecation across a major version boundary: keep the old prop as a no-op alias for one release rather than removing it immediately.
