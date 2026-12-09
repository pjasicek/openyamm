# Decider 5 of 5: the engine (2026-12-04)

Q2: A · confidence medium
Why: A map has one bake with one sun direction ("not a moving sun", `tools/lighting/baked_outdoors/README.md`), so only a stalled lamp keeps baked shadows true to the sky. The engine cannot hold an hour today: the clock drives brightness, and `always_light`/`always_dark` pin the engine's own presets ahead of the map theme (`game/render/SkyState.cpp:208`).
Condition: Add a held clock on the sky theme, read by sky and lighting and released by `when_qbit`; the sunless Rind needs it under every option.

Q3: A · confidence medium
Why: The Web opens as a whole (`unlock_qbits`, `game/tables/WebOfWorldsTable.h`); a planet has no gate, and an arrival beacon with `lit_qbit: 0` is always open. Hesper's maps raise monsters to the party's level (`LowerToEqual`, `game/gameplay/GameplayBolsterRuntime.cpp:750`), so either order plays.
Condition: Hesper's "One thread still holds" greeting and its Signal II entry change at their source.

Q4: C · confidence medium
Why: The rows are data (`implants` is an append-mode world table), but only Hesper's Archive lectern teaches the skill (`Hesper.archiveTerminal()`), and without it no sockets show. A main-line graft would be dead weight for a party that took Kore first.
Condition: Existing effect kinds only (a new one is C++), and the drop teaches Implants 1.

Q5: C · confidence medium
Why: Nothing in the engine depends on the count, and both reuse tile sets and bodies made for other dungeons, so they cost least last and can still be cut.
Condition: Reserve their map ids and QBits now.

Q6: A · confidence low
Why: No engine cost either way: one optional room and one Lantern line through the existing say hook.

Q7: B · confidence high
Why: It exists: `fleetFoot: true` in `world.yml` turns Fly, Flight, potions and scrolls into Fleet Foot with name, tooltip, icon and save handling (`game/party/WorldSpells.cpp`, `assets_dev/worlds/mm9/world.yml`). With Fly the party is stopped only in x and y at ±28,928, with 23.5 unreachable cells in view beyond, and rises to 4,000 units (`game/outdoor/OutdoorMovementDriver.cpp:23`), the height of Kreegfall's rim walls (`level_generation/projects/hesper_hive/maps/kreegfall/gen.py:424`): full-height terrain walls (8,160) could contain it on the decks, nothing can on the open Rind, and it passes over the Tillers, the Regard and the Parterre.
Condition: The switch is per world, so Kore is its own package; C needs a per-map switch that does not exist.

Q8: A · confidence high
Why: All of it runs today from map Lua: `evt.AskChoiceWithAnswerSteps` (Xeen's mirrors), `evt.SetSprite`, `evt.CurrentGameMinutes`, global variables, a Lantern topic; Hesper's casks feed a stat this way (`assets_dev/worlds/hesper/events/common/hesper_common.lua:960`). B is a new C++ screen for one world's prop plus state-changing map markers that do not exist (`GameplayMinimapMarkerType` is a fixed list); C's fruit item cannot cap at ten (`game/tables/PotionEffectTable.cpp:252`).
Condition: Lua cannot read member names, so the selected character eats, as with the casks; the choice text carries the effect and ripening time.

Flags:
- The star chart draws and hit-tests one planet with two states (`game/ui/GameplayWebOfWorlds.cpp:112`, `:943`): a second planet, a third state and the course line are UI code, not data.
- "A second bake after the ending" is unsupported: one `<map>.lighting` per map (`game/maps/MapAssetLoader.cpp:5401`), so the returned day runs over the stalled lamp's shadows.
- "The Lantern and Directives: unchanged" is not so: it joins, speaks and lists Directives from Hesper's Lua and data, and treats every map not named `hh_*` as leaving Hesper (`hesper_common.lua:662`); it needs a shared library before slice 1.
