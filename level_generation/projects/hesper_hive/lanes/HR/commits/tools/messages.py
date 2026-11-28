"""Commit message bodies for the Hesper release split (keys as in make_split.COMMITS). The user is the sole author;
no Co-Authored-By trailer."""

SUBMODULE = dict(
    title='Hesper sources: model GLBs, x4 face masters, ground items, derived terrain layers, implant icons',
    body='''\
The sources of the Hesper world package (DECISIONS H-104 and H-111 of the Hesper project): every model GLB of
assets_dev/worlds/hesper/models with its .cook.yml sidecars (worlds/hesper/models; installed by tools/install_model.py
--world hesper), the 60 x4 face masters under their runtime names (worlds/hesper/textures_x4, for the bake audit and the
colour cook check), the ground-item models (worlds/hesper/world_items), the four derived terrain layer sources
(engine/terrain_materials/hh_*, written by the project's hh_terrain.py) and the implant UI icon sources
(engine/icons_x2/obsidian_*implant*, whose cooked icons are in 3.5).

Changelog: none
''')

BODIES = {
    'mg-maw': '''\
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
''',
    'es-shields': '''\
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
''',
    'hr-liquids': '''\
LiquidTable::appendWorldLiquids and loadMountedLiquidTable: a mounted world's worlds/<id>/liquids/liquids.yml applies
to that world's maps alone (an entry naming another world is refused) and is matched before the engine file; without
the file nothing changes. MapAssetLoader and the indoor bake export use it. Hesper's liquids move into its own package
this way instead of a private copy of engine/liquids/liquids.yml, so Xeen's 13 outdoor bakes stay current. Doctest "a
world's own liquids file applies to that world alone" (GameplayRuleRegressionTests); devdocs/
WORLD_DECORATION_CONTRIBUTIONS.md "World liquids". The tools and Map Studio read it in their own commits.

Changelog: none
''',
    'hr-tests': '''\
With Hesper in assets_dev a planet world is mounted in every test run: WorldMissileTests counts MM's missiles beside
it, and GameplayUiRuntimeTests' Town Portal page count includes the Web page (lane HR).

Changelog: none
''',
    'il-loot': '''\
evt.AddMonsterLoot(actorIndex, itemId[, {identified = bool}]) puts an item into a dead or dying actor's loot beside
what it already holds, through ISceneEventContext::addMapActorLootItem (both world runtimes): an actor that leaves a
corpse gets its corpse view now (ensureMapActorCorpseView) and the item appended (CorpseLootRuntime::
appendCorpseLootItem); one without a corpse drops it where it died; a living or unknown actor takes nothing (false).
Looting is the normal corpse path, so the item goes to the loot pouch or the bags, never the cursor, and it is saved
with the corpse view. In co-op the host's kill hooks fill the host's corpse, which every player loots. Hesper's
implant drops and boss items use it (lanes IL, BL). Tests: EventScriptingTests (unit), MonsterLootEventRuntimeTests
(runtime, MM6 hive.blv).

Changelog: none
''',
    'sp-spawn': '''\
Lane SP (monsters stuck inside props): OutdoorWorldRuntime's encounter ring (freeEncounterSpawnPosition,
outdoorBodySpotFree; also Lua SummonMonsters) gives a member whose body would stand in a solid the next ring place,
up to 16, else the first. IndoorSourceGeometryCompiler takes a face's type from Newell's normal over every corner, so
a face whose first three corners are collinear (a repeated corner) is no longer typed a wall (D04's Slime Stair).

Changelog: none
''',
    'ty-ward': '''\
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
''',
    'mk-entrances': '''\
Lane MK. A world opts in with a `map_entrances` table contribution (Map, Event, X, Y, Target map, Label;
tools/map_entrances.py writes Hesper's), loaded by GameDataLoader::loadMapEntranceTable into MapEntranceTable. An
entrance is known once its cell of the map's reveal mask is explored (saved with the map, no save change): the
minimap draws the door glyph (engine icons_x2 map-entrance) near it, and the journal map shows known doors as pins
(GameplayMapEntrances, ids from 0x80000000, never saved) with hover, selection and the note line naming the dungeon.
Console `entrances` lists this map's doors as known or hidden. Without the table nothing changes (MM6-MM9, Xeen).
Tests: MapEntranceTests.

Changelog: none
''',
    'lw-lava': '''\
Outdoor lava tiles carry the tile table's water and burn flags (MM8's lavtyl 0x0003), and LavaWalk skipped only the
burning, so a buffed party still drowned on Hesper's lava. OutdoorMovementDriver::drowningHere: no drowning on burning
ground while LavaWalk is on (lane LW). Without the buff lava burns and drowns as before; Water Walk still stops only
the water part. Unit test "outdoor Lava Walk keeps lava from burning or drowning the party".

Changelog: none
''',
    'cv-spares': '''\
DECISIONS H-108 of the Hesper project: object flag SparesParty (ObjectDescSparesParty 0x4000, named in an object
table's Flags column, ObjectTable). GameplayProjectileService::blastSparesParties keeps the object's area burst
(buildProjectileAreaImpact, and the co-op guest loops of both world runtimes) off every party, the shooter's and any
co-op player's; monsters take it as before. Hesper's Blaster Cannon orb sets it; no MM object does. Unit test "a
SparesParty object's burst spares the party" (GameplayProjectileServiceTests); PROJECTILE_VFX_ALL_PROPOSAL.md note.

Changelog: none
''',
    'studio': '''\
Map Studio's share of the Hesper lanes: Project::readLiquidTable reads a world's own liquids file too (indoor
lowering, outdoor building textures, the view meshes; lane HR); OutdoorBuild::stepAsideFromSolids moves an actor or
spawn point that would start in a collision model, a wall cut or a decoration cylinder to the nearest free place on
rings of 48, with a warning (OutdoorThings records `flies`; lane SP); objects.yml destructibles take `title`,
`description` and `wards: {group, beam}` (IndoorLowering, IndoorBuild, objects.schema.json; lane TY); AddMonsterLoot is
in the script reference's list (lane IL). The Xeen session's Studio work in the same files is not part of this commit.

Changelog: none
''',
    'tools': '''\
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
''',
    'engine-data': '''\
Hesper's opt-in rows in the engine package (DECISIONS H-104), written by the project's build.py: the icon policy line
(icon_packages.txt `worlds/hesper x2`), eight terrain library rows and six layer folders, 20 texture frame rows after
the stock rows, MAW's worlds/hesper balance and item bases with `hesper` in MAW's `worlds:`, the Blaster Cannon's
effect presets (projectile_library.yml, generated) and the `objects` bindings closing projectiles.yml.
EffectDefinitionLoaderTests and WorldMissileTests count and name the cannon's plasma_orb and plasma_blast effects and
the engine file's one object binding, "HH cannon plasma orb".

Changelog: none
''',
    'world': '''\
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
''',
    'world-models': '''\
assets_dev/worlds/hesper/models: the world's creature, prop and landmark GLBs (each with its source in assets_source/
worlds/hesper/models), their cooked desktop textures, the bindings and the collision shells.

Changelog: none
''',
    'android': '''\
tools/cook_android.sh for Hesper: model, ground-item, x2 face and sky textures of assets_cooked/android/worlds/hesper
and the six Hesper terrain layers in assets_cooked/android/engine/terrain_materials. Every --verify: 0 problems.

Changelog: none
''',
    'languages': '''\
tools/l10n.py extract on the tree of the commits before this one: hesper.pot (new) and engine.pot (the shield, ward and
inspect texts). The other templates are unchanged by these commits; the languages' .po files are not updated here.

Changelog: none
''',
    'pointer': '''\
The submodule at the commit of the Hesper sources (the models, x4 face masters, ground items, terrain layer and
implant icon sources).

Changelog: none
''',
    'project': '''\
level_generation/projects/hesper_hive (plan, decisions, lanes, world source and build.py, map projects, art tools,
tests) and its asset projects (level_generation/creatures/hh_*, props/hh_*, props/items_hesper_hh_claude, sounds/hh_*,
ui/hesper_paperdoll, ui/hesper_lava_walk_20261125, ui/map_entrance_marker_20261127), the Hesper rows of
REDUCTION_LEDGER.md and tests/scenarios/implants_hidden_without_hesper.yml. level_generation/.gitignore re-includes the
project's maps/, world/events/ and world/maps/ (map sources, world Lua, cinematics), and lists its files over 256 KB
(eleven generated rooms.yml/sketch.yml among them) as update_gitignore.py does.

Changelog: none
''',
    'devdocs': '''\
devdocs/hesper: README (what Hesper is, where things live), HANDOFF and the implants spec.

Changelog: none
''',
}
