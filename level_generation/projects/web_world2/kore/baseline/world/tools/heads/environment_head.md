# Kore's environment: hazards, wells and things to use

Lane W of the Kore baseline, 2026-12-04. Everything in Kore's maps that acts on the party and is not a monster:
what it does, with numbers, where it is, and how it is built. The numbers are in `environment.yml`; the tables below
"Rules for every factor" are written from it by `tools/build_docs.py`. Edit the YAML or
`tools/heads/environment_head.md`, never this file.

## How Kore's environment is built

Hesper is the model, and Hesper's hazards are almost all map Lua: a timer that ticks once a second, asks where the
party is, and calls `evt.DamagePlayer` (`assets_dev/worlds/hesper/events/common/hesper_common.lua`,
`hesper_crown.lua`). Only lava, drowning and falls are engine rules. Kore follows the same pattern, so nearly every
row below is data and Lua.

What was checked in the engine, and what it changes in the concept:

| The concept says | The engine | The baseline |
| --- | --- | --- |
| Honey "slows anyone who steps in it" | A shallow liquid's `wade_speed` slows the party on indoor faces only, and only the party | Honey slows in the Apiary (indoors). There is no honey outdoors |
| Honey taps leave the party "slowed while it lasts" | Scripts cannot change the party's speed and there is no slowed condition | The tap takes 20 Speed until rest instead |
| Sap taps make "spell points come back faster" | No such buff | The tap fills the party's spell points once a day |
| Dew basins "refill each morning that the lamp gives" | The calendar clock runs under the held sky (K-2) | Basins refill at the calendar's midnight and say how many hours are left |
| "A fire spell lights" the flour dust | A script cannot learn what kind of damage a spell did | Six spark lamps: breaking one with anything lights the dust |
| Leaks "throw the party" | `evt.Jump` and `evt.PushParty` exist | As the concept |
| Ice shelves, sensor posts and hung hives break outdoors | The engine's outdoor destructibles load on no ordinary map today (`breakables.md`); ruling K-15 puts that work before slice 2 | The decks' structures become outdoor destructibles; hung hives, seed pods, sensor posts and decanting banks stay monster rows. The Rind is an indoor map, so its ice shelves and icicles are ordinary destructibles |
| The Regard "shares Hesper's storm strike circles" | Hesper's strikes are a Lua loop with a world effect as the warning; there is no ground decal | The Regard is that loop with its own numbers |
| Wheels and the drum hurt | Movers deal no damage | The hurt is a zone poll beside the mover |
| The Lilymere and the Sluice | Deep outdoor water drowns (a tenth of max HP a second) | All of Kore's outdoor water is shallow |
| Water in dungeons | Indoor water volumes are swum and dived in, with 15 s of breath | Three places to dive, the Sunken Terraces first (`breakables.md`, K-13) |

Numbers start from Hesper's and are scaled by where the hazard sits on Kore's curve: the Rind is Kore's first map
(Kreegfall's first half), Lastleaf is its Vharakesh. The last column of each table names the Hesper number used.
Lane C owns the monsters' side of every three-way effect and the MAW pass.
