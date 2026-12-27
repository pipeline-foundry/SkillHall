---
name: dependency-provenance-reviewer
description: Review a named dependency origin, expected integrity pin, maintainer and release evidence, and provenance changes across a version or artifact. Use when reviewing whether a dependency changed publisher, repository, signing identity, or integrity pin since a baseline, or verifying a supplied artifact against expected provenance evidence. Do not use for broad dependency health scoring, vulnerability scanning, license review, or bulk artifact checksum audits.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Dependency Provenance Reviewer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/review_dependency_provenance.py` deterministic verifier, `references/dependency-provenance-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Verify a named dependency origin, integrity pin, release provenance, and explainable provenance changes. Suspected compromise escalates; health scores are out of scope.

## Inputs Expected

- Dependency name, version, ecosystem, direct or transitive status.
- Manifest and lockfile entries with integrity hashes or expected digests.
- Registry/repository metadata, publisher identity, release history, signatures or attestations.
- Prior-version baseline and change description for comparison.

## Abstract Capability Contract

- `read_target` to inspect the provenance record, lockfile evidence, and baseline.
- `run_verifier` to execute `scripts/review_dependency_provenance.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the provenance record, change assessment, and evidence requests.

## Execution Protocol

1. Scope the named dependency, version, ecosystem, registry, and source repository; establish the prior baseline and review window.
2. Verify origin against manifest/allowlist evidence; flag namespace or repository changes without asserting malice.
3. Verify the integrity pin: exact version plus a lockfile digest the build enforces; flag floating, missing, or mismatched pins.
4. Review install-script risk: lifecycle hooks that fetch or execute code at install time.
5. Review maintainer and release evidence: publisher/signing identity, attestations, release continuity, build changes.
6. Compare provenance across versions; separate confirmed changes from unverified claims.
7. Classify findings verified, unverified, or escalation-worthy; request specific artifacts instead of inventing current facts.

## Failure Modes / Anti-Patterns

- Floating version specimens (ranges, latest, wildcard, branch refs) presented as pins.
- Missing lockfile or integrity checksum, or a checksum that nothing enforces.
- Mutable git dependency references pinned to a branch head.
- Install scripts that download or execute remote code during installation.
- Unexplained publisher, repository, or signing-identity changes.
- Missing origin or attestation evidence presented as a completed review.

## Worked Example

Raw brief: "A new billing-utils release appeared with a different publisher and repository. Our lockfile has a digest; the manifest uses a caret range. Review provenance only, using supplied files."

Record excerpt: Version 4.2.0 exact pin; lockfile records the sha256 integrity digest and the build enforces the checksum. Registry and repository recorded and unchanged from baseline. Publisher identity and signing identity unchanged; signed release with provenance attestation on file. No install scripts.

Fixture check: given `fixtures/dependency-provenance-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/dependency-provenance-bad.md` (floating latest range, no lockfile, unexplained publisher change, install-script execution, mutable git ref) it emits `RESULT: FAIL` with `floating-version-spec`, `missing-lockfile-stated`, `install-script-risk`, `mutable-git-reference`, and `unexplained-provenance-change` blockers, exit code 1.

## Output Contract

- Dependency provenance record: origin, integrity pin, maintainer and release evidence.
- Change assessment across versions with confirmed versus unverified findings.
- Requested evidence, confidence notes, and escalation flag; no broad health score.

## Verification Before Finishing

- Run `python scripts/review_dependency_provenance.py <provenance-record.md> --format text --dry-run` on the record and confirm exit code 0 (exact pin, lockfile and enforced checksum, registry/repository origin, publisher/signing evidence, attestation recorded, no floating/mutable/install-script/unexplained-change blockers, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/review_dependency_provenance.py`, `references/dependency-provenance-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP normal review and escalate to the security incident owner when evidence indicates suspected compromise, namespace confusion, or an unexplained publisher takeover; preserve supplied artifacts. Do not fetch or install artifacts without explicit authorization, and do not label a changed package malicious on provenance evidence alone.

**Degraded mode:** deliver the record from supplied metadata and the lockfile pin with unresolved evidence gaps marked; provide an evidence request list for registry integrity, signer identity, attestation, and the prior-version baseline. After lost session context, re-read the record and baseline before continuing.

## Gotchas

- A caret range plus a lockfile is a pin today and a float tomorrow; the enforced digest is the control.
- Provenance review answers `is this the artifact and origin we think it is` — not `is it healthy or vulnerable`.
