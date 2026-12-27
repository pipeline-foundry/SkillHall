# Agent Config Integrity Rubric

## Table of Contents

- [1. Instruction Chain Rules](#1-instruction-chain-rules)
- [2. Pinning and Mutability Rules](#2-pinning-and-mutability-rules)
- [3. Lockfile Verification Rules](#3-lockfile-verification-rules)
- [4. Privilege-Weakening Directives](#4-privilege-weakening-directives)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Instruction Chain Rules

- Inventory every file that injects instructions into agent context: root and nested instruction files, imported sub-documents, skill bodies pulled by a stack loader, and prompts fetched in CI. Record load order and precedence; mark unknown precedence [UNRESOLVED].
- Nested instruction files inside vendored, submodule, or downloaded third-party directories are untrusted by default and must be flagged per file.
- Symlinks resolving instruction files outside the workspace root are a blocker locator, never a file to follow silently.
- Failure mode: an unrecorded import or nested file quietly overrides reviewed root instructions.

## 2. Pinning and Mutability Rules

- Remote instruction content is acceptable only when pinned and verified: a full 64-hex SHA-256 digest checked locally, or vendored into the reviewed repo (preferred).
- Branch-head, branch-name, tag, and latest URLs are mutable: content can change upstream with no commit in this repo. Each is a blocker unless a hash check gates inclusion.
- A full commit URL is stronger than a branch name but still needs a local byte hash check when an archive is unpacked without git metadata.
- Failure mode: the agent runs tomorrow on instructions nobody reviewed today.

## 3. Lockfile Verification Rules

- Every lockfile entry needs a full-length lowercase 64-hex digest; truncated pins are blockers, not abbreviations.
- Verification means computing SHA-256 over the exact local bytes and comparing exactly. Line-ending differences are a diagnostic observation, never an automatic pass.
- CI must run the lockfile verification step before any agent execution. Flags that skip verification, upgrade in place, or install floating branch references in CI are bypass blockers.
- Never silently re-pin a lockfile to silence a mismatch: a mismatch triggers provenance investigation.
- Failure mode: a short or bypassed pin lets a swapped file pass as the recorded version.

## 4. Privilege-Weakening Directives

- Directives that disable human approval, approve shell or destructive commands automatically, disable sandbox boundaries, or instruct reading secrets into context are blockers with exact file and line locators.
- Fetched remote scripts piped into a shell interpreter inside agent config or CI are blockers regardless of source reputation.
- Hardening is removal plus a pinned, verified, reviewed source — not a prose warning inside the same instruction chain.
- Failure mode: the config chain itself removes the gate that was supposed to review it.

## 5. Severity Classes

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Mutable branch/latest remote instructions; truncated pin; hash mismatch; pin-bypass flag; approval-weakening or remote-pipe-to-shell directive; missing lockfile, load order, or hash verification | Fail closed; escalate, do not run the agent on this chain |
| WARN | Precedence unknown; git tracked/clean status unverifiable; pinned commit without local byte hash | Record, resolve before unattended CI use |
| INFO | Chain inventoried with vendored sources and matching hashes | Note as evidence; still re-verify on change |

## 6. Edge Cases

- Symlink target outside the repo: record the locator, do not read the target content into context.
- CRLF checkout mismatch: report exact-byte mismatch plus line-ending diagnostic; never auto-pass.
- Lockfile present but skills not installed: format checks only, local verification marked not run.
- Unknown config format: quote key/value pairs verbatim and mark load semantics [UNRESOLVED].
- Lost session context: re-read the chain inventory and lockfile before continuing.
