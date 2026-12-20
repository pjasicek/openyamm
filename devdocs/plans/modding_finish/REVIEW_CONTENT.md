# Review and finish plan: step 8 content and the example mod

Reviewer 2 of 3, 2026-12-20, read only (no build, game run, Blender, Meshy or Codex). Scope: step 8 of
[MODDING_IMPLEMENTATION.md](../MODDING_IMPLEMENTATION.md): monsters, other art (decorations, sounds, item art,
portraits and dolls), more map operations, buildings, and the example mod's sky theme and outdoor bake. The other
reviewers cover the engine and format work in steps 5 to 7 and the release criteria, and the docs. Where my packages
touch their ground, I say so in one line.

User decisions this plan follows: every step gets built, including step 8, so a mod ships its own art. Old
file-replacing mods are not an option. Kore's models (`assets_source/worlds/kore`) are not published, so nothing here
depends on them.

## Summary

- The private folder already serves every file under a mod's `assets/` (`engine/AssetFileSystem.cpp:562-609`,
  `game/content/NamedMods.cpp:913-916`). The model loader already resolves a GLB's relative texture URIs next to the
  GLB (`engine/models/GltfModelLoader.cpp:349-373`). So a mod-owned model at `@mods/<id>/assets/models/x.glb` loads
  without any engine change. What is missing is the **bindings**: the typed readers (`actors.yml`, `decorations.yml`,
  `world_items/items.yml`, `sky.yml`, `sounds`) only read world and layer packages.
- Smallest design: one new optional manifest key, `bindings:`. It lists structured files, each read by the
  **existing** typed reader. A single helper resolves a path inside the mod: `assets/...` becomes
  `@mods/<id>/assets/...`, `engine/...` and `worlds/...` are explicit reuse of shipped assets, and anything else is
  refused. Then add row descriptors for `monster_stats`, `monster_descriptors`, `monster_drops`, `decorations` and
  `sounds` in the existing catalogue. No new composer shape is needed except a two-cell key for drops.
- New monster for the example: **a "Blood Moon Ghoul" family on the shipped MM7 Ghoul body**
  (`assets_source/worlds/mm7/models/mm7_m470.glb`: 9 clips Standing to Dead, plus Running and Sprint, and tiers built
  from a region mask and ramps). The mod gets its own copy of the GLB, with three new crimson tiers written as material
  ramps in JSON (`openyamm_region_ramps`). That needs Python only: no Meshy, no Blender. It costs about half a day,
  and it exercises everything a modder needs to learn: a mod-owned model file, tiers, binding, stats, descriptor,
  sounds, drops, encounters and a placed boss. Details and the alternatives are in section 2.
- Sky theme: `composeSkyLibraryYaml` already composes world `sky.yml` additions and refuses redefinitions
  (`game/render/SkyPresets.cpp:1008-1083`). A mod sky file is about 40 lines of engine work plus Studio packing.
- Outdoor bake: fix `openyamm-studio/calibration/outdoor_materials.py` with four copy lines, which the example's
  `studio/isle/terrain_materials.py` already does. Then bake in a hard-link root with Blender, as the dungeon was
  baked. The game already reads `.lighting`, `.lamps` and `.landshade` from the mod (`MapAssetLoader.cpp:4883-4903`
  via `findMapFile`).
- `pack.sh` does not run from a fresh checkout: it copies `bloodmoon.lighting` from a mount that no command in
  `pack.sh` writes. This is bug 1 in the list of bugs below.

## 1. Monsters in mods

**What exists**

- Map additions can place a **game** monster on a shipped outdoor map by its picture name
  (`ContentModMapAdditions.cpp:242-253`, `GameDataLoader.cpp:1358-1397`, `MapAssetLoader.cpp:4238-4262`).
  `placed_monster_names` can name placed monsters (`ContentModTableCatalog.cpp:238-294`).
- The monster tables are composed in `GameDataLoader::loadMonsterTable` (`GameDataLoader.cpp:3311-3548`). The world
  `monster_data` and `monster_descriptors` contributions come through `composeKeyedAppendTableRows` with an id range
  (lines 3340-3408). Death drops are read from one file (3428-3441). The world and layer add-ons `relations.yml`,
  `shields.yml` and `modifiers.yml` load through `loadAddOns(root, owner, range)` (3470-3531). No format 2 hook
  exists here.
- Model bindings: `ensureActorModelManifest` collects `worlds/<id>/models/actors.yml` and `layers/<id>/actors.yml`
  (`GameDataLoader.cpp:1771-1794`). `ActorModelManifest::load` refuses an unknown descriptor and a second binding of
  one descriptor, unless it comes from the active world's file (`ActorModelManifest.cpp:54-80`).
  `actor_sounds.yml` is read beside each `actors.yml` (103-143). `WorldFxSystem` uses the manifest's own YAML nodes
  (`WorldFxSystem.cpp:762`, skins 791-800, attachments 801-837). So rewriting `model` in the node once covers both
  readers.
- The precedent to copy is the Rise of Baa layer (`assets_dev/engine/layers/rise_of_baa/`). It adds monsters
  14000-14999 as appended stats and descriptor rows that reuse donor sprite names, an `actors.yml` whose models are
  shipped GLBs, and a `relations.yml`.

**What is missing**

1. Stats and descriptor rows from a mod.
2. A mod binding file, with model paths inside the mod.
3. Drops.
4. Mod relations and modifiers.
5. A check that a mod's map rows name monster families that exist. Today an unknown `encounterN_picture` simply
   spawns nothing (`MapAssetLoader.cpp:2873-2876`, `3049-3052`).
6. Studio knowing the mod's monsters when it builds the mod's own map (see package P10).

**Smallest design**

- **Two numbered descriptors**: `monster_stats` over `engine/data_tables/monster_data.txt` (header row 1, as the RoB
  layer declares it) and `monster_descriptors` over `monster_descriptors.txt`. Both are append-only in 1.0. A patch to
  a shipped monster is a balance mod, which is out of scope. Both live in the mod's `idRanges.monsters` and are
  composed in `loadMonsterTable` right after `composeMonsterRows` (`GameDataLoader.cpp:3404-3408`) with
  `applyContentModTables`.
- **Pairing checks**, made after composition and before `loadEntriesFromRows`, each a refusal with the mod, file and
  line:
  - Every number the mod appends to one table, it appends to the other.
  - The stats row's `picture` equals the descriptor's `internal_name`.
  - The numbers form complete aligned families. `MonsterTable::relationIndexForMonsterId` groups `(id-1)/3`
    (`MonsterTable.cpp:1548-1556`), so `begin-1` must be divisible by 3 and A, B and C are required.
  - Ids stay at most 32767, because actor monster ids are int16 in `MapDeltaData.h`.
  - Every mod monster has a model binding. There are no billboards: the descriptor's sprite columns name the donor's
    sprites, as RoB does, because `scale_reference` and fallbacks read them (`WorldFxSystem.cpp:840-855`).
- **Fields to publish.** Stats: name, picture, level, hp, ac, experience, treasure, fly, move, ai_type, hostility,
  speed, recovery, preference, attack1 type, damage and missile, attack2 chance, type, damage and missile, spell1 and
  spell2 use and spell, ten resistances, special. Descriptor: internal_name, height, radius, movement_speed,
  to_hit_radius, tint, the four sound ids, eight sprite names, inspect fields, hit_material. A missile is an existing
  `monster_projectiles.txt` token. Validate it against the composed projectile table, because a new projectile visual
  is a later row.
- **`monster_drops`** over `monster_death_drops.txt`, append only. The key is `engine:monster_drop/<monster>/<item>`,
  which is the plan's "duplicate monster/item pairs" rule (`MOD_TABLES.md` "Drops"). The monster must be one the same
  mod appends, or a shipped monster: attaching a drop to a shipped monster is allowed as a child. The item must exist.
  This is the only new key shape: a custom `identify` over two cells.
- **Bindings** (`bindings: [{kind: actor_models, file: models/actors.yml}, {kind: actor_sounds, ...}]`).
  - `ActorModelManifest::load` gets a source list of label, text and owner instead of bare paths.
  - For a mod source, every `model` key (the entry and its `attachments`) is resolved with the shared helper before the
    entry is stored.
  - A mod file is never "active", so it cannot override a shipped binding: a duplicate is refused. It may bind only
    descriptors that the same mod appended. Check this against the `monster_descriptors` provenance.
  - Effects named in the binding must exist in the loaded effect library. `WorldFxSystem` throws for a missing
    ambient effect (`WorldFxSystem.cpp:786-788`); check the `animation.events` effects the same way. The preflight
    must surface a failure as a mod refusal, not as a map-load failure.
- **Relations and modifiers**: `bindings` kinds `relations`, `modifiers` and `shields`, passed to the existing
  `loadAddOns` with the mod's monster range as `pMonsterRange` (`GameDataLoader.cpp:3470-3508`).
- **Placed actors and encounters.** In the mod's own maps, Studio places mod monsters as it places any other monster
  (P10 gives Studio the rows), and generated encounters name the family in the mod's `map_stats` row
  (`encounterN_picture`). On shipped maps, use `add: actor` by picture, which works unchanged once the mod's monster
  is in the composed table (`checkContentMapActors`). Add the validation that every `encounterN_picture` of a mod's
  rows resolves to A, B and C (`GameplayMonsterSpawn.cpp:118-119` and `MapAssetLoader.cpp:864-867` build these
  names).

**How the loader and renderer resolve a mod model path**

The author writes `model: assets/models/bloodmoon_ghoul.glb`. The binding reader stores
`@mods/bloodmoon_isle/assets/models/bloodmoon_ghoul.glb`, which is `AssetFileSystem::privateModPath`
(`AssetFileSystem.cpp:1035-1038`). `resolveVirtualPathCandidates` serves `@mods/...` paths only from the declared file
map (2676-2686). The GLB's image URIs `textures/<hash>.oytex` are joined to that path. They must lie in
`assets/models/textures/` of the same mod, because the shared-texture fallback is only for the `engine` and `worlds/`
packages (`GltfModelLoader.cpp:279-317`). That is right for a mod: P8's cooker must not drop textures the game also
ships. No renderer change is needed.

**Risk.** The no-mod path stays as it is when every hook is gated by `contentModsTouch` or an empty source list. The
monster table grows only to the mod's highest id: RoB already sizes it near 15000. Saves store monster ids, and a save
loads only with the same mods (step 3). The fingerprint covers `assets/` too, so an art-only fix also refuses old
saves (see bug 9).

**Test.** Add unit cases in a new `tests/ContentModMonsterTests.cpp`:

- a paired family composes;
- a missing half, a split family, an unaligned begin, an unbound monster, a binding to a shipped descriptor, an
  unknown missile, an unknown encounter picture, and a drop on an unknown item each fail;
- two drops from one species compose.

In the scenario: a placed Blood Moon Ghoul boss and an encounter slot on the isle, kill one, assert both drops (use
100 % chances in the example, or a fixed seed), check that its attack hits the party, then save, load, and
`--headless-validate-actor-models --all-worlds` with the mod on.

**Size: L**, about 3 days for engine, tests and Studio staging together, excluding art.

## 2. A new monster for the example mod

**Candidates checked** (the script listed unreferenced GLBs under `assets_dev/**/models` and source GLBs missing from
`assets_dev`):

- **Unused but superseded**: `assets_dev/worlds/mm6/models/mm6_pman.glb` (the Meshy peasant, replaced by the Astra
  `mm6_pman_v2`), and local, untracked exports such as `level_generation/creatures/mm6_gob_claude/export/mm6_gob.glb`
  (the goblin superseded for its arm and hand faults). Do not use them: one is a peasant, the other failed its gate.
  Reference content should be the best we have.
- Every Rise of Baa GLB in `assets_source/engine/models/rob_*` is installed and bound (only `.cook.yml` files differ),
  so none of them is unused. They are new art, but already shipped content.
- Nothing else unused is a creature: the rest are Hesper props, MM9 `deco_*` and fixtures.
- **MM9 creatures not used in MM7**, such as `mm9_nosferatu.glb` (17 clips including AttackRanged and Taunt; a strong
  thematic fit) and `mm9_ghoul.glb`. Possible, with three traps:
  - Their bindings use MM9 effect ids (`mm9:greenyeldots`), which need MM9 mounted.
  - Their file is set to `attack_timing: clip`.
  - Their sizes are tuned to MM9's world scale ("Scale 100 is the MM9 size", the header of
    `worlds/mm9/models/actors.yml`).
  - Cooked size is 8.4 MB against the Ghoul's 2.6 MB.

**Pick: "Blood Moon Ghoul" A, B, C on the MM7 Ghoul body.**

- Copy `assets_source/worlds/mm7/models/mm7_m470.glb` to the example's source folder, for example
  `examples/mods/bloodmoon_isle/source/models/bloodmoon_ghoul.glb`, with a small script there (`make_ghoul.py`):
  - Append three materials per LOD whose `extras.openyamm_region_ramps` are crimson, bone and black. The ramps in the
    source are plain JSON, for example material 0 `Ghoul_A`.
  - Replace the three `KHR_materials_variants` with `bloodmoon_a`, `bloodmoon_b` and `bloodmoon_c`, and remap them in
    every primitive.
  - Keep the meshes, skeleton, clips and textures.
  - No Blender, no Meshy, about half a day including the gates.
- Cook it into the mod with P8's tool.
- Bind it with the Ghoul's own `actors.yml` entry as the starting point (`assets_dev/worlds/mm7/models/actors.yml`,
  `Ghoul A`).
- Stats: a stronger undead family with a blood-spit ranged attack on an existing missile token. That gives the
  projectile proof, with `attack_ranged: Attack`, as the Behemoth's binding does.
- Two drops: a shipped reagent and a new mod item, such as a "Moonblood Vial" in `tables/items.yml`.
- One named boss through `placed_monster_names`.
- One derived sound: pitch-shift the Ghoul's aware or death sound with sox or ffmpeg into
  `assets/audio/bloodmoon_isle_ghoul_aware.wav`. This proves the mod sound route.
- Why this pick: zero paid services. It stays inside MM7's own scale, effects and timing. It is small. It teaches
  exactly what a modder does after modelling (copy, retint, bind, stat, place). `MONSTERS.md` already documents the
  modelling routes.
- **Optional, the user's call**: a genuinely new body by Route A (quadruped), for example a "Blood Moon Hound". This
  needs Codex HD masters, then Meshy Smart Topology (5 credits) and a 4K retexture (10-20 credits), plus a rig and
  clips, with clips from an MM9 donor such as `mm9_dog.glb`. Estimate 30-60 Meshy credits (memory says the primary
  account is nearly empty, so it would use the backup through `tools/creature_meshy.py`) and 1-2 days of agent time
  with Blender. Only worth it if the user wants original creature art in the example. It also removes the "a red
  ghoul" feel.

## 3. Other art in mods

| Art | Exists now | Missing | Smallest design | Size |
|---|---|---|---|---|
| Decorations and props | Additions place game decorations by name (`GameDataLoader.cpp:1625-1653`). World rows: `WorldDecorations.cpp`. Model bindings by name, found through the sprite id ([WORLD_DECORATION_CONTRIBUTIONS.md](../../WORLD_DECORATION_CONTRIBUTIONS.md)). | Mod rows, a mod sprite, a mod model binding. `loadDecorationTableRows` is a free function that three callers use directly (`OutdoorGameView.cpp:1600`, `MapAssetLoader.cpp:603`, `GameDataLoader.cpp:6947`), so they cannot see a selection. | A `decorations` descriptor: rows in `idRanges.decorations`, after the active world's rows, under the same "increasing, past the engine's last row, unique internal name" rules. The record carries a `sprite` in a new id domain `sprites` (add it to `IdDomains`, `ContentModManifest.cpp:27-50`). For each mod row the loader appends a one-frame `pending` sprite, so the author writes no sprite file; the doc already says that is enough when a model is bound. `bindings: decoration_models` (and `indoor_decoration_models`) is read by `DecorationModelManifest` with the path helper. Route all three callers through one composed result, the loader's shared cache. Internal names are global lookup keys: require the `<modid>_` prefix. | M |
| Sounds | Engine rows plus mounted worlds' `sounds` contributions (`SoundCatalog.cpp:506-568`). Clips are found by name in the merged `audio` folder (314-325). | Mod rows and clips. `GameAudioSystem::initializeSoundCatalog` reads the files itself (`GameAudioSystem.cpp:181-226`), not the selection. | A `sounds` descriptor: the name and the id in `idRanges.sounds`, appended as world-scope rows the way world contributions are. The clip lives at `assets/audio/<name>.wav`, and the name index gains the mod's clips, with a refusal when a name exists in the game or another mod and the `<modid>_` prefix rule. Pass the selection's rows into `initializeSoundCatalog` from its callers. Before choosing the example's range, check which scope actor and descriptor sound ids resolve in: the plan notes that event playback infers world scope from 30000 up. `bindings: actor_sounds` covers clip-keyed sounds. | M |
| Item icons and doll art | An item's `picture` must be "an icon of the game" (`ContentModTableCatalog.cpp:466-468`). Icons resolve by name through `Data/icons` and the package policy (`AssetFileSystem.cpp:2713-2727`, `ImageAssetPaths.cpp`). | Mod icons. | Register each gameplay mod's `assets/icons/*.png` (and `.oytex` and `.yml` for face atlases) in the icon lookup at mount. Require the `<modid>_` prefix, and refuse a name the game or another mod has. This covers inventory, shop, tooltips and weapon doll art in one place. A new armour piece also needs per-doll pictures and `complex_item_pictures` rows, which are the "PCs and dolls" row: keep that out of the first item-art package. | M |
| Item ground models | `loadItemModelBindings` for `engine/world_items/items.yml` and each world's file (`GameDataLoader.cpp:6368-6377`). | A mod's bindings. | `bindings: item_models`, the same reader, with the path helper. Run `tools/item_model_shapes.py` on the mod's file for `bounds`. | S |
| Portraits, PCs and dolls | Nothing ([PCS_AND_PAPERDOLLS.md](../../modding/PCS_AND_PAPERDOLLS.md) "What ships today"). | `roster`, `character_data`, the face atlas, a recruit path. | Descriptors for `character_data` (a portrait on an existing doll type 0-5, reusing a voice set) and `roster`; portrait frames and the cooked face atlas through the icon lookup above. Recruiting: an explicit field on the hand-in (`recruit: <roster number>`) handled in `evt._ContentHandIn`, not the legacy topic-minus-600 join (`MODDING_IMPLEMENTATION.md` collision table, "Recruits and dolls"). Art: 56 frames from the public bench's starter ZIP; Codex image generation is the realistic source. | L |

**Risk to MM6-MM8.** Each hook only reads the selection. With no mods, the decoration rows, sprite table, icon index
and sound catalog are byte-for-byte what they are now. The `pending` sprite appending must never run for world rows,
so the bakes' sprite-table dependency is unchanged.

**Test.** Unit cases for each descriptor: a duplicate name, a missing prefix, a missing file, an id out of range.
In the scenario: the mod's decoration on the isle and on Evenmorn, a mod-icon item in a chest picked up and shown, the
mod sound played by id and by name, the ground model of the dropped item. Desktop only: named mods are not on Android.

## 4. More map operations and buildings

**What exists.** `decoration`, `entrance` and `actor` additions on **shipped outdoor maps** only
(`GameDataLoader.cpp:1619-1623`), appended after every shipped overlay (`MapAssetLoader.cpp:4704-4709`). Entrances
get map events 62000-64899 and generated handlers (`ContentModMapAdditions.cpp:306-336`).

**Missing, with the smallest design for each** (all in `ContentModMapAdditions.{h,cpp}`, the outdoor hook at
`MapAssetLoader.cpp:4227-4277` and the checks in `bindContentModMaps`):

- `chest`:
  - A game decoration (the chest model) plus a chest appended to the scene's `initial_state.chests` after the map's
    own (index = count).
  - Fields: chest type (`chest_data`), `items: [numbers]` and/or `level` rolls, `trapped`.
  - A generated handler `evt.OpenChest(<index>)` on an event from the same band.
  - The saved layout identity already includes additions.
  - Write items through the scene loader's structured item form. Never author raw item hex.
- `item`: a ground item appended to `initial_state.sprite_objects` (item number, at, facing).
- `spawn`: a spawn point appended to `spawns` that names one of the map's own encounter slots (1-3). A shipped map's
  slots belong to the map; a mod's own family on a shipped map uses `actor`.
- `actor` gets an optional `count` and `radius` (a group), plus `group` and `hostile`.
- **Height**: allow `at: [x, y]` with the height taken from the terrain or floor at load
  (`sampleOutdoorActorPlacementFloorHeight` is already used for spawn previews at `MapAssetLoader.cpp:3312`). Today z
  is the author's (`MapAssetLoader.cpp:4257-4259`).
- **Entrance destination check**: the plan's step 4 box 3 asks for the destination placement to be checked, but only
  the map is checked (`GameDataLoader.cpp:1656-1660`). Check that the target point lies on the terrain (outdoor) or in
  a sector (indoor) when the target map loads. A failed check cancels travel before the map changes.
- **Indoor targets**:
  - Drop the refusal at `GameDataLoader.cpp:1619-1623`.
  - Append to the indoor scene after its overlays (`MapAssetLoader.cpp:5143-5176`), giving each entity and actor its
    sector from `findIndoorSectorForPoint` (`game/indoor/IndoorGeometryUtils.h:310`).
  - A point in no sector refuses the map load, which cancels travel. Startup does not preload target maps (plan rule).
  - Pack time (`oymap mod check`, step 7) checks the same point against the shipped BLV.
- **Buildings.**
  - The first half of the row already works: an entrance prop leading to a separate interior. The example's door to
    its dungeon and the Evenmorn brazier both do this.
  - The second half, a BModel fragment appended to a **shipped** outdoor map, is XL: geometry, collision, picking,
    minimap and navigation. Lighting is the hard part. A mod cannot ship a replacement `.lighting` for a shipped map,
    because that replaces a game file, and the shipped bake has no pages for new faces. So the fragment's faces need
    runtime lighting in the ClassicOdm renderer.
  - Recommendation: a design spike first, and ask the user whether the BModel fragment is required for the hand-off,
    since the prop-plus-interior route covers the user-visible need.

**Risk.** Additions come after every shipped index, so shipped chests, actors and events keep their numbers. Indoor
sector errors are deferred to map entry, the same failure path as a missing map.

**Test.** Extend the unit case for additions with chests, items, spawns, height from the ground, two mods in both
orders (event numbers), a point outside the map, and an indoor point in no sector. In the scenario: a chest with a mod
item added inside a shipped MM7 dungeon near Evenmorn (pick one from `map_stats`), opened, saved, loaded and refilled
without a duplicate. Also cover the plan's still-open step 4 box 4 cases: a missing exit and a reversed order.

**Size: M-L** (about 2-3 days). Buildings: XL, after a spike.

## 5. The isle's sky theme and outdoor bake

**Sky (exists).** World `sky.yml` additions compose into the engine library, and a redefinition is refused
(`SkyPresets.cpp:1008-1083`, read by `readSkyLibraryYaml` at 1085-1116, used by `SkyRenderer.cpp:197`). Studio's
install writes the isle's theme row into the mount's `engine/rendering/sky/sky.yml`
(`openyamm-studio/core/Install.cpp:624`). `packContentMod` does not pack it: it falls under the generic "not packed"
warning (`openyamm-studio/core/Mods.cpp:803-818`).

**Design.**

- `bindings: [{kind: sky, file: rendering/sky.yml}]`.
- `readSkyLibraryYaml` takes the mods' texts with owner labels, composed after the worlds. Generalise the owner string
  of `composeSkyLibraryYaml`.
- A mod may add `maps` only for its own new maps (`MapStatsEntry::contentOwner`); a theme for a shipped map would be
  a patch. New `themes`, `presets` and `aliases` must use names that do not exist yet, and their textures must be
  engine sky textures (`engine/rendering/sky/`). Mod-owned sky textures are out of 1.0.
- `SkyRenderer` gets the texts from `GameApplication`, which holds the selection, so it does not touch
  `GameDataLoader`.
- `packContentMod` writes the project's theme row to `rendering/sky.yml` and declares the binding.
- The example ships `rendering/sky.yml` with `maps: {bloodmoonisle.odm: ashen}`.
- Size S (under 1 day). Risk: none without mods (`worldTexts` keeps its current path).
- Test: `tests/SkyStateTests.cpp` (a mod's map row, a refused shipped-map row, a refused duplicate theme) and an
  in-game screenshot of the isle at noon and at night.

**Outdoor bake.**

1. Fix `openyamm-studio/calibration/outdoor_materials.py:49-67`. Also copy
   `engine/terrain_materials/library.yml`, `engine/liquids/liquids.yml`, the world's
   `terrain_materials/liquid_edges/` and any `worlds/<w>/liquids/liquids.yml` (`tools/liquid_files.py` reads world
   liquids), as `examples/.../studio/isle/terrain_materials.py:44-52` does. Then delete the example's copy, make
   `pack.sh` call the calibration script with `--mount`, and fix the README's step 6. Size S.
2. Pack the terrain material files with Studio: `packContentMod` copies `worlds/<w>/terrain_materials/<stem>*` to
   `assets/terrain_materials/`, which is where the game reads them (`MapAssetLoader.cpp:4736-4741`). `pack.sh` copies
   them by hand today (`pack.sh:36-38`). This overlaps the step 7 reviewer's pack work.
3. Bake:
   - Make a hard-link root of `assets_dev` plus the mount, as the dungeon's README "Lighting" does.
   - Write a profile `studio/isle/lighting.json` starting from `tools/lighting/baked_outdoors/profiles/mm6_oute3.yml`
     (world mm7, map `bloodmoonisle.odm`, `decoration_shadows: true`).
   - Run `tools/heavy.sh 16 blender --background --factory-startup --python-exit-code 1 --python
     tools/lighting/bake_outdoor.py -- --profile ... --assets <root> --output output/bloodmoon_isle/isle_bake`. The
     decoration-model export needs the game binary with the root (`bake_outdoor.py:78-80`).
   - Then run `tools/lighting/bake_lamps.py` for the torches.
   - Ship `bloodmoonisle.lighting` and `.lamps`. There is no `.landshade`, since no events hide faces.
4. Make `pack.sh` reproducible. Keep each accepted bake with its `.bake.json` as a source under
   `studio/<project>/bake/`. `pack.sh` copies from there and stops when the recipe's dependency hashes of the
   `.odm`/`.blv` and `.scene.yml` do not match the fresh build. A stale outdoor bake is not harmless: a `.lighting`
   that does not match the geometry fails the map load (`MapAssetLoader.cpp:4861-4874`).
5. Bake last: after the isle's final layout (P12 adds the ghoul boss and the mod decoration), because decoration
   shadows are baked in.

Size M, with Blender (16 GB cap). Risk: none outside the mod. Each outdoor bake weighs about 12 MB (out09's is
12.2 MB). `examples/` is untracked so far, and committing `.lighting` files adds about 19 MB of binaries: **ask the
user** whether to commit the binaries or regenerate them in CI or with `pack.sh` before the scenario.

## Bugs and shortcuts in what is built

1. `examples/mods/bloodmoon_isle/pack.sh:31-33` copies `bloodmoon.lighting` from `$out/mount`, which no step of
   `pack.sh` writes: the dungeon's README "Lighting" copies it by hand from `output/bloodmoon/mount`. Under
   `set -euo pipefail` a fresh checkout fails there. Fixed by P2's tracked bake folder.
2. `openyamm-studio/calibration/outdoor_materials.py:49-67` misses library, liquids and liquid edges (known), and the
   example duplicates the script (`studio/isle/terrain_materials.py`) instead of fixing it.
3. `game/content/ContentModMapAdditions.h:38`: the comment on `kind` says "decoration" or "entrance" and leaves out
   `actor`.
4. An entrance's destination is checked for the map only (`GameDataLoader.cpp:1656-1660`), and coordinates are
   accepted up to ±32767 (`ContentModMapAdditions.cpp:14-15`) where the terrain spans ±22528. The plan asks for the
   placement to be checked.
5. Additions keep the author's z (`MapAssetLoader.cpp:4257-4259`, `4271`), so a wrong z floats or sinks an actor or a
   decoration. MAPS.md should say so until P9 adds height from the ground.
6. One mod may declare two overlay entries for the same map, and their ids are only unique per file
   (`GameDataLoader.cpp:1575-1673`). Refuse a second entry for the same map.
7. `packContentMod` names but does not pack the sky row and the terrain material files (`Mods.cpp:803-818`), so
   `pack.sh` hand-copies them (`pack.sh:36-38`).
8. A map row of a mod that names a monster family which does not exist spawns nothing, silently
   (`MapAssetLoader.cpp:2873-2876` and its callers). Validate the mod's encounter pictures (P4).
9. For the saves reviewer: the gameplay fingerprint hashes every served file, `assets/` included (plan step 3 "As
   built"), so an art-only update refuses every save. Decide whether presentation files leave the fingerprint. They
   cannot all leave it: clip lengths time attacks under `attack_timing: clip`.
10. For the docs reviewer: `devdocs/modding/MONSTERS.md:14-18` uses Kore's bindings as the example of rebinding
    shipped models, and the plan's step 9 says "such as Kore's". Both should change, since Kore will not be
    published. Rise of Baa's `actors.yml` is the published example of the same thing.

## Work packages

Rules for all packages:

- Each package adds its own test file (for example `tests/ContentModMonsterTests.cpp`) instead of growing
  `tests/ContentModSelectionTests.cpp`. Additions to `tests/CMakeLists.txt` are one line each; rebase on it.
- Heavy jobs go through `tools/heavy.sh` (build 24, Blender 16, game 6). At most three agents run heavy jobs at once.
- Within a wave, no two packages edit the same file.

### Wave A: independent, start now

- **P0 Envelope, bindings and the path helper** (S). Files: `game/content/ContentModManifest.{h,cpp}` (the
  `bindings:` key with its kinds, `declaredContentModFiles`, the `sprites` id domain,
  `resolveContentModAssetPath`), `openyamm-studio/schema/mod2.schema.json`, `openyamm-studio/tests/ContentModTests.cpp`,
  `tests/ContentModBindingsTests.cpp`. Coordinate with the format reviewer: an optional key is allowed within API 1.x,
  and nothing has been released yet.
- **P1 Outdoor materials fix** (S). Files: `openyamm-studio/calibration/outdoor_materials.py`; in the example,
  `pack.sh`, `studio/isle/README.md` and the removal of `studio/isle/terrain_materials.py`.
- **P8 Cooking models into a mod** (S). Files: `tools/install_model.py` (`--mod <mod folder>`: the source stays in the
  example's `source/`, the cooked copy and all its textures go to `<mod>/assets/models/`), and `tools/cook_models.py`
  (an output root without shared-texture dropping; `--source` and `--output` exist at lines 793-794). Gates:
  `check_winding` for decorations, and `model_backface_split` as `install()` runs it.

### Wave B: after P0

- **P4 Monsters** (L). Files: `game/content/ContentModTableCatalog.{h,cpp}` (`monster_stats`, `monster_descriptors`,
  `monster_drops`; P4 owns this file in wave B), `game/data/GameDataLoader.{h,cpp}` (`loadMonsterTable`,
  `ensureActorModelManifest`, the encounter-picture check; P4 owns these files in wave B),
  `game/maps/ActorModelManifest.{h,cpp}`, the headless actor-model validation, and `tests/ContentModMonsterTests.cpp`.
- **P3 Sky theme** (S). Files: `game/render/SkyPresets.{h,cpp}`, `game/render/SkyRenderer.{h,cpp}`,
  `game/app/GameApplication.cpp` (hand the mods' sky texts over), `tests/SkyStateTests.cpp`, and
  `openyamm-studio/core/Mods.cpp` (pack the sky row and the terrain materials; P3 owns `Mods.cpp` in wave B).

### Wave C: after P4

- **P5 Sounds** (M). Files: `game/audio/SoundCatalog.{h,cpp}`, `game/audio/GameAudioSystem.{h,cpp}`, the
  `GameApplication.cpp` call site (after P3), the `sounds` descriptor in `ContentModTableCatalog.cpp`, and
  `tests/ContentModSoundTests.cpp`.
- **P6 Decorations** (M). Files: `game/content/WorldDecorations.{h,cpp}`, `game/maps/DecorationModelManifest.cpp`,
  `game/outdoor/OutdoorGameView.cpp`, `MapAssetLoader.cpp` (only the decoration-rows reader near line 603),
  `GameDataLoader.cpp` (decoration loading near 6947; P6 owns `GameDataLoader.cpp` in wave C), and
  `tests/WorldDecorationTests.cpp`.
- **P5 and P6 both add descriptors to `ContentModTableCatalog.cpp`.** Run them one after the other, or give one agent
  both of them.

### Wave D

- **P7 Item art** (M). Files: `engine/AssetFileSystem.{h,cpp}` (the mod icon lookup), `engine/ImageAssetPaths.cpp`
  if needed, `GameDataLoader.cpp` (item model bindings near 6368, after P6), the `items` picture field text in the
  catalogue, and `tests/ContentModItemArtTests.cpp`.
- **P9 More map operations** (M-L). Files: `game/content/ContentModMapAdditions.{h,cpp}`, `MapAssetLoader.cpp`
  (`appendContentModAdditions` and the indoor scene hook; after P6), `GameDataLoader.cpp` (`bindContentModMaps`;
  after P7, or have one agent own `GameDataLoader.cpp` across D), `tests/ContentModMapAdditionTests.cpp`, and
  `tests/scenarios/mods/content_map_additions.yml`.
- **P10 Studio sees a mod's records** (S-M). `oymap mod stage <mod folder> --mount <dir>` composes the mod's format 2
  tables into the mount's engine tables with the shared composer from `core`, so the existing Studio readers
  validate and build the mod's own maps with its monsters, decorations and items. Files:
  `openyamm-studio/core/Mods.{h,cpp}` (after P3), `openyamm-studio/cli/Commands.cpp`, and the Studio tests. This
  overlaps step 7's `oymap mod check`: agree the command surface with that reviewer.

### Wave E: the example, after P4-P10

- **P11 Example art, no paid services** (S-M). `examples/mods/bloodmoon_isle/source/` with `make_ghoul.py` (the
  crimson tiers on the `mm7_m470` copy), a tinted Moonsilver Blade icon (`bloodmoon_isle_moonsilver.png`) and its
  ground-model copy, a mod decoration (a retinted copy of a shipped statue, for example a blood-moon altar), and one
  derived WAV, all cooked with P8 into `mods/bloodmoon_isle/assets/`. Gates: the viewer check for the ghoul tiers
  (`claude_shared/check_viewer.mjs`), the arm and hand gate (unchanged clips, but check the tiers at full size), and
  `item_model_shapes.py`.
- **P12 Example integration and scenario** (M). Files under `examples/mods/bloodmoon_isle/` only:
  - `mod.yml` gets `idRanges` for monsters, sounds, decorations and sprites, plus `bindings`.
  - New tables: `monster_stats`, `monster_descriptors`, `monster_drops`, `placed_monster_names`, `sounds`,
    `decorations`; the blade's new picture.
  - The isle project: encounter slot 3 becomes the ghoul family, add the boss, and the mod decoration.
  - `maps/out09.yml`: the mod decoration, a chest.
  - An indoor addition file for the chosen MM7 dungeon, and `rendering/sky.yml`.
  - `pack.sh` gains `oymap mod stage` before validate.
  - The README.
  - `tests/scenarios/mods/bloodmoon_isle.yml` gains: kill the boss, both drops, a ranged hit, the encounter spawned,
    the indoor chest, the mod sound, then save and load.
- **P2 Isle outdoor bake** (M, **Blender**). Files: the example's `studio/isle/lighting.json`,
  `studio/isle/bake/` (`.lighting`, `.lamps`, `.bake.json`), `studio/house/bake/` (move the dungeon's bake in),
  `pack.sh` (copy and staleness check), and both studio READMEs. It runs **after P12**, because the layout is final
  then.

### Wave F: last, separate decisions

- **P13 PCs and portraits** (L). The `character_data` and `roster` descriptors, the `recruit:` field on hand-ins
  (`EventRuntime.cpp` `_ContentHandIn`, `ContentModHandIns.{h,cpp}`), and portrait frames through P7's icon lookup.
  The example: a recruitable moon hunter on an existing body. Art: 56 frames with **Codex image generation** and the
  public bench. Depends on P7.
- **P14 Buildings, BModel fragment on a shipped ODM** (XL). A design spike first, because of runtime lighting for
  faces outside the shipped bake, collision, the minimap and navigation. Ask the user whether it is needed for the
  hand-off.
- **Optional**: an original creature by Route A (**Meshy**, about 30-60 credits, Codex masters, Blender). Only if
  the user asks for it (section 2).

Paid services: Meshy only for the optional original creature. Codex image generation for P13's portraits. Blender
for P2, and for the optional creature. Everything else is code and Python.

Total without P13, P14 and the optional creature: about 12-15 agent-days of code across the waves, plus about 2 days
for the example and the bake.
