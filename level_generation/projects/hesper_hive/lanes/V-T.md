# Lane V-T: map-2 art (textures, terrain, sky, weather, loading screens, completion certificate)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md). Tools are slice 1's (lanes/T.md): `art/tools/hh_tex.py`,
`hh_faces.py`, `hh_terrain.py`, `hh_sky.py`, `hh_ui.py`, `hh_testview.py`; installs go through `python3 build.py`
(no maps) into `output/hesper_hive/root`. Work files and captures: `output/hesper_hive/V-T/`.

## State

2026-11-25: all five items made and installed in the root; in-game captures taken (sheets below). Waiting on lane
V-W (Ward III qbit, completion block) and an engine decision (weather switch, lightning colour).

## Done

1. **Terrain** (`art/terrain/INDEX.md`, "Map 2"): `sulphur` (hh_sulphur_crust), `glass_cliff` (hh_glass_cliff, map 2's
   slope layer), `hull_plates` (hh_hull_plates), from Codex face masters; `world.yml maps.hh_vharakesh.odm` maps
   `grastyl`/`grdrt*` to sulphur, `rctyl`/`rc*` to hull plates, slopes to glass. Dry ground: K9's gloss was library
   `specular` (no rain on Hesper, so wetness is 0 and `wet_sheen` alone does nothing): new rows `hh_ash_dry`
   (gravel_volcanic, 0.08), `hh_ashrock_dry` (rock_ground, 0.12), slag_crust 0.6 -> 0.25, `wet_sheen: 0` on every
   Hesper row. `build.py` now links a Hesper row's stock textures (small edit in `ensure_links`).
2. **Faces** (`art/textures/INDEX.md`, "Map 2"): 13 with relief/gloss/glow maps: hh_alovgwl, hh_alovgfl, hh_alwin,
   hh_hullbur, hh_sulphur, hh_glascl, hh_bonegld (hh_bonegilt), hh_obsgilt, hh_portal, hh_resinfl, hh_spirevn,
   hh_molten, hh_forgeir. `hh_tex.py` gained a `gold` class rule; `hh_testview.py --set map2`.
3. **Sky** (`art/sky/INDEX.md`, "Map 2"): `hh_vhar_storm`, `hh_crown_eclipse`, `hh_vhar_cleansed`, sun 46° az / 22°
   el (NE, over the Crown), eclipse via the existing `eclipse: true` key (no engine change). Map rule for
   hh_vharakesh.odm and hh_d10-d14.blv: storm, `when_qbit` 120071 -> eclipse, 120060 -> cleansed. Map 1's
   `hh_cinder_cleansed` now shares the cleansed look (more violet, stars, amber band; o06).
4. **Weather** (`world/rendering/weather/weather.yml`): `hh_vharakesh.odm: {always: ash, peak: 0.35, ash_look:
   hh_ash_storm, dry_lightning: 100}` (flash + thunder every day, no rain, thinner ash with a far haze).
5. **Loading screens** (`art/ui/INDEX.md`): hh_load_vharakesh, _forge (D08), _roost (D09), _spire (D10), _crown
   (D11, D12), _brood (D13, D14), in `world/world.yml mapLoadingScreens`.
6. **Certificate** (H-79): `art/ui/certificate/` (brief, Codex run, candidates), installed `hhwinbg` (1280x960);
   `certificate/completion_block.yml` for V-W.

7. **Tiling** (the user's requirement via the orchestrator): 3x3 sheets of colour, relief and class/normal maps per
   family and special pieces set into their walls, `output/hesper_hive/V-T/tiling/`. Redone: `hh_obsidian_gilt`
   (drawn lattice, `hh_tex.py gilt`), `hh_alloy_window` (unrolled, `hh_tex.py band`), the terrain derive (wrap-aware
   resize; fixes slice 1's ember crust seam too). The Gate Mesa's last "wet" streak was hh_ember_crust's specular
   0.4 under the fire bowls: now 0.12.

Sheets: `output/hesper_hive/V-T/sky-final.jpg`, `terrain-final.jpg`, `faces-final.jpg`, `tiling/*.jpg`.

## Next

- Kreegfall picks up the dry ash rows at its next weights run (`build.py --maps kreegfall`, its materials.py).
- Map 2 terrain in game on V-O's painted map (`terrain_materials.py weights --world hesper --map hh_vharakesh.odm`).
- Optional: an animated `hh_portal` (frames in the root's private texture_frame_data.txt).

## Follow-ups (orchestrator, 2026-11-25 evening)

- Eclipse brought to s2's crimson (variants `output/hesper_hive/V-T/ecl1-sheet.jpg`, final `ecl-final.jpg`); installed.
- `lightning_color` deferred by the orchestrator (stock flash and thunder; V-O's circles give the bolts).
- H-84 is in (V-W, build-hesper 21:15); V-W wrote the entries below into weather.yml, checked identical to the draft.
- Kreegfall's weights rewritten under its map lock (`maps/kreegfall/tools/materials.py`, slot 4; no other lane
  building it, KT works on BLVs): `hh_kreegfall.yml` changed only ash -> `hh_ash_dry`, ash_basalt -> `hh_ashrock_dry`.

- V-L's request: `hh_ivory` (smooth ivory for long ribs and tusks), installed, key given in lanes/V-L.md;
  3x3 check `output/hesper_hive/V-T/tiling/tiling-ivory.jpg`. Codex only, no heavy slot.

- Crown Shield texture (orchestrator): V-L had already made `hh_shield` inside their dome/curtain GLBs (installed
  21:45-22:00, not a face texture). V-T reworked the picture (`art/textures/crown_shield/make_shield.py`: nodes,
  vein shimmer, exact wrap; same name, size, alpha range); V-L re-exports the GLBs; V-O told it is not blocked.

- D10 (V-D1): `hh_coil_trim` (key `hh_coiltr`, green-white energy band in alloy rails) installed; slice 1's
  `hh_alloy_trim` unrolled (its strip had been split along the edges). Storm Crown sky: a map or room can name its
  sky (INDOOR_OPEN_SKY.md: scene `sky: {preset}`; and the sky.yml map rule's theme pins a preset over the scene's
  `sky_texture`), so no engine work: `hh_vhar_storm_indoor` (the storm's sky colours x0.4, ash ceiling layer at
  0.6, eclipse glow kept) for `hh_d10`-`hh_d14.blv` through the map rule (eclipse and cleansed unchanged).
  Measured at D10's crown (`output/hesper_hive/V-T/d10-ab.jpg`, before | after, same root otherwise): upper 40 % of
  the frame 33.2 -> 24.9 looking up, 57.5 -> 49.7 at the painting camera; whole frame 47.8 -> 42.9. The rest of
  the gap to d10_d's 23 is the room, not the sky: the pale bone cage and the bright pink pedestal fill the view.

- Demon Gate vortex (orchestrator): `hh_portal` redrawn green (procedural, `hh_tex.py vortex`) and animated, 16
  frames through the texture-frame table (build.py appends `art/texture_frames_hesper.txt` to the root's private
  engine table, after the stock rows; assets_dev untouched). Faces, not GLB, so frames rather than uv_scroll.
  Seen turning in D11. V-L, V-O, V-D1 told.

## Weather stages (H-84, in)

The orchestrator's ruling: `weather.yml` maps get an opt-in `until_qbit: <id>` with an optional `then:` (the weather
once the bit is set), resolved at map load and on a QBit change. V-W builds it and says when the syntax is in; until
then the installed file keeps the plain entries (the loader rejects unknown keys, so writing them early would break
every Hesper map's weather). Entries to write then (`world/rendering/weather/weather.yml`):

```yaml
  hh_kreegfall.odm: {always: ash, peak: 0.6, ash_look: hh_ash, until_qbit: 120060}   # cleansed: no ash
  hh_cinder.odm: {always: ash, peak: 0.6, ash_look: hh_ash, until_qbit: 120060}
  hh_vharakesh.odm:
    always: ash
    peak: 0.35
    ash_look: hh_ash_storm
    dry_lightning: 100
    until_qbit: 120071            # Ward III: the storm ends with the sky's swap to hh_crown_eclipse
    then: {always: ash, peak: 0.2, ash_look: hh_ash_storm, until_qbit: 120060}   # eclipse: light ash, no lightning
```

(If `then` cannot carry its own `until_qbit`, the eclipse stage's ash simply stays until V-W's syntax allows the
second step; the lightning, the part that matters, ends at Ward III.)

## Requests

- **V-W**: (1) Ward III's qbit: the sky rule uses **120071** (beside ward2 120070); setting it swaps storm ->
  eclipse with no Lua sky call. Another number: change `WARD3_QBIT` in `art/tools/hh_sky.py`, run `write`.
  (2) End the Brood (120060) gives both maps' cleansed skies already. (3) Add `art/ui/certificate/completion_block.yml`
  to world.yml. (4) Weather: H-84 (`until_qbit`/`then`, V-W's engine side); tell V-T when it is in.
- **Engine (optional)**: `lightning_color: [r, g, b]` per map (default white) for the flash in
  `applyOutdoorWeatherLighting` and the sky's flash, for the paintings' green-white lightning. The engine draws no
  bolts (flash and thunder only); V-O's lightning circles carry the visible strikes.

## From V-O (look pass, 2026-11-26)

- **hh_vhar_storm warmed** (`art/tools/hh_sky.py`, the orchestrator's look pass; `hh_sky.py write` run): red-orange
  cloud bellies, an ember horizon, ambient without its blue (day ambient [1.0, 0.46, 0.30], was [0.86, 0.40, 0.78];
  zenith, horizon, fog, cloud colours warmed; old values in the comment). hh_crown_eclipse unchanged (it already reads
  crimson). The indoor storm (D10's open roof) follows it through INDOOR_STORM_SCALE.
- **Request:** the l10 painting's Demon Gate vortex is green; `hh_portal` is a fire vortex with a green core. A green
  variant (or the same picture graded green, animated if possible) would let the gate match d11/l10.
