# Usability Test Plan Rubric

## Table of Contents

- [1. Research Questions and Participant Criteria](#1-research-questions-and-participant-criteria)
- [2. Task Scenarios and Success Definitions](#2-task-scenarios-and-success-definitions)
- [3. Neutral Moderation and Observation Capture](#3-neutral-moderation-and-observation-capture)
- [4. Consent, Recording, and Privacy](#4-consent-recording-and-privacy)
- [5. Severity Classes](#5-severity-classes)
- [6. Failure Modes and Anti-Patterns](#6-failure-modes-and-antipatterns)
- [7. Edge Cases](#7-edge-cases)

## 1. Research Questions and Participant Criteria

- Research questions or study objectives state what the team needs to learn in observable, decision-relevant terms.
- Session format and logistics are explicit: moderated or unmoderated, remote or in-person, duration, locations/links, and operator roles.
- Participant criteria include target profile, screening questions, recruit mix, and explicit exclusions; internal or expert users are excluded unless justified.
- Failure modes: testing without a research question; recruiting "some users" with no criteria; using colleagues as proxies for target users.

## 2. Task Scenarios and Success Definitions

- Each task scenario states a realistic goal and starting state in neutral user language, with no UI hints or control names.
- Success, partial success, and failure are defined before sessions using observable evidence (goal reached, saved final state, hints needed, abandonment), not preference alone.
- Failure modes: writing "Click the Settings tab, then open Billing"; defining success as merely reaching a page; redefining success after watching recordings.

## 3. Neutral Moderation and Observation Capture

- Moderation is neutral: read scenario wording verbatim, use a think-aloud prompt, ask non-leading probes such as "What are you thinking?", and never name controls or confirm the expected path.
- Intervention rules specify when a moderator may assist, the maximum hint allowed, and how every hint is logged and attributed to partial success or failure.
- Save ease or satisfaction questions for after task completion; an ease question during a task is leading and interrupts behavior.
- Observation capture names fields (task, time, outcome, blockers, quotes, hints, final state), an issue severity taxonomy, and how contradicting evidence is recorded.
- Concrete failure mode: moderator says "How easy was that?" mid-task, or no note-taker fields exist so analysis relies on memory.

## 4. Consent, Recording, and Privacy

- Require informed consent before participation and before any recording, explain what screen, audio, or video is captured, and offer participation without recording.
- State the recording decision even when nothing is recorded; anonymize or pseudonymize participant identifiers in notes and clips.
- Store data in access-controlled storage, define a retention period and deletion action, and tell participants how to withdraw and request deletion.
- Failure modes: recording without consent; keeping clips indefinitely; promising confidentiality the team cannot meet.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing research questions, session format, participant criteria, task scenarios, success/partial/failure definitions, neutral moderation, intervention rules, observation capture, consent, recording decision, anonymization, secure storage, retention, pilot, or empirical-honesty statement; UTF-8 BOM; unresolved TBD/TODO/FIXME/XXX/PLACEHOLDER; affirmative anti-patterns (leading control or path wording, evaluation question during task, premature success-rate or findings claim) | Fail closed: exit 1, do not run or approve the plan as written |
| WARN | No issue severity categories; no rule for recording contradicting evidence | Track to closure before sessions; exit 0 if no blockers |
| INFO | No open questions, unconfirmed items, or owners recorded | Track as low-priority completeness note; exit 0 if no blockers |

## 6. Failure Modes and Anti-Patterns

- Task instructions that give away the UI path ("Click the Settings tab, then open Billing").
- Leading probes or ease ratings during the task instead of neutral, post-task questions.
- Claiming a success rate or findings before the planned sessions occur.
- Undefined partial success, so any moderator hint is silently counted as success.
- Collecting unnecessary personal data, recording without consent, or leaving retention unstated.
- Leaving placeholders in a plan presented for pilot or approval.

## 7. Edge Cases

- Prototype incomplete → test a clearly bounded slice, exclude absent flows (for example billing), and list untested paths.
- Participants cannot be recorded → offer participation without recording and capture typed notes instead.
- Unmoderated remote format → keep verbatim tasks, predefined success rules, and a way to report blockers without a live moderator.
- Internal or expert testers used for a pilot → exclude them from findings and label the pilot as non-empirical.
- Conflicting observations → record both in the evidence log; do not discard disconfirming notes.
- Lost session context → re-read the supplied brief, current plan decisions, and open questions before continuing.
