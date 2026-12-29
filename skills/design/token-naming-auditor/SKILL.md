---
name: token-naming-auditor
description: "Audits design-system token inventories (color, spacing, radius, motion, elevation, typography) for primitive, semantic, and component layer leaks, inconsistent naming grammar, duplicate or conflicting semantic aliases, theme leaks, and breaking rename plans, proposing canonical role aliases with PURE_ALIAS versus VALUE_CHANGE_REVIEW migration mapping. Use when a token export mixes raw names such as blue-500 with semantic roles and component names such as button-blue, or a rename broke consumers. Do not use for designing new color ramps from scratch (route to design/web-color-architect), maintaining component prop APIs (route to code/component-library-maintainer), or drawing logo vectors."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Token Naming Auditor

Honest status: Layer-1 static contract with verifier-backed depth (scripts/audit_token_names.py deterministic verifier, references/token-naming-rubric.md domain rubric, fixtures/ oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Tokens are a public naming API. A raw palette name says how something looks today; a semantic role name says what it means tomorrow. Audit the naming layers, map every legacy name to a canonical role alias, and keep published consumers working through a deprecated-alias migration instead of a breaking rename.

## Inputs Expected

- Token inventory export: token names, current values (hex, px, or ms), layer if known, and component or theme consumers if known.
- Intended taxonomy layers or house naming-convention rules for the design system.
- Component and theme contexts: light and dark themes, brand variants, deprecated tokens, and any consumer repositories that can be searched.

## Abstract Capability Contract

- read_target to inspect the supplied token export, brief, and binding naming constraints.
- run_verifier to execute scripts/audit_token_names.py and record deterministic findings or pending checks.
- verify_state to confirm every proposed alias resolves to an explicit value and every value-changing merge is separated from a pure rename.
- emit_report to deliver the layer inventory, grammar findings, conflict table, migration mapping, and staged rollout matching the Output Contract below.

## Execution Protocol

1. Classify every token into its naming layer: Primitive/global (raw palette or number scales such as blue-500 and space-16), Semantic/role (meaning-based names such as color-action-primary and space-stack-md), or Component (scoped names such as button-primary-bg). Flag PRIMITIVE_LEAK_IN_SEMANTIC, COMPONENT_TOKEN_OVERREACH, and THEME_LEAK_IN_NAME where a layer rule is violated.
2. Audit naming grammar consistency: lowercase kebab-case, one chosen segment order such as category-role-property-state, and one category prefix per category (color-, space-, radius-, motion-, elevation-, font-). Flag abbreviation drift such as bg versus background or clr versus color, mixed word order, and value literals baked into semantic names.
3. Find duplicates and conflicts by resolved value: distinguish one primitive legitimately referenced by distinct semantic roles from REDUNDANT_SEMANTIC_ALIAS (same meaning, same value) and SEMANTIC_CONFLICT (same concept, different values, for example color-error #EF4444 versus color-danger #DC2626 both used on form errors). Flag SIZE_LABEL_VALUE_CONFLICT when one size word such as large holds two values such as 24px and 32px.
4. Propose canonical aliases in one house grammar: semantic names carry role meaning, component names carry component plus role or property, and no current appearance (raw color leaf, numeric value, theme, or vendor name) is baked into a semantic or component name. Semantic base-layer definitions reference primitives with var() instead of duplicating a hex literal.
5. Build a migration mapping table with one row per legacy token: old token, canonical token, change type (PURE_ALIAS only when the canonical token resolves to the exact current value, otherwise VALUE_CHANGE_REVIEW), and a deprecation note. Keep every legacy name working as a deprecated alias pointing at its canonical token.
6. Verify the alias graph is acyclic and fully resolved: aliases flow one way from component to semantic to primitive to a concrete value. A CSS custom-property cycle computes to the guaranteed-invalid value and breaks var() consumers, so cycles and dangling references are blockers, and value-changing merges need explicit design sign-off rather than a silent rename.
7. Stage the rollout (introduce canonical tokens, migrate consumers, then deprecate legacy names) and record consumer evidence per token. Where downstream consumers cannot be searched, mark the evidence unresolved and keep the deprecated alias until a verified zero-reference count and a major version gate allow removal.

## Failure Modes / Anti-Patterns

- Deleting or silently renaming a published token without a deprecated alias, breaking every downstream theme and component that references it.
- Merging a SEMANTIC_CONFLICT pair (different hex or px values for one concept) as if it were a PURE_ALIAS, smuggling a visual change past design review.
- Circular or dangling aliases (--a referencing --b referencing --a, or var() pointing at an undefined token) presented as a finished migration.
- Primitive names consumed directly as semantics, component names reused across unrelated components, or theme words and numeric values baked into theme-agnostic semantic names.
- Same-value semantic hex literals duplicated from a primitive instead of a var() reference, so theme switching silently stops updating the token.
- Grammar drift left unresolved: mixed segment order, competing category prefixes, or abbreviation pairs (bg/background, clr/color) used interchangeably in one export.
- Marking legacy tokens removed when consumer usage is unknown, or publishing an audit with unresolved placeholder text presented as final.

## Worked Example

Raw brief: "Audit 8 tokens: blue-600 is #2563EB, color-action-bg and button-blue both resolve to it, color-bg-hover-button duplicates the blue-700 hex, dark-bg-card leaks a theme into its name, color-error and color-danger conflict on form errors, and space-16 is used as a modal gap."

Audit excerpt: Primitive --blue-600 and --blue-700 are retained unchanged. --button-blue becomes --button-primary-bg as a PURE_ALIAS through var(--color-action-bg). --color-bg-hover-button becomes --color-action-bg-hover referencing var(--blue-700) at zero visual delta. --dark-bg-card becomes the theme-agnostic --color-surface-card, with any light-theme value change handled later as VALUE_CHANGE_REVIEW. The --color-danger to --color-error pair is classified SEMANTIC_CONFLICT and VALUE_CHANGE_REVIEW, requiring design sign-off on the #DC2626 to #EF4444 change. --space-16 gains a semantic alias for the modal gap instead of being consumed semantically raw. Alias graph verified acyclic; legacy names stay as deprecated aliases until consumer references reach zero.

Fixture check: given fixtures/naming-audit-good.md the audit emits RESULT: PASS with exit code 0. Given fixtures/naming-audit-bad.md (invalid proposed names, theme leak, conflicting duplicate definitions, alias cycle, unresolved alias, breaking deletion, conflict merged as a pure alias, unresolved placeholder) it emits RESULT: FAIL with invalid-token-name, theme-leak-in-name, value-literal-in-semantic-name, duplicate-token-definition, alias-cycle, unresolved-placeholder, and breaking-token-deletion blockers, with exit code 1.

## Output Contract

- Token Layer Inventory and Grammar Findings: every token classified as primitive, semantic, or component, with PRIMITIVE_LEAK_IN_SEMANTIC, COMPONENT_TOKEN_OVERREACH, THEME_LEAK_IN_NAME, and VALUE_LITERAL_IN_NAME findings where present.
- Semantic Duplicate and Conflict Table: REDUNDANT_SEMANTIC_ALIAS and SEMANTIC_CONFLICT pairs with the exact differing values, plus any SIZE_LABEL_VALUE_CONFLICT.
- Migration Mapping Table: old token to canonical alias per row, change type stated per row (PURE_ALIAS versus VALUE_CHANGE_REVIEW), and a deprecation note with deprecated_by for every legacy name.
- Canonical Definitions and Alias Graph Check: concrete values or var() references for every canonical token, fully resolved references, and an acyclic graph result.
- Staged Rollout: introduction, consumer migration, and deprecation order, with consumer evidence or an explicit unresolved marker where downstream usage was not searched.

## Verification Before Finishing

- Run python scripts/audit_token_names.py <audit.md> --format text --dry-run on the draft audit and confirm exit code 0 (token inventory and all three layers present, lowercase kebab-case convention and category prefixes stated, migration mapping with PURE_ALIAS and VALUE_CHANGE_REVIEW separated, deprecated alias plan, acyclic check, no invalid proposed token names, no unresolved placeholders).
- Re-run with --format json for a machine-readable finding list.
- Confirm every path cited here exists on disk: scripts/audit_token_names.py, references/token-naming-rubric.md, fixtures/naming-audit-good.md, fixtures/naming-audit-bad.md, fixtures/trigger-suite.json, fixtures/eval-suite.json.

## Stop / Escalate / Degraded Mode

STOP and escalate before deleting or renaming any published token without a deprecated-alias path, before merging two conflicting values as a pure rename, and before publishing a cyclic or dangling alias graph; a breaking rename or a guaranteed-invalid cycle breaks downstream themes and components silently. Escalate to the design-system owner when two teams use the same semantic name for different brand purposes and cannot share one value, and require explicit design sign-off for every VALUE_CHANGE_REVIEW row.

When halting on an unresolved blocker, emit [ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <decision owner and choice>.

If consumer bindings are unknown, mark migration risk [CONSUMERS-UNKNOWN] and keep legacy names deprecated rather than removed; if exports arrive in mixed formats (CSS variables, JSON, SCSS), normalize them into one token table keeping the source path per row; for very large token sets, audit by category batches while keeping one cross-category convention table.

**Degraded mode:** if consumer bindings, theme values, or legacy values are incomplete, publish a provisional audit listing the missing evidence per token instead of inventing values, consumers, or removal dates; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied token export and the current migration mapping before continuing.

## Gotchas

- One primitive referenced by several semantic roles is not duplication: color-action-primary and color-link may share a value today and intentionally diverge later.
- Numeric and palette names are legitimate in the primitive layer (blue-600, space-16); they become defects only when consumed directly as semantic or component meaning.
- A deprecated alias is still defined and resolving (old name pointing at the canonical token); absent from the export means removed, whatever the migration note says.
