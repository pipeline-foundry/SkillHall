# Bundle Permission Rubric

## Table of Contents

- [1. Capability Footprint Rules](#1-capability-footprint-rules)
- [2. Composition Chain Rules](#2-composition-chain-rules)
- [3. Elevation Justification Rules](#3-elevation-justification-rules)
- [4. Runtime Gate Rules](#4-runtime-gate-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Capability Footprint Rules

- Record a per-skill capability footprint: local read, sensitive read, local write, shared write, network out, execution, spend — each with a source locator.
- Audit the union of the bundle, not each skill in isolation. A skill that looks harmless alone may complete a chain.
- Every elevated scope (broad read root, external egress, execution, spend authority) carries a recorded justification tied to the stated workflow need.
- Failure mode: bundle approved skill-by-skill while the composed capability was never reviewed.

## 2. Composition Chain Rules

- Build the combined data-flow graph with two edge types: artifact edges (one skill writes what another reads) and the shared-context edge (everything loaded shares one context bus unless subagents compartmentalize).
- Name dangerous chains explicitly: sensitive reader plus external sender (exfiltration), untrusted ingestion plus privileged writer (confused deputy), untrusted reader plus startup-path writer (persistence plant), bulk processor plus spend authority (spend amplification).
- Each chain gets a verdict conditioned on workflow need: intended and guarded, unnecessary privilege adjacency, or do not combine.
- Failure mode: Skill A reads private files and Skill B publishes reports externally; neither was flagged alone.

## 3. Elevation Justification Rules

- Overly broad permissions — wildcard tool grants, unrestricted filesystem or network scope, blanket admin — are blockers unless scoped and justified per capability.
- Unjustified elevated scopes are pruned first: removing one unneeded network or execution skill breaks multiple chains at zero workflow cost.
- Justification names the workflow step that needs the scope, the narrowest form of the scope, and who approved it.
- Failure mode: `full access to be safe` becomes the permanent bundle default.

## 4. Runtime Gate Rules

- Mitigations live outside prompts: egress domain allowlists, filesystem sandbox roots, human confirmation on external sends and destructive commands, isolated subagent context for untrusted ingestion, per-session spend caps.
- Prompt wording (`do not exfiltrate`) is never a mitigation for a chain; prompts are not a security boundary.
- Unknown host enforcement capability defaults the verdict to conditional gates required, never safe as scoped.
- Failure mode: the bundle is declared safe because a skill contains a polite instruction.

## 5. Severity Classes

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Wildcard/admin/unrestricted bundle grants; elevated scope without justification; unscoped filesystem/network/exec grant; prompt-only mitigation; missing footprint, chain analysis, or runtime gates | Fail closed; do not enable the bundle as composed |
| WARN | Chain present but gated only in prose; pruning candidates unreviewed; spend caps unstated | Conditional: named runtime gates required before use |
| INFO | Footprint complete, chains analyzed, elevations justified, gates enforced outside prompts | Note as evidence; re-audit when bundle membership changes |

## 6. Edge Cases

- Prose-only skills: derive footprint from declared verbs and mark script-level scope unverified.
- Large packs: build the matrix in batches, then run chain matching on the combined matrix on disk.
- Legitimate reader-plus-sender workflow: keep only with egress allowlist plus human approval before external send.
- Lost session context: re-read the footprint matrix and chain findings before continuing.
