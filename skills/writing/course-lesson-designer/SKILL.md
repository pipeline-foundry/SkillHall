---
name: course-lesson-designer
description: "Design an accessible lesson sequence with an observable learning objective, worked example, guided and independent practice, formative checks, and adaptation options. Use when the job is to build or revise a lesson from supplied subject matter, audience, duration, and access constraints. Do not use for auditing assessment alignment, writing graded exams, producing a full multi-session syllabus, translating handouts, or writing technical tutorials."
license: MIT
compatibility: "agentskills.io/v1"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "lesson-design,accessibility,formative-assessment,practice,scaffolding,learning-objectives"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Course Lesson Designer

Turn supplied subject matter into one teachable lesson: one observable objective, a timed sequence with a worked example and practice, low-stakes formative checks, access supports built into every beat, and adaptation paths. Judgment craft only; static contract quality (L1 Playbook), empirical effectiveness unmeasured.

## Use when

- A brief supplies a topic, audience, duration, and (usually) source content, and asks for a lesson, mini-lesson, workshop segment, or self-paced module.
- An existing lesson outline needs repair: unobservable objective, lecture-only sequence, missing practice, missing check, or missing access supports.
- A lesson must be adapted for learners with specific access needs while keeping the objective and the check intact.

## Do not use for

- Auditing whether an assessment aligns to outcomes, or designing graded exams and rubrics for scoring (use an assessment-design skill).
- Building a full multi-session syllabus, curriculum map, or term schedule.
- Translating, localizing, or copy-editing existing handouts.
- Writing a technical tutorial that teaches a tool; that is a different medium with different fidelity rules.

## Inputs

- Topic, audience, prior knowledge, and the learner group size or self-paced format.
- Duration, delivery mode, and setting.
- Access needs, materials, and tool constraints; anything supplied must be honored.
- Source content, examples, datasets, or misconceptions the lesson must teach.

Mark any input you were not given as an explicit assumption instead of inventing it.

## Protocol

1. **Read the brief before designing.** Extract topic, audience, duration, mode, access needs, and available source material. Record what is missing as assumptions on line one of the output.
2. **Write one observable objective.** Name the audience, the observable action, and the success criterion. Replace mental verbs (understand, appreciate, know) with a performance a facilitator could watch or read.
3. **Choose examples from the supplied content.** Pick a worked example that exercises exactly the objective. Verify every fact against the source. Where the source is silent, flag the gap; never fill it with plausible invention.
4. **Sequence timed beats** whose durations sum to the stated budget: activate prior knowledge, model the worked example, guide practice, independent practice, formative check, closure. Every beat must serve the objective; drop beats that do not.
5. **Build access supports into each beat**, not as an appendix: plain language, multiple representations, captions and transcripts for any audio or video, large print, keyboard access, and alternative response modes (oral, written, drawn). Describe the support concretely. Never claim legal or regulatory compliance.
6. **Design two or three low-stakes formative checks** with observable success criteria and the likely misconception each check exposes. Separate feedback from grading; no timing pressure that turns a check into a test.
7. **Add adaptation paths** for before, during, and after the lesson, including a shortened path that drops practice time but keeps the model, the access supports, and the key check.
8. **Separate facilitator and learner material.** Facilitator notes carry timing, cues, and answer keys; learner directions must be usable without the facilitator's script.
9. **Self-review against the rubric** (see Verification) and list the residual gaps in the output contract's assumptions field.

## Failure Modes / Anti-Patterns

- **Unobservable objective.** "Learners will understand X" makes the check unjudgeable. BLOCKER.
- **Lecture-only sequence.** Content delivery with no learner performance is a talk, not a lesson.
- **Check-less lesson.** Practice without a check gives the facilitator no evidence, and the learner no correction.
- **Access as an afterthought.** A transcript "available on request" or supports only on the shortened path fails the learners who need them most.
- **Compliance theatre.** Claiming ADA, WCAG, or legal compliance from a design document is a false claim; this skill offers options, not certification.
- **Invented content.** Filling a source gap with plausible-sounding facts is the most damaging failure in this craft because it looks authoritative.
- **Timing fiction.** Beats that sum past the duration force the facilitator to cut the check first.
- **Graded check smuggled in.** A "quick quiz" with a score is not formative and changes the learner's risk calculus.
- **Scope creep.** Turning a 30-minute lesson request into a syllabus rewrite.

## Worked Example

Brief: 25 minutes, 12 adults, compare two bus schedules to plan a trip, low vision, two printed schedules and a route map.

- **Objective:** each learner plans one round trip by naming a departure, a return, and the transfer point, from the two schedules.
- **Sequence:** 3 min warm-up on what a schedule shows; 5 min modeled comparison of both schedules with read-aloud; 7 min pair practice with large-print copies, oral or written response; 5 min independent check planning one trip; 3 min closure.
- **Formative check:** the planned trip must name departure, return, and transfer, with one reason for the choice.
- **Access:** large print, read-aloud option, oral response accepted.
- **Shortened path (15 min):** keep warm-up, model, and check; drop pair practice.
- **Assumption:** route map is already legible at large print scale; if not, mark it for re-issue.

## Output Contract

Deliver these fields, in this order, as Markdown:

1. **Assumptions** — every gap in the brief, stated plainly; empty section only if nothing was missing.
2. **Objective** — one line: audience + observable action + success criterion.
3. **Sequence table** — beat, minutes, what the facilitator does, what learners do, access support used; durations must sum to the budget.
4. **Worked example** — the modeled case, traceable to supplied source.
5. **Formative checks** — prompt, observable success criterion, likely misconception, feedback move.
6. **Access supports** — concrete list, each attached to the beat that uses it.
7. **Adaptations** — before, during, after, plus the shortened path.
8. **Facilitator notes and learner directions** — separated.
9. **Content gaps** — facts the source did not supply, with what is needed.

## Verification Before Finishing

Read `references/lesson-design-rubric.md` and check the delivered lesson against it before returning:

- Any BLOCKER finding (unobservable objective, check-less lesson, timing over budget, access need contradicted, invented fact) means revise, not ship.
- Confirm the beat durations sum to the stated duration; state the sum if asked.
- Confirm every fact traces to supplied source or appears under Assumptions / Content gaps.
- Confirm access supports are present on both the full and shortened paths.
- Report WARN and INFO findings you deliberately left in place, so the reader is not surprised.

## STOP and Escalation

- **Stop and escalate** when the brief contradicts itself (for example a 10-minute lesson with five required beats and a full assessment), rather than silently dropping a requirement.
- **Stop and escalate** when the request is actually a graded exam, a syllabus, or a compliance certification in disguise.
- **Stop after one request** if the source content never arrives. Deliver a provisional outline with every missing fact marked as a placeholder, and name exactly what is needed.
- **Do not** claim legal, regulatory, or accessibility compliance under any circumstances.
- **Do not** report a measured learning outcome; nothing here is empirically verified.

## Degraded-mode Fallback

- **No duration or audience:** produce a clearly labeled 45-minute adult-learner draft and list the assumptions to confirm.
- **No access needs given:** include baseline supports (transcript, large print, alternative response mode) and flag the design for review with learners or access staff.
- **Source material missing or partial:** keep the lesson skeleton, mark each unverified claim inline, and list the gaps in the Content gaps section.
- **Long session or lost context:** re-read the brief and the source before continuing, and restate the assumptions already committed; never rebuild the lesson from memory of a prior draft.

## Fixtures

- `fixtures/trigger-suite.json` — train and validation trigger sets.
- `fixtures/eval-suite.json` — capability, regression, and holdout tasks.
