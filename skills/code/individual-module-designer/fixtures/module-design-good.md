# Module design: SlidingWindowLimiter

## 1. Responsibility

SlidingWindowLimiter decides whether one caller request for a named key is admitted within a sliding time window.

## 2. Public API

| Function | Inputs | Outputs | Errors | Invariants |
| :--- | :--- | :--- | :--- | :--- |
| `allow(key)` | key: non-empty string | `Decision` value object | `ValueError` on empty key | A Decision is immutable |
| `remaining(key)` | key: non-empty string | int count | `ValueError` on empty key | `0 <= remaining <= limit` |

Exported types: `Decision` with fields `admitted` and `retry_after_seconds`.

## 3. Public and Internal Boundary

Callers depend only on `Decision` and the two exported functions.
The internal bucket dictionary, the clock handle, and the eviction queue are private and may change freely.
The public API never returns the internal bucket dictionary and never accepts a raw clock object.

## 4. State Ownership and Mutation

`SlidingWindowLimiter` instances own their own bucket dictionary; no other object holds a reference to it.
Only `allow(key)` mutates state, and it mutates only the bucket for the supplied key.
Construction performs no reads of global state and no filesystem writes.

## 5. Error Contract

Empty or whitespace-only keys raise `ValueError` before any state mutation.
An injected clock that returns a non-monotonic timestamp raises `RuntimeError` naming the offending key.
No error path swallows an exception; every failure is either raised or reported through `Decision.retry_after_seconds`.

## 6. Dependencies and Injection

The clock and the bucket limit are injected through constructor parameters and default to safe values.
The module constructs no database client and reads no configuration at import time.
Every dependency is substitutable with a test double; the clock double drives window rollover deterministically.

## 7. Test Plan for the Public API

| Test | Input | Expected observable outcome |
| :--- | :--- | :--- |
| unit: admits under limit | limit 3, keys a,a,a | three `Decision(admitted=True)` values |
| unit: rejects over limit | limit 3, four calls | fourth has `admitted=False` and positive `retry_after_seconds` |
| contract: empty key | key `""` | `ValueError` raised, no mutation |
| edge case: window rollover | clock advanced past window | `remaining` returns the full limit again |

Contract tests assert only observable behaviour of the public API and never inspect the private bucket dictionary.

## 8. Invariants and Edge Cases

Invariants: `remaining(key)` never exceeds the configured limit; a rejected call never increments the bucket.
Edge cases and invalid inputs: empty key, unknown key, clock running backwards, limit of zero.

## 9. Refactor Plan

Reversible steps: add `remaining` behind the existing `allow` call path, then replace the list-based bucket with a ring buffer, each step shippable on its own with the same contract tests.
