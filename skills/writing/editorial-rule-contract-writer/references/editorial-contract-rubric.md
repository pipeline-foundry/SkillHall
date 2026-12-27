# Editorial Contract Rubric

Severity grading for an editorial rule contract: **BLOCKER** = contract unusable or unsafe to enforce; **WARN** = contract compiles but will drift or mislead; **INFO** = craft polish.

## 1. Verdict Table

| Check | BLOCKER | WARN | INFO |
|---|---|---|---|
| Tier tags present | Any rule untagged or tag ambiguous (`TIER_A`/`TIER_B` mixed in one row) | Tag present but no stated unit | Tag naming inconsistent across rows |
| Measurable unit | Tier A rule states no unit (word, char, count, exact string, dictionary) | Unit stated, boundary undefined | Unit given but rounding undefined |
| Subjective honesty | Tier B rule presented as machine-verifiable or regex-backed | Tier B lacks `REQUIRES_HUMAN_OR_RUBRIC_REVIEW` label | Anchor scale unanchored |
| Channel scoping | Safety/clarity-critical channel (billing errors, data-loss, security) has no override and inherits playful voice | Override exists but no severity order | Matrix cell left blank rather than `n/a` |
| Boundary pairs | No Before/After for a Tier A rule, or Before cites a rule ID absent from the table | Before/After present but word counts missing | Counts present, no per-sentence split |
| Evidence trace | Exemplar claimed as brand-approved when none was supplied | Exemplar status unlabelled | `ILLUSTRATIVE-ONLY` used without note |
| Numeric claims | Word/sentence counts asserted but not reproducible from the quoted text | Off-by-one in token counting convention | Tokenisation convention undocumented |

## 2. Concrete Failure Modes

1. **Wish dressed as rule.** "Be warm" listed under Tier A with no measurable behaviour. Fails the falsifiability test: two reviewers cannot reach the same verdict.
2. **Overdrive blindspot.** Adjective decomposed into behaviours but not into its failure mode ("warm" → saccharine familiarity). Without the overdrive column the rule has no upper bound and editors overshoot.
3. **Global rule over safety.** A brand-wide "conversational, light, emoji-friendly" rule silently applied to a payment-failure message. Clarity and calm must outrank warmth in any channel where the reader is stressed or losing money.
4. **Brittle grader guidance.** Bans on generic substrings (`key`, `clear`) that fire inside `keyboard`, `clearly`. Guidance must specify word-boundary or exact-phrase matching.
5. **Phrase-list optimism.** A banned-hype word list treated as sufficient for "no hype". Paraphrased hype ("unbelievable breakthrough") evades exact matching; the contract must say so in the Tier B row.
6. **Invented cause.** Before/After examples asserting a failure cause (expired card) with no processor evidence. Editorial rules govern wording, never facts.
7. **Count theatre.** "Shorter sentence" written in place of an actual token count, or counts that do not match the quoted string.

## 3. Anti-Patterns

- **Regex realism:** claiming a regex "detects tone".
- **Severity flattening:** every violation graded the same, so a typo in a policy page equals an insulting error message.
- **Adjective stacking:** three synonyms per rule (`clear, crisp, lucid`) with no distinct behaviour for each.
- **Orphan rule IDs:** IDs referenced in examples or the matrix but never defined in the rule table.
- **Unlabelled anchors:** a 1–5 warmth scale with no exemplar text at 1, 3, and 5.
- **Channel leakage:** the same rule ID scoped to "all channels" while the matrix contradicts it.

## 4. Quality Checklist

- [ ] Every adjective has a triplet: reader effect, concrete behaviour, overdrive failure mode.
- [ ] Every rule row has exactly one tier tag and one measurable unit or an explicit judgment label.
- [ ] Tier B rules carry `REQUIRES_HUMAN_OR_RUBRIC_REVIEW` and never a regex.
- [ ] Channel override matrix names severity order for safety-critical channels.
- [ ] Every Tier A rule has a Before/After pair; Before names the exact rule ID it breaches.
- [ ] Word counts are computed from the quoted text and sum to the stated total.
- [ ] Exemplars not supplied are marked `[NEED-EXEMPLARS]` and anchors `ILLUSTRATIVE-ONLY`.
- [ ] Proposed brand policy (banned terms, spelling standard) is labelled `[PROPOSED]` pending owner sign-off.
- [ ] Grader guidance uses word-boundary or exact-phrase matching, never bare substrings.
- [ ] No rule claims a cause or fact not present in supplied source material.

## 5. Edge Cases

- **Mixed channel content:** a support macro quoted inside a marketing article inherits the stricter channel's rules.
- **Multi-sentence snippet:** a 40-word snippet of two 20-word sentences passes a 25-word per-sentence cap and fails a 25-word per-snippet cap; state which unit applies.
- **Abbreviations in sentence splitting:** periods in `e.g.`, `Inc.`, `v1.2` must not create phantom sentences when counting.
- **Quoted text and quoted speakers:** banned words inside a direct customer quote are evidence, not brand voice; scope exclusions explicitly.
- **Non-Latin and CJK copy:** word counts based on whitespace do not apply; require the channel to state its counting method or fall back to judgment review.
- **Accessibility plain-language mandates:** where a legal or accessibility standard sets a stricter ceiling, that ceiling wins over brand tone.
- **Brand voice evolving mid-contract:** version the contract and state the supersession date rather than editing rules in place silently.
