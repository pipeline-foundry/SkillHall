# Motif Collision Rubric

Severity and evidence rubric for internal motif self-collision audits. Apply before any
candidate motif is signed off against a register. Grade findings, do not rank taste.

## 1. Severity grading

| Level | Meaning | Required action |
|---|---|---|
| BLOCKER | Candidate is indistinguishable from a register entry at thumbnail scale in silhouette plus primary symbol, or the audit claims external legal clearance it never performed. | Hold candidate. Ship blocked until structural differentiation is supplied and re-audited. |
| WARN | Two of three dimensions match without documented family DNA, or a differentiation move is colour-only, orientation-only, or stroke-weight-only. | Reviewer must either redesign or record an explicit accepted-risk note with owner. |
| INFO | Single-dimension archetype adjacency (same animal, same primitive) with distinct silhouette and value pattern. | Log for register hygiene; no action required to ship. |

## 2. Comparison dimensions (must be graded independently)

- Silhouette skeleton: outer boundary family (shield, circle, diamond, triangle, organic,
  banner), dominant mass axis, and proportion ratio at 32 px.
- Primary symbol archetype: the one or two symbols that carry meaning; judge archetype,
  not drawing style.
- Value and negative-space pattern: where the dark mass sits, and which region is cut out.

A dimension is MATCH only when a reviewer could not tell the two entries apart while
squinting at 10 percent scale. Partial credit belongs to PARTIAL, never to MATCH.

## 3. Concrete failure modes

- FM-1 Silhouette lock: candidate reuses the register's outline and only redraws internals.
  Grade BLOCKER when the primary symbol also matches.
- FM-2 Symbol swap illusion: the outline changed but the symbol sits in the same optical
  position with the same value mass, so recall still fires on the register entry.
- FM-3 Undeclared family DNA: brief does not name the shared family, yet the auditor grants
  FAMILY_ECHO. Downgrade to HIGH_CONFUSION. Grade WARN minimum.
- FM-4 Recolour rescue: differentiation listed as hue, tint, gradient, or saturation only.
  Colour never resolves a structural collision. Grade BLOCKER when it is the only move.
- FM-5 Ornamental masking: adding filigree, texture, or slight rotation to hide a match.
  The underlying skeleton is unchanged, so the pass is false. Grade WARN.
- FM-6 Coverage inflation: register covers one faction or region but the report says the
  catalog is clear. Unscanned owners stay UNRESOLVED. Grade BLOCKER.
- FM-7 Clearance overreach: any phrase implying trademark safety or legal sign-off.
  Remove the claim or grade BLOCKER and escalate.

## 4. Anti-patterns to reject on sight

- Reporting similarity as a single percentage with no dimension breakdown.
- Comparing candidates to the three "most similar" entries and calling coverage complete.
- Accepting a filenames-only comparison as a completed structural audit.
- Treating two motifs as distinct because they belong to different products, while the
  studio ships them side by side in one UI.
- Silent edits to a register entry to make a collision disappear.

## 5. Quality checklist (all must be true before sign-off)

- Every candidate has a fingerprint: silhouette, primary symbol, value pattern.
- Each nearest-pair claim names the register ID, the owner, and the matching dimension.
- Every flagged pair carries at least two structural moves that change mass, axis,
  negative-space cut, or symbol archetype.
- Family-DNA claims quote the brief line that grants the exception.
- Register coverage is stated with counts and named gaps.
- External IP status appears as out-of-scope, never as clearance.
- Severity tags on every finding are BLOCKER, WARN, or INFO, not adjectives.

## 6. Edge cases

- Same symbol, different silhouette: usually INFO, unless value mass also mirrors.
- Same silhouette, different symbol, same value block: WARN. The dark mass is what the
  eye locks on at distance.
- Wordmark-dominant marks: judge the glyph skeleton, not the lettering colour.
- Animated or 3D candidates: grade the rest pose only, and mark motion behaviour UNRESOLVED.
- Deliberate series (rank badges, star tiers): declare the family once, then audit only
  within-series rank order and cross-series collisions.
- Suites exceeding context: bucket by silhouette family first, report per-bucket counts, and
  mark unseen buckets UNRESOLVED rather than guessing.
