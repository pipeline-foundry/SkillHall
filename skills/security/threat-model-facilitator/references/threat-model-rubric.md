# Threat Model Rubric

## Table of Contents

- [1. Scope, Assets, and Data Flows](#1-scope-assets-and-data-flows)
- [2. Trust Boundaries and STRIDE Misuse Cases](#2-trust-boundaries-and-stride-misuse-cases)
- [3. Mitigations, Test Evidence, and Residual Risk](#3-mitigations-test-evidence-and-residual-risk)
- [4. Anti-Patterns](#4-anti-patterns)
- [5. Severity Levels](#5-severity-levels)
- [6. Edge Cases](#6-edge-cases)

## 1. Scope, Assets, and Data Flows

- State a bounded scope: system version or change, in-scope components, explicit out-of-scope items, assumptions, and assurance goal.
- Inventory assets and data classifications (credentials, personal data, business records, secrets), actors (external users, administrators, insiders, third parties), entrypoints, and dependencies.
- Describe data flows across browser, API, services, data stores, queues, administrative paths, and third-party integrations; label each flow with its data class.

## 2. Trust Boundaries and STRIDE Misuse Cases

- Mark every trust boundary where privilege, tenancy, or trust level changes, including browser-to-API, service-to-storage, admin paths, and third-party callbacks.
- Derive realistic misuse cases from actor goals and boundary crossings using STRIDE: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege.
- Describe conditions and defensive impact only; never provide exploit steps, live attack instructions, or credential collection.

## 3. Mitigations, Test Evidence, and Residual Risk

- Map existing controls and assumptions to each misuse case, identify gaps, and rank by plausible impact and likelihood within the scoped context.
- Tie each prioritized mitigation to a specific component and concrete test evidence (negative authorization tests, signature checks, audit alerts, configuration verification, staging validation).
- Record residual risks, risk owners, open questions, and review triggers; never claim a control is verified when evidence is missing.

## 4. Anti-Patterns

- Unbounded "secure the whole company" scope with no named system or exclusions.
- A generic STRIDE checklist with no actor, boundary, or asset linkage.
- Mitigations stated as "add authentication" with no component, test, or owner.
- Claiming residual risk is "low" without documenting the control evidence that supports it.

## 5. Severity Levels

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing asset inventory, missing trust boundaries, missing STRIDE/misuse cases, missing mitigations, missing residual risk, UTF-8 BOM, unresolved placeholder | Reject model as incomplete |
| WARN | Missing data flows, missing test evidence, unbounded scope without provisional boundaries | Complete before sign-off |
| INFO | Diagram styling, optional control catalog references | Track as hygiene |

## 6. Edge Cases

- Unbounded request: provisionally bound to the named system or change, list exclusions, and continue.
- Incomplete architecture: mark assumptions and flows needing confirmation explicitly; publish a provisional model.
- Missing test evidence: specify exact tests and expected observations as open verification items; report evidence as pending.
- Context loss: re-read the supplied source and current decisions before continuing.
