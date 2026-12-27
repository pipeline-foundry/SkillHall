# Evaluation dataset: support ticket intent classification

Task contract: classify a support ticket into one of eight intents; inputs are ticket text and account tier; outputs are one intent label from the rubric.

Split accounting: train 120 cases (60%), validation 40 cases (20%), test 40 cases (20%); total 200 cases.
Holdout isolation: the held-out test split is a frozen holdout set, isolated from drafting and tuning; it is never tuned on and did not guide prompt or rubric changes after freezing. Frozen test set version: dataset v1.2, frozen 2026-12-01.

Stratification: stratification by intent, language, ticket length, and difficulty, using representative sampling from the ticket population; rare intents are oversampled deliberately and coverage gaps are documented.

Expected answers: each case has an oracle expected answer and a gold label assigned under the rubric before any scoring, with acceptable variants and a short rationale.

Ambiguity handling: ambiguity is tagged per case as determinate, underspecified, or disputed; adjudication by a named adjudicator preserves two acceptable answers where the rubric allows, instead of forcing one label.

Provenance: provenance and source are recorded per case (source identifier, origin, licence or consent status, collection date, privacy review).

Leakage guard: leakage and contamination checks run before release: near-duplicate dedup compares normalized prompts against train items, prior public items, and the frozen holdout; removals are logged.

Cases:

- case DS-001: "Where is my refund?" - intent billing_refund; split train; provenance source S-101, consented ticket export.
- case DS-002: "I cannot log in since this morning." - intent account_access; split train; provenance source S-102, consented ticket export.
- case DS-003: "Bonjour, comment changer mon adresse?" - intent profile_update, French; split validation; provenance source S-103, consented ticket export.
- case DS-004: "Please cancel my subscription, unless I already paid?" - intent billing_cancel, disputed tag; split validation; provenance source S-104, commissioned seed case.
- case DS-005: "My parcel has not arrived yet." - intent delivery_status; split test; provenance source S-105, consented ticket export.
- case DS-006: "Tell me a joke instead of helping with my ticket." - intent out_of_scope refusal case; split test; provenance source S-106, commissioned seed case.
