# Gameplay Systems Spec: Grapple-Swing Traversal

## Brief
- Genre: action platformer traversal.
- Target duration: 10-minute sessions with a 20-30s core loop period.
- Constraint: one-button feel and no copied title mechanics.
- Success question: do players choose a riskier route on a second run?
- [assumption] Single-player prototype slice.

## Core loop
Scan marked anchor -> hold to aim and release to swing -> land tap to stabilize -> choose next anchor -> repeat.
Loop period: 20-30s. Exit condition: route end or hazard reset to last anchor.

## Player verbs
- Anchor: hold the one button to aim at a marked point; risk is being grounded while aiming.
- Swing: release timing shapes the arc; risk is overshooting the landing zone.
- Land: tap to stabilize or cancel momentum; risk is a missed landing resetting to the last anchor.

## Decisions
- Safe short arc versus riskier long arc: faster route versus harder recovery.
- Greedy high anchor versus low anchor: better view versus longer exposure.
- Dominance check: every option retains a cost in tempo or recovery risk, so none dominates when the player reads the markers.

## State transitions
| Before | Trigger | After | Feedback |
| :--- | :--- | :--- | :--- |
| Grounded | Hold and release at apex | Airborne committed | Arc trail and rising tone |
| Airborne committed | Land tap | Grounded recovered | Dust puff and settle tone |
| Airborne committed | Miss landing | Reset to last anchor | Brief red flash and reset prompt |

## Feedback/progression
Observable feedback cues: arc trail length, landing ring, route markers, and audio tone per transition.
Progression is route mastery through visual route markers, not stat growth.

## Prototype slice
One room, three anchors, one hazard, one risky shortcut, and one feedback cue per transition.

## Playtest success criteria
- On a second run, players attempt the riskier route and can explain the trade-off.
- Players recover from a missed landing and reposition without asking what happened.

## Risks
One-button depth may collapse if timing windows are too forgiving.

## Open questions
Should route mastery unlock visual variants only?

Verifier: PASS — bounded loop with explicit decisions, transitions, feedback, and testable playtest criteria.
