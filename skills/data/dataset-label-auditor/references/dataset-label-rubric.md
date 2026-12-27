# Dataset Label Rubric

## Table of Contents

- [1. Core Invariants and Rules](#1-core-invariants-and-rules)
- [2. Failure Modes and Severity Grading](#2-failure-modes-and-severity-grading)
- [3. Anti-Patterns](#3-anti-patterns)
- [4. Edge Cases](#4-edge-cases)
- [5. Verifier Mapping](#5-verifier-mapping)

## 1. Core Invariants and Rules

- A verified label schema defines every class with inclusion/exclusion examples before quality is judged; undefined, overlapping, or outdated classes make disagreement uninterpretable.
- Every label carries provenance: annotator ID, source ID, guideline version, and adjudication history for disputed rows.
- Inter-annotator disagreement is quantified with counts (raw agreement on an overlap set) and separated into genuine ambiguity, guideline gaps, and annotator error.
- Class distribution/imbalance is reported per split; a 3% rare class is a measurement fact to plan around, not a license to duplicate rows across splits.
- Splits are row-disjoint: the same row or near-duplicate text in train and test is leakage and inflates every metric downstream.
- Unknown cases use a defined other/abstain path; original labels are preserved and remediation is a versioned proposal, never a silent in-place rewrite.
- Concrete failure mode: majority-vote relabeling plus deleting disputed rows manufactures agreement and erases exactly the evidence an audit exists to report.

| Rule | Check | Gate |
| :--- | :--- | :--- |
| Verified label schema and class definitions | missing-label-schema | BLOCKER if absent |
| Annotator provenance and adjudication | missing-provenance | BLOCKER if absent |
| Agreement/disagreement quantified | missing-agreement | BLOCKER if absent |
| Class distribution/imbalance stated | missing-distribution | BLOCKER if absent |
| Row-disjoint splits, no leakage | missing-split-integrity, split-leakage-claimed | BLOCKER if leaked |
| Unknown/other/abstain handled, no silent relabel | missing-unknown-handling, silent-relabel-claimed | BLOCKER if silent rewrite |

## 2. Failure Modes and Severity Grading


| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Unverified schema, missing provenance, no agreement quantification, leaked rows across splits, silent relabel/delete of disputes, unresolved placeholder | Fail closed: do not certify the dataset for training/eval |
| WARN | Overlapping class definitions, high other-rate drift by batch, missing annotator IDs on a subset, imbalance unaddressed in split design | Report limited audit with coverage and uncertainty |
| INFO | Dispute register with owners, guideline clarification proposed, drift-by-annotator noted without causal blame | Track remediation as versioned change |

## 3. Anti-Patterns

- Taking majority vote and deleting disagreements, then reporting the cleaned agreement as quality.
- Duplicating rare-class rows into train and test so metrics look stable; that is leakage, not balance.
- Issuing one overall quality score that hides 30% missing annotator IDs and 15% missing sources.
- Blaming drift on one annotator after a guideline change without adjudication or item review.
- Copying sensitive examples into the report beyond what the finding requires.

## 4. Edge Cases

- Single-annotator rows: agreement cannot be computed; restrict estimates to the identifiable overlap subset and say so.
- Guideline update mid-dataset: split reporting by guideline version; do not pool drift into one rate.
- Multilingual sets: report ambiguity and agreement per language, since pooled rates hide broken slices.
- Privacy-restricted sources: audit counts and redacted patterns, escalate sensitive handling to authorized review.
- Lost session context: re-read the frozen schema version and audit scope before continuing.

## 5. Verifier Mapping

- scripts/audit_dataset_labels.py enforces missing-label-schema, missing-provenance, missing-agreement, missing-distribution, missing-split-integrity, and missing-unknown-handling as required patterns.
- Conditional blockers: split-leakage-claimed and silent-relabel-claimed fire on shared rows and silent majority-vote/deletion fixes.
- Every artifact is also checked for unresolved placeholders (TBD/TODO/FIXME) and a UTF-8 BOM; any blocker exits 1 fail-closed.
