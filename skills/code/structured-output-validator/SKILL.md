---
name: structured-output-validator
description: Design and audit typed extraction contracts for model output — schema with required/optional/nullable semantics, strict parse and reject boundary, validation rules, bounded repair, retry exhaustion, and downstream safe use. Use when model output must become a validated typed object consumed by code or a workflow. Do not use for building a model evaluation suite, prompt-quality benchmarking, model fine-tuning, or drafting the extraction prompts themselves.
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Structured Output Validator

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_structured_output.py` deterministic verifier, `references/structured-output-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- Target typed fields, required and optional semantics, enums, ranges, formats, and cross-field business rules.
- Raw model output samples and the downstream consumer contract that will read the values.
- Allowed repair budget, parse strictness, payload size ceiling, logging, quarantine, and human-review path.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_structured_output.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the contract, state machine, downstream boundary, evidence, and next actions.

## Execution Protocol

1. Define the typed schema: field names, types, required/optional/nullable flags, closed enum sets, numeric ranges, date and decimal formats, and cross-field rules such as line-item sum against total and currency agreement.
2. Give "unknown" first-class standing. `null` plus a `reason_code` (not_present, unreadable, ambiguous) is distinct from a valid zero, empty string, empty list, or false. Record the normalization rule for locale decimals, or reject them.
3. Set one strict parse boundary: strict JSON only, reject malformed input, wrong scalar types, oversized payloads, and unknown extra fields; accept extras only through a named allowlist. Model output is data, never code.
4. Validate schema and business rules separately from parsing, producing a field-level error list that names the failing constraint and the offending value path.
5. Design bounded repair: send the validator errors and schema version with each attempt, cap attempts numerically and cap cost or tokens, and never relax the schema or demote a field to optional to force a pass.
6. Define retry exhaustion: emit a typed failure carrying reason and attempt count, quarantine raw output, redact secrets in logs, emit nothing partial downstream, and route the item to human review.
7. Define downstream safe use: only validated typed objects cross the boundary, consumers read named allowlisted fields, check null/unknown explicitly, and fail closed on version mismatch, missing required fields, or a null actionable amount. Attach `schema_version`, source id, timestamp, attempt count, and an idempotency key.
8. Re-read the full contract and run the verifier until no blocker remains; state explicitly when a field, enum, or rule is still undecided rather than shipping a placeholder.

## Failure Modes / Anti-Patterns

- Coercing a missing or unreadable value to `0`, `""`, or `[]` so the pipeline stays green; it destroys the difference between absent evidence and a real value.
- Unbounded "retry until it parses", or repair prompts that delete the constraint the model keeps failing.
- Relaxing the schema, or making a field optional, to make one sample pass.
- Lenient parsing, silent merging of unknown extra fields, or truncating oversized payloads instead of rejecting them.
- Emitting partial typed records after exhaustion, or reporting success while validation failed.
- Handing raw model JSON to a downstream consumer, or letting it branch on a nullable field without a null check.
- Leaving `TBD`, `TODO`, or `FIXME` in a contract presented as final; saving a deliverable spec with a UTF-8 BOM.

## Worked Example

Raw brief: "Extract invoice fields from supplier PDFs; billing will charge from them."

Contract excerpt: `invoice_extraction_v1` with required `vendor_name`, `invoice_date`, `total` (decimal >= 0), `currency` (enum USD/EUR/GBP), optional `line_items`, nullable `po_number`. Unreadable or absent values become `null` with `reason_code`; `null` total is non-actionable and never treated as payable. Strict parse rejects malformed JSON, wrong types, extra fields outside the allowlist, and payloads over 64 KB. Validation adds cross-field sum (`line_items` total == `total` within 0.01), currency agreement, and no future `invoice_date`. Repair is capped at 2 attempts and 4000 completion tokens, carrying validator errors. Exhaustion emits a typed failure with reason and attempt count, quarantines the raw output, and routes to human review. Downstream receives only the validated object, checks null explicitly, and fails closed on version mismatch; each object carries `schema_version`, source id, timestamp, and an idempotency key.

Fixture check: given `fixtures/structured-output-contract-good.md` the verifier emits `RESULT: PASS`, exit 0. Given `fixtures/structured-output-contract-bad.md` (no typed schema, lenient parse, "retry until it parses", missing values filled with 0, extra fields merged, unresolved TODO, no downstream contract) it emits `RESULT: FAIL` with `missing-typed-schema`, `missing-unknown-handling`, `missing-parse-boundary`, `missing-validation-rules`, `missing-bounded-repair`, `missing-retry-exhaustion`, `missing-downstream-contract`, `zero-coercion-of-missing`, `unbounded-retry-policy`, and `unresolved-placeholder` blockers, exit 1.

## Output Contract

- Typed schema with required/optional/nullable flags, enums, ranges, formats, and cross-field rules.
- Unknown-handling rules: `null` plus reason codes, with the explicit non-actionable status of each.
- Parse and reject boundary: strictness, payload ceiling, extra-field policy, and the no-dynamic-evaluation rule.
- Bounded repair and exhaustion state machine with numeric attempt and cost caps, quarantine, and human review.
- Downstream contract: allowlisted typed fields, null checks, `schema_version`, metadata, idempotency, and fail-closed behavior.
- Severity-tagged findings from the verifier with evidence and next actions.

## Verification Before Finishing

- Run `python scripts/audit_structured_output.py <contract.md> --format text --dry-run` on the draft contract and confirm exit code 0: typed schema, unknown handling, parse/reject boundary, validation rules, bounded repair, exhaustion path, and downstream contract all present, no zero-coercion, no unbounded retry, no dynamic evaluation, no unresolved placeholder, no UTF-8 BOM.
- Re-run with `--format json` for the machine-readable finding list and confirm `blockers` is 0.
- Confirm every path cited here exists on disk: `scripts/audit_structured_output.py`, `references/structured-output-rubric.md`, `fixtures/structured-output-contract-good.md`, `fixtures/structured-output-contract-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.
- Confirm the good fixture exits 0 and the bad fixture exits 1; a verifier that passes both is broken.

## Stop / Escalate / Degraded Mode

STOP and escalate if the downstream consumer or the business meaning of a field is unknown, if an actionable field can be silently null, or if the only way to pass validation is to weaken the schema. Decline requests to make extraction "always succeed", to coerce unknowns to defaults, or to evaluate model output as code, and offer the contract audit instead.

If the schema is still unsettled, ship a minimal versioned schema with explicit unknown fields and a `schema_version`, and label accuracy unmeasured.

**Degraded mode:** if raw samples or telemetry are unavailable, publish the static contract with every unmeasured claim marked pending evidence; if the repair budget cannot be estimated, state the cap as a required input rather than inventing a number. After lost context, re-read the contract and its `schema_version` before continuing.

## Gotchas

- `Optional[X]` in a schema is not the same as "unknown": a nullable field still needs a stated downstream rule.
- A green pipeline proves parsing succeeded, not that the extracted value is right; per-field failure metrics are where the signal lives.
