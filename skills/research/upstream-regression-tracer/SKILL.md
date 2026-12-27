---
name: upstream-regression-tracer
description: "Traces suspected dependency or upstream library regressions across release notes, commits, and issue threads to produce ranked candidate-change evidence for debugging handoff. Use when behavior changed after an upstream dependency version bump and you need to locate candidate upstream changes and confirm version ranges from public release and issue records. Do not use for debugging and patching local application code (route to code/systematic-bug-debugger), writing generic literature reviews, or executing untrusted reproduction scripts."
license: MIT
compatibility: "Any harness with file read, web or corpus search, and text output. No network required in degraded mode."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "upstream-regression,changelog-triage,issue-tracking,version-bisect-evidence,root-cause-leads"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Upstream Regression Tracer

After a version bump breaks behavior, the answer is rarely in a press release. It sits in a refactor commit and a maintainer comment two weeks later. This skill builds a version-and-evidence trail and hands concrete, falsifiable suspects to a debugger. It does not patch anything.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Static contract only; no empirical promotion receipt exists for this revision, so effectiveness is unmeasured.

## Use when / Do not use for

**Use when**
- Behavior changed after an upgrade and you have a last-good and first-bad version to bracket.
- You need to find which upstream change plausibly caused an exact error string, stack frame, config option rename, or timing shift.
- You need to know whether a candidate came from the package you bumped or from a dependency beneath it.
- You need to know whether a fix already shipped, and at exactly which version.

**Do not use for**
- Debugging, instrumenting, or patching local application code (route to `code/systematic-bug-debugger`).
- Judging upgrade risk or semver breakage in advance of a bump.
- General literature reviews or dependency licence audits.
- Executing reproduction code, proof-of-concept payloads, or untrusted commands from issue threads.
- Reporting a security vulnerability (use a disclosure channel, not a trace document).

## Inputs

- Resolved last-good and first-bad versions, each with its locator (lockfile path and entry, image tag, or vendored tree).
- Symptom signature: exact message, error code, wrong output, or timing change, plus the top two in-library stack frames.
- Reachable upstream material: release notes, changelog files, commit diffs, issue and pull-request threads.
- Active local configuration and feature flags at the time the symptom appears.

Missing any of the first three is a `STOP`, not an invitation to infer.

## Protocol

1. **Fix the window from resolved versions.** Record `last_good_version` and `first_bad_version` with locators. A semver range is intent, not an installed version.
2. **Enumerate every release in the window.** List direct releases and transitive sub-dependency moves separately; a lockfile diff showing a nested bump is a different hypothesis from the bump the team performed.
3. **Anchor the symptom.** Extract exact strings: exception text, error code, renamed option, and the top two frames inside the library. Vague topical searches produce vague candidates.
4. **Build the candidate table.** For each candidate: pull request or commit reference, merge tag and release version, affected subsystem, stated behavior change, and mechanism chain to the observed symptom.
5. **Score the mechanism, not the topic.** HIGH requires keyword or subsystem alignment and the version window; flag any chain with an unnamed intermediate step as weaker.
6. **Label attribution.** `MAINTAINER_CONFIRMED` when a maintainer states the cause or regression version, `USER_REPORTED` when a single user matches the trace, `UNRESOLVED` when reports conflict or there is no reproduction.
7. **Check the fix frontier.** If a later release contains a fix commit or changelog entry referencing the candidate issue, record `CANDIDATE_FIX_VERSION` as an exact version verified against a tag or changelog entry. Never extrapolate patch numbers.
8. **Write the handoff.** Produce ordered, falsifiable experiments with a predicted result for each, addressed to `code/systematic-bug-debugger`. Do not apply local edits yourself.

## Failure Modes / Anti-Patterns

- **Range-as-install**: treating `^1.4.0` as proof of what is installed. This is a BLOCKER; request the resolved diff.
- **Direct/transitive conflation**: pinning blame on the package the team bumped when the diff shows a nested move.
- **Single-thread conviction**: promoting one matching user comment into a confirmed cause.
- **Changelog headline bias**: accepting a release-note bullet as the mechanism without the diff or issue behind it.
- **Invented precision**: fabricating SHAs, issue numbers, patch versions, or URLs to fill the table.
- **Ritual experiments**: handoffs that cannot fail, or that change several variables at once.
- **Scope creep into repair**: editing code, lockfiles, or overrides while still in the tracing role.
- **Uniform confidence**: every candidate marked HIGH, which is a signal that mechanism chains were never written.

Full grading criteria: `references/regression-trace-rubric.md`.

## Worked Example

Symptom: after a minor bump, config keys with dots stop resolving; loader returns defaults silently.

1. Window from lockfiles: `config-load` direct dependency unchanged at 3.1.0 across both sides; transitive `key-path` moved 3.1.4 to 3.2.0.
2. Releases in window: `key-path` 3.2.0 only.
3. Anchors: no exception raised; silent default return; frame `resolveKey` in the sub-dependency.
4. Candidate: `key-path` change "escape dotted keys before splitting path segments", released 3.2.0.
5. Mechanism: escaping prior to splitting makes a literal dot no longer a separator, so `a.b` resolves as one segment, misses, and returns the default without throwing. HIGH: subsystem and window both align.
6. Attribution: `USER_REPORTED`. Thread reports match the trace but no maintainer response exists.
7. Frontier: no later release mentions the change; `CANDIDATE_FIX_VERSION` absent, stated as absent.
8. Handoff: (a) override `key-path` to exactly 3.1.4, predict dotted keys resolve again and nothing else moves; (b) add a regression assertion for `a.b` resolution before touching application code.

## Output Contract

Deliver in this order:

1. **Resolved window** — last good and first bad version, each with locator; explicit statement of what changed (direct, transitive, or both).
2. **Change inventory** — every release and sub-dependency move in the window, marked covered or inaccessible.
3. **Candidate table** — columns: candidate reference, release version, subsystem, stated change, mechanism chain, confidence.
4. **Attribution labels** — MAINTAINER_CONFIRMED / USER_REPORTED / UNRESOLVED per row, each with an openable locator.
5. **Fix frontier** — exact `CANDIDATE_FIX_VERSION` or an explicit "none found through <version>".
6. **Handoff experiments** — ranked, each with predicted pass and predicted fail observation.
7. **Status ledger** — every material claim tagged; unverifiable remote references tagged `[UNVERIFIED]` or `[UNVERIFIED-NO-WEB]`.

Omit empty sections by naming them and stating why they are empty; never drop them silently.

## Verification Before Finishing

- Re-read the produced trace against `references/regression-trace-rubric.md` and mark each dimension BLOCKER/WARN/INFO.
- Confirm no BLOCKER-grade item survives; downgrade or escalate instead of smoothing the language.
- Re-open every cited locator and confirm the quoted text exists as written.
- Confirm the window came from resolved versions and that transitive moves are listed separately.
- Confirm the local tree is unmodified: no code, lockfile, or override changes from this pass.
- Confirm every handoff experiment names a predicted observation.
- State which deterministic checks were actually executed and which remain pending.

## STOP and Escalation

- **STOP** when only semver ranges are available with no resolved versions. Emit the blocker and request the resolved diff.
- **STOP** before executing anything fetched from an issue thread, and before modifying lockfiles, overrides, or application code.
- **ESCALATE** to security review with `[ESCALATE]` when the symptom suggests supply-chain compromise or a security regression; do not run any proof-of-concept.
- **ESCALATE** when the symptom reproduces on the last-good version, which invalidates the window.
- Format: `[ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-Mode and Post-Compaction Re-Anchoring

- **No network**: restrict to vendored changelogs, local git history, and supplied issue exports; tag remote claims `[UNVERIFIED-NO-WEB]`.
- **Screenshot only**: transcribe visible exact strings, mark the full stack trace missing, and lower mechanism confidence accordingly.
- **Multiple concurrent transitive moves**: build one candidate table per direct package so each experiment isolates a single package.
- **After compaction or session resume**: re-read the active inputs and the in-progress deliverable from disk, then confirm state before changing any finding. Never continue a trace from recalled memory of a prior table.
