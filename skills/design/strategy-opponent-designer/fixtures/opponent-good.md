# Rival merchant guild: opponent spec

Strategic goal: control two of three trade routes (win condition); bounded actions are undercut, blockade, or propose a truce, with an action budget of two moves per round.
Decision inputs: visible state (route ownership, player escorts, last-round prices) and remembered events (one broken truce); hidden state (player contracts and cash) is never read.
Priority rules (policy table): (1) if an undefended route and cash allow, blockade; (2) if undercut twice, undercut by 10%; (3) if losing two routes, propose a truce and fortify one. Fallback: undercut the cheapest route.
Information fairness: the guild signals intent by announcing a blockade one round early; players can infer escorts and prices but not contracts.
Counterplay: escort the route, sign a contract, or form an alliance; overextension failure: blockading without cash reserves loses the guild the next route.
Difficulty levers: planning horizon, risk tolerance, and truce memory; difficulty tier never adds resources. First-match readability test: a new player can predict the blockade after one match.
Scenario tests: opening (first contract), midgame (two-route swing), and losing (truce offer); regression check: no blockade loop when cash is zero.
