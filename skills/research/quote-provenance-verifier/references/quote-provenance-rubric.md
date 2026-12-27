# Quote Provenance Rubric (L1 Playbook)

Grading scale, failure taxonomy, checklist, and edge cases for judging whether a participant quote in a research synthesis is publishable. Load this file when assigning a severity to a finding or when a quote is borderline.

## Severity Scale

| Severity | Meaning | Required action |
| :--- | :--- | :--- |
| **BLOCKER** | Quote cannot ship externally as written; the claim is false, unattributable, or a consent/privacy violation. | Emit `[ESCALATE]`, withhold clearance for that quote, supply the minimal replacement. |
| **WARN** | Quote survives but a reader would be misled about strength, scope, or emphasis. | Report the defect, propose a corrected rendering, let the owner decide. |
| **INFO** | Cosmetic or documentation-level difference with no change of meaning. | Note it for the record; no approval needed. |

## Verdict Taxonomy and Default Severity

| Verdict | Default severity | Trigger |
| :--- | :--- | :--- |
| `VERBATIM_MATCH` | INFO (clean) | Every content word traces to one participant turn. |
| `MINOR_FORMAT_DIFF` | INFO | Case, punctuation, or contraction expansion only; no word added or removed. |
| `ALTERED_QUOTE` | WARN if synonym-level, BLOCKER if it changes a subject, object, or quantity | Words edited beyond supplied cleanup policy. |
| `MEANING_SHIFTING_OMISSION` | BLOCKER | Ellipsis removes a negation, hedge, reversal, joke, condition, or scope qualifier. |
| `INTERVIEWER_SPEAKER_MISATTRIBUTION` | BLOCKER | The quoted words were spoken by the interviewer as a prompt or summary. |
| `ROLE_MISATTRIBUTION` | WARN when the role is decoration, BLOCKER when the role is the analytic claim | Claimed role or seniority contradicts participant metadata. |
| `QUOTE_CLUSTER_SAME_PARTICIPANT` | BLOCKER when the deck claims N participants | Several quotes reduce to fewer distinct participant IDs than claimed. |
| `PRIVACY_POLICY_BREACH` | BLOCKER | Real name, employer, client name, small-team title, or precise location appears where policy requires pseudonyms. |
| `NO_QUOTE_CONSENT` | BLOCKER | Consent register forbids external quotation for that participant. |
| `[SOURCE-MISSING]` | BLOCKER for external use | No transcript supplied for the cited participant; never infer fidelity from the synthesis text. |
| `[TRANSLATION-CHECK]` | WARN | Translated quote not reconciled with the source-language segment. |
| `SPEAKER_ROLE_UNVERIFIED` | WARN | Transcript lacks speaker labels; attribution is provisional. |

## Concrete Failure Modes

1. **Ellipsis reversal.** `"Export takes forever..."` truncated from `"Export takes forever — no, kidding, it finished in two minutes."` The omitted clause negates the kept clause.
2. **Interviewer echo as insight.** The interviewer's leading prompt `"So it is basically unusable?"` reappears in the deck labelled as a participant voice.
3. **Count inflation by repetition.** Three slides quote P03; the deck says three users reported the theme.
4. **Count inflation by summation.** Five quotes from two participants are reported as "5 of 10 participants".
5. **Role inflation.** "Wellness app", "cloud platform" becomes "enterprise SaaS"; "analyst" becomes "director".
6. **Consent laundering.** Real employer names stripped from the quote body but left in the speaker line or slide footer.
7. **Silent ASR repair.** The verifier rewrites an obviously misheard word instead of flagging uncertainty, so the "verbatim" quote no longer matches any transcript line.
8. **Definitional slippage.** "Agreed", "confirmed", and "all participants" used for what transcripts record as a single hedged comment.

## Anti-Patterns

- Treating a phrase appearing in both an interviewer prompt and a participant turn as participant evidence without resolving which turn is the source.
- Counting rows in the deck instead of distinct participant IDs in the transcripts.
- Accepting a paraphrase as a quote because the meaning "is basically right"; provenance covers wording, structure, and scope.
- Editing a quote to read better and then certifying it clean.
- Reporting a quote as verified when the transcript was supplied only for a different participant.
- Marking a consent breach as a WARN to keep the release timeline.

## Quality Checklist

- [ ] Every quoted block has a synthesis locator and a transcript locator (line or timestamp).
- [ ] Each quote resolves to exactly one participant turn, and that turn is not an interviewer prompt.
- [ ] Omitted spans were inspected, not assumed; no negation, hedge, or reversal dropped.
- [ ] Bracket insertions clarify reference only; they add no claim the participant did not make.
- [ ] Claimed role or segment matches supplied participant metadata, or carries `[UNVERIFIED-ATTRIBUTE]`.
- [ ] Participant-count claims state numerator and denominator with the distinct participant IDs listed.
- [ ] Consent register checked per participant, including quotation scope and external use.
- [ ] No identifier that the policy suppresses survives anywhere in the deliverable, including footers.

## Edge Cases

- **Consent withdrawn mid-study.** Absence of consent is not permission; treat as `NO_QUOTE_CONSENT` unless the register records affirmative scope.
- **Group interviews.** Count the individual who said it, not the room; attribute a chorus only when more than one named participant speaks the claim.
- **Double-barrelled quotes.** Two sentences joined by ellipsis are legal only if both were spoken in the same turn and the joining does not fuse separate claims.
- **Re-recorded or corrected transcripts.** Prefer the latest marked-corrected transcript; record which revision was used.
- **Quotes older than the study cycle.** A prior-study quote reused in a new deck still requires its own consent scope and provenance locator.

## Closure Rule

Ship only when every quoted block is `VERBATIM_MATCH` or `MINOR_FORMAT_DIFF`, every count claim is restated as "n of N interviewed (IDs)", and no BLOCKER row remains open.
