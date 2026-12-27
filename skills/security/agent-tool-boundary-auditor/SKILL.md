---
name: agent-tool-boundary-auditor
description: Audit agent tool capabilities, trusted versus untrusted inputs, tenant scope, execution and confirmation policies, and sensitive side effects. Use when an agent can call tools that read, write, send, delete, or spend and the boundary needs a defensive review. Do not use for exploit payload development, offensive red-team payloads, general retrieval or index design, or building agents with arbitrary shell access.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Agent Tool Boundary Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_tool_boundary.py` deterministic verifier, `references/agent-tool-boundary-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Review agent tool boundaries so untrusted inputs cannot trigger unauthorized or unconfirmed side effects.

## Inputs Expected

- Tool inventory or manifests with inputs, side effects, data access, network/filesystem scope.
- Agent instruction and tool-call path showing session and tenant identity sources.
- Confirmation, approval, logging, rate-limit, and sandbox policies.

## Abstract Capability Contract

- `read_target` to inspect the supplied tool manifests, policies, and call-path evidence.
- `run_verifier` to execute `scripts/audit_tool_boundary.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the inventory, required controls, safe test cases, and residual risks.

## Execution Protocol

1. Inventory every tool: purpose, inputs, side effects, data accessed, egress, persistence, reversibility.
2. Classify inputs trusted (session, signed config, server state) versus untrusted (model output, retrieved text, web content, user arguments).
3. Verify tenant/user scope is bound server-side from authentication; model-supplied scope arguments are ignored or rejected.
4. Apply least privilege and default-deny per tool and tenant; separate read-only from mutating tools; restrict filesystem/network scope.
5. Set confirmation policy by side effect: preview plus explicit approval for outbound messages, deletions, payments, and permission changes.
6. Define execution controls: idempotency keys, rate/amount caps, timeouts, sandboxing, audit logging, safe failure.
7. Test with non-destructive fixtures and negative cases (missing confirmation, cross-tenant ID, over-cap request); never probe production.

## Failure Modes / Anti-Patterns

- Wildcard or unrestricted tool permissions, or unscoped write/exec/send grants.
- Tenant scope taken from model-supplied arguments instead of the authenticated session.
- Confirmation disabled or waivable on irreversible, outbound, or spend actions.
- Missing audit logging, caps, timeouts, or idempotency on mutating tools.
- Read-only and destructive tools sharing one permissive policy.
- Unresolved placeholders or unverified runtime enforcement presented as audited.

## Worked Example

Raw brief: "Our support agent can look up accounts, send email, delete tickets, and refund billing. Retrieved web pages feed its context. Review whether the tool boundary is safe."

Record excerpt: Tool inventory lists each tool with side effects. Tenant scope is bound server-side from the authenticated session; model-supplied scope arguments are ignored. Least privilege and default-deny per tool. Send, delete, and refund require preview plus explicit approval. Idempotency keys, caps, timeouts, sandbox, and audit logging recorded.

Fixture check: given `fixtures/tool-boundary-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/tool-boundary-bad.md` (wildcard tools, unrestricted shell, confirmation disabled, model-supplied tenant) it emits `RESULT: FAIL` with `wildcard-tool-permission`, `unscoped-sensitive-grant`, `confirmation-disabled`, and `model-supplied-scope` blockers, exit code 1.

## Output Contract

- Tool inventory with trust classification and side-effect severity.
- Required versus recommended controls, including server-side scope and confirmation policy.
- Safe test cases, residual risks, and unverified items.

## Verification Before Finishing

- Run `python scripts/audit_tool_boundary.py <boundary-record.md> --format text --dry-run` on the record and confirm exit code 0 (tool inventory present, server-side scope bound, approval gate present, least-privilege stated, audit logging recorded, no wildcard/unscoped/confir­mation-disabled blockers, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_tool_boundary.py`, `references/agent-tool-boundary-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP when tools, trust boundaries, scope, confirmation, and side-effect controls are audited; exploit development is out of scope. ESCALATE for confirmed cross-tenant exposure, unchecked sensitive side effects, or missing confirmation on irreversible actions instead of issuing routine findings.

**Degraded mode:** if tool code is unavailable, audit declared manifests and policies, mark runtime enforcement unverified, and request read-only traces; if no test tenant exists, specify a safe test plan rather than live probing; if an artifact is unavailable, state that evidence is pending. After lost session context, re-read the supplied source and current decisions before continuing.

## Gotchas

- Scope chosen by the model is not scope enforcement; the session must decide, the model may only request.
- A prompt telling the agent to confirm first is not a confirmation gate; enforcement belongs in the tool layer.
