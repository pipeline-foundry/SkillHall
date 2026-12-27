---
name: brand-likeness-boundary-planner
description: "Converts supplied likeness, talent, or mascot permission terms into drawable positive and negative visual guardrails for briefs, pose sheets, and scene concepts. Use when a creative team has written permission terms or brand character rules and needs approved poses, settings, pairings, and forbidden depictions spelled out for illustrators, photographers, or art directors. Do not use for legal opinions on IP or publicity rights, auditing contract red-flag clauses (route to research/contract-clause-triager), designing original character anatomy from scratch (route to arts/character-visual-designer), or drafting the permission terms themselves."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "likeness-guardrails,mascot-rules,brand-safety,creative-brief,usage-permissions"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Brand Likeness Boundary Planner

An illustrator should never have to read a licence to know what a licensed face or mascot may not do in frame. This skill translates supplied permission terms into drawable rules and marks the gaps for the rights holder.

**Status:** `LAYER1_ONLY`, `depth_tier: playbook`. Static contract only. Whether a boundary sheet actually reduces rework is unmeasured; a human reviews the sheet.

## Use when / Do not use for

**Use when:**
- A team holds written permission terms, a talent release summary, or a brand character usage manual and needs it expressed as instructions an artist can follow.
- Concept briefs already exist and may cross a boundary.
- Reviewers need to see which concepts are approved, forbidden, or gray-zone before art is commissioned.

**Do not use for:**
- Legal opinions on infringement, fair use, parody defences, or right of publicity. Route to counsel.
- Auditing a contract for red-flag or indemnity clauses (route to `research/contract-clause-triager`).
- Designing original character anatomy or silhouette from scratch (route to `arts/character-visual-designer`).
- Writing, negotiating, or "interpreting loosely" the permission terms themselves.
- Cleaning, colouring, or compositing final art assets.

## Inputs

- Written permission summary or brand character usage manual (non-confidential excerpts).
- Target deliverable formats and dates (OOH, packaging, social sticker, event backdrop).
- Approved products, tones, co-branding restrictions, and rival marks to keep out of frame.
- Sign-off owner, review stage, and escalation path.

If the only "permission" is verbal, an email fragment, or a stakeholder's memory, treat it as absent and run in degraded mode.

## Protocol

1. **Separate fact from assumption.** List each documented allowance (channel, territory, duration, product category) with its locator. Tag anything without a locator `[UNVERIFIED]`.
2. **Fix the canonical look block.** Record must-keep facial proportions, signature palette tokens, costume and logo lockups, and supplied minimum clear-space or reproduction-size limits as numbers.
3. **Build the Approved Contexts table.** One row per permitted setting, prop, gesture, and framing, each with a concrete visual example an artist can draw today.
4. **Build the Forbidden Depictions table.** Take every stated exclusion, then add the four default tests: rival or competitor adjacency, alcohol/tobacco/weapons, political or crisis framing, and altered or synthetic face and voice.
5. **Probe the gray zone.** Satire and exaggeration, before/after body edits, news and crisis adjacency, co-brand frames, and AI face-swap or voice pairing.
6. **Rewrite violating briefs.** Keep the creative intent; change setting, prop, or gesture. Show BEFORE and AFTER lines rather than a verdict.
7. **Route approval.** Name the role that signs off and the stage at which they see it (sketch, comp, or final).
8. **Grade the sheet** against `references/likeness-boundary-rubric.md` before delivering.

## Failure Modes and Anti-Patterns

| Failure | Why it hurts | Correction |
| :-- | :-- | :-- |
| Invented allowance ("probably fine for TV") | Ships art the terms exclude | Delete the claim; escalate |
| Vague prohibitions ("inappropriate contexts") | Artist cannot tell pass from fail | Enumerate drawable instances |
| Prohibitions only, no approved contexts | Team over-restricts and the concept dies | Always pair with Approved Contexts |
| Ratio, palette, or clear space stated as taste | Unverifiable and gets argued | Quote the supplied number or tag `[UNVERIFIED]` |
| Silent resolution of conflicting documents | One date or territory silently wins | Keep both visible, block sign-off |
| Restating the clause verbatim | No translator, no value | Convert to setting, prop, gesture, framing |
| Editing the face or body to fit a scene | Touches the highest-risk boundary | Escalate instead of redrawing |
| Placeholder text reaching the artist | Blocks execution | Name the token or tag `[ASSUMED]` |

## Worked Example

Supplied term: "Mascot may appear on packaging and in-store in Canada until 2027-03-31; never holding drink containers; keep the 1:3 head-to-body ratio; brand manager Ahmed approves comps."

- Approved: grocery shelf scene, mascot holding a paper grocery bag, 1:3 ratio, clear space intact.
- Forbidden: beverage aisle, any can or bottle in frame, cropped ratio for a square pack.
- Gray zone: a summer-festival pack where a rival mark appears on a neighbouring shelf — route to Ahmed before comps.
- Rewrite: BEFORE "mascot toasting with a soda can at a picnic"; AFTER "mascot offering a fruit basket at a picnic, 1:3 ratio, no branded beverage in frame."
- Not claimed: no statement about legality or territory beyond Canada, no claim that the packaging is cleared.

## Output Contract

1. **Permission basis ledger** — allowance, scope, locator, and tag per line.
2. **Canonical look block** — proportions, palette tokens, lockups, clear-space and size numbers.
3. **Approved Contexts table** — setting, prop, gesture, framing, visual example.
4. **Forbidden Depictions table** — exclusion, source, drawable instance.
5. **Gray-zone list** — each item with its escalation owner.
6. **Brief rewrites** — BEFORE/AFTER pairs for every violating concept.
7. **Approval routing line** — role plus review stage.
8. **Status tags** on every material claim: `[VERIFIED]`, `[UNVERIFIED]`, `[UNRESOLVED]`, or `[ASSUMED]`.

## Verification Before Finishing

- Walk the checklist in `references/likeness-boundary-rubric.md`; zero BLOCKERs may remain.
- Re-read each Approved and Forbidden line and confirm a locator is attached.
- Confirm no sentence asserts legal clearance or predicts enforcement.
- Confirm every gray-zone row names an owner.
- Confirm the canonical look block uses supplied numbers, not estimates.
- If any check fails, deliver as `[UNRESOLVED]` draft with the failing lines listed.

## STOP and Escalation

- **STOP** if asked whether a use is legal, infringing, or covered by fair use. State the scope limit and route to counsel.
- **STOP** if permission terms are missing or contradictory. Emit a provisional sheet tagged `[UNRESOLVED]`; never invent allowances.
- **STOP** at any request to edit face or body proportions, age, skin tone, or identity to make a scene work.
- Never invent quotes, testimonials, or endorsements for a real person in examples or mockups.
- Emit: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-Mode Fallback

- **Image-only or partial manuals:** list which tokens could not be measured and use descriptive placeholders tagged `[ASSUMED]`.
- **Unspecified channel or territory:** default to the strictest supplied channel and territory, and label the assumption.
- **Conflicting documents:** keep both values visible and block final sign-off until the owner resolves them.
- **Verbal permission only:** restrict output to internal concept sketches; no public release, manufacturing, or media placement.
- **Post-compaction or resumed session:** re-read the active inputs and the current sheet, restate which rules are grounded and which are tagged, and only then continue. Never carry a remembered allowance forward without its locator.
