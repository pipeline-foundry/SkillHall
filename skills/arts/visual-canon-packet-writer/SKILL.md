---
name: visual-canon-packet-writer
description: "Compresses a sprawling art-direction bible into a task-scoped visual canon packet that preserves binding design invariants — palette values, proportions, line weights, motifs, and named taboos — inside a stated token or length budget. Use when a studio must hand art direction to a new illustrator, an outside vendor, or a context-limited agent session without silently dropping, rounding, or blending canon. Do not use for setting a project-wide look from a blank page, editing narrative structure or plot, or judging the aesthetic merit of a finished painting."
license: MIT
compatibility: "Any text-capable agent runtime. No network access, no external tooling, no verifier required."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "visual-canon,context-packet,art-bible,handoff-compression,invariant-preservation"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Visual Canon Packet Writer

Long art bibles dilute under context limits, and the dilution is silent. A summariser asked to "tighten"
text will round `1:2.75` to "about 1:3", paraphrase `#B91C1C` as "dark red", and quietly delete the one
taboo that made the art direction legible. Downstream, an illustrator receives a cleaner document and
produces non-canon work.

This skill inverts normal summarisation order. **Binding canon is extracted verbatim first; everything else
is cut second.** The packet is a preservation instrument with a budget, not a narrative summary.

This is a Layer-1 playbook. Its protocol and rubric are static and auditable; its effect on real art
outcomes is unmeasured.

## Use when

- A studio must hand art direction to a new in-house illustrator, an outsourced vendor, or a contractor.
- A context-limited session needs the non-negotiable slice of a style guide, not the whole book.
- A packet already exists and a new amendment changed a binding value.
- Only a few shots, characters, or props are in scope and the bible is far larger than the task.
- An existing handoff brief must be audited for canon drift before it is reissued.

## Do not use for

- Setting the project-wide look from a blank page or from mood words — that is art direction, not compression.
- Editing plot, dialogue, or narrative structure.
- Judging whether a finished painting's composition works.
- Designing a fresh palette for a new piece.
- Writing hiring rubrics or performance reviews for art staff.
- Language translation of the bible (route to a translation workflow; this skill preserves values, not prose).

## Protocol

1. **Bound the scope before reading deeply.** State the target task in one line: shot list, chapter, unit
   or prop class. Everything outside that line is out of scope by default. Write the boundary down — it
   is the first line of the packet and the tie-breaker for every later cut.
2. **Extract binding values verbatim.** Copy, do not paraphrase: palette entries as exact hex or oklch with
   a named role; proportions as ratios (`1:7.5`, `1:2.75`); line weights with unit (`3px exterior /
   1px interior`); camera and lens rules; required motifs with their names.
3. **Extract hard taboos as testable prohibitions.** Keep the exact forbidden value or form ("no pure white
   #FFFFFF highlights", "no chrome mirror finishes"). A taboo the downstream artist cannot test against is
   not a taboo; it is decoration.
4. **Attach a source locator to every extracted item.** Section id, page, or amendment id. An invariant
   without provenance cannot be defended in review and must be tagged as such.
5. **Resolve amendments by precedence, never by merge.** An approved amendment replaces the older value
   inside its stated scope. State the current value, then record the superseded value as superseded.
   Never interpolate between the two.
6. **Compress in a fixed loss order.** Cut, in sequence: historical lore, production anecdotes, duplicate
   examples, prose filler, non-binding texture rationale. Stop cutting before the first measurable value.
7. **Measure against the budget and report the method.** Word count is measured; token count is estimated
   as characters divided by four unless the runtime measures it. State which was used.
8. **Demote, do not delete.** Material that matters but does not fit moves to a labelled optional tier with
   a pointer to its source section. Silent deletion is a BLOCKER.
9. **Grade the packet against the rubric.** Run the checklist in `references/packet-fidelity-rubric.md`
   before delivering. Fix BLOCKERs; disclose WARNs.

## Failure Modes / Anti-Patterns

- **Summary-first compression.** Rewriting the bible into pleasant prose before locating the values, so
  hexes are reconstructed from memory. Extract first, compress second.
- **Precision softening.** "Approximately", "around", "close to", or "roughly" applied to a value that was
  exact in the source. This is the single most common canon break.
- **Color paraphrase.** Any named colour substituting for a hex ("armor red") is loss, not compression.
- **Taboo pruning.** Taboos are short and look obvious, which makes them the easiest thing to cut and the
  most expensive thing to lose.
- **Amendment laundering.** Promoting an unapproved suggestion from chat or email to canon because it sounds
  like an improvement.
- **Gap filling.** Inventing a plausible hex, ratio, or motif when the bible is thin.
- **Scope creep by relevance.** Including "just one" spin-off example per invariant until the packet is a
  second bible.
- **Budget as permission.** Treating the cap as licence to soften numbers instead of cutting non-canon prose.
- **Locator theater.** Citing a section id that does not contain the cited value.

## Worked Example

Input: night-forest packet, budget 220 words. Source supplies palette `bark #2B2622`, `moonlight
#9BB8D3`, `lichen #A8C66C` (S2); trunk width:height `1:8` (S4); line weight `3px exterior / 1px
interior` (S6); Amendment A2 replaces lichen with `#B5D66B` for all arc-2 art; taboos: no pure white
`#FFFFFF` highlights, no saturated magenta. Fourteen paragraphs of founding lore are out of scope.

Packet output:

- Scope: Chapter 3 night forest, arc 2.
- bark `#2B2622` (S2); moonlight `#9BB8D3` (S2); lichen `#B5D66B` (S2 as amended by A2); trunk
  width:height `1:8` (S4); line weight `3px exterior / 1px interior` (S6).
- Hard taboos: no pure white `#FFFFFF` highlights; no saturated magenta.
- Amendment note: A2 supersedes `#A8C66C` with `#B5D66B` for arc-2 art.
- Deferred: founding lore (S1) omitted; pointer retained to S1.
- Budget: ~110 words of 220 cap; tokens estimated as chars/4.

Why this passes: the amended value replaces the old one rather than blending with it, the superseded value is
still recorded, both taboos survive verbatim, and nothing was rounded to hit the cap.

## Output Contract

Deliver a single Markdown packet with these sections in this order:

1. **Scope line** — task boundary in one sentence, plus what is explicitly excluded.
2. **Must-keep invariants** — verbatim values, each with named role and source locator.
3. **Hard taboos** — exact forbidden values or forms, each with a locator.
4. **Amendment overrides** — current value, superseded value, amendment id, and the scope it applies to.
5. **Deferred material** — what was moved to the optional tier, with pointers to source sections.
6. **Budget report** — measured word count, token figure with its method, and count of unresolved items.
7. **Conflict register** — every `[UNRESOLVED]` item with contrasting locators and the named owner.

Tag every material claim. Use `[VERIFIED]` when the value traces to a supplied locator, `[ASSUMED]` when it
comes from image-only or informal observation, and `[UNRESOLVED]` when two sources conflict.

## Verification Before Finishing

Run these checks and report actual results, not intentions:

- Grade the packet against `references/packet-fidelity-rubric.md`; every BLOCKER must be resolved or escalated.
- Re-read each retained hex, ratio, unit, and motif against the packet text character by character.
- Confirm each locator actually contains the value it is attached to.
- Confirm no value has acquired an approximating word during compression.
- Confirm the amended value appears alone as canonical, with the superseded value marked superseded.
- Confirm the taboo count matches the source for the in-scope set.
- Confirm the budget figure and its method are stated.
- If any check cannot be completed, say so explicitly and tag the affected claim `[UNRESOLVED]`.

## STOP and Escalate

Emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION: <owner and choice>` and stop
rather than guessing when:

- Fitting the budget would require rounding, approximating, or dropping a binding value or taboo.
- Two bible sections state different values and no approved amendment resolves them.
- Two hard taboos conflict inside the in-scope shot (for example a silhouette rule against a required prop size).
- The bible is image-only and binding values would have to be inferred from pixels.
- The bible is thin enough that the packet would need invented canon to be usable.
- An informal stakeholder message asks for a canon change with no signed amendment.

Never resolve an escalation silently. Never carry an unresolved conflict into a packet without the
`[UNRESOLVED]` tag and a named owner.

## Degraded-Mode Fallback

- **No token measurement available:** estimate tokens as characters divided by four, label it an estimate,
  and state the margin.
- **Image-only bible:** record observable notes as `[ASSUMED]`; treat nothing as binding until hexes and
  measurements are exported.
- **Budget below the invariant floor:** emit the invariant-only packet, tag it `OVER_BUDGET_CORE`, and
  escalate the budget rather than the canon.
- **Truncated or partial source:** packet only the sections actually supplied; list the missing sections by
  name rather than implying completeness.
- **Post-compaction resume:** re-read the scope line, the saved packet, and the amendment log before changing
  any finding. Never rebuild the packet from memory of an earlier turn.
- **Contradictory amendments:** apply the newest within its stated scope only, record both, and escalate.
