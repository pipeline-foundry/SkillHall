---
name: security-policy-drafter
description: "Drafts or rewrites internal security policies into testable normative rules with named owners, system scope, verification signals, and explicit exception procedures. Use when an organization has vague security guidelines, aspirational principles, or fragmented control expectations that employees cannot follow consistently and auditors cannot verify — such as access control, data handling, BYOD, vendor access, secret management, or patching baselines. Do not use for threat-modeling a specific software architecture (route to security/threat-model-facilitator), giving legal or regulatory opinions, negotiating vendor contract clauses, running penetration tests, or auditing live cloud IAM permissions."
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "security-policy,policy-drafting,testable-controls,exception-process,clear-governance"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Security Policy Drafter

Replace "strive to protect sensitive data" with verifiable rules: who must do what, on which systems, by when, verified by what signal, and how exceptions are approved and expire.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`. This is a judgment craft; its quality is graded by the rubric in `references/policy-clause-rubric.md` and by independent human review. No automated check certifies that a drafted policy is *good* — only that it is complete against the rubric.

## Use When

- An existing draft policy, guideline set, or slide of security principles is vague and must become enforceable clauses.
- Controls are fragmented across teams with no named owner, deadline, or evidence artifact.
- A policy needs an exception procedure with separation of duties and bounded expiry.
- Existing policy language must be audited for unmeasurable words, orphan clauses, or impossible mandates.

## Do Not Use For

- Threat-modeling a system or architecture → `security/threat-model-facilitator`.
- Legal or regulatory conclusions, retention-period law, breach-notice deadlines, employment law → counsel.
- Vendor contract redlines, indemnity, or SLA negotiation.
- Technical control implementation (IAM right-sizing, pen tests, log pipelines).
- Certifying that a policy is compliant with any framework.

## Inputs

- The draft to rewrite, or the control topic and objectives if starting fresh.
- System and data scope: in-scope production environments, data classes (e.g. customer PII tier), personnel groups.
- Normative source constraints supplied by the user: compliance obligations, risk appetite, incident lessons.
- Named policy owner role, approver body, review cadence, and exception authority.

## Protocol

1. **Header before clauses.** Emit a header block: Policy ID and title, Policy Owner (role, never an invented person), Approver body, Effective date ("upon approval" if unapproved), Review cadence (e.g. annual, plus on material incident or regulatory change), and Scope — in-scope systems, data classes, personnel, and explicit out-of-scope boundaries.
2. **Modality discipline.** Use `MUST` / `MUST NOT` for non-negotiable requirements. Use `SHOULD` / `SHOULD NOT` only where a valid deviation reason exists, and require documented justification. Flag every `SHOULD` so leadership knowingly accepts the flexibility.
3. **Four-part clause.** Every clause carries: Actor + Obligation + concrete parameter or boundary ("within 24 hours of role change", "TLS 1.2 or higher", "MFA on all admin accounts") + Verification Signal (log source, config check, ticket record, attestation, audit report). If an auditor cannot decide pass/fail from the named signal, the clause is not done.
4. **Exception procedure.** State who may approve an exception (a role distinct from the requester — separation of duties), a maximum duration (proposed bounded default such as 90 days when the owner has not supplied one), required compensating controls during the exception, and automatic expiry recorded in a named exception register.
5. **Non-compliance and escalation.** State how deviations are detected and reported, which role owns escalation by severity, and remediation timelines per severity. Do not assert disciplinary, contractual, or statutory consequences — route those to legal.
6. **Roles mini-RACI.** Cover Policy Owner, Control Operators (IT / platform / security), Employees and Contractors, and Exception Approver, so no clause has ambiguous ownership.
7. **Vagueness sweep.** Re-read every clause for unmeasurable qualifiers (`appropriately`, `timely`, `as needed`, `where feasible`, `best-in-class`, `strong` without a parameter). Rewrite with a measurable parameter, or move the sentence into a clearly labeled non-normative principles section.
8. **Rubric pass.** Grade the draft against `references/policy-clause-rubric.md`, clause by clause, and resolve every BLOCKER before delivering.

## Failure Modes / Anti-Patterns

- **Aspiration renamed, not fixed.** Swapping "appropriate" for "adequate" keeps the clause untestable.
- **Orphan clause.** Obligation with no verification signal; nobody can prove compliance.
- **Ghost owner.** "IT" or "the team" when the org has several; every obligation needs one accountable role.
- **Self-approved exceptions.** Requester also approves, or exceptions are prose footnotes with no expiry.
- **Unbounded clocks.** "Promptly" and "in a timely manner", or "within 24 hours" with no start event.
- **Modality laundering.** An unfunded wish written as `MUST`; a legal duty softened to `SHOULD` without counsel.
- **Placeholders leaking into public text.** `[OWNER-PENDING]` belongs in review metadata, never in the published normative body.
- **Framework copy-paste.** Control lists lifted wholesale with no local system, owner, or signal mapping.
- **Impossible MUST.** A control demanded of a system that has no log source or config surface to satisfy it.

## Worked Example

Input: "Employees should handle customer data appropriately and report incidents promptly."

Draft output:

```
POL-04  Data handling (Owner: Data Platform Lead; Scope: prod customer-PII stores)
MUST   Access to customer-PII stores is limited to roles listed in the access
       register, reviewed quarterly by the Data Platform Lead.
       Signal: quarterly access-review ticket in the GRC system, closed with
       reviewer sign-off.  [PROPOSED-THRESHOLD: quarterly]
SHOULD Encrypted export of customer-PII extracts uses TLS 1.2 or higher and
       at-rest encryption on the destination bucket.
       Deviation requires written justification approved by the Security Lead.
POL-05  Incident reporting (Owner: Security Operations Lead)
MUST   Any suspected customer-PII exposure is reported to the Security
       Operations on-call channel within 1 hour of detection.
       Signal: incident ticket timestamp versus detection timestamp in the SIEM.
```

Note what changed: a ghost owner became a role, "promptly" became 1 hour with a start event, "appropriately" became a reviewable access register, and every clause now names the artifact that proves compliance. The quarterly cadence is tagged as a proposal for owner approval, not presented as mandated. Residual qualitative guidance is dropped rather than dressed up as a rule.

## Output Contract

1. **Header & Scope block** — Policy ID, title, owner role, approver, effective date, review cadence, in-scope systems/data/personnel, out-of-scope boundaries.
2. **Numbered normative clauses** — `POL-01`, `POL-02`, … each with actor, obligation, parameter, modality, and verification signal.
3. **Exception & compensating-controls procedure** — approver role, maximum duration, register location, expiry rule.
4. **Non-compliance escalation and roles mini-RACI** block.
5. **Rubric report** — per-clause grading against `references/policy-clause-rubric.md` with any remaining BLOCKER/WARN listed and owner-acknowledged WARNs marked as such.
6. **Open-items ledger** — every `[OWNER-ROLE-PENDING]`, `[PROPOSED-THRESHOLD]`, `[LEGAL-VERIFY]`, and `[UNRESOLVED]` tag collected in one place with what decision each requires.

## Verification Before Finishing

- Re-read each clause against the four-part test in `references/policy-clause-rubric.md`; any miss is a BLOCKER, not a note.
- Confirm no unbounded qualifier survives outside a labeled non-normative principles section.
- Confirm every exception path names a distinct approver role, a bounded duration, and a register.
- Confirm no placeholder tag remains inside published normative text.
- Confirm every numeric threshold either came from the user or is tagged `[PROPOSED-THRESHOLD]`.
- Confirm no legal, regulatory, or disciplinary conclusion is stated as policy fact.
- Confirm all cited systems, owners, and data classes exist in the supplied scope; unknown ones are tagged, not invented.

## STOP / Escalate

- **STOP** before citing statutes, regulatory retention periods, or breach-notice deadlines unless the user or counsel supplied them — mark `[LEGAL-VERIFY]`.
- **STOP** if asked to name real individuals as owners without supplied authority; use role titles.
- **STOP** if the policy would require employees to take illegal action or bypass a required safety control; refuse and escalate to legal and security leadership.
- **ESCALATE** when a proposed `MUST` is technically impossible for a stated in-scope system — surface the conflict rather than drafting an unenforceable rule.
- **ESCALATE** when the approver and the requesting operator are the same role and no compensating control is offered.
- Format: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and options>`.

## Degraded-Mode Fallback (and Post-Compaction Re-Anchor)

- **Owner or approver unnamed:** use `[OWNER-ROLE-PENDING]` in the review metadata, never inside normative clauses.
- **Thresholds unsupplied:** propose an industry-common starting value tagged `[PROPOSED-THRESHOLD]` for approver sign-off; never present it as mandated.
- **No scope information:** draft against a minimal assumed scope, label it `[SCOPE-ASSUMED]`, and list the assumptions in the open-items ledger.
- **Weaker model or short context:** deliver the header, three fully four-part clauses, and the exception procedure, then list the remaining topics as explicitly deferred rather than emitting partially formed clauses.
- **Multi-jurisdiction:** one global baseline plus jurisdiction appendices flagged for local legal review.
- **After compaction or session resume:** re-read the saved draft and the original inputs, restate the current clause inventory, and re-run the rubric pass before changing any finding.
