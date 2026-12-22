# The example's own art

Each piece is a script that reads the game's shipped art and writes the mod's version of it, so the art rebuilds from
here. Most routes below recolour existing art. The one modelled piece, the ruined arch, is built from boxes in
Blender by `make_arch.py` and textured with the game's own dungeon stones; it carries its own collision mesh (a
walkable decoration). The music and the two ambient clips are synthesised from nothing by `make_audio.py`, and the
loading picture is framed from a capture of the isle in the game. The one generated piece, Ysolde's
portrait frames, has its own route in `examples/mods/bloodmoon_isle/source/portraits/` of the OpenYAMM repository
(README.md there: Codex image generation over the game's `7pc07` frames; it runs inside that repository and is not
copied to the demo repository). Copy a script to reuse or tweak
shipped art the same way ([MONSTERS.md](../../../../docs/modding/MONSTERS.md) and
[TEXTURES_AND_PROPS.md](../../../../docs/modding/TEXTURES_AND_PROPS.md) describe the routes).

```
bash examples/mods/bloodmoon_isle/source/build.sh
```

`build.sh` runs the makers below, cooks the four models into `mods/bloodmoon_isle/assets/models/` with
`tools/install_model.py --mod` and writes the blade's ground bounds with `tools/item_model_shapes.py --mod`. It needs
python3 with NumPy, SciPy and Pillow, ffmpeg, Blender 5.x (`blender` on PATH, or `BLENDER=<path>`) and the core's
model texture cooker built. With the sources unchanged it writes the same files again.

| Script | Starts from | Makes | Used by |
|---|---|---|---|
| `make_ghoul.py` | `assets_source/worlds/mm7/models/mm7_m470.glb`, the MM7 Ghoul | `bloodmoon_ghoul.glb`, the same model and clips with three crimson tiers (`bloodmoon_a`, `bloodmoon_b`, `bloodmoon_c`) | `models/actors.yml`, monsters 20401-20403 |
| `make_blade.py` | `engine/icons_x2/item001.png` and `engine/world_items/models/item_item001.glb`, the Iron Longsword | `assets/icons_x2/bloodmoon_isle_moonsilver.png` and `bloodmoon_isle_moonsilver.glb`: pale silver-blue blade and fittings, crimson grip, a crimson gem in the pommel | item 14001 (`picture`), `world_items/items.yml` |
| `make_altar.py` | `assets_source/engine/models/mm7_deco_dec64.glb`, an MM7 magic pedestal (a pearl orb on a golden column) | `bloodmoon_isle_moon_altar.glb`: blackened iron column, blood-red glowing orb | decoration 5001, `models/decorations.yml`, `models/indoor_decorations.yml` |
| `make_sound.sh` | `assets_dev/engine/audio/goulaware.wav`, the ghoul's cry | `assets/audio/bloodmoon_isle_ghoul_howl.wav`: a fifth lower, with an echo tail | sound 38001, the Ghouls' `aware_sound` (played while they idle) |
| `make_surfaces.py` | Original patterns drawn with NumPy and SciPy | `assets/textures_x4/bloo_tile.png` (512 × 512), `bloo_rain.png` and `bloo_ash.png` (256 × 256 each) | The Red Lantern roof and the two seals in the Court. Run `pack.sh` after changing a master to cook both platform tiers. |
| `make_audio.py` | nothing: NumPy and SciPy synthesis, seed 7001 (own work) | `assets/music/bloodmoon_isle_moonrise.mp3` (70 s in D minor: drone, pad over Dm - Bb - Gm - A, an FM bell melody, a convolution hall; ffmpeg libmp3lame 128 kbit/s); `assets/audio/bloodmoon_isle_surf.wav` (two waves in a 12 s loop: filtered noise swells, breaks and draw-backs); `assets/audio/bloodmoon_isle_moon_hum.wav` (a 6 s loop: 55 Hz and harmonics beating at 0.5 Hz over filtered air) | music 100011 (`tables/music.yml`, the isle's `map_stats` music); sounds 38002 and 38003: the isle's four shore sounds (`studio/isle/sketch.yml`), the ossuary's hum (`studio/house/objects.yml`), the altar's hum on Evenmorn (`maps/out09.yml`, `ambient_sound`) |
| `make_loading.py` | `loading/isle_capture.jpg`: an engine screenshot of the isle's shrine at dusk (HUD off, 1920 x 1440, a screenshot tour of the mod) | `assets/icons_x2/bloodmoon_isle_loading.png`: cropped to 4:3, graded to the Blood Moon's red, vignetted, framed, with a dark band and a slot where the game draws its loading bar | `tables/loading_pictures.yml` (both maps); `tools/cook_mod.py` cooks it |
| `make_ending.py` | `loading/isle_capture.jpg` and `assets/audio/bloodmoon_isle_moon_hum.wav` | `assets/endings/pact.png`: light paper with the isle in brown ink and a dark disc under the game's seal; `assets/videos/pact.ogv`: six seconds in which the red leaves the picture (960 x 540, Theora and Vorbis, ffmpeg) | `mod.yml` `endings`, `scripts/evenmorn.lua` |
| `make_arch.py` (Blender: `blender --background --factory-startup --python-exit-code 1 --python make_arch.py -- <out.glb>`) | nothing but boxes, in the game's MM7 dungeon stones: `assets_source/worlds/mm7/textures_x4/twb2.png` (the House of the Blood Moon's walls) and `tfb05.png` (its floor slabs) | `bloodmoon_isle_ruined_arch.glb`: a threshold slab 24 high, a whole west pillar under half a lintel, a broken east pillar and the fallen piece; its collision mesh is the objects named `collision_*` (closed boxes: the slab, both pillars, the fallen stone), which the cook moves into the model's `openyamm_collision` extra | decoration 5002, `models/decorations.yml` (`collision: mesh`), `maps/out09.yml` (`ruined_arch`) |

`glb.py` holds the shared helpers: reading and writing a GLB's images, the colour conversions and `tone_colors`.

## The Ghoul's tiers

The game colours a model's tiers in its shader: one shared base texture, a region mask (up to three regions in the
R, G and B channels) and, per tier and region, a ramp of 16 colours indexed by the texel's brightness. `make_ghoul.py`
keeps the shipped Ghoul's base textures, builds the mask from them (R: hair and eyes, G: skin, B: the leather
overalls), measures each region's brightness range on the LOD0 atlas and writes a ramp per tier and region into each
material's `extras` (`openyamm_region_mask`, `openyamm_region_ramps`), then renames the variants. Change a tier's
look by editing `TIERS` at the top of the script: a dark and a light colour and a brightness gain per region.

- A, the Blood Moon Ghast: red hair, pale skin, crimson leather.
- B, the Blood Moon Ghoul: near-black hair, grey-violet skin, dark wine leather.
- C, the Blood Moon Revenant: bright red hair, flushed skin, bright crimson leather.

## The blade's icon

The icon is the Iron Longsword's, recoloured by parts found from its outline: the blade (smoothed along its length to
read as polished), the guard and pommel, and the grip between them; a small gem is painted into the pommel's hollow.
It keeps the longsword's size, so `equip_x` and `equip_y` in `tables/items.yml` stay the same.
