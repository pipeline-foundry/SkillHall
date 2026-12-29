# Quest Structure Spec: The Cold Forge

Premise: the blacksmith's forge goes cold before dawn; player fantasy is a resourceful apprentice restoring the village livelihood. Target session length: 20 minutes. Content limits: one primary objective, one optional branch, village and mine only. Available mechanics: gather, talk, repair, carry. Tone: grounded craft fantasy; forbidden: invented guild lore or economy values.

Primary objective: relight the forge by finding coal before dawn. Completion condition: the forge flame burns visibly and the anvil flag is set when the player delivers coal and works the bellows.

Prerequisites: speak with the blacksmith to accept the contract and inspect the cold forge; the entry lock is the forge-contract flag before the mine becomes accessible.

State table and linked state-transition map:
| State | Entry condition | Exit condition |
| S1 Briefing | Accept contract from blacksmith | Inspected cold forge -> S2 Coal Search |
| S2 Coal Search | Mine unlocked by contract | Coal collected -> S3 Return |
| S3 Return | Carry coal | Coal delivered -> S4 Resolution |
| S4 Resolution | Coal delivered and bellows intact | Forge flame lit -> Completed |
Optional branch path: S2 -> Bellows Repair -> rejoins at S3 before coal delivery.

Optional branch: help the apprentice repair the bellows. Branch unlock: ask the apprentice about the rattling noise while in S2. Payoff and effect on the main path: faster relighting and a cosmetic apron, cutting 2 minutes from the carry step; the primary objective and completion condition are unchanged. The branch rejoins the main path at S3.

Failure states and recovery: mine collapse seals the coal cache (fail condition: mine exit blocked with no coal carried), producing the Coal Lost failure state. Recovery route: take the apprentice's spare coal as an alternate approach, forfeiting the branch cosmetic, or restart from the last checkpoint at the mine entrance; partial progress keeps the briefing flag. No dead end and no soft-lock: if both the spare coal and the checkpoint retry fail, return to the blacksmith for a reduced delivery with no unique reward so the quest remains completable.

Pacing beats (provisional estimates pending a paper check):
Beat 1 - Setup and briefing: 3 min.
Beat 2 - Mine search and coal gathering: 10 min.
Beat 3 - Return and relighting: 5 min.
Beat 4 - Resolution and reward handoff: 2 min.

Reward links: relighting the forge grants a one-time gear upgrade tied to the high-risk mine beat; the optional branch adds a cosmetic at a low-risk tier. Duplicate farming check: the gear upgrade is one-time and the coal cache does not respawn, so no duplicate farming or repeatable reward exploit exists.

Assumptions: baseline carry and interact verbs are available; pacing durations are provisional. Open questions: confirm the bellows shortcut timing with the quest lead (owner: quest lead).
