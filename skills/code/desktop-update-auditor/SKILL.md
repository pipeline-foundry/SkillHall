---
name: desktop-update-auditor
description: "Audit a desktop updater for trust anchor, manifest and artifact signature verification, anti-downgrade and channel rules, rollback eligibility, interrupted-update recovery, safe staged install path, and release evidence. Use when reviewing an updater manifest, channel policy, or post-incident update design and a verdict with evidence gaps is needed. Do not use for raw deployment automation, signing-key custody, app-store submission planning, or whole-application architecture design."
license: MIT
compatibility: "agentskills.io/v1; Python 3.10+ stdlib verifier, no network"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "desktop-updater-audit,update-integrity,rollback-safety,interrupted-update,safe-install-path,release-evidence"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Desktop Update Auditor

Audit whether a desktop updater can be trusted to deliver the right bytes and recover from failure, and return a verdict with concrete defects and evidence gaps. Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- Updater manifest and channel policy, artifact metadata, and version numbering scheme.
- Signature and digest verification design, and how keys rotate or revoke (references only, never secrets).
- Retry, staging, rollback, install-path, and privilege behaviour.
- Release evidence: build logs, checksums, notarization records, test results, or explicit gaps.

## Abstract Capability Contract

- `read_target` to inspect the supplied updater design and release records.
- `run_verifier` to execute `scripts/audit_update_integrity.py` and record deterministic findings.
- `verify_state` to keep claimed integrity separate from evidenced integrity.
- `emit_report` to deliver the verdict with severity, failure scenario, and evidence gap per finding.

## Protocol

1. Establish the trust anchor: the pinned key or signed root, the verification order (signature before parsing), and the rotation and revocation rule.
2. Confirm artifact digests are concrete and verified against the signed manifest, and that verification failure aborts and fails closed.
3. Check version rules: monotonic numeric comparison, anti-downgrade, and channel isolation with separate manifests and signing scopes.
4. Check rollback eligibility: which versions may be restored, who triggers it, and how the retained previous version comes back.
5. Exercise interruption: resumable download with verified prefix, journal or state marker for the swap, and a deterministic outcome on crash.
6. Check install path safety: app-owned staging on the same volume, atomic rename, canonicalized extraction, symlink rejection, and per-user versus elevated install.
7. Confirm a post-install health check with a bounded revert so a broken build cannot loop.
8. Reconcile release evidence claim by claim, then issue accept, accept-with-conditions, or reject.

## Failure Modes / Anti-Patterns

- "TLS is enough": transport security is not payload integrity.
- Comparing display version strings, so `1.10` sorts before `1.9`.
- Treating any version difference as an update, which allows a downgrade attack.
- Verifying the artifact after parsing unsigned manifest metadata.
- Rewriting the install directory in place with no journal, so a crash leaves a half-swapped app.
- Retrying a failing update indefinitely, producing a boot loop.
- Staging in a system temp directory so the final rename is a cross-device copy.
- Placeholders (`TBD`, `TODO`, `FIXME`) in the rollback or install-path section.

## Worked Example

Input: "Download the latest installer from the CDN at launch and run it; TLS proves authenticity; prompt when the remote version string differs; retry on failure; write into program files with elevation."

Findings: `tls-as-integrity`, `missing-trust-anchor`, `missing-digest-verification`, `missing-version-ordering` (string comparison permits downgrade), `missing-rollback-rule`, `missing-interrupted-retry`, `post-install-health-check-missing`, `missing-release-evidence`, and a `placeholder` blocker. Repair: pinned release key verifying a detached manifest signature before parsing, sha-256 per artifact verified against that manifest, monotonic build-number comparison with an explicit rollback-only downgrade flag, isolated channels, retained previous version plus a single post-install health check revert that disables the release on failure, journaled swap in an app-owned same-volume staging directory, per-user install without elevation, and a release evidence record per build.

Fixture check: `fixtures/update-review-good.md` passes with exit code 0. `fixtures/update-review-bad.md` fails with the blockers listed above, exit code 1.

## Output Contract

- Verdict: accept, accept with conditions, or reject.
- Integrity matrix: trust anchor, signature, digest, fail-closed, with the evidence reference or gap per row.
- Version and channel rules with the anti-downgrade mechanism.
- Rollback, interruption, install-path, and health-check findings with the concrete crash or attack scenario.
- Release evidence gap list with the minimal next check per gap, and no deployment actions.

## Verification Before Finishing

- Run `python scripts/audit_update_integrity.py fixtures/update-review-good.md --format text --dry-run` and confirm exit code 0.
- Run `python scripts/audit_update_integrity.py fixtures/update-review-bad.md --format text --dry-run` and confirm exit code 1 with the blocker list above.
- Confirm every integrity claim maps to a named evidence artifact or is labelled `unverified`.
- Confirm `references/update-integrity-rubric.md`, `fixtures/trigger-suite.json`, and `fixtures/eval-suite.json` exist before citing them.

## STOP / Escalate Rules

STOP and escalate when:

- The review would require private signing keys, a live update server, or publishing access; reference-only evidence is sufficient for a conditional verdict.
- An update has already shipped with unverified artifacts; that is an incident, and containment needs human authorization.
- Key custody or store submission questions arise; route them out rather than answering here.

Do not use this skill for deployment automation, key custody procedures, or app-store submission planning.

## Degraded-Mode Fallback

- If only the manifest is available, audit integrity and version rules statically and mark runtime behaviour `unverified`.
- If the verifier cannot run, apply `references/update-integrity-rubric.md` manually and state that the deterministic gate did not execute.
- If evidence is partial, issue a conditional verdict with the smallest safe evidence set.
- After lost session context, re-read the review note and open findings before continuing.
