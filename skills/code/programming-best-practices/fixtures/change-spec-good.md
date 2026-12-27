# Programming change spec: reject malformed payout batches

## Goal

Stop `parse_payout_batch` in `billing_batch.py` from accepting malformed external payload records, and make every rejection visible to the caller.

## Acceptance criteria

- A record missing a required key is rejected with the key name in the error message.
- A negative amount is rejected; no fallback value is substituted.
- A record that is not a mapping is rejected before any field access.
- Existing valid batches parse unchanged.

## Change summary

| File | Change | Reason | Risk |
| :--- | :--- | :--- | :--- |
| `billing_batch.py` | Validate required keys and numeric types at the entry boundary | Malformed payloads surfaced as `KeyError` deep in the call path | low |
| `test_billing_batch.py` | Add rejection tests for missing key, negative amount, and non-mapping record | Lock the fail-closed contract | low |

Non-goals: redesigning the upstream billing API, renaming public functions, refactoring the storage layer.

## Risk and error handling

- External input from the billing feed is validated once, at the boundary, before field access.
- `except ValueError` is narrowed to the two expected cases and re-raised with the offending key and record index attached.
- No default substitution: an invalid amount raises `PayoutValidationError` instead of being coerced.

## Verification

- `python -m pytest test_billing_batch.py -q` - all six tests pass, including three new rejection cases.
- `python scripts/audit_change_spec.py fixtures/change-spec-good.md` - returns `RESULT: PASS`.

## Unresolved

- None. Callers were checked and all three propagate exceptions to the batch runner.