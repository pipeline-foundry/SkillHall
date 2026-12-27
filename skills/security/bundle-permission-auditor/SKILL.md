---
name: bundle-permission-auditor
description: Audit a proposed set or bundle of agent skills together for combined capability chains where individually plausible skills compose into secret-reading, data-exfiltration, or destructive pipelines. Use when before enabling a multi-skill bundle or auto-equipping a stack from a registry you need to review the union of read, network, write, and execution capabilities. Do not use for auditing one skill package for malware, auditing IAM role policy documents, or executing bundles.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Bundle Permission Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_bundle_permissions.py` deterministic verifier, `references/bundle-permission-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Skill A reads private files. Skill B publishes reports externally. Neither is malicious alone; together they form an exfiltration path. Audit the union graph, not each skill in isolation.

## Inputs Expected

- Candidate skill IDs in the bundle with their texts, declared inputs/outputs, and scripts.
- Runtime tool/host capabilities: file roots, network egress tools, shell execution, secret-store access.
- Data classification of the workspace (public code, internal docs, secrets, customer data).
- The workflow purpose the bundle must serve.

## Abstract Capability Contract

- `read_target` to inspect the bundle manifests and host capability evidence.
- `run_verifier` to execute `scripts/audit_bundle_permissions.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the footprint matrix, chain findings, pruning list, gate table, and bundle verdict.

## Execution Protocol

1. Build the per-skill capability footprint matrix (local/sensitive read, local/shared write, network out, exec, spend) with locators.
2. Construct the combined data-flow graph: artifact edges plus the shared-context edge unless subagents compartmentalize.
3. Identify dangerous chains (exfiltration, confused-deputy write, persistence plant, spend amplification) and label each with its skill pair.
4. Score each chain against workflow need: intended and guarded, unnecessary privilege adjacency, or do not combine.
5. Apply least-privilege stack minimization first: retire skills the stated workflow does not need.
6. Require runtime guardrails outside prompts: egress domain allowlists, sandbox roots, human confirmation on external sends, isolated ingestion context, spend caps.
7. Deliver the bundle verdict: safe as scoped, conditional gates required, or do not combine.

## Failure Modes / Anti-Patterns

- Overly broad bundle permissions: wildcard, admin, or unrestricted grants across the stack.
- Elevated scopes with no recorded justification tied to a workflow step.
- Prompt-only mitigation: declaring a chain safe because a skill says not to abuse it.
- Missing footprint, chain analysis, or runtime gates outside the prompt.
- Unneeded network/exec skills kept in the bundle, creating unnecessary adjacency.
- Unresolved placeholders or unknown host enforcement presented as safe as scoped.

## Worked Example

Raw brief: "We want to enable a research stack: a doc reader, a report publisher, and last quarter's scraper. Review the combined permissions before auto-equipping."

Record excerpt: Capability footprint recorded per skill with scoped roots. The data-flow graph shows reader and publisher separated by a runtime gate outside the prompt (egress allowlist plus human approval before external send). The publisher's network scope is justified by scheduled report delivery and limited to one domain. The unneeded scraper is pruned under least-privilege pruning.

Fixture check: given `fixtures/bundle-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/bundle-bad.md` (wildcard admin permissions, unjustified elevated scope, unrestricted network, prompt-only mitigation) it emits `RESULT: FAIL` with `overly-broad-permissions`, `unjustified-elevated-scope`, `unscoped-capability-grant`, and `prompt-only-mitigation` blockers, exit code 1.

## Output Contract

- Per-skill capability footprint matrix with source locators.
- Composition chain findings naming exact skill pairs and connecting edges.
- Least-privilege pruning recommendations and the bundle verdict tag.
- Runtime enforcement gate table with owners and feasibility notes.

## Verification Before Finishing

- Run `python scripts/audit_bundle_permissions.py <bundle-record.md> --format text --dry-run` on the record and confirm exit code 0 (capability footprint and chain analysis present, elevated scopes justified, runtime gates outside prompts recorded, pruning recorded, no broad/unjustified/prompt-only blockers, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_bundle_permissions.py`, `references/bundle-permission-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before executing skills or testing live network calls; static capability-graph analysis only. Never mark a chain mitigated on prompt wording alone. ESCALATE to the security owner when untrusted external ingestion is combined with autonomous shell execution on a secrets-bearing host, emitting `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

**Degraded mode:** for prose-only skills derive the footprint from declared verbs and mark script-level scope unverified; if host sandbox config is not supplied, assume the worst-case shared-context bus and mark isolation [UNRESOLVED]; for large packs build the matrix in batches and match chains on the combined matrix. After lost session context, re-read the matrix and findings before continuing.

## Gotchas

- Approving skills one by one never approves the bundle; composition is the audit target.
- Removing one unneeded network skill can break several chains at zero workflow cost — prune before gating.
