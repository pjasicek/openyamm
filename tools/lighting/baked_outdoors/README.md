# Native baked outdoor lighting

The ClassicOdm renderer loads version-3/4/5 `.lighting` sidecars. All 42 installed MM6/MM7/MM8 outdoor bakes
are version 5, retaining the original surface/sprite illumination and adding explicit model sun probes
and direct-only receiver pages for animated mesh shadows. Hesper's three outdoor bakes also have their lamps
beside them ([Lamps](#lamps-decoration-lights-beside-the-bake)). See [the binary contract](FORMAT.md).
This retains native geometry, textures, collision,
events and animated sprites. See [the implementation plan](../../../docs/local/BAKED_OUTDOOR_LIGHTING_IMPLEMENTATION.md)
and [validation status](STATUS.md) for completed checks and remaining acceptance work.

**Current focus: desktop New Sorpigal and Ravenshore.** Both installed bakes include the collinear-face fix
and the 315° sun with lighter shadows. The previously tested Android package predates these asset revisions.

## Rebuild

Run from the repository root. Requires Blender with Cycles and NumPy, and `/usr/bin/python3` with
PyYAML for reading authoritative scene metadata. Tested with Blender 5.2.2 LTS, CPU, 16 worker threads.
No Blender MCP connection, downloaded environment image or purchased assets are required.
Where that Python is elsewhere (MSYS2 on Windows), name it in the environment variable `OPENYAMM_PYTHON3`.

```sh
blender --background --factory-startup --python-exit-code 1 \
  --python tools/lighting/cycles_fixture.py -- /tmp/openyamm-lighting-fixture

blender --background --factory-startup --python-exit-code 1 \
  --python tools/lighting/bake_outdoor.py -- \
  --profile tools/lighting/baked_outdoors/profiles/mm6_oute3.yml \
  --output /tmp/openyamm-lighting-mm6

blender --background --factory-startup --python-exit-code 1 \
  --python tools/lighting/bake_outdoor.py -- \
  --profile tools/lighting/baked_outdoors/profiles/mm8_out02.yml \
  --output /tmp/openyamm-lighting-mm8

cp /tmp/openyamm-lighting-mm6/oute3.lighting /tmp/openyamm-lighting-mm6/oute3.bake.json assets_dev/worlds/mm6/maps/
cp /tmp/openyamm-lighting-mm8/out02.lighting /tmp/openyamm-lighting-mm8/out02.bake.json assets_dev/worlds/mm8/maps/
```

Install both files from the same successful bake. `--python-exit-code 1` is important: Blender otherwise
can exit successfully after a Python exception. Keep intermediate `.npy` files outside version control.
Profiles use JSON syntax, which is a YAML subset. Use `--samples 16` for drafts and `--preview-only`
for the four sun-direction renders. Production profiles use 64 samples, two diffuse bounces and seed 17.

The existing `android/repack_runtime_assets.sh` packages all map files, including `.lighting` and
`.bake.json`; there is no extension whitelist to change. Repacking replaces the normal runtime ZIPs.
Development play uses `assets_dev` directly and does not require repacking.

### Staged worlds (Hesper)

A world that lives in its own isolated asset root (the [Hesper stage](../../../level_generation/projects/hesper_stage/README.md))
bakes with `--assets <stage root>` and one `--sources <dir>` per extra source-art root beside `assets_source`. Its
faces may have no native BMP: they resolve to their `textures_x4` PNG masters at a quarter of the master's size in
texels (a native BMP of the same name wins), a decoration with only a `pending` placeholder sprite casts through its
3D model, and a world other than MM6 or MM7 reads MM8's terrain tile table (as the engine does). Without these
arguments the producer resolves exactly as before (checked against every installed MM bake's dependency list,
2026-10-22). Hesper's wrapper is `level_generation/projects/hesper_stage/bake.sh`; its bakes go to
`output/hesper_stage/bakes`, never `assets_dev`.

### Faces an event hides: land-shade states

Every BModel face that stands at load casts its shadow in the bake, as it always did. A face that an event of the
map's script hides later (`evt.SetFacetBit(<cog>, FacetBits.Invisible, 1)` in `<map>.lua` or its `<map>_mmmerge.lua`;
a cog held in a variable is not read) would leave that shadow on the land after it is gone: a struck tent's black
square, a burned fort's black pits. So the bake (D-241, 2026-12-01) also bakes the terrain page and the probes again
without each hide group and writes what changes into `<map>.landshade` beside `<map>.lighting`
([FORMAT.md](FORMAT.md#land-shade-states-maplandshade)); the game lays a group's state over the land while all its
faces are hidden.

- A hide group is the cogs one straight run of the script's statements hides together (`land_shade.hide_groups`:
  cogs hidden in exactly the same runs, only those whose faces stand at load). Faces hidden at load are not charted
  and never cast.
- Outdoor destructibles (the scene's `destructibles`, Kore W-9, docs/INDOOR_DESTRUCTIBLES.md "Outdoor maps") count
  as runs too: a breakable that is not `thin` hides every face of its models when it breaks, so the cogs of its
  standing faces are one run (`land_shade.destructible_runs`) and its shade leaves with it. Every such face needs a
  cog, and none of its cogs may lie on another model's faces (Map Studio's `destructible` gives each structure its
  own); else the bake stops and names it. A `thin` one (a pane, a hedge panel) is charted and lit but casts nothing:
  its faces bake from an object of their own that no other surface's rays see. At most four breakables may overlap
  in one cluster (below; Kore's plan 10.21). A map without destructibles bakes as before.
- A state's patch is the rectangle of terrain texels whose sun, sky or direct-sun light moves by more than 0.01 on
  average over 3 x 3 texels, within 8,192 units of the group's faces, and the probes over it that change
  (`land_shade.py`). Groups whose patches overlap bake every combination of their states (at most four groups in one
  cluster, else the bake stops and names them); the game never adds two states over one texel. A combined state's
  patch also takes the land that only the groups together shaded, up to the edge of another cluster's patches.
- Cost: one terrain and probe bake per state (D2's two forts, 2026-12-01: three states, about 30 s each); the file is
  a few MB. The game composes the terrain pages once per change (a fire, a finale), not per frame; a map without the
  file draws as before, and Map Studio shows the load state.
- The recipe records the groups (`land_shade_groups`; `tools/xeen/check_faces.py` reads them for `staged.shade`).
  The scripts stay out of the dependencies, so a script that hides a new cog needs a re-bake by hand. The base pages
  are the bytes a bake without states makes: MM6-MM8 and Hesper adopt the states at their next bake (out02: Escaton's
  Crystal keeps its shade until the end and loses it after), with no change before it.
- `bake_all_outdoors.py --install` and Hesper's `bake.py` install the file with the bake (and remove an old one when
  the new bake has none); `stale_bakes.py` lists a `.landshade` that lies over other lighting bytes.

### Lamps: decoration lights beside the bake

A map with hundreds of large decoration lights pays for them on every lit pixel while they are dynamic lights:
Hesper's outdoor maps place 220 to 380 lights of about 2,000 units of radius and ran at half New Sorpigal's frame
rate (2026-11-30). `bake_lamps.py` sums the lights of the decorations that never change into pages laid over the
bake's sun/sky pairs, in `<map>.lamps` beside `<map>.lighting` ([FORMAT.md](FORMAT.md#lamps-maplamps)). The terrain
and the buildings then take them from the lightmap; creatures and models still take them live.

- The baked light is the sum the shaders made of those lights, at the mean of their flicker: the ground keeps its
  look, without the flicker. Highlights and relief come from one stored direction per texel.
- It runs after the bake, with system Python, in seconds, and leaves the bake as it is:

  ```sh
  tools/lighting/bake_lamps.py --installed assets_dev/worlds/<world>/maps/<map>.lighting --output /tmp/lamps
  ```

  Install the `<map>.lamps` it writes beside the bake (a new file, then a rename). Hesper's wrapper does both:
  `level_generation/projects/hesper_hive/maps/bake.py --lamps-only kreegfall vharakesh cinder` (a full bake of an
  outdoor map there ends with it).
- The lights come from the game (`openyamm --headless-export-decoration-lights <map> <file>`), so the build given
  with `--game-binary` must have that export.
- Renew the lamps after baking the map again (they lie over that bake's pages), and after moving a lit decoration
  or changing its radius or colour in the decoration table. `stale_bakes.py` lists lamps older than their sources;
  until they are renewed the game logs the mismatch and runs the lamps as dynamic lights.
- A map's lamps file is a quarter of its bake at most (Vharakesh 25 MB, Kreegfall 5 MB, Cinder Reach 1 MB).
- `render baked_lamps off` in the console runs them as dynamic lights again, to compare.

## Authoring choices

### Batch bake MM6–MM8 outdoor maps

From the repository root:

```sh
python3 tools/lighting/bake_all_outdoors.py --output /tmp/openyamm-lightmaps-all --install
```

This enumerates the 42 current `.odm` files under `assets_dev/worlds/mm6`, `mm7` and `mm8` only.
It excludes BLV, MM9 and other worlds. Jobs run sequentially through the existing Blender producer.
Existing maintained map profiles are used where present; other maps inherit the New Sorpigal recipe
(315°/45°, sun energy 2.6, white sky energy 0.35, 64 samples). Runtime sky tint/strength and grading
remain settings, not extra factors applied during baking. One direction is a starting point for all
maps, not a separately reviewed sun direction for each map.

`--install` copies the lighting/recipe pair into the source map directory only after that map's bake
succeeds. Without it, all results remain under the output directory. Each map has its own world/map
folder with `profile.json`, `blender.log`, recipe, sidecar and the producer's reports/intermediates.
`batch-report.json` records successes and failures; a failed job does not stop later maps, and the
batch exits nonzero if any job fails. The producer's static-scene and encoding checks remain active.
Output must be outside `assets_dev` so a failed bake cannot overwrite an installed recipe prematurely.

Use `--dry-run` to list candidates without writing or baking, `--world mm6` to restrict the world,
or `--samples 16` for a draft. To retry only failures from a previous report:

```sh
python3 tools/lighting/bake_all_outdoors.py \
  --output /tmp/openyamm-lightmaps-retry \
  --retry-failed /tmp/openyamm-lightmaps-all/batch-report.json --install
```

Retries write `retry-report.json` and preserve the input report. To retry again, point `--retry-failed`
at that retry report and choose a new output directory. There is no implicit skip based on file
existence: without `--retry-failed`, every selected map is rebaked.

The first full user run produced 30 successes and 12 missing-material failures. The producer now
resolves native bitmap names through the same development-package order as the game: active world,
engine, then sorted other world packages, with case-insensitive texture names. This fixes cross-world
references such as MM6's `trim11_32` and MM7's `hhr1bwall`, without renaming textures or substituting
placeholder materials. The resolved file paths are recorded as bake dependencies. A material audit
found no unresolved face or terrain names in the 12 failed maps after this fix; full retry bake results
remain to be checked. Run focused tests with:

Versions 3 and 4 are supported runtime formats. To migrate installed legacy MM6–MM9 sidecars once, including a
linear-light 2048-to-1024 terrain conversion for paired bakes, run:

```sh
python3 tools/lighting/convert_lighting_v3.py
```

The converter updates paired bake recipes and their recorded dependency hashes. Newly generated files
already use version 3 and do not require this step.

```sh
python3 -m unittest discover -s tools/lighting -p 'test_bake*.py'
```

### Shared bake recipe

- Both maps use sun azimuth 315°, elevation 45°, angular size 2°. Both use sun energy 2.6 and white
  environment strength 0.35: more sky fill makes shadows lighter, while slightly less direct sun keeps
  exposed ground close to its previous brightness. Ravenshore now matches the New Sorpigal lighting profile.
  Azimuth goes from native +X toward +Y; +Z is up. The light rays point opposite the recorded sun vector.
  New Sorpigal was changed from 135° to 315° for the user's comparison of its prominent facades;
  elevation and source strengths were retained. The original four-direction previews selected 135°.
  Previews in `review/` precede the shoreline opacity fix;
  magenta shore regions in those previews are an exporter issue fixed in the installed bakes.
- Native positions are divided by 128 for Cycles. Native face fans and terrain diagonals are retained.
  Geometry is never subdivided. Scene face attributes and terrain lookup tables are applied.
- Buildings: 32 world units/texel, a 1024-pixel page limit, four-pixel chart borders and three-pixel dilation.
  A face's chart lies along its smallest bounding rectangle (`chart_basis` in `bake_geometry.py`), and a chart no
  texel centre falls inside grows until one does (`chart_size`): Cycles bakes only the texels whose centres lie on a
  face. Until 2026-12-17 charts lay along a face's longest fan edge, so thin faces at an angle to it (pin 100, a
  45° plinth strip in Mystical Mayhem; trims, ledges and roof edges on 30 of the 42 maps) had no texel inside and
  read black. Charts are packed largest-first into deterministic shelves and each page is cropped to its occupied width
  and height. Very large charts are reduced to fit. Terrain: one 1024² atlas over the full 127-cell domain
  (about 63.5 world units/texel). Every receiver bake sees the entire map's geometry. Version-3 page payloads
  use lossless repeated/literal RGBM texel spans.
- Original opaque geometry, including terrain casting onto terrain, casts shadows. Magenta building cutouts are transparent. Shore cutouts
  and animated water use a fixed, dark water material for bounce; no water animation is baked.
  Sprites, grass meshes, transient effects and local lights do not cast permanent baked shadows.
  Maps with authored moving mechanisms or unsupported terrain attribute overrides are rejected.
- Terrain under building floors: a flat native terrain triangle in the plane of a building floor and under it
  (Ravenshore's crystal plaza, the same crystal in the Plane Between Planes, many building floors laid on flat
  ground) coincides with the floor. Cycles' rays from the floor hit it at zero distance, so the floor baked black
  there. The producer finds these triangles from the map on every bake (`terrain_triangles_on_floors` in
  `bake_geometry.py`) and bakes them into the terrain page as a separate object invisible to other surfaces' rays
  (shadow, diffuse, glossy, transmission). `report.json` lists them (`terrain_triangles_on_floors`) and the black
  share of each floor over them (`floors_on_terrain`); the log warns about any floor more than 5 % black there.
  Bakes made before 2026-11-09 (producer SHA-256 recorded in `<map>.bake.json`) lack this, and `stale_bakes.py`
  does not detect it, because it compares sources, not the producer.
  Those terrain texels still bake black under the floor (their own rays hit it at zero distance), so the game leaves
  the covered terrain out of the drawn ground (pin 099, `game/outdoor/OutdoorTerrainFloorCover.h`): the same
  candidates (horizontal, textured, visible faces facing up, over terrain in their plane), clipped exactly to the
  floor rather than whole native triangles, most of which a floor covers only in part. The covered pieces come back
  while their floor is hidden (Escaton's crystal and its plaza after the ending); they are lit right only by the hide
  group's land-shade state, so out02 shows them black until its next bake writes `out02.landshade`.
- Probes: 512-unit XY grid, refined to 128 units around building bounds; terrain-relative heights
  96/384/1152. They sample upward-facing diffuse illumination. Four nearest samples are interpolated
  after geometry visibility checks. This approximates shelter; it is not a sharp character shadow map.
  Outside supported probe coverage, sprites receive sky-only fill.
- Static probe results are cached by exact position with a bounded 8192-entry cache. Clock weights and
  local lighting remain live. The cache belongs to the map view and is cleared with its resources.

## Runtime contract

[FORMAT.md](FORMAT.md) describes the binary extension. Sun and environment illumination are separate
linear RGBM4 textures. Runtime decodes and adds them, then adds existing point lights; it never multiplies
a torch by a dark baked shadow. Receiving texture albedo is applied once. The fixture checks this and
the retention of colored bounce. The existing display-encoded texture pipeline uses a 2.2 gamma
approximation for the new path; this does not convert the entire renderer to an HDR pipeline.

Sun intensity follows daylight and twilight, reaching zero at night. Environment weight fades to 0.12.
This is a fixed-direction approximation, not a moving sun. Fog, secret-face highlighting, water
animation and local lights remain runtime effects. There is no per-frame shadow-map pass or GI tracing.
Probe visibility uses the existing CPU geometry LOS query on cache misses.

Version-2 sources can be tuned without rebaking through `[video]` settings `baked_sun_strength`,
`baked_sky_strength` (0–16; defaults sun `1`, sky `3`), `baked_sun_color` and `baked_sky_color`
(comma-separated linear RGB in 0–1; defaults sun `1,1,1`, sky `0.8,0.9,1`). Cinematic grading defaults
to enabled at `60%`. Explicit values in existing INIs are preserved. The multipliers apply after clock
weights to surfaces and sprite probes,
including the sky-only probe fallback. Raw probe caches remain valid when tuning. For live changes use
`config set baked_sky_color 0.8,0.9,1` or `config set baked_sky_strength 1.5` in the debug console;
these also save the active settings file. File edits are read on launch. Sky strength also scales night fill.
These controls do not recolor the visible sky texture or fog. Sun direction and changes to occlusion or
directional environment illumination still require rebaking. See the
[tavern comparison handoff](../../../docs/local/TAVERN_LIGHTING_MATCH_IMPLEMENTATION.md) for the experiment.

Pages use linear byte textures with the existing Lightmap sampler profile, clamped edges and **no mipmaps**.
Do not generate generic atlas mips: they would mix neighboring charts and incorrectly filter RGBM.
Version-1 MM9 pages retain their previous shader semantics and brightness scaling. Unbaked maps retain
their previous shaders and do not allocate lightmap resources or perform probe lookups.

The loader checks geometry identity and all declared dependencies: native map, scene metadata, terrain
registry, texture files and the installed recipe. Missing/corrupt/stale declared data rejects map loading
with a regeneration error. A map without a sidecar is valid. After changing source assets, rebake;
after changing a profile or producer, regenerate and install its new recipe and sidecar together.

Map event scripts are scanned when baking to determine decoration states, but their contents are not
lighting dependencies. Gameplay-only script edits do not invalidate a bake. If a script edit changes
decoration visibility or silhouettes used by baked shadows, rebake that map manually.
To remove obsolete script hashes from existing bakes without changing any lighting samples:

```sh
python3 tools/lighting/remove_map_script_dependencies.py \
  --backup-root /tmp/openyamm-lighting-script-dependency-backups \
  --report output/lighting_script_dependency_migration.json
```

The migration validates every retained source dependency before writing and backs up each changed sidecar.

### Stale bakes during development

Each bake records the content hash of every file it was baked from: the map, its scene file, textures, sprite tables,
decoration models and `decorations.yml`. Changing one of those files makes the bake stale. The game loads bakes
without checking them (the check read and hashed every source on each map load).

Before a release or a commit, run `tools/lighting/stale_bakes.py`. It rechecks every installed bake, writes
`assets_dev/STALE_LIGHTING_BAKES.txt` (one line per stale bake with the changed sources; a tracked file, so
`git status` shows it), and exits with status 1 while any bake is stale. `--check` reports without touching the
note. Re-bake what it lists with this producer and run it again. It caches source hashes by size and modification time in
`output/stale_bakes_hash_cache.json`, so only the first run hashes everything (about a minute).

## Checks

```sh
cmake --build build --target openyamm openyamm_unit_tests -j25
python3 -m unittest discover -s tools/lighting -p 'test_*.py'
./build/tests/openyamm_unit_tests --test-case='*outdoor lighting*,*outdoor sunlight*'
./tools/run_game.sh --isolated baked_sorpigal --world mm6 --map oute3.odm
./tools/run_game.sh --isolated baked_ravenshore --world mm8 --map out02.odm
```

### Black faces open to the sky

A face that sees the sky and still bakes mostly black is a bake fault, not a shadow. The producer checks every
bake: `report.json` lists such faces (`black_open_faces`: model, face, black share, share of open sky) and the log
warns (`WARNING BLACK OPEN FACES`). For installed bakes, without Blender:

```sh
tools/lighting/black_faces.py                       # every installed MM6-MM8 outdoor bake; exits 1 if any is flagged
tools/lighting/black_faces.py --map mm8/out06.odm --verbose --json /tmp/black.json
```

A face counts when more than half of it reads darker than 0.01 (sun plus sky, sampled bilinearly as the game does)
and more than a quarter of 32 rays from its middle into its front go up past every standing BModel face and the
terrain. Faces textured near-black (MM8's `solid01` doorways) and thin destructibles are left out. Two causes
are fixed in the producer (2026-12-17):

- Thin faces at an angle to their old chart, with no texel centre inside (see the bake recipe above).
- A face wholly inside a larger face of its plane and facing (`covering_faces` in `bake_geometry.py`; MM8's boat
  trims, MM7 duplicates of another texture): Cycles' rays from it hit the larger face at zero distance. It is left
  out of the bake and reads the larger face's chart; the log counts them (`COVERED FACES READING THEIR COVER'S
  CHART`). Exact copies with the same texture already shared a chart (OY-231).

Coplanar faces that only partly overlap still darken each other where they overlap (MM7 Tularean Forest's
`Dock4c_E` floors 57 and 58); those stay in the report.

`review/validation/load_*.yml` contains load/save/clock smoke scenarios. Pass the matching `--world`
explicitly. MM7 Emerald Island is `7out01.odm`; plain `out01.odm` names MM8 Dagger Wound Island in the
merged registry. Xvfb captures establish appearance only; hardware performance comes from desktop runs.

For an independent New Sorpigal terrain self-shadow check after baking:

```sh
blender --background --factory-startup --python-exit-code 1 \
  --python tools/lighting/terrain_shadow_audit.py -- \
  /tmp/openyamm-lighting-mm6/terrain_sun.npy /tmp/terrain-shadow-audit.json
```

The audit uses terrain-only rays against the native triangles, independently of Cycles, and compares
triangle-center illumination against unoccluded direct sunlight using the current New Sorpigal profile.
