# Field Alias Rubric

## Table of Contents

- [1. Canonical Field Registry](#1-canonical-field-registry)
- [2. Alias-to-Canonical Mapping](#2-alias-to-canonical-mapping)
- [3. Collisions and Ambiguity](#3-collisions-and-ambiguity-many-to-one-vs-one-to-many)
- [4. Key-Format Normalization](#4-key-format-normalization)
- [5. Type Mapping and Casts](#5-type-mapping-and-casts)
- [6. Unit and Scale Conversion](#6-unit-and-scale-conversion)
- [7. Timezone Conventions](#7-timezone-conventions)
- [8. Unmapped Fields and Quarantine](#8-unmapped-fields-and-quarantine)
- [9. Grain, Joins, and Double-Counting](#9-grain-joins-and-double-counting)
- [10. Provenance per Mapping](#10-provenance-per-mapping)
- [11. Severity Classes](#11-severity-classes)
- [12. Anti-Patterns](#12-anti-patterns)
- [13. Edge Cases](#13-edge-cases)

## 1. Canonical Field Registry

- One registry row per canonical concept, not per source column: canonical name, canonical data type, unit or scale, timezone if temporal, grain it belongs to, and null semantics.
- Example canonical concepts: `customer_id` (text key), `amount_usd` (decimal money in USD), `weight_kg` (decimal mass in kilograms), `created_at_utc` (timestamp in UTC), `customer_email` (text).
- The registry is the contract: joins and aggregations read canonical fields only, never raw source aliases directly.
- Concrete failure mode: two canonical concepts (`amount_usd` and `amount_eur`) collapsed into one field named `amount` because the names looked similar.

## 2. Alias-to-Canonical Mapping

- Every source field used downstream appears as an explicit `alias -> canonical` pair with its transform expression on the same row.
- Example rows: `amount_cents -> amount_usd` with transform `amount_cents / 100`; `amount -> amount_usd` with transform `amount` only where the source currency is USD.
- A mapping without a stated transform is unfinished, even when the names are identical.
- Concrete failure mode: `qty -> quantity` approved on name similarity while the source also has `quantity_shipped`, so ordered and shipped quantities silently merge.

## 3. Collisions and Ambiguity: Many-to-One vs One-to-Many

- Many-to-one is allowed inside one canonical concept only: `amount_cents -> amount_usd` and `amount -> amount_usd` are safe when each carries its own conversion and currency guard.
- One-to-many is forbidden without a discriminating rule: one alias feeding two canonicals needs a stated split condition (currency code, source system, value range) on the row.
- Ambiguous alias collision: the same normalized alias (lowercase, underscores and hyphens removed) mapping to two different canonicals is a blocker. Example: `amount_cents -> amount` plus `amount-cents -> gross_amount_raw`.
- Concrete failure mode: `user_id -> customer_id` in one table and `user-id -> account_id` in another, discovered only after a join doubles the customer count.

## 4. Key-Format Normalization

- State the key format rule per key: trim outer whitespace, strip a named prefix such as `usr_` only where the source spec says the prefix is not part of the key, and pad or strip leading zeros only with owner proof.
- Case: identifiers are case-sensitive by default. Lowercase only where the source declares case-insensitive keys, or only the email domain part of an email address.
- Normalization collision check runs before any join: count distinct keys before and after normalization; any decrease is a collision to explain, not a cleanup win.
- Concrete failure mode: `00123` and `123` are distinct accounts that merge into one key after integer casting removes the leading zeros.

## 5. Type Mapping and Casts

- Each row states the canonical data type and the cast from the source type: integer cents to decimal dollars, epoch-millisecond integer to timestamp, string ID to text key.
- Casts that can overflow, round, or lose precision name the guard: decimal precision for money, magnitude bounds for epoch values (seconds near 1.767e9, milliseconds near 1.767e12 for 2026).
- A string that fails its cast goes to quarantine with the raw value kept, never to a silent null.
- Concrete failure mode: epoch seconds read as milliseconds land in January 1970 and quietly shift every event window.

## 6. Unit and Scale Conversion

- Money: `amount_cents` integer to `amount_usd` decimal is scale factor 100, divide by 100; never sum cents and dollars in one total.
- Mass: `weight_lb` to `weight_kg` multiplies by 0.45359237; length, volume, and duration conversions state their factor the same way.
- Currency is a unit: EUR amounts never enter a USD total without an FX rate and rate date; the currency column is part of the mapping row.
- Concrete failure mode: a revenue total that is 100x too large on the rows sourced from the cents column.

## 7. Timezone Conventions

- Canonical timezone is UTC unless the registry states otherwise; every temporal row declares its source timezone or epoch unit.
- Naive local timestamps convert from their declared zone (for example America/New_York local time to UTC); epoch seconds pass through, epoch milliseconds divide by 1000 with a magnitude guard.
- Order-creation time and invoice-issue time are different canonical concepts even when both land in UTC; equal formats do not make equal meanings.
- Concrete failure mode: a naive `created_at` assumed to be UTC shifts a Berlin-local 14:00 event by two hours in May.

## 8. Unmapped Fields and Quarantine

- Every source field is either mapped, explicitly excluded with a reason, or quarantined: unmapped fields are listed with owner and review date, never dropped without a trace.
- Quarantine rows keep the raw value, source locator, rejection reason (unmapped, ambiguous, cast failure, unit unknown), and the decision needed to release them.
- Production joins reject unmapped fields by default; admitting one requires a registry row, not a code tweak.
- Concrete failure mode: an unmapped `refund_amount` column disappears from the merge and refunds vanish from reported revenue.

## 9. Grain, Joins, and Double-Counting

- State grain per source before matching fields: 1 row = 1 order, 1 row = 1 order line, 1 row = 1 invoice.
- Joining a 1-row-per-order table to a 1-row-per-line table fans out order amounts; pre-aggregate to the join grain or aggregate measures at their own grain before summing.
- Pre-join checks: key uniqueness at the target grain, fan-out ratio against the expected multiplicity, orphan rate for keys with no match on the other side.
- Concrete failure mode: order totals summed after a line-item join count each order once per line.

## 10. Provenance per Mapping

- Each registry row records: source system, table, and field; evidence type (data dictionary, sample-value distribution, matched-key spot check, or name guess); transform expression; owner; confirmation date.
- Name-guess-only mappings stay `NEEDS_CONFIRMATION` and block production use on revenue, identity, and other high-stakes fields until evidence or owner sign-off promotes them.
- Sample spot checks compare converted values on shared keys, for example `amount_cents / 100` against `amount` on the same order IDs, and report the match rate.
- Concrete failure mode: a mapping nobody can re-derive six months later because its evidence was a chat message.

## 11. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing canonical registry row; normalized alias colliding across canonicals; missing type, unit, timezone, or key-format rule; placeholder text; UTF-8 BOM | Fail closed: no join or aggregation uses the mapping |
| WARN | Name-guess-only mapping awaiting confirmation; unmapped fields quarantined without review date; null semantics unstated | Publish as draft only; close before production use |
| INFO | Provenance evidence is a sample check rather than owner sign-off; FX rate date recorded but source table unnamed | Track to closure; does not block a draft registry |

## 12. Anti-Patterns

- Merging `amount_cents` and `amount` because both are named amount-like, with no scale factor.
- Lowercasing every identifier on both sides so the join matches, collapsing distinct case-sensitive keys.
- Stripping leading zeros or prefixes globally instead of per source spec.
- Assuming a naive timestamp is UTC, or epoch milliseconds when the values are seconds.
- Summing a measure after a one-to-many join and reporting the fanned-out total.
- Coercing null money to zero so totals look tidy, hiding the missing-data share.
- Dropping unmapped columns silently instead of quarantining them with a reason.

## 13. Edge Cases

- Same normalized alias, same canonical (`user_id` and `user-id` both to `customer_id`) is a clean repeat; same normalized alias to a different canonical is a blocker.
- Leading-zero IDs that are distinct accounts stay distinct text keys; casting to integer is a collision until the owner proves otherwise.
- DST fold hours make some local times ambiguous; the transform names the fold handling instead of guessing silently.
- Mixed-currency money: rows without a USD currency code wait in quarantine for an FX rate and date.
- Wide schemas: map the fields the join and aggregations actually use first, and list the rest as unmapped with owners.
- Lost session context: re-read the supplied schemas and current registry before continuing; never re-derive mappings from memory.