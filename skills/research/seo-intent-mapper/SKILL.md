---
name: seo-intent-mapper
description: "Use when you have supplied queries plus evidence such as search-console exports, SERP notes, or customer questions and need intent labels, one owning page per cluster, topic gaps, and cannibalization risks. Do not use for technical SEO audits, crawl or index fixes, meta or canonical changes, link building, content drafting, or scraping personal data; it maps intent and content ownership only."
license: MIT
compatibility: "Any harness with file-read access; no network, crawl, or shell capability required."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "seo-intent,query-mapping,content-ownership,cannibalization,topic-gaps"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# seo-intent-mapper

Turn supplied query evidence into intent labels, one primary owning page per cluster, prioritized topic gaps, and cannibalization flags. This is a content-ownership judgment skill. It never fetches, crawls, or measures anything.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Static contract depth only. No promotion receipt is bound to this revision, so empirical effectiveness is unmeasured and must not be claimed.

## Use when

- The user supplies queries with volumes, impressions, frequency, SERP notes, or customer questions and asks what each one means.
- The user supplies a page inventory and asks which page should own which query cluster.
- The user suspects two of their own pages compete for the same query set.
- The user asks where content is missing between what people search and what the site already has.

## Do not use for

- Technical SEO: crawl errors, indexation, canonical tags, redirects, hreflang, Core Web Vitals, schema markup. Decline and offer intent mapping only.
- Link building, outreach lists, or competitor acquisition of any kind.
- Writing or rewriting the article, landing page, or metadata itself.
- Fetching SERPs, scraping competitor sites, or collecting personal data. Everything maps from supplied evidence only.
- Editorial calendars, campaign planning, or channel strategy; those are separate planning crafts.

## Inputs

Require at minimum a supplied query list. Accept additional evidence if given:

- Query rows with impressions, volume, or frequency.
- Anonymized search-console exports or SERP notes.
- Customer or support questions verbatim.
- Page inventory with page names, URLs, or topics.
- Stated business priority or conversion goal.

If only one input type arrives, map it and mark every label provisional. Do not stall for inputs the user does not have.

## Abstract capability contract

- `read_target` - read the supplied brief, query evidence, and page inventory.
- `verify_state` - re-check each label, owner, and number against the supplied text before emitting.
- `emit_report` - deliver the cluster table, gap list, cannibalization register, and limitations.

No external lookup, verification script, or network capability is assumed anywhere in this protocol.

## Protocol

1. **Account for every query.** Flatten all supplied queries into one list and assign each to exactly one cluster or to an explicit excluded list with a reason. Silent drops are a defect, not an omission.
2. **Cluster by meaning.** Merge synonyms, plurals, and modifier variants. Keep intent-shifted variants apart. When a cluster genuinely spans two intents, split it or record it as mixed with both intents named.
3. **Label intent** from the fixed vocabulary: informational, commercial investigation, transactional, navigational, or an explicit mixed pair. Attach confidence (high, medium, low) and quote the supplied evidence for each label.
4. **Handle ambiguity honestly.** A purchase-shaped query with unclear evidence becomes mixed with both readings named, never a forced single label. Insufficient evidence means low confidence, not a guess.
5. **Assign one primary owner per cluster** from the supplied page inventory only, or record a gap. List secondary supporting pages separately. Never invent a page name.
6. **Detect cannibalization** where two or more supplied pages plausibly serve the same cluster. State the competing pages, the overlap mechanism, and a content action: differentiate, consolidate, or shift internal-link emphasis.
7. **Prioritize gaps** using supplied volume or frequency plus stated business relevance. Name the ranking basis. Never supply a number that did not arrive in the input.
8. **Separate evidence from assumption.** Every inference goes in its own assumptions section. Every limitation and the next validation step go in the closing section.
9. **Verify before emitting.** Walk the rubric checklist below against your own draft and fix failures.

## Failure Modes / Anti-Patterns

- **Invented volume.** Emitting "roughly 1,200 monthly searches" when no number was supplied. BLOCKER. Map with the evidence you were given.
- **Invented page.** Assigning a cluster to "your comparison page" that the user never listed. BLOCKER. That is a gap.
- **Confidence inflation.** Uniform high confidence across every row regardless of evidence. WARN at minimum, BLOCKER when evidence is a handful of questions.
- **Technical creep.** Adding redirect, canonical, or noindex instructions to a content-ownership answer. BLOCKER. This skill produces guidance only.
- **Silent merge.** Collapsing "freelance invoicing" and "freelance invoicing software" into one row, hiding an intent split. WARN.
- **Nearest-match ownership.** Forcing a weak page onto a cluster instead of naming the gap. WARN.
- **Intel report.** Long prose about search behavior with no cluster table. Fails the output contract.
- **Tool theater.** Explaining how the user could pull volumes elsewhere instead of mapping what was supplied.
- **Scope creep.** Appending a technical audit, link plan, or draft copy to the map.
- **Mirror inventory.** Every page gets exactly one cluster, no gaps, no overlaps, which suggests the inventory was padded rather than analyzed.
- **Assumption laundering.** Business guesses presented in the evidence column as if they were observed data.

## Worked example

Supplied queries: "freelance bookkeeping software" (900 impressions), "how to track freelance expenses" (2,100), "best bookkeeping app for freelancers" (700). Supplied inventory: product page, pricing page, expense-tracker blog post.

| Cluster | Example query | Intent | Confidence | Evidence | Primary owner |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Track expenses | how to track freelance expenses | informational | high | 2,100 impressions, how-to phrasing | expense-tracker blog post (product page secondary) |
| Choose bookkeeping tool | freelance bookkeeping software | commercial investigation | medium | 900 impressions, tool-selection phrasing | product page |
| Compare apps | best bookkeeping app for freelancers | commercial investigation / mixed | low | 700 impressions, comparison phrasing | GAP - no comparison page |

Cannibalization: product page and expense-tracker post both surface for "freelance bookkeeping". Action: differentiate by keeping the post task-focused and the product page tool-focused, and emphasize internal links from post to product page.

Assumptions: comparison-query volume is too small to justify a new page before validation. Limitations: no SERP notes, so intent split between commercial investigation and mixed is provisional.

Note what is absent: no redirect instruction, no invented volume, no page the user did not supply.

## Output Contract

1. **Cluster table** - columns: cluster, example query, intent, confidence, quoted evidence, primary owner or GAP.
2. **Ownership note** - secondary supporting pages listed separately per cluster, never competing for primacy.
3. **Prioritized topic-gap list** - each gap with its ranking basis (supplied volume or frequency plus stated business relevance).
4. **Cannibalization register** - competing pages, overlap mechanism, recommended content action, and an owner if supplied.
5. **Excluded queries** - any query deliberately not mapped, with the reason.
6. **Assumptions** - every inference, kept strictly separate from evidence.
7. **Limitations and next validation step** - what the map cannot decide and what evidence would settle it.
8. **Status line** - provisional or confirmed, plus the confidence ceiling for the whole map.

Order matters: table first, prose last. A reader must be able to act on the table without reading the narrative.

## Verification Before Finishing

Re-read `references/seo-intent-rubric.md` and confirm each item:

1. Query accounting closes: supplied count equals assigned plus excluded.
2. Every row has intent, confidence, and a quoted evidence string.
3. Every primary owner name appears verbatim in the supplied inventory.
4. Every cluster has exactly one primary owner or an explicit GAP.
5. No technical SEO instruction appears anywhere in the output.
6. No number appears that did not arrive in the supplied input.
7. Cannibalization rows name both an overlap mechanism and a content action.
8. Assumptions and evidence occupy separate sections.
9. Gaps are ordered by a stated basis.
10. Limitations and next validation step are present.

If any item fails, fix the draft before emitting. Never ship a map with an open BLOCKER from the rubric.

## STOP / Escalate Rules

- **STOP** if supplied evidence contains personal data (names, emails, account IDs, customer identifiers). Request anonymized rows before mapping; do not partially map around them.
- **STOP** if the request is a technical SEO audit, crawl fix, index repair, or link-building campaign. Decline that part explicitly and offer intent mapping from supplied data as the alternative.
- **STOP** if two supplied evidence sources directly contradict each other on the intent of one cluster and no tiebreaker was supplied. Report the conflict and ask which source governs.
- **ESCALATE** if the page inventory is missing entirely: deliver a provisional map with ownership marked unassigned rather than blocking the request.
- **ESCALATE** if the user asks for volume estimates, keyword-difficulty scores, or traffic forecasts. State that this skill maps supplied evidence and cannot produce measurements.
- **ESCALATE** if a supplied query list is a single query: map it and state that clustering is not meaningful at n=1.

## Degraded-Mode Fallback

- **Query list only, no page inventory:** produce the cluster table with every owner marked unassigned and every gap provisional. Say so in the status line.
- **Question lists with no volume or SERP data:** cluster them, cap confidence at low, and require anonymized search queries before any new page is created.
- **No query evidence at all:** request an anonymized sample or a small seed list. Never reconstruct queries from memory.
- **Conflicting or partial evidence:** record both readings as mixed, mark confidence low, and let the user arbitrate.
- **Small context window or truncated evidence:** deliver one cluster group per pass with the same column set, and state which queries remain unmapped.
- **After lost session context:** re-read the supplied evidence and current page inventory before continuing, then restate the status line so downstream decisions are not built on stale rows.

## References and Fixtures

- `references/seo-intent-rubric.md` - severity grading, failure modes, checklist, edge cases.
- `fixtures/trigger-suite.json` - train and validation trigger sets.
- `fixtures/eval-suite.json` - capability, regression, and holdout tasks.
