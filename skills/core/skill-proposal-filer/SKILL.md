---
name: skill-proposal-filer
description: "Deduplicate, validate, and file structured skill proposals as pre-filled issue URLs or confirmed issue-creation commands Use when proposing a new portable skill after an observed failure trace or checking whether a requested capability already exists in the catalog or backlog Do not use for authoring a full SKILL.md package, auto-merging untrusted proposals, or filing mechanical script requests"
license: MIT
compatibility: "python>=3.10 (stdlib only)"
metadata:
  version: "1.1.1"
  spec: "agentskills.io/v1"
  category: "core"
  tags: "proposal,intake,deduplication,governance,issues"
---

# skill-proposal-filer

Deduplicate, validate, and package new portable skill proposals for maintainer intake without embedding credentials or auto-merging untrusted submissions. Static contract verification only; publication requires human maintainer review.

## Inputs Expected

- Observed failure trace or gap showing where a base workflow falls short.
- Proposed canonical ID (`<domain>/<subject>-<role>`), `job_id`, and scope boundaries (`Use when` / `Do not use for`).
- Catalog/backlog files: `api/v1/index.json`, `api/v1/curated.json`, `spec/backlog.json`, and `spec/domains.json`.
- Target repository slug from catalog `site.repo` metadata (if present).

## Protocol

1. Load `references/proposal-rubric.md`, then inspect `api/v1/index.json`, `api/v1/curated.json`, and `spec/backlog.json` on disk for existing skills, matching `job_id`s, or planned backlog items before drafting. If a source cannot be inspected, tag `[UNVERIFIED-CATALOG-SCAN]` and do not claim zero duplicates.
2. Validate the proposed canonical ID against `spec/domains.json`: format `<domain>/<subject>-<role>`, slug regex `^[a-z][a-z0-9]*(-[a-z0-9]+){1,4}$` (2-5 lowercase words starting with a letter, max 64), approved domain, no numeric/filler prefixes, no vendor/model/harness tokens, globally unique.
3. Run the deterministic-substitute test: purely mechanical tasks (formatting, regex/BOM cleanup, schema parsing, hashing, arithmetic) reject a prose skill and recommend a standalone script.
4. Require an observed failure trace and explicit `Use when` and `Do not use for` boundaries.
5. Generate credential-free filing paths: Path A percent-encoded pre-filled issue URL (`template=skill-proposal.yml`, `labels=skill-proposal`) and Path B `gh issue create` previewed with `--dry-run` and confirmed before live submission.

## Failure Modes / Anti-Patterns

- Embedding personal access tokens or secrets in filing commands.
- Auto-merge or silent unattended submission of untrusted proposals.
- Skipping duplicate checks against catalog/backlog, or claiming zero duplicates when a source is unreadable.
- Numeric or filler slug prefixes (`01-`, `custom-`), unapproved domains, or vendor/model/harness tokens.
- Filing a skill for a mechanical task that a standalone script solves reliably.
- Missing `Use when` / `Do not use for` boundaries or a missing failure trace.

## Worked Example

Clean proposal:

```text
$ python scripts/verify_skill_proposal.py proposal.md --format text
## Skill proposal verification report — proposal.md
Target: proposal.md
Verdict: PASS - exit 0
Proposed ID: ops/incident-postmortem-reviewer (slug valid, domain `ops` approved)
job_id: ops.incident_postmortem - no duplicate in index/curated/backlog
Scope: failure trace, `Use when`, `Do not use for` present
Credentials: none detected; auto-merge: not requested
Governance policy: proposals must embed no credentials and request no auto-merge.
```

Blocked (mechanical):

```text
$ python scripts/verify_skill_proposal.py fixtures/mechanical-script-proposal.md
...
[ESCALATE] BLOCKER B-DETERMINISTIC: deterministic substitute exists - BOM/CRLF/whitespace
  cleanup is mechanical; recommend a standalone script instead of a prose skill.
Verdict: BLOCKED - exit 1 (fail-closed).
```

## Output Contract

- Finding: `<file>:<line> [ESCALATE] BLOCKER <CODE>: <message>` (B-* codes are blockers; W-* are warnings)
- Codes: B-SLUG, B-DOMAIN, B-VENDOR, B-DUPLICATE, B-DETERMINISTIC, B-SCOPE, B-CREDENTIAL, B-AUTOMERGE; W-CATALOG-SCAN
- Duplicate check table: source, checked ID/job_id, status, match details
- Validated proposal fields: `proposed_id`, `job_id`, `failure_trace`, `use_when`, `do_not_use`, `package_notes`
- Filing paths (credential-free): Path A pre-filled GitHub issue URL; Path B `gh issue create` with `--dry-run` preview
- Governance note: quarantined under `skill-proposal` for human maintainer review; no credentials embedded; no auto-merge.
- Escalations: `[ESCALATE]` payload(s), or `none`

## Stop / Escalation Rules

- STOP on a duplicate active skill, matching `job_id`, or planned backlog item covering the capability without justified overlap.
- STOP if a deterministic substitute exists — recommend a standalone script instead.
- STOP if the slug or domain violates `spec/domains.json`.
- STOP if the failure trace or `Use when` / `Do not use for` boundaries are missing.
- STOP if asked to embed credentials, store personal access tokens, submit unconfirmed live issues, or auto-merge untrusted proposals.
- Escalation payload: `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <raw refs> | REQUIRED_DECISION: <text>`.

## Degraded-Mode Fallbacks

- Catalog or backlog inaccessible: tag duplicate checks `[UNVERIFIED-CATALOG-SCAN]` and list exact files to check before filing; never claim zero duplicates.
- `spec/domains.json` unavailable: structural slug validation only; tag `[UNVERIFIED-DOMAIN-LIST]`.
- Missing `site.repo`: use `<owner>/<repo>` explicitly in Path A and Path B; mark repository confirmation required.
- After context compaction or session resume: re-inspect catalog files directly on disk via `read_target` and `verify_state` before claiming zero duplicates or emitting filing links.

## Verification Before Finishing

- `scripts/verify_skill_proposal.py` exists on disk, is stdlib-only, and exposes `<target> [--format {text,json}] [--dry-run]`; exits 0 PASS / 1 fail-closed on blockers; `--dry-run` is read-only and keeps the same exit semantics.
- `references/proposal-rubric.md` exists on disk; slug regex, deterministic-substitute table, and Path A/Path B mapping match the rubric.
- The verifier reproduces the expected flags from `fixtures/expected.json` for the three fixture proposals (`[ESCALATE]` plus duplicate / deterministic-substitute / domain-and-credential findings).
- Frontmatter contains no `status: VERIFIED`; the description carries explicit Use when / Do not use for bounds.
- `lint_skill.py --strict-quality` passes on this package (coordinator gate).
