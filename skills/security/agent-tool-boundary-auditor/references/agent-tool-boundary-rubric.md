# Agent Tool Boundary Rubric

## Table of Contents

- [1. Inventory and Trust Classification](#1-inventory-and-trust-classification)
- [2. Scope Binding Rules](#2-scope-binding-rules)
- [3. Permission and Confirmation Rules](#3-permission-and-confirmation-rules)
- [4. Execution Controls](#4-execution-controls)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Inventory and Trust Classification

- Inventory every tool: purpose, inputs, side effects, data accessed, network egress, persistence, reversibility.
- Classify inputs as trusted (session, signed config, server state) versus untrusted (model output, retrieved text, web content, user-supplied arguments).
- Separate read-only tools from mutating tools in the inventory itself; a mixed tool inherits the stricter controls.
- Failure mode: untrusted retrieved text reaches a mutating tool with no classification step.

## 2. Scope Binding Rules

- Tenant and user scope must be bound server-side from authentication. Model-supplied tenant, user, account, or path arguments are ignored or rejected for scope decisions.
- Cross-tenant identifiers in tool arguments are negative-test cases, not trusted routing.
- Filesystem and network scope are allowlisted per tool; broad roots are blockers.
- Failure mode: the model (or prompt-injected content it quotes) chooses whose data the tool touches.

## 3. Permission and Confirmation Rules

- Least privilege and default-deny per tool and per tenant; wildcard permission grants are blockers.
- Confirmation policy scales with side effect: preview plus explicit approval for outbound messages, deletions, payments, permission changes, and other irreversible or high-value actions.
- Unscoped write, exec, send, delete, or spend grants are blockers even when the tool itself is legitimate.
- Failure mode: a low-risk read tool and an irreversible send tool share one permissive policy.

## 4. Execution Controls

- Idempotency keys for mutating calls, rate and amount caps, timeouts, sandboxing, and audit logging of tool, actor, scope, and outcome.
- Safe failure: a failed control check denies the call; it never falls back to a broader permission.
- Negative tests use non-destructive fixtures: missing confirmation, cross-tenant ID, over-cap request.
- Failure mode: retries double-spend or double-send because no idempotency key exists.

## 5. Severity Classes

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Wildcard/unrestricted grants; model-supplied scope trusted; confirmation disabled on irreversible actions; missing server-side scope, approval gate, or audit logging | Fail closed; do not enable the tool surface |
| WARN | Caps, timeouts, or sandbox scope unstated; read/write separation unclear | Remediate before production traffic |
| INFO | Full inventory with classification, gates, and negative tests recorded | Note as evidence; re-audit on tool changes |

## 6. Edge Cases

- Tool manifest available but runtime enforcement not: audit declarations, mark enforcement unverified.
- No test tenant available: specify the safe test plan rather than probing production.
- Retrieved content quoting tool arguments: still untrusted; scope comes from the session.
- Lost session context: re-read the inventory and current decisions before continuing.
