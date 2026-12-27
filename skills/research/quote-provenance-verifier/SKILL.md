---
name: quote-provenance-verifier
description: "Verify participant quotes and attributed insights in qualitative research syntheses against supplied transcripts before external sharing. Checks verbatim fidelity, ellipsis and bracket integrity, speaker and role attribution, distinct-participant counts behind claims like '3 of 10 participants', and consent/anonymization boundaries. Use when a research report, deck, or slide notes present interview quotes and participant counts and someone must confirm each quote is real, attributed to the right speaker, stripped to what consent allows, and not padded by repeating one participant. Do not use for auditing a qualitative codebook, theme structure, or reflexivity framework (route to research/thematic-analysis-auditor); designing interview guides or discussion protocols; synthesizing new themes; or inventing, repairing, or improving participant quotes."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "qualitative-quotes,provenance-check,pseudonym-privacy,speaker-attribution,synthesis-fidelity"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Quote Provenance Verifier

A quote in a deck must be real, spoken by the participant it is attributed to, stripped to what consent allows, and never padded so one voice reads like three. This is a pure-judgment L1 playbook: the discipline is the deliverable, and empirical effectiveness of the procedure is unmeasured. Judgment detail lives in `references/quote-provenance-rubric.md`; load it before assigning severities.

## Inputs

- Research synthesis, report, or slide notes containing quoted passages, speaker labels, and participant-count claims.
- Supplied interview transcripts with participant IDs or pseudonyms, speaker labels (Interviewer vs Participant), and line or timestamp locators.
- Consent and anonymization policy: permitted demographics, whether employer or client names may appear externally, and whether clean-verbatim cleanup (filler removal only) is allowed.
- Participant metadata: the roles and segments the study is allowed to claim.

Missing transcripts, consent registers, or policies are findings, not obstacles to route around.

## Protocol

1. **Inventory.** List every claimed direct quote and attributed paraphrase with its synthesis locator (slide/page/section) and claimed speaker tag. A paraphrase presented as insight still needs a provenance check.
2. **Resolve the source turn.** Using `search_corpus`, locate the passage and identify which speaker turn carries it. If the wording exists only in an interviewer prompt, stop and mark `INTERVIEWER_SPEAKER_MISATTRIBUTION`.
3. **Test fidelity.** Compare character by character. Separate allowed case/punctuation normalization from word changes. Inspect every omitted span behind an ellipsis for dropped negation, hedge, reversal, joke, condition, or scope qualifier. Test that each bracket insertion clarifies a referent without adding a claim.
4. **Test attribution.** Confirm the claimed role, seniority, or segment against supplied participant metadata. Tag anything not evidenced `[UNVERIFIED-ATTRIBUTE]` rather than inheriting the deck's wording.
5. **Test counts.** For claims such as "several users said" or "3 of 10 participants reported", count distinct participant IDs across all supporting turns. Repeated quotes from one participant count once. Restate every count as numerator over the interviewed denominator with IDs listed.
6. **Test the consent boundary.** Check each participant against the consent register for quotation scope and external use. Check the whole deliverable, including speaker lines and footers, for identifiers the policy suppresses.
7. **Assign a verdict** from the rubric's taxonomy, then write the smallest correction: an exact replacement quote with its true locator, a normalized speaker line, or a narrowed count sentence. Never supply wording the participant did not say.
8. **Assemble** the verification matrix, the independence table, the corrections, and the escalations.

## Failure Modes and Anti-Patterns

- **Ellipsis reversal.** Truncating "it finished in two minutes, I was joking" so a quote reads as a complaint. Default `MEANING_SHIFTING_OMISSION`.
- **Interviewer echo.** The interviewer's leading prompt reappearing as participant voice because the deck author read the wrong line.
- **Count inflation by repetition.** One participant quoted on three slides, reported as three users.
- **Count inflation by summation.** Five quotes from two participants summarized as "5 participants".
- **Role inflation.** A small-team title promoted to enterprise buyer because the deck needs a segment.
- **Consent laundering.** Names removed from the quote body but left in the speaker line or slide footer.
- **Silent ASR repair.** Rewriting a misheard word so the "verbatim" quote no longer matches any transcript line.
- **Certifying the rewrite.** The verifier improves the sentence and then declares it clean.
Treating a plausible meaning as sufficient provenance is the root anti-pattern; provenance covers wording, structure, and scope.

## Worked Example

Deck: slide 4 shows `"Export takes forever..." — P02, Finance Ops Manager`; slide 7 shows `"3 participants (P01, P04, P05) said reports are confusing."`

- T02 line 140 (Interviewer): "So would you say export takes forever on large files?"
- T02 line 142 (P02, participant role: Finance Analyst): "Export takes forever — no, kidding, it finished in two minutes, I was joking with Sam."
- P01 line 55: "Reports are confusing to new hires."
- P04 line 20 (Interviewer): "Reports are confusing?" / line 22 (P04): "No, reports are fine for me."
- P05: no transcript supplied.

Verdicts: slide 4 is `MEANING_SHIFTING_OMISSION` (BLOCKER: the ellipsis drops an explicit reversal) plus `ROLE_MISATTRIBUTION` (WARN: Finance Analyst is the recorded role). Slide 7 is `QUOTE_CLUSTER_SAME_PARTICIPANT` once P05 is removed: two of three asserted sources are absent or contrary.

Correction: replace the slide 4 quote with the full T02 line 142 text and role "Finance Analyst", or drop the quote; rewrite slide 7 as "Reports described as confusing for new hires in 1 of 9 interviewed participants (P01)".

## Output Contract

1. **Verdict line first**: `PASS` (no blockers), `NEEDS-REVISION` (WARN only), or `FAIL` (any BLOCKER), with blocker and warn counts.
2. **Quote Verification Matrix**: quote ID | synthesis locator | claimed speaker tag | transcript locator | verdict tag | issue detail and severity.
3. **Participant Independence table**: count claim as written | distinct participant IDs observed | quote count vs unique participant count | corrected sentence.
4. **Corrections**: minimal drop-in replacements for each defective quote, speaker line, and count sentence, each carrying its true locator.
5. **Escalations**: `[ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION: <owner and choice>`. Omit suppressed identifier strings from public-facing output; reference them by participant ID.
6. **Status tags** on every material claim: a verdict tag, `[UNVERIFIED-ATTRIBUTE]`, `[SOURCE-MISSING]`, `[TRANSLATION-CHECK]`, `SPEAKER_ROLE_UNVERIFIED`, or `[UNRESOLVED]`.

## Verification Before Finishing

Before reporting, re-read `references/quote-provenance-rubric.md` and confirm every item:

- Every quoted block carries both a synthesis locator and a transcript locator.
- Every verdict came from an inspected transcript span, not from the synthesis text or memory.
- Every count claim has been restated with a distinct-participant numerator and the interviewed denominator.
- Every BLOCKER has either a correction with a locator or an escalation entry naming a decision owner.
- No scripts were invented, no transcript line was fabricated, and no quote was improved to fit its audience.

If any check is unmet, downgrade the verdict line rather than the finding.

## STOP and Escalation Rules

- **STOP external clearance** on any `NO_QUOTE_CONSENT` or unredacted direct personal identifier; escalate to the research ethics owner.
- **STOP** if transcripts are missing for a cited participant: mark `[SOURCE-MISSING]` and record the quote as unverified. Never infer fidelity from the synthesis.
- **STOP** rather than fabricating a transcript line, a timestamp, or a "cleaned up" sentence that was not spoken.
- **ESCALATE** when interviewer prompts were repeatedly quoted as participant insight, which manufactures evidence of demand.
- **ESCALATE** when the consent register is absent, stale, or silent on external quotation; silence is not permission.
- When halting, emit the escalation line from the Output Contract and leave all other verdicts intact.

## Degraded Mode

- **No speaker labels.** Mark `SPEAKER_ROLE_UNVERIFIED`; do not attribute to a participant until diarization or audio confirms the turn.
- **ASR noise.** Flag recognition uncertainty against supplied timestamps instead of silently repairing words.
- **Translated quotes.** Reconcile with the source-language segment and label the rendering "translated from <language>" with `[TRANSLATION-CHECK]` pending bilingual review.
- **No transcript search capability.** Work turn by turn with plain reads, and state in the verdict line that search coverage was manual and partial.
- **Post-compaction or resumed session.** Re-read the active inputs and the last deliverable from disk, re-verify each surviving verdict against its locator, then continue; never resume from memory of findings.

## Boundaries

This skill verifies provenance of quotes that already exist. It does not generate quotes, restructure a theme framework, judge whether a theme is analytically sound, or audit reflexivity in coding. Route those to the thematic analysis audit skill.
