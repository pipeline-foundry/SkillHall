# Migration Guide Rubric (L1 Judgment Craft)

Severity scale for reviewing an upgrade or migration guide.
- BLOCKER: shipping this can cause data loss, silent production breakage, or an unrecoverable state.
- WARN: usable, but a competent team can still mis-migrate because a delta, dependency, or check is underspecified.
- INFO: ordering, clarity, or polish; safe to defer.

## 1. Scope & Version Truth
| Check | Severity if violated |
| :--- | :--- |
| Exact from/to version pins present (no "latest", no bare "v3") | BLOCKER |
| Support / end-of-life date of the source version stated | WARN |
| Bridge or intermediate release identified when the target rejects the source | BLOCKER |
| Intervening minors with no supplied notes explicitly flagged as unknown | BLOCKER |
| Reader-effort estimate carries a stated basis, not a bare number | INFO |

Failure mode: direct-jump advice across an unsupported version gap. The reader hits the target's version floor and loses trust in the guide.

## 2. Breaking-Change Coverage
| Check | Severity if violated |
| :--- | :--- |
| Every supplied diff item has a Change ID and a Required Action tag | BLOCKER |
| Each item has BEFORE and AFTER blocks with identical attributes and call shape | BLOCKER |
| Behavioral delta stated in observable terms: units, defaults, error type, sync vs async, field presence | BLOCKER |
| Same-name, same-signature change with a different result flagged as a silent shift | BLOCKER |
| Rename tables include unit, default, and nullability notes | WARN |

Anti-patterns: changelog transcription ("removed X") with no reader action; a bare rename table; a removed field with no consequence line. A silent `undefined` is more damaging than a thrown error and must be the loudest item in the guide.

## 3. Ordering & Dependency Safety
- Sequence runs prerequisites, then data/schema expand, then code and config, then traffic switch, then cleanup and contract.
- BLOCKER: a step depends on a later step (config cleanup before code rollout, contract drop before dual-read drain).
- WARN: mechanical renames and data rewrites batched into one irreversible step.

## 4. State, Persistence, and Reversibility
- Expand-contract reasoning stated: can old instances read data written by new code during a rolling deploy?
- BLOCKER: rollback described as "redeploy the old image" after an irreversible write, column drop, or format rewrite.
- Every irreversible boundary carries a literal POINT_OF_NO_RETURN marker plus the pre-crossing proof: verified backup, completed restore drill, or finished dual-write drain.
- WARN: backup recommended with no restore verification, or a recovery-point objective quoted without reading the backup schedule (must be [UNRESOLVED] until known).

## 5. Verification Quality
| Check | Severity if violated |
| :--- | :--- |
| Each check names the command or probe, what it proves, and a binary pass criterion | BLOCKER |
| No check that passes unconditionally ("ensure it works", "smoke test") | BLOCKER |
| Commands not read from the supplied repo are tagged [ASSUMED] | WARN |
| Cursor or iterator migrations include an explicit loop-termination check | WARN |

## 6. Evidence Discipline
- Every factual claim (version floor, default value, deprecation date, tool name) traces to a supplied artifact.
- BLOCKER: fabricated codemod package, CLI flag, endpoint, or official tool link. Tag [UNVERIFIED] and require reader confirmation.
- WARN: mixed confidence inside one table with no per-row tag.

## 7. Reader Fit
- Vocabulary matches the audience: operator runbook, SDK consumer, or API caller.
- WARN: one undifferentiated instruction set where the audiences have different prerequisites.
- INFO: a high-risk step lacks a "what breaks if you skip this" sentence.

## 8. Edge Cases to Probe
- Source version already out of support: state the exposure to unpatched security issues.
- Target rejects persisted payloads written by the source (wire format or message schema): reversibility breaks in both directions; requires dual-publish.
- Multi-service cutover over one shared database: single-service ordering is unsound; escalate.
- Optional config key that became required, or a required key that became a default: silent behavior-shift class.
- Deprecated-but-present API mistaken for removed: date the removal, not the deprecation.
- Major version shipped with no migration notes: reconstruct from the diff, mark steps provisional, never invent.
- Partial rollout rollback: old and new instances coexisting must both parse the same stored data.

## 9. Quality Checklist (all must hold to ship)
1. Version matrix, bridge requirement, and source end-of-life present and pinned.
2. Every diff item has an ID, an action tag, BEFORE and AFTER blocks, and an observable delta.
3. Phases are named and ordering is dependency-safe.
4. Irreversible boundaries carry POINT_OF_NO_RETURN plus pre-crossing proof.
5. Each verification check can fail and states its pass criterion.
6. Zero fabricated tooling; unknowns tagged [UNVERIFIED], [ASSUMED], or [UNRESOLVED].
7. Rollback path stated per phase, including coexistence-window behavior.
8. Every BLOCKER-risk step states the consequence of skipping it.