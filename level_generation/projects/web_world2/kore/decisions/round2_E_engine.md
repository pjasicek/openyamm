# Second set, decider E: the engine (2026-12-04, first round)

Q1: B · confidence high
Why: The code is whole but dormant. `game/maps/OutdoorSceneYml.cpp:3445` refuses it on a classic map and `destroyOutdoorDestructible` (`OutdoorWorldRuntime.cpp:15867`) plays a sound and runs nothing. My size: 4 to 5 days for whole structures (lift the check, break and hit events, effect, Studio key, bake). Slice 1's third of Firstleaf holds one of the 43, so A buys nothing.
Condition: structures only (Q10).

Q2: A · confidence high
Why: A map has one sky, one held hour and one bake, so a merged garden loses K-2's two hours. Only as a BLV does the Rind get what an ODM lacks: real destructibles, a pool to dive in (`game/indoor/IndoorWater.h`) and glass that is walked on.

Q3: A · confidence medium
Why: 256 is where 16-bit terrain node indices end (`OutdoorRenderer.cpp:2470`); tests cover 160 only, and Vharakesh's bake is 103 MB there. The eye reaches 38,900 units at `view_distance` 2.4, itself unmeasured: a larger grid adds walking and bake, not view.

Q4: A · confidence high
Why: Outdoor swimming is the design's phase 6, 8 to 12 agent days, and the user declined it (`MM9_WATER_SWIMMING_DESIGN.md`, Status). With a Studio key, swimmers and co-op I put it at 12 to 15: a surface apart from the heightmap, a second movement controller, the bake. The Rind's pool is a dive under open sky.

Q5: C · confidence medium
Why: The engine half holds: `destroyIndoorDestructible` (`IndoorWorldRuntime.cpp:25292`) drops every grounded actor whose floor is the slab's, hidden or not, and Studio's `floor_height` stands a monster on a hanging platform. A failure would most likely be in Studio's construction, which C avoids with the same picture: hidden monsters are unseen until the slab goes.
Condition: one small engine allowance: `placeMapActorAt` (`:15304`) refuses a walker more than 16 over a floor.

Q6:
W-7: in, before slice 3; the engine moves a volume's top with a door (`IndoorSceneYml.cpp:1418`) and Studio's water schema lacks only the key.
W-10: in, the `dormant` half, which the engine reads (`IndoorSceneYml.cpp:2435`); the box trigger out, since no indoor scene has trigger volumes.
S-4: in, `titleOverride` is in the dialogue context and the save; this box is the Cradle's whole UI.
S-8: in, one loader call (`GameDataLoader.cpp:4096`), MAW's reagent power in its own columns.
S-10: in, as a world-level point checked before the continent pair, leaving the MM7 and MM8 cases (`GameApplication.cpp:19041`) alone.
S-12: out, a new field in the binary save (`SaveGame.cpp:2220`) for a glyph; pin only ripe Cradles.
E-1: in, both runtimes already place a Lobber's pod by `ActorSpawnRequest`.
E-3: in, a callback where the dash ends; polling a position breaks when speed changes.

Q7: A · confidence medium
Why: Scaling event experience by party size is a ruleset's rule: MAW already pays `total * 5 / partyCount` (`MawExperienceRules.cpp:87`), so B counts twice there, and C takes rows off Hesper's curves and pays more for refilled kills.

Q8: C · confidence medium
Why: Both are Lua. The way home belongs to the Web, in the library both planets load (S-5), and it unstrands a party without spell points; free rest is the garden's own.

Q9: B · confidence low
Why: No engine cost either way. The body has three wing bones a side and four clips (`combat/abilities.md` section 2), so one boss's second pair is six bones and keys copied with a lag.

Q10:
1. W-9's scope. `OutdoorDestructible` breaks whole BModels; outdoor decorations are a second feature. Ruling: the 43 as structures; the 22 hives, pods and posts stay rows, though lane C plans to drop 65. The same check refuses outdoor trigger volumes: free them too, for the decks' ambushes.
2. Shadows of broken deck structures. The bake finds hidden faces only from literal `evt.SetFacetBit` cogs in the map's Lua and stops when over four groups' patches overlap (`tools/lighting/baked_outdoors/README.md`). Ruling: W-9's bake reads the scene's destructibles; the twelve hedge panels are spaced or cast no baked shadow.
