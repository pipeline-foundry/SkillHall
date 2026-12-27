---
name: comic-script-panel-writer
description: "Converts a prose scene, beat sheet, or plot outline into a letterer-aware comic book script: page groups, panel-by-panel camera-visible action, page-turn reveal placement, and per-balloon word-count budgets. Use when you have narrative material in prose or outline form and need an executable panel script that a penciler, inker, and letterer can stage without crowding art or spoiling a page turn. Do not use for final page layout, gutters, or panel borders (route to arts/comic-page-designer); unbroken prose fiction drafting or line editing (route to writing/fiction-scene-editor); finished illustration or thumbnail rendering; or live-action camera coverage and lens planning."
license: MIT
compatibility: "agentskills.io/v1 portable contract; requires read_target, propose_diff, write_artifact, emit_report capabilities only"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
  category: "writing"
  tags: "comic-script,panel-breakdown,lettering-budget,page-turn,sequential-art"
---

# Comic Script Panel Writer

A comic page is read by three craftspeople at once: the artist staging bodies inside a fixed panel box, the inker committing those shapes to a grid, and the letterer fitting words into the negative space that remains. The script is the only artifact they all share, so every line must answer one question: *what can a camera see, and what can a balloon hold, in this box, on this page, right now?*

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`. The protocol and rubric are static-verified contract text only. No measured task lift exists for this revision and none is claimed. Treat the numeric budgets as defensible editorial conventions, not empirically proven optima; state them to the user as conventions when they matter.

## Use when

- A scene exists as prose, beat sheet, or episode outline and must become panel-by-panel script pages.
- A page-turn reveal, cliffhanger, or splash must be positioned inside a fixed page count.
- Draft balloons exceed lettering budgets and must be condensed or re-cut into extra panels.
- An existing panel script contains unphotographable interiority, duplicate framing, or unlabelled caption/SFX usage.

## Do not use for

- Grid math, gutter widths, bleed, or trim mechanics as a layout deliverable; route to the page-designer craft.
- Prose voice, pacing, or line editing of the underlying fiction; route to the prose-scene craft.
- Rendered art, thumbnails, color script, or cover typography.
- Screenplay formatting, lens choice, or live-action coverage.

## Inputs

Require, and mark missing items `[UNRESOLVED]` rather than inventing them:

1. Source narrative (prose file, beat list, or outline) in readable form.
2. Page count and panel target per page; trim size if it constrains balloon width.
3. Character roster with established visual identifiers (hair, build, coat, scar) that must stay consistent.
4. Any fixed structural demand: reveal page, mandatory splash page, advertising page, final-page hook.
5. Tone and POV owner of the scene — the camera must sit somewhere a body can stand.

## Protocol

1. **Read the source twice and extract beats first.** List beats as `B1..Bn` with the dramatic action each one performs. Panel count is derived from beat count and page count, never the reverse. Write the beat list into the header so later cuts are auditable.
2. **Assign the page-turn reveal before drafting any panel.** Decide the single image that ends a *verso* (left, even-numbered) page and the payoff that opens the following recto page. The reveal panel must be the bottom panel of that page. A reveal in the bottom row of a recto page is throwaway, because the reader's eye leaves the spread before the next page turn is forced.
3. **Allocate pages to beats.** Target 4-6 panels per page; a splash or a 2-3 panel page is earned only by a reveal or a silent establishing beat, and the page budget must show where the other pages absorb the missing panels.
4. **Stage each panel in present tense, camera-visible only.** Write location detail needed *now*, character blocking, expression, key prop position, and light/time cue. If a sentence cannot be photographed, it is not panel action.
5. **Convert interiority deliberately.** Remembering, deciding, and feeling are rendered as (a) an explicit `CAPTION`, (b) a flashback panel, or (c) observable physical behaviour — never as narrated thought inside an action paragraph.
6. **Vary framing across the sequence.** Tag each panel with its flow role — `ESTABLISH`, `REACTION`, `INSERT`, `REVEAL`, `TRANSITION` — and forbid two adjacent panels that repeat the same shot size and the same screen direction without a stated reading reason.
7. **Count every balloon before writing the next page.** Per balloon: target <= 25 words, hard cap 35. Per panel: at most 2 balloons on a small panel, at most 3 short balloons on a large one. Speaker names uppercase; parentheticals one short adverb at most; `CAPTION`, `SFX`, and screen text labelled distinctly.
8. **Split, do not squeeze.** A balloon over target becomes two balloons across two panels via `propose_diff`, or loses words. Never reduce type size or let text cover a face, a reveal, or an inked silhouette.
9. **Reconcile the header.** Total pages, panels per page, beats mapped, balloon maxima, and reveal location must all agree with the body before the script leaves your hands.

### Budget table

| Element | Target | Hard limit | Failure it prevents |
| :--- | :--- | :--- | :--- |
| Words per balloon | 25 | 35 | Letterer shrink-wrap, unreadable type |
| Balloons per small panel | 1-2 | 2 | Art completely hidden behind text |
| Balloons per large panel | 2-3 short | 3 | Speaker ambiguity in crowded staging |
| Panels per page | 4-6 | 7 | Grid too fine to read on paper |
| Dialogue beats per panel | 1 exchange | 1 exchange | Reader loses who is speaking |
| Panels between framing repeats | 2 | none | Flat, motionless sequence |

## Failure modes and anti-patterns

| Anti-pattern | Symptom | Correction |
| :--- | :--- | :--- |
| **Camera blindness** | Panel action says "she realizes", "he remembers", "the room feels wrong". | Convert to visible behaviour, prop, or a labelled `CAPTION`. |
| **Balloon wall** | A 40-60 word speech crammed into one balloon or one panel. | Split across panels with `propose_diff`; escalate condensation to the author. |
| **Reveal waste** | The reveal sits on a recto bottom panel or mid-page. | Move it to the bottom of the verso page that precedes the payoff. |
| **Twin framing** | Consecutive panels are the same medium shot of the same speaker. | Alternate into insert, over-shoulder, or reaction shot. |
| **Orphan caption** | A caption explains what the drawing already shows. | Delete the caption; captions narrate only what no panel can depict. |
| **Splash inflation** | Full-page splashes used for ordinary action. | Reserve splashes for reveals and give the reclaimable panels to crowded beats. |
| **Silent-lettering gap** | A silent page with no explicit "zero balloons" note. | State zero balloons so the letterer inserts nothing. |
| **Compressed geography** | Three distinct locations collapsed into one panel. | Give each location its own panel or a labelled location slug. |
| **Unattributed crowd** | Four speakers in one panel with no attribution. | One speaker per panel, or freeze the extras into reaction. |

## Worked example

Input beat: *"Detective finds a dropped brass key with initials M.V.; suspect enters and reaches for his gun; detective raises the key."* Page count 2, panel target 4 per page.

- Page 1, panels 1.1-1.3: establishing alley window, close insert of a hand sweeping receipts, medium of the detective crouched by the counter base. `CAPTION` (9 words) carries the time-place logic the art cannot.
- Page 1, panel 1.4 — bottom panel, `REVEAL`: insert of the key lifted into lamplight, `M.V.` centred, no text overlapping the object. This is the page turn.
- Page 2, panels 2.1-2.3: suspect freezes in the doorway, two-shot as his hand drifts to the coat pocket (16-word line), close on the bulging pocket (7-word off-panel line).
- Page 2, panel 2.4: medium wide, key held up, suspect's hand frozen. 3 words — `Looking for this?`.
- Header check: 2 pages, 8 panels, 0 balloons over 25 words, 0 over 35, reveal at 1.4 on the verso.

Note what the example does *not* do: it does not describe what the detective is thinking, does not repeat the counter framing twice in a row, and does not spend the page turn on a moment the next page cannot pay off.

## Output Contract

1. **Header block** — scene or story title, total page count, panel count per page, trim assumption, `[ASSUMED]` tags on any defaulted parameter, beat-to-panel map.
2. **Page blocks** — `PAGE N` heading, then `PANEL N.M` per panel with a flow role tag and camera-visible action in present tense.
3. **Lettering blocks** — per panel, `SPEAKER (DIALOGUE)` / `CAPTION` / `SFX` / screen text, each with its word count in parentheses.
4. **Budget and page-turn report** — balloons over 25 words (target breach), balloons over 35 (hard breach and why it stayed), balloons per panel maximum, reveal panel location, panel-count per page against target.
5. **Status tags** — `[UNRESOLVED]` on any missing input, `[ASSUMED]` on any defaulted format parameter, `[ESCALATE]` lines for blocked decisions.
6. **Escalation block** — when any blocker fires: `[ESCALATE] REASON: <blocker> | EVIDENCE: <source locator or panel id> | REQUIRED_DECISION: <owner and options>`.

## Verification before finishing

Run this checklist against the produced script and report it explicitly, loading `references/panel-script-rubric.md` for severity definitions and edge cases:

1. No panel action contains an unphotographable internal state; every interiority instance is a labelled `CAPTION`, flashback, or visible behaviour.
2. Zero balloons over 35 words; every balloon over 25 is either split or justified in the report.
3. Balloon-per-panel counts respect the small/large panel limits on every page.
4. The reveal panel is the bottom panel of the verso page that precedes its payoff.
5. No two adjacent panels repeat shot size and screen direction without a stated reason.
6. Header totals equal body totals: pages, panels, beats covered, reveal location.
7. Every `[ASSUMED]` and `[UNRESOLVED]` tag in the body also appears in the report.
8. Fixture discipline: keep `fixtures/trigger-suite.json` and `fixtures/eval-suite.json` intact and passing; never edit an oracle or assertion to make a failing draft look correct.

## STOP and escalation

- **STOP** if a source beat cannot be staged within the panel budget at any density — emit an overflow list and the minimum page count that would work. Do not silently drop a beat.
- **STOP** if dialogue must run over 35 words uninterrupted and cannot split without destroying meaning — return the passage with a condensation request and the word ceiling.
- **STOP** if the requested reveal position contradicts a fixed advertising page or supplied layout, and escalate the conflict.
- **ESCALATE** to the editor when the page-turn reveal must move, when a beat is cut for space, or when a mandatory splash consumes panels another beat needs.
- Never label an unmeasured quality claim as verified; no passing lint substitutes for editorial judgement.

## Degraded mode and re-anchoring

- **No trim size or page count supplied:** default to 6.625 x 10.25 in trim and 4-5 panels per page, tagged `[ASSUMED: format default]`, and say the default out loud in the report.
- **No panel target supplied:** derive 4-6 panels per page from beat density and state the derivation.
- **Silent or atmospheric passages:** write visual-only panels and state `zero balloons` explicitly.
- **Multi-thread source (3+ parallel scenes):** script one POV thread per page and label each cut with a location/time slug, or request the primary focus before drafting.
- **Small-context or degraded model run:** emit one page at a time, print the balloon count inline per panel, and re-state the reveal target on every page so the constraint is never lost.
- **Post-compaction or resumed session:** re-anchor by reading the source and the saved draft on disk, re-derive the beat map and reveal location from that draft, and confirm the header totals before writing new pages. Never continue from remembered state.