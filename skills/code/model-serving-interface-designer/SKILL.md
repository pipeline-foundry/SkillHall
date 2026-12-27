---
name: model-serving-interface-designer
description: "Designs a versioned request and response contract for a model-serving interface, including preprocessing boundaries, batching, deadline layers, error semantics, and client compatibility. Use when specifying a new inference endpoint or changing an existing one. Do not use for training-serving feature parity audits, model quality evaluation, or internal model architecture design."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Model Serving Interface Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_serving_contract.py` deterministic verifier, `references/serving-contract-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Specify an implementable, versioned serving contract that preserves client compatibility and makes failure behavior explicit.

## Inputs Expected

- Model input/output schema plus the preprocessing and postprocessing the server owns.
- Representative current client payloads and compatibility constraints.
- Latency and throughput targets, including batch size, batch window, and client deadline.
- Error, retry, and idempotency requirements from the calling systems.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_serving_contract.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the versioned schema, batching and deadline semantics, error table, and migration plan with evidence.

## Execution Protocol

1. Define request fields with types, required/optional status, units, and pre/postprocessing ownership; keep client payload and model-ready data separated by one explicit transformation boundary.
2. Assign a contract version and compatibility policy: additive optional fields within a version, breaking changes require a new version or endpoint, deprecation window stated.
3. Specify batching semantics: client-supplied or server-side, maximum batch size and window, per-item failure isolation, ordering guarantee, and the partial-success response shape.
4. Set deadline layers for client, gateway, queue, and model; define server-side deadlines that expire queued work before the client gives up, plus cancellation and retry safety.
5. Define a structured error contract with code, status, retryable flag, stable message, and request ID; separate validation, throttle, timeout, overload, and model failures.
6. Verify compatibility against representative old payloads, publish the migration steps, and add contract tests for optional fields, old clients, partial batches, and timeout retries.

## Failure Modes / Anti-Patterns

- Renaming or restwrapping response fields on the same endpoint with no version bump.
- Plain-text or opaque 500 responses with no code, retryable flag, or request ID.
- Preprocessing described as implicit, so training and serving diverge silently.
- Batch semantics with no per-item error isolation, making one bad item fail 32 good ones.
- Client deadline shorter than the worst-case server path, with no server-side deadline.
- Retrying a whole batch without an idempotency key.
- Leaving `TBD`/`TODO` placeholders in a contract presented as ready.

## Worked Example

Raw brief: "We are adding batching to `/predict`. Existing clients send `{text}` and read `{label, score}`. Server preprocessing lowercases and truncates to 256 tokens. Max batch 32, batch window 50ms, client timeout 2s."

Contract excerpt: Keep `/predict` for v1 clients. Define `contract_version: v2` as an additive contract whose request accepts `items[]` with a client-supplied id and `text`, plus an optional `batch_hint`; the server owns lowercasing and 256-token truncation and documents it as the transformation boundary. Response returns `results[]` in input order with per-item `ok` or `error`, plus `contract_version` and `request_id`. Enforce 32 items and a 50ms window while honoring the 2s client deadline and a server deadline of 1.8s. Retry only retryable errors and only when the request carries an idempotency key; retry failed items only.

Fixture check: given `fixtures/serving-contract-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/serving-contract-bad.md` (no version, unversioned rename, plain-text 500s, no request ID) it emits `RESULT: FAIL` with `missing-contract-version`, `unversioned-breaking-change`, `missing-request-correlation`, and `plaintext-error-response`, exit code 1.

## Output Contract

- Versioned request and response schema with the preprocessing boundary named.
- Batching semantics with partial-failure response shape and ordering guarantee.
- Structured error table with retryability and request correlation.
- Deadline layers and retry/idempotency rules.
- Compatibility policy, migration steps, and contract-test coverage list.

## Verification Before Finishing

- Run `python scripts/audit_serving_contract.py <contract.md> --format text --dry-run` and confirm exit code 0.
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every cited path exists: `scripts/audit_serving_contract.py`, `references/serving-contract-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/serving-contract-good.md`, `fixtures/serving-contract-bad.md`.

## Stop / Escalate and Degraded Mode

STOP and escalate when current client payloads cannot be enumerated and no compatibility gate is accepted, when latency targets are absent so batching cannot be sized, or when the model input schema itself is unknown. Decline requests to publish an unversioned breaking change.

**Degraded mode:** if current clients cannot be enumerated, place the new contract behind a new endpoint and require a shadow comparison before cutover; if batching support is unknown, specify the single-item path first and make batching opt-in; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied brief and current decisions before continuing.

## Gotchas

- A response envelope change (`{score}` to `{data:{score}}`) is a breaking change even though no field was renamed.
- A batch window that helps throughput can push the worst-case path past the client deadline; compute the sum before promising both.