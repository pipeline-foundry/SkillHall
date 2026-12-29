# Information-Architecture Rubric

## Table of Contents

- [1. Intent Coverage](#1-intent-coverage)
- [2. Taxonomy Shape and Labels](#2-taxonomy-shape-and-labels)
- [3. Navigation, Deep Links, URLs](#3-navigation-deep-links-urls)
- [4. Validation Research](#4-validation-research)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Intent Coverage

- Every inventoried item maps to exactly one primary user intent; a second applicable intent is recorded as a cross-link, not a second home.
- Top tasks (the intents users must complete most often) are named explicitly and each has a candidate home in the taxonomy.
- Orphans (items no intent claims) and duplicates (two items serving one intent) are listed for merge or retirement, not silently kept.
- Concrete failure mode: grouping content by internal team or org chart, so users cannot predict where a task lives.

## 2. Taxonomy Shape and Labels

- Hierarchy states parent-child relationships explicitly, at least two levels deep for inventories above roughly 20 items, and no deeper than four levels without justification.
- Group labels are concrete nouns or task phrases a user would say out loud; the label set is stable and reported once, not paraphrased per section.
- Catch-all groups (`Misc`, `Other`, `General`, `More`, `Uncategorized`) are forbidden as top-level destinations because they hide content instead of classifying it.
- A label longer than about 40 characters is a summary sentence, not a label; shorten it or move the detail into an item description.
- Overlapping or duplicate labels (two groups a user cannot distinguish) are a defect regardless of how tidy the tree looks.
- Concrete failure mode: naming a group after the content owner ("Platform"), after the CMS collection name, or after a tool rather than user intent.

## 3. Navigation, Deep Links, URLs

- Navigation entry points are named per surface (global header, in-context, footer, search) with the items they expose; primary and secondary entry points are distinguished.
- Deep links are preserved by default: every existing inbound-linked URL is inventoried, mapped to its new home, and given a redirect or stable alias when the path changes.
- URL rules state whether the path mirrors the taxonomy, the identifier scheme for slugs, locale handling, and the trailing behaviour on renamed nodes.
- Migration risk is flagged per URL family (partner portals, email campaigns, QR codes); an undecided home is recorded as an open item, never dropped.
- Concrete failure mode: flattening a level so routes disappear, producing 404s on links that outside parties already published.

## 4. Validation Research

- Card sorting is specified concretely: open or closed, the exact card list or its sampling rule, participant profile and count, and the analysis question the sort answers.
- Grouping and naming are tested separately; a closed sort on candidate labels cannot also justify inventing new labels.
- Tree testing names the realistic starting point, target location, the success path, and the evidence recorded (first click, directness, path completion).
- All research metrics are planned, not measured; a plan that claims a success rate without a recorded study, sample size, and evidence is false.
- Sample-size limits and small-n results are stated, and conclusions are labelled provisional until independently replicated.
- Concrete failure mode: shipping a taxonomy labelled "validated" after five internal colleagues agreed in a workshop.

## 5. Severity Classes

| Class | Criteria | Gate behaviour |
| :--- | :--- | :--- |
| BLOCKER | No intent mapping; no taxonomy/hierarchy; no navigation entry points; no deep-link or URL rule; no label set; no card-sort or tree-test plan; catch-all top-level group; unresolved `TBD`/`TODO`/`FIXME`; claimed measured findability without evidence; UTF-8 BOM | Fail closed: deliverable rejected, verifier exits 1 |
| WARN | Hierarchy deeper than four levels; duplicate or over-40-character label; missing open assumptions; no search synonym coverage | Deliver only with the gap named explicitly |
| INFO | Optional polish: naming rationale, migration sequencing, per-surface annotation | Never blocks |

## 6. Edge Cases

- No analytics available: build clusters from a sampled inventory plus known top tasks, label the result provisional, and never invent usage figures.
- Two audiences (new users, returning admins): segment the tree test rather than averaging both audiences into one result.
- Multi-tenant product: separate workspace-level and account-level intents before choosing a single global navigation.
- Site merge: treat the union of inbound-linked URLs as a preservation set and plan redirects per source site.
- Deeply nested legacy paths: collapse into the new taxonomy only when every collapsed URL has a redirect; otherwise keep the level and flag it.
- Localisation: labels are role-defined keys resolved per locale; a label review in one language does not validate the others.