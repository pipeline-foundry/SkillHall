# Tech Radar Evidence Rubric

## Table of Contents

- [1. Policy Baseline Rules](#1-policy-baseline-rules)
- [2. Entry Evidence Rules](#2-entry-evidence-rules)
- [3. Ring Placement Rules](#3-ring-placement-rules)
- [4. Freshness Rules](#4-freshness-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Policy Baseline Rules

- The audit must open with the organization's ring policy baseline: ring definitions, freshness windows per ring, and the evidence each ring requires. Absent a house policy, the audit states a default baseline explicitly tagged [ASSUMED] rather than silently applying one.
- Freshness windows are numeric and per ring (for example Trial 12 months, Assess 18 months, Hold review 18 months), so age arithmetic is reproducible by reviewers.
- Failure mode: auditing placements against an unstated rubric, then reporting a pass/fail verdict that cannot be traced to any policy text.
- Every material claim carries a status tag: [VERIFIED], [ASSUMED], [UNRESOLVED], or [SOURCE-MISSING]. Untagged assertions are treated as unverified.

## 2. Entry Evidence Rules

- Each radar entry records technology, ring, evidence date, version tested, evidence tier, owner team, and the artifact locator (ADR id, spike report, benchmark JSON, incident record).
- Evidence dates are ISO 8601 (YYYY-MM-DD). A missing date is acceptable only when the entry is explicitly tagged [SOURCE-MISSING] or [UNRESOLVED].
- Anecdote without an artifact ("we tried it once") is not evidence: tag EVIDENCE_MISSING and open a worklist item naming the artifact to produce.
- Failure mode: entries citing a benchmark report whose tested version differs from the version the radar page claims.

## 3. Ring Placement Rules

- Adopt requires a linked decision record plus at least one named production team using the technology; single-team prototype spikes support Trial at most.
- Trial requires a bounded evaluation record with a named owner and an end condition; open-ended Trial is drift.
- Hold requires a written blocker and a review date; a Hold whose blocker was fixed upstream (verified in release notes) becomes STALE_HOLD_CANDIDATE.
- Widespread unsanctioned production use of a Hold technology is POLICY_REALITY_GAP, not a quiet promotion: escalate, never silently relabel.
- Ring changes are recommendations to governance owners; the audit does not edit the radar.

## 4. Freshness Rules

- Age is computed from the evidence date to the audit date and compared with the ring window; state the arithmetic (age, window, overrun) in the finding.
- STALE_TRIAL: Trial entry past its window without a re-validation note.
- STALE_HOLD_CANDIDATE: Hold review overdue, or the cited blocker is recorded as fixed upstream.
- STALE_DECISION_SYNC: the radar ring lags the latest accepted decision record (for example a superseded ADR chain ending in Adopt).
- Superseded ADRs are followed to the latest accepted record; the superseded rationale is retained as history, never as current evidence.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing policy baseline or freshness window; unparseable or absent evidence date without a missing-source tag; unknown ring, finding tag, or action; stale finding with no recommended action; portfolio summary missing counts for a finding present in entries; unresolved TBD/TODO/FIXME placeholder; UTF-8 BOM in the deliverable | Fail closed: report is not deliverable |
| WARN | Evidence tier not tagged; owner team unnamed; evidence artifact locator absent though a date exists; Adopt entry resting on a single team | Revise before governance review |
| INFO | Ring change awaiting board decision; superseded ADR retained as history; routine re-check of a current version | Record and track |

## 6. Edge Cases

- No house policy supplied: emit [ASSUMED] baseline, mark policy-compliance verdict [UNRESOLVED], and list the exact documents needed to convert it.
- Fabrication request (invent ADR ids, backdate records): refuse, tag [SOURCE-MISSING], and offer retrospective genuine-dated documentation.
- External hype or a social-media claim contradicting internal incident data: require primary evidence before any ring change.
- Multiple entries for one technology (different teams): report per entry and note the divergent placements rather than averaging them.
- Audit date missing: state the assumed audit date and the arithmetic basis.
