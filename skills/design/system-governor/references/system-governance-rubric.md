# Design System Governance Rubric

## Table of Contents

- [1. Inventory and Ownership](#1-inventory-and-ownership)
- [2. Lifecycle States and Criteria](#2-lifecycle-states-and-criteria)
- [3. Variant and Naming Discipline](#3-variant-and-naming-discipline)
- [4. Documentation and Change Control](#4-documentation-and-change-control)
- [5. Deprecation, Migration, and Exceptions](#5-deprecation-migration-and-exceptions)
- [6. Severity Classes](#6-severity-classes)
- [7. Failure Modes, Anti-Patterns, and Edge Cases](#7-failure-modes-anti-patterns-and-edge-cases)

## 1. Inventory and Ownership

- Publish a component and token inventory (lifecycle matrix) with stable names, current lifecycle state, named owner, and known consumers or sampled usage.
- Assign an owner to every item and record the review role that approves changes; unowned items cannot advance to stable.
- When adoption telemetry is unavailable, sample repositories and label adoption unknown with a provisional migrationCompleteness marker.
- Failure mode: a status label with no owner, no consumer notes, and no evidence of how usage was determined.

## 2. Lifecycle States and Criteria

- Define the full progression: proposed, beta, stable, deprecated, removed, with explicit entry and exit criteria for each transition.
- Stable entry requires consumers, documentation, accessibility review, and naming consistency; beta is a limited support commitment, not a deferred stable release.
- Removal is gated on clean consumer searches or approved time-bound exceptions; never remove an item on a small usage sample alone.
- Failure mode: a component promoted to stable immediately on proposal, or a deprecated token deleted before migrations finish.

## 3. Variant and Naming Discipline

- Declare a small set of supported variant axes (for example emphasis, density, media position) and the allowed combinations per axis.
- Explicitly reject unsupported combinations, arbitrary padding or color overrides, and one-off variants; route repeated bespoke demand through a named proposal.
- Keep token names aligned with intent and scale rather than literal values, so replacements can be migrated mechanically.
- Failure mode: adding a bespoke layout as a hidden variant or allowing every combination of every axis.

## 4. Documentation and Change Control

- Require per-item documentation: purpose, anatomy/props or token intent, states, do/don't guidance, keyboard and screen-reader accessibility behavior, and a changelog.
- Govern changes through proposal, impact review of all consumers, a version or release note, and a migration path for breaking changes.
- A breaking change to a stable component requires a deprecation window and documented migration, not silent replacement.
- Failure mode: changing a stable default height or removing a variant based on two screens without an impact review.

## 5. Deprecation, Migration, and Exceptions

- State a concrete deprecation window (for example 90 days or a dated release boundary) with a named replacement or removal date.
- Migration checks must cover: consumer search for deprecated names, a scan for hard-coded values (such as raw spacing or color literals), and visual plus accessibility review of migrated screens.
- Exceptions require a named owner, a concrete expiry date or duration, and a documented follow-up; provisional adoption or unverified migration must be labeled as such.
- Re-check consumer searches before removal; keep the item deprecated while any unapproved consumer remains.
- Failure mode: deferring exception expiry, or claiming migration complete without running the hard-coded-value scan.

## 6. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing inventory, named owner, lifecycle states or entry/exit criteria, variant axes or rejection of unsupported combinations, documentation requirements, change process, concrete deprecation window, consumer search, hard-coded-value check, visual and accessibility review, exception expiry or owner, UTF-8 BOM, or unresolved TBD/TODO/FIXME/XXX/PLACEHOLDER | Reject the spec; exit code 1 (fail-closed) |
| WARN | Adoption unknown without a provisional label, or removal gate unstated | Report findings; exit code 0 unless a BLOCKER exists |
| INFO | No sampled consumer evidence named | Advisory only; report to the owner |

## 7. Failure Modes, Anti-Patterns, and Edge Cases

- Anti-pattern: treating a status label as a lifecycle policy without entry/exit criteria or transition owners.
- Anti-pattern: documenting only the happy path and omitting states, keyboard behavior, do/don't guidance, or changelog.
- Anti-pattern: assuming a small usage sample proves no other consumers exist before breaking a stable component.
- Edge case: urgent fix needed → allow a beta exception with an owner, concrete expiry, and follow-up; never relabel it stable without the checks.
- Edge case: telemetry or repository-wide search unavailable → use a sampled consumer audit, mark adoption unknown and migration provisional, and keep a conservative deprecation window.
- Edge case: UTF-8 BOM or unresolved placeholder in the spec → BLOCKER; repair the file and re-run the verifier before handoff.
- Edge case: lost session context → re-read the supplied inventory and recorded decisions before continuing.
