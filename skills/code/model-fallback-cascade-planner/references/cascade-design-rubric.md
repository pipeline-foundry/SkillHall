# Model Fallback Cascade Rubric

## Table of Contents

- [1. Task Contract and Error Classes](#1-task-contract-and-error-classes)
- [2. Cascade Step Design](#2-cascade-step-design)
- [3. Gates, Caps, and Budget](#3-gates-caps-and-budget)
- [4. Degradation Rules](#4-degradation-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Task Contract and Error Classes

- The spec names the task type, the output schema or acceptance check, and the quality floor below which output is unacceptable.
- Every observed failure is classified: retryable (timeout, transient 429 or 503), escalation-worthy (schema violation after retries, refusal, low confidence), terminal (invalid request, policy refusal).
- Escalation-worthy and terminal classes are written explicitly; a spec that treats every error identically fails.
- Concrete failure mode: schema violations retried on the same cheap model forever because no class was ever defined.

## 2. Cascade Step Design

- One primary step plus a bounded fallback set, ordered one-way from cheapest or fastest to strongest.
- Per step the spec records model tier, timeout, max attempts, validation gate, and escalation trigger.
- Monotonic order is asserted: no return to an earlier step, with a guaranteed terminal step at the end of the chain.
- Concrete failure mode: a step rule that routes back to the cheaper model after the stronger one fails, creating an unbounded cycle.

## 3. Gates, Caps, and Budget

- A deterministic schema or format gate sits between model output and acceptance or escalation; each failed gate states retry, escalate, or terminate.
- Numeric caps exist per model (max attempts), for the whole cascade (total attempts or depth), and for repeated provider errors (circuit breaker threshold).
- Worst-case spend across all attempts, including resent failed prompts, is computed in currency and compared with the per-request ceiling; early stop is defined.
- Concrete failure mode: retries append the full failed transcript, so each attempt grows and the ceiling is breached before the cap is reached.

## 4. Degradation Rules

- Terminal behavior is explicit when every step fails: typed error to the caller, partial result with an explicit status flag, or queued retry.
- Fallback output is never returned with a success status and no flag; every delivered result carries SAFE, AT_RISK, or [UNRESOLVED].
- Unsupplied prices, token counts, timeouts, or limits are marked [UNRESOLVED] with the required owner input named.
- Concrete failure mode: last raw text returned with HTTP 200 and no status, presenting unvalidated output as primary-quality success.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No numeric retry cap, no cascade depth cap, no validation gate before escalation, no cost ceiling, no terminal degradation, or a fallback path that can loop | Reject the spec; do not ship |
| WARN | Circuit breaker threshold stated without a window, ceiling computed without resent-prompt overhead, simulation missing an attempt count | Fix before sign-off |
| INFO | Model tiers named without ordering rationale, ceiling recorded without a review owner | Track to closure |

## 6. Edge Cases

- Provider 503 burst across all steps: the breaker must trip before every attempt in every step is consumed.
- Single-model cascade: still requires an attempt cap, a gate, a ceiling, and terminal behavior; the depth cap is trivially met.
- Unknown provider pricing: keep the structure, mark the cost ceiling and any SAFE verdict [UNRESOLVED].
- Streaming or long-timeout models: timeout plus retry cap must still bound the wall-clock budget.
- Retry after partial output: require the gate to reject partial structures rather than escalating them.
- Lost session context: re-read the draft and current decisions before changing any finding.