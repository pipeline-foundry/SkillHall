---
name: background-job-architect
description: "Design or audit the delivery contract for background work: enqueue path, idempotency key, lease and visibility timeout, bounded retry with jitter, poison-message routing, replay, and queue observability. Use when specifying worker concurrency, backoff, dead-letter handling, or replay safety for asynchronous jobs. Do not use for CI job troubleshooting, API request idempotency contracts, or transaction interleaving analysis."
license: MIT
compatibility: "agentskills.io/v1; Python 3.10+ stdlib verifier, no network"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "background-jobs,queueing,retry-backoff,poison-handling,observability"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Background Job Architect

Produce or audit a background job delivery contract that survives duplicate delivery, worker crashes, poison payloads, and operator replay. Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- Job type, payload schema, producing transaction or event, and expected volume.
- Broker or queue technology and its delivery semantics (at-least-once, ordering, visibility timeout defaults).
- Consumer side effects and the business identity that makes them idempotent.
- Operator tooling available for inspection, replay, and dead-letter handling.

## Abstract Capability Contract

- `read_target` to inspect the supplied job spec and broker configuration.
- `run_verifier` to execute `scripts/audit_job_contract.py` and record deterministic findings.
- `verify_state` to separate what the spec states from what the broker actually guarantees.
- `emit_report` to deliver the contract, the grading, and the open evidence gaps.

## Protocol

1. Name the producer and the exact commit point of the enqueue. State whether the enqueue is transactional (outbox) or fire-and-forget across a process boundary.
2. Define the idempotency key from business identity plus revision, and state where the consumer enforces it.
3. Set the lease or visibility timeout above the p95 handler duration and specify the heartbeat interval.
4. Bound the retry policy: attempt count, exponential backoff base, cap, and jitter strategy. Name the terminal action.
5. Route poison payloads to a dead-letter queue on validation failure without consuming the retry budget.
6. Document replay: who triggers it, which identity is reused, and how double effects are prevented.
7. Specify observability: queue depth, oldest-message age, attempts histogram, dead-letter growth, and alert thresholds.
8. Run the verifier and grade every unresolved item.

## Failure Modes / Anti-Patterns

- `fire and forget` dispatch with no persisted job record: crash equals silent loss.
- Random per-attempt deduplication id: deduplication is defeated by construction.
- Visibility timeout shorter than the task: the broker duplicates work by design.
- Acknowledge before the side effect is durable: a crash loses the job.
- `retry forever` on a permanently failing payload: the partition is blocked for everyone.
- Fixed-delay retries with no jitter: synchronized retry stampede.
- "An engineer can look at the queue" presented as observability.
- Placeholders (`TBD`, `TODO`, `FIXME`) left in the operator runbook of a live queue.

## Worked Example

Raw request: "Send invoice emails from the billing API; email provider is flaky."

Contract excerpt: enqueue `invoice.email` from the billing outbox after commit with key `invoice:{id}:{revision}`; 120-second visibility timeout renewed by a 30-second heartbeat; exponential backoff from 5 seconds with full jitter capped at 10 minutes; maximum attempts 5 then dead-letter; schema-invalid payloads parked immediately; replay re-enqueues the original payload and the sender deduplicates on `invoice_id`; alerts on dead-letter growth above 5 in 10 minutes and oldest-message age above 15 minutes.

Fixture check: `fixtures/job-contract-good.md` passes with exit code 0. `fixtures/job-contract-bad.md` fails with `missing-idempotency`, `missing-lease-timeout`, `missing-backoff`, `missing-max-attempts`, `missing-dead-letter`, `missing-replay`, `missing-observability`, `unbounded-retry`, and `placeholder` blockers, exit code 1.

## Output Contract

- Delivery contract: producer, enqueue semantics, idempotency key, lease and heartbeat, retry policy with jitter and cap, terminal action.
- Poison and replay procedure with the operator steps and the double-effect guard.
- Observability list with metric names and alert thresholds.
- Graded findings (BLOCKER / WARN / INFO) each tied to a concrete failure scenario.

## Verification Before Finishing

- Run `python scripts/audit_job_contract.py fixtures/job-contract-good.md --format text --dry-run` and confirm exit code 0.
- Run `python scripts/audit_job_contract.py fixtures/job-contract-bad.md --format text --dry-run` and confirm exit code 1 with the blocker list above.
- Re-run against the reviewed contract with `--format json` and reconcile every blocker into the report.
- Confirm `references/job-delivery-rubric.md`, `fixtures/trigger-suite.json`, and `fixtures/eval-suite.json` exist before citing them.

## STOP / Escalate Rules

STOP and escalate when:

- The broker's delivery semantics are unknown or disputed (the whole contract rests on them).
- The consumer side effect is genuinely non-idempotent and cannot be made idempotent (for example an external API with no idempotency key); this is a product decision, not a wording fix.
- The task demands replaying live production dead letters; that is an operational action requiring human authorization.

Do not use this skill for CI pipeline failures or for request-level idempotency on synchronous APIs.

## Degraded-Mode Fallback

- If the broker configuration is unavailable, audit the written contract only and mark every broker claim as `unverified`.
- If the verifier cannot run, apply `references/job-delivery-rubric.md` manually and state that the deterministic gate did not execute.
- If only partial evidence exists, issue a conditional contract with the smallest set of checks needed before enabling production traffic.
- After lost session context, re-read the contract and open findings before continuing.
