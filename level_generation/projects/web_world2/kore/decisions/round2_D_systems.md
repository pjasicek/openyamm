# Second set, decider D: systems and balance (2026-12-04, first round)

Q1: B · confidence high
Why: A fixture row is a monster to every monster system: a broken one counts as slain in MAW's map completion (`OutdoorWorldRuntime::mapKillProgress`) and passes through bolster and MAW sizing, while the same breakable indoors has fixed hit points. So not C; slice 1 holds the proofs and a third of one deck.
Condition: W-9 copies the indoor contract (hp, title, `on_destroyed`, saved with the map).

Q2: A · confidence high
Why: MAW sizes monsters from one band a map (`combat/maw_balance.yml`: Firstleaf 117-124, Lastleaf 146-148); refill, bolster, held hour and death point are per map too, so a merged garden flattens stages 2 and 3.

Q3: A · confidence medium
Why: The 98 % parity, quiet rings and sweep drop points (`combat/TOTALS.md`) are checked on 113 walkable cells; more ground without Fly is more walking per experience point, or more monsters and a broken parity.
Condition: Tell the user that 160 on foot plays twice as wide as Hesper's flown maps.

Q4: A · confidence high
Why: Swim rules live in the indoor runtime only (`game/indoor/IndoorWater.h`); an outdoor copy is a second rule set for one lake, declined before (`MM9_WATER_SWIMMING_DESIGN.md`). C's extra map breaks the totals or stands empty.

Q5: C · confidence medium
Why: The fall is the kind the user named and D01's first lesson; half the eleven hold flyers that never fall (`combat/AMBUSH_TABLE.md`). A may fail the same way.
Condition: Occupants stay the room's placed, hidden group, moved by `evt.SetMapActorPosition`, never summons, so experience, refill and saves are unchanged.

Q6:
W-7: in, one saved door state drives the look, the swim rule and the valve's kill.
W-10: in for `dormant`; the box trigger only if it fires for every player's party (a guest sets off no trigger box, CO-111; plates work).
S-4: in, an optional argument on a shared call; M-1 must carry it to a guest.
S-8: out, a power-100 reagent is a new top tier carried home to every world, and MAW rates reagents by its own rule.
S-10: in, Lastleaf's stages hold three quarters of Kore's experience and have no death point (Hesper: one per outdoor map); as world data, not a `map_stats` column.
S-12: out, a field on a saved `JournalMapNote` for what the pin's line and the Lantern already say.
E-1: in, MM9's Lobber already makes this spawn request; pods pay no experience, so no farm.
E-3: in, polling position is a guess to re-tune for every speed and ruleset.

Q7: A · confidence high
Why: A lone character keeps every kill: 20.35 M on Kore against a four-party member's 10.07 M (`combat/TOTALS.md`). B pays twice under MAW, whose `MawExperienceRules::eventExperience` multiplies by 5 over party size; C needs 24 % more kill experience in rooms K-9 emptied.

Q8: C · confidence medium
Why: Free rest is a place rule the rest screen shows every time; the gate and beacons are the Web's own furniture, and Hesper's beacons are already clickable (`hh_kreegfall.lua` event 25). Hesper strands too: its route camps eight hours before casting home after an Overseer's drain (`devdocs/hesper/HANDOFF.md`).
Condition: On both planets the box refuses where the ruleset refuses Town Portal (`MawMonsterRules::teleportBlockedNearEnemies`).

Q9: A · confidence medium
Why: It is a set piece paying its row's loot only (`combat/bosses.md`), and a holotype is the pattern of a kind that has two wings everywhere else.

Q10:
1. Does the 98 % hold under MAW? Kore pays 1.4 M more in Directives than Hesper, the part MAW multiplies by party level. Ruling: compute both planets under MAW's formulas in `tools/derive.py` now and correct a gap over a tenth in `rulesets/maw/worlds/kore/balance.yml`, not in `directives.yml`.
2. Deck triggers in co-op: eight ambushes, sweeps and the Regard ask for the party's place, which is the host's (`OutdoorWorldRuntime::updateOutdoorTriggerVolumes`, CO-111). Ruling: the engine's outdoor trigger volume tests every player's party, and deck triggers are built on it, never as Lua position timers.
