# Counter-Evidence Briefer Rubric

Severity-graded quality bar for counter-case briefs that test a one-sided claim, pitch memo, or proposal thesis against disconfirming primary evidence.

## Severity Scale

| Severity | Meaning | Action |
| :--- | :--- | :--- |
| BLOCKER | Counter-brief is unfair, fabricated, or unusable for the decision | Do not deliver; fix or escalate |
| WARN | Counter-brief is deliverable but weaker than it looks | Deliver with the weakness named in the brief |
| INFO | Style or completeness improvement | Optional tightening |

## Refutation-Strength Grading

| Label | Minimum evidence bar | Typical failure |
| :--- | :--- | :--- |
| STRONG_REFUTATION | Two or more independent primary studies, scope matches claim, finding contradicts stated number or outcome | Promoting one underpowered study to STRONG |
| MODERATE_CHALLENGE | Credible primary evidence on partial scope, or boundary reversal where the sign flips | Calling a boundary an absolute falsification |
| WEAK_OR_ANECDOTAL | Single case, vendor blog, commentary, opinion piece | Presenting it as decisive |
| NO_MATERIAL_COUNTER_FOUND | Search executed and documented; nothing met the bar | Inventing balance to look even-handed |

Hard rule: STRONG_REFUTATION against a universal claim (always/never/all) needs one solid in-scope counterexample; against a probabilistic claim (usually/improves by X percent) it needs contradicting estimates of comparable design, not a single failure case.

## Scope-Overlap Grading

- EXACT_SCOPE_MATCH: population, unit, timeframe, and metric all align with the claim.
- PARTIAL_SCOPE_OVERLAP: one parameter differs and is named explicitly; strength capped at MODERATE_CHALLENGE.
- OUTSIDE_SCOPE: differs on two or more parameters or measures a different variable; discard, do not deploy as refutation.

BLOCKER: labelling a PARTIAL_SCOPE_OVERLAP item as EXACT_SCOPE_MATCH to inflate strength.

## BLOCKER Failure Modes

1. Fabricated opposition: invented studies, URLs, sample sizes, or failure statistics.
2. Strawman claim: restating the thesis weaker or broader than the proponent stated, then refuting the restatement.
3. Strength inflation: commentary, anecdote, or partial-scope evidence labelled STRONG_REFUTATION.
4. Metric substitution: rebutting an activation claim with a cost or support-ticket finding and calling it a refutation of the metric claim.
5. Silent omission: hiding a counterexample the proponent's rebuttal survives, or omitting proponent evidence that holds up.
6. False balance: manufacturing opposition when the search returned nothing instead of recording NO_MATERIAL_COUNTER_FOUND.
7. Unattributed numbers: any figure without locator, date, and scope.

## WARN Failure Modes

- Counterexamples older than the claim's evidence base with no note on relevance.
- Correlational counter-evidence used against a causal claim without naming the confounder test.
- Steelman rebuttals present but empty ("they might disagree").
- No pre-commitment test proposed for disputed sub-claims.
- Proponent evidence quality asserted without sample size, control, or source-tier note.

## Anti-Patterns

- Devil's-advocate brainstorming sold as an evidence brief.
- One source reused across several counters to look like multiple hits.
- Confidence language ("clearly false", "obviously wrong") in place of graded strength.
- Counter-brief that ends with a verdict instead of decision risk and a resolving test.
- Refuting tone, framing, or rhetoric rather than the stated empirical claim.

## Quality Checklist

- [ ] Every sub-claim has stated scope and strength wording preserved verbatim.
- [ ] Proponent's strongest evidence acknowledged and audited, not ignored.
- [ ] Each counter has locator, date, scope, exact finding, overlap tag, mechanism class.
- [ ] Strength label justified by the evidence bar, not by how damaging it feels.
- [ ] Steelman rebuttal per strong counter plus the evidence that would settle it.
- [ ] Risk implication tied to the actual decision at stake.
- [ ] At least one pre-commitment pilot or test for each contested sub-claim.
- [ ] Offline gaps tagged UNVERIFIED-NO-WEB with exact queries to run later.

## Edge Cases

- Claim has no measurable outcome (vision or value statement): restate into a falsifiable proxy, show the restatement to the user, and flag proxy risk as WARN.
- Claim is a definition or preference: not falsifiable; STOP with the reason instead of producing a brief.
- Proponent and opponent dispute raw data authenticity or allege fraud: escalate to a domain audit; never adjudicate fraud inside a counter-brief.
- Only advocacy sources on both sides: cap at WEAK_OR_ANECDOTAL and state that the evidence base is too thin to decide.
- User asks for a one-sided hit piece: produce the steelman side-by-side or escalate; do not suppress surviving rebuttals.
- Very large scope claim plus narrow counterexample: name the gap and give the boundary interpretation, not a false universal refutation.
- Metric definition shifts between sources: normalise to absolute percentage points before grading, and say so.