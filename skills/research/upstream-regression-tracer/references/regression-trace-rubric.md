# Upstream Regression Trace Rubric

Severity grading for evidence produced by this skill. Use it during Verification Before Finishing and in the Output Contract.

## Severity Grades

| Grade | Meaning | Required action |
| :--- | :--- | :--- |
| **BLOCKER** | A material claim is ungrounded, a version boundary is assumed rather than resolved, or a suspect is presented as cause. | Stop, downgrade the claim, or emit [ESCALATE]. Never ship the trace. |
| **WARN** | The trace is usable but a mechanism link, coverage gap, or attribution strength is weaker than stated. | Attach the caveat inline and lower the confidence label. |
| **INFO** | Cosmetic, optional enrichment, or a plausible-but-unverified lead worth recording. | Record as a lead; never promote to a candidate without evidence. |

## Rubric Dimensions

| Dimension | BLOCKER | WARN | INFO |
| :--- | :--- | :--- | :--- |
| **Version window** | Window taken from a semver range instead of a resolved version. | Window resolved but the manager/lockfile file name is not cited. | Window resolved from a single lockfile only. |
| **Change coverage** | Releases between good and bad are skipped, or transitive drift is silently folded into the direct package. | Coverage complete but release dates are not cross-checked against merge tags. | Adjacent unrelated releases listed without mechanism discussion. |
| **Symptom anchoring** | Candidate selected on package name or thread title alone. | Anchored on a symbol or subsystem, but not on the exact error string or top stack frames. | Anchored on a partial string that matches several releases. |
| **Mechanism** | No causal chain from the change to the observed symptom. | Chain asserted but unnamed intermediate step (e.g. parser -> cache lookup) is left implicit. | Chain plausible, one competing explanation unexcluded. |
| **Attribution strength** | Maintainer statement paraphrased or upgraded into a confirmation. | Label right but source locator missing or truncated. | Label correct, thread has both confirmed and anecdotal reports. |
| **Frontier** | A later fix version is asserted without a changelog or tag record. | Fix exists but the pin is a range rather than an exact version. | Fix mentioned upstream with no shipped release yet. |
| **Handoff** | Experiment cannot fail: no predicted observation, or it repeats the symptom without isolating a variable. | Experiment isolates the package but not the version. | Experiment isolates the version but leaves a second variable uncontrolled. |

## Concrete Failure Modes

1. **Range-as-install**: quoting `^4.2.0` or `~=2.4` as the installed version. Resolved lockfile entries are the only admissible boundary evidence.
2. **Direct/transitive conflation**: blaming the package the team bumped when the diff shows a nested sub-dependency moved. Report the diff line, not the intent.
3. **Single-thread conviction**: one user comment with a matching trace reported as confirmed cause. A matching trace is a lead, not an attribution.
4. **Changelog headline bias**: accepting a release note bullet as the mechanism without checking the diff or issue that produced it.
5. **Invented precision**: fabricating a commit SHA, issue number, patch release, or URL so the trace looks finished. Mark it [UNVERIFIED] or omit it.
6. **Fix-version drift**: pinning a version that does not appear in any changelog or tag record, or quoting a version above the last one verified.
7. **Ritual experiments**: "try the newer version" handoffs with no predicted result and no way to distinguish the two hypotheses.

## Anti-Patterns

- Tracing by keyword sweep of release notes only, with no resolved version window established first.
- Presenting a ranked candidate list where every entry is HIGH confidence; confidence must separate entries.
- Collapsing MAINTAINER_CONFIRMED, USER_REPORTED, and UNRESOLVED into a single "found it" verdict.
- Editing local code, lockfiles, or dependency overrides to "confirm" a suspect while still in the tracing role.
- Burying the strongest contrary evidence (a maintainer saying the changed path is unrelated) at the bottom.
- Reproducing untrusted snippets from issue threads, or executing anything fetched from a remote thread.

## Quality Checklist

- [ ] Window stated as resolved versions, with the lockfile path or entry locator for each side.
- [ ] Every release in the window accounted for, including transitive sub-dependency moves.
- [ ] Symptom anchors named exactly: error string, code, option name, and top frames.
- [ ] Each candidate carries a mechanism chain, not just a topical match.
- [ ] Attribution labels used as defined, each with a locator that a second reader can open.
- [ ] Fix frontier expressed as an exact version or explicitly absent.
- [ ] Every handoff experiment states a predicted pass and predicted fail observation.
- [ ] Every material claim carries a status label; nothing is left implicitly verified.
- [ ] Local code and lockfiles unmodified by this pass.

## Edge Cases

- **Monorepo path-scoped bump**: same version number changed behavior because a different package copy resolved; report the workspace path, not only the semver.
- **Revert-then-reland**: a change reverted and reintroduced in a later release; the mechanism applies to the relanding release, not the original.
- **Security regression**: treat as escalation, not as an ordinary trace; do not run any proof-of-concept from the thread.
- **No accessible changelog**: fall back to tag comparison and issue search; label every remote claim [UNVERIFIED-NO-WEB] and say which anchors were unavailable.
- **Symptom reproduced on both versions**: the version window is wrong or a second variable moved; report the contradiction instead of picking a suspect.
