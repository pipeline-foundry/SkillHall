---
name: story-canon-ledger-writer
description: "Builds and updates a compact, versioned story canon ledger that keeps character facts, timelines, world rules, and open threads citable by chapter provenance so drafting can resume after context loss. Use when writing a long novel, serial fiction, or multi-author worldbuilding project across many sessions where the manuscript exceeds the context window, when re-anchoring after compaction on a saved ledger file, or when tracking retcon scope and unreliable-narrator knowledge gaps. Do not use for auditing a finished manuscript for inconsistencies from scratch (route to writing/consistency-auditor), structuring plot beats or act arcs (route to arts/narrative-structure-editor), or line-editing prose."
license: MIT
compatibility: "Any harness able to read and write plain UTF-8 text files; no network access, no external packages."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "story-canon,continuity-ledger,worldbuilding-state,context-reanchor,serial-fiction"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Story Canon Ledger Writer

Keep the world's settled state outside the model's memory. The ledger is a small, versioned, chapter-cited packet of what is true, who believes what, what the rules permit, and what is still hanging open. Every update re-anchors on the file on disk, never on recollection.

Honest status: `LAYER1_ONLY`, `depth_tier: playbook`. This protocol is a static contract. Its accuracy, its survival under smaller or quantized models, and its net time savings are unmeasured for this revision. Treat any effectiveness claim as untested.

## Use when

- Drafting a long novel, serial, or shared-world project across sessions where the full text no longer fits in context.
- Resuming after a compaction or a new session and needing the current story state before writing the next scene.
- Tracking which characters know which secrets versus what the reader knows.
- Recording an author retcon with an explicit effective chapter range.
- Keeping a ledger inside a token budget by splitting active rows from archived ones.

## Do not use for

- Auditing a finished manuscript for plot holes from scratch; that is a full-corpus read, not a ledger update.
- Planning act structure, beats, or narrative arcs.
- Line-editing prose, dialogue rhythm, or voice.
- Writing blurbs, query letters, or cover briefs.

## Inputs

- New or changed source material: chapters, scenes, or author notes, each with a chapter or scene identifier.
- The existing ledger file on disk, if one exists, read again in this session.
- The author's declared canon hierarchy (published text > outline > character claim).
- An active-packet size budget, for example 1,200 tokens, plus the archive file path.

If the hierarchy or the budget is absent, state the default you are assuming in the ledger header and proceed.

## Protocol

1. **Re-anchor before update.** If a ledger file exists, read it from disk in sequential line ranges until the last row is seen, and record its version label (`L-001`, `L-002`, ... as a ledger counter distinct from the package version) and the last chapter covered. Never update from conversational memory after a compaction.
2. **Keep four canon tables, each row cited by chapter.** (a) *Character facts*: character id, canonical value, truth tag, established chapter, last touched chapter. (b) *Timeline and location clock*: story chronology date and reading-order chapter number as separate columns, per-POV location, `FLASHBACK` placement tags. (c) *World rules*: exact numeric limits with unit, source chapter, and effective range. (d) *Open threads*: thread id, planted chapter, last touched chapter, payoff plan.
3. **Separate narrated fact from spoken claim.** A line of dialogue is a `CHARACTER_CLAIM`, not truth. Store the observed narration beside the claim and note who heard it, so deception plots and dramatic irony survive instead of being flattened into false errors.
4. **Scope every retcon explicitly.** Author-approved changes go to a retcon log as *old value (chapter) -> new value (chapter) | effective range | author confirmed*. When the change applies "from Chapter N onwards", scenes before N are still judged by the old rule.
5. **Split active packet from archive.** Keep characters present in the last or next chapters, permanent rules, and one-line dormant-thread watch entries in the active file; move inactive characters and retired history to the archive with a pointer. Exactly one owner row per character at all times.
6. **Reconcile before writing.** Confirm active plus archived counts equal the prior total unless an explicit merge log explains the delta; confirm every open thread references a known id; confirm every row has a non-empty locator; estimate the active packet at characters divided by four against the budget.
7. **Emit the session brief.** At the top of the active file, in ten lines or fewer: current story day and location for the main POV, physical condition including which side, who currently believes what false claim, active constraints such as cooldowns and retcon effective points, and the immediate open crisis.

## Failure Modes and Anti-Patterns

| Failure | What it looks like | Guard |
| :--- | :--- | :--- |
| Memory overwrite | Ledger rebuilt from a summary; rows silently vanish | Read the disk file first; back up before writing; reconcile counts |
| Rumor as canon | A character's lie appears as settled fact | Truth tag required on every row; promotion needs narration or an author note |
| Retcon scope creep | Old rule applied after its replacement, or the reverse | Effective range on every retcon row; unresolved scope escalates |
| Unplanned resolution | Ledger asserts a payoff the author never wrote | Default to `[UNPLANNED-OPEN]` |
| Synopsis creep | Scene prose accumulates in the ledger | Store constraints and locators only |
| Duplicate ownership | Same character in active and archive with different states | Move the row on return; never copy |
| Belief flattening | Two POV beliefs merged into one "disputed" cell | One row per believing owner |
| Silent dormancy | A thread quietly disappears from the watch list | Dormancy yields a compact watch line, never a closure |

## Worked Example

Input: ledger `L-004` covers Chapter 10. Chapter 11 narrates two `fold` jumps one hour apart, each 40 km, and Kael lies to Voss about the key's location. A Chapter 12 author note approves a `fold` cooldown of 4 hours "effective Chapter 12 onwards".

Resulting `L-005`:

- World rules: cooldown 4 hours, effective Chapter 12+, non-retroactive, author confirmed; declared per-hop range unchanged at 50 km.
- Rule audit: Chapter 11 predates the effective point, so the old 12-hour cooldown governs; a one-hour interval is below it, so the scene is flagged as a violation candidate. The distance check passes, because 40 km per hop is under the 50 km per-hop limit even though the total is 80 km.
- Characters: Kael's statement about the key is a claim known to be false, tagged as such and kept away from settled truth; Voss holds a deceived belief; the real location stays unresolved.
- Author is given repair options and chooses none of them yet.

## Output Contract

- **Header**: ledger version label, last chapter covered, estimated active size against budget, ten-line session brief.
- **Character table** with truth tags (`CONFIRMED_CANON`, `CHARACTER_CLAIM`, `CHARACTER_BELIEF`, `RUMOR_UNVERIFIED`) and chapter locators.
- **Dual-axis timeline** separating chronology date from reading position, with `FLASHBACK` tags and physical-state notes.
- **World rules table** with units, source chapters, and effective ranges.
- **Open threads** with planted and last-touched chapters, plus compact dormant watch lines.
- **Retcon log** and an unresolved-conflict block for anything lacking author confirmation.
- **Archive pointer** naming the archive file and the reconciled row counts.
- `[UNRESOLVED]` on any material claim lacking evidence.

## Verification Before Finishing

Grade the output against `references/canon-integrity-rubric.md` before reporting. Minimum gate:

1. Prior version was read from disk and its rows are accounted for; counts reconcile or the merge log explains the difference.
2. Every row has a truth tag and a locator; no claim was promoted without evidence.
3. Every retcon states an effective range and an author confirmation.
4. Flashbacks are placed on the chronology axis, not reported as travel conflicts.
5. Active packet estimate is within the stated budget.
6. Re-anchor brief is ten lines or fewer and names the open crisis.
7. Zero BLOCKER findings from the rubric. Report WARN and INFO findings explicitly rather than fixing them silently.

## STOP and Escalate

Emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <chapter locator> | REQUIRED_DECISION: <owner and choice>` and halt when:

- The only available state is memory after a compaction and the disk ledger cannot be read.
- A retcon's effective scope is ambiguous and the ambiguity decides whether a past scene is legal.
- Two source artifacts contradict each other and no canon hierarchy resolves them.
- The user asks to overwrite the ledger from recollection to save tokens, or to resolve an open thread the author has not planned.
- A truth tag would have to be promoted on inference alone.

Never invent a payoff, a rule value, or an author decision to clear a blocker.

## Degraded Mode and Post-Compaction Re-Anchor

- **Summaries without full text**: tag provenance as summary-derived and recheck exact figures against the chapter before treating a row as fixed.
- **No write access**: emit the full updated ledger inline inside a labeled block marked `INLINE_ONLY_NOT_WRITTEN`.
- **Small context window**: update one table per pass, print plain lines instead of tables, and state which tables remain stale.
- **Retrieval or read failure**: report the failure and the last verified version label; do not guess at rows.
- **After compaction or session resume**: read the active sources and the saved deliverable from disk, restate the version label and last chapter covered, and confirm counts before changing any finding.
