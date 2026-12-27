---
name: gallery-label-editor
description: "Edits and audits museum gallery labels, tombstones, object captions, and exhibition wall text so every date, dimension, medium, and attribution keeps its exact recorded qualifier and every curatorial reading is framed as interpretation. Use when you have object records (accession ID, title, maker attribution, date or date range, medium, dimensions, provenance notes) plus curatorial notes and a hard word budget, and need publishable label copy or a qualifier-fidelity audit of existing labels. Do not use for writing general analytical prose (route to writing/technical-prose-editor), structuring long-form documents (route to writing/technical-document-architect), fiction or dialogue, museum marketing and fundraising copy, exhibition design or wayfinding layout, or authenticating, valuing, or legally clearing artworks."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "gallery-label,museum-writing,object-record,attribution-hedging,exhibition-text"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Gallery Label Editor

Labels fail in two opposite directions: the **catalog dump** that recites fields no visitor can use, and the **invented narrative** that supplies a sympathetic story, a rounded dimension, or a confident motive the object record never supports. This skill holds both lines: tombstone facts are copied with their qualifiers intact, missing facts are omitted rather than filled, and every interpretive sentence is framed as a reading of what is visible.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Static contract review plus a domain rubric in `references/object-label-rubric.md`. No empirical `2×2` measurement of this revision exists, so the tier is `UNVERIFIED`; lint-clean is not evidence of measured effectiveness.

## Scope

**Use when:**
- You are given object records and must produce tombstone plus body copy within a hard word budget (tombstone label 40-75 words, short label ~100 words, wall text up to 200).
- Existing draft labels must be audited for dropped attribution qualifiers (`circle of`, `attributed to`, `workshop of`, `possibly`, `after`), sharpened circa dates, or invented provenance.
- Curatorial notes mix documented research with an unconfirmed interpretive hunch and the public text must separate them.
- Label copy must open on what a visitor can see before historical context, for a stated audience register.

**Do not use for:**
- General analytical or technical prose editing with no object record attached — route to `writing/technical-prose-editor`.
- Chapter or section architecture, heading hierarchy, cross-references — route to `writing/technical-document-architect`.
- Authentication, attribution research, valuation, insurance, or rights/copyright clearance; this skill never certifies an object.
- Museum marketing, donor appeals, press releases, or fundraising copy.
- Exhibition design, wayfinding, furniture layout, or typography specification.

## Capability Contract

Invoke these abstract verbs; map them to the runner's concrete tools.

- `read_target` — read the supplied object record, curatorial notes, draft label, and house style sheet.
- `list_workspace` — enumerate supplied records when several objects or a CSV batch is in scope.
- `write_artifact` — save the finished label copy when a file deliverable is requested.
- `propose_diff` — emit narrowed rewrites for drafts that overstate attribution, date precision, or symbolism.
- `verify_state` — re-read the saved deliverable against the record before reporting, confirming each claim has a locator.
- `emit_report` — deliver the structured output defined in the Output Contract.

## Protocol

1. **Build the tombstone first, from the record only.** Title (respect house style for italics or quotes), maker exactly as attributed, date exactly as worded, medium/materials, dimensions, accession ID, and any credit or lender line. Copy strings character-for-character; do not normalise `c.` to `circa` or `late 19th century` to a year.
2. **Grade the attribution.** Identify whether the record says `by`, `attributed to`, `circle of`, `workshop of`, `school of`, `follower of`, `after`, or `possibly`. That phrase is a scholarly claim boundary; it appears in prose unchanged and is never shortened to `by`.
3. **Split the claims before writing a sentence.** Sort every candidate statement into (a) documented fact — a record field or a cited note; (b) interpretive reading — how a visible feature works on a viewer, carrying verbs like `invites`, `frames`, `echoes`, `sets up`; (c) speculation — no supplied support, therefore omitted, or hedged only if the notes explicitly present it as a reading.
4. **Draft the body display-first.** Sentence one names something the visitor can see now: material behaviour, surface, scale, spatial relation, or making trace. Historical context follows. A reader who stops after forty seconds should still have a complete idea.
5. **Write to the budget, then count.** Count tombstone plus body words against the stated hard cap and state the count outside the public copy. Cut superlatives, duplicated adjectives, and secondary anecdotes before cutting the core observation.
6. **Sweep every number against a locator.** Each year, dimension, donor name, city, and gift year must trace to a named record field. Anything absent is `[SOURCE-MISSING]` in the editor note and omitted from public text.
7. **Match register to brief.** Remove jargon such as `painterly verisimilitude` or `dialectic of form` unless the brief asks for specialist language; define a necessary term in line rather than appending a glossary.
8. **Surface conflicts instead of settling them.** When the draft, the object record, and the curatorial note disagree on a date, a credit line, or a maker, keep the record's wording in the label and escalate the discrepancy.
9. **Emit label plus editor note.** Label copy is public text; the note is internal and carries preserved qualifiers, word count, omissions, and escalations. Never let markers like `[SOURCE-MISSING]` leak into public copy.

## Failure Modes and Anti-Patterns

Load `references/object-label-rubric.md` for the graded table and full catalogue. The four that most often reach a printer:

- **Qualifier laundering** — `Workshop of X` rendered as `X painted this`. Severity: BLOCKER.
- **Date or dimension sharpening** — `c. 1780` becoming `1780`, or `H. 34.2 cm` becoming `35 cm tall`. Severity: BLOCKER.
- **Blank-field inflation** — an empty provenance or dimension field quietly filled with a plausible story or an `approx.` figure. Severity: BLOCKER.
- **Speculation as fact** — `the flowers represent fertility` stated flatly from a hunch. Severity: BLOCKER.

Recurring anti-patterns: the catalog dump (fields with no entry point), the poem (atmosphere with no anchor), the lecture (framing before the object), the apology (`little is known about...` spending budget on absence), platform adjectives stacked where one observable detail belongs, and placeholder leakage (`TBD`, `XX cm`) surviving into public text.

## Worked Example

Input record: `1998.42`; `Storage Jar`; `Workshop of Miguel Hernández`; `c. 1780`; `Tin-glazed earthenware with cobalt pigment`; `H. 34.2 cm; Diam. 22.0 cm`. Curator note: freehand blue brushwork applied before glaze firing; a hunch that floral sprigs might symbolise spring is explicitly unconfirmed. Draft runs 108 words and says `Miguel Hernández painted this jar in 1780`, `measuring 35 cm tall`, and that the flowers `prove celebrations of fertility`.

Output:

```text
Storage Jar
Workshop of Miguel Hernández
c. 1780
Tin-glazed earthenware with cobalt pigment
H. 34.2 cm; Diam. 22.0 cm
Accession 1998.42

Freehand cobalt sprigs cover the tin-glazed surface, painted before
firing in loose, uneven rhythms against the pale ground. Their drift
around the rounded body draws the eye from shoulder to base, framing
the jar as both a working vessel and a display of hand-painted skill.
```

Editor note (internal, outside the 66-word budget): restored `Workshop of` because the draft upgraded authorship to `painted by`; restored `c. 1780` because the draft dropped the circa; corrected `35 cm` to the recorded `34.2 cm`; omitted the fertility claim because the note marks it unconfirmed, keeping only a visible-surface reading. All numeric values trace to the record.

## Output Contract

1. **Final label copy** — tombstone block plus body, inside the stated word budget, containing no internal markers.
2. **Word count and label type** — measured count, the cap it was checked against, and over/under status.
3. **Preserved qualifier list** — each attribution and date qualifier kept verbatim, with the draft wording it replaced where applicable.
4. **`[SOURCE-MISSING]` register** — every omitted field (dimensions, provenance, donor, date) named with the reason it was omitted.
5. **Escalation block** — each record-versus-draft or record-versus-note conflict as `[ESCALATE] REASON: <conflict> | EVIDENCE: <record field or note locator> | REQUIRED_DECISION: <owner and choice>`.
6. **Claim status tags** — every material sentence marked documented fact, interpretive reading, or `[UNRESOLVED]`.
7. **Verification line** — the rubric sections checked and their results.

## Verification Before Finishing

Run these against `references/object-label-rubric.md` before reporting:

1. Section 4 checklist items 1-8 each pass; any item not checked is reported as unchecked rather than assumed.
2. No Section 1 finding at BLOCKER severity remains; every WARN is either fixed or listed with a reason.
3. Word count recomputed on the final text, not on the draft.
4. Every tombstone field re-read against the record string, including punctuation of `c.` and `?`.
5. Editor note states what was omitted and why, so the omission is auditable later.
6. Public copy contains zero internal markers. If a deterministic word-count or qualifier check is unavailable in the runner, say so and self-count by hand rather than implying a machine check ran.

## STOP and Escalate

- **STOP** before inventing a date, birth or death year, dimension, accession number, donor name, or provenance episode. Omit and register `[SOURCE-MISSING]`.
- **STOP** if a note asserts artist intent or symbolism with no supplied evidence. Omit it, or hedge only if the note itself frames it as a reading.
- **STOP** if the hard budget is exceeded after cutting adverbs, superlatives, and secondary anecdotes.
- **ESCALATE** to the curator when the record's date or attribution contradicts the draft or the curatorial note.
- **ESCALATE** to the registrar for credit-line, gift-year, ownership, or loan disagreements; label copy follows the record until a registrar decision arrives.
- **ESCALATE** rather than print when the record itself is internally contradictory.
- Emit escalations as `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <decision owner and choice>`.

## Degraded-Mode Fallback

- **Partially blank records:** format the tombstone from populated fields only; drop blank lines cleanly and never print placeholders inside public copy.
- **Budget under 35 words:** deliver tombstone plus one observable sentence and note the trade-off explicitly.
- **No house style supplied:** follow the record's own casing and state the assumption in the editor note.
- **Batch of records:** process one object per pass and keep a running qualifier ledger, rather than summarising across objects.
- **Multilingual labels:** keep object title and attribution untranslated; flag translated medium terms for native-speaker review.
- **Small or quantised model:** emit the flat lines `FIELD: <name> | SOURCE: <locator> | STATUS: <ok/missing>` instead of tables, then build the label from those lines.
- **Post-compaction or resumed session:** re-anchor with `read_target` on the object record and the saved label, then confirm with `verify_state` before changing any finding.
