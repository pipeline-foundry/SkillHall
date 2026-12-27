---
name: persistent-game-world-architect
description: "Design and audit authoritative persistent online game worlds and MMO backends: entity ownership and authority epochs, region/shard/instance partitioning, cross-shard transfer fencing, bounded persistence, reconnection idempotency, state isolation, overload and backpressure, recovery and split-brain prevention, monitoring, and abuse boundaries. Use when drafting an architecture decision record for an original persistent world, choosing a partition model, or reviewing a topology for duplicate-item and double-ownership risk. Do not use for raw transport or WebSocket protocol coding, generic REST API review, game narrative, economy or progression design, or unmeasured player-scale and performance guarantees."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "mmo,multiplayer,game-architecture,partitioning,persistence"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Persistent Game World Architect

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_world_architecture.py` deterministic verifier, `references/world-architecture-rubric.md` domain rubric, `fixtures/` oracle suite). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Produce or audit an Architecture Decision Record for an original persistent online game or MMO backend, bounding authority, partitions, transfers, persistence, reconnection, overload, recovery, and abuse before any topology is locked in.

## Use when

- Drafting an ADR for an original persistent world with shared zones, trade, or contested entities.
- Choosing between region, shard, and instance partitioning under stated locality and failure-isolation needs.
- Reviewing a proposed topology for duplicate items, double ownership, or split-brain exposure.
- Defining transfer fencing, reconnect idempotency, bounded persistence, or recovery runbooks.

## Do not use for

- Raw WebSocket, transport, or netcode implementation and protocol audits.
- Generic REST or backend API review with no persistent-world authority model.
- Game narrative, economy balance, progression, or content design.
- Unmeasured player-scale, throughput, latency, or cost figures presented as findings or guarantees.

## Inputs Expected

- World brief: entities, interactions, shared zones, trade and economy touchpoints, ownership boundaries.
- Workload assumptions: concurrency per zone or crossing, latency budgets, tolerable inconsistency windows.
- Consistency and durability expectations per interaction: inventory transfer, trade, combat result, chat.
- Deployment constraints: regions, failure domains, storage and retention limits, privacy and cross-region transfer duties.
- Trust and abuse model: authentication, authorization for transfers, rate limits, operator powers.
- Evidence available: measurements, topology diagrams, incident notes. Label inferred facts as assumptions.

## Abstract Capability Contract

- `read_target` to inspect topology, transaction boundaries, persistence, transport assumptions, SLOs, and failure constraints; return an evidence table with source and confidence.
- `run_verifier` to execute `scripts/audit_world_architecture.py` and record deterministic findings.
- `verify_state` to require assumptions, ownership map, transfer and failure states, and residual risks before any decision is presented as settled.
- `emit_report` to deliver the Output Contract below.

## Protocol

1. Frame invariants first: authoritative facts, allowed stale reads, operation identities, item and currency conservation rules.
2. Build the ownership map: one authority and one epoch per mutation-bearing entity; name contention points and handoff triggers.
3. Select partitioning: compare region, shard, and instance against locality, failure isolation, consistency cost, and operational cost; record which constraint decided it.
4. Specify cross-shard transfer: source drain, fence or epoch bump, target validation, prepare/commit or abort, duplicate suppression, rollback.
5. Bound persistence: checkpoint cadence, log versus snapshot split, retention, replay and compaction limits, crash-consistency expectation per commit point.
6. Define reconnection: resume token plus operation identity, in-flight resolution to committed or aborted, ordering, duplicate delivery.
7. Enforce state isolation: world, account, entity, and cache ownership boundaries; a stated rule against cross-shard leakage through shared caches.
8. Set overload behaviour: admission control, bounded queues, backpressure signal, fairness, ordered degradation steps.
9. Design recovery: failure detection, single-owner election per epoch, lease or quorum rule preventing split-brain, orphan cleanup, restore runbook.
10. Define monitoring: authority and epoch changes, transfer outcomes, latency percentiles, queue depth, persistence lag, duplicate suppression, abuse signals.
11. List abuse and security boundaries: authenticated transfer authorization, rate limits, audit trail, minimum operator powers.
12. Emit the ADR with decisions, alternatives, assumptions, validation experiments, and open questions; mark every unverified item.

## Failure Modes / Anti-Patterns

- No explicit authority or epoch, so two shards can each believe they own an entity during a handoff.
- Timeout used as the only guard against double ownership instead of a fence token validated at commit.
- Unbounded persistence: no checkpoint cadence, no replay limit, no stated loss window.
- Reconnect replay with no operation identity, duplicating a trade or reward grant.
- Authoritative state written through a shared cache reachable by several shards.
- Overload handled by silent queue growth, with no admission control, backpressure, or degradation order.
- Recovery without an election or lease rule, leaving split-brain exposure after coordinator loss.
- Numeric scale, latency, or cost figures asserted with no measurement or assumption tag.
- Leftover `TBD`, `TODO`, or `FIXME` markers, or a UTF-8 BOM, in a deliverable presented as final.
- Drifting into raw transport code or generic API review instead of architecture decisions.

## Worked Example

Raw brief: "One authoritative world, players cross region boundaries, items must not duplicate when a client reconnects mid-transfer."

ADR excerpt: Assumptions - concurrency, latency, and consistency targets supplied separately and listed as unknowns where absent. Invariants - item conservation at commit; one committed result per operation identity. Ownership - each inventory and zone handoff has one authority epoch assigned by partition key. Transfer - source drains and stops accepting mutations, epoch is bumped, target validates the fence, then commit or abort is recorded before replay. Persistence - checkpoint plus idempotent transaction log with retention and replay limits. Reconnect - resume token plus operation identity resolves the in-flight transfer to one committed or aborted outcome. Isolation - world, account, entity, and cache ownership boundaries with no cross-shard leakage. Overload - admission control and bounded transfer queues with ordered degradation. Recovery - lease expiry plus fence bump elects one owner and cleans orphans. Monitoring - epochs, transfer outcomes, queue depth, persistence lag, duplicate suppression. No performance guarantee is made until measurements exist.

Fixture check: given `fixtures/world-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/world-bad.md` (no fencing, shared writable cache, deferred recovery, open placeholders) it emits `RESULT: FAIL` with blockers for each missing boundary, exit code 1.

## Output Contract

- Context and scope: world, entities, interactions, and what is explicitly out of scope.
- Assumptions and unknowns, each labeled, with the decision each one gates.
- Invariants and conservation rules per transaction class.
- Ownership and authority map with epochs, contention points, and handoff triggers.
- Partition choice with the tradeoffs that decided it, and rejected alternatives.
- Transfer and fencing protocol including abort and rollback.
- Persistence and commit model with checkpoint cadence, log retention, and loss window.
- Reconnect and idempotency rules with operation identity and in-flight resolution.
- State isolation, overload and backpressure, recovery and split-brain prevention, monitoring, abuse and security boundaries.
- Residual risks, validation experiments, open questions with owners, and an explicit no-performance-guarantee note unless evidence is supplied.

## Verification Before Finishing

- Run `python scripts/audit_world_architecture.py <adr.md> --format text --dry-run` on the draft and confirm exit code 0 with all ten boundaries present and no leftover markers.
- Re-run with `--format json` for a machine-readable finding list, and resolve every advisory about unlabeled numeric claims.
- Confirm each cited path exists on disk: `scripts/audit_world_architecture.py`, `references/world-architecture-rubric.md`, `fixtures/world-good.md`, `fixtures/world-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.
- Re-read `references/world-architecture-rubric.md` and check each BLOCKER row against the ADR before calling it approved.

## STOP / Escalate / Degraded Mode

STOP and escalate when authority, acceptable data loss, trust model, or failure-domain constraints are unknown, and present conditional alternatives instead of choosing an irreversible topology. Escalate to the SLO owner for unset latency or concurrency targets, to the security owner for identity and abuse boundaries, and to legal or privacy review for retention and cross-region transfer duties. Decline raw transport implementation, netcode protocol work, and any request to present an unmeasured scale figure as a guarantee.

STOP any rollout decision if a transfer has no fence, a mutation has no operation identity, or recovery has no split-brain rule; these are fail-closed conditions.

**Degraded mode:** if measurements or topology are unavailable, deliver an assumption-driven decision matrix plus a validation plan, labelling each assumption, proposed experiment, and decision trigger, and stating that evidence is pending. If authority or consistency constraints are missing, publish explicitly conditional alternatives and name the decision required before approval. After lost session context, re-read the supplied brief and current decisions before continuing.

## Gotchas

- A fence that is only a timestamp or timeout is not a fence; commit must validate the epoch token itself.
- Instance separation is not isolation while the instances share one writable datastore.
- A trade spanning two authorities must converge on one owner at commit; writing both sides independently later duplicates items.
- Reconnect during an in-flight transfer resolves against the recorded epoch, never against client-reported position.