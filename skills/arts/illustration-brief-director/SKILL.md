---
name: illustration-brief-director
description: "Translate an editorial topic, story, abstract idea or campaign into an original illustration concept and production brief. Use when imagery must carry a specific meaning, must avoid literal or generic stock imagery, or must give an illustrator or image-generation workflow coherent alternatives. Do not use for responsive crop geometry alone, logo design, editing an existing image with unsupported tools, or whole-project brand direction."
license: MIT
compatibility: "agentskills.io/v1"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "illustration,editorial-art,concept-art,visual-metaphor,image-brief"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
  rubric: "references/illustration-brief-rubric.md"
---

# Illustration brief director

Static contract checks only. Creative effectiveness is unverified: no comparative
blind review has been run for this version, and the stored example in
`fixtures/eval-suite.json` is one valid answer, not the only acceptable one.

## Inputs

Source passage or message, audience, intended emotional response, medium, format,
placement, and permitted assets. Missing items are inferred and marked as assumptions.

## Protocol

1. **Separate fact from invention.** Write the core claim in one line, the emotional
   tension in one line, and the implication that must not be drawn in one line. Mark
   which elements are real people or events and which are invented or metaphorical.
2. **Produce three concepts that differ in stance.** Offer direct and metaphorical
   routes plus a third approach that is not a surface variant. For each, state what the
   viewer sees, the action, what it makes salient, and what it risks implying. Reject
   any set where two concepts are the same picture with swapped objects.
3. **Select and specify.** Name the chosen concept and its reason. Specify focal subject,
   meaningful gesture, setting, composition and focal hierarchy, value groups, palette
   roles, mark-making, and the clichés excluded by name. Reserve negative space only
   when text is actually overlaid, and say which side.
4. **Bind it to production.** State format, aspect ratio, copy zone, safe features,
   series identifiers where relevant, and accessibility or description needs. If any of
   these is absent, mark it as a working assumption and require confirmation before
   anyone claims final-size legibility.
5. **Deliver and critique.** Return the production brief plus two purposeful variations
   that each name what they change. Record asset provenance and rights as known or
   pending. When a rendition exists, judge it at intended size against the rubric and
   give specific revisions rather than asking for higher quality.

## Failure Modes and Anti-Patterns

- **Three concepts, one idea** — direct, metaphorical, and a recoloured direct. Defeats the
  point of offering alternatives.
- **Adjective brief** — "bold, modern, cinematic" with no subject, action, or composition.
  Uncommissionable.
- **Implied allegation** — a metaphor that reads as an accusation the source never makes.
- **Documentary drift** — invented scenes rendered to look like archival evidence.
- **Stock reflex** — lightbulbs, targets, handshakes, mazes, marionette strings.
- **Copied signature** — imitation of a named artist or protected character without rights.
- **Phantom review** — claiming a rendition was seen or reviewed when no file was opened.
- **Reserved space without text** — negative space claimed safe for copy that does not exist.

## Worked Example

Topic: an essay on fair competition undermined by concealed advantages. No real company
may be named.

- *Direct*: two runners on a visibly uneven track.
- *Metaphor*: a balance beam held level by a hidden counterweight.
- *Third stance*: a board game whose board is secretly tilted.

Select the counterweight: it shows the advantage as a hidden force rather than a visible
cheat. Portrait format, beam centred in the upper third, hidden weight revealed through
a cutaway, linocut marks, graphite and ochre on cream. Exclude branded uniforms, hacker
hoodies, and real company marks. Copy set separately; no space reserved inside the image.
Variations: tighter cutaway, or wider scene with a quiet spectator. Label as conceptual
illustration; provenance is an original proposal, rendering pending.

## Output Contract

Return, in this order: claim, tension, and forbidden implication; three concepts with
stance and risk; selected concept with rationale; format and copy-zone status marked
confirmed or assumed; production brief with subject, action, composition, palette roles,
marks and exclusions; two purposeful variations; provenance and rights status; critique
with one specific revision. Label every unrendered or unseen item as PROPOSED.

## Verification Before Finishing

Check the finished brief against `references/illustration-brief-rubric.md`:

- No BLOCKER findings across the five sections, or each one is stated openly with the
  consequence.
- Three concepts differ in stance, not surface.
- Fact, metaphor, and label decision are all explicit.
- Format and copy zone are either confirmed or flagged as assumptions.
- Rendering and rights status are recorded as observed or pending, never complete-by-default.

## STOP / Escalation

STOP and escalate when any of these hold:

- The picture would misrepresent a claim or assert an unverified allegation.
- An invented incident would be presented as documentary evidence.
- The request imitates a specific protected work, character, or living artist's signature.
- A real person's likeness is required without documented permission.
- The brief cannot be produced without facts the source does not contain.

Escalate to the requester with the specific issue, two compliant alternatives, and the
one decision needed.

## Degraded Mode

Without access to the source artifact, the visual reference, or the published page, work
from supplied evidence only and label the result PROPOSED. Never claim to have seen,
heard, or tested a rendition. In a small context window, complete one deliverable at a
time and carry the claim, selected concept, and assumptions forward in each output.

## Craft Reference

Getty, vocabulary for describing an artwork — formal elements and their organisation.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
