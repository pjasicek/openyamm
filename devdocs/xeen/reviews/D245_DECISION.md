# D-245: XD-11's lift core shuts a party in behind a bolted gate (2026-12-02)

A Discord player: "Bug in Tower of High Magic... if you do not open the Floor 1 Gate, if you try and take the elevator
Down from Floor 2, you will get stuck on the elevator and 'Unstuck' does not resolve it." The user asked three
deciders to choose between an engine picking fix and an XD-11 map fix. Answers: `D245_decider_1.md` (engine),
`_2.md` (the map), `_3.md` (scope and other maps).

## What was wrong

- **The map.** Lift b only runs once gate 2 (on the second floor) is open, but nothing makes the party open gate 1
  first. A party that rides lift b down lands in core1, the first floor's lift core, with gate 1 still bolted:
  - The bolted gate says "The lever beside it on the wall works the bolt", but the lever was only on the landing side.
  - The way back is clicking the cage's own planks, which a player does not think to try.
  - Walking over to the call button steps the party off the cage, so pressing it sends the empty cage back up.
  - Unstuck only lifts the party, so it can't help in a closed room.
  - Core2 has the same trap when the party rides lift c down from the top floor with gate 2 still bolted.
- **Not the engine.** At their lower stop the cage floors belong to the lower room, so the visible-room filter never
  hid them. A scripted real-game run (`output/xd11_lift_bug/realgame/`) confirmed it: at the lower stop the crosshair
  names the "Brass cage" and the use key carries the party back up.
- **The headless test harness.** `ScenarioRuntimeDriver::advanceIndoorScene` moved doors and lifts without moving
  their pick geometry, so headless hover and use found a moved door where it had started. This produced the first,
  wrong diagnosis.

## Outcome

| Call | D1 | D2 | D3 | Outcome |
|---|---|---|---|---|
| Engine picking change | drop: premise refuted | not needed | drop | **dropped** (verified in the real game) |
| Headless harness | fix through `IndoorRenderer::advanceWorldSimulation` | n/a | agrees | **fixed** (scenario driver) |
| Map fix | n/a | inside levers for gates 1 and 2 | levers, or a "ride" button on the cage (XD-02, XD-12) | **inside levers**: they also fix the dead end and make the bolted gate's text true |
| Gate 3 | n/a | none: core3 is reached only through gate 3 or by lift c, which needs gate 3 | agrees | **none** |
| Other maps | n/a | n/a | no other Xeen map has this dead end | **XD-11 only** |

Done:
- **Generator.** `level_generation/projects/xeen/xd11/dress.py` places `switch:gate1_inner` (core1, south wall
  [864, -896]) and `switch:gate2_inner` (core2, north wall [864, -256]). Each has its event
  `evt:gate{n}_inner_lever` on the same `gate{n}_open` variable, with the line "The bolt shoots back and the brass
  gate rises. The way out of the lift core is open."
  - Both levers of a gate move together, each pulling the other down, so the state they show never disagrees.
  - The ids were appended only: events 41 and 42, doors 24 and 25.
- **Map.** Rebuilt, audited (no change from the installed map's audit), checked (exits, drops, open sky, identity),
  playtested (all five playtests, 4 of 4 each), installed and baked.
- **New scenario.** `tests/scenarios/xeen/xd11_lift_gate_inside_lever.yml` uses only the crosshair and the use key:
  - it rides lift b down with gate 1 bolted;
  - the cage is named and rides back up from its lower stop (this failed headless before the harness fix);
  - it rides down again and leaves through gate 1 by the inside lever.
- **Harness.** `game/scenario/ScenarioRuntimeDriver.cpp` `advanceIndoorScene` now runs
  `IndoorRenderer::advanceWorldSimulation`.

Reversible: yes. The levers are generator lines with appended ids, and the harness change is one function.
