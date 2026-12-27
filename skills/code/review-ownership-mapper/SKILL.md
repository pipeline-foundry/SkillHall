---
name: review-ownership-mapper
description: "Audit CODEOWNERS and review-routing maps for precedence mistakes, unowned paths, dead patterns, stale handles, and reviewer bottlenecks before code review stalls or silently misses an owner. Use when reviewing CODEOWNERS files, reviewer routing rules, or ownership maps and needing evidence that every path resolves to a real assignable owner, that precedence rules behave as intended, and that review load is not concentrated on one person. Do not use for auditing general commit or PR hygiene (route to ops/git-pr-workflow), planning task delegation across workers (route to ops/worker-task-delegator), auditing module architecture boundaries (route to code/modular-architecture-designer), or reviewing PR diff quality (route to code/diff-regression-auditor)."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "codeowners,review-routing,ownership-map,bus-factor,reviewer-load"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Review Ownership Mapper

Ownership maps fail silently in two directions: precedence makes a narrow rule lose to a broad one placed later, and a handle that no longer exists still "matches" on paper. This skill resolves every supplied path against the rules in host order, names the effective owner, and measures concentration. Depth is verifier-backed by `scripts/audit_ownership_map.py` with the domain rubric in `references/ownership-map-rubric.md`; the empirical effectiveness of the audit itself is unmeasured and is tagged `empirical_tier: UNVERIFIED`.

## Use when / Do not use for

**Use when**

- Auditing a CODEOWNERS file or equivalent review-routing configuration before it is trusted.
- Checking whether every path in a supplied tree resolves to a real, assignable owner.
- Proving that negation and ordering behave as the authors intended (last-match-wins or first-match-wins).
- Measuring reviewer concentration and bus factor on critical paths.
- Reviewing a proposed remediation map for an ownership rule set.

**Do not use for**

- Commit message or PR hygiene audits (route to ops/git-pr-workflow).
- Splitting work across agents or people (route to ops/worker-task-delegator).
- Module boundary or dependency-direction design (route to code/modular-architecture-designer).
- Judging the quality of a specific diff (route to code/diff-regression-auditor).

## Inputs

- Ownership configuration in **rule order** (CODEOWNERS or equivalent routing file), including negations.
- Repository file tree or directory listing used to resolve patterns, with critical paths marked.
- Handle and team membership data, plus review history if it exists.

## Abstract Capability Contract

- `read_target` to read the ownership configuration, tree listing, and evidence within scope.
- `resolve_ownership` to evaluate each path against the rules in declared host order.
- `validate_owners` to confirm referenced users and teams exist and can be assigned as reviewers.
- `measure_concentration` to compute per-owner file and critical-path concentration.
- `run_verifier` to execute `scripts/audit_ownership_map.py` and record its deterministic findings.
- `verify_state` to confirm every claim, tag, and number traces to a supplied artifact locator.
- `emit_report` to deliver the structure defined in Output Contract.

## Protocol

1. **Declare precedence semantics.** State the host rule order (last-match-wins or first-match-wins) before analysing anything. An audit without a declared order is not an audit.
2. **Inventory rules.** Enumerate every rule in file order with pattern, owners, and author intent. Flag rules whose effective precedence contradicts intent as `PRECEDENCE_TRAP`, with the specific path that flips.
3. **Resolve every path.** Evaluate each supplied path against the rules and record rule number plus effective owner. Paths matching nothing are `UNOWNED_PATH`; critical paths without an explicit owner are `CRITICAL_UNOWNED`.
4. **Validate patterns and handles.** Patterns matching zero files are `DEAD_PATTERN`; malformed globs are `DEAD_PATTERN` with a syntax note; invalid or deleted handles are `STALE_HANDLE`; handles that cannot be assigned are `UNASSIGNABLE_OWNER`.
5. **Measure concentration.** Compute per-owner file and critical-path counts and shares. A single owner above 50% of files or critical paths is `REVIEW_BOTTLENECK`; a critical path whose only owner is one individual with no fallback is `BUS_FACTOR_RISK`. Every such finding carries counts.
6. **Write the remediation map.** Propose an ordered rule list (narrow rules after broad ones under last-match-wins), replacement teams, missing directory owners, and backup reviewers. Require owner confirmation before changing team membership.
7. **Run the verifier and emit the receipt.** Run `scripts/audit_ownership_map.py` on the deliverable, fix every BLOCKER, and emit the receipt with sample path tests (expected vs actual owner).

## Failure Modes

| Failure | Symptom | Consequence | Control |
|---|---|---|---|
| Undeclared precedence | Audit assumes last-match-wins silently | Wrong effective owners everywhere | Step 1 declaration + verifier `precedence_declaration` |
| Precedence trap accepted | Narrow rule listed before broad rule | Intended owner silently loses | `PRECEDENCE_TRAP` with the flipping path |
| Coverage guessed from patterns | No tree supplied, coverage asserted | False PASS on unowned paths | Mark `[UNRESOLVED]`, degrade to syntax-only |
| Dead pattern counted as coverage | Pattern matches zero files | Directory looks owned, is not | `DEAD_PATTERN` in validation table |
| Stale handle "owns" a path | Deleted team still listed | Reviews never requested | `STALE_HANDLE` / `UNASSIGNABLE_OWNER` |
| Unquantified bottleneck | "Load looks concentrated" | Unactionable finding | Counts required next to `REVIEW_BOTTLENECK` |
| Contradictory receipt | `STATUS: PASS` plus open `CRITICAL_UNOWNED` | Receipt not trustworthy | Verifier `status_consistency` |
| Ability assumed | Owner identified but cannot review | Merge blocked | Step 4 assignability check per handle |

## Anti-patterns

- Treating the pattern list as the owner list ("`/src/` is covered by `*`"), which hides `BUS_FACTOR_RISK`.
- Reporting a count of files without a locator for the tree that produced it.
- Editing team membership or repository access instead of reporting; the skill reports, owners decide.
- Emitting `PASS` while any `[UNRESOLVED]` item remains open.

## Worked Example

Input: rules `1 * @acme/core`, `2 /src/ @acme/web`, `3 /src/payments/ @acme/pay`, `4 /docs/ @acme/docs`; tree of 14 files; `@acme/pay` is a live team.

1. Precedence declared: last-match-wins. Rule 3 is a strict child of rule 2 and is placed after it, so intent holds.
2. Resolution: `src/payments/legacy/calc.ts` -> rule 3 -> `@acme/pay` (critical). `docs/guide/intro.md` -> rule 4 -> `@acme/docs`. Zero unowned paths.
3. Validation: `4 /docs/` matches 2 files (live), all handles assignable, zero dead patterns.
4. Concentration: `@acme/web` 43% of files, `@acme/pay` 21% with 3 of 3 critical paths, no single owner above 50%.
5. Deliverable written, then verified:

```
python scripts/audit_ownership_map.py fixtures/ownership-map-good.md --format text
STATUS: PASS (blockers=0)

python scripts/audit_ownership_map.py fixtures/ownership-map-bad.md --format text
STATUS: FAIL (blockers=5)
```

The good fixture is `fixtures/ownership-map-good.md`; the failing control is `fixtures/ownership-map-bad.md`.

## Output Contract

The deliverable is one Markdown document with these sections, in this order:

1. **Rule Inventory** - precedence semantics declared, table of `# | pattern | owners | intent`, `PRECEDENCE_TRAP` findings with the flipping path.
2. **Path-to-Owner Resolution** - table of `path | rule | effective owner | class`, unowned path count, critical-path gaps.
3. **Pattern And Handle Validation** - table of `pattern or handle | matched files | verification | result`, plus `DEAD_PATTERN` / `STALE_HANDLE` / `UNASSIGNABLE_OWNER` lists.
4. **Concentration And Bus Factor** - per-owner counts and shares, `REVIEW_BOTTLENECK` and `BUS_FACTOR_RISK` findings with numbers.
5. **Sample Path Resolution Tests** - at least two rows of `path | expected owner | actual owner | match`.
6. **Audit Receipt** - one `STATUS:` line (`PASS`, `FAIL`, or `[UNRESOLVED]`), blockers, and `[ESCALATE] REASON: ... | EVIDENCE: ... | REQUIRED_DECISION: ...` when the status is `FAIL`.

Every material claim carries an explicit tag (`PRECEDENCE_TRAP`, `UNOWNED_PATH`, `CRITICAL_UNOWNED`, `DEAD_PATTERN`, `STALE_HANDLE`, `UNASSIGNABLE_OWNER`, `BUS_FACTOR_RISK`, `REVIEW_BOTTLENECK`) or `[UNRESOLVED]` where evidence is missing.

## Verification Before Finishing

1. `python scripts/audit_ownership_map.py <deliverable.md> --format text` must print `STATUS: PASS (blockers=0)`; any BLOCKER means the deliverable is not finished.
2. `python scripts/audit_ownership_map.py <deliverable.md> --format json` must be valid JSON with `blocker_count` equal to 0.
3. `python scripts/audit_ownership_map.py <deliverable.md> --dry-run` replays the same findings read-only; use it when the deliverable must not be touched.
4. Re-read `references/ownership-map-rubric.md` and confirm every BLOCKER class in the rubric is either absent or has a numbered evidence line.
5. `python -m py_compile` the deliverable's own scripts, if any, and confirm no `TBD` / `TODO` / `FIXME` remains; the verifier flags them as BLOCKERs.

## STOP / Escalate

- STOP before approving a map where a critical path resolves to no owner or to one individual with no backup reviewer.
- Never assume precedence semantics; if the host is unknown, analyse under last-match-wins and record the dependency on host behaviour.
- Do not modify team membership, repository access, or the ownership file in place; report and require owner confirmation.
- If no tree is supplied, stop short of coverage claims and mark them `[UNRESOLVED]`.
- On an unresolved blocker emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-Mode Fallback

- **No file tree:** validate rule syntax, handle formats, and ordering only; every coverage and concentration number becomes `[UNRESOLVED]`.
- **No membership data:** list referenced handles and mark assignability `[UNRESOLVED]`; do not assert `STALE_HANDLE`.
- **Unknown precedence semantics:** analyse under last-match-wins, state the assumption in the receipt, and mark the result as host-dependent.
- **Verifier unavailable** (no Python runtime): perform the rubric checks by hand, label the receipt `evidence: manual`, and still refuse `PASS` while any BLOCKER class is open.
- **After context compaction or session resume:** re-anchor with `read_target` on the configuration and deliverable, then re-run the verifier before changing any finding.