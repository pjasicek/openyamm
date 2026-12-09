# Arcane guilds: buildings, textures, sites and teacher houses

The guild buildings and teacher houses of the tenth magic school, Arcane. Design and decisions:
[spellbook expansion study](../../../devdocs/plans/SPELLBOOK_EXPANSION_STUDY.md), section 4 (the school) and
section 9 (guilds, books, teachers). Not for release 3.12; built for a later release.

## Decisions (user, 2026-12-07)

| World | Guild buildings | Expert | Master | Grandmaster |
|---|---|---|---|---|
| MM6, Enroth | Free Haven (`outc2.odm`), New Sorpigal (`oute3.odm`) | 2 | one teacher for Master and Grandmaster | (same) |
| MM7, Antagarich | Harmondale (`7out02.odm`), the Bracada Desert (`7out06.odm`) | 2 | 1 | 1 |
| MM8, Jadame | Ravenshore (`out02.odm`) | 2 | 1 | 1 |
| MM9, Chedian | none | the elemental magic teachers teach Arcane too | (same) | (same) |

- A building style per world (the towns of MM6, MM7 and MM8 look different), modelled as BModels with textures by
  Codex image generation.
- MM6 teachers live in empty houses; the others where the survey finds room.

## Folders

- `survey/<world>/`: the site survey per world (`SURVEY.md`, `sites.yml`, `pictures/`): the towns' guild buildings
  and building kits, ranked guild sites, teacher houses, how existing teachers are housed (MM9's elemental teachers
  in `survey/mm8/`).
- `models/`, `textures/`, `maps/`, `build/`, `playtest/`, `review/`: the buildings, their textures, the map build
  scripts, its outputs, the isolated playtest root, captures.

## Route

1. **Survey** (done by world agents): sites, style, teacher houses.
2. **Model.** Each world's guild as a small BModel kit in Python (faces as polygons with a texture and texels per
   face, the door one event face), in the manner of MM6-8 buildings: 100-300 faces, a recessed door near
   128 x 256 units, the town's footprint and height. Rendered for review before any map work.
3. **Textures.** Codex image generation from the town's own wall, roof and trim bitmaps as references (style match),
   plus the guild's own pieces: an arcane door, a sign or emblem panel, window glass, a roof crest. Each texture ships
   as the native logical bitmap (`worlds/<w>/textures/<name>.bmp`, MM sizes: 128 or 256), the x2 PNG
   (`textures_x2/`) and the x4 master (the surface texture route,
   [textures_x4 playbook](../../textures_x4/PLAYBOOK.md): masters as the `x4` tier, x2 reduced from them).
   Names are new and at most 10 characters (native ODM limit).
4. **Map build** (the [MM6 ship replacements](../mm6_ship_replacements/README.md) route): append the new BModels
   to the pinned original ODM keeping every original record byte for byte, through the native writer
   (`game/outdoor/OutdoorMapData.cpp`); faces built with the plane, projection and texel rules of Map Studio's
   `OutdoorModelBuilder::addFace` (`openyamm-studio/core/OutdoorModel.cpp`); the door face clickable with a new
   event, and the scene's `interactive_faces` extended; the map Lua gains the event through an event-file overlay
   (generated Lua is never edited: AGENTS.md), `evt.EnterHouse(<new house>)`. Then terrain materials, the
   lighting re-bake with the map's own profile (`tools/lighting/stale_bakes.py`), an isolated playtest root
   (hard links, never edited in place), captures and a door scenario.
5. **Data** (with the spells, study section 9): the "Arcane Guild" house type, house rows, guildmasters, interior
   pictures, teacher NPCs and topics.

## Sites (survey picks; the placements as built are in the next section)

| Town | Map | Site | Centre (x, y) | Ground z | Door faces | Notes |
|---|---|---|---|---|---|---|
| New Sorpigal | `oute3.odm` | NS-A | (-6516, -4588) | 160-192 | north, onto the dirt square | 768 x 768 lot; runner-up NS-B (-12532, -4588) |
| Free Haven | `outc2.odm` | FH-A | (-256, 11616) | 256-320 | north | 1024 x 1024 lot; a peasant starts inside it (move its spawn); runner-up FH-B (7232, 7232) |
| Harmondale | `7out02.odm` | H1 | (-9700, 15950) | 384 | south | about 388 free to each neighbour |
| Bracada Desert | `7out06.odm` | B1 | (-5500, 13150) | 0 | north, main square | golems walk across; B2 before the School of Sorcery at z 1376 |
| Ravenshore | `out02.odm` | site 1 | (11664, -6036) | 64 at the street, 0 at the back | north, onto the main street | the plinth takes the fall; Deerhunter's House (spare Expert) across the street |

Details, rankings, pictures and the teacher houses: `survey/<world>/SURVEY.md` and `sites.yml`.

## Map build, playtest (`maps/`, 2026-12-08)

The guilds stand on all five town maps in an isolated playtest root; `assets_dev` is unchanged.

| Town | Placed at (x, y, z, yaw) | Terrain and scene changes |
|---|---|---|
| New Sorpigal | (-6330, -1007, 656), door south: beside the Elemental guild (the user's site, 2026-12-09) | none; tree 104 moved out of the hall to (-6650, -300); tree 80 (6tree01, before the door) removed by the overlay `assets_dev/worlds/mm6/maps/oute3_arcane.scene.yml` (user, 2026-12-09; no decoration shadows in the bake). The first install stood at NS-A (-6516, -4588, 176), door north, with dirt cell 51,71 and tree 82 moved; the rebuild from the pinned original dropped both |
| Free Haven | (-256, 11616, 256), door north; `mm6_guild` variant `freehaven` (2026-12-08, the town's own style) | a cobble spur from the east-west road to the porch (63,38 T, 63,39 straight, 63,40 end cap), like the Spirit guild's beside it; peasant 56 moved out to (-1100, 12500); the tour's front-left camera is placed by hand (the automatic one stands inside the house east of the site) |
| Harmondale | (-16620, 8150, 640), yaw 160: door to the north-north-east (the user's site, 2026-12-08) | none (open dirt plain west of the town) |
| the Bracada Desert | (-21477, 1306, 672), yaw 190: door to the north (the user's site, 2026-12-08) | none (flat mesa top); a ground item (sprite object 11) moved from under the plinth corner to (-22020, 1536) |

The first MM7 build used the survey sites H1 and B1 (table above); the user moved both. That placement, with its dirt
edits and moved actors, is kept in `build/placements_before_user_sites.yml`.
| Ravenshore | (11520, -6036, 64), door north | the site moved 144 west so the door lines up with a road column; a cobble spur from the main street (86,74 T, 86,75 end cap) |

- `maps/placements.yml`: the placements, road paths, dirt cells and moved actors or decorations.
- `maps/build_maps.py`: appends the guild and its sign to the installed map (original bytes kept: the native writer
  only supplies the new BModels' records, as in the ship builder), rewrites the listed tiles (a road cell's tile by
  its connections; dirt by the corners of the grass-dirt edge tiles), extends the scene's `interactive_faces`, writes
  `<map>_arcane.lua` (door 700: `evt.EnterHouse` of the entry's `house`, 1608-1612; sign 701: the hint), checks every
  original record, cooks the textures and rewrites the terrain weights. Output and receipts: `build/maps/`
  (`report.json`). The playtest root `playtest/assets_dev` hard-links assets_dev (changed files are replaced, the
  terrain-material folders are unlinked first because `terrain_materials.py` writes in place); `playtest/
  assets_source` hard-links the source art the bake reads; `playtest/sources` holds the guild textures' source tiers.
- `maps/bake_maps.sh`: each map's lighting with its own profile, through `tools/heavy.sh`. `maps/rebuild.sh <maps>`:
  build, tours, bake, shots and door checks in one go after a model change.
- `maps/make_tours.py`, `maps/run_tours.sh`: five HUD-off shots per map into `review/ingame/<map>/` (a map's
  `tour` entry in `placements.yml` places cameras by hand where the automatic ones land in a house: Ravenshore).
  `maps/gallery.py`: `review/ingame/gallery/` (JPEGs, `sheet.jpg`, `index.html`; published as the Artifact
  "Arcane guilds in game", slug 70e95ec1-3c62-4844-afd5-3466435df255). `maps/run_checks.py`: the door scenarios
  (all five pass: interact on the door triggers event 700).
- `maps/install.py`: installs the tested maps (ODM, scene, lighting, bake recipe, overlay, terrain materials, guild
  textures cooked into assets_dev); originals pinned in `source/originals/` (`maps/pin_originals.py`) so a rebuild
  after install never appends twice. Installed 2026-12-08 (`review/installation.json`; `tools/lighting/stale_bakes.py`
  0 stale). A rebuild needs a fresh playtest root after table changes in assets_dev (it is a hard-link snapshot):
  delete `playtest/assets_dev` first.
- Play one: `tools/run_game.sh --isolated arcane_test --world mm6 --map outc2.odm --assets
  level_generation/projects/arcane_guilds/playtest/assets_dev --seconds 0`.
- Plan views with tiles, BModels and the placed guild: `tools/site_view.py` (`review/sites/`); tile names by cell:
  `tools/tile_names.py`; decorations near a point: `tools/near_entities.py`.

## Models (`models/`)

Python modules (`build(door_event, sign_event, stand_in, ...)` returns the guild and its sign as `kit.Model`s),
authored at the origin with the door facing -y and the floor at z 0; `Model.placed(x, y, z, yaw)` puts them on a
site. Each guild is two BModels, as in the towns: the building (door face = enter event) and its sign (hint event).

| Module | Look | Size (with plinth and eaves) | Faces |
|---|---|---|---|
| `mm6_guild.py` | New Sorpigal's Elements guild language: red brick TH panels with the carved figure frieze (pilasters on the outer corners and beside the door, gables in the plain tiling brick `cbmxbrck`, same 13-unit course), porch with the stained-glass double door and the emblem in its gable, an octagonal tower with a violet slate spire, a post sign | 704 x 832, spire 896 | 57 + 6 |
| `mm6_guild.py`, `variant="freehaven"` | Free Haven's guild language (the Fire, Air, Earth and Spirit guilds beside it): a fieldstone hall in the town's `STR` set with a gabled porch, a 45-degree wooden shingle hip roof (`roof1`, no overhang) whose top is the violet slate `arc6roof` (as the Earth guild's roof ends in another material), violet leaded windows `arc6fhwin`, the green plank door `arc6fhdr` with violet panes, the emblem `arc6emb` in the porch gable and on a low board, a two-step dark stone platform (`gset05`, `gset07`, like the Fire guild's) and two granite obelisks (`bemob1`, like the Air guild's) | 896 x 896, apex 576 | 57 + 6 |
| `mm7_guild.py`, `variant="harmondale"` | Bracada wizard tower (the Water guild's `tower3E`): carved plank band over sandstone rubble, a 640 base with niche windows and a double star door, three tower storeys, dusty plum tile roof, a hanging eye sign on a post | 672 x 672, apex 1562 | 70 + 11 |
| `mm7_guild.py`, `variant="bracada"` | the same, 768 base and seven tower storeys, near the Water guild's height | 800 x 800, apex 2765 | 150 + 11 |
| `mm8_guild.py` | Ravenshore `t14` kit: two-storey rubble hall with timber corner posts and the thatch band, shingle gable roof, a round 12-sided rubble tower like Caori's Curios with a violet slate cone, star door, a sign board on the wall like Vexation's Hexes | 976 x 734, apex 1712 | 105 + 1 |

## Textures (`textures/`)

Edits of each town's own textures by Codex image generation (`CODEX_BRIEF.md`, `art.json`, `run_codex.sh`), merged by
`make_textures.py`: in box mode only the edited area changes and the original x4 master keeps every other pixel; tile
mode (roofs) uses the whole edit with its edges pulled together. Outputs per world: `x4/<name>.png`, `x2/<name>.png`,
`x1/<name>.bmp` (the original's logical size). Raw edits in `raw/`.

| Name | World | From | What |
|---|---|---|---|
| `arc6ctr` | mm6 | `thctr` | brick panel whose middle frieze figure is a hooded mage holding a violet star, star medallion above |
| `arc6win` | mm6 | `thctrw2` | twin lancet windows of violet leaded glass with small stars |
| `arc6door` | mm6 | `thlgdr` | double door with violet hexagon glass and a star in the fanlight |
| `arc6emb` | mm6 | `elemair` | the school's emblem: a violet four-pointed star in a ring on a scroll |
| `arc6roof` | mm6 | `roof` | violet-grey slate (the tower spire; the roof cap in Free Haven) |
| `arc6fhdr` | mm6 | `strdr2` | Free Haven's fieldstone doorway and green plank double door, a small violet leaded window in each leaf and a four-pointed iron star for the keyhole plate |
| `arc6fhwin` | mm6 | `strwin1` | Free Haven's fieldstone leaded window with violet, indigo and lilac glass and two pale stars |
| `arc7win` | mm7 | `hwr1bw` | niche of violet glass with a crystal and two candles |
| `arc7dorl`, `arc7dorr` | mm7 | `hwr1dl` | door leaf with a violet star window and a ringed knocker (right leaf mirrored) |
| `arc7sign` | mm7 | `sgfire` | the eye in a violet star (the hanging sign) |
| `arc7roof` | mm7 | `hwr1rf` | dusty plum glazed tiles in the Bracada tile layout |
| `arc8door` | mm8 | `t14c03` | arched plank door with a ringed star, two small stars and a violet porthole |
| `arc8win` | mm8 | `t14c01` | narrow arched violet leaded window in a dressed stone surround |
| `arc8sign` | mm8 | `sgspell` | open spellbook with a rising violet star |
| `arc8roof` | mm8 | `t14b05` | dark violet-grey slate shingles (the tower cone) |

## Tools (`tools/`)

- `kit.py`: faces, walls, fitted panels, projected surfaces, placement, faces-file and OBJ output.
- `review_model.py <world> [--variant=...] [--stand-in]`: builds a model, checks normals and texel ranges, writes
  `review/models/<label>/<label>_guild.obj`. Known false positives: eave soffits (down) and the inner sides of posts.
- `render_obj.py` (Blender) and `render_all.sh`: review renders into `review/models/<label>/textured/`.
- `append_bmodels.cpp` (compiled to the project's `build/append_bmodels`): appends faces-file models to an ODM through the native writer,
  keeping the original bytes; `--check` re-reads the result.
- `texture_sheet.py`, `grid_view.py`, `tile_preview.py`: reference sheets and roof repeat checks.

## Saves

Appending BModels changes each town's layout identity: a save's state of these five maps resets at the next entry
([Saved map states](../../../devdocs/SAVED_MAP_STATE_IDENTITY.md)). Release notes must say so.
