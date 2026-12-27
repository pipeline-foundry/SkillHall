---
name: context-pack-planner
description: "Select and order the minimal source files, contracts, and test excerpts needed for a multi-file code change under a declared hard token budget, with per-item estimates, exclusion lists, and content pins for re-anchoring. Use when a coding task touches several modules and cannot fit the repository into context and a dependency-grounded reading list with an excerpt budget is needed. Do not use for editing the source files directly, auditing documentation length, or executing tests on the user's behalf."
license: MIT
compatibility: "agentskills.io/v1; Python 3.10+ stdlib verifier, no network"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "context-budget,code-retrieval,dependency-graph,excerpt-planning,agent-context"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Context Pack Planner

Build a context pack that fits a declared budget on the first attempt, with excerpt boundaries, tiered reading order, an explicit exclusion list, and content pins that survive compaction. Empirical effectiveness on agent task success is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- The task statement and the symbol it changes.
- Repository inventory with file sizes and token estimates.
- Dependency direction: what the target calls, what calls the target, and which tests cover it.

## Abstract Capability Contract

- `read_target` to inspect the task, inventory, and any supplied excerpts.
- `run_verifier` to execute `scripts/audit_context_pack.py` and record deterministic findings.
- `verify_state` to pin content hashes at pack time and re-verify them after compaction.
- `emit_report` to deliver the manifest, the budget arithmetic, and the exclusion list.

## Protocol

1. Declare the hard cap in tokens and carve out a 10-20 percent contingency reserve for follow-up reads.
2. Start from the target symbol, then add its contract (types, constants, interfaces), then call sites, then the specific failing tests, then secondary consistency checks.
3. Convert every item to an excerpt with a line range or symbol boundary and a token estimate. Whole-file reads require a stated justification.
4. Assign tiers (T0 target and contract, T1 call sites and verification, T2 secondary) and order the reading list by tier.
5. Sum the allocations and compare against the cap. If the sum exceeds the cap, cut T2 first, then narrow T1 excerpts, never the target.
6. Record a content pin (blob sha or hash) per included file.
7. List excluded and deferred items with the trigger that would pull each back in.
8. Run the verifier and report the arithmetic.

## Failure Modes / Anti-Patterns

- "Load the entire repository so nothing is missed" under a fixed window.
- Estimating the budget by feel instead of summing item estimates.
- Reading in search-result order, so the target arrives after the budget is spent.
- No exclusion list, making the coverage boundary invisible.
- No content pins, so a post-compaction edit lands on a stale excerpt.
- Placeholders (`TBD`, `TODO`, `FIXME`) in the item table of a pack already in use.

## Worked Example

Change: raise the VIP discount cap from 20 to 30 percent. Hard cap 10,000 tokens with a 15 percent reserve (1,500), so the initial ceiling is 8,500.

Manifest: `billing/discounts.py` lines 1-110 at 1,800 tokens plus a 300-token header allowance (T0); `billing/models.py` lines 1-60 at 700 (T0 contract); `api/checkout.py` lines 120-150 at 600 (T1); `tests/test_discounts.py` lines 200-290 at 1,100 (T1); `billing/reporting.py` lines 15-30 at 300 (T2). Total allocated 4,800 against the 8,500 ceiling, leaving 5,200 of headroom. Excluded: the README (5,000 tokens, no contract value). Deferred: the non-VIP test block, re-read only if a non-VIP assertion fails. Pins: git blob shas recorded per file.

Fixture check: `fixtures/context-pack-good.md` passes with exit code 0. `fixtures/context-pack-bad.md` fails with `missing-hard-budget`, `missing-token-estimate`, `missing-exclusion-list`, `missing-reanchoring-pins`, `whole-repo-load`, and `unchecked-budget-claim` blockers, exit code 1.

## Output Contract

- Manifest table: file, excerpt boundary, tier, token estimate, reason.
- Budget arithmetic line: sum, reserve, ceiling, hard cap, headroom, and a PASS or FAIL verdict on the cap.
- Exclusion and deferral list with the trigger per item.
- Content pins per included file and the re-verification instruction.
- Graded findings (BLOCKER / WARN / INFO).

## Verification Before Finishing

- Run `python scripts/audit_context_pack.py fixtures/context-pack-good.md --format text --dry-run` and confirm exit code 0.
- Run `python scripts/audit_context_pack.py fixtures/context-pack-bad.md --format text --dry-run` and confirm exit code 1 with the blocker list above.
- Recompute the arithmetic by hand and confirm it equals the stated total.
- Confirm `references/context-pack-rubric.md`, `fixtures/trigger-suite.json`, and `fixtures/eval-suite.json` exist before citing them.

## STOP / Escalate Rules

STOP and escalate when:

- The cap cannot cover the target plus its contract even after dropping every T2 and T1 item; the change must be split into phases, and that is a planning decision to surface.
- The repository has no way to produce stable content pins (generated trees, no VCS); state that re-anchoring is unavailable rather than pretending.
- The task requires reading files the operator has not authorized (secrets, customer data); stop and request scope.

Do not use this skill to edit code, run tests, or trim documentation prose.

## Degraded-Mode Fallback

- If token counts are unavailable, estimate from byte counts and label every estimate `approximate`.
- If the verifier cannot run, apply `references/context-pack-rubric.md` manually and state that the deterministic gate did not execute.
- If compaction has already happened, re-derive the manifest from the task and re-pin before reading anything.
- After lost session context, re-read the manifest and verify pins before continuing.
