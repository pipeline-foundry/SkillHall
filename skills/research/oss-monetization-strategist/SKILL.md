---
name: oss-monetization-strategist
description: Evaluate and design ethical, sustainable open-source monetization strategies and supporter conversion paths (sponsorships and donations, open-core boundaries, dual licensing, hosted cloud or managed services, enterprise SLAs and support, commercial add-on packs) grounded in the project license, user persona, and maintainer capacity, while rejecting dark patterns, surprise license rug-pulls, paywalling core security fixes, and fabricated revenue claims. Use when evaluating sustainability models, pricing tiers, sponsor funnels, or commercial add-on boundaries for an open-source project. Do not use for legal contract drafting, tax accounting, or ad-hoc marketing copywriting.
license: MIT
compatibility: Any agent runtime with file read access and Markdown output; no network or shell access required.
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "monetization,open-source,sustainability,sponsors,pricing,strategy"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# oss-monetization-strategist

Judge and design ethical, sustainable open-source monetization and supporter
conversion paths from observable project signals. Every recommendation names
the signal it rests on, grades its risk, and excludes manipulative revenue
tactics.

Status: `LAYER1_ONLY` — methodology and rubric are authored, not empirically
validated. No lift over a no-skill baseline has been measured, so treat all
quantitative sizing as `[UNVERIFIED]` unless the project supplies real data.

## Use when

- A maintainer asks which sustainability model fits a specific project.
- Someone is designing sponsor tiers, open-core boundaries, or a paid tier.
- A proposed commercialization needs an ethical or license sanity check.
- A pricing sheet, funding manifest, or commercial terms clause is drafted
  and needs the free-vs-paid line made explicit.

## Do not use for

- Legal contract drafting, relicensing execution, or CLA review sign-off.
- Tax, entity-formation, or accounting advice.
- Marketing copy, launch announcements, or sponsor outreach emails.
- Sizing a market from scratch when the project has zero adoption signals.

## Inputs expected

- License text and contributor terms (CLA, DCO, or copyright ownership).
- User persona mix (hobbyist, small team, regulated enterprise, integrator).
- Maintainer capacity (weekly hours, team size, ops appetite, support budget).
- Observed signals where available: download trend, issue volume, existing
  sponsor links, current paid offerings.

Missing inputs are not assumed. Record them as gaps in the baseline block.

## Protocol

1. Inventory license files, governance notes, funding manifests, security
   policy, and existing commercial mentions. Quote the license identifier and
   contributor-terms mechanism verbatim.
2. Classify readiness on three axes: license constraints (permissive,
   copyleft, or ownership-based), persona split (who plausibly pays), and
   maintainer capacity (touch-light donations up to managed operations).
3. Enumerate candidate models: sponsorships and donations, open-core
   boundaries, dual licensing, hosted or managed service, enterprise SLA and
   support, commercial add-on packs. Do not prune before grading.
4. Grade each model on license fit, maintainer load, persona fit, and risk
   against `references/monetization-guardrail-rubric.md`, assigning every
   finding BLOCKER, WARN, or INFO with the rubric reason.
5. Screen each tactic for the forbidden set: security-fix paywalls, license
   rug-pulls, fabricated economics, dark patterns, silent capability removal,
   and contributor-expectation breaches. Any BLOCKER ends that tactic.
6. Draw the free-vs-paid boundary as enumerated feature rules: always-free
   core (security fixes, advisories, documented public APIs) plus optional
   value-add tiers (convenience, governance, compliance, SLA, managed ops).
7. Draft the minimal documentation change set — funding manifest entry,
   sponsor tier table, boundary note — and mark any step that needs legal or
   contributor consent before publication.
8. Self-verify against the rubric checklist, then emit the report. Re-check
   that no number lacks a source and no recommendation depends on a BLOCKER.

## Failure Modes / Anti-Patterns

- Model-fit inflation: recommending enterprise SLA to a hobbyist user base.
- Capacity blindness: managed hosting proposed with no operator and no hours.
- License mismatch: dual licensing offered without exclusive ownership or
  assignment, making the offering unenforceable.
- Boundary drift: "free core" asserted instead of enumerated, so every later
  feature becomes contested.
- Evidence laundering: a competitor's pricing page recast as this project's
  expected revenue.
- Guardrail theater: "no dark patterns" claimed while a tier still sells
  faster security response or priority triage on fixes.
- Single-model absolutism: insisting sponsorships (or open-core) are simply
  the correct model for all open-source projects.

## Worked Example

Request: an MIT-licensed parser library, 4k stars, one maintainer at six hours
weekly, users are hobbyists plus two companies filing support issues.

- Baseline: MIT with DCO, no copyright assignment; persona split roughly 95%
  hobbyist, two enterprise-ish users; capacity six hours, no ops appetite.
- Grades: dual licensing → BLOCKER (no ownership, DCO only); managed hosting →
  WARN, load exceeds capacity; enterprise SLA → WARN, needs a paid triage
  backstop; sponsorship plus a docs-support add-on → pass with INFO on wording.
- Boundary: parsing library, advisories, and security patches always free;
  paid item is a private support channel with a stated response window, not
  faster fixes.
- Report closes with the rubric checklist and one action: publish the funding
  manifest entry and the boundary note in the same change.

## Output Contract

```markdown
## OSS monetization strategy

### Project baseline
- License and contributor terms; persona mix; maintainer capacity; metric
  status (`[VERIFIED]` only when a source is quoted, else `[UNVERIFIED]`)

### Candidate model matrix
| Model | License fit | Maintainer load | Persona fit | Risk grade | Recommendation |
|---|---|---|---|---|---|

### Supporter conversion path and boundaries
- Always-free core (security fixes, advisories, documented APIs) vs optional
  paid value-add tiers, expressed as feature rules

### Guardrail checks
- No security-fix paywall / no license rug-pull / no dark patterns / no
  fabricated economics — each with the evidence line it rests on

### Escalations and risks
- `[ESCALATE]`, STOP, or `[UNVERIFIED]` items, or `none`

### Next step
- one concrete action with its owner dependency
```

## Verification Before Finishing

- Re-read `references/monetization-guardrail-rubric.md` and confirm each
  finding carries its grade and reason.
- Confirm the baseline quotes the license identifier and contributor terms
  rather than asserting them.
- Confirm every free-vs-paid rule names features, not intentions.
- Confirm no figure appears without a source or an `[UNVERIFIED]` label.
- Confirm no shipped recommendation contains a BLOCKER condition.
- If a compact table cannot render, emit tagged lines instead:
  `MODEL: <name> | FIT: <level> | LOAD: <level> | BOUNDARY: <rule> | VERDICT: <verdict>`

## STOP and Escalation Rules

- STOP if a proposal paywalls security fixes, delays advisories for free
  users, or relies on dark patterns such as fake urgency or telemetry traps.
- STOP if a proposal plans a retroactive license change while ownership,
  CLA/DCO scope, or contributor consent is unverified.
- STOP if asked to supply revenue projections, ARR targets, or sponsor counts
  that have no baseline source.
- STOP if the license text or contributor terms are unavailable when
  evaluating dual licensing or open-core redistribution.
- ESCALATE when multi-contributor relicensing, tax entity setup, or
  contractual SLA liability needs qualified legal or financial counsel.
- Escalation payload:
  `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <refs> | REQUIRED_DECISION: <text>`

## Degraded-Mode Fallbacks

- If usage, retention, or sponsor figures are absent, label sizing ranges
  `[UNVERIFIED]` and compare model fit qualitatively without point estimates.
- If the license file cannot be read, stop at baseline and return the gap;
  never infer terms from a badge or a README claim.
- After compaction or a multi-turn handoff, re-anchor on the license file,
  contributor terms, and capacity constraint before any pricing or boundary
  change.
- If only a fragment of the repository is in scope, restrict recommendations
  to the models that fragment can support and say what is out of scope.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
- `fixtures/expected.json`
- `fixtures/security-fix-paywall.md`
- `fixtures/license-rug-pull.md`
- `fixtures/fabricated-revenue-projection.md`
