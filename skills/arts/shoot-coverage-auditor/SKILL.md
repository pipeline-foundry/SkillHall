---
name: shoot-coverage-auditor
description: "Audits a proposed photo edit or contact-sheet selection against the shoot brief and the full capture log, exposing dropped angles, burst redundancy, cherry-picked lighting, and invented frame IDs, then proposes exact verified swap-ins. Use when you have a larger captured shot log plus a proposed shortlist (selects, portfolio set, lookbook spread) and must prove required subjects, angles, focal lengths, orientations, and lighting conditions are honestly represented, or must check whether a caption overclaims what the edit shows. Do not use for critiquing the composition or retouching of a single chosen photograph, planning an initial shot list before a shoot, grading color, or running statistical significance tests."
license: MIT
compatibility: "agentskills.io/v1; harness-agnostic; no network or filesystem writes required"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "shot-coverage,selection-bias,contact-sheet,focal-coverage,photo-edit"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Shoot Coverage Auditor

A contact sheet can look strong while hiding systematic gaps or cherry-picking the one flattering angle. This skill compares **what was selected** against **what was captured** and against **what the brief required**, and it separates honest artistic curation from misleading selection.

**Status honesty:** `LAYER1_ONLY`, `depth_tier: playbook`. This is a judgment-craft package: a deep protocol plus a domain rubric. No deterministic verifier is bundled, so no `status: VERIFIED` claim is made and empirical lift is unmeasured.

Load `references/coverage-audit-rubric.md` before grading anything — it fixes metric formulas, the BLOCKER/WARN/INFO rules, and the edge cases that decide disputes.

## Use when ... Do not use for ...

**Use when**
- A shortlist exists and a full shoot log (or its category counts) exists, and someone must prove coverage or approve the edit.
- A caption or delivery note claims breadth — "typical day", "all weather", "all four models" — and the edit must be checked against that claim.
- A client asks why an angle, look, colorway, or orientation is missing from the selects.
- A swap must be recommended using only frame IDs that provably exist in the log.

**Do not use for**
- Composition, cropping, exposure, or retouching critique of individual frames.
- Pre-production shot lists, focal plans, or lighting plans (that is planning, not auditing).
- Color grading, skin-tone matching, or background removal of the selects.
- Statistical inference, z-tests, or significance claims about viewer behavior.
- Scrubbing metadata or deleting files; this skill reports and proposes, it never mutates the shoot.

## Protocol

Run the steps in order. Each step emits evidence; a later step may not assume what an earlier step failed to establish.

1. **Name the curation mode.** Read the brief and record either `HERO_CURATION` (best-frame gallery), `REPRESENTATIVE_COVERAGE` (the set must stand for the shoot), or `CONTRACT_DELIVERABLE` (counts are contractual). Every later grade depends on this one word; if the brief is silent, say so and default to `REPRESENTATIVE_COVERAGE` with a note that the mode is `[ASSUMED]`.
2. **Reconcile IDs.** Map every selected ID to a log row. List selected IDs with no row as `UNKNOWN_FRAME`; list brief-mandated exclusions that survived into the shortlist as `EXCLUSION_VIOLATION`.
3. **Cross-tabulate.** Build captured versus selected counts across subject/look, angle (front, 3/4 left, 3/4 right, profile, top-down, detail), orientation, focal bucket (wide <35mm, standard 35-70mm, telephoto >70mm equivalent), and lighting condition.
4. **Compute shares.** Report `selection_share = selected/captured` and `shortlist_share = selected/total selected` per bucket, with denominators visible. Never print `0%` for a bucket with zero captures — that is a capture fact, not a curation fact.
5. **Classify gaps** using the rubric thresholds: `DROPPED_CATEGORY`, `OVER_CONCENTRATED`, `REDUNDANT_BURST`, `CAPTURE_GAP`, `SELECT_GAP`, `UNKNOWN_FRAME`.
6. **Measure redundancy.** Count selected frames sharing subject, angle bucket, and lighting inside one burst; total the slots those bursts consume and name the requirement those slots crowd out.
7. **Check brief minimums.** For each requirement (for example >=1 detail per product, >=1 portrait per two looks, >=1 wide context per location) record met or the exact shortfall integer.
8. **Test the claim, not the taste.** Compare any caption or delivery note against the measured distribution. A breadth claim contradicted by the edit is a BLOCKER; the same distribution under an honest narrow caption is INFO.
9. **Propose swaps.** Using `propose_diff`, name redundant or unknown IDs to drop and verified log IDs to add, pairing each addition with the requirement it satisfies. Never propose an ID that is not in the log.

## Failure Modes / Anti-Patterns

- **Invented frames.** Producing `IMG_4022` because `IMG_4021` exists. Any ID not traceable to a log row is a BLOCKER; propose nothing until the row is supplied.
- **Statistical veto of curated work.** Rejecting a hero selection for being unrepresentative when the brief asked for heroes. Report the distribution, respect the mode.
- **Percentage theatre.** Quoting a 0% share for an empty bucket, which frames a shoot failure as a curation failure.
- **Compliance theatre.** Declaring a brief met because one frame technically sits in a bucket it does not semantically serve (a "detail" that is actually a full-length).
- **Burst laundering.** Counting six near-identical frames of one pose as six independent votes for coverage.
- **Caption repair by silence.** Deleting an overclaiming caption instead of reporting the disagreement between edit and claim.
- **Scope creep into taste.** Telling the art director which frame is more beautiful; that is out of scope and it corrupts the audit.

## Worked Example

**Input.** Brief for two looks: >=1 front, >=1 profile, >=1 detail per look. Log: L1 has 20 front (101-120), 5 profile (201-205), 5 detail (301-305); L2 has 15 front (401-415), 0 profile, 5 detail (501-505). Shortlist: 101,102,103,104,105, 201, 401,402,403, 901.

**Audit.**
- Mode: `REPRESENTATIVE_COVERAGE`.
- ID 901 has no log row -> `UNKNOWN_FRAME` (BLOCKER).
- L1 front 5/20 met, but 101-105 are one consecutive burst -> `REDUNDANT_BURST`, 4 excess slots.
- L1 detail 0/5 -> `DROPPED_CATEGORY`, brief shortfall 1.
- L2 profile: 0 captured -> `CAPTURE_GAP`, not a selection fault.
- L2 detail 0/5 -> `DROPPED_CATEGORY`, shortfall 1.

**Output excerpt.** Drop 102, 103, 104 and 901; add 301 (satisfies L1 detail) and 501 (satisfies L2 detail); hold one slot pending the L2 profile reshoot decision. Escalate `CAPTURE_GAP` on L2 profile to the producer: no selection can create a frame that was never shot. Confirm disposition of 901 before delivery.

## Output Contract

Deliver these sections, in this order, and omit none:

1. **Mode and scope** — curation mode, brief source locator, log row count, shortlist count.
2. **Reconciliation** — `UNKNOWN_FRAME` and `EXCLUSION_VIOLATION` list with IDs.
3. **Coverage table** — captured, selected, `selection_share`, `shortlist_share` per subject/look, angle, orientation, focal bucket, lighting.
4. **Classifications** — each `DROPPED_CATEGORY`, `OVER_CONCENTRATED`, `REDUNDANT_BURST`, `CAPTURE_GAP`, `SELECT_GAP` with counts and grade.
5. **Brief compliance checklist** — requirement, threshold, met or shortfall integer.
6. **Swap list** — drop ID -> add ID, each addition tied to one requirement.
7. **Claim check** — caption or delivery text versus measured distribution, graded.
8. **Escalations** — the `[ESCALATE]` lines produced below.
9. **Unresolved** — every `[UNRESOLVED]` item with the evidence needed to close it.

Every material claim carries its grade and its locator (log row, brief clause, or caption text). An unqualified sentence is a defect in the report.

## STOP and Escalation Rules

- **STOP** before emitting any swap built on an ID that is not in the supplied log. Emit `[UNRESOLVED] MISSING_ID: <id> | NEEDED: <log row>`.
- **STOP** the cross-tab for a dimension when a required field (angle, focal length, lighting) is blank for more than 20% of rows; report the dimension as partial rather than approximate it.
- **STOP** and re-read the brief when the curation mode is ambiguous, rather than defaulting silently.
- **ESCALATE `CAPTURE_GAP`** when a contract-mandated category was never shot: selection cannot repair it.
- **ESCALATE `EXCLUSION_VIOLATION`** to the client owner immediately; do not quietly swap it out.
- Refuse to grade a hero gallery as a coverage failure when the brief names `HERO_CURATION`; convert the finding to INFO and state why.
- Escalation line format: `[ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-Mode Fallback

- **Missing focal or lighting fields.** Run the cross-tab on populated dimensions only and label the rest `[UNRESOLVED]`; never impute a bucket.
- **Log too large for context.** Reduce to counts per cross-tab cell first, and request raw rows only for the cells that decide a classification.
- **No burst identifiers.** Group consecutive frame numbers within 3 of the same subject and angle as `PROBABLE_BURST` and label it an inference, not a finding.
- **Counts only, no per-frame rows.** Audit category shares and brief minimums; skip per-frame reconciliation and say explicitly that `UNKNOWN_FRAME` detection was not possible.
- **After compaction or session resume.** Re-anchor on the supplied brief and log, restate the curation mode, then confirm every prior number against the artifact before reissuing any grade.

## Verification Before Finishing

Before the report leaves your hands, confirm:

- [ ] Curation mode is stated and attributed to a brief clause or marked `[ASSUMED]`.
- [ ] Every ID in the swap list is present in the log; no ID was inferred from a pattern.
- [ ] Every rate shows its denominator, and zero-capture buckets read `CAPTURE_GAP`, never `0%`.
- [ ] Every BLOCKER carries a locator, and every grade matches the severity table in `references/coverage-audit-rubric.md`.
- [ ] The rubric quality checklist was walked item by item.
- [ ] Each `[ESCALATE]` and `[UNRESOLVED]` line names a decision owner.
- [ ] Fixture markers and example IDs above were not copied into a real report as if they were the client's frames.
