---
name: motif-collision-auditor
description: "Audits proposed motifs, emblems, silhouettes, or faction symbols against an internal motif register to flag accidental self-duplication and look-alike confusion before release. Use when a team shipping many characters, houses, badges, or icon motifs has an existing register and needs to know whether a new candidate repeats a visual idea already owned internally. Do not use for external trademark searching or legal clearance, single-image lighting or composition critique, designing a brand-new motif from scratch, or text-plagiarism checks."
license: MIT
compatibility: "Any agent runtime that can read supplied artifacts and briefs"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "motif-deduplication,silhouette-overlap,crest-collision,ip-register,visual-identity"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Motif Collision Auditor

Cross-check new visual ideas against your own catalog before they ship. Separate real
structural collision (same silhouette skeleton plus key motif) from superficial
resemblance, so teams diversify on purpose instead of by accident.

Layer 1 static contract verification only. Empirical effectiveness is unmeasured: this
skill ships a judgment procedure and a graded rubric, not a validated detector.

## Use when

- A team has a motif register (IDs, owners, shapes, symbols, value notes) and a batch of
  candidates to clear before pitch, review, or production.
- Two shipped marks feel too close and no one can articulate why.
- A series is growing and someone must separate intended family DNA from accidental copies.

## Do not use for

- Trademark databases, legal clearance, or infringement opinions. Explicitly out of scope.
- Craft critique of one image: lighting, focal hierarchy, anatomy, colour harmony.
- Greenfield ideation: inventing motifs that do not exist yet.
- Text-level plagiarism or copy-redundancy audits.

## Inputs

- Candidate list with IDs, plus sketch notes or shape summaries.
- Register with motif ID, owner, silhouette family, signature symbol, value pattern.
- Collision scope: whole catalog or one product line, faction, or series.
- Family-resemblance policy: which families the brief explicitly declares.

## Protocol

1. Normalize every candidate and register entry into one fingerprint: outer silhouette
   family, dominant mass axis, one to three key symbols, high-level value distribution.
2. Compare each candidate to every in-scope register entry on three independent
   dimensions: silhouette skeleton, primary symbol archetype, value and negative-space
   pattern. Grade each dimension MATCH, PARTIAL, or DISTINCT. Reserve MATCH for pairs that
   are indistinguishable at 10 percent scale.
3. Classify severity: SELF_DUPLICATE when all three match; HIGH_CONFUSION when two match
   and at least one of them is silhouette or primary symbol; FAMILY_ECHO when exactly one
   dimension matches and the brief declares the family; DISTINCT otherwise.
4. Honour family-DNA exceptions only when the brief names the shared family. Absent that
   line, a shared family trait is HIGH_CONFUSION, not FAMILY_ECHO.
5. For every SELF_DUPLICATE or HIGH_CONFUSION pair, list the matching attributes side by
   side with register ID and owner so a reviewer can verify in seconds.
6. Propose at least two differentiation moves per flagged pair that change structure:
   silhouette mass, mass axis, orientation, negative-space cut, or symbol archetype swap.
   Recolour is never a differentiation move.
7. State readiness: pass (DISTINCT or approved FAMILY_ECHO), held for redesign, or
   unresolved for lack of register coverage.

## Failure Modes and Anti-Patterns

- Recolour rescue: hue, tint, or gradient swapped while silhouette and symbol stand.
  Reject; the collision is unchanged.
- Symbol swap illusion: outline changed, symbol keeps the same optical position and value
  mass, so recall still fires on the old entry.
- Ornamental masking: filigree, texture, or slight rotation hiding an intact skeleton.
- Coverage inflation: one region or faction scanned, whole catalog declared clear.
- Clearance overreach: any sentence implying trademark or legal safety.
- Percentage-only reporting: a similarity number with no dimension breakdown.
- Register tampering: editing an entry so the collision disappears. Never do this.

See references/motif-collision-rubric.md for severity definitions and the full failure
catalogue.

## Worked Example

Register R1 (Shield of Solar): vertical shield, lion rampant, top-heavy value mass.
Candidate C1: vertical shield, lion rampant, top-heavy value mass. Brief declares no
family link to Solar.

Finding: BLOCKER, SELF_DUPLICATE against R1 (three of three dimensions match, no family
DNA granted). Moves: (1) replace shield with an angular banner and change the lion to
couchant with an asymmetric negative-space cut; (2) keep the shield for heraldic unity but
swap the lion for two interlocked keys. Verdict: held for redesign. External IP status:
out of scope.

## Output Contract

- Fingerprint table: candidate ID, silhouette family, primary symbols, value pattern.
- Collision matrix: candidate x nearest register IDs, per-dimension grades, severity tag.
- Flagged pairs with matching attributes listed side by side, register ID and owner named.
- At least two structural differentiation moves per flagged pair.
- Register coverage statement with counts and named gaps.
- Every claim carries an evidence tag: verified from a supplied locator, ASSUMED, or
  UNRESOLVED where evidence is missing.

## Verification Before Finishing

1. Check every finding against references/motif-collision-rubric.md severity grading; a
   BLOCKER-labelled collision must show all three dimensions matching or a clearance
   overreach.
2. Confirm each family-DNA claim quotes the brief line that grants it.
3. Confirm no sentence claims legal or trademark safety.
4. Confirm register coverage is stated with counts, and unscanned owners are UNRESOLVED.
5. Confirm every flagged pair has two moves that change structure, not colour.
6. Confirm all artefact references point to locators the requester actually supplied.

## STOP and Escalation

- STOP before saying any motif is trademark-safe or legally clear. Internal registers only.
- STOP when the register is missing or partial: mark the coverage boundary, label unscanned
  owners UNRESOLVED, and do not certify the catalog.
- Never treat a hue change alone as differentiation from a SELF_DUPLICATE pair.
- ESCALATE when a client-facing flagship mark collides with a core hero motif of another
  product line, or when a stakeholder pressures for a pass on an unresolved BLOCKER.
- Emit on halt: [ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION:
  <owner and choice>.

## Degraded-Mode Fallback and Re-Anchoring

- No numeric geometry: describe silhouette and negative space textually and mark geometric
  precision ASSUMED until vector outlines arrive.
- Register entries are filenames or thumbnails only: flag candidates for human visual
  check and state that automatic comparison is incomplete.
- Register exceeds context: bucket by silhouette family first, report per-bucket counts,
  and name near-miss pairs left unexamined.
- After context compaction or session resume: re-read the active inputs and the saved
  deliverable, restate the current findings, and only then continue.
