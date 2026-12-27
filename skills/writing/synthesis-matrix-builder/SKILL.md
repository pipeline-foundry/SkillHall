---
name: synthesis-matrix-builder
description: "Builds a thematic evidence synthesis matrix from supplied studies or source extracts, grouping findings by population, method, and direction while keeping every claim anchored to an exact locator. Use when you have 5 to 40 supplied papers, reports, or source excerpts and need a structured comparison matrix plus an evidence-weighted synthesis skeleton before writing a report section. Do not use for auditing PRISMA screening flow ledgers, running new deep web research to discover studies, computing pooled meta-analytic effect sizes, or verifying manuscript footnote scope after drafting."
license: MIT
compatibility: "Any agent harness with file read and write access; no network access and no bundled executable required."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "evidence-matrix,literature-synthesis,study-comparison,claim-grounding,structured-synthesis"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Synthesis Matrix Builder

Turns a pile of supplied studies into an inspectable map: what each study measured, in whom, how strongly, and where results agree or conflict, without inventing a smooth story.

**Honest status: `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`.** This package is a layered static contract. No promotion receipt is bound to this revision, so empirical effectiveness is unmeasured and the badge is `Playbook`, never `Verified`.

## Use when / Do not use for

**Use when**
- 5 to 40 supplied studies, reports, or source extracts need a study-by-dimension comparison matrix.
- The synthesis question needs consensus and contested clusters before a report section is drafted.
- A report writer needs every bullet traceable to a Matrix ID and a locator.
- Supplied extraction notes or a CSV export must become a defensible evidence table.

**Do not use for**
- Auditing PRISMA screening flow counts or exclusion reasons.
- Running new deep web research to discover studies that were not supplied.
- Computing pooled meta-analytic effect sizes; that is out of scope by design.
- Verifying manuscript footnote or citation scope after the draft exists.

## Inputs

- Supplied study texts, abstracts, or structured notes, each with a unique source ID, DOI or URL, and a publication year.
- A synthesis question naming the population, the exposure or intervention, and the outcome in scope.
- Requested grouping dimensions, or the default set: method, population, outcome, geography.
- Deliverable shape: matrix table plus synthesis skeleton, with a row or word budget.

## Capability contract

Abstract verbs only. Bind each to whatever the harness actually provides.

- `read_target` reads supplied sources, briefs, and previously saved matrix files.
- `list_workspace` enumerates supplied files and any reference ledger.
- `search_corpus` locates exact sample sizes, effect values, intervals, and stated limitations.
- `write_artifact` saves the matrix and skeleton as a Markdown artifact when a path is given.
- `verify_state` confirms every tag, count, and number traces to supplied text or a saved file.
- `emit_report` delivers the Output Contract below.

## Protocol

1. **Source registry.** Assign `M01`, `M02`, ... to each source, mapping to citation ID, locator, and year. Flag suspected preprint and journal pairs `POSSIBLE_DUPLICATE`, and proven pairs `DUPLICATE_REPORT_OF_SAME_STUDY`. Two write-ups of one trial are one study.
2. **Direction legend first.** Define the legend before tagging any row: `SUPPORTED_POSITIVE` when the interval excludes the null, `NULL_OR_NO_DIFFERENCE` when it includes the null with the raw point direction recorded alongside, `QUALITATIVE_MIXED` for non-numeric findings. State the null value: 0 for differences, 1 for ratios.
3. **One row per independent study.** Columns: study ID, population and context with sample size, method class, exposure or intervention and comparator, outcome metric with exact reported value and interval, direction tag, stated limitation, source locator.
4. **Missing data discipline.** If the summary omits a sample size, an interval, or an exact value, record what is present verbatim and write `[NOT-REPORTED]`. Never infer a plausible effect, never convert a significance threshold into an effect size.
5. **Independence check.** Flag `SHARED_DATASET_OVERLAP` when rows share a cohort, a sample frame, or a registration ID. Count independent studies, not publications.
6. **Cluster.** Count independent studies per direction inside each thematic cluster, for example `4 SUPPORTED_POSITIVE, 1 NULL_OR_NO_DIFFERENCE, 0 NEGATIVE`. Mark a cluster `CONTESTED` when signs or intervals conflict within a comparable population, and name the likely source of divergence using the rows themselves.
7. **Skeleton.** Every bullet cites Matrix IDs: `[M01, M03, M07]` for a convergent cluster, `[M04 vs M09]` for a contested pair. Label any bridge between clusters `AUTHOR SYNTHESIS INFERENCE`.
8. **Re-verify.** Run `verify_state`: every cited Matrix ID exists in the registry, every number matches the supplied text verbatim, every cluster total equals the count of rows carrying that tag.

## Direction tags

| Tag | Meaning |
| :--- | :--- |
| `SUPPORTED_POSITIVE` | Interval excludes the null on the predeclared outcome |
| `NULL_OR_NO_DIFFERENCE` | Interval includes the null; point direction recorded separately |
| `NEGATIVE` | Interval excludes the null in the opposing or harmful direction |
| `MIXED_OUTCOME_DIRECTIONS` | One study, several outcomes, opposing signs |
| `OUTCOME_METRIC_MISMATCH` | Measured metric differs from the review question |
| `QUALITATIVE_MIXED` | Non-numeric finding; themes reported, no direction inferred |
| `NON_EMPIRICAL_COMMENTARY` | Editorial or opinion piece; excluded from study counts |

## Failure modes and anti-patterns

- Fabricating a missing sample size, interval, or effect value; `[NOT-REPORTED]` is the only lawful filler.
- Counting a preprint and its journal version as independent confirmation.
- Treating subgroup rows from one cohort as separate studies.
- Tagging `SUPPORTED_POSITIVE` on a point estimate whose interval spans the null.
- Averaging values across different outcome scales into one number.
- Calling a cluster contested on interval overlap alone when point estimates share a sign; that is a precision gap, not a reversal.
- Presenting a synthesis bridge as a finding the studies actually tested.
- Summarising counts from memory after a merge instead of recomputing them from the rows.
- Listing an editorial among the empirical study count.

## Worked example

Question: does brighter workspace daylight change self-reported focus?

- `M01` cohort, n=240, 6 months, self-reported focus on a 10-point scale: +0.8 (95% CI 0.2 to 1.4, Table 3), tagged `SUPPORTED_POSITIVE`.
- `M02` cross-sectional, n=85, same 10-point scale: +0.1 (95% CI -0.4 to 0.6, Results), tagged `NULL_OR_NO_DIFFERENCE`, point direction positive, interval still permitting the M01 value.
- `M03` randomised crossover, n=42: focus task score +4% (95% CI -2% to +10%, Abstract), tagged `NULL_OR_NO_DIFFERENCE` plus `OUTCOME_METRIC_MISMATCH`, because a task score is not self-report.
- `M04` interviews, n=18: mood preference dominant, 2 of 18 mentioned attention (Findings 2.3), tagged `QUALITATIVE_MIXED` with no numeric direction.

Cluster summary: the self-report cluster holds `1 SUPPORTED_POSITIVE, 1 NULL_OR_NO_DIFFERENCE`. It is contested only in the weak sense: the intervals overlap between 0.2 and 0.6 and the signs agree, so the divergence is precision and design, not reversal.

Grounded bullet: "One 6-month cohort (n=240) reported higher self-reported focus with more daylight (+0.8, 95% CI 0.2 to 1.4) [M01], while a smaller survey's interval included no effect (0.1, 95% CI -0.4 to 0.6) [M02]."

Bridge, explicitly labelled: `AUTHOR SYNTHESIS INFERENCE` - the supplied evidence is suggestive but insufficient for a cross-metric claim [M01, M02, M03, M04]. No pooling attempted.

## Output contract

1. **Source registry**: Matrix ID, citation, year, locator, duplicate note, independence note, and any `[NOT-REPORTED]` field notes.
2. **Evidence matrix**: every column from protocol step 3, with `[NOT-REPORTED]` wherever the supplied text is silent.
3. **Cluster summary**: independent-study counts per direction, `CONTESTED` and `SHARED_DATASET_OVERLAP` flags, and the named divergence explanation.
4. **Grounded synthesis skeleton**: every bullet cites Matrix IDs, every bridge carries `AUTHOR SYNTHESIS INFERENCE`.
5. **Status line**: `[UNRESOLVED]` for any gap the matrix cannot close, plus the study count standing behind each claim.

## Verification before finishing

Gate the deliverable against `references/evidence-synthesis-rubric.md` before reporting done:

- No BLOCKER remains open on locator traceability, direction legend, reporting completeness, study independence, cluster arithmetic, inference labelling, or heterogeneity honesty.
- Every row carries a locator, and every absent field reads `[NOT-REPORTED]`.
- Cluster totals were recomputed from the final rows after the last merge.
- Any check that could not be performed is recorded as pending in the status line, never implied complete.

## STOP and escalation

- STOP before pooling effect sizes unless effect sizes, variances, and methodological homogeneity are all supplied. Matrix synthesis only.
- STOP rather than fabricate a sample size, interval, DOI, page number, or effect value.
- STOP rather than split one cohort into several apparently independent studies.
- ESCALATE when populations or interventions differ so fundamentally that one cluster would mislead a clinical or policy reader.
- On an unresolved blocker, emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-mode fallback and post-compaction re-anchoring

- **Notes only, no full text:** extract from the note, set the locator `supplied note <id>`, and mark unverified source details `[UNVERIFIED-SOURCE]`.
- **More than 40 studies:** process one thematic cluster per pass into a saved matrix file, then merge counts from the saved files rather than from memory.
- **Opposing signs inside one study:** split into one row per predeclared primary outcome, or tag `MIXED_OUTCOME_DIRECTIONS` with both values.
- **After compaction or resume:** re-read the active inputs and the saved matrix with `read_target`, re-derive counts from the file on disk, and run `verify_state` before changing any finding. Remembered counts are not evidence.
