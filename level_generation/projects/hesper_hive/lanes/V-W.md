# Lane V-W: map 2 world data and scripts (Vharakesh, D08-D14, the finale)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md). Scope: `world/source/*.yml`, `world/tools/build_world.py`,
`world/events/common/hesper_common.lua`, `world/behaviors/`, the root build (`build.py`), the V-W scenarios in `tests/`.

## Ids (allocated by V-W; other lanes read them here)

### Maps (world/source/maps.yml)

| Id | Stem | Name | Area (death point) | Refill |
| --: | --- | --- | --- | --- |
| 9206 | `hh_vharakesh.odm` | Vharakesh (H-78) | own (death map 2) | 672 days |
| 9218 | `hh_d08.blv` | The Hellforge | 9206 | 672 |
| 9219 | `hh_d09.blv` | Hellwyrm Roost | 9206 | 672 |
| 9220 | `hh_d10.blv` | Storm Spire | 9206 | 672 |
| 9221 | `hh_d11.blv` | The Demon Gate | 9206 | 672 |
| 9222 | `hh_d12.blv` | The Forsaken Palace | 9206 | 672 |
| 9223 | `hh_d13.blv` | The Hive-Ship | 9206 | 672 |
| 9224 | `hh_d14.blv` | The Brood Throne | 9206 | never (H-79) |

V-D2's provisional rows for D12-D14 are taken over (removed; these replace them). Map 1's maps carry `area: 9205`.

Continent 8 stays one continent. Death: map_stats column 32 (`area`) groups each dungeon with its outdoor map; the
continent's death map 1 (Kreegfall's Gate Mesa) serves Kreegfall's area, death map 2 (`death2` in maps.yml) everything
else: **Vharakesh's Gap mouth, (-23552, -21504, 2048) facing east, placeholder** until V-O publishes the arrival
(design cell 34, 122).

Spawn slots (slot 1/2/3, from each PLAN.md "Map slots", map-1 families swapped for their map-2 tiers):
Vharakesh Lancer/Harrower/Hound II; D08 Kreegan II/Lancer/Cinderling II; D09 Hellwyrm/Harrower/Cinderling II; D10
Lancer/Kreegan II/Machine II; D11 Kreegan II/Harrower/Lancer; D12 Noble/Kreegan II/Lancer; D13 Lancer/Brood II/Harrower;
D14 Brood II/Harrower/Crawler II.

### Monsters (world/source/monsters.yml; descriptor = binding and placement name)

| Rows | Descriptors | Levels |
| --- | --- | --- |
| 10101 | HH Egg Cluster B (Queen's Egg Sac, the Queen's shield link) | 110 |
| 10160-10162, 10169 | HH Lancer A/B/C (B, C Standard shield), HH Forgemaster (no shield, H-74) | 100/110/120, 130 |
| 10170-10172, 10179 | HH Harrower A/B/C, HH Huntmaster Vreth (H-82) | 100/112/125, 125 |
| 10180-10182 | HH Noble A/B/C (Standard shield, blink on break; C true aim) | 95/110/122 |
| 10184-10189 | HH Hierarch (Ward, requires_link), HH Conductor (Ward III), HH Lady Ssekh, HH Lord Mraal, HH Lord Xith, HH Gatekeeper | 145, 135, 130/135/140, 135 |
| 10190-10193 | HH Siege Turret A, HH Lightning Turret B, HH Bulwark C, HH Great Cannon (H-82) | 100, 105, 118, 110 |
| 10200-10201 | HH Capacitor Column A (no link), HH Throne Conduit B (link radius 6000) | 105, 110 |
| 10220-10222, 10229 | HH Hellwyrm A/B/C, HH Cinder Matriarch | 105/115/125, 140 |
| 10239 | HH Hive Queen (Ward, requires_link to the Egg Sacs; suspended until 70 %) | 160 |
| 10250-10252 | HH Kreegan II A/B/C (Brimstone Trooper, Crown Overseer, Overseer Prime) | 100/112/122 |
| 10260-10262 | HH Hound II A/B/C (Hellmaws, Crown Cerberus) | 102/112/120 |
| 10270-10272 | HH Cinderling II A/B/C | 100/106/112 |
| 10280-10282 | HH Pyre-Gog II A/B/C | 102/110/118 |
| 10290-10293 | HH Brood II A/B/C, D (Elder Brood Mother, placed) | 100/110/120, 125 |
| 10300-10302 | HH Crawler II A/B/C | 100/108/116 |
| 10310-10312 | HH Bile Bloat II A/B/C (burnable) | 100/110/120 |
| 10320-10322 | HH Gloamer II A/B/C (wild, not fire-immune) | 100/110/120 |
| 10330-10332 | HH Pit Lord II A/B/C | 110/118/125 |
| 10340-10342, 10349 | HH Machine II A/B/C (A links to group 41), HH Ruin Warden (mini-boss) | 100/105/110, 115 |
| 10350-10355 | HH Brood Heart 1-6 (Hornholt's spires, H-80; burnable) | 110 |
| 10360-10367 | HH Spawn Pod 13-20 (Vharakesh's eight Shelf pods) | 100 |
| 10370-10371 | HH Root Heart 1, 2 (D14's Root Gate hearts, V-D2; burnable, no attack, 6,950 HP) | 110 |

Place_mon names 512-522 (Forgemaster ... Ruin Warden), appended after map 1's. Map 1's rows are unchanged (checked:
no map-1 line of monster_data.txt differs). Curves `ac`, `damage`, `resist_base` run to 160 (new points past each old
last point). Every hive family is fire-immune unless `burnable` (build_world's check); machines II and Gloamers II not.
Shield grade `Standard` added (H-76).

### QBits (world/source/directives.yml)

| Bit | Meaning |
| --: | --- |
| 120012-120020 | Directives: Silence the Guns, Burn the Pods: the Shelf, Purge the Ruins, Bank the Forge, Ground the Storm, Break the Crown, Shut the Gate, Break the Gap Fort (120019), Depose the Court (120020) |
| 120026-120028 | Annihilate Hornholt, Kill the Ship, End the Brood |
| 120024, 120025 | optional: Slay the Matriarch, Marked: Huntmaster Vreth |
| 120200 + last two digits | their journal lines |
| 120038-120044 | d08-d14 cleared (d11: surges stop; d13: the Descent opens; d14 with End the Brood) |
| 120045-120048 | Ssekh, Mraal, Xith, the Hierarch dead (the court's three complete Depose the Court) |
| 120053 | the Brimstone Shelf purged (Shelf pods) |
| 120054 | the Crown's shield down = Web beacon 4 lit |
| 120055 | the Gap open (Break the Gap Fort) |
| 120056 | first landing on Vharakesh = Web beacon 3 (the Gap mouth) lit |
| 120057 | the Crown purged (Annihilate Hornholt; the Regions counter) |
| 120060 | cleansed (End the Brood, set by `Hesper.broodEnded()` in the queen_dies cinematic's done event, H-79) |
| 120071 | Ward III |
| 120080 | the High Pyre's kill paid (Pyre Crown once; H-99, KI3) |
| 120081 | the Archive spire vault's Mirror Carapace taken (H-99, KI3) |
| 120121-120126 | Hornholt brood heart N dead (rows 10350-10355) |
| 120131-120138 | Shelf pod N dead (rows 10360-10367) |

Player bits 12006-12010 (F2-F6 per-character limits). Named vars: global `hh_implants_grandmaster` (set by Purge the
Ruins), `hh_archive_vault`; map vars `hh_hornholt_mustered`, `hh_sky_stage`, `hh_lt_*`, `hh_surge_*`,
`hh_perch_<key>_fell` (D09), `hh_matriarch_perch`, `hh_forge_told`. Lantern topic 50005 "The Crown" (the fifth and
last). Map events 64141 forge heal, 64142 Hierarch falter, 64143/64144 Queen phases 2/3, 64145 Matriarch scream,
64146 hop, 64147 breath. Items 11104-11113 (Forgemaster's Maul, Heartscale, Storm Coil, Gatekeeper's Gorget, Ssekh's
Fang, Mraal's Cleaver, Xith's Storm Rifle, Hierarch's Regalia, the Queen's Eye, Vreth's Hookblade). Object 23003 /
missile `HHLightning`.

### Monster groups the map lanes place (contract)

| Groups | Map | What |
| --- | --- | --- |
| 60 | Vharakesh | the six siege turrets on the gun ridges (Silence the Guns) |
| 140 | Vharakesh | brood hatched by the hearts (never counted) |
| 141-146 | Vharakesh | brood hearts 1-6 (rows 10350-10355), visible, at the spires' feet |
| 150-171 | Vharakesh | Hornholt's garrison, **placed hidden**; `Hesper.HORNHOLT.total` = how many (112) |
| 190 | Vharakesh | Demon Gate surges (Lua) |
| 41 | D10 | the Capacitor Bank's Wardens (Machine II A drones link to it) |

### Lua for the map lanes (world/events/common/hesper_crown.lua; header lists every call)

- Kreegfall: the jaw gate calls `Hesper.gapGate()` (narrow change in `maps/kreegfall/gen.py`, the gate's effect only;
  Kreegfall is **not rebuilt** by V-W: the next Kreegfall build picks it up). Break the Gap Fort needs no group: no
  Hesper monster alive in the fort's box (cells 118-134 x 26-40) and one dead.
- Vharakesh (V-O): exit back `Hesper.toKreegfall()`; wells `Hesper.drinkFont("shelf_font" | "coolant" | "sulphur" |
  "storm_well" | "wyrm_blood" | "nectar", cog)`, casks `Hesper.drinkCask(stat, cog)`; map hooks `crown`, `spire`,
  `raze` ("Map hooks" below). Positions in `Hesper.GAP`, `LIGHTNING_MAPS`, `GEYSERS`, `GATE_SURGE`, `HORNHOLT`
  are design-grid placeholders for V-O to replace.
  are design-grid placeholders for V-O to replace.
- Dungeons: `Hesper.blackIchorPool(cog)`; `Hesper.wardBroken(3)` (D10); `Hesper.shipKilled()` (D13);
  `Hesper.queenDead(box)` and `Hesper.broodEnded()` (D14 cinematic); `Hesper.FONTS.ship_fount`; map hooks
  `Hesper.onMatriarchBreath/onMatriarchScream` (D09), `onHierarchFalter` (D13), `onQueenPhase(n)` (D14).
- Engine (build-hesper, opt-in): `evt.GetMapActorHp(index) -> hp, maxHp` (for the Forgemaster's heal).

### Map hooks (the mechanism; orchestrator's request 2026-11-25)

A map's `Hesper.on*` function defined in a load event is not reached by the world's Lua: the global program and the
map's program are separate Lua states, and a scenario's own Lua rebuilds the map's state. Mechanism (engine,
build-hesper, opt-in): **`evt.CallMapHook(name)`** queues a request; the world runtime (Indoor/Outdoor
`runMapHookRequests`, at the start of `applyEventRuntimeState`, so right after the calling event, event-driven) runs
the active map's event titled `"hook:<name>"` (`ScriptedEventProgram::findEventByTitle`) in the map's own program.
No hook event on the map: nothing runs. Lua: `Hesper.callMapHook(name, arg)` stores `arg` in the named map variable
`hh_hook_<name>` first. A map defines a hook in wiring as `{trigger: call, title: "hook:<name>", effects: [{lua: ...}]}`.

| Hook | Map | Called by |
| --- | --- | --- |
| `harvester_graft` (arg stage) | D05 (moved, rebuilt) | `Hesper.harvesterGraft` |
| `matriarch_breath`, `matriarch_scream` | D09 (V-D1) | `matriarchBreathed`, `matriarchScream` (+ counter `hh_matriarch_screams`) |
| `hierarch_falter` | D13 (V-D2) | `hierarchFalter` |
| `queen_phase` (arg 2/3) | D14 (V-D2) | `queenPhase` |
| `crown`, `spire` (arg 1-6), `raze` | Vharakesh (V-O) | Break the Crown, a heart's death, Annihilate Hornholt, and every load |

Unit test "evt.CallMapHook asks for the map event titled hook:<name>..." (tests/EventScriptingTests.cpp); scenario
`tests/vw_map_hooks.yml` (D05: the graft from its map event and from a scenario's Lua both run the map's hook).

## State

Heavy jobs (MAP2_PLAN.md "Two slots per lane"): at most two running or queued at once; the runners `output/hesper_hive/V-W/batch.sh` (one slot for a whole batch) and `build.sh` (one build) keep to it.

2026-11-25: ids, rows, Lua, behaviours, H-84 weather stages, the completion certificate in; scenarios below.

## Done

- Rows: maps.yml (map 2, D08-D14, `area` and `death2` for the second death point: build_world writes map_stats
  columns 32/33 and continent death map 2), monsters.yml (all map-2 families, the II tiers, curves to 160; KB has since
  rescaled HP/curves, kept), items 11104-11113, directives.yml (Directives, kills, beacons 3 and 4, the Lantern's fifth
  topic, Signal II's message no longer promises travel), objects 23003 / `HHLightning`, completion block (V-T's).
- Bindings: `creatures/hh_map2_vw/binding.yml` (Shelf pods, brood hearts). build_world now lets a creature lane's
  installed binding replace a `hh_standins_*` one (no "bound twice", no stand-in script rerun).
- Lua: `world/events/common/hesper_crown.lua` (new, see its header) and hooks in `hesper_common.lua` (group/area/bits
  Directives, Shelf pods and hearts in the kill hook, per-map Black Ichor Pool day, `font.available`, AFTER hooks,
  meteors off once cleansed, map 2's tick). Behaviours: forgemaster, conductor, hierarch, hive_queen, egg_sac,
  brood_heart, cinder_matriarch (behaviors.yml; Bile Bloat II rows reuse bile_bloat.lua).
- Engine (build-hesper; other worlds unchanged): `evt.GetMapActorHp`; H-84 weather `until_qbit`/`then`
  (WeatherModel, OutdoorWorldRuntime::refreshStoryWeather after events), unit test in tests/WeatherModelTests.cpp with
  a parity check over every repository map. Hesper's weather.yml carries V-T's stages.
- Kreegfall: `maps/kreegfall/gen.py`, the jaw gate's effect only (`Hesper.gapGate()`); the next Kreegfall build
  picks it up (V-W did not rebuild Kreegfall).

## Results (2026-11-25, binary `output/hesper_hive/V-W/bin/openyamm` = build-hesper 21:25)

Runner `output/hesper_hive/V-W/batch.sh`, logs `output/hesper_hive/V-W/runs/<name>.log`:
- `tests/vw_wells_casks.yml` pass: F1-F6 with their limits (F6 sealed until Hornholt is razed), D13's font, per-map
  Black Ichor Pool days, a cask.
- `tests/vw_storm_crown.yml` pass: lightning hurts the party, kills a Lancer, leaves an air-immune Lightning Turret
  untouched; Ward III with Wards I/II completes Ground the Storm and Break the Crown (120071, 120054), sky stage 2;
  gate surges (8, 8, capped, again after the spawn dies); Hornholt muster, counter, hearts, Annihilate Hornholt;
  End the Brood and the cleansed stage.
- `tests/vw_bosses.yml` pass (indoors on hh_d05): the Forgemaster healed 2 % per 4 s by two columns, nothing once
  they die, Bank the Forge; the Queen unshielded, warded at 65 %, unwarded when the sacs die; the Hierarch's shield
  falls with his four conduits (120048 on his death); the Conductor refuses damage until Ward III, the Lightning
  Turret dies with Ward III.
- `tests/vw_gap_link.yml` pass: the gate refuses, clearing the fort's box completes Break the Gap Fort (120019,
  120055), the open gate sends the party on.
- Map 1: k10_fonts, k10_casks_meteors, k10_black_pool, k10_gullet_maw, k10_dungeon_clicks pass; the slice route
  (`output/hesper_hive/V-W/route/route.log`, 180 steps) passes.
- Other worlds: release scenarios 16/16 on assets_dev (`output/hesper_hive/V-W/release/`); weather unit cases 24/24
  incl. the parity over every repository map (MM6-MM9, Xeen).

- Meteors (orchestrator, 2026-11-25): `tests/vw_meteor_immunity.yml` showed a meteor took a fire-immune Drudge from
  340 to 124 (an event missile's burst ignores resistances). Fixed in Lua as the lightning: the rock hurts no one, the
  impact burns each monster in the radius by its fire resistance (`HesperData.fire_resist`, immune 0) and the party in
  Lua as before; MAW factor unchanged. Now the Drudge keeps 340, a Gloamer drops 470 -> 259; k10_casks_meteors,
  ki_meteor_lattice pass. Sounds at actor positions and stored strike points are whole numbers (`Hesper.soundAt`);
  `forgeHeal` heals before its sound.

- Map hooks (2026-11-25): `evt.CallMapHook` built (build-hesper 22:4x); unit tests pass; `tests/vw_map_hooks.yml`
  passes (D05's graft hook runs from its map event and from a scenario's Lua: `hh_graft_released` 1 then 2, captives
  out); D05 rebuilt with the hook event (lighting unchanged); vw_bosses, vw_storm_crown, k10_dungeon_clicks,
  k10_black_pool and the slice route (`output/hesper_hive/V-W/route2/route.log`) pass. V-C2's sizes and the arc height
  taken (answers in `creatures/hh_machines2_claude/README.md`).

- V-C1's Queen merged (sizes, clips, scream FX at the mouth); vw_bosses asserts the 70 % and 35 % calls and passes; vw_map_hooks passes (binary = build-hesper 22:50).

- HH Hound II C (D11's kennels, V-D1): bound to the Cerberus body with its own pale-ash tier skin `crown_cerberus` (new `EXTRA_VARIANTS` in tools/kc_apply.py clones a model's variant for a tier the export lacks; built and installed through kc_apply; binding in creatures/hh_map2_vw). Loads in game (spawn probe passes). Note: kc_apply's `build` rewrote output/hesper_hive/KC/install/report.json with this model only.

- D10 (V-D1, 2026-11-26): `wardBroken(3)` -> 120016 and 120071, lightning off, turrets dead; the Conductor's kill -> Storm Coil and 120040; vw_bosses asserts them and passes. V-D1 told in its lane file.

- D14 Queen (V-D2, 2026-11-26): the hook ran but wrote a named var, not D14's declared `queen_phase`; fixed with `MapVar("queen_phase")`, D14 rebuilt, `tests/vw_d14_queen.yml` passes. Studio oymap (build-hesper) rebuilt so its audit knows CallMapHook/GetMapActorHp (no source change).

- D09/D11 (V-D1, 2026-11-26): the Matriarch's screams worked; V-D1's test overkilled her (`all: true` loops). `tests/vw_d09_matriarch.yml` (real D09: two screams, two hook runs) passes. Gatekeeper frenzy at 0.5 added (vw_bosses `frenzy_actor` passes).

- Brood hearts bound to V-P's `hh_brood_heart_actor.glb` (scale 80); spawn test passes (stands, hatches 2, death sets 120121); V-O told.

## Replies to other lanes

- V-D1: map rows 9218-9221 and Vharakesh 9206 in; hooks `Hesper.forgeHeal` (automatic from the Forgemaster's
  behaviour), `matriarchHop/Scream/Breathed` (perch destructibles 5 and 6 set), `wardBroken(3)` (kills D10's Lightning
  Turrets, ends the storm through QBit 120071), `gateSurge(config)`. Vharakesh arrival names: V-O's.
- V-D2: rows 9222-9224 are V-W's now (map-2 families in the slots). `hive_queen.lua` as asked (no shield until 70 %,
  `Hesper.onQueenPhase(2)`/`(3)`, haste at 35 %; "reach 700" has no behaviour call: not done). `Hesper.queenDead(box)`
  completes End the Brood (the Queen's Eye, 500k, 120060/120044) and kills the hive monsters in the box.
- V-O: the contract above (groups, hooks, positions to replace).

## Open questions (option taken)

- Sky presets: V-T's eclipse/cleansed names go in `Hesper.SKIES`; until then hh_cinder / hh_cinder_cleansed.
- Ash fall on Kreegfall after cleansing: weather.yml's `always: ash` has no Lua switch; needs an engine/V-T change
  (a qbit condition in weather.yml). Rain/storm stops through `evt.SetRain` (saved).
- Kreegfall's refill stays 0 (H-79 asks normal timers everywhere): changing it revives Ashgate and the fort; bosses
  and pods stay dead by their bits, but a "keep the dead dead" pass for map 1 is not built. Map 2 uses 672, D14 0.
- Outdoor event missiles ignore monster resistances (engine, all worlds): the lightning works round it with one
  narrow bolt per non-immune monster weighed by its air resistance (HesperData.air_resist); meteors are K10's.
