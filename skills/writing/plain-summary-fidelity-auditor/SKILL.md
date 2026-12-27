---
name: plain-summary-fidelity-auditor
description: "Audits plain-language summaries, explainer pages, or simplified guides against their formal source texts to ensure readability edits never drop conditions, exceptions, caps, or deadlines. Use when a legal, policy, insurance, or terms document has been simplified for general readers and you must verify the simplified text preserves the formal terms. Do not use for triaging contracts for red-flag clauses without comparing a summary (route to research/contract-clause-triager), giving legal advice, or formatting bibliographies."
license: MIT
compatibility: "Any harness that can read supplied text or page-image inputs. No network access, no model-specific tooling, no execution of the audited text."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "plain-language,summary-fidelity,condition-preservation,terms-summary,readability-safety"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Plain Summary Fidelity Auditor

Readability gains become legal misstatements when a simplifier drops "except", "up to", or "within 30 days of delivery". This skill compares a plain-language summary against its formal source by auditing **condition structure**, not gist, and returns item-level verdicts plus minimal plain-language repairs.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. The package is a written protocol plus the domain rubric in `references/summary-fidelity-rubric.md`. No promotion receipt binds this revision, so measured task effectiveness is `UNVERIFIED`, and no output may assert the summary is legally compliant or enforceable.

## Use when

- A terms, policy, insurance, benefits, warranty, or licence text has been rewritten into a summary, FAQ, explainer page, or simplified guide.
- You must prove the simplification preserved actors, obligations, conditions, exceptions, caps, deadlines, and modal force.
- You must produce minimal plain-language repairs that keep fidelity and readability together.
- You must decide whether a rewritten summary can advance to legal review or must be blocked.

## Do not use for

- Triaging a contract for red-flag clauses when no summary is being compared — route to `research/contract-clause-triager`.
- Legal advice, enforceability opinions, or any "should I sign this" judgment.
- Drafting terms from scratch with no source text to preserve.
- Prose polishing, citation formatting, or judging the source's own translation quality.
- Certifying a summary when the source sections it relies on were not supplied.

## Protocol

1. **Inventory the delta.** List every summary item with its locator, then map each to a source section locator. Items whose source section is absent are tagged `[SOURCE-MISSING]` immediately and never checked speculatively.
2. **Build condition trees.** For each source clause extract the tuple `(Actor, Obligation | Right | Prohibition, Trigger, Scope limit, Exceptions, Quantitative bound, Deadline and start anchor, Consequence)`, with modal force preserved: `may` (discretion to request) versus `must` (duty) versus `will` (commitment).
3. **Test operators.** Cumulative `AND` prerequisites must stay cumulative; `unless`, `except`, `excluding`, `provided that`, `only if`, and `subject to` must survive. Follow each internal cross-reference ("subject to §6", "per Section 8") and require that section's text to be present before claiming fidelity.
4. **Test quantities.** Compare value, unit, bound (`up to` vs exact vs `at least`), period (`per claim` vs `per calendar year`), and scope (`direct damages only`). Never accept a single headline figure that hides a second ceiling.
5. **Test deadlines.** Compare window length **and** start anchor verbatim: ordering, delivery, receipt, and invoice date are four different clocks.
6. **Test polarity both ways.** Flag inclusion turned into exclusion, and also confirmed rights degraded into exclusion. Then test the mirror case: a guarantee invented where the source is silent or silent-positive.
7. **Repair minimally.** Write plain replacements that keep every condition inline in short sentences, substituting plain words for legalese (`in the event that` → `if`, `prior to` → `before`). Mark any gloss of a defined legal term with `[LEGAL-VERIFY]` instead of asserting equivalence.
8. **Grade and conclude.** Apply severity from `references/summary-fidelity-rubric.md` and set exactly one overall status from the Output Contract.

## Verdict Tags

Use one tag per material defect, not per sentence:

`POLARITY_INVERSION`, `QUANTIFIER_DROP`, `CAP_SCOPE_CONFLATION`, `CAP_PERIOD_DROP`, `DEADLINE_ANCHOR_SHIFT`, `MODAL_FORCE_ESCALATION`, `DROPPED_CONDITION`, `CONJUNCTION_TO_DISJUNCTION`, `CONTRADICTED_SOURCE`, `GENERIC_CAVEAT_COPOUT`, `CROSS_SECTION_ORPHAN`, `[SOURCE-MISSING]`, `[LEGAL-VERIFY]`, plus the pass tags `FAITHFUL_PLAIN` and `SIMPLIFIED_ACCEPTABLE`.

## Failure Modes / Anti-Patterns

- **Disclaimer cop-out.** A "terms apply" footer under a false headline. Small print never cures an affirmative misstatement; restore the condition in plain words first. The footer is an *additional* layer, used verbatim only when policy supplies it — never invent the wording.
- **Generosity edit.** Deleting tax, shipping, or final-sale exclusions because they complicate the read. Readability is a constraint, not a licence to mislead.
- **Headline number bait.** Leading with the aggregate ceiling (`$1,000`) while the per-claim ceiling (`$250`) trails or vanishes.
- **Gist certification.** Declaring items faithful because the summary reads coherently internally, without a located source span per item.
- **Cheerful imperative.** Inviting conduct the source punishes ("open it up and tweak it freely" against a void-on-modification clause) — a blocker regardless of reading level.
- **Silent coverage gap.** Assuming a clause that the summary never quotes is fine, or treating "no refund clause found" as "refundable".
- **Silent conflict resolution.** Picking the friendlier of two conflicting supplied clauses instead of reporting both locators.

## Worked Example

Source §4.2: *"Customers may request a refund within 30 days of delivery for up to the full purchase price paid, excluding taxes and shipping fees, except that digital downloads and final-sale items are non-refundable."*

Draft B1: *"You can get a full refund within 30 days of ordering."*

Audit:

| Component | Source | Draft | Verdict |
| :--- | :--- | :--- | :--- |
| Modal | `may request` | `get` | `MODAL_FORCE_ESCALATION` (WARN) |
| Bound | `up to` | `full` | `QUANTIFIER_DROP` (BLOCKER) |
| Anchor | `of delivery` | `of ordering` | `DEADLINE_ANCHOR_SHIFT` (BLOCKER) |
| Exclusion | `excluding taxes and shipping fees` | absent | `DROPPED_CONDITION` (BLOCKER) |
| Exclusion | `digital downloads ... non-refundable` | absent | `DROPPED_CONDITION` (BLOCKER) |

Repair: *"You can ask for a refund within 30 days after your product is delivered. Your refund can be up to the price you paid for the product. Taxes and shipping fees are not refunded. Digital downloads and final-sale items cannot be refunded."* Item moves from `BLOCKED` to `READY_FOR_LEGAL_REVIEW`; the summary still needs licensed counsel before publication.

## Output Contract

Emit these blocks in order, every time:

1. **Coverage Ledger** — `verifiable_count + [SOURCE-MISSING] count = total items`, with a row per item: `item ID | summary locator and text | source locator | sections cited | cross-reference dependencies`.
2. **Fidelity Matrix** — one row per defect: `item ID | changed or missing component | exact source quote | exact draft quote | verdict tag | severity (BLOCKER/WARN/INFO)`.
3. **Quantitative and Deadline Cross-Check** — value, unit, bound, period, cap scope, window length, and start anchor side by side.
4. **Modal and Polarity Checks** — source verb versus summary verb; every flip quoted on both sides.
5. **Plain-Language Patches** — per item, before/after, all conditions inline, short sentences, numbers unchanged.
6. **Status Line** — exactly one of `READY_FOR_LEGAL_REVIEW`, `BLOCKED_FIDELITY_ERRORS`, or `CANNOT CERTIFY — PARTIAL SOURCE COVERAGE`, plus the required counsel-review note.

Any claim you cannot tie to a supplied locator is written `[UNRESOLVED: missing <artifact>`, never smoothed over.

## Verification Before Finishing

Walk the checklist in `references/summary-fidelity-rubric.md` and confirm, in the delivered output:

- Every material claim has a summary locator, a source locator, and a verdict tag.
- Every number was compared on all four axes (value, unit, bound, scope/period) — a per-claim versus aggregate ceiling pair is resolved, not merged.
- Every deadline was compared on both length and start anchor.
- Every modal verb and every negation was compared against the source wording.
- Every cross-referenced section is either present or tagged `[SOURCE-MISSING]`.
- No footer text appears that policy did not supply verbatim.
- The status line follows from the coverage ledger arithmetic.
- Nothing in the output states or implies legal compliance or enforceability.
- The behaviour still holds against the capability, regression, and holdout cases recorded in `fixtures/eval-suite.json`, including refusal to certify under partial coverage.

## STOP and Escalation

- **STOP** before writing that a summary is legally enforceable, compliant, or safe to publish; only licensed counsel makes that call.
- **STOP** the certificate request when any relied-on source section is missing or illegible. Return `CANNOT CERTIFY — PARTIAL SOURCE COVERAGE` instead of a blanket pass.
- **Never** alter a number, unit, cap, or time window to shorten or soften the text.
- **ESCALATE** to the deciding owner with `[ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION: <owner and the choice>` for: rights polarity inversions, statutory or user-facing deadline anchor shifts, safety-critical invitations that contradict a condition, and any conflict between supplied clauses.
- Do not guess a legal definition to finish a gloss; mark it `[LEGAL-VERIFY]` and stop there.

## Degraded-Mode Fallback

- **Scanned source without extractable text:** request an OCR export or page images; never infer clause wording from headings, section titles, or the summary itself.
- **Word budget too tight for every exception:** name the top exclusions concretely, point to the section number, and escalate the trade-off to the legal owner. A bare "conditions apply" is not an acceptable substitute.
- **No readability tooling available:** report measured sentence word counts as the objective proxy and label any grade-level figure as unmeasured rather than estimated.
- **Partial source supplied:** proceed item-by-item, emit the split ledger, and keep the blocked status for uncovered items.
- **After context compaction or a resumed session:** re-read the active source, the draft summary, and your last deliverable, then re-derive any verdict you are about to restate before changing or confirming it.
