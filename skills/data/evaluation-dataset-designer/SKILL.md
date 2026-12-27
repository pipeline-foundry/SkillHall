---
name: evaluation-dataset-designer
description: Creates prompt-evaluation datasets with representative task cases, expected truth, provenance, ambiguity handling, and leakage isolation. Use when creating or reviewing a prompt eval dataset for a defined task before judge or model scoring. Do not use for running benchmarks, computing model metrics, calibrating judges, or silently relabeling production annotations.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Evaluation Dataset Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_evaluation_dataset.py` deterministic verifier, `references/evaluation-dataset-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Draft or audit a prompt-evaluation dataset for a defined task, with representative cases, oracle expected answers, provenance, ambiguity adjudication, leakage isolation, and accounted splits, before any judge or model scoring begins.

## Inputs Expected

- Task definition, target population, intended use of results, and the input/output contract for each case.
- Seed or source material with per-case provenance and usage rights, known leakage risks, and privacy constraints.
- Label or expected-answer rubric (oracle, gold label, acceptable variants) and the ambiguity adjudication policy.
- Split targets, stratification dimensions, size target, and any frozen or prior test sets that must not be copied.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_evaluation_dataset.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver dataset records, coverage and split accounting, leakage and dedup log, ambiguity report, and version note with evidence and next actions.

## Execution Protocol

1. Write the task contract: input fields, allowed outputs, expected-truth format, and what counts as correct or acceptable; define the splits before drafting cases.
2. Define the sampling frame and stratification plan (task type, language, difficulty, refusals, edge cases) using representative sampling; mark coverage gaps instead of filling them silently.
3. Draft cases from seeds or real sources with provenance and consent or licensing status per case; do not copy held-out, prior-project, or public test items.
4. Assign the oracle expected answer and gold label under the rubric; tag ambiguous, underspecified, or disputed cases and route them through adjudication instead of forcing a label.
5. Run the leakage guard: near-duplicate dedup against train, validation, holdout, and known public items, contamination checks against prior test sets, and removal of answer-bearing cues.
6. Publish split accounting: train, validation, and test counts and proportions summing to the record total, every case in exactly one split with a unique case identifier, and a frozen test set that is never tuned on.
7. Validate structural coverage, label balance against plan, provenance completeness, and ambiguity rate; freeze a version with changelog and state plainly that no benchmark was executed and no model performance is claimed.

## Failure Modes / Anti-Patterns

- Train/test leakage or contamination: copied or paraphrased holdout, prior-project, or public items in drafting material, with no near-duplicate dedup log.
- Missing holdout isolation, or tuning prompts, rubrics, or train cases on holdout results and still presenting the holdout as unbiased.
- No stratification or representative sampling plan, so coverage gaps (language, intent, difficulty) stay invisible.
- Forced gold labels on ambiguous or underspecified cases with no adjudication record, hiding label uncertainty from scorers.
- Missing provenance or rights per case, making consent, traceability, and later withdrawal unverifiable.
- Split accounting that does not sum to the total, cases assigned to two splits, or duplicate case identifiers.
- Unresolved placeholder tokens or unclear rights presented as a finished, releasable dataset.

## Worked Example

Raw brief: "Build 120 eval prompts for a meeting-summarization task with expected facts and a leakage-safe held-out set."

Dataset excerpt: Split accounting: train 120 cases (60%), validation 40 cases (20%), test 40 cases (20%); total 200 cases. The held-out test split is a frozen holdout, isolated from drafting and never tuned on. Stratification by task type, language, and difficulty uses representative sampling. Each case carries an oracle expected answer and gold label, provenance source and rights status, an ambiguity adjudication tag, and a near-duplicate dedup log against train and public items.

Fixture check: given `fixtures/dataset-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/dataset-bad.md` (copied items, repeated case identifier, unresolved placeholder, no split, provenance, or adjudication record) it emits `RESULT: FAIL` with `missing-holdout-isolation`, `missing-stratification`, `missing-oracle-expected-answer`, `missing-ambiguity-handling`, `missing-provenance`, `missing-leakage-guard`, `missing-split-accounting`, `duplicate-case-id`, and `placeholder` blockers, exit code 1.

## Output Contract

- Dataset records: unique case identifier, prompt or input, oracle expected answer / gold label with acceptable variants, tags, provenance and rights status, and split assignment.
- Coverage matrix and split accounting table (train, validation, and test counts and proportions), with the frozen holdout identified and coverage gaps stated.
- Leakage and contamination findings, near-duplicate dedup log, and ambiguity adjudication report with bucket counts.
- Version note with changelog, unexecuted status, and known limitations; no model-performance claim.

## Verification Before Finishing

- Run `python scripts/audit_evaluation_dataset.py <target> --format text --dry-run` on the draft dataset and confirm exit code 0 (holdout isolated, stratification present, oracle expected answers recorded, ambiguity adjudicated, provenance present, leakage guard stated, split accounting complete, unique case identifiers, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_evaluation_dataset.py`, `references/evaluation-dataset-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if provenance or usage rights are unclear, if sensitive text lacks consent or privacy review, if leakage or contamination is suspected, or if the frozen holdout has been tuned on or opened for drafting; decline running benchmarks, computing model metrics, calibrating judges, and relabeling production annotations, and offer the dataset packet instead.

Halt release and escalate immediately if duplicate or contaminated items are found after freezing, or if split accounting cannot be reconciled with the records; a refreeze requires a new version and changelog entry.

If a split target, rights confirmation, or adjudication outcome cannot be confirmed, list it as an explicit open item with an owner rather than assuming it resolved.

**Degraded mode:** if source examples, rights, or labels are incomplete, publish a provisional synthetic set marked as such with assumptions and no representativeness claim, keep disputed cases in a separate adjudication bucket, and state that evidence is pending where an artifact or measurement is unavailable. After lost session context, re-read the supplied dataset and current decisions before continuing.

## Gotchas

- A lightly reworded copy of a public or prior test item is still contamination; dedup compares meaning and prompts, not only exact strings.
- Stratification quotas alone do not prove representativeness, and a frozen holdout must never be tuned on to fix failures; add new cases from the sampling frame and bump the version instead.
