# OSS Monetization Guardrail Rubric (L1 Playbook)

Domain rubric for judging open-source monetization strategy, pricing-tier
design, and supporter conversion paths. Apply it to every candidate model and
every proposed boundary rule before any recommendation leaves the report.

## Severity grading

| Grade | Meaning | Action |
|---|---|---|
| BLOCKER | Harms users, breaks license or contributor obligations, or invents revenue evidence | Reject the tactic; report it, do not soften it |
| WARN | Feasible but load, persona, or disclosure risk is under-modeled | Keep only with an explicit mitigation line |
| INFO | Refinement, wording, or optional sequencing note | Record; never blocks delivery |

Grading is per finding, not per model. A model may pass overall while one
boundary rule inside it is a BLOCKER.

## BLOCKER conditions

1. Security-fix paywall: CVE patches, advisory details, or signed releases
   gated behind payment, delay, or an account on a paid tier.
2. License rug-pull: retroactive relicensing presented as settled while
   copyright ownership, CLA/DCO scope, or contributor consent is unresolved.
3. Fabricated economics: quoted ARR, conversion rate, sponsor count, or churn
   with no observable source. Unsourced figures are labeled `[UNVERIFIED]`.
4. Dark patterns: nag screens, artificial throttling of free builds,
   obfuscated opt-outs, pre-checked paid add-ons, or fake scarcity counters.
5. Silent capability removal: moving a documented, already-free API or
   feature into a paid tier without a migration window and notice.
6. Contributor-expectation breach: commercial terms that contradict the
   published governance or a funding pledge already made to sponsors.

## WARN conditions

- Single-maintainer project adopting an SLA model with no on-call backstop.
- Dual licensing offered on a license the project cannot relicense (for
  example permissive code with absent copyright assignment).
- Hosted service that competes with the project's own downstream integrators
  without a stated tolerance rule.
- Sponsor tiers that create undisclosed roadmap influence for a single payer.
- Pricing anchored to competitor numbers instead of measured usage signals.

## INFO conditions

- Tier naming and disclosure wording.
- Ordering of the conversion path (sponsorship before SLA).
- Whether a funding manifest entry is worth adding now or after demand.

## Concrete failure modes

- Model-fit inflation: recommending enterprise SLA for hobbyist users because
  the maintainer likes the revenue figure.
- Capacity blindness: proposing managed hosting when weekly hours are single
  digit and no operator exists.
- License mismatch: dual licensing proposed without exclusive ownership or
  assignment, so the offering is legally unenforceable.
- Boundary drift: "free core" defined by vibes instead of enumerated
  features, so every future feature becomes contested.
- Evidence laundering: a competitor's public pricing recast as this project's
  expected revenue.
- Guardrail theater: stating "no dark patterns" while the tier design still
  sells faster security response.

## Anti-patterns to refuse

- "Just add a paid tier" with no user segment that demonstrably pays.
- "Relicense later, contributors will not notice."
- "Enterprise will pay for anything" used as the sole sizing argument.
- Any recommendation whose only support is a blog post about another project.
- Presenting one revenue model as universally correct for OSS.

## Quality checklist

- [ ] License and contributor terms read from the actual files, not assumed.
- [ ] Each model graded on license fit, maintainer load, persona fit, risk.
- [ ] Free-vs-paid boundary enumerated as explicit feature rules.
- [ ] Security fixes and documented public APIs stated as always free.
- [ ] Every number traceable to a source or marked `[UNVERIFIED]`.
- [ ] No shipped tactic depends on a BLOCKER condition.
- [ ] Escalation named where legal, tax, or contractual liability begins.

## Edge cases

- Copyleft core plus hosted service: distribution triggers differ by license;
  state the trigger instead of asserting compliance.
- Multi-company co-maintenance: monetization requires agreement, not a vote
  by the loudest maintainer; treat as ESCALATE.
- Grant-funded project: paid tiers may conflict with funder terms; check first.
- Already-funded sponsorship base: raising prices is a WARN, not a neutral
  change, because existing supporters made a promise-backed decision.
- Forked projects: monetizing a fork inherits upstream license constraints.
