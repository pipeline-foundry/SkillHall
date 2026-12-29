# Token Naming Audit - action and spacing tokens

## Token Inventory

This token inventory lists every in-scope token with its current value and consumers where known:

- Primitive layer tokens: --blue-600 (#2563EB), --blue-700 (#1D4ED8), --space-16 (16px), --radius-8 (8px).
- Semantic layer tokens: --color-action-bg, --color-action-bg-hover, --color-error, --color-danger, --space-layout-md, --color-surface-card.
- Component layer tokens: --button-blue, --button-primary-bg, --modal-body-gap.
- Legacy tokens under review: --dark-bg-card, --color-brand-500, --color-bg-hover-button, --spacing-large (24px), --gap-large (32px).

## Layer Classification

- Primitive: raw palette and numeric value scales. Numbers and palette names are legitimate only in this layer.
- Semantic: theme-agnostic role names that reference a primitive and carry no hex or px literal in the base layer.
- Component: names scoped to a single component that reference a semantic token.

## Naming Convention

Canonical convention: lowercase kebab-case names, one category prefix per category (color-, space-, radius-, motion-, elevation-, font-), segment order category-role-property-state, and state suffixes -hover, -focus, -disabled, and -active. Numeric values belong to primitive names only and never appear in semantic names.

## Findings

- PRIMITIVE_LEAK_IN_SEMANTIC: --space-16 is used directly as the semantic modal body gap instead of through a role alias.
- THEME_LEAK_IN_NAME: --dark-bg-card encodes a theme in a semantic name; theme values belong in the theme layer.
- VALUE_LITERAL_IN_NAME: --color-brand-500 encodes a numeric scale step in a semantic name.
- REDUNDANT_SEMANTIC_ALIAS: --button-blue and --color-action-bg resolve to the same value with the same action meaning.
- SEMANTIC_CONFLICT: --color-error is #EF4444 and --color-danger is #DC2626, and both are used on form field errors.
- This conflict pair is classified VALUE_CHANGE_REVIEW and requires design sign-off before any canonical winner is chosen.
- SIZE_LABEL_VALUE_CONFLICT: --spacing-large holds 24px while --gap-large holds 32px, so the size word large means two different values.
- Legacy token --color-bg-hover-button duplicates the --blue-700 hex value as a literal and uses reversed segment order.

## Migration Mapping

| Old token -> Canonical token | Change type | Deprecation note |
| --- | --- | --- |
| --button-blue -> --button-primary-bg | PURE_ALIAS | Keep --button-blue as a deprecated alias (deprecated_by --button-primary-bg) until consumer references reach zero. |
| --color-bg-hover-button -> --color-action-bg-hover | PURE_ALIAS | Keep the old name as a deprecated alias; the canonical token references var(--blue-700) at the same #1D4ED8 value. |
| --dark-bg-card -> --color-surface-card | PURE_ALIAS | Interim zero-change deprecated alias in the current theme; any light-theme value change is a separate VALUE_CHANGE_REVIEW step. |
| --color-danger -> --color-error | VALUE_CHANGE_REVIEW | Visual change from #DC2626 to #EF4444 requires design sign-off before the deprecated alias is introduced. |
| --spacing-large -> --space-layout-lg | PURE_ALIAS | Keep a deprecated alias; the value stays 24px on the rebuilt size ladder. |
| --gap-large -> --space-layout-xl | PURE_ALIAS | Keep a deprecated alias; the value stays 32px and the size ladder is unique. |

Deprecated alias definitions are retained in the export for every legacy name above. No published token disappears in this release.

## Canonical Definitions

    --blue-600: #2563EB;
    --blue-700: #1D4ED8;
    --space-16: 16px;
    --color-action-bg: var(--blue-600);
    --color-action-bg-hover: var(--blue-700);
    --space-layout-md: var(--space-16);
    --button-primary-bg: var(--color-action-bg);

## Alias Graph and Rollout

- Acyclic alias graph check: a cycle check confirms zero cycles. Aliases flow one way from component to semantic to primitive to a concrete value, and every var() reference above resolves to a defined token.
- Staged rollout: introduce the canonical tokens first, migrate consumers component by component, then deprecate the legacy names.
- Consumer reference counts are checked before any legacy name is retired. Unknown downstream consumers are marked [CONSUMERS-UNKNOWN], the legacy names stay deprecated, and removal is gated on a major version after a verified zero-reference count.
