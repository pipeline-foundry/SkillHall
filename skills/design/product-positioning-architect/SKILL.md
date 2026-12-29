---
name: product-positioning-architect
description: Define and audit a product's target audience, core problem, category, differentiators, alternatives, and proof-backed positioning statement against evidence. Use when sharpening what a product is, who it is for, and why it wins against named alternatives including the status quo. Do not use for visual identity, logos, brand colors, taglines, campaign execution, launch management, pricing, or personas without a positioning deliverable.
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Product Positioning Architect

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_product_positioning.py` deterministic verifier, `references/product-positioning-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Create a concise, evidence-checkable positioning statement with one audience, one urgent job, a category, proof-backed differentiators, named alternatives, and a not-for boundary.

## Inputs Expected

- Verified product capabilities and the current positioning draft, with evidence status per claim.
- Target audience evidence (interviews, pilot notes, sales calls) or explicit assumptions.
- Known alternatives, including the status quo and manual workarounds, not only named competitors.
- Constraints, non-fit situations, and known evidence gaps.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_product_positioning.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the positioning statement, differentiators with proof status, alternatives, boundary, and validation questions.

## Execution Protocol

1. Inventory product capabilities and mark each as verified, claimed, or unsupported; remove unsupported proof from the draft or downgrade it to hypothesis language.
2. Choose one primary audience and one urgent job, separating buyer from user only when that split changes the pitch.
3. Name one category that clarifies the job, then check whether the real alternative is a spreadsheet, email, a whiteboard, or an incumbent.
4. Select one to three differentiators tied to the core problem and require a concrete proof point or an explicit proof gap for each.
5. Write the positioning statement, then add a not-for boundary and secondary comparisons.
6. Test the statement against existing evidence by listing confirmations, contradictions, and missing proof.
7. Produce validation questions or a falsification test instead of repeating adjective-heavy claims.

## Failure Modes / Anti-Patterns

- Audience named as "everyone", or a category copied from a larger incumbent the product does not replace.
- Differentiators that are adjectives with no proof point a buyer could check.
- Percentage or "only tool" claims published from one pilot opinion, with no measurement or competitor review.
- Alternatives limited to named competitors while customers actually use spreadsheets, email, or manual work.
- No not-for boundary, so every prospect hears the pitch as meant for them.
- Leaving TBD or TODO placeholders, or deferred proof, in a draft presented as final.

## Worked Example

Raw brief: "Our innovative AI platform empowers everyone to do procurement better. We sell to 20-person construction firms whose office manager approves invoices by email."

Positioning excerpt: Positioning statement: for office managers at 20-person construction firms who approve invoices by email and spreadsheets, an invoice-approval tool that collects supplier documents into one traceable queue, unlike email threads. Target audience: the office manager. Core problem: approvals stall and paperwork goes missing. Category: invoice-approval tool. Differentiators with proof status stated per claim; alternatives: status quo email and spreadsheets, full ERP suites secondarily. Not for: large groups needing ERP-integrated procurement.

Fixture check: given `fixtures/positioning-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/positioning-bad.md` (vague draft, deferred details) it emits `RESULT: FAIL` with `missing-positioning-statement`, `missing-target-audience`, `missing-core-problem`, `missing-category`, `missing-differentiator`, `missing-alternatives`, `missing-proof-or-evidence`, `missing-not-for-boundary`, and `placeholder` blockers, exit code 1.

## Output Contract

- Positioning statement with one primary audience, one core problem or urgent job, and one category.
- One to three differentiators, each with a proof point or an explicit proof gap and evidence status.
- Alternatives including the status quo, secondary comparisons, and a not-for boundary.
- Validation questions or a falsification test, plus open evidence items with owners.

## Verification Before Finishing

- Run `python scripts/audit_product_positioning.py <positioning.md> --format text --dry-run` on the draft and confirm exit code 0 (positioning statement present, target audience and core problem named, category and differentiator present, alternatives and proof status stated, not-for boundary present, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_product_positioning.py`, `references/product-positioning-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/positioning-good.md`, `fixtures/positioning-bad.md`.

## Stop / Escalate / Degraded Mode

STOP and escalate if the draft cannot name one audience, one urgent job, and one category, or if a differentiator claim has no proof and no stated proof gap; deliver hypothesis positioning with marked unknowns instead of publishing adjective-heavy claims as fact. Redirect visual identity, tagline, campaign, pricing, and launch-management requests to the owning skill.

If audience or problem evidence is missing, list it as an explicit open item with an owner and an evidence-collection step rather than inventing customer quotes or market size.

**Degraded mode:** if evidence is incomplete, publish a provisional positioning canvas that labels every claim verified, claimed, or unsupported, keeps category language provisional, and states that empirical validation is pending. After lost session context, re-read the supplied draft and current decisions before continuing.

## Gotchas

- A statement that could describe any competitor unchanged is not positioning, however polished the adjectives are.
- The status quo is a real alternative: when interviews show spreadsheets or manual work, position against that first and named incumbents second.