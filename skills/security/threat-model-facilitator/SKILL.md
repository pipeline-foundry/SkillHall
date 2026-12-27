---
name: threat-model-facilitator
description: "Facilitates a bounded defensive architecture threat model covering assets, data classifications, actors, data flows, trust boundaries, STRIDE-derived misuse cases, mitigations with owners, concrete test evidence, and residual risk. Use when a design or a meaningful change needs a scoped security review that ends in verifiable tests rather than a generic checklist. Do not use for exploit instructions or live attack execution, penetration testing engagements, compliance certification, or an unbounded enterprise security program."
license: MIT
compatibility: "agentskills.io/v1"
metadata:
  version: "1.2.0"
  spec: "agentskills.io/v1"
  domain: "security"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Threat Model Facilitator

Produce a scoped, defensive threat model that links assets and boundaries to realistic misuse cases, mitigations, and verification evidence. The deliverable is a reviewable artifact, not a vulnerability report.

Honest status: Layer-1 static contract with verifier-backed depth. The deterministic verifier and the domain rubric exist and are cited below; empirical effectiveness is unmeasured and this revision carries no empirical verification badge.

## Inputs Expected

- Bounded system scope, version or change description, explicit exclusions, and the assurance goal.
- Architecture description or diagram: components, data stores, queues, external dependencies.
- Asset and data classifications, actors, entrypoints, and trust boundaries.
- Existing controls, stated assumptions, and known accepted risks.

## Abstract Capability Contract

- `read_target` to inspect the design brief, diagrams, and binding constraints.
- `search_corpus` to locate each component, store, and integration named in the design.
- `check_ref` to confirm every claimed control has a stated evidence source.
- `run_verifier` to execute `scripts/audit_threat_model.py` and capture raw output.
- `emit_report` to deliver the scoped model, misuse cases, and verification plan.

## Execution Protocol

1. Agree the bounded scope, system version, assumptions, exclusions, and assurance goal before enumerating anything.
2. Inventory assets with data classifications, actors including external users, administrators, insiders, and third parties, plus entrypoints and dependencies.
3. Draw data flows across browser, API, services, storage, queues, administrative paths, and third-party integrations, labelling each flow with its data class.
4. Mark every trust boundary where privilege, tenancy, or trust level changes.
5. Derive misuse cases from actor goals and boundary crossings using STRIDE, describing conditions and defensive impact only.
6. Map existing controls and assumptions to each misuse case, identify gaps, and rank them by plausible impact and likelihood in scope.
7. Tie each prioritized mitigation to a component, an owner, and concrete test evidence such as a negative authorization test or a signature-rejection check.
8. Record residual risks, open questions, owners, and review triggers; never claim a control is verified when evidence is missing.

## Failure Modes / Anti-Patterns

- An unbounded "secure everything" scope with no named system and no exclusions.
- A generic STRIDE checklist with no actor, boundary, or asset linkage.
- Mitigations phrased as "add authentication" with no component, owner, or test.
- Declaring residual risk low without the control evidence that supports it.
- Describing exploitation steps instead of defensive misuse conditions.
- Treating an accepted risk as a closed gap without a named acceptor.

## Worked Example

Scope: invoice upload service version 2.3, with the upload API, object storage, approval queue, and admin console in scope; billing provider and identity provider internals excluded.

Assets: invoice PDFs as confidential financial data, session tokens as secrets, approval records as business records. Boundaries: browser to API, API to storage, API to the OCR vendor, admin console to API. Misuse case: a standard user reaching the admin approval queue. Mitigation: server-side object-owner checks on every approval action, owned by the platform team. Test evidence: a negative authorization test asserting a 403 for a standard user calling the approval endpoint. Residual risk: OCR vendor compromise still exposes invoice content in transit, accepted by the platform security lead with a vendor-change review trigger.

Fixture check: `fixtures/threat-model-good.md` yields `RESULT: PASS`, exit code 0. `fixtures/threat-model-bad.md` yields `RESULT: FAIL` with missing assets, boundaries, STRIDE categories, misuse cases, mitigations, and residual risk, exit code 1.

## Output Contract

- Bounded scope statement with assets, actors, data flows, and trust boundaries.
- Misuse case register with existing controls, gaps, ranked mitigations, and owners.
- Verification plan giving concrete test evidence for each priority mitigation.
- Residual risk register with acceptors, assumptions, and re-review triggers.

## Verification Before Finishing

- Run `python scripts/audit_threat_model.py <model> --format text --dry-run` and confirm exit code 0 with no blockers.
- Re-run with `--format json` to attach findings to the review record.
- Confirm every priority mitigation names an owner and at least one executable test.
- Confirm each cited path exists: `scripts/audit_threat_model.py`, `references/threat-model-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and decline requests for exploit steps, live attack execution, or credential collection; offer defensive misuse descriptions instead.

ESCALATE to the engineering owner when a ranked gap has no owner, when a proposed reduction depends on a third party's control, or when an accepted risk exceeds the acceptor's authority.

ESCALATE rather than certify: compliance attestation, legal conclusions, and enterprise-wide risk acceptance belong to the authoritative reviewer.

**Degraded mode:** if architecture details are incomplete, publish a provisional model with explicit assumptions and mark every flow that still needs confirmation. If test evidence is unavailable, write the exact test and expected observation as an open verification item rather than asserting a result. After lost session context, re-read the design source and current decisions before continuing.

## Gotchas

- A boundary that only appears on the diagram but not in the flows is usually the real gap.
- An insider actor is not optional; omitting it hides most authorization gaps.
- One mitigation can close several misuse cases; record every case it covers.
