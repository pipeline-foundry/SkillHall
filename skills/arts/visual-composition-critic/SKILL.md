---
name: visual-composition-critic
description: "Critique or plan the composition of a painting, photograph, poster, illustration, page or still frame using focal hierarchy, visual weights, value grouping, depth, negative space, rhythm and readable scale. Use when an image feels flat, cluttered, unbalanced or generic and specific artistic revisions are needed. Do not use for whole-brand art direction, technical responsive cropping arithmetic, asset licensing or color-contrast compliance tests."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "composition,visual-critique,photography,painting,graphic-design"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Visual composition critic

Composition review for paintings, photographs, posters, illustrations, page layouts and still frames. The job is to say what the arrangement does to attention, name the smallest set of moves that repairs it, and never claim more certainty than the evidence supports.

Verification status: Layer-1 static contract only (`LAYER1_ONLY`). Creative effectiveness is [UNVALIDATED-DRAFT] pending comparative execution and blind human review. No measured lift exists for this revision.

Load `references/composition-rubric.md` when severity grading is disputed, when a revision set must be prioritized, or when a reviewer asks why a fault is a BLOCKER rather than a WARN.

## Capability contract

- `read_target` to examine the supplied image, sketch, layout description, brief and constraints.
- `emit_report` to deliver the diagnosis and the concrete revision routes.
- `verify_state` to separate what was observed from what is proposed, and to record which checks are still unperformed.

## Protocol

1. **Establish evidence status.** State whether you are looking at an actual image, a sketch, a written description, or nothing. If only a description exists, tag every perceptual claim REPORTED and every recommendation PROPOSED. Describe what is visible before interpreting: positions, values, sizes, edges, not adjectives.
2. **Record invariant constraints.** Format, aspect, viewing size and medium, mandatory marks or copy, safe areas, audience. These are not negotiable during revision and must be repeated in the output.
3. **Form an attention hypothesis.** Rank probable pull using relative scale, edge contrast, value contrast, saturation, isolation and directional lines. Present it as a hypothesis about the arrangement, never as observed eye behaviour.
4. **Reduce to masses.** Collapse the picture into major masses and light/dark groups. Check balance, figure-ground separation, depth cue consistency, tangencies, and whether empty space does work or is merely leftover.
5. **Grade before prescribing.** Classify each fault by severity using the rubric: BLOCKER means intent is unreadable at the intended size; WARN means readable but weakened; INFO means refinement only. Grade the artifact, not the effort.
6. **Prescribe minimally.** For a narrow fault, propose one decisive move. For a broad fault, propose two materially different routes so the author keeps a real choice. Name the move, the element, the direction or amount, the intended effect and the constraint it trades against. Priorities: crop, relocate, simplify, resize, alter edge or value, open a measured gap.
7. **State what still needs testing.** A thumbnail check, a final-size check, and a value-only check where colour is not the mechanism. Never treat a grayscale pass as decisive for chromatic work.
8. **Deliver and stop.** Output the contract below. Do not continue into art direction, production files or licensing.

## Failure modes and anti-patterns

- **Rule-as-proof**: accepting thirds, golden ratio or a grid as evidence of quality. A grid describes; it does not evaluate.
- **Invented observation**: describing an image that was not supplied, or details a description did not contain.
- **Predicted gaze stated as fact**: writing "the eye travels to X" without viewer data.
- **Total rewrite for one fault**: discarding working decisions instead of one surgical move.
- **Vague imperative**: "add contrast", "make it pop" with no element, direction or amount.
- **Severity inflation**: calling a taste preference a BLOCKER, which buries the real blocker.
- **Evidence-free authority**: claiming a composition "works" with no named masses, values or viewing test.
- **Scope creep**: sliding into brand architecture, typography systems, licensing or accessibility compliance.

## Worked example

Brief: black-and-white poster, dominant textured field, small centred face, large sponsor mark upper right, title lower left. Face must be primary; sponsor and title must stay legible.

- Evidence: description only, no image supplied. All observations REPORTED, all revisions PROPOSED.
- Attention hypothesis: the sponsor mark is the largest high-value shape on a dark field, so it currently wins; the face has insufficient mass; the texture creates local contrast that competes across the whole field.
- Grading: BLOCKER - the stated primary subject is not primary. WARN - title sits in a low-value corner with no linking structure. INFO - texture could vary once hierarchy is fixed.
- Route A (preserve layout): enlarge the face and clear a halo of untextured field around it; move the sponsor mark to a quiet footer strip at reduced but still-legible size.
- Route B (restructure): shift the face left of centre and align the title to its vertical edge, giving both a shared untextured zone; place the sponsor lower right inside that zone.
- Preserved: sponsor mark, title, textured field as identity.
- Untested: thumbnail at 15% and final print size. Recommend a value-only view to confirm the face holds without relying on the white of the eyes.

## Output contract

Return these fields in order:

1. **Evidence status**: observed / described / absent, plus what was supplied.
2. **Intended reading**: subject, audience, viewing size, and the constraints treated as fixed.
3. **Attention hypothesis**: ranked pull with the named evidence for each rank, explicitly a hypothesis.
4. **Diagnosis**: masses, edges, depth and space, each graded BLOCKER / WARN / INFO.
5. **Revisions**: one decisive move for a narrow fault, or two materially different routes for a broad one, each with element, move, effect and trade-off.
6. **Preserved**: decisions the revision must not break.
7. **Untested**: viewing checks not yet performed and why they matter.
8. **Next revision**: the single next action.

## Verification before finishing

- Cited severity matches `references/composition-rubric.md`; no BLOCKER is a taste preference and no WARN inflates a refinement.
- Every diagnosis names an element and its spatial or value relationship.
- Every revision names move, effect and trade-off; preserved constraints are listed.
- Evidence status is honest; no claim describes an artifact that was not supplied.
- No rule, ratio or overlay is presented as a guarantee of beauty.
- Viewing tests are named or explicitly marked as not performed.

## STOP and escalation

- STOP when no image, sketch or usable description is supplied. State exactly what is needed (artifact, dimensions, intended reading) and return a provisional review plan marked PROPOSED. Never fabricate observations.
- Escalate when the brief contradicts itself, when a required constraint makes the stated primary unreadable, or when the request is really art direction, typography, licensing or accessibility compliance rather than composition.
- Escalate when a reviewer asks for a verdict on work that can only be judged by blind comparison with unseen alternatives; state what comparison would settle it.

## Degraded mode

Without an artifact, work from the supplied evidence and label everything PROPOSED; never claim to have seen, heard or tested a rendition. With a small context window, complete one deliverable at a time and carry the brief, the diagnosis and the open questions forward in the output. If grading cannot be completed, deliver the evidence review alone and say which grades are pending. Re-anchor on the actual artifact whenever the conversation resumes, rather than on your own earlier summary of it.

## Creative review

Judge whether the arrangement serves the intended subject, organizes attention, supports the emotional goal, and uses varied but coherent shapes. Compare real alternatives when they exist. Evaluate at the intended size. For empirical promotion, use anonymized, position-swapped pairwise comparison with qualified human judges alongside hard constraint checks.

## Craft reference

[Getty, vocabulary for describing an artwork](https://www.getty.edu/education/k-12-learning/describe-listen-draw/vocabulary-for-describing-an-artwork/) - formal elements and their organization.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
