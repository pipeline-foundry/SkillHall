# Tool Schema Rubric

## Table of Contents

- [1. Caller Ambiguity Rules](#1-caller-ambiguity-rules)
- [2. Units, Timezones, and Null Semantics](#2-units-timezones-and-null-semantics)
- [3. Mutation Safety and Bounds](#3-mutation-safety-and-bounds)
- [4. Severity Classes](#4-severity-classes)
- [5. Anti-Patterns](#5-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Caller Ambiguity Rules

A tool schema is read by a model that cannot ask the author a follow-up question at call time. Every ambiguity becomes a runtime defect.

- Every tool names itself with a stable identifier and carries a description long enough to separate it from sibling tools (minimum twenty characters; one sentence of intent, not a label).
- Every parameter declares a JSON type. An untyped parameter forces the caller to guess between string, number, and enum, which is the most common source of malformed calls.
- Every parameter carries its own description. A parameter with no description is invisible to the caller; it will be omitted or filled with a plausible but wrong value.
- Required lists must name real properties exactly once. A required entry that does not exist in `properties` is dead weight, and duplicates signal an edited-by-hand schema that was never validated.

## 2. Units, Timezones, and Null Semantics

- Numeric parameters state their unit in the description: `cents` versus `dollars`, `ms` versus `seconds`, `count` versus `ratio`. A bare number is ambiguous and causes silent 100x errors.
- Date and time parameters state the timezone or wire format, for example ISO 8601 in UTC or epoch seconds. "When to run" without a timezone produces a call that is correct for one caller and wrong for every other.
- Optional parameters state what omission means. If omission falls back to a default, declare it with `default`. If omission leaves the field untouched, say so. If the field also accepts `null`, say what `null` does, because `null` and omitted are frequently different operations (clear versus leave alone).
- Enumerations must be non-empty closed lists. A "mode" parameter whose enum is empty, missing, or open-ended pushes the decision to the caller with no validation.

## 3. Mutation Safety and Bounds

- A mutating tool (delete, write, update, charge, deploy, send, rotate) exposes a `dry_run`, `preview`, or `confirm` parameter, or declares the annotation that makes its risk explicit. Without that handle, a test call is indistinguishable from a production call.
- Bound-bearing parameters (`limit`, `page_size`, `timeout`, `max_results`, `retries`, `count`) declare a `maximum`. An unbounded page size is an outage waiting for a large enough table.
- Arrays declare an `items` schema; an untyped array is a smuggling channel for arbitrary payloads.
- Object parameters declare their properties; an object with no properties accepts anything and verifies nothing.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing tool name, description, or parameters object; parameter without a type; required entry that names no property; mutating tool with no dry-run or confirmation path | Fail the schema; do not ship it to an automated caller |
| WARN | Parameter description present but vague; description under twenty characters; enum described only by its values; object parameter with no `additionalProperties` policy | Resolve before consumer rollout |
| INFO | Missing `examples`; missing `title`; annotation set incomplete | Track; not gating |

## 5. Anti-Patterns

- Units encoded in the parameter name only (`amount_cents`) while the description says "amount to refund" — the name helps humans, the description is what the caller reads.
- A boolean `force` flag instead of `dry_run`. `force` communicates urgency, not reversibility.
- Reusing one "options" object parameter to avoid writing individual fields; the caller then invents keys that the server silently ignores.
- Timezone stated as "local time" without naming whose local time.
- Enum copied from the database column with values like `0`/`1` and no description mapping.
- Placeholders (`TBD`, `TODO`, `FIXME`, `XXX`) left in a schema that is already published.

## 6. Edge Cases

- Union types such as `["string", "null"]` are legal but require an explicit statement of what `null` means; the verifier blocks the combination without that statement.
- A required parameter with a `default` is contradictory; treat the default as advisory and remove one of the two.
- Nested objects one level deep are acceptable; deeper nesting should be a typed reference so the caller can resolve the contract independently.
- Schemas published in a non-UTF-8 encoding with a byte-order mark fail on strict parsers; write UTF-8 without BOM.
- A schema in `fixtures/tool-schema-bad.json` style (no description, no type on the root, required entries naming nonexistent properties) must never be promoted to a live tool surface.
