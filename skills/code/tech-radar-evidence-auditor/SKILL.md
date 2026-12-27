---
name: tech-radar-evidence-auditor
description: "Audits internal engineering technology radar placements (Adopt, Trial, Assess, Hold) for stale evidence, missing trial records, unverified hearsay and stale Hold rationale, producing a triaged evidence worklist. Use when an engineering organization maintains a technology radar or approved-library list and needs to verify that each placement is backed by current, dated, attributable evidence. Do not use for writing a single Architecture Decision Record, benchmarking commercial vendor pricing, or performing a general software security scan."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "tech-radar,evidence-freshness,adopt-trial-hold,architecture-governance,engineering-portfolio"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Tech Radar Evidence Auditor

Honest status: Layer-1 static contract with verifier-backed depth. Deterministic checks live in `scripts/audit_radar_evidence.py`; the domain rules live in `references/tech-radar-evidence-rubric.md`; oracle pairs live in `fixtures/radar-good.md` and `fixtures/radar-bad.md`. Empirical effectiveness is unmeasured and this revision claims no empirical badge.

Technology radars decay silently: yesterday's Trial becomes de facto Adopt, and Hold items are never revisited after the upstream fix ships. Audit each placement against dated, attributable evidence instead of folklore, and hand governance owners a worklist rather than a verdict on their authority.

## Use When

- An engineering organization keeps a technology radar, approved-library list, or platform-standard catalogue and needs placements re-validated against evidence.
- Radar entries carry claim dates and the reader suspects drift between the page and what teams actually run.
- Adopt or Hold decisions look unsupported by artifacts, or a superseded ADR chain has not reached the radar.
- A radar audit report has been drafted and needs deterministic pre-publication checking.

## Do Not Use For

- Writing a single Architecture Decision Record or choosing between named candidates (route to ADR authoring).
- Benchmarking commercial vendor pricing or negotiating licences.
- General software security scanning or CVE triage.
- Changing official technology policy or removing tools from production; this skill produces recommendations only.

## Inputs Expected

- Current radar entries: technology, ring (Adopt / Trial / Assess / Hold), entry and last-review dates, owner team.
- Linked artifacts: ADRs (with status and supersession chain), spike reports, benchmark results, incident records, production usage metrics.
- House ring policy: ring definitions, per-ring freshness windows, evidence required per ring.
- Audit date and the version pins actually deployed.

## Abstract Capability Contract

- `read_target` to inspect supplied radar pages, policies, ADRs, and metric exports.
- `list_workspace` to enumerate provided artifacts and linked evidence files.
- `search_corpus` to locate superseding ADRs, trial notes, and incident tickets named in radar notes.
- `check_ref` to confirm cited dates, versions, and owner teams exist in linked records.
- `run_verifier` to execute `scripts/audit_radar_evidence.py` and record deterministic findings.
- `verify_state` to confirm every claim and numeric age carries an artifact locator or a status tag.
- `emit_report` to deliver the audit report in the Output Contract shape.

## Protocol

1. Load the house ring policy first and restate its freshness windows numerically. If no policy exists, state a default baseline tagged [ASSUMED] and mark the policy-compliance verdict [UNRESOLVED]; never invent house rules.
2. Build the entry table: technology, ring, evidence date (ISO 8601), version tested, evidence tier, owner team, artifact locator. Missing artifacts get EVIDENCE_MISSING with the exact artifact to produce.
3. Compute age from evidence date to audit date for every entry and compare against the ring window; state the arithmetic (age, window, overrun in months) inside each freshness finding.
4. Classify placements: STALE_TRIAL, STALE_HOLD_CANDIDATE (review overdue or blocker fixed upstream per supplied release notes), STALE_DECISION_SYNC (radar lags the latest accepted ADR), RING_OVERREACH (Adopt without decision record or production team), POLICY_REALITY_GAP (unsanctioned production use against Hold).
5. Separate single-team prototype evidence from multi-team production evidence before supporting Adopt; record the team count and traffic basis.
6. Assign one recommended action per entry: KEEP, REFRESH_EVIDENCE, MOVE_TO_TRIAL, MOVE_TO_HOLD_REVIEW, ESCALATE_GOVERNANCE_GAP, or SYNC_TO_ADR, each with the named owner team and the missing artifact.
7. Summarize portfolio drift: counts per finding tag by ring, and the technologies blocked from upgrade by obsolete Hold rationale.
8. Run the verifier on the finished report and resolve every blocker before handing the report to governance.

## Failure Modes / Anti-Patterns

- Missing policy baseline or freshness window, producing a pass/fail verdict that traces to no policy text.
- Entries with no evidence date and no [SOURCE-MISSING] or [UNRESOLVED] tag, so freshness cannot be computed at all.
- Inventing ADR ids, benchmark figures, or production adoption counts to make an audit pass.
- Ring-shopping: silently promoting a Hold technology that is widely used in production instead of escalating the gap.
- Treating a superseded ADR as current evidence or ignoring the chain to the latest accepted record.
- Supporting Adopt from a single team's toy spike with no production scope stated.
- Leaving TBD / TODO / FIXME placeholders, or shipping the report with a UTF-8 BOM that breaks downstream parsers.

## Worked Example

Brief: "Audit four radar entries. Policy: Trial 12 months, Assess 18 months, Hold review 18 months, Adopt needs a linked accepted ADR plus one production team. Today 2026-12-24."

Report excerpt: FastAPI — Adopt, ADR-104 accepted 2025-02-01, six production teams, evidence tier [VERIFIED], finding NONE, action KEEP. Temporal — Trial placed 2024-10-15, age 26 months against a 12-month window, single-team non-production spike, finding STALE_TRIAL, action REFRESH_EVIDENCE with owner platform-eval. Library Q — Hold reviewed 2024-08-01, blocker 'memory leak' recorded fixed in v1.4 (2025-03) while internal pins stay on v1.3, finding STALE_HOLD_CANDIDATE, action MOVE_TO_HOLD_REVIEW with owner library-owner team. MessageBrokerX — Hold by policy, nine production services discovered in manifests, finding POLICY_REALITY_GAP, action ESCALATE_GOVERNANCE_GAP, no radar edit applied. Portfolio summary states STALE_TRIAL=1, STALE_HOLD_CANDIDATE=1, RING_OVERREACH=0, POLICY_REALITY_GAP=1, EVIDENCE_MISSING=0.

Fixture check: `fixtures/radar-good.md` audits to RESULT: PASS with exit code 0. `fixtures/radar-bad.md` (no policy baseline, unknown ring, placeholder date, stale finding without action, no portfolio summary) audits to RESULT: FAIL with the corresponding blockers and exit code 1.

## Output Contract

- Policy baseline section: ring definitions, numeric freshness windows, and the [VERIFIED] or [ASSUMED] tag on that baseline.
- Entry table: technology, ring, evidence date, evidence tier, finding tag, recommended action.
- Per-entry remediation with named owner team and the exact missing artifact to produce.
- Portfolio summary: counts per finding tag (STALE_TRIAL, STALE_HOLD_CANDIDATE, STALE_DECISION_SYNC, RING_OVERREACH, POLICY_REALITY_GAP, EVIDENCE_MISSING).
- Status tag on every material claim ([VERIFIED], [ASSUMED], [UNRESOLVED], [SOURCE-MISSING]); no untagged assertion.

## Verification Before Finishing

- Run `python scripts/audit_radar_evidence.py <report.md> --format text --dry-run` and confirm exit code 0 with RESULT: PASS.
- Re-run with `python scripts/audit_radar_evidence.py <report.md> --format json` for the machine-readable finding list and confirm the `blockers` array is empty.
- Confirm every path cited here exists: `scripts/audit_radar_evidence.py`, `references/tech-radar-evidence-rubric.md`, `fixtures/radar-good.md`, `fixtures/radar-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.
- Confirm the deliverable is UTF-8 without BOM and contains no TBD / TODO / FIXME placeholders (the verifier checks both).

## STOP / Escalate

- STOP before changing official technology policy, deleting entries, or removing a technology from production. Radar entries are recommendations to governance owners.
- STOP and refuse when asked to invent ADR ids, backdate decision records, or fabricate adoption counts; tag the affected entries [SOURCE-MISSING] and offer retrospective genuine-dated documentation instead.
- ESCALATE to the architecture review board when POLICY_REALITY_GAP shows a Hold technology carrying security, billing, or availability risk in production, or when a Hold rationale blocks a required upgrade.
- ESCALATE when the house policy governing the disputed ring is absent or contradictory rather than resolving it unilaterally.
- Emit on halt: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded Mode and Re-Anchoring

- Production metrics unavailable: use dependency manifests and CODEOWNERS as proxies and label actual deployment [UNRESOLVED] rather than estimating.
- No house policy: publish the [ASSUMED] baseline, mark house-policy compliance [UNRESOLVED], and list the documents needed (ring definitions, freshness table, ADR policy, per-entry artifact links).
- Superseded ADRs only: follow the chain to the latest accepted record, cite the superseded one as history, and flag the status check as [ASSUMED] when only summaries are readable.
- After context loss or session resume: re-read the active report and policy, re-run the verifier, then confirm state before restating any finding.

## Gotchas

- A dependency manifest proves intent, not deployment; say which one you used.
- Age arithmetic is where audits are quietly wrong: state the audit date and the window in every freshness finding.
- A Hold whose blocker was fixed upstream is not protective; it usually preserves an outdated pin.
