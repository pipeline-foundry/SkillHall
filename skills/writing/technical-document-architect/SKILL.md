---
name: technical-document-architect
description: Use when outlining, reordering, or auditing the architecture of a technical document - section order, dependency chains, prerequisites, tables, appendices, and navigation. Do not use for prose editing, judging technical correctness, verifying citations, or auditing term consistency.
license: MIT
compatibility: Portable agent skill; no runtime, network, or vendor-specific tooling required.
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "technical,documentation,structure,outline,architecture"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# technical-document-architect

Structure technical documents so every definition, prerequisite, example, and
reference appears before or alongside its use. Audit section order, dependency
chains, reference resolution, and navigational completeness.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Static lint plus the
domain rubric in `references/document-architecture-rubric.md`. No empirical
promotion receipt is bound to this revision, so no verification claim is made.

## Use when

- A document exists but its order fights the reader (terms used before they are
  defined, steps that need a prerequisite no earlier section supplies).
- A document is being restructured, split, or merged and section order must be
  re-derived from dependencies rather than taste.
- Cross-references, tables, or appendices may point at targets that moved.
- Navigation is suspect: headings, anchors, numbering, or the table of contents
  disagree with the real shape of the document.

## Do not use for

- Sentence-level clarity, tone, or filler removal - that is prose editing.
- Whether a technical claim is true or a command is correct - out of scope.
- Citation integrity against external sources - a different audit.
- Term drift, contradiction, or repetition across chapters - a different audit.
- Reconstructing an argument's dialectical order - a different craft.

## Inputs expected

- The document or files under review, in reading order.
- The table of contents or section list, if one exists.
- Any glossary, schema, API reference, or appendix already in force.
- The stated purpose and audience.

## Protocol

1. **Extract purpose.** State each section's purpose in one sentence. A section
   whose purpose cannot be stated is itself a defect.
2. **Extract definitions.** List every term, flag, type, and acronym the
   document defines, and the section that defines it.
3. **Extract prerequisites.** List every precondition each section assumes:
   installed tooling, credentials, completed prior step, adopted convention.
4. **Extract references.** List every cross-reference, table, figure, and
   appendix citation with its source section and claimed target.
5. **Build the dependency graph.** Edges run from a definition or prerequisite
   to every section that consumes it.
6. **Test reading order.** Walk the document top to bottom and flag every
   consumer reached before its producer. Record cycles where no section can
   be read first.
7. **Identify load-bearing sections.** Mark sections with the highest inbound
   arity; these must precede all their dependents.
8. **Check the spine.** Each section should carry context, claim or procedure,
   detail, close, and a bridge to what follows.
9. **Check navigation.** Headings, anchors, numbering, and the table of
   contents must agree with the real structure and resolve.
10. **Flag orphans and sinks.** Sections with no inbound link, and sections
    that lead nowhere.
11. **Check entry and exit.** Context before doctrine; a closing summary or
    completion check at the end.
12. **Propose the reorder.** For each moved section give old position, new
    position, and the one dependency that forces the move.
13. **Grade.** Apply `references/document-architecture-rubric.md` and assign
    `[CRITICAL]`, `[LOGIC]`, or `[INFO]` per row.

## Failure Modes and Anti-Patterns

| Failure | Looks like | Correct behavior |
| :--- | :--- | :--- |
| Aesthetic reordering | Sections shuffled for "flow" with no dependency named | Every move cites the dependency that forces it |
| Prose smuggling | Audit quietly rewrites sentences | Report structure only; name the prose issue as out of scope |
| Defensive padding | Every nit graded as breaking | Grade per rubric; drop findings that lack location, reader task, and repair |
| Invented remedy | New section added to hide a missing prerequisite | Report the gap; only the author supplies missing content |
| Link severing | Section removed before its inbound links are repaired | Repair or re-point links in the same pass |
| Inference laundering | Inferred structure reported as authored structure | Label inferred sections as inferred |
| False resolution | "The reader should already know" accepted as closure | Reject; an unstated prerequisite is a defect |
| Scope drift | Audit drifts into correctness or citation checks | Stop; those belong to other audits |

## Worked Example

Input: a short guide whose first section runs a build command, and whose fourth
section is the only place the command's flags are documented.

Audit output, condensed:

```text
Section map
  S1 Build it        purpose: run the build; defines: nothing; needs: flags
  S4 Command flags   purpose: document flags; defines: all flags; needs: nothing

Defect
  [CRITICAL] S1 -> S4  use before definition
    reader task broken: cannot build from the guide alone
    smallest repair: move S4 before S1 (or hoist the flag table to S1)

Proposed order
  1  Command flags   (was 4)  reason: defines what S1 consumes
  2  Build it        (was 1)  reason: consumes S4 definitions
```

Note the shape: location, reader task broken, single smallest repair, and a
move justified by exactly one dependency edge.

## Output Contract

```markdown
## Structural diagnosis - <document>

### 1. Section map
| Section | Purpose | Depends on | Defines |

### 2. Defects
| Severity | Location | Defect | Reader task broken | Smallest repair |

### 3. Load-bearing sections
- <section> - position <n> - precedes all dependents? yes/no

### 4. Proposed structure
| New position | Section | Moved from | Forcing dependency |

### 5. Unresolved
- [UNCERTAIN] <items needing the author's ruling>
```

Grades are `[CRITICAL]`, `[LOGIC]`, and `[INFO]`. Dangling targets carry
`[BROKEN-REF]` on the same row. If the document is sound, say so in one line
and emit an empty defect table rather than manufacturing findings.

## Verification Before Finishing

Run this checklist against your own report before returning it:

1. Every defect row names a location, the reader task it breaks, and one
   smallest repair. Rows missing any of the three are deleted.
2. Every proposed move cites exactly one forcing dependency.
3. Every `[CRITICAL]` maps to a `BLOCKER` item in
   `references/document-architecture-rubric.md`.
4. No finding grades prose, correctness, or citations.
5. No section was invented to close a gap; gaps are listed as unresolved.
6. Inferred structure is labeled inferred.
7. The section map covers every section, including appendices.
8. Cross-references in the report resolve to sections that exist in the input.

## STOP and Escalation Rules

- `STOP` if the document, or a section the audit depends on, cannot be read.
- `STOP` if a dependency cannot be resolved from the provided material; do not
  assume the missing content.
- `STOP` if the request asks for prose rewriting, correctness judgment, or
  citation verification; redirect to the appropriate audit.
- `ESCALATE` if two valid structures genuinely conflict and only the author can
  choose between them.
- `ESCALATE` if the document is generated by a template; the fix site is the
  template, and the author must decide whether to patch output or template.
- Escalation payload:
  `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <refs> | REQUIRED_DECISION: <text>`
- Never invent missing sections, missing references, or missing prerequisites.

## Degraded-Mode Fallbacks

- **Tables unavailable:** emit tagged lines instead, one per finding:
  `DEFECT: <severity> | LOCATION: <loc> | BROKEN_TASK: <text> | REPAIR: <text>`
- **Document too large:** audit one part per pass, keep a running anchor list of
  already-placed definitions, and merge the maps at the end. Re-anchor on the
  section map before each new pass; never re-derive earlier passes from memory.
- **Anchors or links unverifiable:** mark each unresolved target
  `[UNVERIFIED-REF]` rather than guessing it resolves.
- **Table of contents absent:** derive one from headings, label it derived, and
  grade the missing contents entry as `[LOGIC]`.
- **Unreadable section:** stop that pass, report the readable subset, and list
  the unread span under unresolved.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
- `fixtures/missing-prerequisite.md`
- `fixtures/unresolved-reference.md`
- `fixtures/expected.json`
