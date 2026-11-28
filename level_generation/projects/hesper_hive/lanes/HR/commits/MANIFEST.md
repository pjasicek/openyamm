# Hesper release: the commit split (lane CP, DECISIONS H-111)

Prepared in a scratch index only (`output/hesper_hive/CP/index`, from HEAD `77fa3d8287`); nothing is staged or committed. The user is the sole author, no Co-Authored-By trailer. Push the submodule first (H-111).

How to stage one commit (the user, when they say so): a commit with a patch: `git apply --cached lanes/HR/commits/patches/<NN-key>.patch`; one without: `git add --pathspec-from-file=lanes/HR/commits/paths/<NN-key>.add.txt`. After each, `git write-tree` should print the tree below. The working tree may have moved since this run: rerun `tools/make_split.py` first (it rebuilds everything from the tags) and compare.

Rebuild: `python3 tools/attribute.py && python3 tools/make_split.py --pots pots && python3 tools/render_manifest.py` (from this folder's parent repo root paths as written in the scripts).

## Commits

| # | Repo | Title | Paths | Lines | Size | Check |
|---|---|---|---|---|---|---|
| 00 | assets_source | Hesper sources: model GLBs, x4 face masters, ground items, derived terrain layers, implant icons | 341 | | 2733.2 MiB | scratch index of the submodule, tree `73d874c73c` |
| 01 | main | MAW: Kreegan items under MAW's grades; the Emerald keeps to the item's world and never downgrades | 10 | +307 -59 | 358 KiB | git apply --cached --check ok, same tree |
| 02 | main | Energy shields: the rest of a breaking hit reaches the body, no flinch while a shield holds, shield meters; the Web of Worlds button on Town Portal's corner | 21 | +353 -242 | 3.0 MiB | git apply --cached --check ok, same tree |
| 03 | main | World liquids: a world's own liquids file applies to that world alone | 6 | +146 -15 | 690 KiB | git apply --cached --check ok, same tree |
| 04 | main | Tests: a mounted planet in assets_dev | 2 | +21 -2 | 44 KiB | git apply --cached --check ok, same tree |
| 05 | main | evt.AddMonsterLoot: a script's item joins a dead actor's loot instead of the cursor | 11 | +355 -0 | 2.6 MiB | git apply --cached --check ok, same tree |
| 06 | main | Outdoor spawn rings keep bodies out of solids; an indoor face's type from Newell's normal | 3 | +142 -30 | 1.0 MiB | git apply --cached --check ok, same tree |
| 07 | main | Ward links, inspectable destructibles, invulnerable bosses ripple; the path planner climbs 45-degree flights | 28 | +900 -33 | 4.3 MiB | git apply --cached --check ok, same tree |
| 08 | main | Map entrances: a world that lists its dungeon doors gets them on the minimap and the journal map | 19 | +746 -134, 2 binary | 2.1 MiB | git apply --cached --check ok, same tree |
| 09 | main | Lava Walk: outdoor lava no longer drowns a party that walks it | 3 | +48 -2 | 525 KiB | git apply --cached --check ok, same tree |
| 10 | main | SparesParty: an object's area burst harms no party (Hesper's Blaster Cannon) | 8 | +78 -4 | 2.1 MiB | git apply --cached --check ok, same tree |
| 11 | main | Map Studio for Hesper: world liquids, actors step aside from solids, destructibles' title and ward links, AddMonsterLoot | 12 | +601 -4 | 2.5 MiB | git apply --cached --check ok, same tree |
| 12 | main | Tools and packaging for Hesper: world liquids in the cooks and bakes, Android cook lines, packs and CI, the entrance table, the cannon effects, the Hesper guide | 29 | +4127 -34, 2 binary | 770 KiB | git apply --cached --check ok, same tree |
| 13 | main | Engine data for Hesper: icon policy, terrain library rows and layers, texture frame rows, MAW's Hesper files, the cannon's effect presets and bindings | 22 | +720 -10, 12 binary | 49.1 MiB | path list (update-index --add) |
| 14 | main | Hesper: the planet world package | 874 | +466371 -0, 741 binary | 567.9 MiB | path list (update-index --add) |
| 15 | main | Hesper: the world's models | 1600 | +4555 -0, 1558 binary | 1493.1 MiB | path list (update-index --add) |
| 16 | main | Android cooks for Hesper | 1560 | +0 -0, 1560 binary | 432.1 MiB | path list (update-index --add) |
| 17 | main | Languages: hesper.pot and engine.pot extracted from the committed tree | 2 | +3982 -444 | 3.8 MiB | git apply --cached --check ok, same tree |
| 18 | main | assets_source: the Hesper sources | 1 | +0 -0 | 0 KiB | path list (update-index --add) |
| 19 | main | Hesper project and its asset projects | 2682 | +343438 -23 | 17.4 MiB | git apply --cached --check ok, same tree |
| 20 | main | Hesper guides: devdocs/hesper | 3 | +867 -0 | 73 KiB | git apply --cached --check ok, same tree |

### 00 assets_source: Hesper sources: model GLBs, x4 face masters, ground items, derived terrain layers, implant icons

Paths: `paths/00-assets_source.txt` (341; `git -C assets_source add --pathspec-from-file=...`). Tree `73d874c73c275fad5e478b170b1e7616485996c9` on `4484be1b34`.

```
Hesper sources: model GLBs, x4 face masters, ground items, derived terrain layers, implant icons

The sources of the Hesper world package (DECISIONS H-104 and H-111 of the Hesper project): every model GLB of
assets_dev/worlds/hesper/models with its .cook.yml sidecars (worlds/hesper/models; installed by tools/install_model.py
--world hesper), the 60 x4 face masters under their runtime names (worlds/hesper/textures_x4, for the bake audit and the
colour cook check), the ground-item models (worlds/hesper/world_items), the four derived terrain layer sources
(engine/terrain_materials/hh_*, written by the project's hh_terrain.py) and the implant UI icon sources
(engine/icons_x2/obsidian_*implant*, whose cooked icons are in 3.5).

Changelog: none
```

### 01 MAW: Kreegan items under MAW's grades; the Emerald keeps to the item's world and never downgrades

Paths: `paths/01-mg-maw.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/01-mg-maw.patch` (32 KiB). Tree after: `1c2240241b07143ead99b5032476ba3d8b4f14f2`.

```
MAW: Kreegan items under MAW's grades; the Emerald keeps to the item's world and never downgrades

DECISIONS H-100 of the Hesper project (deciders MG-1 to MG-3). CraftingContext carries the map's world id (the
crafting runtime, the bench and the item service pass it); MawCraftingRules::upgradeBaseType skips a candidate that is
not availableInWorld, and takes one only with a higher MAW rung, or the same rung and at least the item's strength, so
the Emerald of Power no longer downgrades (devdocs/maw/DEVIATIONS.md row 208: MM6-MM8's top belts became MM9's rung-1
Peasant Belt, hats the Horned Helm). MawItemData::loadWorldBases reads a world's `artifacts:` block (drop 0, a budget,
the weapon's dice, MawArtifact::strength) and MawItemRules' forecast follows it. Tests in MawCraftingTests.

The MAW MM9 session's `own_effects` work in the same files (MM9's artifact, relic and set weapons) builds on this and
is not part of the commit; DEVIATIONS rows 206 and 207 are the Xeen session's.

Changelog:
MAW:
- The Emerald of Power never turns an item into a weaker one, and only into an item of the world it is used in.
```

### 02 Energy shields: the rest of a breaking hit reaches the body, no flinch while a shield holds, shield meters; the Web of Worlds button on Town Portal's corner

Paths: `paths/02-es-shields.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/02-es-shields.patch` (57 KiB). Tree after: `cdfcf18f348da0ffb5b4064621b7425e12786e1e`.

```
Energy shields: the rest of a breaking hit reaches the body, no flinch while a shield holds, shield meters; the Web of Worlds button on Town Portal's corner

Hesper's energy shields (lane ES, 2026-11-27). resolveMonsterShieldHit carries the damage a breaking hit did not need
(damage - remaining / rate) on to the body as a hit on an exposed body; `absorbed` now means the shield took the hit
whole and holds, `broke` that the hit broke it. Energy Blades Master's cleave goes, with its co-op wire field (co-op
ProtocolVersion 23). applyPartyAttackMeleeEffects (both world runtimes) skips an actor whose shield is still up after
the blow, so no stun, paralysis, fear, berserk or halved armour lands through a holding shield. A shield meter sits
over a shielded actor's health bar (EnemyHealthBarRenderer, CombatActorHealthBarRuntime::observeShield,
GameplayUiSkin::shieldMeterTexture) and in the monster inspect panel with a Shield row; worlds without shields read
only GameplayActorShields::active().

Town Portal (lanes ES and TP): the Web of Worlds button sits on the panel's top-right corner (town_portal.yml
TownPortalWebButton; the compact continent row is gone and TownPortalContinentButton1..6 serve every case), hidden and
without a hit target until the Web is unlocked; the Web's title plate uses half the frame's border so its text clears
the corner ornaments, and the button's label is centred between its glyph and rivet. Tests: EnergyShieldTests
(overflow carry, flat shields), TechnologySkillTests.

Changelog: none
```

### 03 World liquids: a world's own liquids file applies to that world alone

Paths: `paths/03-hr-liquids.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/03-hr-liquids.patch` (11 KiB). Tree after: `9c0feaf41da0fa77009eb61c5781960a213b384c`.

```
World liquids: a world's own liquids file applies to that world alone

LiquidTable::appendWorldLiquids and loadMountedLiquidTable: a mounted world's worlds/<id>/liquids/liquids.yml applies
to that world's maps alone (an entry naming another world is refused) and is matched before the engine file; without
the file nothing changes. MapAssetLoader and the indoor bake export use it. Hesper's liquids move into its own package
this way instead of a private copy of engine/liquids/liquids.yml, so Xeen's 13 outdoor bakes stay current. Doctest "a
world's own liquids file applies to that world alone" (GameplayRuleRegressionTests); devdocs/
WORLD_DECORATION_CONTRIBUTIONS.md "World liquids". The tools and Map Studio read it in their own commits.

Changelog: none
```

### 04 Tests: a mounted planet in assets_dev

Paths: `paths/04-hr-tests.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/04-hr-tests.patch` (4 KiB). Tree after: `216b64cd9ca78622af5ee4fdfa04ffd7f31ee34e`.

```
Tests: a mounted planet in assets_dev

With Hesper in assets_dev a planet world is mounted in every test run: WorldMissileTests counts MM's missiles beside
it, and GameplayUiRuntimeTests' Town Portal page count includes the Web page (lane HR).

Changelog: none
```

### 05 evt.AddMonsterLoot: a script's item joins a dead actor's loot instead of the cursor

Paths: `paths/05-il-loot.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/05-il-loot.patch` (20 KiB). Tree after: `52e0514217d33d506d4c535472852b6cdae2f8ca`.

```
evt.AddMonsterLoot: a script's item joins a dead actor's loot instead of the cursor

evt.AddMonsterLoot(actorIndex, itemId[, {identified = bool}]) puts an item into a dead or dying actor's loot beside
what it already holds, through ISceneEventContext::addMapActorLootItem (both world runtimes): an actor that leaves a
corpse gets its corpse view now (ensureMapActorCorpseView) and the item appended (CorpseLootRuntime::
appendCorpseLootItem); one without a corpse drops it where it died; a living or unknown actor takes nothing (false).
Looting is the normal corpse path, so the item goes to the loot pouch or the bags, never the cursor, and it is saved
with the corpse view. In co-op the host's kill hooks fill the host's corpse, which every player loots. Hesper's
implant drops and boss items use it (lanes IL, BL). Tests: EventScriptingTests (unit), MonsterLootEventRuntimeTests
(runtime, MM6 hive.blv).

Changelog: none
```

### 06 Outdoor spawn rings keep bodies out of solids; an indoor face's type from Newell's normal

Paths: `paths/06-sp-spawn.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/06-sp-spawn.patch` (11 KiB). Tree after: `091d81c6c7f430fa6f039989d3b84e479d9baa0c`.

```
Outdoor spawn rings keep bodies out of solids; an indoor face's type from Newell's normal

Lane SP (monsters stuck inside props): OutdoorWorldRuntime's encounter ring (freeEncounterSpawnPosition,
outdoorBodySpotFree; also Lua SummonMonsters) gives a member whose body would stand in a solid the next ring place,
up to 16, else the first. IndoorSourceGeometryCompiler takes a face's type from Newell's normal over every corner, so
a face whose first three corners are collinear (a repeated corner) is no longer typed a wall (D04's Slime Stair).

Changelog: none
```

### 07 Ward links, inspectable destructibles, invulnerable bosses ripple; the path planner climbs 45-degree flights

Paths: `paths/07-ty-ward.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/07-ty-ward.patch` (72 KiB). Tree after: `aa068ae09b414fb9741368d572d3a1b2b8d41ca9`.

```
Ward links, inspectable destructibles, invulnerable bosses ripple; the path planner climbs 45-degree flights

Lane TY ("the tyrant is invulnerable?", "the gloamers can climb stairs up"). A ward's source shows its link as a beam
to the boss it holds up while both stand: link-emitting monsters with `link.beam` in shields.yml and indoor
destructibles with `ward_link: {group, beam}` (GameplayWardLink.h, GameplayActorShields::appendWardLinks/wardSources,
IGameplayWorldRuntime::wardLinks, WorldFxSystem::syncWardLinks, effect openyamm:fx/ward_link). A destructible with a
`title` answers a right-click with its name, description and hit points (IndoorGameView,
IGameplayWorldRuntime::worldObjectInspectState, the titled inspect popup); a warded monster's inspect panel says
"Warded by <source>"; an aimed blow at a Ward Heart beside its boss hits the Heart
(crosshairDestructibleOverridesFallback). A hit that setInvulnerable ignores still ripples a raised shield and plays
its sound (rippleRaised). PathMap::traceWalkBody allows a riser of at least radius + step and lets the upper probes
pass climbed risers, so bodies over radius 44 plan up 45-degree flights. Scene files: destructible `title`,
`description`, `ward_link` (IndoorSceneYml). Docs: ENERGY_SHIELDS_AND_RELATIONS.md (shields, meters, ward links),
INDOOR_DESTRUCTIBLES.md (inspect and ward sources, aiming). Tests: EnergyShieldTests, IndoorDestructibleTests,
PathMapTests (D07's stair), GameplaySpellServiceTests (crosshair rule), EffectDefinitionLoaderTests (260 effects).

Changelog: none
```

### 08 Map entrances: a world that lists its dungeon doors gets them on the minimap and the journal map

Paths: `paths/08-mk-entrances.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/08-mk-entrances.patch` (58 KiB). Tree after: `440041605f991b634270ce0bde03e922ec5f2074`.

```
Map entrances: a world that lists its dungeon doors gets them on the minimap and the journal map

Lane MK. A world opts in with a `map_entrances` table contribution (Map, Event, X, Y, Target map, Label;
tools/map_entrances.py writes Hesper's), loaded by GameDataLoader::loadMapEntranceTable into MapEntranceTable. An
entrance is known once its cell of the map's reveal mask is explored (saved with the map, no save change): the
minimap draws the door glyph (engine icons_x2 map-entrance) near it, and the journal map shows known doors as pins
(GameplayMapEntrances, ids from 0x80000000, never saved) with hover, selection and the note line naming the dungeon.
Console `entrances` lists this map's doors as known or hidden. Without the table nothing changes (MM6-MM9, Xeen).
Tests: MapEntranceTests.

Changelog: none
```

### 09 Lava Walk: outdoor lava no longer drowns a party that walks it

Paths: `paths/09-lw-lava.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/09-lw-lava.patch` (4 KiB). Tree after: `b2bce1597d9e35cfdfac692a96c01aa2b5924aba`.

```
Lava Walk: outdoor lava no longer drowns a party that walks it

Outdoor lava tiles carry the tile table's water and burn flags (MM8's lavtyl 0x0003), and LavaWalk skipped only the
burning, so a buffed party still drowned on Hesper's lava. OutdoorMovementDriver::drowningHere: no drowning on burning
ground while LavaWalk is on (lane LW). Without the buff lava burns and drowns as before; Water Walk still stops only
the water part. Unit test "outdoor Lava Walk keeps lava from burning or drowning the party".

Changelog: none
```

### 10 SparesParty: an object's area burst harms no party (Hesper's Blaster Cannon)

Paths: `paths/10-cv-spares.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/10-cv-spares.patch` (10 KiB). Tree after: `a3a60c0ba7f246cf79879e86ee4d973597049ffc`.

```
SparesParty: an object's area burst harms no party (Hesper's Blaster Cannon)

DECISIONS H-108 of the Hesper project: object flag SparesParty (ObjectDescSparesParty 0x4000, named in an object
table's Flags column, ObjectTable). GameplayProjectileService::blastSparesParties keeps the object's area burst
(buildProjectileAreaImpact, and the co-op guest loops of both world runtimes) off every party, the shooter's and any
co-op player's; monsters take it as before. Hesper's Blaster Cannon orb sets it; no MM object does. Unit test "a
SparesParty object's burst spares the party" (GameplayProjectileServiceTests); PROJECTILE_VFX_ALL_PROPOSAL.md note.

Changelog: none
```

### 11 Map Studio for Hesper: world liquids, actors step aside from solids, destructibles' title and ward links, AddMonsterLoot

Paths: `paths/11-studio.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/11-studio.patch` (32 KiB). Tree after: `fceb25e7ccc523ab0696045fb51da66e93ef5acc`.

```
Map Studio for Hesper: world liquids, actors step aside from solids, destructibles' title and ward links, AddMonsterLoot

Map Studio's share of the Hesper lanes: Project::readLiquidTable reads a world's own liquids file too (indoor
lowering, outdoor building textures, the view meshes; lane HR); OutdoorBuild::stepAsideFromSolids moves an actor or
spawn point that would start in a collision model, a wall cut or a decoration cylinder to the nearest free place on
rings of 48, with a warning (OutdoorThings records `flies`; lane SP); objects.yml destructibles take `title`,
`description` and `wards: {group, beam}` (IndoorLowering, IndoorBuild, objects.schema.json; lane TY); AddMonsterLoot is
in the script reference's list (lane IL). The Xeen session's Studio work in the same files is not part of this commit.

Changelog: none
```

### 12 Tools and packaging for Hesper: world liquids in the cooks and bakes, Android cook lines, packs and CI, the entrance table, the cannon effects, the Hesper guide

Paths: `paths/12-tools.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/12-tools.patch` (369 KiB). Tree after: `32eb86db205cb594891d8fd74a728c777fbacb34`.

```
Tools and packaging for Hesper: world liquids in the cooks and bakes, Android cook lines, packs and CI, the entrance table, the cannon effects, the Hesper guide

- tools/liquid_files.py: every mounted world's liquids, read by cook_surface_textures.py (the liquid face matcher),
  terrain_materials.py (edges and weights) and the lighting bakes, which record the file that gave each liquid colour
  (test_bake_assets: a world file colours its world alone). terrain_materials.py cook skips a row over another row's
  layers.
- tools/cook_android.sh: Hesper's surface x2 and world sky cooks and verifies.
- Packs: packs.yml `hesper` in `worlds:` and its package (models 48 buckets, maps 2 + lighting 5); the release
  workflow's sparse checkout takes assets_dev/worlds/hesper and leaves world sky BC7 out of Android; RELEASE.md and the
  release text: about 12.4 GB desktop, 7.1 GB Android.
- tools/map_entrances.py: a world's entrance table from its outdoor maps and scripts.
- tools/fx/generate_projectile_effects.py: the Blaster Cannon's plasma_orb and plasma_blast presets (world effects).
- tools/hesper_site: the Hesper Guide's builder, and the shared guide front end (tools/mm9_site/web/app.js:
  hideSections, own pages, quest groups; style.css: the Implants page). Its book entry in tools/oy_guide/build.py
  belongs to the OpenYAMM Guide work, which is not committed yet.

Changelog: none
```

### 13 Engine data for Hesper: icon policy, terrain library rows and layers, texture frame rows, MAW's Hesper files, the cannon's effect presets and bindings

Paths: `paths/13-engine-data.txt` (with how each path is taken: whole, or Hesper hunks only); add list `paths/13-engine-data.add.txt`. Tree after: `e34efc2f89a5f0cdb31ba2d91e402fff38554369`.

```
Engine data for Hesper: icon policy, terrain library rows and layers, texture frame rows, MAW's Hesper files, the cannon's effect presets and bindings

Hesper's opt-in rows in the engine package (DECISIONS H-104), written by the project's build.py: the icon policy line
(icon_packages.txt `worlds/hesper x2`), eight terrain library rows and six layer folders, 20 texture frame rows after
the stock rows, MAW's worlds/hesper balance and item bases with `hesper` in MAW's `worlds:`, the Blaster Cannon's
effect presets (projectile_library.yml, generated) and the `objects` bindings closing projectiles.yml.
EffectDefinitionLoaderTests and WorldMissileTests count and name the cannon's plasma_orb and plasma_blast effects and
the engine file's one object binding, "HH cannon plasma orb".

Changelog: none
```

### 14 Hesper: the planet world package

Paths: `paths/14-world.txt` (with how each path is taken: whole, or Hesper hunks only); add list `paths/14-world.add.txt`. Tree after: `4f068a443680935fc6431e3b4f9784d545614b2d`.

```
Hesper: the planet world package

assets_dev/worlds/hesper, written by level_generation/projects/hesper_hive/build.py from the project, which stays its
source of truth (DECISIONS H-104): world.yml, data tables, events and behaviours, the two outdoor maps and fourteen
dungeons with their bakes, sounds, music, icons, surface and sky textures, terrain layers, world items and its own
liquids file. The models follow in the next commit; .package_files (the packager's own list) is left out.
hh_vharakesh.lighting is 98.4 MiB, the largest file (plain git, as Xeen's package; no LFS).

Changelog:
Hesper:
- A new world: Hesper, the Kreegan hive planet. Once the party has finished the MM6, MM7 or MM8 campaign, Town Portal's
  Web of Worlds button opens a star chart that takes it there.
- Two outdoor regions, Kreegfall and Vharakesh, and fourteen dungeons, ending in the Brood Throne and the Hive Queen.
- The Lantern, an Ancient seeker AI, follows the party and gives Directives that pay at once.
- Kreegan weapons and armour, implants in six evolving sockets, energy shields with meters, Ward Hearts that hold up
  their bosses, dungeon doors on the minimap and the map.
```

### 15 Hesper: the world's models

Paths: `paths/15-world-models.txt` (with how each path is taken: whole, or Hesper hunks only); add list `paths/15-world-models.add.txt`. Tree after: `5c5229a32d10e15e82f42da6d3a6767997e92709`.

```
Hesper: the world's models

assets_dev/worlds/hesper/models: the world's creature, prop and landmark GLBs (each with its source in assets_source/
worlds/hesper/models), their cooked desktop textures, the bindings and the collision shells.

Changelog: none
```

### 16 Android cooks for Hesper

Paths: `paths/16-android.txt` (with how each path is taken: whole, or Hesper hunks only); add list `paths/16-android.add.txt`. Tree after: `d4339c5b6d01ec74388195fe34349fa0b108c3c8`.

```
Android cooks for Hesper

tools/cook_android.sh for Hesper: model, ground-item, x2 face and sky textures of assets_cooked/android/worlds/hesper
and the six Hesper terrain layers in assets_cooked/android/engine/terrain_materials. Every --verify: 0 problems.

Changelog: none
```

### 17 Languages: hesper.pot and engine.pot extracted from the committed tree

Paths: `paths/17-languages.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/17-languages.patch` (254 KiB). Tree after: `7a54fa1b067b35cb8e6c28e7113cb029d9dd8a9d`.

```
Languages: hesper.pot and engine.pot extracted from the committed tree

tools/l10n.py extract on the tree of the commits before this one: hesper.pot (new) and engine.pot (the shield, ward and
inspect texts). The other templates are unchanged by these commits; the languages' .po files are not updated here.

Changelog: none
```

### 18 assets_source: the Hesper sources

Paths: `paths/18-pointer.txt` (with how each path is taken: whole, or Hesper hunks only); add list `paths/18-pointer.add.txt`. Tree after: `7a54fa1b067b35cb8e6c28e7113cb029d9dd8a9d`.

```
assets_source: the Hesper sources

The submodule at the commit of the Hesper sources (the models, x4 face masters, ground items, terrain layer and
implant icon sources).

Changelog: none
```

### 19 Hesper project and its asset projects

Paths: `paths/19-project.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/19-project.patch` (18.4 MiB). Tree after: `ac2e83b59e6d67fec8f254f9a1c6ec578f44259f`.

```
Hesper project and its asset projects

level_generation/projects/hesper_hive (plan, decisions, lanes, world source and build.py, map projects, art tools,
tests) and its asset projects (level_generation/creatures/hh_*, props/hh_*, props/items_hesper_hh_claude, sounds/hh_*,
ui/hesper_paperdoll, ui/hesper_lava_walk_20261125, ui/map_entrance_marker_20261127), the Hesper rows of
REDUCTION_LEDGER.md and tests/scenarios/implants_hidden_without_hesper.yml. level_generation/.gitignore re-includes the
project's maps/, world/events/ and world/maps/ (map sources, world Lua, cinematics), and lists its files over 256 KB
(eleven generated rooms.yml/sketch.yml among them) as update_gitignore.py does.

Changelog: none
```

### 20 Hesper guides: devdocs/hesper

Paths: `paths/20-devdocs.txt` (with how each path is taken: whole, or Hesper hunks only); patch `patches/20-devdocs.patch` (75 KiB). Tree after: `5df94a9f6b74fe6737f28be92d8522fc9aeba4b4`.

```
Hesper guides: devdocs/hesper

devdocs/hesper: README (what Hesper is, where things live), HANDOFF and the implants spec.

Changelog: none
```

## Size checks

- Files over 95 MiB: `assets_dev/worlds/hesper/maps/hh_vharakesh.lighting` 98.44 MiB (103224018 bytes) (kept, as decided; under GitHub's 100 MiB limit).
- Files over 50 MiB (GitHub warns): 1: `assets_dev/worlds/hesper/maps/hh_vharakesh.lighting` 98.4
- assets_source: largest `worlds/hesper/models/hh_gate_ring.glb` 47.5 MiB; over 95 MiB: none.
- `assets_dev/worlds/hesper/.package_files` is left out of the world commit (the packager writes and skips it; Xeen has none tracked).

## Checks (final run, 2026-11-28 14:29-15:4x, after every fix lane had installed; last CV 14:25)

- The tree had not changed since the hunk tags were made (12:15): every shared code file has the same hash, and
  `git status` is the same, so the tags stand.
- Every patch was checked against the scratch index at the previous commit's tree with `git apply --cached --check`,
  then applied, and gave the same tree (14 text commits). The others are path lists added with `git update-index
  --add`. Final tree `3e8c715c0c`; assets_source scratch tree `73d874c73c` (341 paths, 2,733 MiB).
- Clean checkout: `populate_tree.py` writes the final scratch index into `output/hesper_hive/CP/tree/src` (hard links
  for unchanged assets). It is built in its own folders by `build_tree.sh` (cmake_build.lock, heavy.sh 24, desktop
  cooks off as in build-hesper). openyamm, openyamm_unit_tests, openyamm_runtime_tests, oymap and oymap_tests all
  build. Logs: `output/hesper_hive/CP/logs_final/`.
- **Unit tests 3286/3289.** The MM6 mmmerge test passes: the tree has HEAD's MM6 Lua. The three failures fail the same
  way with build-hesper on the working tree. They come from lane CV's effect data (projectile_library.yml presets,
  the `objects` block in projectiles.yml), whose tests were never updated:
  - EffectDefinitionLoader "composes authored showcase": 262 effects, but the test expects 260;
  - "Projectile effect bindings name existing effects": flights 51 against 50, impacts 73 against 72, and the
    water_splash error text;
  - WorldMissileTests "projectile bindings by object name win": `engine.objectNames()` is no longer empty.
  These need a test update (or the orchestrator's call) before the commit.
- Runtime tests 129/129. Map Studio tests 553/553.
- Release scenarios plus the MM6 new game: 17/17 with the scratch binary on the scratch tree's assets_dev
  (`output/hesper_hive/CP/release/cp_final/`).
- Hesper suite (`ES/CP_final`), scratch binary and assets_dev: 89/90. `ki_kinetic_coil` (the known flaky hit-rate
  window, 0.15 < 0.20) passed when rerun alone (`ES/CP_final_rerun`). cv_cannon_spares_party and both en_*_entrances
  pass.
- `tools/lighting/stale_bakes.py --check`: 0. `build.py --check`: 22 tables, 887 rows, 0 differ.
- Cook verifies on both profiles, 0 problems each: models 3,198 / 12,036 textures per profile; surface 5,150 desktop
  and 5,150 Android; Android Xeen 212 and Hesper 60; Hesper sky 6 + 6; effects, UI and sky 15/283/32 Android and
  15/336/32 desktop. DZ's work (one descriptor row, the D09, D12 and Vharakesh maps and their bakes) holds nothing
  cookable, so no Android cook was needed.
- `tools/l10n.py extract` in the scratch tree gives hesper.pot (765 texts, new) and engine.pot (18,253 texts; 4 new
  against HEAD: "Hit points: {hp} / {max}", "{source} ({count})", "Warded by {sources}" and one wrapped text). They
  are in `pots/`. The mm6-mm9 and xeen templates come out byte-identical to HEAD. `l10n.py check`: 11 font-coverage
  notes, as before; 177 joined Lua texts, none of them Hesper's.

## Follow-up: lane CV's three test updates, in commit 13 (2026-11-28 15:5x)

- The three failures above come only from CV's data: `projectile_library.yml` adds exactly two presets,
  `openyamm:fx/projectile/plasma_orb` and `openyamm:fx/impact/plasma_blast` (260 -> 262, flights 50 -> 51, impacts
  72 -> 73), and `projectiles.yml`'s new `objects` block binds `HH cannon plasma orb`, so `objectNames()` is that one
  name, and the loader reads that block before `water_splash`, so an empty library now fails on the orb's flight.
  The tests now assert those ids, the binding (flight, impact, impact light 720) and the new error; the
  water_splash error is checked with a parsed file instead.
- The updated hunks go in commit 13, beside the effect data (orchestrator), so every commit stays green.
  `tests/EffectDefinitionLoaderTests.cpp` (commit 07) and `tests/WorldMissileTests.cpp` (commit 04) are shared: 04
  and 07 keep their contents (now `hesper-hunks`, out of their add lists); commit 13's path list takes the rest
  (`whole` after 13, in its add list). Commit 10 is as before.
- Check, scratch index (`GIT_INDEX_FILE`) from tree 09 `b2bce1597d`: `git apply --cached --check` ok for patches 10,
  11 and 12, applied trees `a3a60c0ba7`, `fceb25e7cc`, `32eb86db20` (unchanged); commit 13's path list added with
  `git update-index --add` gives `e34efc2f89` (the old tree 13 with the two test blobs). No later commit touches them,
  so trees 13-20 are the old trees with the two blobs replaced (split.json, MANIFEST); final tree `5df94a9f6b`.
- Unit tests (build-hesper, working tree): 3298/3299; only `mm6 remaining mmmerge delta overlays` fails (the working
  tree's MM6 Lua, as before).

