# Level Flow Rubric

## Table of Contents

- [1. Brief and Zone Structure](#1-brief-and-zone-structure)
- [2. Routes, Joins, and Landmarks](#2-routes-joins-and-landmarks)
- [3. Encounter Cadence](#3-encounter-cadence)
- [4. Checkpoint Recovery](#4-checkpoint-recovery)
- [5. Stress Tests and Paper Playtest](#5-stress-tests-and-paper-playtest)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. Brief and Zone Structure

- Capture briefing constraints first: fantasy, setting, target playtime, player verbs, encounter roster, must-see beats, and forbidden content; mark unstated items as provisional assumptions.
- Draft a one-line player journey across 3-5 named zones, each with a landmark and a primary verb; enumerate the zones explicitly rather than describing a vague "journey".
- Concrete failure modes: no target duration or verb set; zones described only as "start, middle, end"; a landmark that appears in only one zone and cannot orient a lost player.

## 2. Routes, Joins, and Landmarks

- Provide a text route map with linked arrows showing the critical path, at least one optional path, every join/rejoin point, dead ends, and line-of-sight reveals.
- An optional path must rejoin the critical path; it may grant a shortcut or reward, but must not skip a required beat or checkpoint by accident.
- Name a recurring orientation landmark visible from multiple zones, plus a sightline or motif that tells a lost player where the main route resumes.
- Concrete failure modes: a branch with no rejoin that strands the player; an optional route that bypasses a mandatory encounter; route map prose with no actual links.

## 3. Encounter Cadence

- Place encounters on a stated cadence such as teach, test, twist, rest; teach, test, and at least one of twist or rest must be named.
- Introduce each new verb or enemy idea in a low-pressure teach beat before combining it with other ideas; rest beats are safe pauses, not empty filler.
- Concrete failure modes: a combined encounter before the verb is taught; nonstop fights with no rest beat; cadence asserted as "good pacing" without naming the beats.

## 4. Checkpoint Recovery

- Mark each checkpoint with its placement, recovery rationale, and the exact state a retry restores (safe platform, hazard state, defeated-enemy state, puzzle/valve state).
- Never place a checkpoint on a collapsing span or inside a hazard; if a hazard cannot reset, name a fallback restore point at the prior zone entrance.
- Concrete failure modes: checkpoint restores the player onto a broken bridge and loops them into repeated falls; retry state unspecified; checkpoint placed after the hazard instead of before it.

## 5. Stress Tests and Paper Playtest

- Stress-test three failure cases explicitly: lost player (orientation), bypassed encounter (route integrity), and checkpoint stranded before a hazard (recovery); revise the plan when a case fails.
- List assumptions, open questions with owners, and a paper-playtest checklist; never present an unrun paper check as a playtest result.
- Unresolved `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER`, or a UTF-8 BOM in the deliverable: the verification gate fails.

## 6. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing brief constraints, zone-by-zone plan, >= 3 enumerated zones, landmark, primary verb, critical path, optional path, rejoin, text route map with links, encounter cadence (teach/test plus twist or rest), checkpoint, restored retry state, recovery rationale, any of the three stress tests, assumptions/open questions, paper-playtest checklist, or any TBD/TODO/FIXME placeholder or UTF-8 BOM | Fail the spec; revise before paper playtest or implementation depends on it |
| WARN | No numeric target playtime; no sightline or visible-from orientation cue; no explicit "introduce new idea before combining" statement | Fix in the next revision; do not present the flow as final |
| INFO | Provisional assumptions labelled; open questions assigned to an owner; relative cadence proposed when timing is unknown | Track to closure with a paper or playtest check |

## 7. Edge Cases

- Player verbs unknown: design against baseline walk/jump and flag the assumption instead of inventing abilities.
- Target playtime unknown: provide a relative zone cadence and note that timing needs confirmation.
- Looping or hub-and-spoke level: give every loop arm a sightline back to the orientation landmark and an explicit rejoin.
- Hidden optional path: it may be missed entirely, but the critical path must still deliver the required beats and reach the exit.
- Lost session context: re-read the supplied brief and current flow plan before continuing.
