---
name: moodboard-provenance-curator
description: Use this skill when a visual reference collection, moodboard, or lookbook needs a traceable provenance ledger before it becomes a brief — mapping each tile to its recorded origin, the exact attribute worth borrowing, and the copy-risk or unattributed-source status. Trigger on partial links, screenshot-only boards, single-artist concentration questions, and borrow-versus-avoid maps. Do not use for writing the full illustration brief from scratch (route to arts/illustration-brief-director), for legal clearance on copyright or trademark use, for scraping image sites, or for art direction of a finished piece.
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "moodboard,reference-provenance,attribution-ledger,visual-research,original-synthesis"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Moodboard Provenance Curator

A moodboard with thirty unlabeled screenshots invites a team to copy a whole picture instead of borrowing the one idea that mattered. This skill converts a reference collection into a provenance ledger that states, per tile, where it came from, what is worth taking, and what is off-limits — so the resulting brief directs original synthesis rather than reproduction.

**Honest status:** Layer-1 playbook. The judgment criteria live in `references/provenance-rubric.md`. No empirical effectiveness measurement (2x2 harness matrix) exists for this revision, so this package is `LAYER1_ONLY` and claims no `VERIFIED` status.

## Use when
- A board of inspiration images has partial credits, mismatched links, or none at all, and a written ledger is needed before a brief is issued.
- Someone asks which tiles are unattributed, which are over-concentrated on one creator, or what is safe to borrow versus off-limits to copy.
- A lookbook or reference deck must be classified as client-ready versus internal-only.
- A creative lead needs the borrow-versus-avoid split per reference so artists do not replicate whole works.

## Do not use for
- Writing the full illustration or visual development brief, including composition directives (route to `arts/illustration-brief-director`).
- Legal clearance, fair-use opinions, licensing negotiation, or infringement risk certification.
- Automatically scraping, downloading, or reverse-searching image sites.
- Critiquing a finished artwork's craft, or making art-direction choices in place of the creative lead.

## Protocol

1. **Enumerate and anchor.** Assign a stable `REF-01`, `REF-02` … to every supplied tile, crop, or filename. A tile that appears twice gets one ID and a duplicate note. Record the creator, page URL, publication or series, date, and any license text exactly as supplied — verbatim, including inconsistent romanization.
2. **Tier provenance.** `P1_COMPLETE` = creator and source page both recorded. `P2_PARTIAL` = one of the two. `P3_UNATTRIBUTED` = screenshots, reposts, or reverse-search crops with no origin. Every missing field is tagged `[SOURCE-MISSING]`; a field whose value is genuinely ambiguous (name variants) is tagged `[UNRESOLVED]`. A secondary host such as a Pinterest or aggregator repost is recorded as a secondary host, never as the creator's page.
3. **Split borrow from avoid.** For each tile, name the *borrowed attribute* as a concrete craft parameter — color temperature ratio, grain scale, negative-space ratio, camera angle in degrees, drape logic, value contrast. Then name the *non-borrowed whole-work element* — exact pose, distinctive composition arrangement, signature character design, emblem, full color script. "Borrow the vibe" is not an attribute; rewrite it or flag it.
4. **Measure concentration on independent sources.** Count tiles per confirmed creator as a fraction with an explicit denominator. Flag `SINGLE_SOURCE_DEPENDENCE` above 30%. Two tiles from the same URL count as one source, not two. Where name variants make the creator count uncertain, report a bounded range rather than false precision.
5. **Flag direct copy risk.** `DIRECT_COPY_RISK` applies when the intended borrow is a distinctive composition, an exact character outfit, a protected logo or emblem placement, or an instruction to replicate one recognizable work. Record the flag on the tile row *and* in the cleanup list.
6. **Classify cross-tile patterns.** An attribute supported by three or more independent creators is `CONSENSUS_ATTRIBUTE` and is the safe raw material for original synthesis. An attribute appearing under one creator is `IDIOSYNCRATIC_TO_REF-n`; two creators is `PARTIAL_CONSENSUS`. Count creators, never tiles.
7. **Close with the brief sentence and the cleanup order.** State the original-combination guidance, the presentation status (external-ready or internal-only), and every action needed before client release: trace, replace, rewrite, or diversify.

## Failure Modes and Anti-Patterns

| Failure | Why it is fatal | Correct handling |
| :--- | :--- | :--- |
| Inventing a plausible artist or URL for a bare crop | Poisons the client deck with fabricated attribution | `P3_UNATTRIBUTED` + `[SOURCE-MISSING]` |
| Certifying a reference as copyright-free | Out of scope and often wrong | State that provenance records origin, not permission |
| Merging spelling variants of a name silently | Distorts concentration math | Keep verbatim strings, bound the range, mark `[UNRESOLVED]` |
| Reporting "about 40%" | Unfalsifiable | Report `2 of 5 tiles = 40%` |
| Counting two tiles from one page as two creators | Inflates consensus | Count independent sources |
| Dropping unattributed tiles to tidy the ledger | Hides the real exposure | Keep them; they are the work order |
| Recording a repost link as the creator's page | Misstates provenance | Label the secondary host |
| Softening copy risk into prose only | The flag gets lost | Flag the row and the cleanup list |

## Worked Example

Input: five tiles for a print campaign. REF-01 Ana Ruiz, `https://example.com/ana-1`, borrow "terracotta/cream temperature ratio". REF-02 Ana Ruiz, `https://example.com/ana-2`, borrow "grain texture". REF-03 Ana Ruiz, `https://example.com/ana-3`, brief says "copy this exact pose and layout". REF-04 unknown Pinterest repost, borrow "lighting mood". REF-05 Ben Ito, `https://example.com/ben-5`, borrow "25-degree low camera angle".

Output shape:

- REF-01 `P1_COMPLETE` — borrow color temperature ratio; avoid exact dancer pose.
- REF-02 `P1_COMPLETE` — borrow grain texture.
- REF-03 `P1_COMPLETE` on provenance, `DIRECT_COPY_RISK` on intent — rewrite the brief to borrow layout density or rhythm, not the specific pose arrangement.
- REF-04 `P3_UNATTRIBUTED`, creator and origin `[SOURCE-MISSING]` — trace or replace before external release.
- REF-05 `P1_COMPLETE` — borrow the 25-degree camera angle; `IDIOSYNCRATIC_TO_REF-05`.
- Concentration: Ana Ruiz 3 of 5 tiles = 60%, above 30% → `SINGLE_SOURCE_DEPENDENCE`.
- Brief sentence: derive lighting and camera grammar from the three independent creators; commission an original pose; hold REF-04 out of the client deck until traced.

## Output Contract

1. **Provenance Ledger** — table with `REF-nn`, creator, source URL, secondary host (if any), provenance tier, license note, status tags.
2. **Attribute Borrow Map** — one row per tile: borrowed attribute (craft parameter) and non-borrowed whole-work element marked do-not-copy.
3. **Risk Register** — `SINGLE_SOURCE_DEPENDENCE` with the computed fraction and bounded range where applicable; `DIRECT_COPY_RISK` per tile; all `P3_UNATTRIBUTED` tiles listed.
4. **Synthesis Sentence** — the original-combination guidance the brief can quote directly.
5. **Cleanup Order** — trace, replace, rewrite, or diversify actions, each tied to a `REF-nn`.
6. **Presentation Status** — explicitly external-ready or internal-only, with the count of unresolved tiles.
7. Status tags on every material claim: `[SOURCE-MISSING]`, `[UNRESOLVED]`, or `[OBSERVED-ONLY]` for visible-attribute descriptions that are not credits.

## Verification Before Finishing

Check the deliverable against `references/provenance-rubric.md` before reporting done, and confirm all of the following by inspection:

1. Every supplied tile appears exactly once with a `REF-nn`; no tile was dropped for being unattributed.
2. No creator, URL, date, or license value exists that was not supplied verbatim; every gap carries `[SOURCE-MISSING]` or `[UNRESOLVED]`.
3. Every provenance tier matches its recorded fields — P1 needs both creator and page, P2 exactly one.
4. Every concentration figure is a fraction with counts, computed over independent sources.
5. Every `CONSENSUS_ATTRIBUTE` cites three or more independent creators.
6. Every flag in the risk register also appears in the cleanup order.
7. No sentence asserts legal clearance, fair use, or license sufficiency.
8. Presentation status is stated, with the unresolved-tile count.

If any check fails, fix the ledger and re-run the checklist. Report only what the checks confirm.

## STOP and Escalate

- **STOP** before inventing any artist, studio, URL, date, or license type. Mark `P3_UNATTRIBUTED` with `[SOURCE-MISSING]` instead.
- **STOP** before writing any statement about copyright, fair use, licensing, or non-infringement, even when asked directly. Restate the boundary and route to counsel.
- **STOP** before describing a screen or spec as client-ready while unattributed tiles remain — mark it internal-only.
- **ESCALATE** when a client explicitly demands a recognizable artist's or studio's signature style for commercial use, or when a deadline precedes source tracing.
- Emit the halt line as: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <decision owner and choice>`.

## Degraded Mode

- **Screenshots with no metadata.** Tier all P3, describe only observable attributes, tag them `[OBSERVED-ONLY]`, and deliver a trace-and-replace work order instead of a citation table.
- **Name variants present.** Keep every verbatim string, mark identity linkage `[UNRESOLVED]`, and report concentration as a range covering both merge scenarios.
- **Board exceeds context.** Process tiles in numbered batches, and merge cross-tile counts only after every batch is indexed — never tally consensus from a partial set.
- **No web access and no asset logs.** State plainly that tracing is pending and that the board is internal-only; do not substitute speculation for a search.
- **Session resumed or compacted.** Re-read the supplied tiles and the saved ledger from disk, re-confirm every tier and fraction, then continue. Do not restate findings from memory.
