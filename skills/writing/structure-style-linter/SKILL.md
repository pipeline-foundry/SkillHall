---
name: structure-style-linter
description: Enforce structural and typographic uniformity across a long-form Markdown manuscript, checking heading hierarchy, blockquote markers, internal cross-reference anchors, internal footnote syntax, and glossary entry shape. Use when linting, formatting, or checking Markdown structure and typographic uniformity before publication. Do not use for argument auditing, prose quality judgment, factual accuracy, citation verification, or rewriting content.
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "lint,markdown,structure,formatting,headings,cross-references"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# structure-style-linter

Enforce structural and typographic uniformity across a long-form Markdown
manuscript: heading hierarchy, blockquote markers, internal cross-reference
anchors, footnote syntax for internal notes, and canonical glossary entries.
Form only — never argument, prose quality, or factual accuracy.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Clean static lint
plus a domain rubric; no SHA-pinned promotion receipt is bound to this revision,
so empirical lift is unmeasured and this skill is not `VERIFIED`.

Grading vocabulary: `BLOCKER` (cannot publish/navigate), `WARN` (renderable
but drifts from house style), `INFO` (defensible choice, recorded). Full rules
load from `references/manuscript-structure-rubric.md`.

## Use when ...

- Linting or pre-publication checking a Markdown manuscript for heading
  hierarchy, blockquote markers, anchor syntax, footnotes, or glossary shape.
- Normalizing typographic uniformity across chapters that drifted apart.
- Producing a located, severity-tagged defect list an author can act on.

## Do not use for ...

- Argument validity, logical structure, or claim strength.
- Prose quality, density, or AI-slop removal (use a prose editor).
- Term drift or definitional equivocation in running text.
- Factual accuracy or citation/source verification (use a citation auditor).
- Writing or rewriting the author's content; this skill reports and proposes.

## Inputs Expected

- The manuscript Markdown file(s), or a directory of chapter files.
- Optional: a canonical style guide, glossary, or a prior lint report.

## Abstract Capability Contract

- `read_target`: read each manuscript file completely before grading it.
- `search_corpus`: locate headings, anchors, footnote markers and definitions,
  glossary entries, and blockquote markers with their locations.
- `propose_diff`: deliver located findings plus a proposed fix per finding.
- `emit_report`: emit the graded report in the Output Contract shape.

## STOP and Escalation Rules

Halt and emit `[ESCALATE]` with the reason instead of guessing when:

1. **No manuscript**: input is empty, non-Markdown, or a binary/document export.
2. **Irreconcilable markup**: the file mixes two incompatible heading or footnote
   schemes, so normalizing requires a semantic convention the author never
   declared.
3. **Ambiguous canonical style**: two supplied guides contradict each other, or
   a requested house style is neither provided nor inferable from the corpus.
4. **Generated artifact**: the file is machine-generated or synced upstream;
   report `[GENERATED-SOURCE]` and stop rather than editing the artifact.
5. **Request crosses into judgment**: the task asks whether the argument, prose,
   or evidence is good. Decline that part and lint only form.

Never resolve an ambiguity silently, and never downgrade a `BLOCKER` to reach a
green verdict.

## Protocol

1. **Load the rubric.** Read `references/manuscript-structure-rubric.md` before
   grading; degrade per the fallback section if it cannot be loaded.
2. **Anchor state.** Read every target file end to end and record line numbers.
   Do not grade from excerpts or memory.
3. **Heading hierarchy.** Skipped levels are `BLOCKER`; capitalization drift and
   partial numbering are `WARN`.
4. **Blockquote markers.** Compare every marker to `> Quote` and to the dominant
   form in the manuscript.
5. **Cross-reference anchors.** Derive real anchors from headings with GitHub
   rules and flag every miss as `BLOCKER`.
6. **Footnotes.** Verify marker/definition pairing, colon-space separator, and
   monotonic order for internal notes only.
7. **Glossary.** Verify `**Term**: definition.` shape, unique terms, spelling
   agreement with body usage.
8. **Grade and count.** One severity per finding, with location and literal
   offending text; then count by severity.
9. **Propose fixes.** One minimal, mechanical fix per finding. No prose changes.
10. **Verify before finishing** against the checklist below, then emit.

## Failure Modes / Anti-Patterns

| Failure mode | Why it is wrong | Correct behavior |
| :--- | :--- | :--- |
| Editing prose while linting | Silently changes meaning the author owns | Report and propose; form only |
| Unlocated findings | Unactionable for the author | Cite line/section and offending text |
| Merged or double-counted findings | Summary counts stop matching the list | One finding per defect, counts recomputed |
| Clean report on a small file | Reads as "not checked" | Emit all five categories, `OK` included |
| Silent style invention | Author never agreed to that style | Tag `[DEFAULT-STYLE]` and name the defaults |
| Escalating `INFO` to `BLOCKER` | Blocks publication over a defensible choice | `BLOCKER` only for broken navigation |
| Rewriting without approval | Destroys author control and diffs | Findings plus a proposed diff |
| Auditing external citations here | Wrong skill, false authority | Defer to the citation auditor |

## Worked Example

Input chapter:

```markdown
# Chapter 4

### Method

See [setup](#sec-foo) and [proof](#proof-two).
A claim is asserted.[^1]
[^1] malformed note without a colon

## Glossary
Entropy - a measure of disorder
```

Report:

```markdown
## Lint Findings
Style mode: [DEFAULT-STYLE]
- Headings: BLOCKER — skipped level H1->H3 at line 3 (### Method)
- Blockquotes: OK — no blockquotes present
- Cross-refs: BLOCKER — 2 broken anchors: #sec-foo (line 5), #proof-two (line 5)
- Footnotes: BLOCKER — definition [^1] at line 7 lacks the colon-space separator
- Glossary: BLOCKER — "Entropy - a measure of disorder" (line 10) has no bold
  term and no definition colon

## Suggested Fixes
- Line 3: change "### Method" to "## Method".
- Line 5: retarget both links to existing headings, or add the missing headings.
- Line 7: replace "[^1] malformed..." with "[^1]: Malformed note.".
- Line 10: replace with "**Entropy**: a measure of disorder.".

## Summary Counts
- errors: 4
- warnings: 0
```

The report says nothing about whether the argument holds, whether the prose is
good, or whether the claim is true.

## Output Contract

Exactly these three headings, in this order:

1. `## Lint Findings` — first line `Style mode: [DEFAULT-STYLE]` or
   `Style mode: <guide name>`, then one bullet per category in fixed order
   (Headings, Blockquotes, Cross-refs, Footnotes, Glossary). Each bullet is
   `OK` or `SEVERITY — finding with location and offending text`.
2. `## Suggested Fixes` — one minimal mechanical fix per finding, same location.
3. `## Summary Counts` — `errors:` (BLOCKER count), `warnings:` (WARN count),
   and `info: <n>` when any INFO items were recorded.

For a scoped run add `[PARTIAL-LINT]` plus the files covered. Never omit a
category to save space.

## Verification Before Finishing

Check the report itself, not memory:

1. All five categories present, including `OK` ones.
2. Every finding has severity, location, and literal offending text.
3. `errors:` and `warnings:` counts equal the number of listed findings.
4. Every severity matches the graded thresholds in
   `references/manuscript-structure-rubric.md`; no `BLOCKER` for a style choice.
5. No claim about argument, prose quality, or external citations appears.
6. Style mode declared; no unapproved rewrite of author content.
7. If a check fails, fix the report before emitting; if it cannot be fixed,
   emit `[ESCALATE]` naming the failing check.

## Degraded-Mode Fallback and Re-Anchoring

- **Rubric unavailable**: grade against the defaults stated here (`> Quote`,
  `**Term**: definition.`, `[^1]: note`, no skipped heading levels), tag
  `[DEFAULT-STYLE]`, and say the rubric was not loaded.
- **No style guide supplied**: apply default Markdown conventions and tag
  `[DEFAULT-STYLE]`; never invent a rule the report depends on.
- **Manuscript too large for one pass**: lint per chapter, tag `[PARTIAL-LINT]`,
  list the files covered, and never report unexamined files as clean.
- **Lost or compacted context mid-run**: re-read the target files and any
  in-progress findings from disk before continuing; never resume from recalled
  line numbers.
- **Tooling unavailable**: audit manually from the raw files and tag
  `[UNVERIFIED-LOCAL-RUN]`; never claim a clean automated pass.
