# Evaluation Dataset Rubric

## Table of Contents

- [1. Leakage, Contamination, and Near-Duplicate Dedup](#1-leakage-contamination-and-near-duplicate-dedup)
- [2. Holdout Isolation and Frozen Test Set](#2-holdout-isolation-and-frozen-test-set)
- [3. Stratification and Representative Sampling](#3-stratification-and-representative-sampling)
- [4. Oracle, Gold Labels, and Expected Answers](#4-oracle-gold-labels-and-expected-answers)
- [5. Ambiguity Adjudication](#5-ambiguity-adjudication)
- [6. Provenance and Rights](#6-provenance-and-rights)
- [7. Split Accounting and Versioning](#7-split-accounting-and-versioning)
- [8. Severity Classes](#8-severity-classes)
- [9. Anti-Patterns](#9-anti-patterns)
- [10. Edge Cases](#10-edge-cases)

## 1. Leakage, Contamination, and Near-Duplicate Dedup

- Train/test leakage: no held-out case, paraphrase, translated copy, or answer-bearing cue from the holdout may appear in train, validation, few-shot examples, drafting prompts, or rubrics.
- Contamination sources to check and log: the project's own prior test sets, public benchmarks, answer keys leaked into drafting material, and items a model may already have seen in training.
- Near-duplicate dedup: normalize whitespace, case, and punctuation, then run an exact and near-duplicate pass (reworded prompt, slot-filled template twin, translated duplicate). Log every removal with its case identifier and reason.
- Similarity threshold and reviewer are named before the pass; borderline pairs go to a human reviewer, not a silent keep.
- Concrete failure mode: a public item lightly reworded into the train set still contaminates the holdout comparison, however plausible the wording looks.

## 2. Holdout Isolation and Frozen Test Set

- Holdout isolation: the holdout (held-out test split) is set aside before drafting begins, is accessible only for final scoring, and is never tuned on: no prompt, rubric, or train-case change is driven by holdout results.
- The frozen test set carries a version label, freeze date, and changelog. Any later change creates a new version and breaks comparability with results scored on the earlier freeze; the reason is recorded.
- Using holdout failures to write similar train cases is tuning on the holdout; write genuinely new cases from the sampling frame instead and record the decision.
- Concrete failure mode: iterating prompts against the test split until it passes, then reporting the same split as unbiased evidence.

## 3. Stratification and Representative Sampling

- Define the target population and sampling frame before drafting: who or what the cases represent, over what period and channels.
- Stratification dimensions are chosen per task: intent or task type, language, difficulty, input length, refusal and out-of-scope cases, and channel or account tier where relevant.
- Representative sampling: strata proportions follow the population where measurement of typical performance matters; rare strata may be deliberately oversampled, with weights and rationale documented.
- Coverage gaps (a language, intent, or difficulty band with no cases) are listed as gaps, not filled silently with convenient examples.
- Synthetic cases are marked as synthetic, analysed separately, and never presented as representative of real traffic.
- Concrete failure mode: a set that is mostly short native-language prompts claiming to represent a multilingual population.

## 4. Oracle, Gold Labels, and Expected Answers

- Oracle recording: every case carries an oracle expected answer, equivalently a gold label or expected truth, assigned under the written rubric before any model or judge scoring.
- Each oracle entry records acceptable variants, forbidden answers, the deciding rule or citation, and a one-line rationale, so scorers apply the same standard.
- Gold labels are never edited after scoring to match a model output; corrections create a new dataset version with a changelog entry.
- Cases with no defensible single answer move to the ambiguity bucket (Section 5) instead of receiving a forced oracle.
- Concrete failure mode: expected answers written by inspecting model outputs, which grades the model against itself.

## 5. Ambiguity Adjudication

- Ambiguity tags are part of the record: determinate, underspecified (missing jurisdiction, date, or context), disputed (two plausible readings), or no acceptable answer.
- Adjudication: a named adjudicator applies the rubric to disputed cases; the decision, runner-up reading, and rationale are logged per case.
- Where two answers are genuinely acceptable, both are stored as acceptable answers; where context is missing, the missing fields are stored instead of a fabricated answer.
- The ambiguity report states counts and rates per bucket and per split; scorers see the tags rather than a silently collapsed single gold label.
- Concrete failure mode: silently forcing every disputed case into the majority label, hiding label uncertainty from scoring.

## 6. Provenance and Rights

- Provenance per case: source identifier, origin (real seed, commissioned, or synthetic with generator and seed), author or collector, collection date, and the artefact it was derived from, if any.
- Rights per case: licence, consent, or commissioning terms that permit this use, plus privacy review status for sensitive or personal text.
- Unclear rights are a quarantine gate: the case stays out of the released set until rights are confirmed in writing; paraphrasing unclear-rights text does not cure the rights problem.
- Provenance feeds the dedup pass (Section 1) and later withdrawal: if a source right is revoked, its cases can be found and removed in a new version.
- Concrete failure mode: a copied item with no source column, making rights, traceability, and dedup unverifiable.

## 7. Split Accounting and Versioning

- Split accounting table: counts and proportions for train, validation, and test (holdout) that sum to the stated total and to the number of records in the file.
- Every case belongs to exactly one split; case identifiers are unique across the whole dataset (a repeated identifier is a blocker).
- Version and changelog: additions, removals, dedup outcomes, adjudication changes, and re-splits are dated entries; silent in-place edits to a frozen set are prohibited.
- Placeholder discipline: tokens such as TBD, TODO, FIXME, XXX, and PLACEHOLDER in a released design mean the affected field is undecided and the design is not final.
- Concrete failure mode: split counts that sum to less than the file, hiding unassigned or double-assigned cases.

## 8. Severity Classes

The verifier `scripts/audit_evaluation_dataset.py` implements the BLOCKER rows as deterministic checks.

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing holdout isolation or frozen test set; missing stratification or representative sampling plan; missing oracle expected answer or gold label; missing ambiguity adjudication; missing provenance or rights recording; missing leakage, contamination, or near-duplicate dedup guard; missing split accounting; duplicate case identifier; unresolved placeholder; UTF-8 BOM | Fail the audit; do not release or freeze the dataset |
| WARN | Documented coverage gap in a rare stratum; high ambiguity rate that is properly bucketed; large synthetic share that is marked; thin validation split | Fix, or record an owner and a date before freezing |
| INFO | Changelog style notes; extra provenance metadata; strata planned for a future version | Track; does not block release |

## 9. Anti-Patterns

- Copying public test items, or prior project test items, into train or validation material, including lightly reworded copies.
- Tuning prompts, rubrics, or train cases against holdout results, then reporting the same holdout as unbiased.
- Convenience sampling presented as representative sampling, with no sampling frame or coverage-gap list.
- Forcing ambiguous or underspecified cases into a single gold label with no adjudication log.
- Oracle answers derived from model outputs, or edited after scoring to improve a result.
- Missing provenance/rights columns, or including sensitive text whose consent status is unknown.
- Duplicate case identifiers, duplicate prompts under new identifiers, or split counts that do not sum to the record count.
- Silently replacing frozen test items without a version bump and changelog entry.

## 10. Edge Cases

- Very small sets (under roughly 30 cases): split accounting still applies; proportions are stated alongside counts and the small holdout is flagged as low-precision evidence.
- Synthetic-only sets: provenance marks synthetic origin per case, representativeness is not claimed, and real-traffic validation is listed as pending.
- Multilingual sets: stratification includes language, and language-quality review status is recorded per language rather than assumed.
- Jurisdiction- or date-dependent policy questions: adjudication stores the missing jurisdiction/date fields; no fabricated determinate answer is invented.
- Sensitive real tickets: privacy and rights review gate release; redaction is recorded, and redacted text is still dedup-checked against its source.
- Lost session context: re-read the current frozen version, changelog, and adjudication log before continuing any edit.
