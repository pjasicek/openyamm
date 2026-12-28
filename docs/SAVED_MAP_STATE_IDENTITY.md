# Saved map states and rebuilt maps

A save keeps a state for every map the party visited: door and mechanism positions per door index, actors, chests,
items on the ground, face and decoration flags, map and decoration variables, timers, the indoor party's place. That
state is laid out against the map it was saved on. When a map is rebuilt (an MM9 reconversion, a fixed MM6-MM8 map,
any update that ships a changed map), the old state no longer fits: on 2026-11-06 a save made before Anskram Keep was
reconverted (12826 to 13152 vertices) put its door states on the wrong doors, and the party walked through a shut gate
into a shaft. Since save version 162 such a state is reset, deterministically.

Version 3.12 showed the cost of resetting on every change: one Arcane guild building added after the last BModel of
five outdoor maps, one door face made clickable (outd1) and one teacher actor (7d14) reset those maps whole, explored
map and killed monsters included. Since then an outdoor state survives buildings added after the last one
([Kept states](#kept-states)), saves from before included, and a reset still hands the party's explored map and kills
to the new map ([What a reset keeps](#what-a-reset-keeps)). Five reviews of a larger first design (2026-12-09) kept
only what is exact or fails safe: face attribute rebasing on flag fixes was dropped (it could invert a script's
toggle), so a flag fix resets as before.

Code: `game/maps/MapLayoutIdentity.{h,cpp}` (identity, verdict, `outdoorMapOnlyGainedBModels`),
`game/maps/MapStateCarryOver.{h,cpp}` (automap line keys, killed monster matching), `GameSession::discardMapState`,
`judgeSavedMapStateOnEntry` and `applyMapProgressCarry` in `game/app/GameApplication.cpp`. Tests:
`tests/MapLayoutIdentityTests.cpp` (identity, verdict, gained buildings, line keys, kill matching, save round trip),
`tests/MapStateResetRuntimeTests.cpp` (stamping, reset keeps the party) and
`tests/scenarios/release/rebuilt_map_save.yml`, whose `save_game: {rebuilt_maps: [...]}` rewrites the saved identities
in place of changing a map file: loading then takes the same path as after a real rebuild. The gained-building rule was
also checked on real 3.11 saves of Free Haven, Harmondale, the Bracada Desert and Ravenshore (each kept whole on its
3.12 map), and the kill carry on a 3.11 save of 7d14 (41 of 41 kills carried; its two NPCs stand again).

## Layout identity

`MapAssetLoader::load` computes `MapAssetInfo::layoutIdentity`, a 64-bit FNV-1a hash of what a saved state indexes:

- indoor: vertex positions; each face's vertex list, attributes, event cogs, rooms, facet type and portal flag; the
  sector and outline counts; decorations (id, position, events, variables); spawns; scene movers and destructibles;
- outdoor: each model's vertex positions and faces (vertex list, attributes, event cogs, polygon type); decorations;
  spawns; mechanisms and destructibles;
- both: from the map's initial state (scene or companion), the doors (slot, id, direction, travel, vertex, face and
  sector lists), the chests (count and types), and the counts of placed actors and floor items.

A decoration or spawn that was moved with its ground hashes its original height (`layout_z` in the scene), so smoothing
the terrain resets no map; what a save has standing on the old ground is moved to the new ground on entry
([Terrain smoothing](TERRAIN_SMOOTHING.md)).

The identity is computed after the map's scene overlays apply (`<stem>_<name>.scene.yml`, the world's and the active
ruleset's). An overlay that adds actors or floor items (`authored_content.actors`, `authored_content.sprite_objects`,
indoors and outdoors; they stand after the base map's, whose indices stay) changes it, so a map state saved without
that overlay is reset when the map is entered with it, and the other way round, as for a rebuilt map
(`tests/SceneOverlayTests.cpp`, `tests/scenarios/scene_overlays/`). An overlay that changes only lists the identity
leaves out (ladders, lights, sounds, fog) keeps saves.

Left out on purpose, so that changing them keeps saves: texture names, lights and baked lighting, outdoor terrain
heights and tiles (no saved state indexes them), event scripts (regenerated often; a script that reuses map variables
differently must ship with a map change or an explicit migration), and actor or item stats. The hash takes values
byte by byte, least significant first, so it is the same on every platform, and it is never 0. `LayoutIdentityAlgorithm`
is part of it: changing the hashed fields means bumping it, which resets every map state once.

The identity of the map whose runtime is up is stamped on its state each time the state is captured
(`GameSession::setCurrentMapLayoutIdentity`, `captureIndoorRuntimeState`, `captureOutdoorRuntimeState`), and saved with
it (`mapLayoutIdentity` of `IndoorSceneRuntime::Snapshot` and `OutdoorWorldRuntime::Snapshot`); indoors with the number
of actors the map placed itself (`placedActorCount`, since version 214), which a reset needs
([What a reset keeps](#what-a-reset-keeps)).

The outdoor hash takes the BModel count first, then the BModels, and nothing after them depends on how many there
are, so the hash over a map's first n BModels (`computeOutdoorMapLayoutIdentity(map, state, n)`) is the identity the
map had before BModels were added after them. Keep that order: [Kept states](#kept-states) rely on it. The map's
scripts change its faces' hint bits after the identity is computed (`normalizeMapFaceHintOnlyAttributes` in
`GameDataLoader`), so `MapAssetInfo::outdoorLayoutFaceAttributes` keeps the attributes as the identity hashed them.

## Reset rule

When a map is entered, by loading a save or by travelling, its saved state is judged before the map is built
(`judgeSavedMapState`):

- Same identity keeps the snapshot when the local mod state also fits. Save version 238 records the non-default
  map revisions and the ordered placement bindings of all contributing gameplay mods on each live snapshot.
  Missing legacy bindings are unknown. A known mismatch also disallows the outdoor extension below. Rebuilds
  use the same progress carry and refill decision. A changed layout invalidates beacons into the rebuilt map,
  including a recall in flight. A local revision alone preserves beacon coordinates.
- outdoors, another identity that the new map's first BModels give (`outdoorMapOnlyGainedBModels`): kept, see
  below. One log line (`... only gained buildings since the save; its state was kept`), no notice;
- another identity otherwise: the whole map state is dropped and the map starts from its initial state, as on a first
  visit, keeping only what [a reset keeps](#what-a-reset-keeps). Log lines (`Saved map state: map 7d05.blv changed
  since the save; its state was reset; kept 3 killed monsters and the explored map`, then how many monsters of the
  fresh map are dead for them) and a six-second status notice (`<map> has changed since this save: it starts
  afresh`).

### Kept states

An outdoor map that only gained BModels after its last one (a new building) and changed nothing else keeps the whole
state: doors, chests, actors, items, variables, timers, the party's place and the explored map. No saved state indexes
past the BModels it knew, and their face indices stay. The candidates are the BModel counts whose faces reach the
state's face attribute count, newest first (at most 64, and only when the identities differ); the state's face
attributes are then extended with the new faces' own. This needs no new save data, so saves from before 3.12 keep
Free Haven, Harmondale, the Bracada Desert and Ravenshore across the 3.12 guilds. Adding a building anywhere else, a
face attribute or event fix, moving geometry, or changing decorations, spawns, doors, chests or the placed actors
resets (New Sorpigal's 3.12 update also moved a decoration, so it resets).

### What a reset keeps

Before a reset drops a state, `judgeSavedMapStateOnEntry` takes from it what does not depend on indices
(`MapProgressCarry`), and `applyMapProgressCarry` puts it on the new map's initial state:

- the explored map: outdoors the terrain reveal cells as they are (a fixed grid, unaffected by BModels; any save);
  indoors the revealed automap lines by their end points (`revealedOutlineKeys`, recorded since version 214;
  `revealIndoorOutlinesByKeys` reveals each new line with the same end points, whatever its index; a line that moved
  shows unexplored);
- the monsters the party killed, when the map's refill is not due (nor forced) and its scripts do not react to deaths
  (no monster killed hooks: a carried kill would skip what they do, such as a map variable a cage guard's death sets,
  `hes_d04`). Summons, NPCs and unique monsters are left as the new map has them. Each killed actor takes the nearest
  living actor of the new state within 512 units of its home (`matchKilledMapActors`): a placed monster the same
  monster, a spawn point's any spawn point monster (a fill rolls count and levels anew); then a spawn point monster
  whose nearest old spawn point monster was killed dies too, so a cleared spawn point stays clear. Indoors the
  state's `placedActorCount` tells placed from spawn point actors; saves before version 214 take the new map's count.
  A matched actor starts dead, at its home, invisible when the old one was, with the old one's corpse loot (looted or
  not). No death runs: no events, experience or statistics. Saves before version 214 carry their kills too.

Doors, chests, map variables, floor items and the rest are not carried: matching them across a rebuilt layout is what
put the party behind a shut gate in Anskram Keep.

A map is checked when it is entered because only then is its layout loaded; until then its old state is only data in
the save, and a save written meanwhile carries it with its old identity, so the reset still happens at the next entry.

Party-level state is never touched: members, inventory, gold, experience, QBits, journal and autonotes, hirelings and
followers, named global variables, the other maps' states.

The party inside a reset map (the loaded save was made there) starts at the map's start point, facing as the map
says; its saved position and camera are dropped. A saved position on what is still a floor is not kept: in a rebuilt
map a floor check cannot tell the right room from the far side of a moved gate or a sealed passage, and the start point
is the one place the new build is authored to receive the party. A map reached by travel is entered at the move's
destination as always.

## Map instances

A map may have a second state beside its own: an instance (`GameSession::mapInstanceId`, MAW's dimension rifts,
[docs/maw/DIMENSION_INSTANCES_PLAN.md](maw/DIMENSION_INSTANCES_PLAN.md)). It lies under the map's key followed by
`#` and the instance id, carries the same layout identity as the map and is judged and reset by the same rule, on its
own: resetting the instance's state leaves the map's, and the other way round.

## Mods added or removed

Entrances and decorations a content mod adds count in the identity. A state saved with mods therefore also holds the
identity without them (`modBaseIdentity`) and a hash of what else they added (`modBindings`). When a save goes on with
other mods (`game/maps/ModSaveChange`), a state whose other additions are the same is marked `modSetChanged` and compared
by the identity without entrances and decorations at its next entry; any other is reset as above. Entering the map
clears the mark. See [the design](plans/MOD_ADD_REMOVE_SAVES.md).

## Saves without identities

States in saves before version 160 read identity 0, unknown. They are kept for the MM6, MM7 and MM8 worlds, whose
maps are the original games' converted maps and did not change, so those saves load exactly as before. For every
other world (MM9, Hesper, later ones) they are reset at entry: those maps were rebuilt since such saves were made, and
pre-release saves need not survive (user decision, 2026-11-06). Either way the next save records the current identity.
