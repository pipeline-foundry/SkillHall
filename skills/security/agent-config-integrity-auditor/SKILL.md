---
name: agent-config-integrity-auditor
description: Audit agent instruction files, skill lockfiles, and configuration imports for unpinned remote instructions, unverified hash overrides, and silent privilege expansions. Use when you need to trust or audit the agent configuration chain steering a coding assistant before letting it run in CI or on developer machines. Do not use for scanning application code for injection flaws, auditing a single third-party skill package for malware, or rewriting prompts for tone.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Agent Config Integrity Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_agent_config.py` deterministic verifier, `references/agent-config-integrity-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Agent config is executable instruction supply chain: a mutable URL fetched at runtime can change what the agent does tomorrow without a single commit in this repo.

## Inputs Expected

- Repository agent instruction files (root and nested), imported sub-documents, skill manifests, and CI agent-invocation configs.
- Skill lockfiles and package lockfiles referencing git or remote sources.
- Local trust policy: allowed registries, hash-pin requirement, allowed remote hosts.
- Installed skill files whose bytes can be hashed locally.

## Abstract Capability Contract

- `read_target` to inspect the supplied instruction files, lockfiles, and CI configs.
- `run_verifier` to execute `scripts/audit_agent_config.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the chain inventory, lockfile results, findings, and hardening patches.

## Execution Protocol

1. Build the instruction chain graph: every auto-loaded file, load order, and precedence; mark unknown precedence [UNRESOLVED].
2. Classify each remote or imported reference as hash-pinned-and-checked, commit-pinned, or mutable (branch, tag, or latest); vendoring into the reviewed repo is the preferred hardening.
3. Verify lockfile integrity: require full 64-hex digests, compute SHA-256 over exact local bytes, compare exactly; flag truncated pins and mismatches. Never normalize line endings to force a pass.
4. Check CI and configs for verification-bypass flags, floating-branch installs, and lockfile drift; confirm the lockfile is tracked and clean where git evidence is supplied.
5. Audit nested and transitive scope: instruction files in vendored/submodule paths and symlinks escaping the workspace root.
6. Flag privilege-weakening directives: disabled approval, automatic approval of shell commands, sandbox removal, secret-reading instructions, or remote scripts piped into a shell interpreter.
7. Deliver a per-asset verdict table and minimal hardening patches: pin commit plus verify digest, vendor instructions, gate agent runs on lockfile verification, remove bypass flags.

## Failure Modes / Anti-Patterns

- Mutable branch or latest remote instructions fetched at runtime with no hash check.
- Truncated hash pins, or a lockfile mismatch silently re-pinned to make it pass.
- CI flags that skip hash verification or install floating references in place of the lockfile.
- Approval-weakening directives inside the instruction chain itself.
- Nested instruction files in untrusted vendored paths, or symlinks escaping the workspace.
- Leaving unresolved placeholders, unknown precedence, or unverified hashes in a chain presented as trusted.

## Worked Example

Raw brief: "Review our repo agent config before CI agents run unattended. The root file imports team rules from a branch URL, the lockfile has one short pin, and CI installs skills with verification skipped."

Repaired excerpt: Instruction chain and load order recorded with precedence. Lockfile versioned in the reviewed repo; skill_md_sha256 is a full 64-hex pinned digest and the computed local SHA-256 over installed bytes matches. Instructions are vendored into the reviewed repo. CI runs lockfile verification before invoking any agent; the human approval gate remains enabled.

Fixture check: given `fixtures/agent-config-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/agent-config-bad.md` (branch URL import, truncated pin, bypass and approval flags, remote pipe into a shell) it emits `RESULT: FAIL` with `mutable-branch-remote-url`, `truncated-pin`, `pin-bypass-flag`, `auto-approve-directive`, and `remote-pipe-to-shell` blockers, exit code 1.

## Output Contract

- Instruction chain inventory: source locator, load order, precedence, mutability tag, hash verification status.
- Lockfile verification results per skill: pin format, expected digest, computed digest, exact match result.
- Findings with severity tags and exact file:line locators.
- Hardening patches and escalations; explicit status tags on every material claim, [UNRESOLVED] where evidence is missing.

## Verification Before Finishing

- Run `python scripts/audit_agent_config.py <config-record.md> --format text --dry-run` on the chain record and confirm exit code 0 (SHA-256 pin present, lockfile and load order recorded, local hash verification present, instructions vendored, no bypass or mutable-remote blockers, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_agent_config.py`, `references/agent-config-integrity-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before executing agent commands or fetching mutable remote URLs to inspect live contents; read local files and compute local hashes only. Never overwrite the lockfile to silence a mismatch. ESCALATE immediately on a hash mismatch or approval-weakening directive in CI config, emitting `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

**Degraded mode:** if skills are not installed locally, mark byte verification not run and check pin format only; if git evidence is unavailable, mark tracked/clean status [UNRESOLVED]; for unknown config formats, quote pairs verbatim and mark load semantics [UNRESOLVED]. After lost session context, re-read the chain inventory, lockfile, and current decisions before continuing.

## Gotchas

- A branch URL that resolves today proves nothing about tomorrow's bytes; only a checked digest or vendored copy pins behavior.
- Re-pinning a mismatched lockfile destroys the evidence the lockfile exists to provide.
