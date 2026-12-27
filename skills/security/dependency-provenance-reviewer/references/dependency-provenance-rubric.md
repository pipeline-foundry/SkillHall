# Dependency Provenance Rubric

## Table of Contents

- [1. Origin Rules](#1-origin-rules)
- [2. Pinning and Integrity Rules](#2-pinning-and-integrity-rules)
- [3. Maintainer and Release Evidence Rules](#3-maintainer-and-release-evidence-rules)
- [4. Change Assessment Rules](#4-change-assessment-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Origin Rules

- Scope the named dependency by ecosystem, registry, namespace, and expected source repository; compare against manifest or allowlist evidence.
- Namespace, registry, or repository changes are provenance findings to confirm, not automatic malice verdicts.
- Transitive dependencies get the same origin check as direct ones when their provenance is in question.
- Failure mode: a look-alike package name from a different registry passes on name similarity alone.

## 2. Pinning and Integrity Rules

- Require an exact version pin plus a lockfile integrity checksum/digest that the build actually enforces for the exact artifact.
- Floating specimens — caret/tilde ranges, latest, wildcard, branch references, mutable git refs — are blockers when presented as the pin.
- Missing lockfile or missing checksum: there is no integrity pin to verify, and that absence is the finding.
- Review install scripts as part of provenance: a postinstall hook that fetches or executes remote code at install time is unreviewed execution risk.
- Failure mode: the manifest floats to a new artifact while the lockfile story is told from memory.

## 3. Maintainer and Release Evidence Rules

- Record publisher/maintainer identity continuity, signing identity, release attestations or signatures, and release-history continuity.
- Unavailable registry, signature, or attestation evidence is a verification gap to list, never a fact to invent.
- Unsigned releases after signed releases are a change to explain, not a detail to skip.
- Failure mode: ownership changed hands between versions and nobody compared the signer.

## 4. Change Assessment Rules

- Compare provenance across versions: digests, signer/publisher, repository URL, release cadence, build configuration.
- Separate confirmed changes from unverified claims; unexplained publisher, repository, or signing changes hold the review.
- Suspected compromise, namespace confusion, or unexplained takeover escalates to the security incident owner with artifacts preserved.
- No broad health, vulnerability, or licensing verdicts from a provenance review.
- Failure mode: a health-only review approves a release whose repository moved last week.

## 5. Severity Classes

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Floating version specimen as pin; mutable git ref; missing lockfile/checksum; install-script fetch/execute risk; unexplained provenance change; missing origin or attestation evidence | Fail closed; hold adoption pending evidence |
| WARN | Publisher continuity unverified; prior-version baseline missing; caret range in manifest with enforced lockfile pin | Verify against independent attestation before promotion |
| INFO | Exact pin, enforced checksum, origin and signer continuity, attestation recorded | Note as evidence; re-review on version change |

## 6. Edge Cases

- Vendor-supplied tarball: verify against the expected digest using only supplied files; do not fetch or install without authorization.
- Maintainer handoff with unchanged repository: record the publisher change and the confirming evidence, or hold.
- Similarly named packages: treat as namespace-confusion risk until origin evidence separates them.
- Lost session context: re-read the provenance record and prior baseline before continuing.
