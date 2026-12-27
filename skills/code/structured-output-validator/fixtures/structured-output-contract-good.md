# Invoice Extraction Contract v1

## Schema

Typed schema `invoice_extraction_v1` with named fields, types, and required/optional/nullable semantics:

- `vendor_name` — string, required, min length 1.
- `invoice_date` — ISO-8601 date string, required.
- `total` — decimal string, required, greater than or equal to 0.
- `currency` — enum {USD, EUR, GBP}, required.
- `line_items` — array of `{description: string, amount: decimal}`, optional.
- `po_number` — string, optional, nullable.

## Unknown handling

A missing or unreadable field is emitted as `null` together with a `reason_code` from {not_present, unreadable, ambiguous}. A `null` total is explicitly non-actionable: zero is only recorded when the document literally states 0.00. Unreadable locality decimals ("1.234,56") map to `null` plus `reason_code: ambiguous`, never to a best-effort guess.

## Parse and reject boundary

Model text is parsed with a single strict JSON parser behind `parse_strict`. Malformed JSON, wrong scalar types, and payloads larger than 64 KB are rejected before any validation. Unknown extra fields are rejected; an explicit allowlist of the fields above is the only accepted key set. Model output is data only, never executed.

## Validation rules

Validation applies a schema check plus business rules: cross-field sum of `line_items[].amount` must equal `total` within 0.01, currency must agree across line items, `invoice_date` must not be in the future, and the `currency` enum is a closed set. Validation failures produce a field-level error list.

## Bounded repair

Repair is capped at a maximum of 2 attempts and one cost budget of 4000 completion tokens per document. Each repair request carries the validator error list and the schema version. The schema is never relaxed and no field is made optional to force a pass.

## Retry exhaustion

After exhaustion of the repair budget the pipeline emits a typed failure record carrying `reason`, `attempt_count`, and a safe reference to quarantined raw output. Nothing partial is emitted to downstream consumers; the document is routed to a human review queue and failures are logged with secrets redacted.

## Downstream safe use

Only the validated typed object crosses the boundary. Consumers read named fields from the allowlist, check null and unknown explicitly, and fail closed on schema mismatch, a missing required field, or a null actionable amount. Every object carries `schema_version` (`invoice_extraction_v1`), source document id, extraction timestamp, attempt count, and an idempotency key derived from the source document so duplicate deliveries collapse instead of double-booking.

## Idempotency and versioning

The idempotency key is the source document id plus schema_version; replays are no-ops. A schema change bumps schema_version and consumers reject unknown versions rather than reinterpreting fields.
