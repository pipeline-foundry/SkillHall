# Claim-to-Source Scope Rubric

Severity-graded judgment rubric for verifying that a cited source actually supports
the scope, sample, date, metric, and strength of a draft claim.

## Severity Bands

| Band | Meaning | Action |
| :--- | :--- | :--- |
| **BLOCKER** | Claim is false or unverifiable as written. | Refuse to sign off; rewrite or drop the citation. |
| **WARN** | Claim is defensible only with added qualification. | Narrow the wording before submission. |
| **INFO** | Cosmetic or stylistic fidelity issue. | Optional tidy-up; log it, do not block. |

## BLOCKER Failure Modes

- **Universality inflation** — source studied a handful of cases; claim says "all",
  "every", "always", or "in production".
- **Environment transplant** — synthetic, localhost, or lab-internal result presented
  as field behavior.
- **Metric substitution** — source reports p99 or mean; claim states "latency" or a
  p50 number.
- **Fabricated or reassigned quote** — quoted text does not appear verbatim in the
  named source, or appears in a different document.
- **Percentage without denominator** — "92% of enterprises" with no survey scope,
  respondent count, or year.
- **Date conflict** — source predates the version, release, or policy the claim
  describes, and the claim uses present tense.

## WARN Failure Modes

- Missing sample size (n) where generalization strength matters.
- Missing causal qualifier: correlational source rendered as "causes" or "drives".
- Population drift: proxies (students, synthetic benchmarks, one region) generalized
  to a different population without a stated bridge.
- Composite statistics flattened into a single number with no dispersion measure.
- Secondary paraphrase presented as the primary source's own position.
- Scope creep in title or abstract inherited from the cited paper's own overreach.

## INFO Failure Modes

- Citation points to a section that has since been renumbered.
- Quote is accurate but trimmed in a way that drops a nuance footnote.
- Author or institutional name spelled inconsistently with the source.

## Anti-Patterns in the Verifier's Own Work

- **Rubber-stamping** — marking a pair SUPPORTED without reading the source
  sentence that carries the number.
- **Summary trust** — accepting the draft's own gloss of a source instead of the
  source text.
- **Verdict without locators** — any finding lacking both a draft locator and a
  source locator is unactionable; discard it.
- **Silent fix** — rewriting claims without recording the original verdict.
- **Hedging theater** — adding "may" and "potentially" to a claim the source does
  not support at all, instead of marking it unverified.
- **Over-flagging** — demanding primary sources for claims the draft already tags
  as secondhand.

## Quality Checklist (run before emitting)

1. Every claim-citation pair has an ID and both locators.
2. Exactly one verdict per pair, from the fixed vocabulary.
3. Verdicts are justified by quoted source text, not by inference.
4. Narrowed wording preserves the draft's intent while matching source scope.
5. Unreachable sources are tagged, never guessed.
6. No verdict rests on a source the verifier did not open.

## Edge Cases

- **Self-citation loop**: draft cites a prior internal report that cited the same
  claim; treat the chain endpoint, not the echo, as the source.
- **Retracted or superseded source**: verdict is STALE_CITATION even if the number
  matches, and the retraction must be named.
- **Conflicting sources**: report both; do not average them into one verdict.
- **Quoted table value**: verify units and column header, not just the digits.
- **Translated source**: verbatim quote checks apply to the translation used, and
  the translation edition must be recorded.
- **Living documents**: a doc that mutates (wiki, RFC draft) needs an access date
  and a section anchor.
- **Paywalled but abstracted**: abstract-only access supports at most a WARN
  verdict, never SUPPORTED for a quantitative claim.