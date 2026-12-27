---
name: framework-migration-analyst
description: "Builds code-evidenced migration comparisons between two open-source frameworks on a specific codebase, covering API parity, codemod coverage, and manual rewrite surface. Use when you are deciding whether and how to move a project from framework A to framework B and need grounded API mapping and migration effort estimates rather than vendor marketing. Do not use for planning internal refactor commits on one framework (route to code/safe-refactoring-planner), comparing commercial vendor contracts or market share, or executing code rewrites directly."
license: MIT
compatibility: "Portable skill package. Requires read access to the repository and to framework documentation for the two pinned versions."
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "framework-migration,api-parity,oss-evaluation,code-evidence,rewrite-surface"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Framework Migration Analyst

Feature checklists from documentation describe frameworks in the abstract. Your codebase calls them a specific way. This skill maps your actual call sites against exact API equivalents at pinned versions, separates mechanical renames from semantic rewrites, and returns ranges instead of false precision.

Scope: Layer 1 static contract analysis. No runtime measurement, no source edits, no effectiveness claims.

## Inputs

- Source framework version in the repository and candidate target version pins.
- Code usage inventory or representative call sites of source framework APIs.
- Official migration guides, API references, and codemod repositories for both pinned versions.
- Non-functional requirements: performance targets, plugin ecosystem needs, rendering or deployment model.

## Use when

- Deciding whether a framework move is worth attempting and how large the manual surface is.
- Needing an API parity matrix grounded in repository call sites rather than documentation tables.
- Asking whether an official codemod actually covers a given construct.

## Do not use for

- Sequencing the refactor commits themselves; route to `code/safe-refactoring-planner`.
- Comparing commercial vendor contracts, pricing, or market share.
- Executing or authoring the rewrite.
- Judging whether the target framework is better in the abstract.

## Domain Protocol

1. **Pin.** Record source and target as exact patch releases (`vA.x.y` to `vB.x.y`). Fetch guide sections covering that pair. Any parity row resting on a different major carries `VERSION_DRIFT`.
2. **Inventory.** Group repository touchpoints by import symbol, decorator or hook, API method, config key, and build plugin. Report call-site counts per family, excluding comments, vendored copies, and generated files.
3. **Map parity.** One row per top call-site family: source signature with locator, target signature with locator, tag from `DIRECT_1_TO_1`, `RENAMED_SIGNATURE`, `SEMANTIC_SHIFT`, `PARTIAL`, or `NO_EQUIVALENT`, plus the evidence section.
4. **Separate rename from shift.** `SEMANTIC_SHIFT` covers changed lifecycle timing, async defaults, state identity, or error propagation: changes that compile cleanly and behave differently.
5. **Audit codemods.** Per candidate, list what it transforms automatically and what it leaves manual, bounded to the pinned target version. Coverage stays `[UNVERIFIED]` until executed on a throwaway branch.
6. **Size the rewrite.** Report ranges with stated basis for config and build files, call sites in shift or no-equivalent state, test and fixture rewrites, and plugin replacements.
7. **Stage verification.** Per slice: golden behavior capture on the source framework, shadow or flag-gated dual run, rollback criterion. Hand execution order to `code/safe-refactoring-planner`.

Judgment calls inside each step are graded by `references/framework-migration-rubric.md`.

## Failure Modes / Anti-Patterns

- Document-table parity reused as an API matrix without touching repository call sites.
- Vague version anchors (`latest`, `main`) used to assert compatibility across majors.
- Codemod claimed present without a repository URL or an explicit version bound.
- Name-equal APIs tagged `DIRECT_1_TO_1` while argument order, defaults, or error contracts differ.
- Effort stated as one number rather than a range with basis.
- Counting comments, vendored copies, or generated files as live call sites.
- Build plugins, CSS pipelines, and codegen config missing from the rewrite surface.
- Source test suites assumed portable, with snapshot and fixture rewrites uncounted.
- A recommended verdict delivered instead of evidence for a decision owner.

## Worked Example

Source `v3.x` to target `v5.x` data-fetching library in a mid-size application.

- Pin: `lib@3.4.2` to `lib@5.1.0`; guide read for that pair.
- Inventory: 214 call sites in 96 files; 168 `useQuery`, 31 `useMutation`, 15 config-keyed cache helpers.
- Matrix row: `useQuery({queryKey, queryFn, onError})` to `useQuery({queryKey, queryFn})` with errors moved to a global handler. Tag `SEMANTIC_SHIFT`, one sentence on the changed error path.
- Codemod: transforms `queryKey` array shape and import paths; leaves `onError` bodies manual, 41 sites.
- Rewrite surface: 38 to 55 call sites manual, 6 to 9 config files, 12 to 20 snapshot tests; basis is per-family sampling of N=40.
- Gates: golden response capture before the slice, shadow route behind a flag, rollback on error-rate regression.

## Output Contract

- Pinned scope: source and target releases, guide sections consulted.
- Call-site inventory: counts per API family with sample size.
- API Parity Matrix: two locators per row, one parity tag per row.
- Codemod coverage: transformed constructs versus manual leftovers, unknowns tagged.
- Rewrite surface: ranges with basis, grouped by config, call sites, tests, plugins.
- Verification gates per slice and named owners for open decisions.
- Status tag on every material claim: verified locator, `[UNVERIFIED]`, or `[UNRESOLVED]`.

## Verification Before Finishing

- Walk `references/framework-migration-rubric.md` row by row; no BLOCKER item may remain open in a delivered report.
- Confirm each parity row carries both locators or an explicit `[UNVERIFIED]` tag.
- Confirm every numeric figure traces to a counted inventory or is marked as a sampled estimate with N.
- Confirm no recommendation and no edit to application source appears in the deliverable.

## STOP and Escalate

- STOP if either target version is unspecified: parity cannot be asserted across unpinned majors. Return `[UNRESOLVED]` and request pins.
- Never invent an API name or assert a codemod exists without a repository or documentation locator.
- STOP before editing application source. Deliver analysis and action map only.
- ESCALATE when core business logic depends on a capability tagged `NO_EQUIVALENT`; that needs architectural redesign, not migration planning.
- Open decision format: `[ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded Mode / Post-Compaction Re-Anchoring

- No network access: tag external signatures `[UNVERIFIED-NO-WEB]` and restrict parity to supplied local changelogs and vendored documentation.
- No repository search: work from supplied representative files and state sample size N for every count.
- Target pre-1.0 or fast-moving: pin a commit SHA, re-read documentation at that SHA, flag API instability risk.
- After compaction or session resume: reload the active inputs and the saved deliverable, restate the pinned versions, then continue without altering prior findings until re-verified.
