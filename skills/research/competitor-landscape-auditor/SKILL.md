---
name: competitor-landscape-auditor
description: Conduct structured, evidence-backed comparative analysis of competing open-source or commercial tools across architecture, capabilities, pricing or licensing, and adoption friction, tagging unverified claims `[UNVERIFIED]` and naming concrete differentiation gaps. Use when benchmarking alternatives, building feature comparison matrices, normalizing apples-to-oranges tier comparisons, auditing vendor superlatives, or assessing competitive positioning from public documentation and repository manifests. Do not use for writing marketing landing pages or versus-page copy, scraping gated or authenticated competitor data, or rendering legal IP, patent, or antitrust opinions.
license: MIT
compatibility: "agentskills.io/v1; any harness exposing file read, corpus search, and file write"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "competitive-analysis,market-research,benchmarks,positioning,comparison"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# competitor-landscape-auditor

Conduct structured, evidence-backed comparative analysis of competing
open-source or commercial tools across architecture, capabilities, pricing or
licensing, and adoption friction. Tag every unsubstantiated vendor claim
`[UNVERIFIED]` and surface concrete differentiation gaps without hype.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Clean static lint
plus a domain rubric in `references/` and dual fixture suites. No SHA-pinned
promotion receipt is bound to this revision, so empirical lift is unmeasured
and this package must never be described as verified.

## Use when / Do not use for

**Use when** the task is a comparative judgment over public evidence:

- Benchmarking two or more rival tools across architecture, capability,
  license, pricing, or setup friction.
- Building or repairing a normalized feature comparison matrix.
- Auditing a positioning draft for apples-to-oranges tier comparisons.
- Downgrading vendor superlatives that were presented as verified benchmarks.
- Identifying underserved workflows or missing capability gaps against rivals.

**Do not use for:**

- Writing marketing copy, versus-page headlines, battlecards, or CTAs.
- Collecting data from authenticated portals, gated pricing, or private sheets.
- Legal, patent, freedom-to-operate, or antitrust assessments.
- Pure sourcing checks where no cross-product comparison is requested.
- Scraping at scale, traffic interception, or credential use.

## Inputs expected

- A named target plus two or more competing alternatives.
- Accessible public documentation, repository manifests, pricing pages, release
  notes, or benchmark disclosures.
- Evaluation criteria and deployment context (self-hosted vs managed, team
  size, compliance needs, target workload).

## Abstract capability contract

Use only these abstract verbs; each harness maps them to its own primitives:

- `list_workspace`: enumerate competitor dossiers, doc snapshots, benchmark
  logs, and product specs in scope.
- `read_target`: inspect architecture docs, license files, pricing tables, and
  setup guides with exact locators.
- `search_corpus`: locate capability flags, runtime dependencies, integration
  limits, pricing tiers, and marketing claims.
- `check_ref`: verify license class, deployment model, self-hosted parity, and
  tier normalization.
- `propose_diff`: prepare minimal matrix corrections or `[UNVERIFIED]` tags
  for existing strategy documents.
- `write_artifact`: emit the comparison matrix and gap summary when authorized.
- `run_checks`: execute deterministic pass/fail checks that every cell cites a
  public source or carries `[UNVERIFIED]`.
- `verify_state`: assert zero slogans presented as fact and no tier masking.
- `emit_report`: deliver the landscape audit with normalized trade-offs.

## Protocol

1. **Inventory.** Call `list_workspace` to enumerate artifacts; confirm via
   `read_target` that every compared item has a public doc, repository, or
   dated snapshot in scope. Drop items with no public evidence rather than
   reasoning about them.
2. **Freeze the baseline.** Before scoring, record the normalization rule:
   deployment mode (self-hosted vs managed), edition tier (free OSS vs
   enterprise SLA), pricing unit (per-seat, per-node, usage-based), and the
   snapshot date of each source. Write it down first; scores depend on it.
3. **Extract on four axes.** Use `search_corpus` and `check_ref` for
   architecture (runtime, storage, extensibility), capabilities (core workflow
   coverage and hard limits), pricing or licensing (OSI vs source-available vs
   commercial SLA), and adoption friction (install steps, migration cost,
   vendor lock-in).
4. **Audit claims.** Downgrade superlatives, undisclosed speed claims, and
   unsourced comparison badges to `[UNVERIFIED]` until backed by reproducible
   public benchmarks or primary documentation. Name the missing method.
5. **Name gaps.** Identify underserved user workflows and missing capabilities
   on the target product, each tied to the specific cells that support it.
6. **Emit.** Draft minimal corrections via `propose_diff` or a normalized
   matrix via `write_artifact`, run `run_checks` and `verify_state`, then
   `emit_report`.

## Failure modes / anti-patterns

- **Tier masking** — comparing a free self-hosted core against a managed SLA
  tier. Fix by normalizing deployment, edition, and unit first.
- **Slogan promotion** — a vendor "10x" copied in as fact. Downgrade and state
  the missing methodology.
- **Silent gap fill** — inventing an absent price or benchmark. Absence is
  `[UNVERIFIED]`, never an estimate.
- **Unit drift** — summing per-seat and usage-based prices into one number.
- **License misclassification** — calling source-available or BSL "open source".
- **Target-shaped axes** — scoring criteria only the sponsor product passes.
- **Composite score laundering** — a single rank hiding which inputs drove it,
  especially when some inputs are `[UNVERIFIED]`.
- **Vendor-page citation** — using a rival's versus-page as neutral evidence.
- **Hype drift** — advocacy adjectives replacing cited limits.

Full grading, evidence ladder, and edge cases:
`references/competitive-evidence-rubric.md`.

## Worked example

Input: audit our queue service (Target) against RivalA and RivalB.

Draft judgment before normalization: "Target $0, RivalA $490/mo, RivalB
$2,400/mo — Target wins on price."

Check: Target self-hosted OSS core with no support; RivalA managed single node;
RivalB managed HA cluster with 24/7 SLA. Three different tiers, three different
units. Emitted instead:

```
RivalA | managed single node | BSL source-available | $490/mo list, snapshot 2026-11-02 | Low friction (1-cmd) | src: pricing page
RivalB | managed HA cluster  | commercial SLA      | $2,400/mo list, snapshot 2026-11-02 | High friction (40-min runbook) | src: pricing page
Target | self-hosted OSS core | Apache-2.0          | $0 license; operating TCO [UNVERIFIED] | Medium friction (2 boxes) | src: LICENSE, install docs
Gap: Target's durable advantage is permissive license plus low infra cost, not the $0 figure.
```

The headline claim is deleted because it compared a core license against a
managed SLA. Operating cost stays `[UNVERIFIED]` until measured.

## Output contract

```markdown
## Competitor landscape audit

### Scope and normalization baseline
- Target, competitors, deployment/tier/unit normalization rule, snapshot dates

### Comparison matrix
| Tool | Architecture | Core capabilities | Pricing / License | Adoption friction | Source / Status |
|---|---|---|---|---|---|

### Unverified claims downgraded
- Claim, source locator, missing evidence, and `[UNVERIFIED]` status

### Differentiation gaps
- Underserved gaps and target risks, each tied to cited cells

### Escalations and risks
- `[ESCALATE]`, `STOP`, or `[UNVERIFIED]` items, or `none`

### Next step
- one concrete action
```

Every field above is mandatory. An empty section states `none` with a reason
rather than disappearing.

## Verification before finishing

1. Compare the emitted matrix against `references/competitive-evidence-rubric.md`
   severity grading; fix every BLOCKER, name every WARN inline.
2. Confirm every cell has a source locator or `[UNVERIFIED]`; no cell is blank.
3. Confirm the scope block states deployment mode, edition, pricing unit, and
   snapshot date, and that no two rows are compared across different tiers.
4. Confirm zero superlatives survive without a reproducible public benchmark.
5. Confirm each differentiation gap cites the cells that support it.
6. Confirm residual `[UNVERIFIED]` items appear under escalations and risks.
7. If any check cannot run, mark it `[UNVERIFIED-LOCAL-RUN]` and say so.

## STOP and escalation rules

- `STOP` if asked to scrape authenticated portals, bypass access controls,
  harvest private customer pricing, or collect confidential competitor data.
- `STOP` if asked to fabricate competitor weaknesses, invent undisclosed
  prices, or present unverified slogans as proven facts.
- `STOP` if asked for legal IP, patent-infringement, or antitrust opinions.
- `ESCALATE` if a purchasing or positioning decision depends on non-public
  enterprise quotes, NDAs, or benchmark runs outside scope.
- Escalation payload:
  `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <raw refs> | REQUIRED_DECISION: <text>`

After a STOP, still emit the audit skeleton with the blocked cell marked
`[UNVERIFIED]` and the escalation payload attached; never drop the row.

## Degraded-mode fallbacks and re-anchoring

- If a competitor hides pricing behind "contact sales", record
  `[UNVERIFIED] (custom quote)` instead of interpolating rumors.
- If public docs omit architecture internals or benchmark method, record
  `[UNVERIFIED]` and skip scoring that axis rather than estimating.
- After context compaction or a multi-turn handoff, re-anchor with
  `read_target` on the active normalization rule, snapshot dates, and existing
  `[UNVERIFIED]` tags before changing any ranking or gap claim.
- On a small context window where table rendering drifts, emit tagged lines:
  `TOOL: <name> | ARCH: <summary> | PRICE_LIC: <info> | FRICTION: <level> | STATUS: <status>`
- If corpus search is unavailable, restrict output to explicitly read documents
  and mark the rest of the matrix `[UNVERIFIED] (not inspected)`.

## Fixtures

- `fixtures/trigger-suite.json` — train and validation trigger sets.
- `fixtures/eval-suite.json` — capability, regression, and holdout tasks.
