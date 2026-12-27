# Structured Output Contract Rubric

Appendix for `structured-output-validator`. Apply every BLOCKER gate before a
contract is handed to code. Severities: BLOCKER (contract unusable, fail closed),
WARN (fix before production), INFO (track).

## 1. Typed Schema

- Every field declares a name, a type, and a required/optional/nullable flag; no free-form `object` blobs standing in for a contract.
- Enums are closed sets. Ranges and formats (decimal, date, ISO-4217 currency) are stated numerically, not described in prose.
- Cross-field rules are explicit: line-item sum against total, currency agreement, date ordering, mutually exclusive branches.
- Anti-pattern: "return a JSON object with the invoice details" — unnamed, untyped, unverifiable.
- BLOCKER: schema, or required/optional/nullable semantics, absent.

## 2. Unknown and Missing Handling

- "Unknown" is a first-class value distinct from a valid zero, empty string, empty list, or false.
- Every nullable field states what downstream must do when it is null; unreadable source text maps to unknown, never to an invented value.
- Anti-pattern: defaulting a missing amount to `0`, a missing name to `""`, or filling absent lists with `[]` so the pipeline stays green.
- BLOCKER: no unknown/null semantics stated, or a documented coercion of missing values to zero or empty.

## 3. Parse and Reject Boundary

- One strict parse step with a rejecting parser; malformed JSON, wrong scalar types, unknown extra fields, and oversized payloads rejected before any validation.
- Extra-field policy is explicit: reject, or strip through a named allowlist. Never silently merge.
- Model output is data, never code: no dynamic evaluation at any stage.
- BLOCKER: no strict parse/reject boundary, or dynamic evaluation of model output.

## 4. Bounded Repair

- Repair request carries the validator errors and the schema; attempts are capped with a numeric budget and a cost/token ceiling.
- The schema is never relaxed, and no field is made optional, to make a sample pass.
- Anti-pattern: "retry until it parses", "raise the retry limit until success", or repair prompts that remove the failing constraint.
- BLOCKER: no bounded repair budget.

## 5. Retry Exhaustion

- After the final attempt the system emits a typed failure carrying reason and attempt count; it does not emit partial typed records.
- Raw output is quarantined, logs are redacted of secrets and personal data, and the item enters a human review queue.
- BLOCKER: no exhaustion path (silent success, unbounded retry, or crash).

## 6. Downstream Safe Use

- Only validated typed objects cross the boundary; consumers read named fields from an allowlist and check null/unknown explicitly.
- Objects carry `schema_version`, extraction metadata (source id, timestamp, attempt count), and an idempotency key so replays do not duplicate writes.
- Consumers fail closed on version mismatch, missing required field, or unknown state in an actionable position.
- BLOCKER: no downstream contract, or raw model payload handed to a consumer.

## 7. Severity Table

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing schema semantics, unknown handling, parse/reject boundary, bounded repair, exhaustion path, or downstream contract; dynamic evaluation of output; placeholder left in the spec | Reject the contract; fail closed |
| WARN | No `schema_version`, no idempotency key, no payload size cap, no redacted logging, repair budget present but unnumbered | Fix before production |
| INFO | Per-field failure metrics unspecified, aliasing/synonym rules undocumented | Track to closure |

## 8. Textual Integrity

- Deliverable specs are UTF-8 without BOM. A byte-order mark breaks downstream parsers and diff tooling.
- `TBD`, `TODO`, and `FIXME` are unresolved decisions, not deliverables; any occurrence fails the gate.
- Anti-pattern: a "final" contract whose enum list says `TBD` pending product input.

## 9. Edge Cases

- Field readable but ambiguous ("0.00" vs "unknown") → unknown, with a confidence note; never silently choose.
- Model returns valid JSON of the wrong shape → reject at validation, not at repair.
- Nested objects that fail one inner field → fail the whole object; no partial writes.
- Locale decimal separators ("1.234,56") → explicit normalization rule or rejection; never best-effort guessing.
- Duplicate deliveries for one source document → idempotency key collapses them.
- Schema evolves mid-stream → bump `schema_version`; consumers fail closed rather than reinterpret.
