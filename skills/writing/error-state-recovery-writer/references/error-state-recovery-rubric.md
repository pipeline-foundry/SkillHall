# Error State & Recovery Copy Rubric

Severity-graded review rubric for user-facing error, empty, permission, offline, and partial-failure copy. Load this file when authoring or reviewing a state copy set, or when deciding whether a state is release-ready.

## Grading Scale

| Grade | Meaning | Effect on delivery |
| :--- | :--- | :--- |
| **BLOCKER** | Copy is harmful, unsafe, or actively misleads the user about their data. | Do not ship. Fix or mark `[UNRESOLVED]` before release. |
| **WARN** | Copy works but leaks quality: vague cause, weak action, inconsistent tone. | Ship only with an owner-accepted ticket. |
| **INFO** | Polish suggestion with no user-facing risk. | Optional. |

A state is `READY` only when it carries zero BLOCKERs and every WARN is either fixed or explicitly accepted.

## BLOCKER Conditions

1. **Raw error leakage.** Stack traces, exception class names, SQL fragments, file paths, function names with line numbers, or internal service identifiers appear in user-facing text. Replace with a plain outcome sentence plus a support reference code.
2. **Blame copy.** The text assigns fault to the user ("You did something wrong", "Invalid input!", "You broke the form") or implies incompetence.
3. **Dead-end state.** A recoverable failure offers only Dismiss, OK, or Close, with no retry, edit, or escalation path. Unrecoverable states must still offer a support route.
4. **False preservation claim.** The copy states or implies saved work, drafts, or preserved input when the product discards it on failure.
5. **False success.** A partial-success state reports total success while items or fields silently failed.
6. **Cause invented under uncertainty.** A specific cause (network, permissions, quota) is asserted without evidence in the brief.
7. **Permission state without an escalation owner.** Permission-denied copy does not name which access is missing or who can grant it.

## WARN Conditions

1. **Generic-only message.** "Something went wrong" as the entire message, with no cause and no action.
2. **Jargon or status codes alone.** "Error 500", "HTTP 403", "Operation failed" without plain-language meaning.
3. **Multiple competing primary actions.** Two or more equally weighted buttons; primary intent is unclear.
4. **Verbless action labels.** "OK", "Continue", "Yes" where a concrete verb (Retry, Clear filters, Request access) is available.
5. **Blended states.** First-run empty and filtered-empty collapsed into one message; validation error and server failure collapsed.
6. **Input outcome unstated.** The copy neither confirms preservation nor warns of loss, leaving the user guessing.
7. **Tone drift between variants.** Short toast and full-page variants disagree on cause, outcome, or action.
8. **Missing time expectation.** Rate-limited or async states omit when the user can act again.

## INFO Conditions

1. Headline could be shortened without losing meaning.
2. Body could drop a redundant restatement of the headline.
3. Secondary action could be reordered after the primary.
4. Live-region politeness not annotated for implementation handoff.

## Anti-Patterns

- Exclamation stacking or "Oops!" framing on a state that lost the user's work.
- Humour or mascot voice on money, deletion, or access-loss states.
- Apology without action ("We're sorry for the inconvenience") as the whole message.
- Copy that promises a fix "soon" or "in a moment" with no verified backend behaviour.
- Using an error state to upsell or link to marketing.
- Reusing support contact copy where a retry would resolve the failure.

## Quality Checklist

- [ ] Every state classified distinctly: first-run empty, filtered empty, validation, permission, offline, server, rate-limited, partial success.
- [ ] Each state names what happened in one plain headline and a one-to-two sentence body.
- [ ] Each state states the input and data outcome truthfully.
- [ ] Each state offers exactly one primary action and at most one secondary.
- [ ] No BLOCKER condition present on any state.
- [ ] Short and long variants agree on cause, outcome, and action.
- [ ] Unknown product behaviour marked `[UNRESOLVED]` or `NEEDS_INPUT` rather than invented.

## Edge Cases

- **Empty first-run with no create affordance.** Do not invent a create action; grade the state BLOCKER if it dead-ends, and escalate the missing product affordance.
- **Partial success where retry risks duplication.** Recommend review-before-retry rather than a blind retry label.
- **Offline with queued writes.** State both that work is queued locally and that it will sync; do not claim completion.
- **Session expiry mid-form.** Distinguish expired session from missing permission; they need different recovery owners.
- **Localised copy under length limits.** Grade against the source-string limit, not the English string, and mark expansion `[UNRESOLVED]`.
- **Rate limit with unknown reset time.** Say when to retry only if the product exposes it; otherwise give a bounded expectation and flag it.
