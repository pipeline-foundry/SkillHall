---
name: error-state-recovery-writer
description: "Writes user-facing error, empty, permission-denied, offline, and partial-failure states that state what happened in plain language, tell the truth about preserved input, and offer exactly one real recovery action. Use when authoring or reviewing a UI state where something went wrong or nothing is shown yet and the user needs a clear next step. Do not use for developer-facing API error catalogs (writing/error-catalog-writer), multi-step form journeys (design/form-flow-designer), marketing or hero microcopy (writing/product-microcopy-architect), WCAG markup auditing (design/wcag-a11y-auditor), or personal-data scrubbing (security/personal-data-scrubber)."
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "error-copy,empty-states,recovery-actions,plain-language,input-preservation"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Error State & Recovery Writer

Every state answers three questions in plain words: what happened, what happened to the user's work, and what to do next. States are classified before they are written, so a first-run empty screen never reads like a failed save and a permission wall never reads like a network blip.

Scope: user-facing strings and state structure for a supplied screen, flow, or copy set. This skill writes and reviews text and state logic; it does not change product behavior, and it never claims a recovery path the product does not ship.

## Use when
- Writing or revising copy for error, empty, permission-denied, offline, rate-limit, or partial-success states.
- Auditing an existing message set for blame, raw exception leakage, dead ends, or false "we saved your work" claims.
- Splitting one vague message into correctly distinct states, or writing short (toast, inline) and long (full page) variants.
- Deciding whether a state is release-ready against `references/error-state-recovery-rubric.md`.

## Do not use for
- Developer-facing API error-code catalogs and status-code reference tables — route to `writing/error-catalog-writer`.
- Multi-step form journeys, validation sequencing, and step gating — route to `design/form-flow-designer`.
- Marketing, hero, or upsell microcopy — route to `writing/product-microcopy-architect`.
- Markup-level accessibility auditing (labels, ARIA, heading order) — route to `design/wcag-a11y-auditor`.
- Scrubbing personal or secret data out of artifacts — route to `security/personal-data-scrubber`.

## Inputs
- State trigger, technical cause (or its absence), affected screen or component, and the user action that failed.
- Whether user input exists, whether the product preserves it, and which recovery paths actually ship (retry, edit, request access, contact, browse).
- Length limits per surface, brand voice constraints, localization constraints, and any existing copy for the state.

## Protocol
1. **Classify before writing.** Assign each state exactly one class: first-run empty, filtered empty, validation error, permission-denied, offline, server error, rate-limited, or partial success. Two states that need different recovery actions never share one message.
2. **State what happened.** One short headline plus one or two sentences. Name the outcome in the user's terms. Never use stack traces, exception class names, SQL, file paths, function names, or a bare status code as the message; a status code may only appear alongside a plain sentence and a support reference.
3. **State the data outcome truthfully.** Say whether input was preserved, saved as a draft, queued, or lost. If the product discards input, do not soften it — flag it and require the behavior change.
4. **Give one primary action.** Verb-first label that matches what the product does: Retry, Clear filters, Request access, Save draft, Browse items, Go back. At most one secondary action. Loading saved items from a URL, for example, means the filters survived and the copy must say so rather than promising a fresh start.
5. **Match tone to stakes.** Calm and specific. No exclamation stacking, no "Oops", no mascot voice on money, deletion, or access loss. No apology paragraph standing in for a fix.
6. **Set the announcement expectation for handoff.** Note live-region politeness: polite for routine failures, assertive only for blocking states that interrupt the current task. This is a note to implementation, not markup.
7. **Produce variants only where surfaces differ.** A toast, an inline field error, and a full page cannot share one string; each variant must keep cause, outcome, and action intact.
8. **Grade and emit.** Apply `references/error-state-recovery-rubric.md`, record severity per finding, and emit the Output Contract table with an explicit status for every state.

## Failure Modes / Anti-Patterns

| Failure mode | Symptom | Flag |
| :--- | :--- | :--- |
| Generic-only message | "Something went wrong." with no cause and no action | `VAGUE_ERROR` |
| Raw exception leakage | Exception class, stack frame, SQL, internal identifier in user text | `RAW_ERROR_LEAK` |
| Blame copy | "You did something wrong", "Invalid input!" | `BLAME_COPY` |
| Dead end | Recoverable failure offers only OK/Dismiss/Close | `DEAD_END_STATE` |
| False preservation | Says the work is saved while the product discards it | `INPUT_LOSS_RISK` |
| Collapsed states | First-run empty merged with filtered empty; permission merged with validation | `MIXED_STATE` |
| Blind retry after partial success | "Retry" re-sends items that already succeeded | `DUPLICATE_RISK` |
| Invented affordance | Copy promises a Request-access or contact route that does not exist | `INVENTED_PATH` |

Anti-patterns to reject on sight: "We're sorry for the inconvenience" as the entire message; "Please try again later" with no time or condition; promising a fix "soon" without verified backend behavior; using an error state to promote another feature; attaching a support-routing link where a retry would simply work.

## Worked Example

Input: a saved-items list page. Filters live in the URL. A save action fails with `TypeError: Cannot read properties of undefined (reading 'id')` at `app.js:44`, and the form clears on failure.

Output rows (abridged):

- First-run empty — "No saved items yet." / "Save any item to build your list." / primary **Browse items** / READY.
- Filtered empty — "No matches for these filters." / "Your filters are still applied." / primary **Clear filters** / READY.
- Server error on load — "We could not load your saved items." / "Your filters are still in the address, so nothing was lost." / primary **Retry** / READY.
- Permission denied — "This page needs the billing-admin role." / names the role owner / primary **Request access** / READY only if the route ships.
- Save failure — `RAW_ERROR_LEAK`: drop the `TypeError` and `app.js:44`; headline "We could not save your item", primary **Retry**, support reference code. `INPUT_LOSS_RISK` because the form clears on failure, so the state is `NEEDS_INPUT` until input preservation ships.

## Output Contract

1. **State Classification table** — state class, trigger, affected component, evidence locator.
2. **Copy Table** — one row per state: headline, body, primary action label, secondary action, input-preservation note, status (`READY` / `NEEDS_INPUT` / `[UNRESOLVED]`).
3. **Findings list** — each defect with its flag, severity (BLOCKER/WARN/INFO), and the locator it came from.
4. **Variants** — short and long versions where surfaces differ, with confirmation that cause, outcome, and action survived.
5. **Open product questions** — behaviors copy cannot fix, stated as decisions someone must make, not as promises.
6. **Status legend applied to every material claim** — `[UNRESOLVED]` marks anything not evidenced by a supplied artifact or confirmed behavior.

## Verification Before Finishing

Run these checks against `references/error-state-recovery-rubric.md` before reporting:

- Every state carries exactly one class; no BLOCKER rows remain.
- No user-facing string contains an exception name, stack frame, SQL fragment, or internal identifier.
- Every claimed save, draft, or preservation is backed by a stated product behavior; otherwise the row is `NEEDS_INPUT`.
- Every state offers a verb-first primary action; unrecoverable states still offer a support route.
- Partial-success rows state counts or named items and never claim total success.
- `references/error-state-recovery-rubric.md` was applied item by item, and any WARN is either fixed or explicitly accepted with an owner.
- Fixture expectations live in `fixtures/trigger-suite.json` and `fixtures/eval-suite.json`; behavior claims must not contradict their assertions.

## STOP and Escalation

- STOP if user-facing copy would expose a stack trace, exception class, SQL, or internal identifier: flag `RAW_ERROR_LEAK`, replace with a plain sentence plus a support reference code.
- STOP if the product discards input on failure: flag `INPUT_LOSS_RISK`; never write copy that implies preservation.
- STOP if the only offered actions are OK, Dismiss, or Close on a recoverable failure: flag `DEAD_END_STATE`.
- STOP if a recovery route is requested but does not ship: flag `INVENTED_PATH` and mark the state `NEEDS_INPUT`.
- STOP if the technical cause is unknown and someone asks you to name one: state the visible outcome only.
- Escalate with: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-Mode Fallback

- **Cause unknown:** write the visible outcome plus recovery action, mark cause `[UNRESOLVED]`, and do not guess network, quota, or permission.
- **Product behavior unknown:** write both truthful variants (preserved / not preserved) and hold the state at `NEEDS_INPUT`.
- **Recovery path missing:** keep the honest message, flag `DEAD_END_STATE`, and list the required product change instead of inventing a button.
- **Length limit too tight for cause + action:** keep the action and the outcome, drop the explanation, and flag the variant for review rather than dropping the recovery step.
- **Localization width unverified:** grade against the source-string limit and mark expansion `[UNRESOLVED]`.
- **Context lost after compaction or session resume:** re-read the supplied artifacts and the current deliverable, re-classify each state, then restate findings only after confirming which behaviors are known.
