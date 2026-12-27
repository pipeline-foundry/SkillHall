# Framework Migration Parity Rubric

Grading standard for every claim in a migration comparison. Cite a locator for each finding: documentation URL with version, repository path with line, or command output.

## Severity Scale

| Severity | Meaning | Consequence |
|---|---|---|
| BLOCKER | The decision cannot survive this defect: unpinned versions used for parity, invented API, codemod asserted without a repository, semantic change hidden behind a direct tag | Stop; do not deliver a recommendation |
| WARN | Evidence weakened: sampled counts, single-source reading, ranges without basis, codemod never executed | Deliver, cap confidence, label the gap |
| INFO | Context worth carrying: ecosystem maturity, deprecation cadence, release-note anomalies | Context only, never a decision driver |

## Parity Tag Discipline

| Tag | Accept only when |
|---|---|
| `DIRECT_1_TO_1` | Both signatures documented at the same pinned versions and semantics agree on ordering, timing, and error behavior |
| `RENAMED_SIGNATURE` | Argument shape identical; only the identifier or import path moved |
| `SEMANTIC_SHIFT` | Compiles after mechanical change, but lifecycle, async default, state identity, or error propagation differs |
| `PARTIAL` | Target exposes the capability but drops one documented behavior the source guarantees |
| `NO_EQUIVALENT` | Documented API listing for the pinned target shows no counterpart; absence proven by listing, not by search failure |

Downgrade any tag resting on a blog post, forum answer, or version-agnostic guide.

## Concrete Failure Modes

1. Version drift: source read at `main`, target at `latest`, parity asserted across majors.
2. Checklist parity: framework comparison lifted from feature tables instead of repository call sites.
3. Invented codemod: a codemod command cited with no repository URL and no version bound.
4. Silent semantic shift: hook or effect ordering change tagged direct because the names match.
5. False precision: a single effort number with no per-call-site basis.
6. Counting error: call sites from a raw search that includes comments, tests, and vendored copies.
7. Config blind spot: build plugin, CSS pipeline, or codegen config left out of the rewrite surface.
8. Test amnesia: source test suite assumed portable, with snapshot and fixture rewrites uncounted.
9. Ecosystem gap: plugin with no target analogue folded into "minor cleanup".
10. Advisory creep: a migration recommendation rendered instead of evidence for a decision owner.

## Anti-Patterns to Reject On Sight

- Effort expressed as one number with no range and no basis.
- "Compatible in principle" where no pinned locator exists.
- Codemod coverage expressed as a percentage without a transformed-versus-manual list.
- Symbol rename tables presented as a parity matrix.
- Runtime behavior inferred from compile success.
- Verdicts that ignore the non-functional requirements supplied in the brief.

## Quality Checklist

- [ ] Source and target pinned to exact patch releases.
- [ ] Inventory grouped by API family with counts and stated sample size.
- [ ] Every parity row carries two locators or an explicit `[UNVERIFIED]`.
- [ ] Every `SEMANTIC_SHIFT` names the changed behavior in one sentence.
- [ ] Codemod rows separate transformed constructs from manual leftovers.
- [ ] Rewrite surface reported as ranges, each with a stated basis.
- [ ] Verification gates named per slice: golden capture, shadow run, rollback criterion.
- [ ] Non-functional requirements addressed or deferred with a named owner.
- [ ] Deliverable contains no edit to application source.

## Edge Cases

- Unpinned target: mark the whole matrix `[UNRESOLVED]`; surface as a blocking decision, never as best-effort parity.
- Pre-1.0 target: pin a commit SHA, re-read docs at that SHA, flag instability risk.
- Internal abstraction layer wrapping the source framework: inventory the adapter first; wrapped call sites may never migrate.
- Forked or patched dependency: parity applies to the fork's documented surface, not upstream docs.
- No repository access: label counts sample-based with N and declare the matrix partial.
- Target lacking a documented API listing: `NO_EQUIVALENT` needs maintainer confirmation or typed stub inspection, else `[UNRESOLVED]`.
- Shared build tooling in a monorepo: count once, name every consuming package.
- Mixed-version runtime during rollout: state which modules run old versus new behavior at each slice boundary.
