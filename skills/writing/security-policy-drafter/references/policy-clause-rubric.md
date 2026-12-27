# Policy Clause Rubric — Testability & Exception Governance

Severity-graded review rubric for internal security policy drafts. Applies to every numbered normative clause and to the exception/non-compliance machinery around it. Grade each clause independently, then grade the document as a whole.

## Severity Grades

- **BLOCKER** — the clause cannot be complied with or verified as written. Do not publish the policy; return the clause to the owner. A single BLOCKER blocks release.
- **WARN** — the clause is enforceable but ambiguous, under-bounded, or unowned in a way that predicts drift. Publish only with an explicit owner acknowledgment recorded in review notes.
- **INFO** — a clarity or consistency improvement that does not change obligations. Fix opportunistically.

## Grading Dimensions

| Dimension | BLOCKER | WARN | INFO |
| :--- | :--- | :--- | :--- |
| Actor | No actor, or a team that does not exist in the org | Actor is a role with no named accountable team | Actor phrasing could be tighter |
| Obligation | Clause states a goal ("protect", "be secure") not an action | Two obligations bundled in one clause | Long clause reads better split |
| Parameter / boundary | Unbounded terms: `appropriately`, `timely`, `as needed`, `strong`, `where feasible`, `best-in-class` | Numeric threshold present but no unit or rounding rule | Threshold could cite its source |
| Verification signal | No signal, or a signal no one can produce (e.g. "audit proves good judgement") | Signal exists but its system of record is unnamed | Signal could name the report cadence |
| Modality | `MUST` used for a preference, or `SHOULD` used for a legal obligation | `SHOULD` present with no documented deviation justification | Modality inconsistent across sibling clauses |
| Scope | Clause reaches systems or data outside the declared scope block | Scope implicit from context rather than stated in the clause | Scope restated redundantly |

## Clause Failure Modes

1. **Aspiration paraphrased as rule.** "Sensitive data MUST be handled appropriately" survives the rewrite because the vague word was swapped but no parameter was added. Test: can an auditor decide pass/fail from a log or config? If not, it is a principle, not a rule.
2. **Orphan clause.** Actor present, verification signal absent. The clause is unenforceable because no evidence artifact is named.
3. **Ghost actor.** Owner named as "the team" or "IT" when the org chart has three such teams. Every obligation needs exactly one accountable owner role.
4. **Self-approving exception.** The exception approver is the same role that requests or operates the control. Separation of duties is broken.
5. **Immortal exception.** Exception has no maximum duration, no expiry date, and no register entry, so it silently becomes permanent policy.
6. **Unbounded time.** "Promptly", "in a timely manner", "as soon as practicable" with no hour or day count, or a clock with no start event ("within 24 hours" of *what*).
7. **Modality laundering.** A requirement leadership has not funded is written as `MUST` and quietly deferred; or a legal obligation is softened to `SHOULD` without counsel sign-off.
8. **Hidden owner inside public text.** `[OWNER-PENDING]` placeholders leaking into the published normative body instead of the review metadata block.
9. **Enforcement overreach.** Clause asserts a legal consequence (termination, statutory penalty, regulatory breach) that only counsel can decide.
10. **Impossible MUST.** A control demanded of a named in-scope system that the system provably cannot satisfy (no log source, no config surface, no agent).

## Anti-Patterns

- Stacking adjectives instead of numbers: "strong encryption" versus "TLS 1.2 or higher on all external endpoints".
- Clause-per-paragraph prose with no stable identifier, so exceptions cannot reference the clause they waive.
- Copying a framework control list wholesale without mapping each control to a local system, owner, and signal.
- Writing exceptions as prose footnotes rather than a register with an ID, approver, expiry, and compensating controls.
- Treating `[PROPOSED-THRESHOLD]` values as approved by leaving the tag in the final document.
- Adding `[LEGAL-VERIFY]` to a sentence that is actually operational, burying real engineering risk in legal review.

## Quality Checklist

- [ ] Every clause has a stable ID (`POL-NN`) and appears in the document's clause index.
- [ ] Every clause passes the four-part test: actor + obligation + parameter + verification signal.
- [ ] Every `MUST`/`MUST NOT` maps to at least one concrete signal artifact.
- [ ] Every `SHOULD` carries a documented deviation-justification requirement.
- [ ] No unbounded qualifier remains outside clauses explicitly labeled as principles.
- [ ] Each obligation has exactly one accountable owner role.
- [ ] Exception approver is a different role from the requesting operator.
- [ ] Every exception has a maximum duration, an expiry date, and a register location.
- [ ] Non-compliance escalation names a severity tier, a timeline, and an owner.
- [ ] Out-of-scope boundaries are stated in the header and not contradicted by any clause.
- [ ] Thresholds not supplied by the security team are tagged as proposals, not mandates.
- [ ] Regulatory citations and legal consequences are tagged for counsel, not asserted.

## Edge Cases

- **Principles intentionally left qualitative.** A short values section is legitimate; label it "Principles (non-normative)" so auditors do not grade it as a rule.
- **Third-party or inherited obligations.** When a clause restates a supplier or regulator requirement, cite the source and keep the local actor, system, and signal — the obligation is not discharged by citation.
- **Controls with no telemetry.** If no log or config check exists, the clause is untestable today: propose an attestation artifact (signed review ticket) and flag the gap rather than inventing a signal.
- **Multi-jurisdiction drafts.** One global baseline plus jurisdiction appendices; never encode a single jurisdiction's deadline as the global default.
- **Emergency or break-glass access.** Break-glass is an exception by design: require retrospective review, bounded window, and automatic expiry rather than exempting it from the exception process.
- **Very small organizations.** Separation of duties may be impossible; state the compensating control (external review, quarterly attestation) instead of pretending the split exists.
