# Token Naming Rubric

## Table of Contents

- [1. Layer Taxonomy](#1-layer-taxonomy)
- [2. Naming Grammar](#2-naming-grammar)
- [3. Duplicates and Conflicts](#3-duplicates-and-conflicts)
- [4. Migration, Deprecation, and Alias Graph](#4-migration-deprecation-and-alias-graph)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Layer Taxonomy

- Primitive/global: raw value scales such as blue-600, space-16, and numeric radius steps. Numbers and palette names are legitimate here; components must not consume primitives directly as meaning.
- Semantic/role: theme-agnostic role names such as color-action-primary, color-text-on-action, and space-stack-md. Base-layer definitions reference a primitive with var(); they hold no hex or px literal of their own.
- Component: names scoped to one component such as button-primary-bg and card-padding, referencing a semantic token. A component name reused by unrelated components is overreach.
- Concrete failure modes: PRIMITIVE_LEAK_IN_SEMANTIC (space-16 used as a component gap), COMPONENT_TOKEN_OVERREACH, THEME_LEAK_IN_NAME (dark-bg-card), VALUE_LITERAL_IN_NAME (color-brand-500 as a semantic name).

## 2. Naming Grammar

- Lowercase kebab-case only for proposed definitions: no uppercase letters, underscores, or camelCase.
- Choose one segment order (for example category-role-property-state) and apply it to every category; mixed orders such as bg-hover-button beside button-bg-hover are drift, not style choice.
- One category prefix per category: color-, space-, radius-, motion-, elevation-, font-. Pick one abbreviation policy and ban the alternatives (bg versus background, clr versus color) across the whole export.
- State suffixes are explicit and consistent: -hover, -focus, -disabled, -active.
- Semantic and component names must not bake in current appearance: no raw color leaf (button-blue becomes button-primary-bg), no numeric value (color-brand-500), no theme word (dark-bg-card becomes color-surface-card), and no vendor name.
- A value change at the primitive layer must never falsify a semantic name; that is the test separating a legitimate primitive name from a value literal leaked into a semantic name.

## 3. Duplicates and Conflicts

- Same resolved value through different names can be legitimate when two distinct semantic roles share one primitive today and may diverge later (color-action-primary versus color-link).
- REDUNDANT_SEMANTIC_ALIAS: different names, same value, and the same meaning with no divergence rationale. Keep one canonical name and deprecated-alias the rest.
- SEMANTIC_CONFLICT: same concept, different values (color-error #EF4444 versus color-danger #DC2626, both used on form errors). Choosing a winner changes visuals, so it is VALUE_CHANGE_REVIEW with design sign-off, never a silent pure rename.
- SIZE_LABEL_VALUE_CONFLICT: one size word holding two values (spacing-large at 24px beside gap-large at 32px). Rebuild one unique size ladder and map each legacy name by its actual value, not its adjective.
- A semantic definition duplicating a primitive hex literal instead of referencing var(--blue-700) defeats theming; the theme layer stops updating it.
- Unresolved placeholder text anywhere in a publish-ready audit fails the publication gate.

## 4. Migration, Deprecation, and Alias Graph

- Every legacy token gets one mapping row: old token, canonical token, change type, deprecation note, and deprecated_by.
- PURE_ALIAS only when the canonical token resolves to the exact current value (zero visual delta). Any hex, px, or ms change for any consumer is VALUE_CHANGE_REVIEW.
- Never delete or silently rename a published token. Keep a deprecated alias (old name defined as var(--canonical)) until a verified consumer-reference count reaches zero.
- Staged rollout: introduce canonical tokens, migrate consumers, deprecate legacy names, and remove them only in a major version after zero-reference evidence. Unknown downstream consumers are marked [CONSUMERS-UNKNOWN] or [UNRESOLVED]; status stays deprecated, never removed.
- Alias graph flows one way: component to semantic to primitive to a concrete value. The acyclic check is mandatory; a CSS custom-property cycle computes to the guaranteed-invalid value and breaks var() consumers.
- Every var() reference in a proposed definition must resolve to a defined token; dangling alias chains and duplicate definitions with conflicting values are blockers.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing inventory, layer classification, convention, mapping, change-type separation, deprecation plan, or acyclic check; invalid proposed names (uppercase, underscore, theme leak, value literal in a semantic name, raw color leaf in a component name); breaking deletion; conflict merged as PURE_ALIAS; alias cycle or unresolved reference; duplicate definition with conflicting values; unresolved placeholders; UTF-8 BOM | Fail closed: do not publish the audit or apply any rename |
| WARN | Abbreviation or segment-order drift; redundant semantic alias with same meaning and value; component overreach; primitive consumed directly as semantics; size-label inconsistency with no conflicting deployed value | Fix and re-audit before sign-off |
| INFO | One primitive legitimately shared by distinct semantic roles; documented t-shirt size ladder; category-batch audit order for large exports | Record rationale; no gate impact |

## 6. Edge Cases

- Primitive numeric and palette names stay exempt from the value-literal and raw-color rules; the rules bind semantic and component layers.
- Theme values belong in the theme value layer overriding a semantic token per theme, never in the token name.
- Same semantic name used for different brand purposes by two teams: escalate to the design-system owner and split by role or context instead of silently merging values.
- Downstream consumer repositories unreachable: keep deprecated aliases, run a codemod or reference search where possible, and gate any removal date on evidence rather than a calendar guess.
- Mixed-format exports (CSS variables, JSON, SCSS): normalize into one token table and keep the source file path on every row.
- Lost session context: re-read the token inventory and current mapping table before changing any finding.
