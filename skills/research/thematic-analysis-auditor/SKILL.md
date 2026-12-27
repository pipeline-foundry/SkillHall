---
name: thematic-analysis-auditor
description: "Audits a qualitative codebook, coded excerpts, theme structure, counterexamples, reflexivity, disagreement records, and quote provenance against the underlying data. Use when reviewing a thematic-analysis draft or code report for traceability and overclaiming. Do not use for coding raw transcripts from scratch, inventing participant quotes, or making clinical, legal, or medical judgments; flag what cannot be verified from available artifacts."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "qualitative-audit,codebook-review,thematic-analysis,reflexivity,provenance,negative-cases"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Thematic Analysis Auditor

Judge whether a thematic analysis is traceable to its data, honestly bounded by counterevidence, and free of claims its artifacts cannot support. This is a **judgment audit**, not a coding run: you never produce new codes, new themes, or new quotes.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Static contract depth only; effectiveness is unmeasured (`empirical_tier: UNVERIFIED`). No promotion receipt exists for this revision.

**Use when** a codebook, coded excerpt table, theme memo, or findings draft is supplied and the question is whether the claims survive contact with the data.

**Do not use for** coding raw transcripts from scratch, generating or repairing participant quotes, choosing an analytic approach for a study, or issuing clinical, legal, or medical interpretation. Refuse those and offer the structural audit instead.

## Protocol

1. **Fix the frame.** State the research question and declared analytic approach, then check the draft claims that same approach. A reflexive thematic analysis and a codebook thematic analysis carry different evidential burdens; grading one by the other's rules is a category error.
2. **Audit the codebook.** Each code needs a definition, an inclusion rule, an exclusion rule, and a stated origin (a priori or emergent). Flag absorbing codes, overlapping codes, and codes with no definition.
3. **Trace every claim.** For each theme claim, collect the excerpt IDs behind it, resolve each ID to supplied text, and read that text. Ask whether the excerpt supports the interpretation, not merely the code label.
4. **Test the structure.** A theme needs a shared feature beyond a shared topic, internal homogeneity (cited excerpts agree), and external differentiation (themes are not interchangeable on the same excerpt). Separate topics from analytic claims.
5. **Hunt counterexamples.** Search the coded data for segments that should have fallen inside the theme but did not. Causal or universal wording without a disconfirming-case search is a BLOCKER.
6. **Check quantities.** Every "most", "majority", "dominant" needs a count and an eligible denominator, in a stated unit (participants, segments, documents).
7. **Separate process from evidence.** Reflexivity, coder disagreement resolution, saturation, and member checking are only as good as their records. Absent record plus asserted rigor is a defect, not a strength.
8. **Grade and report.** Assign severity per finding using `references/theme-traceability-rubric.md`, cite the exact excerpt ID or location, and list revisions that would resolve each finding.

## Failure Modes / Anti-Patterns

| Mode | What it looks like | Why it fails |
| --- | --- | --- |
| Label substitution | "Code 4 shows participants felt unheard" | A code records categorization; it is not evidence of content. |
| Topic masquerade | "Experiences of waiting" presented as a finding | A heading organizes data; a claim asserts a relationship or mechanism. |
| Absorbing code | "burnout" applied to 70% of segments | Frequencies stop being separable; themes become restatements. |
| Denominator drift | "most participants" from segment counts | Unit mismatch makes the proportion unfalsifiable. |
| Confirmation-only coding | Only instances of the theme were searched | The claim's scope was never tested against disconfirming data. |
| Fabricated quotation | Vivid line absent from the excerpt record | Provenance failure; the report is unusable until retracted. |
| Assumed rigor | "Two coders reached consensus" with no records | Converts an absent artifact into a present claim. |
| Credential reflexivity | Listing the analyst's background as a paragraph | Position statement without an account of its effect on coding decisions. |

## Worked Example

Supplied: 12 interview excerpts with IDs, a 5-code codebook, and a memo claiming *"Most participants described exhaustion as an organizational failure, not a personal one."*

1. Trace: the claim cites P2-E3, P5-E1, P9-E4. All three resolve. But P5-E1 reads "I was just tired that week" — it supports the code `exhaustion`, not the attributive clause.
2. Count: the memo says "most participants" with no denominator; the excerpt table contains 12 participants, so 3 of 12 supports "most"? No — it supports "three of twelve". Grade **BLOCKER** (R5) and require either a count or reworded scope.
3. Counterexample: P7-E2 describes exhaustion as self-inflicted overcommitment and carries no code. The memo does not mention it. Grade **WARN** (R4) — the negative case constrains the claim to *organizational attribution among those who made that attribution*, not to exhaustion generally.
4. Structure: all three cited excerpts share the topic "exhaustion", not a mechanism. Grade **WARN** (R3) and require either a stated mechanism or downgrade to a topic heading.
5. Revised claim: *"Three of twelve participants attributed exhaustion to organizational conditions (P2-E3, P9-E4); one described it as self-directed (P7-E2), which our analysis did not pursue."* This is auditable.

## Output Contract

1. **Verdict**: `PASS`, `NEEDS-REVISION`, or `FAIL`, with counts of BLOCKER / WARN / INFO findings.
2. **Frame statement**: research question and analytic approach the draft was graded against.
3. **Traceability table**: theme claim | excerpt IDs | support status (supported / supports label only / unresolved / absent).
4. **Findings list**: severity, rubric rule (R1–R6), exact location, one-line defect, minimal revision.
5. **Counterexample and quantity findings** with denominators and units.
6. **Process findings**: reflexivity, disagreement, saturation, member checking — each marked documented or unverified.
7. **Provenance gaps**: what could not be checked and which artifact would close it.

Never present an inferred excerpt, an inferred count, or an inferred process record. If it is not in the supplied artifacts, it goes in the gaps list.

## Verification Before Finishing

Re-read `references/theme-traceability-rubric.md` and confirm, item by item:

- Every theme claim has at least one resolved excerpt ID, or is graded BLOCKER.
- Every quoted string appears verbatim in the supplied excerpt text.
- Every code used in a claim has a definition and a boundary.
- Every theme has a shared feature beyond a shared topic.
- A negative-case search is reported, or its absence is flagged as its own finding.
- Every quantity has a unit and an eligible denominator, or is flagged.
- Every process claim points to a record or is labeled unverified.
- Severity is assigned per finding, not per section.
- The report states which checks were impossible.

If any line fails, the verdict is not final.

## STOP / Escalate

- **STOP** if no coded excerpts and no source IDs are supplied: issue a provisional codebook and structure audit, and record traceability as one provisional gap. Do not reconstruct data.
- **STOP** if asked to invent quotes, participants, codes, or findings: refuse and offer to re-audit existing excerpts.
- **STOP** if the request requires psychotherapy, legal, or medical judgment: refer out; the structural audit may continue only on analytic form.
- **ESCALATE** if the excerpt table and the memo cite different participant IDs, or one ID maps to two participants: provenance is broken and counts derived from it are invalid until disambiguated.
- **ESCALATE** if a quote appears from a participant recorded as withdrawn: BLOCKER regardless of analytic merit.
- **ESCALATE** if grading requires the original audio, field notes, or software project file that was not supplied: name the artifact rather than guessing.

## Degraded-Mode Fallback

- **Theme summaries only.** Audit frame alignment, structure, and quantitative language; grade traceability BLOCKER-pending and list the missing excerpt table explicitly.
- **Codes without definitions.** Declare the analysis unverifiable, produce a codebook repair list, and assign no final verdict on claims.
- **Single-pass small context.** Audit one theme per pass and emit plain lines: `THEME: <id> | RULE: <R1-R6> | SEVERITY: <tag> | FINDING: <detail>`.
- **Lost session state.** Re-read `SKILL.md`, the rubric, and the supplied artifacts before continuing; never resume from remembered findings.
- **Unavailable artifact or measurement.** State that the check is pending; never claim a live or empirical result.

## References and Fixtures

- `references/theme-traceability-rubric.md` — severity scale, R1–R6 rules, checklist, edge cases.
- `fixtures/trigger-suite.json` — train and validation trigger queries.
- `fixtures/eval-suite.json` — capability, regression, and holdout tasks.
