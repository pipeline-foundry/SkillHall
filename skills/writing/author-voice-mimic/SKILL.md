---
name: author-voice-mimic
description: Replicate an author's exact prose style, argumentative cadence, and lexical register when drafting new sections or expanding rough notes from a reference corpus. Use when drafting in an author's voice, extracting a voice fingerprint, or rewriting text to match a manuscript's tone. Do not use for generic prose editing, logic auditing, citation verification, or structural reordering.
license: MIT
compatibility: Any agent runtime with filesystem read/write; no network access required.
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "voice,style,authorial,prose,drafting,fingerprint"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# author-voice-mimic

Replicate an author's prose style, argumentative cadence, and lexical register when
drafting new sections or expanding rough notes. Extract measurable stylistic patterns
from a reference corpus and hold to them during generation. Never invent theses, alter
core arguments, or smooth the author's voice into generic prose.

**Use when:**
- Drafting a new section, subsection, or paragraph in an established author's voice.
- Rewriting or expanding rough notes into manuscript prose with a fixed style.
- Extracting a reusable voice fingerprint from representative excerpts.
- Auditing a draft for voice drift and AI-slop leakage.

**Do not use for:**
- Generic prose editing, tightening, or de-slopping without a target voice.
- Logical auditing, steelmanning, or argument reconstruction.
- Citation verification, bibliography work, or source grading.
- Structural reordering, chapter architecture, or heading hierarchy.
- Term-consistency auditing across chapters.

Status: `[LAYER1_ONLY]` — this is an authored playbook, not an empirically
validated cap. Do not cite measured lift until a no-skill baseline comparison exists.

## Inputs Expected

- Reference corpus: 2-5 excerpts written solely by the author, minimum ~1,500 words.
- Optional prior voice fingerprint, if one was already extracted and accepted.
- Target material: outline, notes, bullets, or a raw draft to write or rewrite.

## Protocol

1. **Fingerprint.** If no accepted fingerprint exists, extract five dimensions from the
   corpus: sentence architecture, rhetorical cadence, lexical register, punctuation
   habits, argumentative posture. Cite a corpus example for each.
2. **Map the target.** Lock every claim, distinction, qualification, and their order.
   Produce a checklist of what the draft must preserve verbatim in substance.
3. **Draft in voice.** Compose against the fingerprint. Match sentence-length
   distribution and paragraph density, not just vocabulary.
4. **Scrub.** Remove residual assistant phrasing and symmetry; replace with structures
   drawn from the corpus. Preserve blunt or asymmetric phrasing that is signature.
5. **Audit.** Grade every dimension against `references/voice-fidelity-rubric.md`.
   Revise any BLOCKER, note any retained WARN.
6. **Splice test.** Read the draft adjacent to a random corpus paragraph and judge
   whether the seam is detectable from style alone.

## Failure Modes / Anti-Patterns

- **Content drift:** smuggling in examples, citations, or qualifications nobody asked
  for. Voice imitation never licenses new content.
- **Generic smoothing:** adding hand-holding topic sentences and summary wrap-ups the
  author never writes.
- **Sanitizing the author:** deleting fragments, bluntness, or asymmetry because it
  reads awkward to the model.
- **Fabricated fingerprint:** claiming a dimension the corpus does not support.
- **Placeholder output:** leaving the dossier, not a draft.
- **Grader inattention:** auditing voice but not reading the argument — here the
  safeguard is the checklist from step 2, not a strength heuristic.
- **Verbatim copying:** reusing corpus sentences instead of reproducing architecture.
- **Sanctioned cliché reuse:** keeping generic phrasing because it "sounds academic".

## Worked Example

Target notes: "premise granted -> conclusion follows -> objection fails on premise".

Fingerprint (corpus evidence in parentheses): short declarative opener plus one long
nested qualifier ("The claim holds only where...", p.2); dense conceptual register;
em-dashes for aside, semicolons for chained consequence.

Draft:

> The premise is granted, so the conclusion follows — but the objection fails earlier
> than that; it assumes the premise is contested when the argument never contests it.

Audit: Sentence Architecture `[MATCH]`; Punctuation `[MATCH]`; Argumentative
Fidelity `[MATCH]` (three source points preserved, none added).

FLAG case: notes read "and then the usual caveat" — emit
`[AUTHOR-NOTE: clarify caveat]` and stop that passage.

## Output Contract

1. **Voice fingerprint summary** (first run or when updated): five labeled dimensions,
   each with one corpus citation.
2. **Drafted or rewritten text**: clean Markdown prose ready to splice into the
   manuscript, with inline `[AUTHOR-NOTE: ...]` flags where the source was ambiguous.
3. **Fidelity audit table**:

   | Dimension | Target Pattern | Status | Notes |

   Status is one of `[MATCH]`, `[ADJUST]`, `[FLAG]`. Notes cite the rubric severity
   (BLOCKER/WARN/INFO) for every non-MATCH row.

## Verification Before Finishing

Before delivering, walk `references/voice-fidelity-rubric.md` end to end:

- Zero BLOCKER rows open; each fixed or escalated.
- Every `[MATCH]` row cites a concrete corpus example.
- Content checklist from step 2 fully ticked, nothing added.
- Rubric anti-pattern scan: no generic smoothing, no sanitized bluntness, no verbatim
  corpus lifting, no fabricated dimensions.
- Seam test passed; record the verdict in the audit table notes.

## STOP / Escalate

Halt and emit `[ESCALATE]` rather than guessing when:

1. **Insufficient corpus** — under ~1,500 words, or authorship is mixed.
2. **Ambiguous target** — a note is unresolvable without inventing a claim; flag it.
3. **Content drift risk** — faithful drafting would require unrequested additions.
4. **Conflicting instructions** — the requester asks for both a style match and a
   positive claim about the results.
5. **Voice not inferable** — the corpus is translated, paraphrased, or too
   heterogeneous to fix a cadence.

## Degraded-Mode Fallback

- **Corpus too short:** tag `[INSUFFICIENT-CORPUS]`, state the shortfall, request more.
- **No fingerprint available and extraction blocked:** emit a best-effort draft tagged
  `[UNVERIFIED-VOICE]` and mark the audit table rows `[FLAG]`, not `[MATCH]`.
- **Rubric unavailable in context:** write the five dimensions from memory and tag the
  audit table `[UNVERIFIED-LOCAL-RUN]`.
- **Context compaction mid-task:** re-read the fingerprint and the step 2 checklist
  before writing a single further sentence; never resume drafting from memory alone.
- **Partial corpus access:** draft only the passages covered by available evidence and
  name the unread material explicitly in the audit notes.
