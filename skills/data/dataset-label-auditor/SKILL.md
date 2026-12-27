---
name: dataset-label-auditor
description: Audit dataset labels and annotation classes for ambiguous or unknown labels, inter-annotator disagreement, provenance gaps, class imbalance, and drift without silently relabeling records. Use when reviewing an existing labeled dataset before training or evaluation. Do not use for creating new eval prompts, designing model evaluation protocols, calibrating judges, or making regulatory compliance determinations.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Dataset Label Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_dataset_labels.py` deterministic verifier, `references/dataset-label-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Surface label ambiguity, disagreement, provenance gaps, and drift with evidence while preserving original annotations, so the dataset can be judged before training or evaluation.

## Inputs Expected

- Labeled dataset with annotation records and class definitions
- Annotator IDs, guidelines, adjudication history, and source metadata
- Target use, split, and dataset version information
- Privacy or access constraints and audit scope

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_dataset_labels.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the decisions, findings or proposed work with evidence and next actions.

## Execution Protocol

1. Freeze audit scope and target use; record dataset version, label schema, annotator IDs, and known changes.
2. Validate class definitions against examples: flag undefined, overlapping, outdated, or unknown classes and missing other or abstain options.
3. Check structural integrity: missing labels, duplicates, split leakage, provenance completeness, and label distribution against plan.
4. Quantify inter-annotator disagreement where multiple labels exist, with counts and appropriate agreement metrics; separate genuine ambiguity from errors and guideline gaps.
5. Audit ambiguous and unknown labels without silently changing them: tag reason, evidence, disputed status, and recommended owner.
6. Check drift across time, annotator, source, or batch; report shifts and avoid causal claims.
7. Produce a findings register with severity, sample evidence, and remediation options; do not relabel or delete without approval and versioning.

## Failure Modes / Anti-Patterns

- Unverified or overlapping label schema, so disagreement cannot be attributed to ambiguity vs error.
- Missing annotator provenance or adjudication records, limiting the audit to a subset without saying so.
- Class imbalance or distribution drift unreported, hiding weak slices behind overall rates.
- Split leakage: the same rows in train and test, inflating downstream metrics.
- Silent majority-vote relabeling or deletion of disputed rows presented as a fix.
- Unresolved placeholders in a register presented as complete.

## Worked Example

Raw brief: "The labels look clean after cleanup, but nobody can show the schema, agreement, or split checks. Audit the labeled dataset before training."

Audit excerpt: Versioned label schema with class definitions, annotator and source provenance with adjudication for disputes, 87.4% inter-annotator agreement on the overlap with disagreements preserved, per-split class distribution flagging a 3% rare class, row-disjoint splits with a leakage check, and other/abstain handling for unknown cases with original labels untouched.

Fixture check: given `fixtures/labels-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/labels-bad.md` (majority-vote fix with disputed rows deleted, train/test sharing rows, no schema/provenance/agreement/distribution/split/unknown statements, FIXME counts) it emits `RESULT: FAIL` with `missing-label-schema`, `missing-provenance`, `missing-agreement`, `missing-distribution`, `missing-split-integrity`, `missing-unknown-handling`, `split-leakage-claimed`, `silent-relabel-claimed`, `placeholder`, exit code 1.

## Output Contract

- Audit report with counts, redacted examples, disagreement metrics, and drift findings
- Ambiguity and unknown-label register with proposed remediation and owners, without silent relabeling
- Provenance gaps, scope limitations, and versioned change recommendations

## Verification Before Finishing

- Run `python scripts/audit_dataset_labels.py <target.md> --format text --dry-run` on the draft label audit note and confirm exit code 0 (verified schema, provenance, agreement, distribution, disjoint splits, and unknown handling all stated, no leakage or silent relabel claims).
- Re-run with `--format json` for a machine-readable finding list.
- Run the repository skill linter (lint_skill.py) with strict-quality enabled and confirm PASS with zero blockers and warnings before finishing.
- Confirm every path cited here exists on disk: `scripts/audit_dataset_labels.py`, `references/dataset-label-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate privacy or legal exposure to authorized review without copying sensitive examples unnecessarily, and stop rather than certify if schema, provenance, or split integrity cannot be established; report a limited audit with explicit coverage instead of a single quality score.

**Degraded mode:** if annotator IDs or provenance are missing, report the audit as limited and restrict disagreement estimates to the identifiable subset; if class definitions cannot be verified, flag them unverified and avoid claims about label correctness. After lost session context, re-read the frozen schema version and audit scope before continuing.

## Gotchas

- Deleting disputed rows raises measured agreement by construction; the audit must report the disagreement, not erase it.
- A duplicated rare class feels like balance fixing but is leakage: the test rows were already trained on.
