# Cascade Spec: Invoice Field Extraction

## Task Contract

Task: extract invoice fields as JSON. Output schema: invoice_number, issue_date, currency, line_items, total. Acceptance check: JSON Schema validation with zero missing required fields. Quality floor: no schema violation may reach the caller.

Error classification: timeouts and transient 429 or 503 responses are retryable; schema violations after retries and low-confidence outputs are escalation-worthy; malformed requests and policy refusals are terminal.

## Cascade Steps

| Step | Model tier | Timeout | Max attempts | Validation gate | Escalation trigger |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | small | 8s | max attempts 2 | JSON schema validation gate | second schema failure |
| 2 | large | 20s | max attempts 1 | JSON schema validation gate | terminal on failure |

Total cascade attempts: 3, with a cascade depth cap of 2 steps. Monotonic one-way order: no return to an earlier step.

## Circuit Breaker

Circuit breaker trips after 3 consecutive provider 503 responses or rate-limit errors across any step, opens for 60s, then retries with capped backoff.

## Budget Ceiling

Per-request cost ceiling: $0.05. Prices: small model $0.15 per million input tokens and $0.60 per million output tokens; large model $2.50 per million input and $10 per million output. Prompt 1,500 input tokens, 300 output tokens.

Worked example: one small attempt = (1,500 x $0.15 + 300 x $0.60) / 1,000,000 = $0.000405; two attempts = $0.00081; one large attempt = $0.00675. Worst-case cost = $0.00756, below the $0.05 ceiling.

## Degradation

When both steps fail, return a typed error to the caller with the last validation reason; a partial result is returned only with an explicit partial-result status flag. Prior error context is summarized, never resent, so retries cannot amplify the prompt.

Status: SAFE for the supplied prices; empirical output quality remains unmeasured.