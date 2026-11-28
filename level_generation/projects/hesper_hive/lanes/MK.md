# Lane MK: dungeon entrance markers on the minimap and the journal map

Brief (orchestrator, 2026-11-27): the user wants dungeon entrances marked with icons on the minimap when near and on
the map when explored, with a hover on the map. Data-driven, opt-in per world; Hesper's Kreegfall and Vharakesh.

## What existed (read 2026-11-27)

- Minimap markers: `GameplayUiRenderer.cpp` draws Wizard Eye dots (`collectGameplayMinimapMarkers`), co-op marks and
  the MAPDIR arrow. No icon markers.
- Journal map: campaign `JournalMapNote` pins (event/quest/teacher/personal notes; `map-pin`, `map-pin2` while hovered
  or selected, `map-pin-personal`), hover and selection by `hoveredMapNoteId`/`selectedMapNoteId`, the hovered pin's
  text in the `JournalMapNoteText` line under the map with its coordinates. That is the map screen's "tooltip".
- Exploration: outdoor reveal mask per map (`MapDeltaData::fully/partiallyRevealedCells`, 88 cells a side, the party
  fully reveals a 7-cell radius, about 5,200 units, as it walks), saved with the map state; the journal map greys out
  what is unexplored.
- Positions of doors: `tools/trainer_places.py` already finds the faces/entities carrying a map script event on an
  ODM (trainer finder). MM9 has quest markers on actors (not places); Xeen nothing comparable.

## Design

- A world opts in with a `map_entrances` table contribution (world.yml, mode append) listing Map, Event, X, Y, Target
  map, Label; `tools/map_entrances.py --world <id>` writes it from the installed outdoor maps and their scripts
  (MoveToMap/enter_dungeon into a .blv; centre of the faces/entities carrying the event; one gate's several events
  merged). Name = target's map_stats name unless Label. Engine: `game/tables/MapEntranceTable`, loaded in
  `GameDataLoader::loadMapEntranceTable`. No contribution: no markers (MM6-MM8, MM9, Xeen unchanged).
- "Known" = the entrance's cell of the map's reveal mask is fully explored (or the map reveals itself whole). It stays
  known with the explored area and is saved with it: **no save format change**.
- Minimap: the door glyph `map-entrance` (engine/icons_x2) at 10 logical px, inside the circle, under the arrow.
- Journal map: known entrances join the notes as pins (`GameplayJournalMapPin`, ids from 0x80000000, never saved), so
  hover, selection and the note line work as for notes: the glyph lights (`map-entrance-hover`) and the line names the
  dungeon. Right click on a door selects it (no personal note on top of it).
- Console `entrances`: this map's entrances, `<target>=known|hidden` (scenario checks).

## Log

- 21:xx: read the code; table, loader, pins, minimap, console, unit tests written; tool run (18 entrances: 7 Kreegfall,
  7 Vharakesh, 4 on the retired Cinder Reach).
- 22:00: icon: one Codex generation (`level_generation/ui/map_entrance_marker_20261127/gen.py`, raw/door_v1.png),
  keyed, 24x24 x2 `map-entrance.png` and lit `map-entrance-hover.png` in its install/icons_x2. Hesper source:
  `world/world.yml` gains the `map_entrances` contribution, `world/data_tables/map_entrances.txt` written; build.py
  regenerates it after outdoor map installs and checks it with --check. Private test root `output/hesper_hive/MK/root`
  (make_root.sh) until the install. Scenario `tests/mk_entrance_markers.yml`.
- Other worlds: `tools/map_entrances.py --world mm7` finds 48 doors, `--world xeen` 69 (not installed; opt-in later is
  one run plus one world.yml line).
- 22:05 build (build-hesper, lane build lock); the script aborted on the unit-test link (tests/CMakeLists lacked the two
  new game sources, fixed) before restoring the shared binary: restored at 22:16:19; SP's own build relinked it at 22:16
  and again by 22:29 with the tree, so the shared binary carries MK's code (inert without the data).
- Checks: 11 MK unit cases pass; the full run's 4 failures are other lanes' (first in SP/run/unit.log 22:21, the
  ScriptedMapRegression one in IL/logs/unit.log 19:59). `tests/mk_entrance_markers.yml` passes 25/25 on the MK root
  (hidden, walk, known, walk away, save, new game hidden, load known). Captures 1280x720 and 1920x1080 in
  `output/hesper_hive/MK/captures`, review page `output/hesper_hive/MK/review/index.html`.
- 22:40 orchestrator: build.py --check called the table "nothing writes". Now `world/tools/build_world.py`
  (`build_map_entrances`) writes it, through tools/map_entrances.py's functions; build.py reruns build_world after outdoor
  map installs. `build.py --check`: only "would copy" for MK's two files until the install (shields.yml differs: not MK).
- Icon source and art: `level_generation/ui/map_entrance_marker_20261127/` (README, gen.py, raw, finished, install).
- 23:13:54 installed (data only, world_install.lock, `output/hesper_hive/MK/install_shared.sh`): the two glyphs in
  assets_dev/engine/icons_x2, Hesper world.yml + data_tables/map_entrances.txt (+ .package_files). Before it: release
  16/16, MM7/Xeen parity 24/27 identical (the 3 known Xeen inn drift), Hesper suite 67/74 on the MK root (the 7
  failures are the same as SP's and BT's suites at 23:13: shields damage_actor, indoor movement, chest; none in MK).
  After it: mk_entrance_markers passes 25/25 on the shared root with the shared binary; build.py --check clean for MK.
