# Payment Idempotency Contract (Good)

## Operation Identity and Key Scope

- Operation: `POST /payments`, mutating.
- Operation identity: the idempotency key is the `Idempotency-Key` request header, supplied by the caller and required on every attempt of the same logical payment.
- A request without an idempotency key is rejected with 400 before any side effect.
- Key scope: scoped by merchant id, route name `create-payment` and the key value. The key is namespaced per merchant so tenant keys never alias.

## Fingerprint

- The fingerprint is the SHA-256 over method, path, and the normalized body (sorted keys, declared whitespace trimming, amount as minor units), plus `Idempotency-Key`.
- Fields omitted from the fingerprint: `X-Request-Id` and `traceparent`, because they vary per attempt.

## Ordering and Atomic Claim

- Write the idempotency record before calling the provider charge side effect.
- The claim is a unique constraint on (merchant_id, idempotency_key); a losing worker reads the existing record instead of inserting.

## States

- Pending: the record exists with state `pending` while the charge is in flight.
- Completed: on success the record stores the completed status, body and payment id and is replayed verbatim.
- Conflict: a fingerprint mismatch on a live key returns 409 conflict and never replays the stored response.

## Expiry and Reconciliation

- Expiry is 24 hours, longer than the client retry window and the provider retry horizon; pending records are pinned while a call is in flight.
- Reconciliation: an ambiguous provider result is resolved by provider lookup before any retry.

## Evidence

- Interleaving examined: two concurrent claimants with equal keys, one crash after the effect and before the save.
- Verification test: concurrent duplicate requests assert exactly one charge and an identical replayed body.
- Residual risk: provider lookup latency can delay resolution of a pending record.
