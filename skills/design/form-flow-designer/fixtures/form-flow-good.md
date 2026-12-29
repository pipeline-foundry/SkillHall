# Form Flow Spec: grant application

## Field Inventory and Purpose

Field inventory: applicant legal name (required, identifies applicant, consumed by awards team), project summary (required, eligibility review), budget lines (required, totals computed for review), supporting uploads (optional, evidence for reviewers), and two references (required, verification). Each field states required/optional status, conditional rule, and who uses the data. No field is collected without a current purpose.

Steps: Step 1 applicant details, Step 2 project summary, Step 3 budget lines, Step 4 supporting uploads, Step 5 references, Step 6 review. Group fields into steps around each user decision, with a progress indicator, one primary action per step, and back navigation that preserves input.

Conditional logic: selecting "organization" reveals company name, tax ID, and signatory fields with a short explanation of why they are needed. Reveal only active conditional fields, validate hidden fields only when active, and preserve previously entered data if the choice changes. Announce changed fields to assistive technology and keep the primary action in the same logical place.

## Validation, Error Copy, and Recovery

Validation timing: inline validation after blur or after an attempt on a step, plus a submit-level error summary for cross-field errors. Error messages state what is wrong and how to fix it (for example, "Enter a 9-digit tax ID without dashes"). Never clear all fields on validation failure; preserve all entered values and keep the user on the current step.

Accessible labeling: every input has a persistent accessible label, a programmatic description (aria-describedby), and an error message associated with its field. Never use hint text as the label. On failure, move focus to the error summary or the first invalid field and announce the change to assistive technology. Check keyboard and screen-reader behavior on error, interruption, conditional-reveal, and long-input paths.

## Save/Resume, Review, and Submission

Save/resume: save a draft after each completed step, display the last-saved time, and resume at the first incomplete step. Warn before leaving with unsaved changes, state the draft expiry policy, and let users discard a draft. Backend autosave rules are unconfirmed; mark this behavior provisional and list the exact questions with owners in open questions.

Review state: an editable review summary shows applicant details, uploads, and budget totals before submission. Submission states: pending while the request is in flight, success confirmation with a reference only after the server confirms, and failure/retry with guidance to check whether the request already exists. Prevent duplicate submission with an idempotency key and disabled repeat submit.

Expired-session handling: if the session expires on submit, preserve all entries, show an expired-session state with a sign-in step, and return to review with input intact. Mark unconfirmed server validation rules provisional in the open questions with named owners.
