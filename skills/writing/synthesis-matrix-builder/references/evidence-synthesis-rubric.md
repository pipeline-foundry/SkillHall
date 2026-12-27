# Evidence Synthesis Rigor Rubric

Scope: judging the rigor of an evidence synthesis matrix built from supplied studies. Grade every dimension; the matrix is not reportable while any BLOCKER stands.

Severity: **BLOCKER** = the matrix misstates the evidence and must not be delivered. **WARN** = the deliverable stands but a reader can be misled or cannot trace a number. **INFO** = polish that does not change the truth value.

## D1 - Locator traceability

Every cell carrying a number must resolve to a supplied locator: page, table, section, or note ID.

- BLOCKER: an effect value, sample size, or interval appears with no locator and no text behind it.
- BLOCKER: the locator points to a section that does not contain the cited value.
- WARN: locator is article-level ("Results") while the source has numbered tables the value came from.
- INFO: a stable citation key is used alongside the locator.

## D2 - Direction tagging

Direction is defined once, in a legend, before any row is tagged, and separates point direction from interval certainty.

- BLOCKER: rows tagged POSITIVE while their interval spans the null and the legend never defines the tag.
- BLOCKER: the direction convention shifts between clusters or between processing passes.
- WARN: the legend omits the qualitative and unquantified cases.
- INFO: the legend states the null value explicitly (0 for differences, 1 for ratios).

## D3 - Reporting completeness

- BLOCKER: a missing sample size, interval, or effect is filled with a plausible value instead of `[NOT-REPORTED]`.
- BLOCKER: a significance threshold is converted into a fabricated magnitude.
- WARN: `[NOT-REPORTED]` recorded without the verbatim phrase the source actually used.
- INFO: incompleteness summarised once per cluster rather than repeated in every cell.

## D4 - Study independence

- BLOCKER: a preprint and its journal version counted as two studies.
- BLOCKER: subgroup analyses from one cohort counted as independent studies.
- WARN: shared dataset suspected from author or sample overlap but not flagged `SHARED_DATASET_OVERLAP`.
- INFO: registration ID, sample frame, and author list recorded so independence stays checkable.

## D5 - Cluster arithmetic

Cluster totals are recomputed from the final rows, never from remembered subtotals.

- BLOCKER: cluster totals do not equal the number of rows carrying that tag.
- BLOCKER: a merged file holds two rows under one Matrix ID.
- WARN: a contested cluster described as consensus because counts came from an earlier draft.
- INFO: the summary states independent-study counts, not publication counts.

## D6 - Inference labelling

- BLOCKER: an interpretive bridge between clusters presented as a finding of the studies.
- BLOCKER: a pooled estimate produced without supplied effect sizes and variances.
- WARN: `AUTHOR SYNTHESIS INFERENCE` attached to a sentence that merely restates one row.
- INFO: the inference names the clusters it bridges.

## D7 - Heterogeneity honesty

- BLOCKER: values from different outcome metrics or scales averaged into one number.
- WARN: a mismatch between the review question and a study metric left untagged `OUTCOME_METRIC_MISMATCH`.
- WARN: interval overlap described as agreement when point estimates sit at opposite ends.
- INFO: follow-up window recorded per row because it changes comparability.

## Anti-patterns

- "The literature shows X" as a lead sentence with no Matrix ID behind it.
- Two-decimal precision copied from a table whose interval spans a factor of three.
- Reading a direction tag as proof of statistical significance.
- Editorial or commentary pieces counted among empirical studies.
- Silent removal of a row that contradicted the cluster story.

## Quality checklist before delivery

- [ ] Every row carries a locator and a source ID.
- [ ] The direction legend appears once, before the first tag.
- [ ] Every absent field reads `[NOT-REPORTED]`.
- [ ] Duplicate and shared-dataset flags applied and justified.
- [ ] Cluster counts recomputed from final rows.
- [ ] Every synthesis bullet cites Matrix IDs.
- [ ] Interpretive sentences labelled.
- [ ] No numeric pooling attempted.

## Edge cases

- **Opposing signs in one study**: split into one row per predeclared primary outcome, or tag `MIXED_OUTCOME_DIRECTIONS` with both values.
- **Ratio outcomes**: 1.0 is the null; state which outcome the ratio favours. Unrecorded polarity is a BLOCKER for the direction tag.
- **Qualitative studies**: report themes and counts ("2 of 18 mentioned focus"), never infer a numeric direction.
- **Non-empirical sources**: registry them as `NON_EMPIRICAL_COMMENTARY` and exclude them from study counts.
- **Unquantified abstract**: keep the verbatim claim in quotes, mark the magnitude `[NOT-REPORTED]`.
- **Cluster of one**: state that the cluster rests on one study; do not present it as convergent evidence.
