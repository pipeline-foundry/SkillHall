---
name: customer-discovery-interviewer
description: "Plan and run evidence-grounded, neutral customer discovery interviews with recruitment, consent, probes, synthesis, and decision implications. Use when you need to understand a customer problem or workflow before committing to a product decision. Do not use for sales demos, pitching, usability testing, NPS surveys, or recruiting beta testers."
license: MIT
compatibility: "Portable across agent harnesses. Requires no tools, network access, or vendor-specific features."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "customer-discovery,interviewing,qualitative-research,consent,evidence-synthesis"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Customer Discovery Interviewer

Produce a neutral interview plan and a decision-ready synthesis that separates observed behavior from assumption, without pitching.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. This is a judgment playbook validated by static contract review only. Its empirical lift is unmeasured; no promotion receipt exists for this revision.

## Use when

- A product, pricing, or roadmap decision must rest on how customers actually work today.
- A team keeps converting discovery calls into demos and needs neutrality guardrails.
- Existing interview notes or transcripts must become themes, negative cases, and a next step.

## Do not use for

- Sales demos, pitch decks, battle cards, or objection handling.
- Usability testing of an existing interface, NPS or other quantitative surveys.
- Beta recruiting, onboarding email copy, or press communication.
- Statistical inference on churn or segment data; that needs an analyst, not interviews.

## Inputs

- The decision the interviews should inform and who owns it.
- Target role or segment plus recruitment constraints.
- Current assumptions and any existing evidence.
- Time, consent, recording, and retention constraints.

## Protocol

1. **Fix the decision first.** Write the decision, the assumptions it depends on, and mark each assumption untested. If the decision is already made, stop; interviews would only ratify it.
2. **Define eligibility.** Name the firsthand experience a participant must have had (recent, personal, specific). Write a short screener that excludes proxies, vendors, and enthusiasts who lack it.
3. **Draft consent.** Cover voluntariness, skipping questions, recording permission, retention period, withdrawal, and quoting. Recording is opt-in and revocable mid-session.
4. **Build a neutral guide.** Open on the last real incident. Order: current workflow, frequency, workarounds, cost, decision rights, alternatives tried, outcome. Product names stay out until the workflow is fully described.
5. **Attach probes per question.** Who else was involved, what did they do, how long did it take, what did it cost, what did you try instead, what happened next.
6. **Run sessions.** Record verbatim notes in a quote column and interpretation in a separate column. Log disconfirming statements as they occur, not later.
7. **Synthesize without inflating.** Group into themes with participant counts, keep negative cases beside each theme, and distinguish mention counts from prevalence. Six conversations show a pattern; they never show a rate.
8. **Recommend evidence, not roadmap.** Propose the next interviews, segments, or decision gate. A bounded prototype recommendation requires the job to be frequent, costly, and owned by the interviewee.

## Failure Modes and Anti-Patterns

Ground each of these in the rubric before shipping a synthesis.

- **Pitch creep (BLOCKER):** the guide mentions the product before the participant describes their workflow; answers become polite reactions to a demo.
- **Leading question (BLOCKER):** the question contains its answer, so agreement means nothing.
- **Consent drift (BLOCKER):** recording continues after permission was declined, unclear, or withdrawn.
- **Assumption laundering (BLOCKER):** an inference is restated as a finding without a quote or observation behind it.
- **Prevalence from a small sample (BLOCKER):** "most customers" or "the market needs" from a handful of sessions.
- **Enthusiast-only sample (WARN):** recruiting people who already like the product, then reading agreement as demand.
- **Missing negative cases (WARN):** the two participants who solved the job differently vanish from the report.
- **Merged voices (WARN):** quotes and interviewer interpretation stored in one field.
- **Recall smoothing (WARN):** "usually" answers accepted without anchoring to a dated instance.
- **Roadmap theater (WARN):** the summary ends in a feature recommendation the evidence cannot carry.

## Worked Example

Decision: should we build a reconciliation import for solo bookkeepers?

Untested assumption: manual reconciliation is frequent, costly, and owned by the bookkeeper.

Guide excerpt: "Walk me through the last time a client's bank feed didn't match your records." Probes: what did you do first, who else was involved, how long did it take, what did you try before that, what happened after.

Session note: participant 4 exports to a spreadsheet and hands off monthly; participant 6 says their accountant owns reconciliation. Both are logged as negative evidence.

Synthesis: 5 of 7 participants described manual matching, but the two exceptions show the job is not universal in this segment. Themes stay provisional, confidence low, sample limited to seven. Next step: interview three bookkeepers who export but do not reconcile manually, plus one accountant-managed practice, before any import work is scoped.

## Output Contract

1. **Decision and assumptions** — the decision, owner, and each assumption marked untested or supported.
2. **Eligibility and screener** — inclusion criteria plus exclusion rules, with the disqualifying conditions named.
3. **Consent script** — voluntariness, skipping, recording, retention, withdrawal, quoting.
4. **Neutral guide** — ordered questions with probes, and the point at which the product may be named.
5. **Evidence table** — one row per theme: participant count, supporting quote, negative cases, confidence, sample limitation.
6. **Decision implications** — what the evidence supports, what it explicitly does not, and the next evidence step or gate.

Every row of the evidence table must be traceable to a specific session; state "no interview evidence" rather than filling the gap with reasoning.

## Verification Before Finishing

Check the deliverable against `references/discovery-interview-quality-rubric.md`:

- Every BLOCKER grading in the rubric is cleared in the guide, consent script, and synthesis.
- No question contains its own answer; product names appear only after workflow description.
- Recording, retention, withdrawal, and quoting permissions are stated explicitly.
- Each theme carries a count, at least one negative or disconfirming case, and a confidence label.
- Small samples are labeled provisional; no prevalence or segment-wide claim is made.
- The deliverable ends in a next evidence step, not an unsupported roadmap commitment.

## STOP and Escalation

- Stop collecting when the decision is supported by repeated themes, negative evidence is recorded, and no new participant type is adding information.
- Stop and continue in notes-only mode when recording permission is refused, unclear, or withdrawn.
- Stop the session immediately if the participant withdraws or asks to skip a topic; do not resume that topic.
- Escalate to the research or privacy owner on any consent deviation, leaked recording, or quote-permission gap.
- Escalate instead of concluding when the sample cannot carry the decision, or when the requester pressures you to convert themes into revenue claims.

## Degraded-Mode Re-Anchoring Fallback

- **No interviews run yet:** deliver the screener, consent script, guide, and evidence-table template; state that no findings exist.
- **Notes or transcripts only:** treat as weaker evidence, cite the source type, and mark every theme provisional.
- **Small or quantized context window:** work one section at a time and emit flat lines `THEME | COUNT | NEGATIVE | CONFIDENCE | NEXT STEP` instead of tables.
- **Lost session state:** re-read the original brief, notes, and any delivered synthesis on disk before continuing; never reconstruct findings from memory.
- **Unavailable artifact:** state that the evidence is pending; never claim a session, recording, or measurement that did not happen.

## References and Fixtures

- `references/discovery-interview-quality-rubric.md` — severity grading, failure modes, checklist, edge cases.
- `fixtures/trigger-suite.json` and `fixtures/eval-suite.json` — trigger split and eval tasks.
