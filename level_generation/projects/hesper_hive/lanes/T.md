# Lane T: textures, terrain, sky, UI art

Owns: `art/` (textures, terrain, sky, UI art), `art/tools/*`. Publishes `art/textures/INDEX.md`, `art/terrain/INDEX.md`,
`art/sky/INDEX.md`, `art/ui/INDEX.md` (lanes O, D, E, W read those).

## Tools (all in `art/tools/`)

| Script | Does |
| --- | --- |
| `hh_tex.py` | face textures: xtex.py (`level_generation/textures_xeen`) on `art/textures/specs.yml`, Codex via `codex_slot.sh`; `gen`, `finish` (tiles: finish → `gen --pass seam` → finish), `height` (Codex depth pass), `mat` (height + rule classes → `art/textures/source`), `install --root R` (colour x4/x2 + surface cook), `sheet` |
| `hh_terrain.py` | `derive` (hh_ember_crust), `write` (terrain world.yml + library fragment), `cook`, `preview` |
| `hh_sky.py` | `rings` (Codex), `prepare`, `write` (sky.yml), `cook` |
| `hh_ui.py` | `gen`, `finish` (loading screens, planet icons), `flakes` |
| `hh_testview.py` | overlay of hh_* textures under MM6 Hive/sci-fi names + engine-screenshot tour (look only) |

Gotcha: never run two `hh_tex.py gen` at once (both save state.json; the later save drops the other's `seam_raw`).

## 2026-11-24

Twenty-three native face keys are installed with height and class maps. They include the glowing Ward beam,
the interlocking teeth on the kennel door, the Derelict's fitted pressure hatch and a two-way blend between
the original flesh and Ancient alloy. The armoury lamp uses the actual plate beneath the casting. Decoding the
colour, normal and material maps confirmed that the graft and the lamp match their neighbouring tiles at every
sampled edge. [Material joins](../art/textures/INDEX.md#how-the-joints-are-mapped)

Cinder Reach uses seven terrain layers. The Lantern portrait, consumable
and three relic icons have original artwork. The five sky presets, a Cinder night sky and a matched Crown eclipse
and Cinder sun are in `output/hesper_hive/T/sky-compare.jpg` and `eclipse-pair.jpg`. Native close-ups of the hive
and Ancient ship materials are in `surfaces-review.jpg` in that directory.

## Previous checkpoint (2026-11-23)

- **Face textures**: 20 `hh_*` (list and uses in `art/textures/INDEX.md`), x4 masters in `art/textures/finished/`,
  seam-passed tiles (2x2 repeats look seamless in `sheets/family.png`), toned to the MM6 Hive's brightness. Height
  maps (Codex depth pass; horn from brightness) and rule class maps in `art/textures/source/worlds/hesper/`. Cooked
  (BC7 x4, x2 PNG, surface `_n/_d`, `glow_hesper.txt`: lava crust, ember grate, alloy light, alloy trim) in
  `art/textures/work/stage/worlds/hesper/`. Looked at as images only, **never in game**.
- **Terrain**: `art/terrain/world.yml` (MM8 tiles → 7 Hesper grounds), `library_hesper.yml`, cooked layers in
  `art/terrain/work/cooked/`, derived `hh_ember_crust` source in `art/terrain/work/src/`; swatches looked at
  (`work/swatches.png`). Not in game (needs O's painted hh_cinder).
- **Sky**: `art/sky/sky.yml` (5 presets, aliases only), 5 Codex rings prepared and cooked
  (`art/sky/work/cooked/engine/rendering/sky/`); ring strips looked at. Presets **never loaded by the engine** yet
  (the loader rejects unknown keys: check the run log for `kind=sky_presets` at the first run).
- **UI**: 3 loading screens (1280x960), 3 planet icons (256 px RGBA, E's name `hh_web_planet_hesper`), flake sheet,
  in `art/ui/install/icons_x2/`; looked at.
- All four INDEX.md written. Decisions H-16..H-18. Spending: no Meshy, no ElevenLabs; Codex images only (~70 calls).

## In flight

None. Two test runs were queued on the heavy slots and cancelled before they started (no game ran):
- textures: `python3 art/tools/hh_testview.py tour hive` (overlay already built at `output/hesper_hive/T/overlay`;
  `tour scifi` for the Derelict textures);
- sky: `output/hesper_hive/T/sky_run.sh` (W's root + `output/hesper_hive/T/overlay_sky`, MM8 out04, console
  `sky preset hh_cinder` / `hh_cinder_cleansed`, tours `sky_*.yml`, captures `sky_<preset>/`).

## Next

1. Run the two queued checks above and look at every capture (fix sky.yml if the loader warns).
2. Install into W's root (W's choice: `hh_tex.py install --root output/hesper_hive/root` or W copies; see Requests).
3. Terrain in game on O's painted hh_cinder (`terrain_materials.py weights --world hesper --map hh_cinder.odm
   --assets <root>`, then `check`), the presets on it, textures on D's maps.
4. `hh_door_jaw` v2 if D wants a clearer jaw; Hesper-coloured lava liquid (optional); creep/brim/crown art polish
   when their regions are built.

## Requests

- **W**: install the art (each INDEX "Install" section): textures (`hh_tex.py install --root` or copy
  `art/textures/work/stage/worlds/hesper/*`), terrain `art/terrain/world.yml` → `worlds/hesper/terrain_materials/`,
  merge `art/terrain/library_hesper.yml` into the root's `engine/terrain_materials/library.yml` and copy
  `art/terrain/work/cooked/engine/terrain_materials/*` (needs a private engine/terrain_materials in the root, as the
  engine is linked), sky `art/sky/sky.yml` → `worlds/hesper/rendering/sky/`, rings → root `engine/rendering/sky/`
  (private folder) unless E adds a world lookup, `art/ui/install/icons_x2/*` → `worlds/hesper/icons_x2/`,
  world.yml `loadingScreens: [hh_load_cinder, hh_load_hive, hh_load_derelict]`.
- **E**: (1) sky textures from `worlds/<id>/rendering/sky/` as well as engine (else W's private folder); (2) an
  eclipse preset key for `hh_crown` (opaque black sun disc over its glow); (3) optional `cleared_icon` and a signal
  icon in web_of_worlds (`hh_web_planet_hesper_cleansed`, `hh_web_planet_locked`); (4) world terrain-library
  additions (like world sky files) would remove the private engine/terrain_materials folder.
- **O**: paint Cinder Reach with the MM8 tiles in `art/terrain/INDEX.md`; scene `sky_texture: hh_cinder`.

## Log

- 2026-11-23: textures v1 (girder and trim v2: v1 painted the band on a third of the canvas); horn height from its
  brightness (the depth pass came back reframed). Terrain crust: Lava005 (old slag_molten) read as flowing lava, so
  hh_ember_crust is derived from mud_cracked's crack network.
