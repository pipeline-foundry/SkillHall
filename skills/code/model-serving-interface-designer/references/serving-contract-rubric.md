# Serving Contract Rubric

Severity scale: **BLOCKER** (contract is unusable or breaks clients), **WARN** (ships but will hurt), **INFO** (note).

## Required Sections

| Check | Severity | Passing evidence |
| --- | --- | --- |
| Contract version identifier | BLOCKER | `contract_version` field or explicit `vN` path |
| Request schema with field types | BLOCKER | field table with required/optional and units |
| Response schema | BLOCKER | field table including per-item shape |
| Structured error contract | BLOCKER | code + status + retryable per error |
| Request correlation | BLOCKER | `request_id` echoed on success and failure |
| Preprocessing boundary | BLOCKER | names who transforms what, before/after model |
| Deadline layers | BLOCKER | client, gateway, queue, model numbers stated |
| Compatibility policy | BLOCKER | additive rule plus deprecation window |

## Compatibility Failures

- Field renamed or response re-wrapped on the same endpoint with no version bump: BLOCKER.
- Version bumped but old payload not supported and no adapter: BLOCKER.
- Optional field added with a default that changes scoring semantics: WARN.
- Unknown-field rejection added inside an existing version: WARN.

## Error Semantics Failures

- Plain-text or opaque 500 with no code or retryable flag: BLOCKER.
- One error vocabulary for validation, throttle, timeout, and model failure: WARN.
- Retryable flag set on validation errors, causing client retry storms: WARN.
- Model error text passed through with internal paths or weights: BLOCKER.

## Batching and Deadline Failures

- Batch window plus queue plus model exceeds the client deadline: BLOCKER.
- One failed item fails the whole batch with no per-item error: WARN.
- Whole-batch retry with no idempotency key: BLOCKER.
- Response order not guaranteed and not documented: WARN.

## Anti-Patterns

- Payload-shape detection on a single endpoint instead of explicit version routing.
- Batching enabled by default for a single-item caller.
- Timeouts documented only as "generous".
- Contract tests that only exercise the happy path.

## Edge Cases

- Batch of size 1 must behave exactly like the unbatched contract.
- Duplicate client id inside one batch must be rejected or deduplicated, never silently overwritten.
- Client abandons request after the client deadline; server must still cancel queued work.
- Partial batch success when the client deadline expires mid-batch.
- Empty `items[]` must be a validation error, not a success with empty `results[]`.

## Review Order

1. Version and compatibility, because everything else is scoped by it.
2. Request/response schema and preprocessing boundary.
3. Error table and request correlation.
4. Deadline arithmetic.
5. Batching and partial failure.
6. Contract-test coverage.

## Placeholders

Any `TBD`, `TODO`, `FIXME`, or `XXX` inside a contract section is a BLOCKER: an unresolved decision presented as a specification.