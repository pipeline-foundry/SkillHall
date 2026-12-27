---
name: photography-shot-planner
description: "Plans original photography shoots: prioritized shot lists, intent, composition, light and location notes, subject consent, equipment constraints and contact-sheet review. Use when a brief needs a practical, consent-aware photo plan that is honest about what has not been shot or seen. Do not use for scene lighting design, palette creation, fictional world visual development, gear purchasing or retouching."
license: MIT
compatibility: "Static editorial planning contract; no capture, editing or file-review capability required."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Photography Shot Planner

Turn a photography brief into a feasible, consent-aware shot plan plus a review method for files you have not seen.

**Status:** LAYER1_ONLY playbook. This is a static planning contract; its effectiveness on real briefs is unmeasured. Never claim a shoot happened, that selects were made, or that files were reviewed.

## Use when / Do not use for

**Use when**
- A brief, subject list or mood note must become an ordered, prioritized shot list.
- A shoot needs consent, access, equipment and schedule constraints turned into an explicit plan.
- A client needs a contact-sheet review method or select criteria before any files exist.
- An existing plan must be stress-tested for feasibility, consent gaps or invented evidence.

**Do not use for**
- Lighting design, set builds or lighting diagrams for a scene.
- Color palettes, illustration systems or fictional world visual development.
- Camera, lens or lighting purchase advice.
- Retouching, grading or editing of supplied images.
- Drafting or paraphrasing model releases or property permissions; route those to counsel.

## Protocol

1. **Lock the brief.** Extract must-have subjects, deliverables, usages, audience, time window, location status, crew and equipment. Record every unknown as an assumption plus the question that resolves it.
2. **Rank by deliverable.** Order shots by what the brief cannot ship without, not by what is easy. Give each shot an intent (what it must prove), composition, light and location note, equipment constraint, and a status: confirmed, conditional (name the condition) or dropped (name the reason).
3. **Do consent arithmetic.** For every identifiable person state who consents, for which uses, how it is recorded, and what happens on refusal. Children, medical, religious and protest settings escalate to guardian or authority routes. Never imply a release you have not seen.
4. **Check the schedule.** Show travel, setup, per-shot time and buffer against the window. If the count does not fit, trim and state the trade-off instead of promising every shot.
5. **Name fallbacks.** For each risky dependency (weather, access, subject availability) state the fallback and its light or access property, not just its name.
6. **Define review, not selects.** Supply a contact-sheet template with columns, select thresholds and a client feedback loop. Label any commentary on files as hypothetical.

## Failure Modes / Anti-Patterns

- **Invented evidence** — naming frames, selects or completion without supplied files. BLOCKER.
- **Consent laundering** — "get consent on the day" with no method, recorder or refusal path. BLOCKER.
- **Permit fiction** — unconfirmed access treated as granted. BLOCKER.
- **Magic schedule** — shot count times setup time exceeds the window with no trim. BLOCKER.
- **Deliverable drift** — no shot actually serves a required usage. BLOCKER.
- **Shot-list stuffing** — long unranked lists that hide the missing priority call.
- **Vibe substitution** — mood prose where composition and light calls are required.
- **Retroactive certainty** — past tense for work that has not happened.
- **Gear shopping** — recommending purchases instead of working within the given kit.
- **Legal drafting** — writing release wording instead of routing it out.

Grade every finding BLOCKER / WARN / INFO against `references/shot-plan-rubric.md`.

## Worked Example

Brief: 90-minute weekend market portrait of a local maker. One body, 35mm, one reflector, permit unconfirmed, two staff subjects, changing cloud cover.

| # | Shot | Intent | Composition | Light / location | Equipment | Status |
|---|---|---|---|---|---|---|
| 1 | Maker at stall, medium | Identify person and business | Waist-up, signage legible behind | Open shade at awning | 35mm, reflector camera-left | Conditional: permit |
| 2 | Hands with product, detail | Prove craft and material | Tight, top-down on hands | Window bounce, tablet diffuser | 35mm, no reflector | Confirmed |
| 3 | Wide stall context | Show scale and walkway | Higher angle, include neighbours | Cloud-diffused, wait for cloud | 35mm | Conditional: permit |
| 4 | Customer interaction | Realism and traffic | Over-shoulder, consent only | Same shade | 35mm | Conditional: consent |
| 5 | Covered-stall fallback | Insurance against rain | Tighter versions of 1 and 3 | Under cover, raise ISO, accept grain | 35mm | Conditional: weather |

Consent: both staff sign an on-camera note at arrival naming intended uses (web, print, social). Refusal drops shots 1 and 4 to silhouettes and wides. Review sheet columns: frame ID, shot, sharpness, expression, exposure, OK/retake, note; the select threshold is sharp at 100 percent with unobstructed signage. No shoot has occurred and no files were reviewed.

## Output Contract

1. Prioritized shot table with intent, composition, light and location, equipment, status, and the condition on every conditional row.
2. Consent and access checklist: who, which uses, how recorded, refusal handling, unresolved items flagged.
3. Schedule arithmetic: travel, setup, shot time and buffer against the window, plus named trims.
4. Fallback per risky dependency, each with its light or access property.
5. Contact-sheet review template with columns, select thresholds and the feedback loop.
6. Assumption list, plus an explicit statement that no shoot occurred and no files were reviewed.

## Verification Before Finishing

- Re-read the brief and confirm every deliverable maps to at least one shot.
- Grade the plan against `references/shot-plan-rubric.md`; zero BLOCKER findings may remain.
- Confirm no sentence implies a shoot, a select or a file review that did not happen.
- Confirm every conditional row names its condition and every dropped row names its reason.
- Confirm schedule arithmetic is shown rather than asserted.
- Confirm consent covers every identifiable person and includes a recorded refusal path.

## STOP / Escalate

- **STOP** and return a provisional plan when access or consent is unresolved, marking those shots conditional.
- **STOP** if asked to claim a shoot occurred or to review files not supplied: give the plan and request the artifacts.
- **ESCALATE** release wording, property permissions and minor-subject or public-crowd questions to qualified review; do not draft them.
- **ESCALATE** when the brief needs a deliverable the kit physically cannot produce: state the gap rather than planning around it silently.

## Degraded-mode fallback

- Missing access details: give confirmed and conditional variants with explicit decision points.
- No contact sheet available: deliver the review template and select criteria instead of selects.
- No artifact, test or measurement available: state that evidence is pending; never claim a live or empirical result.
- Small context or quantized model: emit one plain line per finding as `SEVERITY | shot or section | finding | fix` instead of tables.
- After lost session context: re-read the supplied brief and the current plan before continuing.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
