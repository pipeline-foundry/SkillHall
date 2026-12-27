# SAST Triage Review Rubric

## Table of Contents

- [1. Disposition Rules](#1-disposition-rules)
- [2. Dataflow and Trust-Boundary Proof](#2-dataflow-and-trust-boundary-proof)
- [3. Anchors and Suppressions](#3-anchors-and-suppresses)
- [4. Deduplication and Ranking](#4-deduplication-and-ranking)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Disposition Rules

- Every alert ID maps to exactly one disposition: true positive, duplicate, false positive, or needs evidence.
- Never drop an alert ID without a recorded disposition.
- Critical or High findings may only be dismissed with rationale and evidence; unverified dismissal is a blocker.
- Unverified high-severity alerts go to an evidence-needed queue; never assert exploitability without proof.

## 2. Dataflow and Trust-Boundary Proof

- Every disposition requires sink-to-source dataflow proof: source, transforms, validations, sanitizers, and sink named.
- Confirm reachability from a real entrypoint using routes, guards, feature flags, and build conditions.
- Classify false positives by specific evidence: dead code, unreachable branches, sanitized flows, or scanner model gaps.

## 3. Anchors and Suppresses

- Every finding carries a CWE identifier and a file:line anchor.
- Blanket suppression pragmas (`# noqa`, `# nosec`) require a ticket or justification; suppressions without them are blockers.
- Suppressions record rationale, scope, owner, and review expiry; never silence a rule to clear a backlog.
- Scanner threshold edits to clear a backlog are prohibited; escalate disputed rule behavior to the AppSec owner.

## 4. Deduplication and Ranking

- Alerts sharing one root cause, helper, or sink cluster under one canonical finding; all child alert IDs are preserved.
- Rank canonical findings by verified reachability, trust-boundary exposure, and realistic defensive impact within the OWASP category.
- Every fix pairs with a deterministic regression test: benign representative input, positive functional assertion, static re-scan criterion.

## 5. Severity Classes

| Class | Meaning |
| :--- | :--- |
| Blocker | Unverified Critical/High dismissal, missing dataflow proof, missing CWE/file:line anchor, or blanket suppression |
| High | Reachable true positive crossing a trust boundary with no fix or test |
| Medium | Conditional true positive or duplicate with partial reachability |
| Low | Documented false positive with evidence or needs-evidence queue item |

## 6. Edge Cases

- Caller chain or framework configuration unavailable → mark needs evidence; list exact artifacts required; do not guess.
- Dead code or unreachable routes support false-positive dispositions only with file references as evidence.
- Autoescaping in one rendering context does not cover all contexts; flag JSON or attribute contexts lacking context-aware encoding.
- DAST observations without verified unsafe-context reflection → mark needs evidence, not exploitable.
- Lost session context → re-read the alert export and recorded dispositions before continuing.
