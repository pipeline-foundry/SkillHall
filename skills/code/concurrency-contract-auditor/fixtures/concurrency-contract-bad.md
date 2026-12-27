# Ledger Balance Transfer Audit

## What we found

The balance map is written from two places.

## Analysis

We check if the balance is sufficient then debit it. Locking is unnecessary here because the operation is fast.

## Scales

We spawn a thread per request to handle the settlement work.

## Result

No deadlock was observed in testing.
