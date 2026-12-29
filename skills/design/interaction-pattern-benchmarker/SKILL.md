---
name: interaction-pattern-benchmarker
description: Benchmark how 3-8 comparable products implement one precise interaction pattern from supplied screenshots, recordings, or flow notes, producing a step-counted comparison matrix, archetype tradeoffs, and a recommendation tied to our own constraints. Use when comparing a narrow micro-task such as destructive confirmation, date-range filtering, permission priming, or command-palette navigation across products with supplied evidence. Do not use for comparing vendor market positioning, pricing tiers, or feature-set gaps (route to a research competitor skill), for designing a brand-new pattern without reference evidence, for visual brand or illustration critique, or for live scraping of competitor products.
license: MIT
compatibility: Portable agentskills.io/v1 skill; requires Python 3.10+ for the deterministic verifier.
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Interaction Pattern Benchmarker

Benchmark mechanisms, not vibes. Compare how each product performs the same micro-task step by step, including error, keyboard, and recovery states, then map each tradeoff to our constraints.

Honest status: Layer-1 static contract with verifier-backed depth. `scripts/audit_pattern_benchmark.py` is a deterministic verifier, `references/interaction-benchmark-rubric.md` is the domain rubric, and `fixtures/` holds the oracle suites. Empirical effectiveness of the skill itself is unmeasured.

## Inputs Expected

- Target pattern stated as one precise user micro-task, not a theme.
- Supplied evidence per product: ordered annotated screenshots, a click-flow recording with timestamps, or documented flow notes carrying a product and version label.
- Our constraints: risk severity of mistakes, task frequency, device mix, keyboard reliance, accessibility target.
- Requested evaluation criteria (step efficiency, error prevention, discoverability, undo cost).

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, evidence artifacts, and stated constraints.
- `check_ref` to confirm every claimed step, state, or duration is visible in a supplied artifact before counting it.
- `run_verifier` to execute `scripts/audit_pattern_benchmark.py` and record deterministic findings.
- `verify_state` to confirm each claim, tag, and number traces to an artifact locator.
- `emit_report` to deliver the matrix, tradeoff narrative, and recommendation.

## Execution Protocol

1. Write the canonical task script once, as a sequence of user actions with explicit counting rules (what is a click, a keystroke, a typed entry). Every product is measured against that same script.
2. Inventory evidence per product and assign exactly one coverage label: `EVIDENCE_COMPLETE` (target steps plus edge states), `EVIDENCE_PARTIAL` (happy path only), `EVIDENCE_MISSING` (listed without a usable flow). Never infer an unobserved state in either direction; tag it `[UNVERIFIED]`.
3. Build the comparison matrix on measurable dimensions: step count, active-state feedback, error-prevention mechanism, recovery path with duration when shown, progressive-disclosure choice, and observed keyboard cues. Quote a duration only when a timestamp or copy proves it, otherwise `NOT_OBSERVED`.
4. Audit accessibility only from what the evidence shows. A focus ring absent from a mouse-driven capture is `NOT_OBSERVED`, never proof that keyboard support is missing.
5. Group products into mechanism archetypes (friction-before versus recovery-after, immediate versus staged apply) and state the cost each archetype creates: accidental-action rate against expert speed, discoverability against clutter, forgiveness against irreversibility.
6. Recommend options for our constraints, citing which benchmarked tradeoff each option inherits. A majority count is evidence, not a mandate; when our risk profile differs from the sample, name the difference. Mark unverified premises `[ASSUMED]` and open dependencies `[UNRESOLVED]`.
7. Close with one small validation step before build (for example a 5-user prototype test of recovery discoverability and focus order) and record which matrix cells remain unverified.

## Failure Modes and Anti-Patterns

- Products measured against different goals, so the step counts cannot be compared.
- Happy-path screenshots silently promoted to full coverage, or uncaptured states written up as absent behaviours.
- A matrix of adjectives with no measurable dimension and no step counts.
- Descriptive inventory with no tradeoff sentence, leaving the reader unable to choose.
- Majority-wins reasoning applied to a high-stakes or differently shaped task (expert trading terminal transferred to an annual consumer action).
- Asserting an undo duration, keyboard behaviour, or screen-reader behaviour that no artifact shows.
- Leaving `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` in a report presented for decision.

## Worked Example

Brief: "Compare how four products handle deleting a project and recovering it."

Canonical task: delete a project, notice the mistake, recover if the product allows it. Counting rule: one click per pointer activation, one keystroke per key press.

Coverage: Alpha `EVIDENCE_COMPLETE` (type-to-confirm modal, 12-item impact warning, post-confirm state). Beta `EVIDENCE_COMPLETE` (trash icon, toast with Undo and a visible 8 second timer). Gamma `EVIDENCE_PARTIAL` (confirm modal captured, post-confirm outcome absent). Delta `EVIDENCE_MISSING` (listed, no flow evidence).

Matrix excerpt: Alpha two clicks plus typing, friction-before, irreversible. Beta one click to delete and one to undo, recovery-after, 8 second window. Gamma two clicks, generic confirmation without impact summary, recovery `[UNVERIFIED]`. Keyboard cues `NOT_OBSERVED` for all four.

Tradeoffs: friction-before nearly eliminates accidental deletion but taxes every intentional delete and gives no forgiveness after confirmation; recovery-after is faster but fails users who notice the mistake after a short window.

Recommendation for our dashboard (medium blast radius, frequent expert use, keyboard-heavy): one-click confirm showing the dependent-item count plus a 30 second Undo toast, with the duration marked `[ASSUMED]`, then a 5-user prototype test on recovery discoverability and focus order.

Fixture check: `fixtures/interaction-good.md` passes with exit code 0; `fixtures/interaction-bad.md` fails closed with `majority-mandate`, `missing-canonical-task`, `missing-evidence-coverage`, `unsupported-negative-claim`, and `placeholder` blockers.

## Output Contract

- Canonical task script with explicit step-counting rules.
- Evidence coverage table assigning `EVIDENCE_COMPLETE`, `EVIDENCE_PARTIAL`, or `EVIDENCE_MISSING` per product.
- Comparison matrix across step count, active-state feedback, error prevention, recovery, disclosure, and observed keyboard cues, with `[UNVERIFIED]` and `NOT_OBSERVED` tags.
- Archetype and tradeoff summary naming the cost of each mechanism.
- Recommendation set for our constraints, with `[ASSUMED]` and `[UNRESOLVED]` tags and one pre-build validation step.

## Verification Before Finishing

- Run `python scripts/audit_pattern_benchmark.py <report.md> --format text --dry-run` and confirm exit code 0: canonical task present, coverage labels per product, at least three matrix dimensions, archetype tradeoff, recommendation, tagged unverified claims, no majority mandate, no placeholder.
- Re-run with `--format json` for a machine-readable finding list to attach to the report.
- Confirm each cited path exists: `scripts/audit_pattern_benchmark.py`, `references/interaction-benchmark-rubric.md`, `fixtures/interaction-good.md`, `fixtures/interaction-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.
- Confirm the report file is UTF-8 without BOM, since the verifier fails closed on a BOM.

## Stop / Escalate / Degraded Mode

STOP before counting steps or states that the supplied evidence does not show; tag them `[UNVERIFIED]` and cap the benchmark scope instead of filling gaps.

ESCALATE to an accessibility specialist when no supplied evidence shows keyboard or screen-reader behaviour and the pattern touches a high-risk flow, and to legal or clinical review when the target is a regulated consent or financial decision flow.

ESCALATE with `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>` when a decision cannot be made from the evidence.

**Degraded mode:** with fewer than three evidenced products, label the report `LIMITED_SAMPLE_BENCHMARK` and avoid any industry-consensus claim; when screenshots omit timing, report `NOT_OBSERVED` rather than a guessed duration; when evidence is desktop-only and our target is mobile, separate desktop tradeoffs from mobile implications and flag the transferability gap. After context compaction, re-read the brief and evidence ledger, then re-confirm counts with `verify_state` before changing any finding.

## Gotchas

- Presence of a confirmation step is not error prevention: a generic "Are you sure?" carries almost no information and is routinely clicked through.
- An expert-frequency pattern is a poor transfer source for low-frequency, irreversible actions; the compensating backend checks are what make the friction omission safe.
- Copy interaction structure and observed mechanics only; never reuse distinctive visual branding or dark-pattern copy from a competitor capture.
