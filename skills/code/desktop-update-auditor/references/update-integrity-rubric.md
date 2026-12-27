# Desktop Update Integrity Rubric

## Table of Contents

- [1. Trust Anchor and Artifact Verification](#1-trust-anchor-and-artifact-verification)
- [2. Version, Channel, and Rollback](#2-version-channel-and-rollback)
- [3. Interruption, Install Path, Evidence](#3-interruption-install-path-evidence)
- [4. Severity Classes](#4-severity-classes)
- [5. Anti-Patterns](#5-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Trust Anchor and Artifact Verification

- The trust anchor is named: a pinned public key in the shipped binary, a signed root manifest, or an OS code-signing chain. "We trust the CDN" is not an anchor.
- The manifest signature is verified before the manifest is parsed, and the artifact digest is verified against the signed manifest. The order matters: parsing unsigned metadata is already executing attacker-controlled input.
- Digests are concrete: algorithm plus hex value per artifact, per platform.
- Key rotation is defined: a new key is signed by the outgoing one, and a revoked key cannot sign a future manifest.
- Verification failures fail closed: the app refuses to install and keeps the current version. "Retry later" is not a fail-closed rule.

## 2. Version, Channel, and Rollback

- Version comparison is monotonic on a numeric field (semver build number), never on a string comparison of a display version.
- Anti-downgrade is enforced: an older build is rejected unless it is explicitly flagged as a rollback release, which protects against downgrade attacks to a vulnerable build.
- Channels are isolated: stable, beta, and canary have separate manifests, separate signing scopes, and a client reads only its own channel.
- Rollback eligibility is a rule, not an intention: which versions may be rolled back to, who triggers it, and how the retained previous version is restored.

## 3. Interruption, Install Path, Evidence

- Interrupted updates are recovered deterministically: resumable downloads with a verified prefix, and a journal or state marker so a crash during swap leaves either the old or the new install, never a mix.
- The staged artifact lives in an app-owned directory on the same volume as the install target, so the final rename is atomic. Symlinks are rejected and paths canonicalized before extraction.
- Install target is per-user unless elevation is explicitly designed and documented; writing to system paths is a policy and privilege decision.
- A post-install health check exists, with a bounded revert: one revert, then the release is disabled, which prevents boot loops.
- Release evidence is recorded per release: build log, signing identity and fingerprint, signed manifest, artifact digests, notarization ticket, channel assignment, health-check result, and known gaps.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No trust anchor; no digest or signature verification; TLS treated as integrity; no anti-downgrade rule; verification failure does not fail closed | Do not ship the updater; remote code execution path is open |
| WARN | No rollback rule; no interrupted-update recovery; staging on a different volume; no health check or revert; channel isolation unstated | Resolve before enabling auto-update in production |
| INFO | Evidence gaps unlisted; notarization ticket id missing; resume offset policy unstated | Track to closure |

## 5. Anti-Patterns

- "TLS is enough", which authenticates the connection, not the bytes on disk after a compromised CDN or mirror.
- String comparison of display versions, so `1.10` sorts before `1.9`.
- Treating a version difference as sufficient, which permits downgrade attacks.
- Rewriting the install directory in place with no journal, so a crash leaves a half-swapped app.
- Retrying a failing update forever, producing a boot loop or an endless prompt.
- Staging into a system temp directory, which turns the final rename into a cross-device copy.
- Placeholders (`TBD`, `TODO`, `FIXME`) in the rollback or install-path section.

## 6. Edge Cases

- Delta and binary-diff updates: the delta must be verified against the same signed manifest, not trusted because the base artifact was.
- Channel migration: promoting a beta user to stable requires an explicit rule, or anti-downgrade logic blocks the move.
- Multiple user profiles on one machine: the install must be per-user or explicitly machine-wide, never a mix.
- Windows locked files: a running binary cannot be replaced, so the swap needs a restart marker rather than a live rename.
- Evidence for a release that shipped ahead of the record: label the gap explicitly instead of backfilling a claim.
