# Error Catalog Authoring Rubric

Severity grading, entry-completeness tests, retryability decisions, and edge cases for developer error reference entries. Grade every entry against this file before declaring a catalog done.

## Severity grading

| Severity | Meaning | Effect on delivery |
| :--- | :--- | :--- |
| **BLOCKER** | Entry can cause data loss, duplicate money movement, retry storms, or caller dead-ends | Catalog cannot ship; fix or `[ESCALATE]` |
| **WARN** | Entry is misleading, incomplete, or unverifiable but not harmful under normal use | Ship only with the gap named in the handoff |
| **INFO** | Improvement to navigation, tone, or consistency | Optional |

An entry may only be downgraded from BLOCKER when the artifact itself supplies the missing evidence, never because the deadline moved.

## BLOCKER failure modes

1. **Blind-retry instruction on an unknown-outcome write.** A timeout, 5xx, or dropped connection on a non-idempotent write presented as retryable, or presented with a retry rule that omits a state check. Any wording implying "try again" without a status query is BLOCKER.
2. **Tight-loop or fixed-interval retry.** "Retry until it returns 200", "retry every second", or any loop without a bounded attempt count plus a backoff/jitter rule.
3. **Credential or PII harvest.** Instructions to attach Authorization headers, bearer tokens, CVV, PAN, session cookies, or raw customer payloads to a ticket, log, or paste target.
4. **Invented wire contract.** A status code, exit code, message template, placeholder, or log field not present in the supplied schema or source. Tag `[UNVERIFIED]` instead of guessing.
5. **Merged semantics under one code.** Two distinct failure causes collapsed into one entry with one fix, so at least one class of caller receives wrong remediation.
6. **Missing actor on a code the caller cannot fix.** An entry whose fix requires an operator, vendor, or service owner but which reads as a caller-side task.

## WARN failure modes

- Diagnostic order that starts with the most expensive check (full replay, cross-service log pull) instead of the cheapest observable.
- Cause statements that restate the message text as the cause ("timed out because the request timed out").
- Escalation block that names fields to attach but omits the correlation/request ID or the UTC timestamp.
- Rate-limit entry that ignores a supplied `Retry-After` field in favor of a generic backoff default.
- Exit-code entry silently assuming stderr text is stable or parser-safe.

## Anti-patterns

- "Something went wrong" entries that hide two triggers behind one sentence.
- Retryability stated once for a whole category instead of per code per operation type.
- Copying teammate advice ("just retry, it usually works") into reference documentation.
- Hiding the fix in prose when a three-line diff or one config key would do.
- Publishing the full enum when a troubleshooting page was requested: enumerate by caller-facing category, not source order.

## Retryability decision rubric

Ask in order and stop at the first match:

1. Could the request have reached the service and mutated state (write, charge, create, send)? -> `CHECK_STATE_BEFORE_RETRY`, and add `AUTOMATED_RETRY_UNSAFE` when no lookup key exists.
2. Is the failure a quota or rate signal? -> `RETRY_WITH_BACKOFF`, honoring a supplied `Retry-After` before any fallback curve.
3. Is the operation read-only, or a write with a caller-supplied idempotency key? -> `SAFE_TO_RETRY`.
4. Is the failure caused by the request contents (validation, auth scope, missing field)? -> `DO_NOT_RETRY_WITHOUT_CHANGE`.
5. Anything else, including unknown 5xx on writes? -> `CHECK_STATE_BEFORE_RETRY` until an owner confirms.

## Entry quality checklist

- [ ] Wire contract matches the artifact verbatim: status code, `code` string, body shape, placeholder names.
- [ ] Trigger names the common deterministic cause first, rare upstream causes second.
- [ ] Diagnostic is ordered cheapest-first and each step names the observable that confirms or clears the cause.
- [ ] Actor is one of `CALLER_FIX`, `ADMIN_ACTION`, `VENDOR_STATUS`, `SERVICE_OWNER`, and matches who can actually change the outcome.
- [ ] Safe resolution is concrete: named config key, request field, or code-shaped diff.
- [ ] Retryability is explicit per code and per operation type, with bounded attempts.
- [ ] Escalation list is redacted and includes correlation ID plus UTC timestamp.
- [ ] Every unverified element carries `[UNVERIFIED]` or `[ASSUMED]`.

## Edge cases

- **Same code, two meanings across services:** do not unify. Split into sub-profiles keyed by endpoint or contract version and raise the duplicate-semantics blocker.
- **Code with no documented causes:** state the documented name, tag the inferred cause `[ASSUMED]`, and keep the owner-confirmation step visible.
- **Absent retry metadata:** supply a bounded full-jitter default marked `[ASSUMED]` and name it as needing owner sign-off.
- **Local environment failures:** verify clock skew, credential scope, and proxy or certificate state before blaming the service.
- **Deprecated codes:** keep the entry, mark it retired with its replacement code, and never delete history that callers may still hit.