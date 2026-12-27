# Refund Idempotency Contract (Bad)

## Handling

- The handler accepts a request and charges the provider, then saves the key afterwards for the audit trail.
- Two workers may pick up the same request; both read the table, and both call the provider.

## Response

- Retries are answered from the stored row when one exists.
- Behaviour for a repeated key with a different amount is TODO.

## Retention

- Records are deleted after 10 minutes to keep the table small.

## Known gaps

- FIXME: no check on what happens if the worker crashes mid-call.
