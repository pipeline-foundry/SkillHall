---
name: model-fallback-cascade-planner
description: "Designs and audits multi-model fallback cascades so failures and invalid structured outputs escalate predictably without infinite retries or runaway token spend. Use when designing or reviewing a chain of primary, fallback, and escalation models for an agent or service and needing explicit trigger conditions, validation gates, retry budgets, and cost ceilings per cascade step. Do not use for building static token and latency cost budgets from supplied prices (route to ops/inference-budget-planner), designing the request and response contract for one model endpoint (route to code/model-serving-interface-designer), auditing tool parameter schemas (route to code/agent-tool-schema-auditor), or designing evaluation datasets (route to data/evaluation-dataset-designer)."
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "model-fallback,cascade-budget,validation-gates,retry-caps,degradation"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Model Fallback Cascade Planner

Honest status: Layer-1 static contract with verifier-backed depth. The deterministic verifier is `scripts/audit_cascade_spec.py`, the domain rubric is `references/cascade-design-rubric.md`, and oracle fixtures live under `fixtures/`. Empirical effectiveness against live provider traffic is unmeasured; this revision carries no empirical verification badge.

A cascade is a state machine with a budget. Each step needs an explicit trigger, one validation gate before accepting or escalating output, a hard retry cap, and a total cost ceiling, so fallback never becomes an unbounded spend loop.

## Inputs Expected

- Candidate models per tier with owner-supplied input and output prices, latency, and context limits.
- Task type, output schema or acceptance checks, quality floor, and observed failure modes.
- Per-request budget ceiling, timeout policy, and the provider rate-limit and error-handling policy.

## Abstract Capability Contract

- `read_target` to inspect the supplied cascade draft, brief, and any attached artifacts within scope.
- `run_verifier` to execute `scripts/audit_cascade_spec.py` and record deterministic findings or pending checks.
- `verify_state` to confirm every stated price, token count, and attempt count traces to a supplied locator before reporting.
- `emit_report` to deliver the cascade spec, caps, cost ceiling, and simulation receipt matching the Output Contract.

## Execution Protocol

1. Define the Task Contract and Error Classes. State the task type, the output schema or acceptance check, and the quality floor. Classify each error as retryable (timeout, transient 429 or 503), escalation-worthy (schema violation after retries, refusal, low confidence), or terminal (invalid request, policy refusal).
2. Design Cascade Steps. Order models one-way from cheapest or fastest to strongest with a single primary step and a bounded fallback set. Record per step: model tier, timeout, max attempts, validation gate, and escalation trigger. Assert a monotonic order with no return to an earlier step, and flag `LOOP_RISK` when the chain can cycle.
3. Place Validation Gates. Require a deterministic schema or format check before any output is accepted or escalated. State whether a failed gate retries the same model, escalates, or terminates. Flag `UNVALIDATED_ESCALATION` when raw output is escalated without a validation gate.
4. Cap Retries, Depth, and Provider Errors. Give each model an explicit numeric max attempts value, give the cascade a total attempts or depth cap, and add a circuit breaker for repeated provider errors such as 429 and 5xx bursts. Flag `UNBOUNDED_RETRY` or `UNBOUNDED_CASCADE`.
5. Enforce Budget Ceilings. Compute worst-case spend across all attempts, including resent failed prompts, and compare it with the per-request ceiling using an early stop. Flag `COST_BLOWUP` when the worst case exceeds the ceiling and `PROMPT_AMPLIFICATION` when retries resend growing transcripts.
6. Define Predictable Degradation. Specify terminal behavior when every step fails: a typed error to the caller, a partial result with an explicit status flag, or a queued retry. Never return unvalidated fallback text as primary-quality success (`SILENT_DEGRADE`).
7. Emit the Cascade Spec and Simulation Receipt. Publish the step table with trigger, gate, attempts, and ceiling; include at least one worked example of a failure path with attempt count and estimated cost; mark missing prices or limits `[UNRESOLVED]`.

## Failure Modes / Anti-Patterns

- Unlimited retries or fallback depth with no numeric caps: `UNBOUNDED_RETRY`, `UNBOUNDED_CASCADE`.
- Raw unvalidated output handed to a stronger model: `UNVALIDATED_ESCALATION`.
- An escalation path that can route back to an earlier, cheaper step with no guaranteed final step: `LOOP_RISK`.
- Worst-case spend above the ceiling, or retries that resend the full failed transcript: `COST_BLOWUP`, `PROMPT_AMPLIFICATION`.
- Fallback output returned with a success status and no flag: `SILENT_DEGRADE`.
- Invented prices, token counts, or model capabilities; `TBD` / `TODO` / `FIXME` text left in a spec presented for sign-off.
- No circuit breaker, so a provider outage consumes every attempt in every step.

## Worked Example

Task: extract invoice JSON. Small model: $0.15 per million input tokens, $0.60 per million output tokens, 8s timeout. Large model: $2.50 per million input, $10 per million output, 20s timeout. Prompt 1,500 input tokens, 300 output tokens, per-request ceiling $0.05.

Error classification: schema violations are escalation-worthy after retries, timeouts and 503 responses are retryable, malformed requests are terminal.

Step table: step 1 small model, 8s timeout, max attempts 2, JSON schema validation gate, escalate on the second schema failure. Step 2 large model, 20s timeout, max attempts 1, same gate, terminal on failure. Monotonic order: no return to an earlier step. Total cascade attempts 3. Circuit breaker trips after 3 consecutive provider 503 responses.

Cost: one small attempt = (1,500 x $0.15 + 300 x $0.60) / 1,000,000 = $0.000405; two attempts = $0.00081; one large attempt = (1,500 x $2.50 + 300 x $10) / 1,000,000 = $0.00675. Worst-case cost = $0.00756, under the $0.05 ceiling, status SAFE.

Terminal degradation: typed error to the caller when both steps fail; prior error context is summarized rather than resent to avoid prompt amplification.

Fixture check: `fixtures/cascade-good.md` yields `RESULT: PASS` and exit code 0. `fixtures/cascade-bad.md` (no numeric attempt cap, no circuit breaker, no cost ceiling, no monotonic rule, unresolved placeholders) yields `RESULT: FAIL` including `missing-retry-cap`, `missing-circuit-breaker`, `missing-cost-ceiling`, `missing-monotonic-order`, and `placeholder`, exit code 1.

## Output Contract

- Task Contract and error classification: retryable, escalation-worthy, terminal.
- Cascade step table: step number, model tier, timeout, max attempts, validation gate, escalation trigger.
- Retry cap, total cascade attempt or depth cap, and circuit-breaker rule with numeric thresholds.
- Worst-case cost ceiling in currency plus at least one worked example with attempt count.
- Terminal degradation behavior and one status tag per material claim: `SAFE`, `AT_RISK`, or `[UNRESOLVED]`.

## Verification Before Finishing

- Run `python scripts/audit_cascade_spec.py <spec.md> --format text --dry-run` on the draft and confirm exit code 0: task contract, error classes, cascade steps, validation gate, numeric attempt cap, depth cap, circuit breaker, cost ceiling with a currency figure, monotonic order, worked example, terminal degradation, and a status tag are all present, with no unresolved placeholders.
- Re-run with `--format json` for a machine-readable blocker list.
- Confirm every path cited here exists on disk: `scripts/audit_cascade_spec.py`, `references/cascade-design-rubric.md`, `fixtures/cascade-good.md`, `fixtures/cascade-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate when retries or cascade depth lack hard numeric caps (`UNBOUNDED_RETRY`, `UNBOUNDED_CASCADE`), when raw output would escalate without a validation gate (`UNVALIDATED_ESCALATION`), when the escalation path can loop (`LOOP_RISK`), or when fallback output would be returned as unvalidated success (`SILENT_DEGRADE`). Emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>` and do not sign off the cascade.

Do not invent prices, token counts, timeouts, or model capabilities. Mark every unsupplied number `[UNRESOLVED]` and name the exact input the owner must provide.

### Degraded-Mode Fallback

- Missing prices or token counts: design the structure, caps, gates, and degradation behavior, and mark the cost ceiling and any SAFE verdict `[UNRESOLVED]`.
- Missing output schema: require an explicit acceptance check before escalation and mark schema validation `[UNRESOLVED]`.
- Unknown provider rate-limit policy: propose a conservative circuit breaker threshold and mark the assumption `[UNRESOLVED]`.
- After context compaction or session resume: re-anchor with `read_target` on the active draft and saved deliverable, then confirm state before changing any finding.