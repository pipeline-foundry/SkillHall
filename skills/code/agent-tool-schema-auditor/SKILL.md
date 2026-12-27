---
name: agent-tool-schema-auditor
description: "Audit machine-callable tool and function parameter schemas for caller ambiguity, missing units, unstated timezones, omitted-versus-null semantics, missing mutation guards, and unbounded limits. Use when an agent workflow calls typed tools via JSON schemas and a parameter could be misread by an automated caller. Do not use for auditing authorization or side-effect security boundaries, checking REST or OpenAPI backward compatibility, or designing prompt wording."
license: MIT
compatibility: "agentskills.io/v1; Python 3.10+ stdlib verifier, no network"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "tool-schema,parameter-contracts,semantic-contract,json-schema"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Agent Tool Schema Auditor

Static, deterministic review of a tool schema that an automated caller must be able to use without asking follow-up questions. Empirical effectiveness on live model call accuracy is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- The tool schema as JSON (or the equivalent TypeScript/Python declaration) plus the sibling tool list it competes with.
- Call-side constraints: which parameters are required by the product flow, which are optional with defaults, and which operations mutate external state.
- Known failure history: malformed calls, wrong units, wrong timezones, accidental writes.

## Abstract Capability Contract

- `read_target` to inspect the supplied schema and sibling tool descriptions.
- `run_verifier` to execute `scripts/audit_tool_schema.py` and record deterministic findings.
- `verify_state` to keep observations (what the schema says) separate from assumptions (what the caller will infer).
- `emit_report` to deliver graded defects with the exact JSON pointer for each one.

## Protocol

1. Read the schema and enumerate every parameter with its type, description, default, and required status. Do not accept a parameter name as a substitute for a description.
2. Run `scripts/audit_tool_schema.py` and treat every blocker as a defect that must be resolved, not re-negotiated.
3. For numeric parameters, confirm the unit is written in the description (cents, milliseconds, count, ratio) and that bound-bearing parameters carry a `maximum`.
4. For date/time parameters, confirm a timezone or an explicit wire format (ISO 8601 UTC, epoch seconds). "Local time" is a blocker.
5. For optional parameters, confirm that omission has a stated meaning, that a `default` exists when omission substitutes a value, and that `null` is explained where it is accepted.
6. For mutating tools, confirm a `dry_run`, `preview`, or `confirm` parameter and that the annotation set (`readOnlyHint`, `destructiveHint`) matches what the implementation does.
7. Emit graded findings with the JSON pointer, the exact caller mistake the defect permits, and the smallest edit that removes it.

## Failure Modes / Anti-Patterns

- Untyped parameter: the caller guesses between string and number and the server coerces silently.
- Unit only in the name (`amount_cents`) with a description that says "amount to refund": the caller reads the description.
- `force` instead of `dry_run`: urgency is communicated, reversibility is not.
- Optional parameter with no default and no stated omission behaviour: the caller cannot tell "leave unchanged" from "set to false".
- Required list naming properties that do not exist, or naming the same property twice.
- Unbounded `limit`/`page_size`/`timeout`: a single call can exhaust the backend.
- Placeholders (`TBD`, `TODO`, `FIXME`) or a UTF-8 BOM in an already-published schema file.

## Worked Example

Input parameter:

```json
{"amount": {"type": "number", "description": "How much to refund."}}
```

Verifier output (abridged):

```
RESULT: FAIL - 2 blocker(s)
  1. [numeric-unit-missing] $.parameters.properties.amount - numeric parameter declares no unit
  2. [optionality-ambiguous] $.parameters.properties.amount - optional parameter neither declares a default nor states the omitted-value behaviour
```

Repaired parameter:

```json
{"amount_cents": {"type": "integer", "minimum": 1, "maximum": 500000,
  "description": "Refund amount in cents, required; minimum 1, maximum equal to the invoice balance."}}
```

## Output Contract

- Verdict: PASS or FAIL, with blocker, warning, and info counts.
- One row per defect: check id, JSON pointer, observed text, caller mistake it permits, and the minimal repair.
- Mutation-safety summary: which tools mutate, and which guard parameter or annotation protects them.
- Explicit evidence gaps when part of the schema is not available for review.

## Verification Before Finishing

- Run `python scripts/audit_tool_schema.py fixtures/tool-schema-good.json --format text --dry-run` and confirm exit code 0.
- Run `python scripts/audit_tool_schema.py fixtures/tool-schema-bad.json --format text --dry-run` and confirm exit code 1 with `param-missing-type`, `numeric-unit-missing`, `unbounded-limit`, `datetime-timezone-missing`, `array-missing-items`, `object-missing-properties`, `required-unknown-property`, and `mutating-without-dry-run` present.
- Re-run against the reviewed schema with `--format json` and confirm the finding list matches the report.
- Confirm the referenced files exist: `references/tool-schema-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP / Escalate Rules

STOP and escalate instead of editing when:

- The schema is generated from a server-side type that is not supplied; report the defect at the pointer and request the generator input.
- A parameter's semantics are contested between two consumers; do not pick one silently.
- The tool mutates money, entitlements, or destructive storage and no dry-run path exists anywhere in the implementation; escalate as a product risk, not a wording fix.

Do not add authorization, authentication, or tenancy checks to a schema review; route those to the security boundary skill.

## Degraded-Mode Fallback

- If only prose or TypeScript declarations are available, extract the parameter table by hand, mark each extracted field as `observed` or `inferred`, and run the verifier on a reconstructed JSON schema marked as reconstructed.
- If the verifier cannot run (no Python), apply the rubric manually, cite `references/tool-schema-rubric.md` section numbers per finding, and state plainly that the deterministic gate did not execute.
- After lost session context, re-read the reviewed schema and the open finding list before continuing.
