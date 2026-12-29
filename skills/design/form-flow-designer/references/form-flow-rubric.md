# Form Flow Design Rubric

## Table of Contents

- [1. Field Purpose and Step Structure](#1-field-purpose-and-step-structure)
- [2. Validation, Error Copy, and Recovery](#2-validation-error-copy-and-recovery)
- [3. Accessible Labels, Descriptions, and Focus](#3-accessible-labels-descriptions-and-focus)
- [4. Save/Resume, Review, and Submission States](#4-saveresume-review-and-submission-states)
- [5. Severity Classes](#5-severity-classes)
- [6. Failure Modes and Anti-Patterns](#6-failure-modes-and-anti-patterns)
- [7. Edge Cases](#7-edge-cases)

## 1. Field Purpose and Step Structure

- Inventory every field with its purpose, required/optional status, conditional rule, and data consumer; remove or defer fields with no current purpose.
- Group fields into steps around user decisions or tasks, with progress context, one primary action per step, and back navigation that preserves input.
- Conditional fields state the triggering choice, why the fields are needed, whether hidden fields are excluded from validation, and whether prior entries survive a choice change.
- Failure modes: collecting data "just in case"; an undifferentiated wall of fields; steps that reset earlier answers when navigating back.

## 2. Validation, Error Copy, and Recovery

- Validation timing is explicit: inline after blur or attempt, plus a submit-level summary for cross-field errors.
- Error copy names what is wrong and how to fix it; generic strings such as "Invalid input" or "Error" fail the gate.
- Recovery preserves all entered values on failure, keeps the user on the current step, and offers a clear path to correct the error.
- Failure modes: clearing fields on validation failure; validating hidden conditional fields; deferring all error feedback until after submission with no summary.

## 3. Accessible Labels, Descriptions, and Focus

- Every input has a persistent accessible label plus programmatic association of hint text, descriptions, and error messages.
- On validation failure, focus moves to the error summary or the first invalid field, and the change is announced to assistive technology.
- Keyboard and screen-reader checks cover error, interruption, conditional-reveal, and long-input paths.
- Failure modes: using hint text in place of a label; error color or icon without text; an error summary that is never focused or announced.

## 4. Save/Resume, Review, and Submission States

- Save/resume specifies what is saved, when, where, draft expiry, how users resume (first incomplete step), and how they discard a draft; unconfirmed autosave rules are marked provisional.
- Warn before leaving with unsaved changes; show a clear "not submitted" state when autosave is unavailable.
- Review state is an editable summary showing entered values, uploads, and computed totals before submit.
- Submission covers pending, server-confirmed success (with reference), failure/retry with duplicate-check guidance, duplicate-submission prevention, and expired-session recovery that preserves entries.
- Failure modes: inventing autosave semantics; allowing double submit; discarding completed data on session expiry; showing success before server confirmation.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing field inventory/purpose, step flow, validation timing, error copy, input preservation, focus management, accessible labeling, save/resume, review state, submission states, duplicate-submit control, or session-expiry handling; UTF-8 BOM; unresolved TBD/TODO/FIXME/XXX/PLACEHOLDER; affirmative anti-patterns such as clearing fields on error or generic error copy | Fail closed: exit 1, do not treat the spec as complete |
| WARN | Backend/autosave rules mentioned without provisional status or owner; conditional logic mentioned without hidden-field or data-preservation rules; no keyboard/screen-reader check noted | Track to closure before handoff; exit 0 if no blockers |
| INFO | No open questions, unconfirmed rules, or owners recorded | Track as low-priority completeness note; exit 0 if no blockers |

## 6. Failure Modes and Anti-Patterns

- Clearing entered values on validation failure instead of preserving them.
- Presenting generic error text ("Invalid input") with no field-level correction guidance.
- Relying on visual cues alone for error association or focus.
- Validating hidden conditional fields, or wiping them when a choice changes.
- Treating unconfirmed backend autosave or validation rules as final; leaving placeholders in a spec presented for handoff.
- Showing success before server confirmation, or retrying without duplicate-submission protection.

## 7. Edge Cases

- Backend validation or autosave rules unconfirmed → mark behavior provisional, list exact questions and owners; never assert confirmed semantics.
- Session expires during submission → preserve entries, route through sign-in back to review, and prevent duplicate submits.
- Conditional choice changes → keep previously entered data and re-evaluate validation only for active fields.
- Submission outcome unknown (timeout) → failure/retry state with guidance to check whether the request already exists.
- Lost session context → re-read the supplied brief, current step decisions, and open questions before continuing.
