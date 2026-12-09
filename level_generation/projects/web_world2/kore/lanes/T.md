# Lane T: Kore's look (textures, terrain, skies, pictures)

`kore/` is `level_generation/projects/web_world2/kore/`; `hesper/` is `level_generation/projects/hesper_hive/`. The
full lists are in [`T_INVENTORY.md`](T_INVENTORY.md), called the inventory below.

## 1. Mission

You make Kore look like its concept paintings and deliver every image that is not a model. First you lock the look:
one page of direction, target ranges measured from the paintings, and paint-overs (a game capture repainted by Codex
with its geometry kept, which the map lanes then build to). Then you deliver textures, grounds, plants, skies,
weather looks and pictures under names promised on your first day, and at every gate you judge each map beside its
painting.

## 2. Read first

1. `kore/PLAN.md` sections 5 (the rules, not repeated here), 7, 8 and 10; `AGENTS.md` and `CLAUDE.md` at the
   repository root; `kore/BASELINE.md`, `kore/DECISIONS.md` (K-2, K-15, K-16, K-25, K-31).
2. The look: `kore/views/README.md` first (the intended views, K-34: the painting for every review camera of every
   map, drawn from the baseline), then `kore/art/STYLE.md`, `kore/art/make_briefs.py`, the concept paintings in
   `kore/site/art/`, and `kore/kore_data.py`
   (`SENSES`, `PALETTE`, `DO`, `DONT`, `SKIES`, `AFTER`, `TILESETS`, `CHART_STATES`).
3. The baseline: `kore/baseline/world/outdoor.md` (landmarks, held time, sky, weather, mist, vegetation, budget) and
   `outdoor.yml`; `dungeons.yml` (`tiles`, `needs`); `breakables.yml` (`rules.fault_tag`, `rules.tells`);
   `environment.yml` (coolant, honey); `ENGINE_WORK.md` W-1, W-2, W-4; `SLICE_0.md`; `kore/baseline/systems/items.yml`,
   `cradles.md` 3.5, `progression.md` 6, `BUILD_ORDER.md`.
4. Hesper: `hesper/CALIBRATION.md` whole; `hesper/lanes/T.md`, `V-T.md`, `K2.md`, `K5.md`, `KT.md`, `V-DL.md`;
   `hesper/art/textures/INDEX.md`, `terrain/INDEX.md`, `sky/INDEX.md`, `ui/INDEX.md`; the scripts in
   `hesper/art/tools/`.
5. The pipelines: `level_generation/textures_xeen/README.md`, `devdocs/SURFACE_MATERIALS_PLAN.md`,
   `devdocs/INDOOR_TRANSLUCENT_FACES.md`, `level_generation/terrain/materials/README.md`,
   `level_generation/terrain/MEADOW.md`, `GRASS_LOD.md`, `level_generation/lighting/SKY_RENDERING.md`,
   `WEATHER_PLAN.md`, `devdocs/INDOOR_OPEN_SKY.md`, `devdocs/agents/UI_DESIGN_BASELINE.md`,
   `devdocs/agents/ASSET_GENERATION.md`, `devdocs/agents/GAME_RUNS.md`.

## 3. What you own, and what you never touch

You own `kore/art/`: `STYLE.md`, `look/`, `textures/`, `terrain/`, `plants/`, `sky/`, `weather/`, `ui/`, `tools/`,
`liquids_kore.yml`, with an `INDEX.md` in each part that the other lanes read. You own `kore/lanes/T_STATE.md` and
`T_INVENTORY.md`.

The package is written by lane W's `kore/build.py` alone (rule 10). Each delivery of yours is an install tree laid out
like the package, in Hesper's places under `kore/art/`. You ask lane W for its row in
`kore/world/source/deliveries.yml` and name with it the terrain-library and texture-frame rows it needs; the build
adds those to the engine's files. Outside `kore/art/` you write two things (plan 10.10): finished face masters under
their native keys in `assets_source/worlds/kore/textures_x4/`, and the sources of derived ground layers in
`assets_source/engine/terrain_materials/kr_*/`, where the terrain cook reads them. You never edit maps or their
generators (lanes O and D; mist is lane O's data, you only judge its colour), the `maps` sections of `sky.yml` and
`weather.yml` (lane W writes them from `outdoor.yml`), models or the textures painted on them (lanes P and C), C++ or
shaders (lane E), minimaps (lane O), the deck miniature's picture (lane P), Hesper's files (copy its tools, never edit
them), or the concept paintings and `kore_data.py`.

## 4. What you get from other lanes, and what they wait for from you

| You deliver | Who waits | What they use until it lands |
| --- | --- | --- |
| Face names by role, each with its tile module; then the faces | D, P | Flat placeholders under the final names (lane D's kit writes its own, never over yours) |
| The ground materials, from which lane O chooses each deck's eight layers (plan 10.12); the plant atlas | O | MM7's and MM8's sets under the same names, in lane O's staged root |
| Preset, theme and flake-look names, then their looks | O, D, W | The names exist from your first day as plain colour presets without textures |
| Fault tag art; textures for built structures | P | Flat placeholders |
| Icons and their masters, box pictures, discs, loading pages, certificate | W, P, E | The `like` row's icon; no picture on a box; crops of the concept paintings as loading pages |
| Paint-over targets, the ranges, gate sheets | O, D, P, the orchestrator | The concept painting of the place |

You get: ids, QBit 121060 and `world.yml` keys from lane W (`terrainTileset`, `surfaceGlowContent: true`,
`loadingScreens`, `mapLoadingScreens`, `completion`); W-1, S-4, M-2 and P11's fallback from lane E; a capture tour of
every round from lanes O and D (rule 13's cameras); accepted boss bodies from lane C. The paint-over tool and its
brief are yours; lanes D and P may run it on their own captures (lane D for two or three rooms a map, lane P on its
test field), and the result is a target once you accept it into `kore/art/look/`.

## 5. Work, wave by wave

Wave 0 is a table. In waves 1 to 5 an item's source is its inventory row, its result goes to its kind's delivery
place (section 6), and it is done when section 7 holds and it has been seen in its map at that wave's gate.

**Wave 0 (gate G0).**

| # | Task | Source | Result | Done when |
| --- | --- | --- | --- | --- |
| T0-1 | Kore's tools, copied from Hesper's and pointed at world `kore` | section 6 | `kore/art/tools/kr_*.py` | One tile goes from Codex to a game capture |
| T0-2 | Names, tile modules and placeholders, first day, before lane D's first dungeon (plan 10.10) | inventory A to D | the `INDEX.md` files (role, native key and module per face), placeholders (flat `PALETTE` colours with the key written on), a first `sky.yml`, `terrain/world.yml`, `weather/flakes.yml` | D and O say in their state files that they build against them |
| T0-3 | The look lock | `STYLE.md`, `kore_data.py`, the intended views (`views/README.md`) | `kore/art/look/LOOK.md`: direction, ranges per place measured from the intended views (inventory H), rules per set; `look_metrics.py` crops a capture to its middle 1350 by 900 (the views' 3:2 frame) and measures a view whole; first paint-overs | The orchestrator accepts it |
| T0-4 | Rime Alloy and Glasshouse sets with relief, gloss and glow | boards `t01`, `t02`; `dungeons.yml`; `tells` | deliveries, section 6 | Section 7; seen in `kr_p0.blv` |
| T0-5 | `kr_rind`, `kr_first_morning`, the built sky | `outdoor.md`; `SLICE_0.md` P7, P10, P11 | `kore/art/sky/` | P11 passes on `kr_p1.odm`, or you request its fallback from lane E |
| T0-6 | Plant atlas | `outdoor.md` "Vegetation"; W-4 | `kore/art/plants/` | Patches A and C of `kr_p1.odm` grow it |
| T0-7 | Fault tag art (K-25) | `breakables.yml` | `kore/art/ui/fault_tag/` for lane P's `kr_fault_tag` | It reads from room 4's door of `kr_p0.blv` and under a slab |
| T0-8 | The grounds `kr_p1.odm` uses | `SLICE_0.md` | `kore/art/terrain/` | `terrain_materials.py check` passes |
| T0-9 | Chart discs, `kr_box_cradle`, `npc6101.png` | inventory F, G | `kore/art/ui/install/icons_x2/` | Lane E's chart and choice box show them |
| T0-10 | First versions of all 47 icons | inventory E | the same place; masters in `kore/art/ui/finished/` | Each sits at game size beside its `like` icon; lane P binds all 47 in wave 1 |

**Wave 1 (G1).** Paint-overs for the Rind, D01, D02, D04 and Firstleaf's west third, and the G1 sheets. Firstleaf's
ground materials, those of its west third first; the Rind's ice, crust and plate. `kr_petals`. The other ten box
pictures. Textures lane P asks for: hull wall panel and rib, hedge leaves, glass panes, and the Fall's broken sky
panel and snow column (plan 10.11; placeholders in wave 0 for P11). Four loading pages (the Rind, the Rime Alloy
dungeons, Firstleaf, the Glasshouse).

**Wave 2 (G2).** Heartwood and Comb sets; the looks of honey and coolant; the rest of Firstleaf's grounds; D06's
petal shells for lane P; `kr_last_afternoon` and Lastleaf's materials, ready before wave 3 starts; two loading pages;
sheets. From now on, redo a relic's icon where lane C's accepted boss disagrees with it (inventory E).

**Wave 3 (G3).** Granary and Rot sets; `kr_ghalga` for the flooded D09; Lastleaf's grounds; `kr_leaves`; grain
tuned on the real field; three loading pages; sheets.

**Wave 4 (G4).** Sunworks set. The turned year: themes `kr_first_summer` and `kr_last_winter`, the night sky
`kr_night_ice` and the Skylight as the moon, the weather looks after QBit 121060 (lane O checks them on both decks).
The certificate. The plume and bullhorn icons, for lane P's relic models at the wave's end (inventory E). One
loading page, sheets.

**Wave 5 (G5).** What D07 and D11 still need. The paper-doll files for the worn Livery and four relics (plan 10.9;
inventory E; `level_generation/ui/hesper_paperdoll/README.md`, Hesper's lane KP). Final loading pages from accepted
captures. An audit: every name in an `INDEX.md` exists in the package, no placeholder is left, and look faults found
in the balance passes are fixed.

## 6. How

**The x4 surface playbook does not apply to new tile sets.** `level_generation/textures_x4/PLAYBOOK.md` and `tex.py`
repaint MM6 to MM8 faces from their native bitmaps: registration, traced checks and family prefill all need a
native. Kore's faces are new art. Use `level_generation/textures_xeen/xtex.py` as Hesper did, and take from the
playbook only its picture of a finished master and its tone rule (one linear gain: Codex returns art too bright).

**Codex** always runs through `level_generation/creatures/claude_shared/codex_slot.sh`; `make_briefs.py --cmd
<batch>` prints a working command. Every brief starts from `kore/art/STYLE.md`. The first style sheet
(`level_generation/projects/web_world2/proposals/garden/art/STYLE.md`: "bright, luminous, high-key", a pastel
palette, "thick with wildflowers") gave candy posters. The one that worked names a medium (matte gouache and oil),
restrained natural colour with one or two accents, the eerie mood, and a list of what the image must not be.

**Tools to make in T0-1** (none exist for Kore): `kr_tex.py`, `kr_faces.py`, `kr_terrain.py`, `kr_sky.py`, `kr_ui.py`
and `kr_testview.py` from `hesper/art/tools/hh_*.py`; `look_metrics.py` from `hesper/tools/look_metrics.py` (its
targets and its test for "is a painting" are Hesper's; lane O's and D's sheets call yours); `kr_paintover.py` from
`hesper/maps/vharakesh/landmarks/tools/paintover.py`. Point every cook at
`output/kore/bin/openyamm_model_texture_cook` (Hesper's tools name `build/game/`). You may check a delivery in your
own stage (`kr_tex.py install --root output/kore/T/stage`); what the game loads comes from `build.py`. Scratch goes to
`output/kore/T/`, review sheets to `output/kore/review/T/`.

In the last column, paths that start with `art/` are under `kore/`.

| Kind | Made | Checked | Delivered; lane W installs |
| --- | --- | --- | --- |
| Paint-over, gate sheet | `kr_paintover.py <shot> <capture>`; `look_metrics.py --sheet` | Geometry unchanged; painting, paint-over and capture side by side | `art/look/` |
| Face texture | `kr_tex.py gen`, `finish`, then for tiles `gen --pass seam`, `finish` | `check` and a 3 by 3 repeat; tone against the board; in game | `kr_tex.py install`, `kr_faces.py`: `art/textures/work/runtime/worlds/kore/` (`textures_x4`, `textures_x2`); masters to `assets_source` (section 3) |
| Relief, gloss, glow | `kr_tex.py height` (a Codex depth pass), `mat` (classes of `tools/cook/surface_materials.yml` by rules in `specs.yml`) | The class sheet; glow seen with the Surface materials setting off | the same place: `surface_materials_x4/`, `glow_kore.txt` |
| Terrain material | Stock rows tinted, or `kr_terrain.py derive` from a face master; `write`, `cook`, `preview` | Swatches; 3 by 3; `tools/terrain_materials.py check --world kore` | `art/terrain/world.yml` (tile rules from lane O's choice), `library_kore.yml`, cooked layers |
| Plant atlas | Codex sheets on magenta, cut as `level_generation/terrain/meadow/process_art.py` does | Short mats within a tenth of their ground's colour (`MEADOW.md`) | `art/plants/`: `kr_plants.png`, `families_v2.yml`, `plants.yml` |
| Sky | `kr_sky.py rings`, `prepare`, `write`, `cook` | The run log has no `kind=sky_presets` warning; console `sky preset <name>` on a stock map; the lamp where the bake's shadows say | `art/sky/sky.yml` (aliases, presets, themes), cooked textures |
| Weather look | A `flakes` row (colour, fall speed, size, alpha, sway) | Console `weather ash medium` | `art/weather/flakes.yml`, merged into Kore's `weather.yml` |
| Liquid look | A row as in `hesper/art/liquids_hesper.yml` | In game | `art/liquids_kore.yml` |
| Icon | One Codex image with the `like` row's icon as pose reference (`hesper/art/tools/hh_kreegan_loot_art.py`), cut into that icon's canvas, since a weapon's or shield's icon is also drawn in the hand | A sheet at game size beside the `like` icon | `art/ui/install/icons_x2/`, lowercase, 0644 |
| Box picture, disc, loading page, certificate | `kr_ui.py gen`, `finish`, `frame` | Size; the lower fifth of a page calm; the bar's frame painted in | `art/ui/install/icons_x2/` |

Before lane D's first map of a set exists, `kr_testview.py` shows the set in a stock dungeon (`tools/run_game.sh
--isolated <name> --binary output/kore/bin/openyamm --extra-mount <overlay>`; Rime Alloy on MM6's
`sci-fi.blv`).

**What went wrong before, one line each** (on Hesper unless said).

- The look failed first (a beige sky, a beach for ash, box rooms) and a second session had to write
  `CALIBRATION.md`: lock the look before the maps.
- Lane T's first textures and skies were "looked at as images only, never in game". Nothing is done until it is
  seen in the game.
- The sky loader rejects unknown keys and then disables the whole file with one warning: read the log at the first
  run.
- Never run two `gen` at once on one project: both save `state.json`.
- Tiles failed at the repeat (`hh_obsidian_gilt`, trims rolled by half, a seam at every terrain repeat): make 3 by
  3 sheets of colour, relief and classes for every tile, and resize terrain layers with wrap.
- One busy texture over a whole room read as noise: paint a calm variant of each set's main wall (K5).
- Stock ground rows glinted "wet" under a low sun: set `specular` and `wet_sheen` per row (V-T).
- A liquid change makes every bake that reads it stale: settle liquid looks before lane D bakes.
- The user wanted the gate in the game to match its loading page: paint final pages over accepted captures (PG).
- Worn pieces without doll files drew their whole icon over the character (KP).
- Glass, glow and see-through faces went wrong on MM6 and Xeen: the rules are under inventory A.

**Kore's own risks.** The seam layer tiles, so it holds only the grid: the lamp's rail goes in the horizon ring, and
the broken panel above the Fall is lane P's structure (plan 10.11). Plants that two land sets a deck cannot carry
are a decider's question (plan 10.12), not yours to work round.

## 7. Checks before you say done

- Its sheet (rule 13) exists and you have read it: seen in the game, not only as an image.
- `look_metrics.py`: the frame is inside its place's ranges. The ranges are a floor, not the goal, and are never met
  with fog.
- Tiles: 3 by 3 sheets. Pictures: painted at their face's proportions.
- Glow, glass and translucent faces behave as the inventory says, indoors and outdoors.
- `terrain_materials.py check --world kore` passes on every map that uses your materials.
- The lamp's `sun_direction` equals the bake's; the rib ring meets the wall top in the wall's colour at view
  distance 2.4.
- Icons and pictures have their sizes, lowercase names and no leftover placeholder.
- The part's `INDEX.md` is updated, and lane W has the delivery's row.

## 8. Budget and logging

No Meshy and no ElevenLabs: you add no rows to `SPENDING.md`. Codex images are unlimited (K-31), but the sixteen slots
are shared with every lane: run at most six at once, and after two failed returns change the brief instead of asking
again. Your only heavy jobs are game runs for test views, unless the orchestrator gives you a Blender bake. Keep
briefs, prompts and tools in `kore/art/`, never in `/tmp`; raw returns stay local (after adding large files, run
`python3 level_generation/update_gitignore.py`).

## 9. Your state file

`kore/lanes/T_STATE.md`, in the shape of rule 20. Yours also holds:

- **Done**: each delivery with a link to its `INDEX.md` row and its sheet.
- **In flight**: what is generating or waiting for a capture, and the command that resumes it.
- **Stand-ins**: every placeholder of yours another lane still builds with, every first-version icon, every loading
  page that is still a crop of a concept painting.
- The Codex call count of each wave.
