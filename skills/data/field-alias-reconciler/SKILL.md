---
name: field-alias-reconciler
description: Reconcile fields across two or more systems, exports, or tables whose names, units, scales, keys, types, or timezones differ by building a canonical field registry with explicit alias mappings and conversion rules. Use when merging systems or tables with differing field names, units, key formats, or timezone conventions before joining or aggregating. Do not use for schema drift over time in one pipeline, KPI formula definition, or executing production migrations.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Field Alias Reconciler

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_field_aliases.py` deterministic verifier, `references/field-alias-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Build the canonical mapping contract for merging two or more systems, exports, or tables whose fields mean related things but use different names, units, scales, key formats, types, or timezones, so joins and aggregations do not silently double-count or mis-scale.

## Inputs Expected

- Schema or column listings per source table, with table grain (1 row = 1 order, 1 row = 1 order line), candidate business keys, and 5 to 20 representative non-sensitive sample values per field.
- Data dictionary, producer documentation, or field descriptions per source, including declared units, currency codes, source timezones, and whether keys are case-sensitive.
- The target canonical purpose: which join, merge, or aggregation the registry must support, and which fields it actually uses.
- Owner contacts per source for confirming name-guess-only mappings on high-stakes fields such as revenue and user identity.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_field_aliases.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the canonical field registry with mapping rows, conversion rules, quarantine list, and pre-join checks.

## Execution Protocol

1. Record table grain first before matching fields: state grain per table and flag grain mismatches where joining directly would fan out and double-count measures.
2. Build the canonical field registry: one row per canonical concept with canonical name, canonical data type, unit or scale, timezone if temporal, and null semantics (never coerce unknown null revenue to zero without flagging it).
3. Write every mapping as an explicit alias to canonical pair with its transform expression and provenance (source system, table, field, owner, evidence type, confirmation date); keep name-guess-only mappings at NEEDS_CONFIRMATION until evidence or owner sign-off promotes them.
4. Resolve collisions before joining: normalize keys per the stated key format rule (trim outer whitespace, strip a named prefix only where the source spec allows, preserve leading zeros and case for case-sensitive keys), count distinct keys before and after normalization, and block any normalized alias that maps to two different canonicals.
5. State the type mapping and cast per row with overflow and precision guards, such as integer cents to decimal dollars or epoch magnitude bounds separating seconds from milliseconds.
6. State unit and scale conversion per row with its factor and currency guard: cents to dollars divides by 100, pounds to kilograms multiplies by 0.45359237, and non-USD rows never enter a USD total without an FX rate and rate date.
7. State the timezone convention per temporal row: canonical timezone UTC, declared source timezone for naive local timestamps, and the epoch-unit rule for numeric timestamps; keep distinct business events (order creation versus invoice issue) as distinct canonical concepts.
8. List every unmapped source field in quarantine with raw value, rejection reason, owner, and review date, then run pre-join checks: key uniqueness at target grain, fan-out ratio against expected multiplicity, and orphan rate for unmatched keys.

## Failure Modes / Anti-Patterns

- Merging `amount_cents` with `amount` in dollars with no scale factor, silently inflating totals 100x on one source.
- Approving a mapping on name similarity alone, for example `qty` to `quantity_ordered` when the other source also has `quantity_shipped`.
- Lowercasing case-sensitive identifiers on both sides, stripping leading zeros, or removing prefixes globally, collapsing distinct keys into one.
- Assuming naive timestamps are UTC, or reading epoch seconds as milliseconds, shifting events by hours or decades.
- Summing order amounts after joining order lines, double-counting revenue through grain fan-out.
- Dropping unmapped fields silently instead of quarantining them, or leaving `TBD`/`TODO` placeholders in a registry presented as production-ready.

## Worked Example

Raw brief: "Table A has amount_cents and created_at in epoch milliseconds; Table B has amount in dollars and created_at as ISO strings. Align them so finance can sum revenue."

Registry excerpt: `amount_cents -> amount_usd` (divide by 100, USD rows only), `amount -> amount_usd`, `user_id -> customer_id`, `created_at -> created_at_utc` with naive America/New_York local time converted to UTC, `ts_epoch_ms -> created_at_utc` (divide by 1000 under a magnitude guard). Key format normalization trims outer whitespace, preserves leading zeros and case-sensitive keys; unmapped fields go to quarantine with reasons.

Fixture check: given `fixtures/alias-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/alias-bad.md` (colliding normalized aliases for amount and user keys, no canonical registry, no unit, timezone, type, or key-format rules, placeholders present) it emits `RESULT: FAIL` with `missing-canonical-field`, `missing-type-mapping`, `missing-unit-scale-conversion`, `missing-collision-ambiguity-guard`, `missing-unmapped-handling`, `missing-timezone-convention`, `missing-key-format-normalization`, `placeholder`, and `ambiguous-alias-collision` blockers, exit code 1.

## Output Contract

- Grain and key profile per source table: grain statement, primary key candidate, uniqueness, and declared unit, currency, and timezone per field.
- Canonical mapping registry: canonical field, canonical data type, unit and timezone, per-source alias with transform expression, evidence and confidence, and null semantics.
- Collision report: normalized-key counts before and after normalization, plus any ambiguous alias with its competing canonicals.
- Quarantine list: every unmapped or rejected field with reason, owner, and review date.
- Pre-join verification checks: fan-out ratio, orphan rate, and unit-parity spot check on shared keys, with open items named plainly.

## Verification Before Finishing

- Run `python scripts/audit_field_aliases.py <target> --format text --dry-run` on the draft registry and confirm exit code 0 (canonical registry present, alias mapping explicit, type mapping, unit conversion, collision guard, unmapped handling, timezone convention, and key format normalization stated, no unresolved placeholders, no ambiguous alias collision).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_field_aliases.py`, `references/field-alias-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if a normalized alias maps to two canonicals, if keys collide under the proposed normalization, if money of mixed currency would be summed without an FX rate and date, if a naive timestamp has no declared source timezone, or if grain fan-out would inflate a financial aggregation; decline executing production migrations, and offer the canonical registry instead.

Halt the join or aggregation and escalate immediately on an unexpected fan-out ratio, a currency column missing on money fields, or cast failures being quarantined in volume.

If a unit, timezone, key-format rule, or owner confirmation cannot be established, list it as an explicit open item with an owner rather than assuming a conversion.

**Degraded mode:** if only column names are supplied with no sample values or data dictionary, publish a provisional draft registry marking every non-identical mapping NEEDS_CONFIRMATION, list unmapped columns in a quarantine appendix, and state that evidence is pending instead of inventing conversions; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied schemas and current registry before continuing.

## Gotchas

- Many-to-one is safe only inside one canonical concept with a stated conversion per alias; `amount_cents` and `amount` both feeding `amount_usd` works because the cents row divides by 100.
- The same normalized alias repeated to the same canonical is a clean repeat; the same normalized alias to a different canonical is a blocker, however similar the names look.
- `00123` and `123`, and `AbC-99` and `abc-99`, stay distinct keys until the source owner proves the format is insensitive; normalization is a proven rule, never a default.