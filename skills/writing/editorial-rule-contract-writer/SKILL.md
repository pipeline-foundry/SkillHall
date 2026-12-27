---
name: editorial-rule-contract-writer
description: "Translates vague brand voice and tone guidelines into falsifiable editorial rule contracts, separating deterministic lintable rules from subjective voice judgment with concrete boundary examples and channel severity overrides. Use when a style guide says 'be bold, warm, and clear' or 'sophisticated but approachable' and editors or models apply it inconsistently. Do not use for linting a manuscript's heading structure and footnote syntax (route to writing/structure-style-linter), editing filler out of a single article directly (route to writing/anti-slop-editor), or writing marketing campaigns."
license: MIT
compatibility: "Portable Markdown; no runtime dependencies. Layer 1 static contract verification only."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "editorial-contract,style-rules,voice-tone-spec,falsifiable-criteria,brand-voice"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Editorial Rule Contract Writer

A style rule you cannot test is a wish, not a contract. This skill converts brand adjectives into a two-tier rule contract: deterministic rules a linter can decide, and subjective rules a named human review method scores. Subjective taste is never dressed up as machine-checkable. Layer 1 static contract verification only; empirical effectiveness is unmeasured.

## Use when / Do not use for

**Use when**
- A brand voice guide is a pile of adjectives ("bold, warm, unpretentious") and writers or models apply it differently every time.
- Someone needs to know which style rules can be automated and which cannot.
- A single tone is being applied across channels that carry different risk (marketing blog vs payment-failure message vs security alert).
- An AI writing agent needs a style spec with pass/fail criteria instead of vibes.
- Existing exemplars appear to contradict the written style guide and the conflict needs to be surfaced.

**Do not use for**
- Linting manuscript structure: heading hierarchy, footnote syntax, table formatting.
- Copy-editing one article's filler, cadence, or slop in place.
- Writing marketing copy, headlines, or campaign concepts.
- Auditing citations or factual sourcing in a research paper.
- Choosing fonts, typography, or visual design systems.

## Protocol

### 1. Intake and scope lock
Collect the voice guide text or stakeholder adjectives, the channels covered, any hard constraints already mandated (reading level ceiling, forbidden claims, regional spelling standard), and 3–5 approved exemplar passages. Record what was **not** supplied — missing exemplars are a first-class finding, not a gap to fill by invention.

### 2. Adjective decomposition
For each adjective write a triplet:
- **Intended reader effect** — what the reader should feel or do.
- **Concrete linguistic behaviours** — the constructions that produce it (second person, lead-with-outcome ordering, active verbs).
- **Overdrive failure mode** — what the adjective becomes when overdone. "Warm" becomes saccharine fake familiarity with repeated first-name use and exclamation marks; "bold" becomes ALL CAPS hype and unverified superlatives; "direct" becomes curt blame that drops necessary context.

No triplet, no rule. The overdrive column is what bounds the rule from above.

### 3. Tier split
Assign every rule exactly one tier tag.

**`TIER_A_LINTABLE`** — decidable by counting or matching, with the unit stated in the rule itself:
- Spelling standard (`en-US` vs `en-GB`) with the specific variant pairs listed.
- Banned or mandated phrase lists, exact strings, with case sensitivity stated (`contains` vs `contains_ci`).
- Sentence or snippet length ceilings as explicit token counts (`<= 25 words per sentence`).
- Punctuation budgets (`<= 1 ! per paragraph`, `0 ! in error messages`).
- Verbatim product capitalisation.

**`TIER_B_SUBJECTIVE`** — carries the label `REQUIRES_HUMAN_OR_RUBRIC_REVIEW` and a named scoring method: humour quality, warmth fit for context, metaphor originality, brand attitude. A Tier B rule never gets a regex, a heuristic score, or a claim of automated detection.

### 4. Channel override matrix
Build a matrix of channels by rule. State a severity order explicitly: where clarity, legal accuracy, accessibility, or safety is at stake, those outrank warmth and personality. A playful global voice yields to plain directness in billing errors, data-loss warnings, and security alerts. Mark a cell `n/a` rather than leaving it blank, so silence is never read as permission.

### 5. Lexical lists with match semantics
Write a Prefer list and an Avoid list using exact strings, and state how each is matched. Warn in the contract that exact phrase bans catch only listed strings: paraphrased hype ("unbelievable breakthrough") evades a banned-word list and must be caught by the Tier B review, not pretended away.

### 6. Boundary pairs
For every Tier A rule, author a Before / After pair:
- **Before** names the exact rule ID it breaches and is quoted verbatim.
- **After** passes.
- **Why** states computed numbers — token counts per sentence, punctuation occurrences — never "shorter" or "tighter".

Counts must reproduce from the quoted text. If a count does not add up, the example is wrong, not the count.

### 7. Grader guidance
Give the person or system enforcing the contract non-brittle assertions: word-boundary or exact-phrase matching, never a bare substring that fires inside `keyboard` for `key`. Scope each assertion to the channel where it applies. For Tier B rules, supply a 1–5 anchored scale where 1, 3, and 5 carry exemplar text; anchors without supplied exemplars are tagged `ILLUSTRATIVE-ONLY`.

### 8. Contract audit
Before delivering, re-read the contract as an adversarial editor and confirm each item in **Verification Before Finishing** below.

## Failure Modes / Anti-Patterns

| Anti-pattern | Why it fails |
|---|---|
| RegEx realism | Claiming a pattern "detects tone". Tone is Tier B by construction. |
| Untiered rule | A rule with no tag cannot be enforced or scoped, so it is a wish. |
| Global voice over safety | Playful copy in a payment-failure message reads as mockery at the moment the reader is losing money. |
| Substring bans | `key`, `clear`, `fit` fire inside `keyboard`, `clearly`, `profit`; the contract becomes noise. |
| Phrase-list optimism | Treating a banned-word list as a complete definition of "no hype". |
| Invented cause | Examples asserting why something failed without supplied evidence. Editorial rules govern wording, never facts. |
| Count theatre | "Shorter sentence" written where a token count was required, or counts that do not match the quote. |
| Orphan rule IDs | Example names `R-03` but the table never defines it. |
| Unlabelled anchors | A 1–5 scale with no text at the anchor points. |
| Severity flattening | Every violation graded alike, so a typo ranks with an insulting message. |
| Silent policy | Brand-specific banned terms presented as settled company policy without owner sign-off. |

## Worked example

Adjectives: *warm, direct, no hype*. Channels: marketing blog and payment-failure error message. Constraints supplied: `en-US` spelling; banned terms `revolutionary`, `game-changing`, `world-class`; `<= 25 words per sentence` in error messages; exclamation marks `<= 1 per paragraph` in the blog and `0` in errors. No exemplars supplied.

Extract of the resulting contract:

- **R-01 `TIER_A_LINTABLE`** — `en-US` spelling; UK variants forbidden, whole-word match (`\bcolour\b`). All channels.
- **R-02 `TIER_A_LINTABLE`** — banned terms `revolutionary|game-changing|world-class`, case-insensitive whole-word, count `0`. All channels.
- **R-03 `TIER_A_LINTABLE`** — `<= 25 words per sentence`. Error messages only.
- **R-04 `TIER_A_LINTABLE`** — `!` budget: blog `<= 1 per paragraph`; errors `0`.
- **R-05 `TIER_B_SUBJECTIVE` / `REQUIRES_HUMAN_OR_RUBRIC_REVIEW`** — warmth without fake familiarity, 1–5, anchors `ILLUSTRATIVE-ONLY` pending exemplars `[NEED-EXEMPLARS]`.

Override matrix row, error channel: clarity outranks warmth — no jokes, no emojis, no exclamation marks; state what happened neutrally; name a cause only if the processor supplied one; give one concrete next action.

Boundary pair, error channel:

*Before* — "Oops! Your payment failed because you used an old card, please try our revolutionary checkout!"
Breaches R-04 (two `!`, budget 0), R-02 (`revolutionary`), and asserts a cause not supplied. Length passes: 15 words, under the R-03 ceiling.

*After* — "We couldn't process your payment. Please check your card details or try another payment method."
15 words in two sentences (5 and 10), zero `!`, no banned terms, cause left unasserted.

## Output Contract

Deliver one Markdown document containing, in order:

1. **Scope and evidence status** — channels covered, constraints supplied, exemplars supplied or `[NEED-EXEMPLARS]`.
2. **Adjective decomposition table** — adverb/behaviour/overdrive columns for every adjective.
3. **Rule contract table** — rule ID, text, tier tag, measurable unit or judgment label, channel scope.
4. **Channel override matrix** — channels by rule, with the severity order stated in prose above the table.
5. **Prefer / Avoid lexical lists** — exact strings plus match semantics for each list.
6. **Boundary pairs** — Before / After / Why per Tier A rule, with computed counts.
7. **Tier B review method** — scale, anchor text, and anchor provenance labels.
8. **Open items** — proposed policy awaiting owner sign-off, missing evidence, contested exemplars.

Every proposed brand policy is tagged `[PROPOSED]`. Every unsupported exemplar anchor is tagged `ILLUSTRATIVE-ONLY`. Never present either as settled.

## Verification Before Finishing

Check against `references/editorial-contract-rubric.md` and confirm:

- [ ] Every adjective has all three triplet columns, including an overdrive failure mode.
- [ ] Every rule has exactly one tier tag and either a measurable unit or the `REQUIRES_HUMAN_OR_RUBRIC_REVIEW` label.
- [ ] No Tier B rule carries a regex, heuristic score, or automated-detection claim.
- [ ] Safety, legal, or accessibility-critical channels carry an explicit override that outranks brand personality.
- [ ] Every Tier A rule appears in at least one boundary pair, and each Before cites a rule ID present in the table.
- [ ] Every numeric claim reproduces from the quoted text.
- [ ] Supplied versus invented evidence is distinguishable by tag alone.
- [ ] Grader guidance uses whole-word or exact-phrase matching throughout.
- [ ] No rule asserts a cause or fact absent from the supplied material.

## STOP and Escalation

- **STOP** before stating or implying that subjective voice quality is deterministically guaranteed. Label it Tier B and move on.
- **STOP** before writing brand-specific forbidden terms as if company policy mandated them; mark them `[PROPOSED]` and escalate to the brand owner.
- **STOP** and escalate when a requested rule conflicts with clarity, legal accuracy, accessibility, or safety. The stricter standard wins; the conflict is reported, not silently resolved.
- **STOP** and escalate when the guide contradicts itself or contradicts the approved exemplars and no owner is available to arbitrate.
- **STOP** when no exemplar passages are supplied for a Tier B rule and the requester expects numeric scoring; report that anchors are illustrative only.
- Record every escalation in the **Open items** section rather than dropping the rule.

## Degraded-Mode Fallback

When inputs are incomplete, deliver a reduced contract and name the reduction explicitly:

- **No exemplars supplied** — ship Tier A rules fully; mark all Tier B anchors `ILLUSTRATIVE-ONLY` and list exemplars as the blocking open item.
- **No channel list supplied** — scope every rule to "all channels", add the override matrix skeleton with an explicit `n/a` placeholder, and flag channel scoping as unresolved.
- **Only adjectives, no guide text** — build the decomposition from the adjectives alone, mark behaviour columns `[PROPOSED]`, and state that no source policy was available.
- **Conflicting guide and exemplars** — present both readings side by side, mark the contested rule `[CONFLICT]`, and escalate for arbitration instead of choosing silently.
- **Channel with no measurable unit available** (non-whitespace languages, mixed CJK/Latin copy) — fall back to judgment review with a stated method instead of imposing a token count that does not hold.
- **No verification possible** — state plainly that only Layer 1 static checks were performed and empirical effectiveness is `UNVERIFIED`.
