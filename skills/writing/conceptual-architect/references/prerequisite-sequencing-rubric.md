# Prerequisite Sequencing Rubric

Domain rubric for auditing argumentative order in long-form philosophical work.
Scope: sequence, definition placement, dependency depth, forward references.
Out of scope: prose style, citation accuracy, term drift, single-argument logic.

## Severity Grading

| Severity | Meaning | Required action |
| :--- | :--- | :--- |
| BLOCKER | A downstream conclusion rests on a term that has no definition anywhere, or on a definition that itself silently assumes the conclusion. The reader cannot evaluate the claim as ordered. | Halt the audit after reporting. Mark `[CIRCULAR-DEPENDENCY]` or `[UNDEFINED-TERM]`. Do not emit a reordered plan that hides the gap. |
| WARN | A term is used before its definition, or a distinction is introduced after the argument that needs it. Repairable by reordering within existing content. | Report under Forward-Reference Findings and specify the minimal move in the Reordered Plan. |
| INFO | Latent fragility: currently ordered correctly but one added chapter would break it, or a distinction is defined twice with drift risk. | Note under Structural Risk Flags with the trigger condition. |

Two rules govern escalation between grades:
1. Any dependency that is one-way repairable by moving existing text is at most WARN.
2. Any dependency requiring new content to repair is BLOCKER, because the audit cannot supply what does not exist.

## Failure Modes

1. **Forward-defined term (most common).** A chapter argues a conclusion using a term defined three chapters later. Dominant symptom: "as we will see in Ch. 7."
2. **Load-bearing distinction introduced late.** The author distinguishes two senses of a word only after relying on the unmarked sense. Reader silently imports the wrong sense.
3. **Mutual definition.** A defined by B and B by A with no independent anchor. Report once, at the first member, not twice.
4. **Premise smuggled into a definition.** A definition that already contains the controversial claim, making the later argument circular by construction rather than by sequencing.
5. **Orphan definition.** Defined but used nowhere; a symptom that the structure drifted from the outline.
6. **Split dependency chain.** Concept X depends on Y, Y on Z, but the chapter order is X, Y, Z with Z last. Depth > 1 errors are missed by pairwise checks.
7. **Revelation order mistaken for logical order.** Deliberate suspense ("we define X after showing why we need it") is a legitimate device, not a defect, when the author names the provisional status explicitly.

## Anti-Patterns

- Reporting each forward reference separately when five of them share one root cause: one missing definition chapter.
- Recommending a rewrite of prose, or supplying the missing definition yourself.
- Treating glossary position as authoritative when the body defines the term earlier.
- Grading quality of argument (that belongs to a logic audit) or citation accuracy (a claim audit).
- Reordering plan that moves sections but leaves a split dependency chain intact.
- Declaring a circular dependency "resolvable by reordering" when no independent anchor exists in the corpus.

## Quality Checklist

Before emitting the report, confirm:
- [ ] Every named concept is listed once with its single definition site, or flagged as never defined.
- [ ] Every dependency edge is recorded as requiring-definition and providing-definition, with chapter anchors.
- [ ] Dependency depth is computed transitively, not just pairwise.
- [ ] Each forward reference names the exact consuming claim and the exact definition site.
- [ ] The reordered plan is a permutation of existing units plus explicitly listed new material.
- [ ] Circularity is reported once, and the audit halts when found.
- [ ] Deliberate deferred reveals are distinguished from genuine gaps, with the author's own signalling quoted.
- [ ] Every BLOCKER and WARN has a matching entry in Structural Risk Flags.

## Edge Cases

- **No outline supplied.** Audit paragraph-level dependency and tag `[NO-OUTLINE]`. Do not invent chapter structure.
- **Multiple definitions of one term.** Choose the first substantive definition as canonical and log the divergence as INFO; term drift itself is out of scope for this skill.
- **Externally defined terms.** Math, logic, and standard historical names need no in-text definition. Record them as "external, assumed" rather than as undefined.
- **Self-contained appendix.** Material in an appendix may be consumed after the main text consumes it only if the dependency is one-way and the appendix is cited; otherwise WARN.
- **Co-authored or partially drafted manuscript.** Audit only the units present; list missing units as gaps in the dependency map, not as forward references.
- **Circularity present in a definition rather than a sequence.** Report as `[CIRCULAR-DEPENDENCY]` with the definition as anchor and halt.
