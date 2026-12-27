---
name: compendium-disclosure-planner
description: "Restructures oversized multi-topic research compendia into a compact decision brief plus one-level appendix files with explicit load triggers and source-preserving locators. Use when a research effort has produced hundreds of pages or tens of thousands of tokens of notes and synthesis that cannot be loaded together without context dilution. Do not use for conducting new research on a fresh topic (route to a deep-research protocol skill), linting heading typography on a normal-length essay, or writing code modules."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "progressive-disclosure,compendium-structure,context-efficiency,evidence-ledger,research-navigation"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# compendium-disclosure-planner

Turn an oversized research compendium into a **lean decision brief** plus **one-level evidence appendices** loaded only when a specific sub-question demands them. Every number, quote, and conflict survives the split.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`. Static lint plus the domain rubric in `references/compendium-disclosure-rubric.md` define the contract. No empirical 2x2 evaluation exists for this revision, so context-efficiency and reader-comprehension lift are unmeasured.

**Use when**
- A research output spans hundreds of pages or tens of thousands of tokens and cannot be loaded whole.
- Multiple consumers (executive, engineer, analyst) need different slices of one evidence base.
- Notes were collected over months and now need decision-question structure.
- A citation set must survive compaction without ID drift or silent conflict resolution.

**Do not use for**
- Conducting new research on a fresh topic, or gathering fresh sources.
- Copy-editing, heading typography, or formatting a normal-length essay.
- Cross-chapter consistency auditing of a manuscript (route to a consistency auditor).
- Writing or refactoring code modules.

## Inputs

- The compendium text or a folder of notes with headings and citations.
- The decision questions the compendium must answer, and the consuming roles.
- Budgets: Core Brief token cap and per-appendix cap (defaults below).
- An output directory. Without one, deliver an inline file-by-file plan.

## Protocol

### 1. Cluster by decision question, not chronology

Inventory every section and note, then cluster into 3-7 orthogonal sub-questions or decision dimensions. Grouping by collection order scatters one question's evidence across the deliverable; grouping by question keeps it in one slice.

### 2. Build the two-tier architecture

**Core Brief** (default cap <= 2,000 tokens / ~1,400 words, unless the user overrides): one answer per decision question, key quantitative findings with `[S#]` IDs, `[CONTESTED]` flags, and an **Appendix Router** table.

**Appendices**, one level deep only: all appendix files sit directly inside one declared appendices folder. One file per sub-question with a descriptive kebab-case name (`q1-standards.md`, `api-auth-ttl.md`), never `notes.md`.

### 3. Attach load triggers

Each router row states a concrete condition: "Load `appendices/q3-latency.md` ONLY when comparing latency budgets or interpreting the percentile table." A router without conditions is a full index and progressive disclosure collapses. Add a table of contents to any appendix over 100 lines.

### 4. Keep one canonical source register

One register file holds every full entry: ID, title, URL or DOI, tier, version or date. Every `[S#]` used anywhere resolves uniquely there. Never keep per-appendix bibliographies: IDs drift and the same ID ends up pointing at different papers.

### 5. Separate evidence from inference, and never launder a conflict

Inside each appendix, keep quoted numbers in marked finding blocks with locators, and keep interpretation in a `Synthesis Note` labeled `SYNTHESIS-INFERENCE`. Preserve `[UNVERIFIED]` and `[CONTESTED]` tags from the source. If the raw compendium says 3600s and 1800s, both survive and the brief carries the conflict. Do not average, do not pick the newer one unless the register records a dated authoritative revision.

### 6. Write the manifest and budget ledger

The manifest lists every output file, its line count, its estimated tokens (`chars/4`), its load trigger, and which original sections folded into it. Account for every original section: either mapped into the brief, mapped into a named appendix, or listed under omitted non-decision material with a reason. Only pure duplicate boilerplate is omittable.

### 7. Verify structure before reporting

Check the brief against its cap, each appendix against its cap, folder depth, TOC presence on long files, orphan `[S#]` IDs, duplicate register IDs, broken relative links, and that every contested value still carries its flag. Use the rubric as the grader.

## Failure Modes and Anti-Patterns

| Failure | Symptom | Fix |
| :--- | :--- | :--- |
| Silent conflict resolution | Brief reports one of two conflicting values | Keep both, flag `[CONTESTED]`, or record a dated supersession |
| Chronology clustering | Question Q2's evidence scattered over four slices | Recluster by decision question |
| Vacuous triggers | "Load when relevant" | Name the sub-question and the comparison it serves |
| Register sprawl | Bibliography per appendix | One canonical register |
| Orphan citation | `[S7]` in brief, nothing in register | Resolve before reporting |
| Depth creep | `appendices/q2/raw/x.md` | Flatten to one level |
| Budget theatre | Estimate from a different revision than shipped | Measure the file you send |
| Source mutation | Original compendium overwritten | Write to a new declared output set |

Full severity grading (BLOCKER / WARN / INFO), checklist, and edge cases live in `references/compendium-disclosure-rubric.md`.

## Worked Example

Compendium of five topics, ~35,000 tokens, sources `[S1]`-`[S22]`; user caps the brief at 800 tokens and sets a hard limit of two topic appendices.

- **Tree:** `MANIFEST.md`, `core-brief.md`, `source-register.md` at root; `appendices/api-limits-auth.md`, `appendices/reliability-and-pricing.md`. Putting the register at root keeps `appendices/` at exactly two topic files, which satisfies the cap under either reading; state the choice.
- **Rate limits (A):** Tier 1 100 req/min, Enterprise 1,000 req/min; S1 and S2 agree. In brief as aligned.
- **Auth TTL (B):** S3 says 3600s, S4 says 1800s, unresolved upstream. Brief carries both with `[CONTESTED]`; no averaging, no silent pick.
- **Retry jitter (C) and seat minimums (E):** folded into the reliability/pricing appendix with locators.
- **Transcripts (D):** 40 pages of scheduling chatter, no findings, logged as omitted non-decision material with the reason.
- **Result:** brief ~520 estimated tokens inside the 800 cap, two appendices, one register, zero orphan IDs.

## Output Contract

- `MANIFEST.md` — files, token estimates, load triggers, original-section mapping, omission log.
- `core-brief.md` — one answer per decision question, `[S#]` citations, `[CONTESTED]` flags, Appendix Router table.
- `appendices/<topic>.md` — one level deep, TOC above 100 lines, finding blocks with locators, labeled synthesis notes.
- Source register file — canonical `[S#]` entries, no duplicates.
- Structural verification report — brief vs cap, appendix max vs cap, depth, orphan and duplicate IDs, broken links.
- Status tags on every material claim (`ALIGNED`, `[CONTESTED]`, `[UNVERIFIED]`, `[UNRESOLVED]`).

## Verification Before Finishing

Cite `references/compendium-disclosure-rubric.md` and walk it explicitly:

1. No BLOCKER condition remains open.
2. Every `[S#]` resolves uniquely; duplicates and orphans are zero.
3. Every upstream conflict is still contested downstream.
4. Depth is one level; names are descriptive.
5. Every appendix has a non-vacuous trigger.
6. Every omitted section is logged with a reason.
7. Budgets are measured on the shipped files.
8. Original compendium is untouched.

Record each check as pass or fail with the locator you inspected. A check you did not run is `[UNVERIFIED]`, not a pass.

## STOP and Escalation

STOP and escalate instead of guessing when:

- The brief budget is smaller than the number of must-answer questions.
- Two authoritative sources conflict and no dated supersession is recorded, and the user wants a single answer.
- A decision question has no supporting evidence anywhere in the compendium.
- The appendices folder already contains files that would be overwritten.
- The requested structure would require nesting deeper than one level.
- Unique numeric evidence can only survive by exceeding a stated cap.

Emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION: <owner and choice>`. Never drop unique findings to hit a budget; move them and report the overrun.

## Degraded-Mode Fallback

- **No output path:** emit complete file-by-file blocks separated by `FILE: <relative-path>` headers.
- **Compendium larger than the context window:** index headings and citation IDs into a running ledger first, process one cluster per pass, and re-anchor on the manifest between passes.
- **Long appendices unavoidable:** split along sub-question boundaries, still one level deep; never drop the TOC.
- **After compaction or session resume:** re-read the inputs and the shipped deliverable, restate the manifest state, and confirm tags before changing findings.
- **No stable source IDs upstream:** assign `[S#]` in collection order, record the mapping in the register, and flag that IDs are locally assigned.
