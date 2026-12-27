---
name: citation-scope-verifier
description: Verify whether cited sources genuinely support the scope, sample size, date, metric, and strength of claims in a technical or research document, flagging over-extrapolation, stale citations, and misattributed quotes. Use when reviewing claim-to-source alignment, footnote fidelity, benchmark attribution, or research draft accuracy. Do not use for formatting bibliography styles, writing original literature reviews, or checking grammar.
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "citations,verification,claims,evidence,accuracy"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# citation-scope-verifier

Verify whether cited sources genuinely support the scope, sample size, date,
metric, and strength of claims made in a technical or research document. Flag
over-extrapolation, stale citations, missing qualifiers, and misattributed
quotes with exact claim-to-source evidence.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`.
Judgment work shows static contract quality only; no promotion receipt binds this
revision, so no empirical lift is claimed.

## Use when / Do not use for

**Use when:**

- A draft pairs claims with inline citations, footnotes, or reference IDs and the
  claim-to-source fit is in doubt.
- A statistic travels from a paper into an executive summary, release note, or
  abstract and its sample, population, or metric may have drifted.
- A direct quote must be confirmed verbatim against the named source.
- "Current", "default", "today", or "now" claims rest on an aging reference.
- A reviewer asks whether the bibliography actually earns the argument.

**Do not use for:**

- Formatting bibliography styles (IEEE, Chicago, APA) or generating BibTeX.
- Writing an original literature review or summarizing a single paper.
- Grammar, tone, or passive-voice editing.
- Detecting contradictions across sources as an end in itself (that is a
  contradiction audit, not a scope audit).

## Protocol

Work one claim-citation pair at a time. Never batch a verdict across pairs.

1. **Inventory.** Enumerate target drafts, bibliography notes, and attached
   source excerpts. List every claim-citation pair with a stable ID and a draft
   locator (`file:line` or `file:§`).
2. **Read the source, not the gloss.** For each pair, open the cited passage and
   record the primary facts: publication date and edition, sample size `n`,
   population or testbed, environment, metric definition, stated limitations, and
   the verbatim sentence carrying any quoted text.
3. **Score five dimensions** for each pair:
   - `SCOPE_MATCH` — population, environment, and version match the claim.
   - `SAMPLE_STRENGTH` — `n` and uncertainty support the generalization asserted.
   - `FRESHNESS` — source date supports any temporal word in the claim.
   - `METRIC_EXACTNESS` — statistic, unit, and percentile match exactly.
   - `QUOTE_FIDELITY` — quoted wording and speaker are verbatim and correctly
     assigned.
4. **Assign one verdict** from the fixed vocabulary: `SUPPORTED`,
   `OVER_EXTRAPOLATED`, `STALE_CITATION`, `MISATTRIBUTED_QUOTE`, `METRIC_SHIFT`,
   or `[SOURCE-MISSING]`. Grade severity with
   `references/claim-scope-rubric.md` (BLOCKER / WARN / INFO).
5. **Propose the narrowest rewrite** that restores accurate hedging, sample size,
   date qualifier, or attribution, and leave unrelated prose untouched.
6. **Re-check the ledger.** Confirm every row carries a draft locator, a source
   locator, and a verdict, and that no quote is approved without verbatim
   confirmation. Then emit the report.

## Failure Modes / Anti-Patterns

- **Rubber-stamping**: marking `SUPPORTED` without reading the sentence that
  carries the number.
- **Trusting the draft's summary** of a source instead of the source text.
- **Universality inflation**: "all", "always", "in production" from a 3-case or
  localhost study.
- **Metric substitution**: reporting p99 or mean as bare "latency".
- **Freshness blind spot**: a 2019 note backing a 2026 default claim.
- **Reassigned quote**: paraphrase or a second author's phrase in quotation marks.
- **Locator-free findings**: a verdict with no draft location is unusable.
- **Silent rewrite**: narrowing a claim without recording the original verdict.
- **Hedging theater**: sprinkling "may" over a claim the source never supports.

Load `references/claim-scope-rubric.md` for the full graded failure-mode list,
anti-patterns, quality checklist, and edge cases (self-citation loops, retracted
sources, conflicting sources, living documents).

## Worked Example

Draft, `report.md:8`: "Caching cuts latency by 45% in production deployments [Ref1]."

Source, `bench-note.md §3`: "Across 18 synthetic localhost runs (n=18), in-memory
caching reduced p50 read latency by 45% for static JSON payloads."

Verdict `OVER_EXTRAPOLATED`, severity BLOCKER. Four dimensions fail: sample
(n=18), environment (synthetic localhost), payload class (static JSON), metric
(p50 read). Narrowed wording: "In 18 synthetic localhost runs with static JSON
payloads, in-memory caching reduced p50 read latency by 45% [Ref1]."

## Output Contract

```markdown
## Citation scope verification

### Scope and sources checked
- Draft path, freshness threshold, total claim-citation pairs, accessible vs [SOURCE-MISSING] count

### Verification matrix
| ID | Severity | Draft locator + claim | Cited source + locator | Verdict | Mismatch detail | Suggested narrowed wording |
|---|---|---|---|---|---|---|
| V-1 | BLOCKER | file:line — claim text | source § — quoted scope | VERDICT | what drifted | narrowed sentence |

### Quote and metric fidelity checks
- Quotes confirmed verbatim, sample sizes recorded, dates verified, or explicit gaps

### Escalations and risks
- [ESCALATE], STOP, or [SOURCE-MISSING] items, or `none`

### Next step
- one concrete action
```

Severity must be one of `BLOCKER`, `WARN`, `INFO`. Every row carries both
locators; a row without them is dropped, not softened.

## Verification Before Finishing

Do not emit until all of the following hold:

1. Every claim-citation pair in scope appears exactly once in the matrix.
2. Each verdict is grounded in a quoted source sentence recorded in the run.
3. `references/claim-scope-rubric.md` quality checklist items all pass.
4. No `[SOURCE-MISSING]` pair carries a `SUPPORTED` verdict.
5. No direct quote was approved without verbatim confirmation.
6. Suggested rewrites change only the failing claim, not adjacent prose.

## STOP and Escalation Rules

- `STOP` when a direct quote or key statistic cannot be checked because the source
  text is missing or paywalled. Mark `[SOURCE-MISSING]`; never assume validity.
- `STOP` when asked to invent citations, backfill fake DOIs, or approve an
  unsupported universal claim to strengthen a narrative.
- `STOP` when the draft contains no citations or external references to verify —
  report an empty scope instead of inventing work.
- `ESCALATE` when confirming a claim needs gated journal access, private
  benchmark raw data, or third-party author clarification.
- Escalation payload:
  `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <raw refs> | REQUIRED_DECISION: <text>`

## Degraded-Mode Fallback

- **Source unavailable**: tag the pair `[SOURCE-MISSING]` and continue with the
  remaining pairs; never substitute the draft's paraphrase.
- **Secondary summary only**: tag the verdict `[SECONDARY-ONLY]`; any verbatim
  quote check from that source is `[SOURCE-MISSING]`.
- **Post-compaction re-anchoring**: after context compaction or a handoff,
  re-open the exact draft claim, source date, sample size, and quoted passage
  before assigning any verdict; discard verdicts that cannot be re-anchored.
- **Small-tier table loss**: emit one tagged line per pair —
  `CITATION: <id> | SEV: <BLOCKER|WARN|INFO> | VERDICT: <verdict> | CLAIM: <loc> | SRC: <loc> | FIX: <narrowed>`.
- **No source access at all**: return the claim inventory plus an explicit
  unverified list; do not produce verdicts.

## Fixtures

- `fixtures/trigger-suite.json` — train and validation trigger splits.
- `fixtures/eval-suite.json` — capability, regression, and holdout tasks.