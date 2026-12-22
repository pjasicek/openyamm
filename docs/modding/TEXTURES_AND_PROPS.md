# Textures and props for a content mod

Back to the [modding root](README.md).

A mod can use shipped textures and decorations by name, or supply its own. Dungeon and outdoor building
faces, outdoor ground, model textures and icons have separate directories. Keep working art in the mod
repository’s `source/`. Put finished PNG masters in the mod’s `assets/` as shown below.

## Which files the game finds

A file under `assets/` is private to the mod. It can ship in the ZIP and affect the save fingerprint even
when no game feature looks it up. Use the directory and reference that belong to the feature.

| File in the mod | How it is used |
|---|---|
| `assets/icons_x2/<mod>_<name>.png` or `assets/icons/<mod>_<name>.png` | Give the stem in `items.picture` or `houses.picture`. The two tiers are double and single logical size. Use a PNG for inventory dimensions. A custom icon cannot replace a shipped one. |
| `assets/icons_x2/npc<number>.png` | Use `npcs.portrait` with a number in the mod's NPC range. See [portraits](HOUSES_AND_NPCS.md). |
| `assets/icons_x2/<mod>_<map stem>.png` | Default outdoor minimap, packed by Studio. Loading screens instead need [loading_pictures](MAPS.md#music-placed-sounds-and-loading-pictures). |
| `assets/terrain_materials/<stem>.yml` and its images | Ground on the mod's own outdoor map. Studio packs the material file and the images it names. |
| `assets/models/textures/` | Textures referenced by installed models. See [Cooking](#cooking). |
| `assets/textures_x4/<stem>.png` | Author one x4 master for dungeon or outdoor building faces. Use the stem in Studio. [The cooker](#new-face-textures) generates both platform files. |

Keep icons directly in the tier folder. `oymap mod check` checks icon names, PNG headers and the pictures
referenced by items and houses. A valid header alone cannot guarantee that every pixel decodes or that the
picture is displayed in the intended place. Check it in the game.

## Reusing shipped textures

- Find candidates: `openyamm-studio/build/oymap assets <word> --assets assets_dev --world <w> --kind texture`
  (name, size; liquids are listed too).
- Where a texture is used and which family it belongs to: build the index once per checkout with
  `python3 openyamm-studio/calibration/texture_use.py --rebuild-index` (it is not in git; needs Map Studio built), then
  `python3 openyamm-studio/calibration/texture_use.py <texture>` (the shipped dungeons that use it),
  `--map <world>/<map>.blv` (one dungeon's set), `--project <folder>` (every texture of your project with its source;
  textures no shipped dungeon uses are flagged).
- Rule from the maintainers' review of a new dungeon: one family per area, from one shipped map whose purpose fits;
  look at each texture as a whole wall in the game before using it (windows, portholes and symbols betray where it
  comes from). Details: `docs/map_studio/REBUILD_PROCEDURE.md`, "Textures for a new dungeon".
- Where the files are: sources in `assets_source/worlds/<w>/textures_x4/<name>.png` (desktop master),
  `textures_x2/` (Android) and the original x1 BMPs in `assets_source/worlds/<w>/textures/`; the cooked runtime file
  is `assets_dev/worlds/<w>/textures_x4/<name>.oytex`. Shipped textures of MM6 (and some of MM7 and MM8) also have
  material maps (relief, metal, glass, glowing windows) in `assets_dev/worlds/<w>/surface_materials_x4/`, used
  automatically ([Surface materials](../SURFACE_MATERIALS_PLAN.md)).

## New face textures

**Supply one x4 PNG per texture.** Put it directly in `mods/<id>/assets/textures_x4/` before running
`pack.sh`. This applies to dungeon walls, floors and ceilings (BLV) and outdoor building faces (ODM).
Outdoor ground uses the map's [terrain materials](MAPS.md), and a GLB's textures go through model installation.

For example, the author of `bloodmoon_isle` adds one file and uses `bloo_wall` as the face texture in
the Studio project. A 256 × 256 master covers 64 × 64 logical pixels. Use that logical size for UV mapping.

```text
mods/bloodmoon_isle/
  mod.yml
  assets/textures_x4/bloo_wall.png
```

- Use a lower-case stem of at most ten letters, digits and underscores. Prefix it with your mod ID or
  its first four characters, then an underscore. The name must be unique across the game and enabled mods.
- **Bringing in a finished map** (a BLV or ODM made elsewhere): the map file itself stores each face's texture name, ten
  characters at most with the prefix (`ambe_sgmer`). Rename every custom texture inside the map file to its prefixed
  name, not only the PNG. A changed map file makes its `.lighting` stale even when no geometry moved, because the bake
  records the hash of the whole map: rename first, then [bake](MAPS.md#lighting).
- Each PNG dimension must be a power of two from 8 to 8192. Rectangles are fine. The minimum keeps
  the half-size mobile image at least one 4 × 4 compression block wide and tall.
- Keep the PNG in the mod repository. The cooker makes both outputs. Leave `assets/textures/`,
  `assets/textures_x2/` and `assets/bitmaps/` empty. Never hand-edit the generated files.

| File relative to the mod | Written by | In the ZIP |
|---|---|---|
| `assets/textures_x4/bloo_wall.png` | Author, 256 × 256 master | No |
| `assets/textures_x4/bloo_wall.oytex` | Cooker, 256 × 256 BC7 for desktop | Yes |
| `cooked/android/assets/textures_x2/bloo_wall.oytex` | Cooker, 128 × 128 ASTC for Android and iOS | Yes |

The `pack.sh` generated by `oymap mod new` cooks before staging and building. Run it again after changing
a master. For an older project, add the cook command before `oymap mod stage`. To check a texture by hand
from the core checkout, set `D` to the directory containing `mod.yml` and `MOUNT` to your staging directory.

```sh
python3 tools/cook_mod.py "$D"
openyamm-studio/build/oymap mod stage "$D" --assets assets_dev --mount "$MOUNT"
openyamm-studio/build/oymap assets bloo_wall --world mm7 --assets assets_dev --mount "$MOUNT" --kind texture
python3 tools/cook_mod.py "$D" --verify
openyamm-studio/build/oymap mod check "$D" --assets assets_dev
```

The example should report 64 × 64. Use the same mount for `oymap build` and `oymap audit`.
Rebuild lighting after changing face textures or map geometry. Studio checks the packed faces for missing
textures with your mod's prefix. `mod check` and `mod zip` refuse an uncooked master, a missing platform
file, a stale pair or mismatched sizes. A ZIP installed without PNG masters is complete.

## Shipped textures and art direction

The [4× surface texture playbook](../../level_generation/textures_x4/PLAYBOOK.md)
regenerates **shipped** MM6–MM8 face textures at 4× from their native bitmaps with Codex image generation. Its
`tex.py` (`level_generation/textures_x4/tex.py`) drives `codex exec` workers. Its state files are local:
`inventory.json` and `ledger.jsonl` are not in git (`python3 tex.py inventory` rebuilds the inventory from the
natives in `assets_source`). Use it as written only to redo a shipped texture.

For a texture the game does not have, keep the playbook's quality bar ("What a finished master looks like", "Rules",
"Edge rims and margins on every side", "Neighbours"):

- Size: a power of two, 4× the logical size the face uses (a 128 × 128 wall is a 512 × 512 master). One world unit
  is about one centimetre; the master reads like a sharp photograph at about 4 pixels per centimetre.
- No baked lighting, glare or vignette; moderate contrast inside one block; seamless on every axis the face repeats.
- A set of pieces that meet (wall, corner, trim, door) shares exact pixels where they touch: paint the plain piece
  first and continue the others from it ("Texture families").
- Generate with `codex exec` and a written brief, as the playbook's workers do (`tex.py` keeps each job's prompts in
  `jobs/<id>/prompts/`), one material per image, then check the wrap by tiling it 3 × 3.

The game’s own [surface material maps](../../level_generation/surface_materials/README.md) belong to
world packages. The mod cooker takes only the colour PNG, including any transparency.

## Props and decorations

A decoration is a row of `assets_dev/engine/data_tables/decoration_data.txt` (internal name, hint, radius, height,
light, sound, sprite) and, for a 3D look, a model bound by name in `assets_dev/engine/models/decorations.yml`
(outdoor), `indoor_decorations.yml` and `decoration_overlays.yml`; the header comment of `decorations.yml` lists every
binding field. A world adds its own rows in a declared range without touching the engine table:
[World decoration contributions](../WORLD_DECORATION_CONTRIBUTIONS.md). Moving parts (a chest lid):
[Animated decorations](../ANIMATED_DECORATIONS.md).

In a content mod a decoration is always drawn by a 3D model (`decoration_models`, `indoor_decoration_models`,
[below](#walkable-decorations-collision-meshes)). Its `sprite` number is only an ID of the mod's own: the game has no way to
load a mod's decoration sprite.

Reuse first: `oymap assets <word> --assets assets_dev --world <w> --kind decoration`; the models are
`assets_source/engine/models/mm6_deco_*.glb`, `mm7_deco_*`, `mm8_deco_*` and `assets_source/worlds/mm9/models/
mm9_deco_*.glb`. Changing a shipped model means a new model under a new name, made from that source GLB; never edit,
re-export or copy back an `assets_dev` model (it is a cooked runtime copy).

### Making a model

- Rules for every mesh:
  [GAME_ASSET_MODELLING_GUIDELINES.md](../../level_generation/GAME_ASSET_MODELLING_GUIDELINES.md)
  (triangle budget by silhouette, no slivers, hard edges on UV seams, even texel density, PBR ranges, transparent
  parts on their own mesh, LODs; section 9 is the checklist before hand-off).
- Blender: scripts run headless, `blender --background --factory-startup --python-exit-code 1 --python <script> --
  <args>`. For a live Blender over MCP:
  [BLENDER_MCP_STARTUP.md](../../level_generation/BLENDER_MCP_STARTUP.md).
- Meshy (your own account): references first, as for creatures (Codex HD masters, never upscaled sprites:
  `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`), then image-to-3D, then texturing on your own UVs.
  The job helper is `./tools/run_creature_meshy.sh --project <folder> --state <progress.json> submit|poll|download
  ...` with `MESHY_API_KEY` set; `... balance` checks the key. Worked prop and decoration projects with briefs:
  `level_generation/decorations/mm6_dungeons_3d/README.md`, `level_generation/decorations/mm8_3d/README.md`.
- Sharp textures on every Meshy-textured model
  ([texture quality pass](../../level_generation/creatures/claude_shared/TEXTURE_QUALITY_PASS.md)): UVs from
  `level_generation/creatures/claude_shared/uv_atlas.py` (PartUV charts and sparrow packing when their venvs exist,
  xatlas otherwise), frozen; Meshy paint at 4K on those UVs (`enable_original_uv`), downsampled once; a gentle grade;
  `level_generation/creatures/claude_shared/gutter_fill.py` last; then
  `level_generation/creatures/claude_shared/texture_quality.py` and its targets (section 2 of the pass).
- Ground items (an item lying in the world) have their own route:
  [GROUND_ITEM_3D_PLAYBOOK.md](../../level_generation/props/items_claude/GROUND_ITEM_3D_PLAYBOOK.md);
  run `tools/item_model_shapes.py` after installing one.

### Checking and installing (development checkout)

```sh
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py <export.glb>
python3 tools/install_model.py <export.glb> --engine --name <world>_deco_<name>.glb
```

- `check_winding.py` must report 0 inverted closed parts: the engine culls back faces, Blender renders do not.
- `tools/install_model.py` copies the accepted GLB to `assets_source/<scope>/models/` and cooks the runtime copy into
  `assets_dev` (`tools/cook_models.py`; it needs the built cooker `build/game/openyamm_model_texture_cook`).
  `--engine` for MM6–MM8 decorations, `--world mm9` for MM9's, `--root <scratch root>` to keep `assets_dev` clean.
  Never copy a GLB into `assets_dev` by hand. Rules:
  [Asset generation](../agents/ASSET_GENERATION.md#installing-3d-models).
- Bind it in `decorations.yml` (or a world's `worlds/<w>/models/decorations.yml`), give the decoration a row and a
  sprite, place it in a Studio project, and look at it in the game at the party's eye height, by day and in a dungeon.

### Walkable decorations (collision meshes)

A decoration blocks as an upright cylinder (its row's radius and height). Outdoors a model may instead carry its own
collision mesh, so the party walks through a gatehouse's arch, along a ruin's walls, up steps and over a bridge, and
monsters, the path planner and missiles meet the same walls. Indoors decorations stay cylinders.

Authoring, in the model's source GLB (Blender):

- Put the collision mesh in objects whose names start with `collision_` (`collision_walls`, `collision_deck`); every
  object under one is collision too. The game never draws them; `install_model.py` (also with `--mod`) and
  `tools/cook_models.py` take them out of the drawn model and write their polygons into the cooked GLB's
  `openyamm_collision` asset extra (`tools/cook_model_collision.py`). Coplanar neighbouring triangles merge into
  convex polygons.
- Low poly: boxes and prisms that follow the silhouette the party meets, not the drawn detail. At most 512 polygons
  per model after merging and 8192 per map (all such decorations together); a polygon has 3 to 32 corners.
- Closed solids with their normals out (front faces counter-clockwise seen from outside, as Blender's "Recalculate
  Outside" leaves them): a missile meets a face only from its front. A wall needs thickness (a closed box), not a
  single plane.
- Floors face up. A face whose normal is within about 45 degrees of up (`OutdoorWalkableNormalZ`) carries the party
  and monsters; steeper faces are walls, faces turned down are ceilings. Steps and ramps: risers the party steps up
  (as on BModel stairs) or a ramp no steeper than 45 degrees.
- Keep the mesh inside the drawn model's height range: the binding's `height` scales the model by its drawn meshes'
  height, and the collision mesh with it. Rigid models only (no skin, no swing, no `mount: wall`).

Binding: `collision: mesh` on the decoration's entry in `decorations.yml` (outdoor maps), with `yaw: facing` so the
placement's facing turns it. The mesh is placed as the model is drawn (position, facing, `yaw_offset`, height and
`height_jitter`, `z_offset`) at the decoration's authored height; the cylinder is not used for that decoration. A
decoration hidden by its decor var (or an event) drops its mesh with its model. Without the key nothing changes.
`collision: model` (Map Studio raises a hidden copy of the drawn triangles when it builds a map) stays for shipped
maps built in Studio.

In a content mod (`D=$M/mods/$ID`; the fixture below is the worked example):

```sh
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py <source.glb>
python3 tools/install_model.py --mod "$D" <source.glb> --decoration
python3 tools/cook_models.py --verify --dev "$D/assets" --android "$D/cooked/android/assets" \
    --only 'models/<name>.glb'
```

`install_model.py --mod` cooks the model into `$D/assets/models/<name>.glb` (`<name>`: the source's file name, or
`--name`; its textures beside it, Android's under `$D/cooked/android/assets/models/textures/`) and needs the built
cooker (`cmake --build build --target openyamm_model_texture_cook`). The mod binds it in its own decoration file,
declared in `mod.yml` as `bindings: [{kind: decoration_models, file: models/decorations.yml}]`:

```yaml
decorations:
  - name: <mod>_<name>        # the decoration's name in the mod's decorations table
    model: assets/models/<name>.glb
    height: 660
    yaw: facing
    collision: mesh
```

Checking:

- `cook_models.py --verify` checks a cooked model's collision extra (no `collision_*` node left, the caps, the polygon
  shapes) and its textures in both profiles; `install_model.py` prints the cook's result. `--only` matches paths
  relative to `--dev` (the game's `assets_dev` when `--dev` is not given, so a mod's model needs `--dev` and
  `--android` as above); a selection that matches no cooked model fails rather than verifying nothing.
- The game refuses at load what it cannot use, with a log line naming the map, decoration and model ("... it keeps its
  cylinder"); for a mod, `oymap mod check` and the game's preflight refuse a `collision: mesh` binding whose model has
  no mesh, a degenerate or non-planar polygon, too many polygons for a model or for one map's additions, or one in
  `indoor_decoration_models`.
- Walk it in the game: through every opening, into every wall, onto every floor. The path planner sees the mesh on
  every outdoor map, MM9's baked-navigation maps included (the placed faces join the baked ones).
- A worked example with its Blender script: `tests/scenarios/mods/fixtures/content_walkable/` (a gatehouse and a
  bridge, `source/build_models.py`) and its scenario `tests/scenarios/mods/content_walkable.yml`. The example mod
  Bloodmoon Isle has one too: a ruined arch (`examples/mods/bloodmoon_isle/source/make_arch.py`, decoration 5002),
  placed on Evenmorn by `maps/out09.yml` and walked in `tests/scenarios/mods/bloodmoon_isle.yml`.
- Placing: through map additions (`add: decoration`, with `facing`), or in a Map Studio project of the mod (a
  sketch's `kind: decoration` structure, a dungeon's `objects.yml` `decorations`) built with the `--mount` that
  `oymap mod stage` wrote: the mount holds the mod's rows, and its `staged_mods.yml` leads the build to the mod's
  `models/decorations.yml` and `models/indoor_decorations.yml`.

## Cooking

The game draws GPU-compressed textures (`.oytex`, [ASSET_COOKING_PLAN.md](../ASSET_COOKING_PLAN.md)): desktop GPUs
use BC codecs. Android and iOS use the mobile ETC2, EAC and ASTC files. Cook both profiles with one command
from the core checkout.

```sh
python3 tools/cook_mod.py <mod repo>/mods/<id>            # cook what changed, both profiles, then verify
python3 tools/cook_mod.py <mod repo>/mods/<id> --verify   # write nothing; list what is missing, stale or half cooked
python3 tools/cook_mod.py <mod repo>/mods/<id> --force    # cook everything again
```

`pack.sh` (from `oymap mod new`) runs it first. It needs python3 with NumPy, Pillow and PyYAML and, once the mod has
something to cook, the core's cooker (`cmake --build build --target openyamm_model_texture_cook`).

### Cooking on Windows

`cook_mod.py` and `install_model.py` run on Windows too. Build the cooker and run both commands in the **MSYS2 UCRT64**
shell ([Windows build](../windows_distribution_build.md)), since the cooker needs that shell's runtime DLLs. Started
from another terminal it stops with exit code 0xC0000135 (a DLL is missing) or 0xC0000139 (a DLL of another MinGW was
found first): the script then says so. Put `C:\msys64\ucrt64\bin` first in `PATH`, or use the UCRT64 shell.

### What is cooked

By the game's own cook rules:

- **[Map face textures](#new-face-textures)** from `assets/textures_x4/*.png`. The surface cooker generates
  a full mip chain and drops its largest level for mobile. The game preserves the same logical dimensions
  on both platforms. The ZIP and save fingerprint include both cooks and omit the master.
- **Models** installed with `tools/install_model.py --mod <mod folder> <source.glb> ...`, which cooks both profiles
  itself: the cooked GLB in `assets/models/`, its textures in `assets/models/textures/` (desktop BC1, BC5, BC7, by the
  class rules of `tools/cook/model_textures.yml`) and in `cooked/android/assets/models/textures/` (Android ETC2 and
  EAC). The source GLB stays in your own folder (`source/`); a staged copy is kept with the receipts, so a later
  `cook_mod.py` can cook it again when the rules or the cooker change. Install a changed source again with
  `install_model.py --mod`.
- **Portrait face sets**: `<prefix>01.png` … in `assets/icons_x2/`, at least 40 frames of one size numbered from 01 (a
  PC's 56 frames, [PCS_AND_PAPERDOLLS.md](PCS_AND_PAPERDOLLS.md)). One atlas each, as the game's own sets:
  `assets/icons_x2/faces_<set>.oytex` (BC7) with `faces_<set>.yml` listing its frames, and
  `cooked/android/assets/icons_x2/faces_<set>.oytex` (ASTC 4x4). The HUD draws the face from the atlas;
  `oymap mod zip` ships frame 01 (character creation, menus) with it and leaves the other frames out.
- **Loading pictures**: each picture the mod's `loading_pictures` table names
  ([MAPS.md](MAPS.md#music-placed-sounds-and-loading-pictures)), `assets/icons_x2/<name>.png`, as the game cooks
  its own loading pages: `assets/icons_x2/<name>.oytex` (BC7, no
  mips) and `cooked/android/assets/icons_x2/<name>.oytex` (ASTC 4x4). The PNG stays beside them as the source; the
  game draws the cooked one.

**Where things go.** Desktop outputs go in `assets/`. Android and iOS use `cooked/android/assets/`.
Map faces change from `textures_x4/` to `textures_x2/`. Other relative paths match. Both sets are installed,
zipped, counted against the mod's size limits and hashed into the save fingerprint on every platform.
Only `cooked/android/assets/**.oytex` files belong under `cooked/`. The cooker keeps its receipts and staged
sources outside the mod folder in `.cook/<id>/` beside `mods/`. The generated `.gitignore` excludes them. A second run cooks only what changed.

**What stays PNG**, as in the game's own packs: item icons, paperdoll layers, single NPC pictures, terrain weight and
shore images, listing pictures. A mod cannot ship sky or effect textures. A GLB with
embedded PNG textures still works on both platforms: each texture is decoded to RGBA8 with mips (width × height × 4 ×
4/3 bytes of GPU memory, about 21 MiB for a 2048² texture), four to eight times its cooked size, and the download is
larger. Uncooked portrait frames load as 56 textures of their own. The example's three models cook to 7.1 MiB of
desktop and 3.3 MiB of Android textures; Ysolde's 56 frames to one 0.75 MiB atlas per profile.

**The check.** `oymap mod check` (and the end of every cook) reports:

- notes, never refusals: a GLB with PNG textures (how many, the file size, the GPU memory as RGBA8 and the
  `install_model.py --mod` command) and a portrait set without its atlas (frames, size, memory, the cook command).
  Nothing is noted for the art that stays PNG (above);
- refusals: uncooked map faces, a stale face master or incorrect mobile dimensions, a half cook (a
  cooked texture missing its desktop or mobile counterpart), a texture of one profile in the other's place, a pair cooked from different sources or for
  different uses, a texture a cooked GLB names that is missing, a face atlas older than its frames or without its
  manifest, and (`cook_mod.py --verify`) a staged source newer than its cooked GLB or any other file under `cooked/`.
  `oymap mod zip` refuses the same. Cook again to clear them.

**Verifying.** `python3 tools/cook_mod.py <mod> --verify` must say `0 problems`; `oymap mod check` must say `clean`.
Desktop: play the mod as usual (step 10 of the [flow](README.md#the-flow)). Android: the real check is the mod's
release ZIP installed in a release build of the game on a device (models drawn, the face in the party bar); the unit
tests (`ContentModCookTests`) cover the overlay choice and an ETC2 texture read through a mod.
