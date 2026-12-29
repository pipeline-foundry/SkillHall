# Combat Feedback Rubric

## Table of Contents

- [1. Telegraph and Timing Rules](#1-telegraph-and-timing-rules)
- [2. Counterplay Rules](#2-counterplay-rules)
- [3. Hit Feedback and Recovery Rules](#3-hit-feedback-and-recovery-rules)
- [4. Difficulty and Fairness Tests](#4-difficulty-and-fairness-tests)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Telegraph and Timing Rules

- Purpose stated first: what the attack tests and what it rewards, plus the combat fantasy.
- Telegraph uses at least two readable channels from different families: body pose/motion, audio cue, or color/light/marker such as a ring, line, or glint.
- Wind-up and impact timing are numeric (seconds or ms) and read against the player's reaction budget and defensive-verb timing.
- Delayed attacks announce the delay (rising or held tone, thickening line, final bright tick); a silent pause is not a telegraph.
- Failure modes: one tiny hand twitch, a cue visible only on repeat viewing, timing described only as "fast" or "slow".

## 2. Counterplay Rules

- At least one universal answer available on first exposure: dodge, block, or sidestep needing no memorized timing and no precise input.
- At least one skilled answer distinct from the universal one: timed parry, interrupt, punish window, or deliberate positioning.
- In combos, counterplay is named per strike, including which strike carries the safe gap and which punishes a greedy block or parry.
- Failure modes: the only answer is an exact-frame parry, perfect play is required, or the safe gap exists only after memorization.

## 3. Hit Feedback and Recovery Rules

- Hit feedback names the contact moment, stagger, and the audio/visual cue, plus what the player learns from that cue.
- Attacker recovery and defender stagger/recovery carry numeric values; recovery changes explicitly on whiff, on block, and on a punished parry.
- A whiff or a pillar/wall hit opening a punish window is stated, not implied by the animation.
- Failure modes: feedback claimed as "impactful" with no cue named, recovery length differing only by feel, no whiff/block variant.

## 4. Difficulty and Fairness Tests

- Difficulty tier is stated (first, easy, mid, hard) relative to the encounter context, not as a damage number.
- Paper tests cover first exposure, repeat, mixed with one other attack, and a failure/recovery case such as an early parry.
- Fairness gate: a player who sees the telegraph once can answer it; if the answer relies on memorization, the design fails and is revised.
- Unverified feel or timing claims are labelled provisional; they are never presented as measured playtest results.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing purpose, telegraph, two channels, numeric timing, universal or skilled counterplay, hit feedback, recovery or whiff/block variant, difficulty tier, first-exposure test, or any TBD/TODO/FIXME placeholder | Fail the spec; revise before any tuning or implementation depends on it |
| WARN | Channels present but same-family only; skilled answer named without its timing window; difficulty tier unstated per combo strike | Fix in the next revision; do not present the card as final |
| INFO | Provisional feel claims labelled; calibration test proposed for an assumed tier or baseline verb set | Track to closure with a paper or playtest check |

## 6. Edge Cases

- Player verbs unknown: design against baseline dodge and block, and flag the assumption instead of inventing verbs.
- No difficulty tier given: propose a relative tier plus the test that would calibrate it later.
- Fast first strike in a combo: give it a short glint or pose cue; speed does not excuse an unreadable strike.
- Ranged line attack: the sightline must leave a visible safe gap and its recovery after a pillar hit must be stated.
- Lost session context: re-read the supplied brief and current attack card before continuing.
