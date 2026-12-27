---
name: interview-guide-designer
description: "Designs a neutral semi-structured qualitative interview guide tied to a research question, with recruiting criteria, consent wording, open questions, probes, and an interpretation plan. Use when planning qualitative research interviews and the deliverable is a guide rather than a sales, customer-discovery, or therapy script. Do not use for customer discovery, survey or focus-group instruments, thematic coding of existing transcripts, invented participant quotes, or legal and medical advice; refer ethics approval and clinical concerns to the proper reviewer."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "qualitative-interviews,guide-design,consent,probing,recruitment-criteria,neutral-wording"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Interview Guide Designer

Turn a qualitative research question into an ethical, neutral interview guide. A guide is neutral when a participant holding the opposite experience can answer every question as easily as one who confirms the researcher's expectation.

**Honest status of this package:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`. Static contract checks pass. Empirical effectiveness across models and harnesses is unmeasured for this revision.

## Use when ... Do not use for ...

**Use when:**
- A research question exists and the deliverable is a semi-structured interview guide.
- Existing draft questions are leading, double-barreled, or yes/no and need neutral rewriting.
- Recruiting criteria, consent wording, probes, or an interpretation plan are missing.
- A pilot or cognitive pretest of guide wording is being planned.

**Do not use for:**
- Customer discovery, demand testing, or sales and persuasion scripts.
- Surveys, Likert instruments, or focus-group moderation guides.
- Thematic coding, theme extraction, or analysis of transcripts already collected.
- Inventing participant quotes, impersonating participants, or writing therapy intake.
- Ethics approval decisions, legal advice, or clinical guidance.

## Inputs

- Research question and how findings will be used.
- Participant group, recruitment route, and eligibility constraints.
- Time budget, modality, recording setup, and consent process.
- Any existing draft questions or topic list.

Missing input is declared as an assumption, never invented.

## Capability Contract

- `read_target` - inspect the brief, draft questions, and binding constraints before writing.
- `cross_check_evidence` - test each question for leading form and check every topic against the research question.
- `verify_state` - keep observations separate from assumptions and re-read the brief after any compaction.
- `emit_report` - deliver the guide, criteria, interpretation plan, and outstanding flags.

## Protocol

1. **Fix the phenomenon.** State what counts as relevant experience, and map each topic to a research question. Drop any topic that serves no analysis step.
2. **Set eligibility.** Write inclusion criteria a screener can apply without judgment, plus exclusions that stop the sample drifting to convenient insiders. Flag access, gatekeeping, and compensation implications without deciding ethics approval.
3. **Draft neutral questions.** Open stems, plain language, one idea per question. Reject presuppositional framing and agreement bait: if a participant with the opposite experience could not answer naturally, rewrite it.
4. **Order for safety.** Broad experience first; identity-linked, financial, or emotional territory later. Mark optional questions.
5. **Build the probe bank.** Cover example, meaning, comparison, and disconfirmation. Probes must never supply the answer.
6. **Write consent before length.** Purpose, voluntariness, recording, confidentiality limits, right to skip or stop, contact route. Check it can be read aloud in under two minutes without coercion.
7. **Plan interpretation.** Note-taking and transcript handling, memoing cadence, how negative cases will be sought, whether member-checking is feasible.
8. **Pilot.** Run a cognitive pretest with one or two colleagues. Record which questions produced confusion, and revise rather than explaining the question away.

## Failure Modes / Anti-Patterns

| Failure mode | Symptom | Correction |
| :--- | :--- | :--- |
| Confirmation guide | Questions drafted from the expected finding | Re-derive from the phenomenon, then add a disconfirming probe |
| Leading stem | "How stressful was the handoff?" | "How would you describe the handoff?" |
| Double-barreled item | Two ideas in one question | Split, and keep the one tied to the research question |
| Consent wallpaper | Dense paragraph nobody will read aloud | Short spoken script, one duty per sentence |
| Probe monoculture | Every probe is "can you say more" | One probe per function: example, meaning, comparison, disconfirmation |
| Topic dump | Many topics, no time budget | Rank by research relevance, cut to fit the stated minutes |
| Script theatre | Fully worded turns that block redirection | Word the opening, leave the middle open |
| Evidence inflation | Summary notes presented as findings or quotes | Label topic notes as topic notes; report no quote that was not recorded |
| Therapy drift | Emotional deepening without supervision | Name the referral route and the skip option |

## Worked Example

**Request:** "30-minute remote guide for a study of how early-career teachers describe using administrator feedback. Teachers in years 1-3, no incentives, power dynamics are sensitive."

**Produced:**

- *Eligibility* - include teachers in years 1-3 with at least one administrator-feedback experience; exclude administrators and administrators-in-training. Access note: recruiting through a principal raises pressure risk, so route invitations through a neutral channel.
- *Consent (spoken, ~60s)* - purpose, voluntary participation, recording and storage, confidentiality limits, right to skip any question or stop at any time, researcher contact.
- *Questions* - "Can you tell me about a time you received administrator feedback?" / "How did you decide what to use?" / "What made feedback helpful or difficult?" / "Can you describe a time it did not land well?" / "What should I have asked you today?"
- *Probes* - example ("what did that look like in practice?"), meaning ("what did that mean for your teaching?"), comparison ("how did that differ from other feedback?"), disconfirmation ("was there a case where the same feedback worked?").
- *Interpretation* - memo within 24 hours, track negative cases deliberately, separate topic summaries from analytic claims, member-check the summary with two participants if feasible.
- *Flags for local review* - ethics approval pending; implied-pressure wording to pilot-test.

Each question is answerable by a teacher who found the feedback useless. That is the neutrality test, not tone.

## Output Contract

Deliver, in this order:

1. **Guide** - welcome, consent script, questions in order, probe bank, closing question.
2. **Recruitment table** - inclusion criteria, exclusion criteria, and a one-line rationale per row.
3. **Interpretation plan** - note-taking regime, memoing, negative-case strategy, member-checking feasibility.
4. **Flags** - ethics, access, power-asymmetry, and pilot revisions still open.

Every assumed input is labelled as an assumption. No section may claim a pilot result, quote, or finding that was not actually produced.

## Verification Before Finishing

Check the draft against `references/interview-guide-rubric.md` and confirm:

- [ ] Every required topic has a question; no decorative topic.
- [ ] No question embeds a premise or invites agreement.
- [ ] Consent covers purpose, voluntariness, recording, confidentiality, skip/stop, contact.
- [ ] Probe bank covers example, meaning, comparison, disconfirmation.
- [ ] Eligibility is screener-applicable.
- [ ] Sensitive territory has a skip route.
- [ ] Interpretation plan names negative cases.
- [ ] No quote, pilot result, or finding is fabricated.
- [ ] Guide fits the stated time budget.

Any open BLOCKER from the rubric means the guide is not finished.

## STOP / Escalate

- **Stop and ask** if the research question, participant group, or time budget is genuinely ambiguous and no reasonable assumption exists.
- **Stop** if the request needs ethics approval, legal advice, or clinical care. Deliver the guide with consent and approval flags for local review.
- **Refuse and redirect** if asked to write leading questions, impersonate participants, invent quotes, or convert the guide into a sales or therapy instrument.
- **Escalate** if the topic implies risk of harm (self-harm, abuse, acute distress) beyond referral wording: the design decision belongs to a qualified supervisor.
- **Escalate** if access depends on gatekeepers who could identify participants against their wishes.

## Degraded-Mode Fallback

- **Time-pressured:** return a five-question core guide with a probe bank and an explicit list of omitted topics. Never silently shrink coverage.
- **Uncertain recruitment access:** supply provisional eligibility criteria marked for verification before use.
- **No brief available:** label every assumption and mark the guide provisional rather than guessing the research question.
- **Lost session context:** re-read the supplied brief and the current draft before continuing; this workflow is stateful.
- **Rubric unavailable:** apply the verification checklist in this file and state that the rubric was not loaded.
- **Evidence unavailable:** record the check as pending. Never report an unverified pilot, quote, or finding.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
