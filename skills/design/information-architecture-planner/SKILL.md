---
name: information-architecture-planner
description: "Plans site and app content taxonomy, navigation, user intents, findability, deep links, search and group labels, plus card-sorting and tree-testing research. Use when organizing content or navigation and deciding how items should be grouped, labeled, linked, and tested. Do not use for UI component coding, visual design, or implementing navigation in frontend code."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Information Architecture Planner

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_information_architecture.py` deterministic verifier, `references/ia-taxonomy-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Produce an intent-based content taxonomy, navigation/deep-link map, and validation plan for labels and grouping.

## Inputs Expected

- Content inventory or representative page/feature list with existing URLs and owners.
- Primary user intents and top tasks, including known findability complaints.
- Platform constraints (web, app, CMS, routing, localization) and existing navigation/search.
- Available research inputs or access to participants for card sorting and tree testing.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_information_architecture.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the taxonomy, navigation/deep-link map, and validation plan with evidence and next actions.

## Execution Protocol

1. Inventory content items and map each to a primary user intent; mark duplicates, orphans, and items that must remain deep-linkable.
2. Draft a candidate hierarchy and label set; keep grouping and depth testable rather than mirroring the org chart.
3. Define navigation entry points, cross-links, and deep-link/URL rules so key items remain reachable outside the main hierarchy.
4. Choose card sorting (open or closed) for grouping or labels and write the exact cards, participant criteria, and analysis question.
5. Write tree-testing tasks with a realistic starting point, target location, success path, and planned evidence; treat metrics as planned, not measured.
6. List search synonyms, group labels, and redirect needs for existing URLs; flag migration risk where routes would change.
7. Review with content and engineering owners; mark untested groupings and labels as provisional assumptions.

## Failure Modes / Anti-Patterns

- No content inventory, primary-intent mapping, taxonomy hierarchy, or group label set: the plan has no testable structure.
- Grouping by internal team or org chart, or catch-all top-level groups (`Misc`, `Other`, `General`, `More`, `Uncategorized`) that hide content instead of classifying it.
- Flattening routes or renaming nodes without deep-link preservation, URL rules, or redirects, breaking inbound links from outside parties.
- No navigation entry points named per surface, so reachability outside the main hierarchy is assumed rather than designed.
- No card sort or tree test plan, or a taxonomy claimed as validated from a small internal workshop with no recorded study, sample, or evidence.
- Leaving `TBD`/`TODO`/`FIXME` placeholders, undecided URL homes silently dropped, or measured findability claims without evidence in a plan presented as ready.

## Worked Example

Raw brief: "A travel booking help center has 120 articles across 14 ad hoc categories. Refunds, rescheduling, and baggage are top tasks; support links directly to 30 articles. No usage analytics are available."

Plan excerpt: Content inventory: 120 articles with existing URLs and owners, each mapped to a primary intent. Taxonomy hierarchy: Booking, Account, and Travel disruption with child groups; group labels stated once as a stable label set (Refunds, Rescheduling, Baggage, Payment, Trips). Navigation entry points: primary navigation in the global header, in-context links, footer, and search. Deep links and URL rules: support-linked URLs preserved; URL scheme mirrors the taxonomy; renamed items get redirects or stable aliases. Validation plan: closed card sort on the group labels, then a tree test for the three top tasks with starting point, target location, success path, and first-click evidence planned, not measured. Clusters are provisional because analytics are missing.

Fixture check: given `fixtures/ia-taxonomy-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/ia-taxonomy-bad.md` (org-chart grouping, catch-all `Other` group, `TODO`/`TBD` placeholders, measured claim without a recorded study) it emits `RESULT: FAIL` including `missing-primary-intent-mapping`, `missing-taxonomy-hierarchy`, `missing-label-set`, `missing-navigation-entry-points`, `missing-deep-links`, `missing-url-redirect-rule`, `missing-card-sort-plan`, `missing-tree-test-plan`, `catch-all-top-level-group`, and `unsubstantiated-measured-claim` blockers, exit code 1.

## Output Contract

- Candidate taxonomy with labels, parent-child relationships, and item-to-intent mapping.
- Navigation and deep-link map, including URL rules and redirect/migration risks.
- Validation plan for card sorting and tree testing with tasks, participant criteria, and success evidence.
- Search synonyms, group labels, and open assumptions / content gaps that remain unvalidated.

## Verification Before Finishing

- Run `python scripts/audit_information_architecture.py <ia-plan.md> --format text --dry-run` on the draft plan and confirm exit code 0 (content inventory and primary-intent mapping present, taxonomy hierarchy and label set explicit, navigation entry points, deep links and URL rules named, card sort and tree test planned, no catch-all group, no unresolved placeholders, no UTF-8 BOM).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_information_architecture.py`, `references/ia-taxonomy-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/ia-taxonomy-good.md`, `fixtures/ia-taxonomy-bad.md`.

## Stop / Escalate / Degraded Mode

STOP and escalate if primary intents have no candidate home, if deep links cannot be preserved or migrated, or if labels/groupings have no concrete test plan; do not present an untested taxonomy as validated, and do not claim measured findability without a recorded study.

If the content inventory is incomplete, proceed with a provisional taxonomy from representative samples and list the missing content as an explicit gap with an owner.

**Degraded mode:** use a sampled content inventory and existing sitemap labels as provisional clusters when a full audit is unavailable; if participants are unavailable, deliver an unvalidated tree-test plan and label assumptions instead of claiming findings; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied source and current decisions before continuing.

## Gotchas

- A tidy tree that mirrors the org chart still fails users: test whether users can predict where a task lives, not whether teams recognize their own pages.
- Flattening a level removes routes: every collapsed or renamed URL needs a redirect or stable alias before launch, especially links published by partner portals, email, or print.
