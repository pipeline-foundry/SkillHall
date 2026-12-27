# Ledger Balance Transfer Audit

## Shared state

The shared mutable resource is the in-memory ledger map `balances[counterparty]`, written by the HTTP handler and the settlement worker.

## Invariant

No transfer may leave a balance below zero, and the sum of debits plus credits must equal the settled total after every commit. The invariant must hold under any interleaving of handler and worker.

## Mutual exclusion and single writer

All writes go through one actor that owns the map; the actor processes commands from a bounded queue with max_workers=1. Readers take an immutable snapshot published atomically. This is a single-writer design, so no reader ever observes a half-applied transfer.

## Lock ordering

Two locks are involved: `lock_ledger` for the map and `lock_audit` for the append-only audit log. The hierarchy rule is ledger before audit, always acquired in that order and released in reverse. A static check fails the build if `lock_audit` is acquired while `lock_ledger` is held in the opposite order.

## Cancellation and deadlines

Every request carries a context with a 2-second deadline. Cancellation is checked before each actor command; an aborted transfer is never partially applied because the command is all-or-nothing inside the actor.

## Cleanup and lifecycle

The actor owns the map's lifetime: on shutdown it drains the queue, releases lock_ledger and lock_audit in reverse order in a finally block, and joins the settlement worker so no orphan task survives. Structured concurrency ensures the worker is awaited at scope exit.

## Interleaving evidence

A deterministic test drives the actor with a fixed schedule trace that interleaves a transfer and a settlement step, and asserts the invariant after each step. A race detector run in CI covers the same scenario, and a stress test runs 10,000 randomized interleavings with the invariant asserted after each.

## Concurrency limits

The handler pool is bounded to 8 workers with a bounded queue of 256, so one worker per request is impossible.
