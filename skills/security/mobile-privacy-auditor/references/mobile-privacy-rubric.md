# Mobile Privacy Rubric

## Table of Contents

- [1. Inventory and Purpose Rules](#1-inventory-and-purpose-rules)
- [2. Consent, Tracking Disclosure, and Minimization Rules](#2-consent-tracking-disclosure-and-minimization-rules)
- [3. User Controls and Evidence Rules](#3-user-controls-and-evidence-rules)
- [4. Severity Classes](#4-severity-classes)
- [5. Edge Cases](#5-edge-cases)

## 1. Inventory and Purpose Rules

- The SDK inventory lists every third-party SDK with version, data types touched, purpose, sharing, retention, and initialization timing; an SDK present in the binary but absent from the inventory is a gap.
- The data-flow (telemetry) inventory maps each event and identifier to the feature that needs it, and each declared or runtime permission maps to a user-facing purpose.
- Concrete failure modes: analytics SDK initialized at launch before any consent screen; permission declared with no feature purpose; identifier collected by an SDK nobody inventoried.
- A missing SDK inventory or missing data-flow inventory is a blocker for any disclosure claim.

## 2. Consent, Tracking Disclosure, and Minimization Rules

- Consent timing is stated per data type: tracking permission (App Tracking Transparency where it applies) or equivalent consent happens before collection starts, never after.
- Tracking disclosure joins up: what the inventory observes must match the privacy labels, Data safety responses, privacy policy, and in-app notices, with contradictions flagged.
- Data minimization is decided per permission and data type: collect the least data the feature needs, at the coarsest useful granularity, for the shortest stated retention.
- Anti-patterns: collecting before consent; claiming consent is not required for tracking; disclosing a data type in the policy that the label denies (or the reverse).

## 3. User Controls and Evidence Rules

- User controls (granular permissions, tracking opt-out, consent withdrawal, account deletion, data access) each map to the data flows they actually stop or erase.
- Platform requirements are verified against current official documentation with source and retrieval date recorded; unverifiable requirements are verification gaps, not passes.
- Findings are labeled confirmed discrepancy, unverified behavior, or legal-review item; this rubric certifies nothing and gives no legal conclusion.
- Runtime behavior evidence (event schemas, test captures) is requested explicitly where static documents cannot settle a claim.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing SDK inventory; missing consent timing; missing tracking disclosure; missing data minimization; missing permission purpose mapping; missing user controls; missing data-flow inventory; consent-not-required claim; unresolved placeholder; UTF-8 BOM | Fail-closed: do not approve the privacy review |
| WARN | SDK version unstated; retention period unstated; platform source undated | Close before sign-off; record owner and due point |
| INFO | Disclosure wording inconsistent between label and policy but data types agree | Track to closure |

## 5. Edge Cases

- SDK behavior changed between versions: review the shipped version's documentation or test evidence, not the latest release notes.
- Permission requested at runtime with no feature behind it yet: flag as unjustified unless a purpose and minimization decision are recorded.
- Child-directed or health data flows: escalate to counsel; never conclude compliance in this review.
- Regional platform rules differ: state which platform and region each requirement was checked against.
- Lost session context: re-read the manifests, inventories, and disclosures before continuing.
