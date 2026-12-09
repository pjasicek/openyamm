# Second set, convergence round (2026-12-04)

All five deciders have ruled. This file shows the tally and the arguments. Each decider now gives a final vote on
what is still split and on the nine questions the deciders themselves raised. The full first-round answers are in
`round2_A_player.md`, `round2_B_production.md`, `round2_C_series.md`, `round2_D_systems.md`, `round2_E_engine.md`.
You may change your vote where another decider's fact or argument is better than yours. Do not move just to agree.

## Unanimous in the first round (settled; listed so you know what stands)

- **Q1: B.** Outdoor destructibles (W-9) are done before slice 2, as a lane of their own beside slice 1.
- **Q2: A.** Two decks outdoors, the Rind as the indoor arrival map.
- **Q3: A.** The decks stay at 160 cells.
- **Q4: A.** Diving is an indoor thing on Kore; no outdoor water volumes.
- **Q5: C.** If the ceiling drop fails its proof, the slab breaks and the room's hidden monsters are moved under it
  (`evt.SetMapActorPosition`); both forms are tested in one room first.
- **Q6:** W-7 in, S-4 in, E-1 in.
- **Q7: A.** A lone character's experience is accepted.
- **Q8: C.** Hesper gets the way home (the gate ring and beacons), not the free rest.

## Split: vote again

**S1. S-8, a world may add reagents.** In: the player, the series, the engine. Out: production, systems.
- For: picking a moonflower and getting two of Enroth's reagents breaks the garden; named primal herbs are part of
  what the party takes home; it is one loader call (`GameDataLoader.cpp:4096`) with MAW's reagent power in its own
  columns.
- Against: four new items and icons when two existing reagents cost nothing; a power-100 reagent is a new top tier
  of alchemy carried home to every world, and MAW rates reagents by its own rule.

**S2. S-10, a third death point.** In: production, systems, the engine. Out: the player, the series.
- For: Lastleaf's stages hold three quarters of Kore's experience and have no death point; each death there adds a
  map load and a trek; Hesper has one per outdoor map; it can be a world-level point checked before the continent
  pair, leaving MM7 and MM8 alone.
- Against: the Arrival Terrace is safe and known, one handcar ride and one door from Lastleaf; the series wakes a
  party at one place a region.

**S3. Q9, the first griffin's wings.** Two: production, the series, systems. Four: the player, the engine (low
confidence).
- For four: it can be the first griffin a player ever sees, in a tube in the Cold Stacks; with two wings it is "the
  big one" in hindsight, with four it is what they tell a friend about; the body has three wing bones a side, so a
  second pair for one boss is six bones and keys copied with a lag.
- For two: on Kore a changed body plan is a Cull, and a holotype is the standard of a kind that has two wings
  everywhere else; the creature lane of slice 1 is already full; crest, tail fan, size and the dive out of the ice
  carry it; it is model-only work, so it can still be bought later.

**S4. S-12, a second map pin glyph for a ripe Cradle.** Out: production, the series, systems, the engine. In: the
player. The four propose instead: pin only ripe Cradles (no engine work, no change to the saved note). The player's
point: "where is fruit to eat" should be answered by a glance at the map.

**S5. E-3, `onChargeEnd` for actor scripts.** In: the player, production, systems, the engine. Out: the series
(the polling fallback looks the same). The four say polling a position must be re-tuned for every speed and
ruleset.

**S6. W-10, the box trigger half.** The `dormant` key is in (four of five). The box trigger: the engine decider says
no indoor scene has trigger volumes, so it is out; systems says in only if it fires for every player's party in
co-op; production says the generator writes plate rings and nothing needs it.

## Raised by the deciders: vote yes or no on each

- **N1 (the player).** Turn-based play: slice 1 plays the Lock's drop and the Hatch Warden in turn-based mode, and
  any tell, free window, flood or breath count that fails there is restated.
- **N2 (the player).** One shared visual mark on everything the party can break, and nothing unmarked breaks. The
  Lantern's rule today is "what is cracked breaks", but hedge panels, panes, hatches, logs and fence panels are not
  cracked.
- **N3 (the series).** "Cradle" names three things (the planting bed, the Docking Cradle, the Cradle of the Lamp in
  D14). Only the bed keeps the name; the other two are renamed before lines are voiced.
- **N4 (the engine).** W-9's scope: the 43 deck breakables that are structures become outdoor destructibles; the 22
  hung hives, seed pods and sensor posts stay monster rows (they are decorations, a second feature). The same
  check that refuses destructibles refuses outdoor trigger volumes: free those too, for the decks' ambushes.
- **N5 (the engine).** The outdoor bake reads the scene's destructibles so a broken structure's shadow goes; the
  twelve hedge panels are spaced or cast no baked shadow.
- **N6 (production).** A slice 0 before slice 1: two throwaway Map Studio maps that run the proofs (glass over the
  miniature, both forms of the slab drop, a swimmer row, the held hour; four vegetation patches, a hanging fixture,
  an unseen-box row), because every fallback changes room geometry or tree counts. Art lanes run beside it.
- **N7 (production).** Budgets: ask the user for Meshy and ElevenLabs caps of the order Hesper spent (2,135 and
  32,443 credits) before slice 1's creature, prop and voice lanes; until then stand-in bodies and unvoiced lines.
- **N8 (systems).** Compute both planets under MAW's formulas now and correct a gap over a tenth in
  `rulesets/maw/worlds/kore/balance.yml`, not in `directives.yml`.
- **N9 (systems).** In co-op the decks' ambushes, sweeps and the Regard must fire for any player's party, not only
  the host's: build them on the engine's outdoor trigger volume once it tests every player's party, never as Lua
  position timers.

Also carried as conditions, which stand unless you object by name: until W-9 the breakable rows take no damage from
map-wide spells such as Armageddon; W-9 copies the indoor contract (hit points, title, an event when broken, saved
with the map); the Limb is seen on the main way from the dock to the glass; the way-home box refuses where the
ruleset refuses Town Portal; the user is told that 160 cells on foot plays about twice as wide as Hesper's flown
maps.

## Answer format (at most 300 words)

    S1: in|out · moved yes|no · one clause
    S2: in|out · moved yes|no · one clause
    S3: two|four · moved yes|no · one clause
    S4: glyph|ripe-only pins · moved yes|no · one clause
    S5: in|out · moved yes|no · one clause
    S6: box trigger in|out · one clause
    N1 to N9: yes|no each, one clause only where you say no or add a condition
    Objections: any carried condition you object to, or "none"

Rules as before: read only; no edits, no git, no builds, no game runs.
