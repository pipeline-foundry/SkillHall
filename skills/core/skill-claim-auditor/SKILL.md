---
name: skill-claim-auditor
description: "Audits a skill package's frontmatter description and body promises against its bundled deterministic verifier scripts and protocol steps to flag semantic capability overclaims Use when reviewing or publishing a SKILL.md whose summary promises detection, verification, or automation abilities that its deterministic verifiers may only partially test Do not use for vetting untrusted skills for malware or supply-chain compromise (route to security/skill-supply-auditor), running full Gates 0-6 package authoring/auditing (route to core/agnostic-skill-authoring), or benchmarking live model accuracy."
license: MIT
compatibility: "python>=3.10 (stdlib only)"
metadata:
  version: "1.0.0"
  spec: "agentskills.io/v1"
  category: "core"
  tags: "skill-claims,verifier-parity,overclaim-detection,contract-audit,doc-evidence-alignment"
---

# Skill Claim Auditor

Layer 1 static contract verification: checks that cited scripts exist and match their advertised behavior, and flags semantic capability overclaims in SKILL.md (frontmatter and body), README.md, and loose package docs. Empirical effectiveness is unmeasured; the tool produces mechanical evidence findings, not verdicts.

## Inputs

- Target skill directory with SKILL.md, metadata description, references/, scripts/, and fixtures/
- Claimed capability statements in README.md or site snippets for the skill
- Bundled verifier script source code (`scripts/*.py`) — source is read; filename or docstring alone is never trusted

## Protocol

1. Extract every Capability Promise (exact quote + locator) from the description frontmatter, H1 intro, and body; classify strength as DETERMINISTIC_VERIFIED, PROCEDURAL_GUIDED, or MARKETING_SUPERLATIVE.
2. Read each `scripts/*.py` source (never the filename or docstring alone): list the exact checks performed and the explicit non-checks.
3. Map each promise to a coverage class: FULLY_COVERED_BY_SCRIPT, PARTIALLY_COVERED, AGENT_PROCEDURE_ONLY, or NO_SUPPORT.
4. Audit empirical claims: sibling `promotion-receipt.json` presence, parseability, `skill_md_sha256`, and hash match against the current SKILL.md; stale receipts invalidate the claim.
5. Inspect fixtures: flag weak oracles (`contains_ci` on generic words) and missing regression fixtures for documented failure modes — this is a human step; the script does not read `fixtures/`.
6. Draft narrowed `propose_diff` rewrites stating exactly what is deterministic versus agent-heuristic.
7. Assign per-promise verdicts (SUPPORTED_BY_VERIFIER, OVERCLAIMED_NARROWER_VERIFIER, PROCEDURAL_NOT_VERIFIED, EMPIRICAL_RECEIPT_MISSING, UNSUPPORTED) and a package alignment verdict (ALIGNED, NEEDS_NARROWING, BLOCKER_OVERCLAIM).

## Failure Modes / Anti-Patterns

- Trusting a script's filename or docstring instead of reading its rule implementation (doc-code drift).
- Citing lint PASS or `metadata.status` as empirical verification (Layer 1 static contract verification only).
- Stale or cached `promotion-receipt.json` / `lint_status` after SKILL.md edits.
- Weak `contains_ci` fixture oracles for hard detection promises.
- Universal or absolute claims (ALL vectors, zero-error guarantees, `100%`-style accuracy) without a SHA-pinned receipt.
- Editing SKILL.md or scripts directly; the auditor emits findings and proposed diffs only.

## Worked Example

Audit of candidate skill `sql-safe` whose SKILL.md frontmatter carries a verified-level badge but has no receipt:

```text
$ python scripts/audit_skill_claims.py skills/core/sql-safe --format text
skills/core/sql-safe/SKILL.md:4 BLOCKER B3: verified badge without a sibling,
  SHA-pinned promotion-receipt.json (receipt missing) - remove the badge or bind a
  receipt pinned to the current SKILL.md SHA-256.
skills/core/sql-safe/SKILL.md:12 BLOCKER B2: absolute zero-error guarantee
  without an evidence anchor - narrow to the script's deterministic check.
Verdict: BLOCKED - exit 1 (fail-closed). Zero files edited; findings support a
  maintainer propose_diff.
```

## Output Contract

- Finding: `<file>:<line> <SEVERITY> <CODE>: <message>` (B1-B4 are blockers; W1 is a warning; I1-I3 are info)
- Claim Extraction & Strength Table (promise ID, exact quote, strength tag, locator)
- Verifier Reality Summary (concrete checks read from source, plus explicit non-checks)
- Claim-to-Verifier Coverage Matrix (coverage class, evidence, verdict tag)
- Empirical Receipt Check (receipt presence and `skill_md_sha256` vs current SKILL.md SHA-256)
- Narrowed `propose_diff` replacements plus package alignment verdict (ALIGNED / NEEDS_NARROWING / BLOCKER_OVERCLAIM)
- Explicit status tag per claim (`[UNRESOLVED]` where evidence is missing)

## Stop / Escalation Rules

- STOP before editing SKILL.md or scripts directly — emit proposed diffs and findings only.
- STOP if SKILL.md is missing or scripts are unreadable — audit incomplete; verdict `[UNRESOLVED]`; list files read.
- Never assume a script does what its filename says; cite exact function, line, or regex behavior.
- ESCALATE to the maintainer when a skill markets deterministic verification for high-risk domains (security/privacy/medical) with tiny regex heuristics (`BLOCKER_OVERCLAIM`).
- Escalation payload: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <decision owner and choice>`.

## Degraded-Mode Fallbacks

- Script source obfuscated or over 2,000 lines: audit rule tables/constants and main dispatch via targeted search; mark unread modules `[UNINSPECTED]`.
- No bundled scripts (pure judgment workflow): verify the description does not promise deterministic verification; judge `AGENT_PROCEDURE_ONLY` scope honesty.
- Receipt outside the skill folder: ask for the receipt path and hash it before trusting embedded numbers.
- After context compaction or session resume: re-anchor via `read_target` on the active inputs, then `verify_state` before changing findings.

## Verification Before Finishing

- `scripts/audit_skill_claims.py` exists on disk, is stdlib-only, and exposes `<target> [--format {text,json}] [--dry-run]`; `python scripts/audit_skill_claims.py . --format text` exits 0 with zero BLOCKER findings on this package.
- `references/claim-audit-rubric.md` exists on disk; script codes B1-B4, W1, I1-I3 match its categories.
- Frontmatter contains no VERIFIED status stamp (B3 badge pattern); the description carries explicit Use when / Do not use for bounds.
- `lint_skill.py --strict-quality` passes on this package (coordinator gate).
