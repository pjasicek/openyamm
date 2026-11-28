# Lane W: world and data

Owns: `world/` (the world package source), `build.py`, `tools/` here (except `slot.sh`, the orchestrator's),
`world/events/*.lua`, the runtime root `output/hesper_hive/root`, the `--root` option of `tools/install_model.py`.

## State · 2026-11-24

The native MM6 Hive Reactor and Queen ending grants 784 to four equipped level-60 Enroth characters. Miranda, a Master Wizard, carries a Power Staff and knows Grandmaster Town Portal. Corak wears Golden Plate Mail and wields the Lionheart Sword. Elana carries a Holy Hammer and knows Power Cure and Resurrection. Telar carries a Stellar Bow and disarms traps. The four heroes have distinct MM6 portraits, 200,000 gold and 60 food at the start of the ending fixture.
The 12-step stock-assets ending and recovered save are in `output/hesper_hive/W/final_playthrough/native_end.log` and `W/final_playthrough/saves/hh_finished_mm6.oysav`. Loading that file verified 28 equipped items and 28 learned spells. Miranda has 595 SP available for the opening journey. The four characters' equipment and spell books are recorded in `W/playable_party/loadout.log`.
All five maps are installed in the private root. All twelve current native regression runs passed. The same six
scenarios covered MM6, MM7, MM8, MM9, Xeen and release save/reload on the stock and Hesper-mounted roots.
The individual logs and their paired results are in `output/hesper_hive/W/regression/summary.txt`. The directive stub passes.

The final route used desktop build `8e791cb56eef` with the revised native maps. Cinder is `4fb32f8f785b`, D01 `66bd7017ac0f`, D02 `5e887bc35c3f`, D03 `45924f8cd7e6` and D05 `33d895859830`. The restored cache test checks six actual deaths in the vent’s own group, then confirms the broken shell survives leaving the map and reloading the save. The [outdoor fit evidence](../../../../output/hesper_hive/O/fit_review/exterior-doors.jpg) and [joined structures](../../../../output/hesper_hive/O/fit_review/exterior-joins.jpg) show the four physical entrances used by the final party.

The 157-step native route `tests/slice_route.yml` passed from the MM6 Hive ending through the personal Town Portal
and the Web in both directions. It checks the Lantern’s three conversations, the six slice Directives, ten persistent
pods, all eight physical dungeon entrance/return interactions, the Ward shield, Ashjaw after dusk, four boss rewards,
drinking an Ember and both Ancient blasters. The final save reloads in New Sorpigal with the Lantern dismissed
and all expected completion bits. The final run log is `output/hesper_hive/W/final_playthrough/native_slice.log`.
`verified_maps.log` checks all five native map hashes across the run, and `saves/hh_slice_done.oysav` is its completion save.
This quest-state route uses fixed approach poses and scripted damage for repeatability. O and D maintain the
separate physical walks and encounter checks for the outdoor region and each dungeon.

The [collision check](../tests/actor_sizes.py) verified 35 descriptor rows and all 48 Studio-placed actors across the five native maps. The four ground pickups use their own Hesper source models. Ashjaw’s Fang uses an upper canine from the actual Hound mounted in a forged shank, Three-Jaws drops its collar and the High Pyre drops its crown. All four item shape entries were measured in the isolated package and photographed on the ground through the native renderer at `output/hesper_hive/W/relics_native/`.

The root holds the nineteen prop rows, forty audio cues, three music tracks, sprite faces, four sky presets, the
cleansed Cinder sky, Cinder terrain, final inventory/portrait art and their bindings. Model and indoor lightmap
deliveries are installed by their owning lanes. Run `build.py` to refresh their manifests and the cooked package.
The world’s five destination entries choose the Gate Mesa, hive nave or Derelict painting. The packaged artwork
and destination names were verified in `output/hesper_hive/W/destination_loading_art.log`.
The full `build.py --models` source restore checked 64 staged GLBs. Its independent inventory found 35 actor
bindings, 19 decoration rows, four ground drops, 60 referenced GLBs and 379 cooked textures. The clean package
check found no differences across 18 tables and 198 authored rows. Evidence is in
`output/hesper_hive/W/final_model_restore.log`, `W/final_model_inventory.log` and `W/clean_final_assembly.log`.
The engine directory is a private loose package with regular hard links for all stock files, a private material and
icon registry, and three additional terrain materials. Other stock worlds and campaigns are linked read-only.

## Interfaces (for the other lanes)

### The root and the build

- Root: `output/hesper_hive/root`. Write Hesper content into `worlds/hesper`. The stock engine and native world
  files under this root share source data with `assets_dev`.
- Rebuild: `python3 level_generation/projects/hesper_hive/build.py` (tables + package copy, seconds; run it after any
  change to `world/` or a `binding.yml`). `--maps [cinder d01 ...]` also builds and installs the map projects
  (`maps/<key>/project.yml`) under each map's lock and a cap-8 slot. `--check` writes nothing.
- Map lanes may install their own map instead: `openyamm-studio/build-xeen/oymap install maps/<key> --root
  output/hesper_hive/root --build <built>` (world.yml declares `idRanges.maps`, so the install writes only into
  `worlds/hesper/`, never an engine table). Project: `world: hesper`, `id: hh_<key>`, `map_stats.id` from the table
  below; spawn slots come from W's `world/source/maps.yml` (send changes as requests).
- Game: `SDL_AUDIODRIVER=dummy build-hesper/game/openyamm --asset-root output/hesper_hive/root ...` (or
  `build/game/openyamm` until E's build exists; `tools/run_game.sh --assets output/hesper_hive/root`).

Accepted Hesper GLBs can be restored from `assets_source/worlds/hesper` with `build.py --models`. For a fresh full slice build use `build.py --models --maps`.

### Install a model into the Hesper root (lanes M, C1, C2)

```sh
python3 tools/install_model.py <project export>.glb --world hesper --root output/hesper_hive/root
```

The source goes to `assets_source/worlds/hesper/models/<name>.glb` as usual; the cooked runtime copy (and its
`textures/*.oytex`) goes to `output/hesper_hive/root/worlds/hesper/models/`, never `assets_dev`. Without `--root` the
tool behaves exactly as before. Name every file `hh_*.glb`. Then run `build.py` so the bindings are merged.

### Ids (world.yml idRanges, DECISIONS H-9; build_world.py refuses anything outside or colliding)

| Domain | Range | Domain | Range |
| --- | --- | --- | --- |
| maps | 9201-9299 | monsters | 10000-10999 |
| continent | 8 | items | 11000-11999 |
| qbits | 120000-120999 | objects | 23000-23999 |
| decorations | 3001-3999 (sprites +22000) | sounds | 60000-61999 |
| placed monster names | 501-599 | autonotes | 5001-5999 |
| npcs | 6001-6099 | npc topics | 50000-50999 |

Maps: Cinder Reach `hh_cinder.odm` 9201; dungeons 9210 + number: `hh_d01.blv` 9211, `hh_d02.blv` 9212, `hh_d03.blv`
9213, `hh_d05.blv` 9215 (later regions 9202-9204, dungeons up to 9224).

### Monsters (`world/source/monsters.yml`; `build_world.py --rows` prints this table)

The descriptor is what a binding (`descriptor:`) and a studio placement name. Spawn slots name the family
(`HH Kreegan`, `HH Hound`, `HH Cinderling`, `HH Pyre-Gog`, `HH Machine`, `HH Ashkite`); bosses, `HH Hound D` and
the pods are placed only. Bosses also have a place_mon name (their name) for indoor placement.

| Row | Descriptor | Name | Level | HP | XP | Model (C lanes) |
| --: | --- | --- | --: | --: | --: | --- |
| 10010 | HH Kreegan A | Kreegan Drudge | 45 | 338 | 2475 | C2 hh_kreegan |
| 10011 | HH Kreegan B | Kreegan Trooper | 60 | 540 | 4200 | C2 |
| 10012 | HH Kreegan C | Kreegan Overseer | 75 | 788 | 6375 | C2 (hh_overseer) |
| 10019 | HH Kennelmaster Vharg | Kennelmaster Vharg (boss, D02) | 90 | 4320 | 36000 | C2 |
| 10020 | HH Hound A | Ash Hound | 40 | 280 | 2000 | C2 hh_hound |
| 10021 | HH Hound B | Hellhound | 55 | 468 | 3575 | C2 |
| 10022 | HH Hound C | Hellmaw | 70 | 700 | 5600 | C2 |
| 10023 | HH Hound D | Cerberus (placed, one per pack) | 85 | 978 | 8075 | C2 |
| 10028 | HH Three-Jaws | Three-Jaws (boss, D02) | 100 | 6500 | 55000 | C2 |
| 10029 | HH Ashjaw | Ashjaw (optional Marked, Cinder Reach at night) | 95 | 4750 | 39900 | C2 |
| 10030 | HH Cinderling A | Cinderling | 30 | 180 | 1200 | C1 hh_cinderling |
| 10031 | HH Cinderling B | Ember Imp | 40 | 280 | 2000 | C1 |
| 10032 | HH Cinderling C | Crucible Imp | 50 | 400 | 3000 | C1 |
| 10039 | HH Crucible Mother | Crucible Mother (boss, D01) | 90 | 5400 | 36000 | C1 |
| 10040 | HH Pyre-Gog A | Pyre-Gog | 50 | 400 | 3000 | C1 hh_pyregog |
| 10041 | HH Pyre-Gog B | Pyre-Magog | 65 | 618 | 4875 | C1 |
| 10042 | HH Pyre-Gog C | Pyre Zealot | 80 | 880 | 7200 | C1 |
| 10049 | HH High Pyre | The High Pyre (boss, D05) | 110 | 9240 | 66000 | C1 |
| 10050 | HH Machine A | Corrupted Drone | 50 | 400 | 3000 | C2 hh_drone |
| 10051 | HH Machine B | Corrupted Sentinel | 70 | 700 | 5600 | C2 hh_sentinel |
| 10052 | HH Machine C | Grafted Warden | 85 | 978 | 8075 | C2 (a sentinel/custodian skin) |
| 10059 | HH Grafted Custodian | The Grafted Custodian (boss, D03; Light shield 2500) | 100 | 6500 | 55000 | C2 |
| 10060-10062 | HH Ashkite A/B/C | Ashkite, Carrion Ashkite, Ashkite Matriarch (optional) | 35/50/65 | | | C2 |
| 10070-10079 | HH Spawn Pod 1-10 | Spawning Pod (stationary; O places pod N as 10069+N) | 60 | 1620 | 8400 | M hh_spawn_pod |

Kreegan are fire- and mind-immune; hounds, Cinderlings and Pyre-Gogs fire-immune and weak to water; machines immune
to mind, spirit and body. Pyre-Gogs' fireballs splash (`missile_blast`); bosses never stagger. Kind Demon (the Slayer
Sword) on every hive family. Factions: `hesper_hive` (Kreegan, hounds, Cinderlings, Pyre-Gogs, pods), `hesper_derelict`,
`hesper_wild` (Ashkites); all hostile to the party at long range, none fight each other.

### Binding fragments (lanes C1, C2, M)

One `binding.yml` per project (`level_generation/creatures/hh_*/binding.yml`, `level_generation/props/hh_*/binding.yml`),
merged by `build.py` into `worlds/hesper/models/*.yml`:

```yaml
actors:                       # rows as engine/models actors.yml; `descriptor` from the table above
  - {descriptor: HH Kreegan A, model: worlds/hesper/models/hh_kreegan.glb, skin: drudge, ...}
  - {descriptor: HH Spawn Pod, model: worlds/hesper/models/hh_spawn_pod.glb, ...}   # expands to Pod 1-10
decorations:                  # rows as engine/models/decorations.yml, plus `row:` for the decoration table
  - name: hh_fire_bowl
    model: worlds/hesper/models/hh_fire_bowl.glb
    height: 220
    row: {hint: horn fire bowl, radius: 60, height: 220, light: {radius: 512, color: [255, 140, 60]}, sound: 0, flags: 0}
indoor_decorations: [...]     # optional, same shape (indoor_decorations.yml)
decoration_overlays: [...]    # optional (decoration_overlays.yml `overlays`)
light_fixtures: [...]         # optional (light_fixtures.yml `fixtures`)
```

A bare list is read as `actors`. A descriptor not in the table is left out with a warning; a `row:` gives the
decoration its number in 3001-3999 (`world/source/decoration_ids.yml`, append-only) and its pending sprite.

### Directive Lua (lanes O, D: call from your map wiring; every call is safe to repeat)

`world/events/common/hesper_common.lua` (hand-written) + `hesper_data.lua` (generated from
`world/source/directives.yml`).

| Call | Does |
| --- | --- |
| `Hesper.armouryReached()` | Strip the Derelict (D03 armoury trigger): 100k XP each, a Blaster (866) |
| `Hesper.wardBroken(1)` | First Ward (D05 Ward Heart destructible broken): 150k XP each |
| `Hesper.mesaCleared()` | Beachhead. Also automatic: O gives the Gate Mesa's Kreegan **monster group 1**; the kill that leaves group 1 with a dead member and no living one completes it |
| `Hesper.complete(key)` | any Directive by key: beachhead, crucible, kennels, derelict, ward1, pods, ashjaw |
| `Hesper.isDone(key)`, `Hesper.podsDestroyed()`, `Hesper.podsBurned()` | state for map logic (no pod respawn once `podsBurned()`; meteor drops stop) |
| `Hesper.say(text, sound)` | a Lantern line (status text, the voice if lane AU's sound name is given) |

Automatic by monster id (the world's kill hook, no wiring): Crucible Mother -> Douse the Crucible (+4 Crucible
Embers); Three-Jaws -> Empty the Kennels (+Collar of Three-Jaws); pod N -> its QBit, all ten -> Burn the Pods (Cinder
Reach purged); Ashjaw -> Marked: Ashjaw (+Ashjaw's Fang); the Custodian -> Blaster Rifle (867); the High Pyre -> Pyre
Crown. On every Hesper map load the Lantern (NPC 6001) joins if missing; the first landing sets "arrived" and opens
Directives 1-6 in the journal (Shared tab).

QBits (directives.yml `qbits`): arrived 120000; Directives 1-18 done 120001-120018 (slice: 120001 Beachhead,
120002 Crucible, 120003 Kennels, 120004 Derelict/armoury, 120005 First Ward/Ward I, 120006 Burn the Pods); optional
120021-120025 (Ashjaw 120023); dungeons cleared 120030 + n (120031, 120032, 120033, 120035); gate beacon lit 120050;
regions purged 120051 (Cinder) - 120054; cleansed 120060; pods 120101-120110; journal lines 120201-120225.
Lua event ids used by the world: 64101 (on load), 64102 (kill hook); Lantern topics 50001-50003.

### Web of Worlds and the Lantern (lane E)

- `worlds/hesper/data_tables/web_of_worlds.yml` (contribution `web_of_worlds`) in E's format: unlock QBits as E
  gave them, counters on the QBits above, beacons Gate Mesa (always lit, the map's start), Creepmire 120052,
  Brimstone 120053, Crown 120054.
- The Lantern: npc 6001 (greeting 6001), topics 50001 Directives, 50002 Planet status, 50003 Signal with live text
  from `RegisterGlobalEvent` in hesper_common.lua; static texts are the off-Hesper fallback.

### Items (`world/source/items.yml`)

| Id | Item | Effect |
| --: | --- | --- |
| 11001 | Crucible Ember (consumable, black-potion bottle) | +15 to all seven permanent stats (consumed on the native route) |
| 11101 | Collar of Three-Jaws (artifact amulet) | +30 Might, +30 Endurance, +40 Fire resistance |
| 11102 | Pyre Crown (artifact crown) | +30 Intellect, +30 Personality, +20 all resistances |
| 11103 | Ashjaw's Fang (relic ring) | +25 Speed, +25 Accuracy |
| 866 / 867 | engine Blaster / Blaster Rifle | the Derelict's rewards |

## Encounter and package checks

The 52-step `tests/cinder_cache_vent.yml` walks from the Brimstone road to the pod cache and the living vent. It opens and empties the chest with the interaction key, destroys the vent, then checks its shell and nearby swarm across a save/load and a trip through the Hall of Sins. The native picks, chest contents and both serialized vent states are in `output/hesper_hive/W/cinder_props/{roundtrip,persisted_prop}.log`.

The 32-step `tests/custodian_drone_links.yml` drains the Custodian’s shield with a blaster. It destroys an unrelated drone on the command deck, then each designated repair escort in turn. The escorts are the two placed Corrupted Drones in actor group 41. A single surviving escort can refill the shield from zero. After both die the boss stays exposed on reload with an unrelated drone still on the deck. The test measures the shield in `output/hesper_hive/W/custodian_drone_links/final.log`.

`tests/check_slice_models.py` resolves every actor, decoration and ground-item binding against the private root. Run `build.py --models` to restore its source GLBs. `tests/regression.sh` exercises both the registered package and the five unmodified worlds, and `tests/slice_route.yml` takes the saved MM6 party through all four dungeons and back to Enroth.

### Sound and music files

`level_generation/sounds/hh_slice1/install.yml` declares 39 WAVs (60000–60110, with reserved gaps) and tracks
93001–93003. `build.py` installs them under the Hesper package's `audio/hesper/` and `music/`. The sound table
lives at `data_tables/sounds.txt` to keep it out of the flat audio-file namespace. The six family prefixes and
the ten in-world Lantern cues are in `world/source/{monsters,directives}.yml`. The Web of Worlds first-open cue has
its own QBit 120061 and sound `hh_lantern_wake`. The four Kreegan castes use original MM6/MM7 attack voices by native descriptor. [Kreegan attack bindings](AU.md#kreegan-attack-voices)

## Log

- 2026-11-23: `tools/install_model.py --root <dir>`: the runtime copy goes into `<dir>` (cook_models.py `--output`).
- 2026-11-23: build.py, root, world.yml, world/tools/build_world.py, monsters/items/maps/directives sources,
  hesper_common.lua; DECISIONS H-9 to H-15.
- 2026-11-23: directives_stub.lua passes; first game load failed (shields key, missing autonote) and was fixed in
  data, not re-run; AU sounds table contract; paused by the orchestrator.

- 2026-11-24: mounted all five maps and the T/AU package. Repaired the shared audio filename collision,
  duplicate empty decoration aliases, the private icon/terrain overlay and the Cinder region test in the kill hook.
  Native map hooks return the display name in `evt.GetCurrentMapName()`.
- 2026-11-24: All 149 route steps passed. The crown's four wearable paper-doll variants, three original relic icons,
  High Pyre's actual ground crown and the custom Ember model are installed. `tools/item_model_shapes.py` has
  measured their item bounds.
