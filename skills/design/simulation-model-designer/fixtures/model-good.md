# Village grain simulation model (paper design)

State table: state variables with units, visibility, and initial values.
- grain (sacks, player-visible, initial 60)
- flour (sacks, player-visible, initial 20)
- bread (loaves, player-visible, initial 24)
- trust (0-100, player-visible, initial 90)
- winter severity (hidden, initial unknown until the shock turn)

Stocks and flows: sources, sinks, and conversions.
- Sources: farmers add 10 grain per turn (source); incoming trade adds bread.
- Sinks: villagers eat 6 bread per turn (sink); spoilage removes 1 grain per turn.
- Conversions: millers convert 5 grain to 4 flour; bakers convert 4 flour to 8 bread.
- Conservation: grain, flour, and bread are conserved except for the named sources and sinks above.

Actor rules: bounded rules using local state only.
- Miller: if local grain stock is at least 5, convert 5 grain to 4 flour; fallback: idle.
- Baker: if local flour stock is at least 4, convert 4 flour to 8 bread; fallback: idle.
- Player lever: set the tax (0-3 grain per turn) and the granary reserve target.

Time horizon: 20 turns; one tick is one turn (a day). Pacing expectations are unmeasured assumptions, not validated balance.

Invariants: no negative stock for grain, flour, or bread; trust stays within 0-100; queues stay bounded.
Failure criteria: bread at 0 for two consecutive turns, trust below 50, or any negative stock invalidates the playtest.

Paper trace: turn 1 tax 2 (grain 60 -> 48 after tax and farming, reserve grows); turn 2 mill and bake (flour and bread rise, villagers eat); turn 12 winter shock halves farmer grain inflow, millers idle on fallback when grain runs short, trust drops but no invariant breaks.

Tuning levers: tax rate, granary reserve target, miller conversion ratio, and winter shock size. Playtest question: does the reserve prevent the turn-12 shortfall from becoming a failure?
