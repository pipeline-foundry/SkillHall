# Summary Fidelity Rubric

Reference for `plain-summary-fidelity-auditor`. Grades the delta between a formal source clause and its plain-language summary. A summary is a *derivative work of meaning*, not a paraphrase exercise: any change to a condition, bound, actor, or modal verb is a fidelity defect even when the reading level improves.

## Severity Grading

| Severity | Meaning | Examples | Disposition |
| :--- | :--- | :--- | :--- |
| **BLOCKER** | Summary asserts a right/limit the source does not give, or removes one it does. Reader acts on false information. | Inverted exclusion, invented guarantee, cap overstated, statutory deadline moved earlier. | Never publish. Overall status `BLOCKED_FIDELITY_ERRORS`. |
| **WARN** | Meaning is incomplete but not affirmatively false at the sentence read alone; risk depends on reader inference. | Softened modal (`may`→`can` where discretion matters), dropped secondary exception, vague "conditions apply" tail. | Must be repaired inline before legal review; repair wording supplied. |
| **INFO** | Faithful with a defensible plain-language compression; no decision changes for a reasonable reader. | Merged duplicate sentences, legalese→plain substitution, split long sentence. | Record as `SIMPLIFIED_ACCEPTABLE` with the omission listed. |

Rule of thumb: if a reader could *reasonably rely* on the summary to make a claim, a decision, or miss a window and the answer differs from the source, it is at least WARN and usually BLOCKER.

## Concrete Failure Modes

1. **`POLARITY_INVERSION`** — denial becomes permission ("non-refundable" → "14-day money-back") or coverage becomes exclusion. BLOCKER.
2. **`QUANTIFIER_DROP`** — "up to $100" → "$100"; "at least" → exact; "not exceeding" → "limited". BLOCKER when it raises expectation.
3. **`CAP_SCOPE_CONFLATION`** — per-claim and per-annum ceilings merged into one headline number. The reader loses the lower ceiling. BLOCKER.
4. **`CAP_PERIOD_DROP`** — aggregate period ("per calendar year", "per policy term") omitted, making a yearly cap read as lifetime. BLOCKER.
5. **`DEADLINE_ANCHOR_SHIFT`** — clock start moves (order vs delivery vs receipt vs invoice) or window length changes. BLOCKER when it shortens a reader window; WARN when it lengthens one.
6. **`MODAL_FORCE_ESCALATION`** — `may request` → `will receive`; `may` (discretion to ask) → `can` (entitlement); `should` → `must`. BLOCKER on rights, WARN on obligations only where an equivalent duty remains.
7. **`DROPPED_CONDITION`** — a conjunctive prerequisite silently removed so "registered" replaces "registered within 60 days". BLOCKER when the drop widens eligibility.
8. **`CONJUNCTION_TO_DISJUNCTION`** — cumulative AND rewritten as either/or. BLOCKER.
9. **`CROSS_SECTION_ORPHAN`** — summary relies on a clause that itself says "subject to §6" while §6 is not supplied. Unverifiable, not faithful.
10. **`CONTRADICTED_SOURCE`** — positive claim with no source basis at all; highest-priority repair target.

## Anti-Patterns

- **Disclaimer cop-out**: a footer "terms apply" bolted under a false headline. Adding small print never cures an affirmative misstatement; restore the condition in plain words first.
- **Generosity edit**: shortening by deleting tax/shipping/final-sale exclusions because they complicate the read. Readability is a constraint, not a license.
- **Headline number bait**: leading with the largest figure (`$1,000`) while the per-claim ceiling (`$250`) trails or disappears.
- **Invented footer**: writing your own "Summary only — full terms govern" wording when policy did not supply it verbatim.
- **Glossary smuggling**: glossing a defined legal term ("consequential (indirect)") as settled fact without marking it for counsel verification.
- **Cheerful imperative**: "Open it up and tweak it freely!" where the source voids the warranty for modification.
- **Gist certification**: certifying all items from the summary's own coherence instead of checking each item against a located source span.

## Quality Checklist

- [ ] Every material claim carries: summary locator, source locator, and one verdict tag.
- [ ] Every number cross-checked for value, unit, bound (`up to`/exact/`at least`), period, and scope (per-claim vs aggregate).
- [ ] Every deadline cross-checked for length **and** start anchor verbatim from source.
- [ ] Every source modal verb compared with the summary verb; escalations named.
- [ ] Every exception, condition, and "unless"/"except"/"provided that" preserved or explicitly flagged.
- [ ] Cross-references inside cited clauses checked for supplied text; missing ones tagged, not assumed.
- [ ] Footer present only if supplied verbatim; never invented.
- [ ] Rewrite verified to keep all conditions inline while staying short-sentence and plain.
- [ ] Overall status justified by the coverage math (verifiable + missing = total).
- [ ] No statement that the summary is legally compliant or enforceable.

## Edge Cases

- **Partially supplied source**: split verdicts per item and print the accounting identity. A blanket "all faithful" is forbidden.
- **Source absence of a right**: "no refund clause found" is not the same as "refundable"; both directions of the polarity test matter.
- **Nested quantifiers**: "$250 per claim, up to $1,000 per year, direct damages only" carries three separate distortions; report each on its own line.
- **Conflicting supplied clauses**: report both locators and escalate the conflict; never silently pick the friendlier reading.
- **Time-of-request ambiguity**: if source says "30 days of delivery" and the draft says "30 days", that is a shifted anchor, not a stylistic trim.
- **Registration/service conditions**: eligibility chains are cumulative even when the source phrasing is one sentence.
- **Safety-critical invitations**: any instruction that encourages conduct the source punishes is a BLOCKER regardless of readability score.
- **Non-English source**: audit against the translation supplied; flag translation provenance as unverified rather than asserting the original's meaning.
