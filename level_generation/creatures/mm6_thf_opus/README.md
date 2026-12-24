# mm6_thf: the MM6 thief in a hooded cloak, hand-made in Blender

Task: `../opus_wave/lead_messages/mm6_thf.md`, contract `../opus_wave/BRIEF.md`. State and next steps: `HANDOFF.md`.
`work/`, `review/` and `export/` are local and rebuildable. `xeen_thf.glb` is a separate copy and is not touched.

## Build order

Blender steps go through `scripts/any.sh bash scripts/steps.sh "a.py args" ...` (a heavy slot on this PC; the bench server
is off since 2026-12-24 14:05 because its disk was full, ask the lead before using it again);
steps marked V run with `../claude_shared/gltf_venv/bin/python`.

| Step | Script | Result |
| --- | --- | --- |
| 1a | `donor.py` (V) | installed clips as world matrices, `work/donor.npz` (reference and donor) |
| 1b | `body.py`, `suit.py`, `parts.py` | body from `shape.json`, clothes, belt, pouch, boots, each with a coarse `_low` version |
| 1c | `head.py`, `hair.py` | face with preview colours, eyes, strands, fringe |
| 1d | `garment_pts.py`, `drape.py`, `drape_hood.py` | cloak and hood settled as cloth (`cloth.cpp`, `clothlib.py`, `hoodlib.py`) |
| 1e | `low.py`, `high.py` | game mesh `work/low.blend`, bake source `work/high.blend` |
| 2a | `grip_fit.py`, `rig_mesh.py` | fists on the dagger grips, 60 body joints, `work/rig0.npz` |
| 2b | `cloak.sh sim` | `clips.py`, `cloak_sim.py`, `cloak_fit.py` + `cloak_push.py`, `cloak_settle.py` (all V): `work/rig.npz`, `work/clips.npz` |
| 2c | `gates.sh`, `look_gate.py 40 20 8` | `export/mm6_thf_plain.glb` and every check |
| 2d | `stop_pics2.sh`, then `stop_a2.py` (V) | pictures in `review/` |
| 2e | `see.sh`, `cover.py 180` (V), `see.sh` again | rays that see through the model per face; the worst faces get a turned twin .3 mm inside |
| 3a | copy `rig.npz`, `clips.npz`, `low.blend`, `high.blend` to `work/frozen/`; `steps.sh "uv.py Head \| uv.py Body"` | the frozen UVs `work/geo_Head.npz`, `geo_Body.npz`; `uv_map.py` (V) draws them |
| 3b | `rim_weld.py` (V) | free edges of the linings exactly on the cloth's edges (UVs stay) |
| 3c | `bakes.sh` (this PC) | normals, material numbers, AO, flat colours, the renders to paint over in `work/repaint/` |
| 3d | `codex_all.sh <set ...>` (`face` first, then `hair handl handr`) | `references_repaint/<set>_<view>.png`, brief in `CODEX_BRIEF.md`, star marks `stains.png` |
| 3e | `project.sh "face hair" cloak "hood dagl" ...` | painted views on the frozen UVs |
| 3f | `build.sh merge`, later `build.sh compose` | `work/maps/`, `work/lod0.glb`; every colour and stain is in `tune.json` |
| 3g | `verify_glb.py` (V), `game.sh <tag>` | clips against `work/frozen/clips.npz`; private candidate in the game and `review/stopP_*.png` |
| 3h | `swap_high.py`, `bakes_body.sh "<sets>"` | a changed small part (studs, piping, buckle, sheath) into the bake source and its bakes, UVs untouched |
| 4a | `lods.py` (V) | shapes of LOD1 to LOD3 and the shadow meshes: `work/lod/shapes.glb`; with `FAR=1` also their 512 maps |
| 3i | `death_lead.py` (V), then `trouser_rim.py` (V) | Death and Dead with the mantle led over the arms; the hidden rim of the trousers follows the jerkin |
| 4b | `reduce/film.py`, `cmp.py`, `shadow_gate.py` (V), `glbfilm.py ... clay=1` | the levels side by side in the game, shadows against the body, plain shapes |

`cones.json` was fitted by `cone_fit.py` and then raised by hand at the shoulders: do not run `cone_fit.py` again.
After writing a file wait 21 s before a server job reads it (cached file sizes).

## How the cloak works

An own cloth solver (about 10,600 particles) runs over the finished body motion of every clip: cones on the joints and
both drawn daggers push the cloth, the ring under the hood goes with the chest, forward speed is a headwind. Loops run
several cycles and are closed by a cross-fade; one-shots ease back to the settled stand carried by chest and hips; the
dead man's cloak comes to rest. `cloak_fit.py` then finds 48 joints (children of `Bip01 Spine3`, turning and moving)
and at most four weights per vertex that follow the cloth best in all clips together. `cloak_push.py` measures on the
skinned game mesh where body or clothes stand out through the cloak and moves the target there, one round, only to help
the weights. `cloak_settle.py` then finishes every frame with fixed weights: rays from body and clothes inwards find the
places that stand out of the sheet, the sheet is pushed off, spread over neighbours and frames, and the 48 joints are
solved again, up to 60 rounds; the best round is kept. It also keeps the lower face out of the mantle at the nine look
poses of `look_gate.py`, and the cloak above the floor. `work/rays.so` is built from `rays.cpp`.

Walk2: each particle feels its own share of the headwind (`trail()`), and `bell()` in `cloak_sim.py` adds the sprite's
shape: the low rear corner stands behind him, each front edge goes with the foot on its side.

## Hood, hem and folds

- `hoodlib.py` draws the hood: a side profile (`RIDGE`), a straight rim from the brim to the throat, the width by the depth
  under the ridge (`DEEP`), creases on the detailed mesh. `drape_hood.py` only moves it off head and hair: a full cloth
  solve made it round like a helmet.
- `cloakmesh.py`: `TEARS` (place, width, depth) and `PLAIN` make the hem, `frays()` the small damage on the detailed mesh,
  `_lines()` the folds (from throat, shoulders and nape, sagging between the shoulders, short ones in the bent arm).
- The hood's weights go by the row of the sheet (attribute `hp`), not by height: collar and rim stretch as one piece.

## Paint

- 15 sets (face, hair, cloak, hood, jerkin, shirt, trousers, two boots, gear, bits, two hands, two daggers), four views
  each, painted over plain renders of the game mesh by Codex; no Meshy. Body 2048 with 77 % of the atlas used, head 1024
  with 76 %.
- `compose.py` moves every material to the tone of the sprite (`tune.json` `mats`), adds AO, relief and the round eyes and
  stamps the dark star marks in space on cloak and hood (`stains.at`: part, azimuth, offset to the right, height, size,
  cell of `stains.png`, turn, strength). Tier A keeps the painted colours (`pull` 0); B (purple) and C (red-brown) are
  ramps on the region mask (cloak with hood and linings; undershirt), `tiers` in `tune.json`. Their tones are the native
  medians of the sprite palettes times the factor by which tier A stands beside its own sprite.
- Jerkin (lead, STOP P): plain leather, 20 columns of domed steel studs evenly along the cloth, flat piping. The design
  picture for the painter is the sprite's own crop, `references_repaint/ref_jerkin.png`.
- The turned twins of `cover.py` lie on the garments' inner side but look outwards, and come through the outer side here
  and there. `compose.py` gives them the colour of the nearest outer texel; with the dark lining colour they were the
  black wedges on the undershirt, above the jerkin's hem and on the boot tops. Leaving them out opens see-through places.
- Metal is painted with metallic 0. Blades above about (130, 133, 140) turn flat white in the game's sun.

## Far levels

- `lods.py` collapses LOD0 with its UVs (`qem.py`), weights per part in the script. LOD1 has 4,799 triangles: at 4,300
  black specks at the hood's neck seam and a green patch at the hip could be seen.
- LOD2, LOD3 and the shadow meshes have no collapsed lining: it came through the cloth in dark rags. Their lining is the
  level's own outer cloth turned inside out, only where the lining of LOD0 can be seen. The shadow pass culls back faces
  as well, so the shadow cloak needs its lining too.
- Head of LOD2 and LOD3: only the left half of the skin is collapsed (`HALF`), the right half is its mirror picture on
  LOD0's own vertices. The free collapse gave a crooked brow and nose. LOD2 has 2,149, LOD3 1,300 triangles.
- `lodholes.py` shows where a level lets body, lining or nothing through the cloak. The light slivers at LOD3's shoulder and
  elbow were the sleeve coming through the coarse cloak, no holes. `THIN` slims sleeve and bracer under it and widens the
  cloak by a few millimetres; `OVER` and `COLLAR` keep the cloth finer over the forearms and at the neck.

## Death: the mantle

The cloth solve rolls the mantle's front edges up over the raised arms (frames 16 to 29); the settling then tore the fold
into a black rag. Other cloth settings did not help. `death_lead.py` carries the mantle over both arms with chest, collar bone
and upper arm from the clean frame 11 to the clean frame 34 and settles it in small steps. Setting in use:
`a=11 b=34 aR=15 bR=30 uR=.18 vR=.40 rounds=36`. `fold.py` shows cloth and lining in two colours from any side.

## Corpse: the trousers' rim

The trousers end in an open rim under the jerkin that followed the thigh and came through the skirt at both hips.
`trouser_rim.py` gives the hidden rim the weights of the skirt over it and lays it 12 mm further in, except in the front
middle. `slit.py` shows the hip in part colours.

## For the lead: binding

`scripts/bind.py <actors.yml in> <out>` changes only the three rows `BThief A`, `B`, `C`: `stride_length: 1.54`,
`run_stride_length: 2.45`, `sprint_stride_length: 3.05`; `look`: `max_yaw_degrees: 40`, `max_pitch_degrees: 20`,
`min_pitch_degrees: -8`. Scale 93.26, clips, sockets, events (0.375, 0.417) and skins stay. The result is
`work/cand/actors_new.yml`. The comment above the rows still names the old Standing height 1.839 m; it is 1.861 m now.

## For the lead: regression case

`mm6_thief_actor_model_tiers_share_the_native_height` in `HeadlessOutdoorDiagnostics.cpp` needs no change: bounds height of the
stand 173.6 units in all tiers (allowed 150 to 195, native 171.5). For a stricter case: clips Standing 3.0, Walk2 .78, Jog .54,
Running .46, Attack .80, Attack2 .74, AttackRanged .80, Hit .76, Death 1.25, Dead 1.0, Fidget 3.0 s; body node `Thief`, three LOD
meshes, variants `thf_a`, `thf_b`, `thf_c`, nodes `Ybasedagger` and `Ybasesword`, 108 joints. Not run by this agent. The co-op
mode uses the same model as a player's body (`BThief A` in `CoopBodies.cpp`).

## Decisions

- Joint names are the installed model's, so binding, look nodes and dagger sockets stay: `Bip01 Neck`, `Bip01 Head`,
  `Ybasesword` (right), `Ybasedagger` (left). 108 joints, 48 of them in the cloak.
- Bind pose = the sprite's stand. Standing is our own breathing loop on that pose.
- Hips, trunk and fighting arms of the clips come from the installed clips, which passed the user's review; lunges, hip
  turns, planted feet (`plant.py`) and wrists (`wield` in `clips.py`) are ours. Gait arms are the sprite's hanging arms
  with a share of the donor's swing; `calm.py` steadies head and hips.
- The donor's stretched leg lay a hair behind the line from hip to ankle; `plant.py` keeps every knee bending forwards.
- Blow of Attack and Attack2 at 0.375 s, release of AttackRanged at 0.417 s, as bound today.
- `Walking` of the old GLB is left out: neither the binding nor any code or test asks for it on this model (searched in
  `game/`, `tests/`, `core/`, `engine/`).
- Look limits (lead): yaw 40, up 20, down 8 (`min_pitch_degrees: -8`).
- A small part `Beard` (52 triangles) gives moustache and chin beard their shape on the game mesh.
- Daggers show only in the attacks (stepped scale of their joints), shape as installed.
- Bracers are leather with a steel splint outside, as the sprite shows them.
- Skirt and shirt follow the thighs fully at the hem: with 80 % the raised thigh came through.
- Every opening is closed: linings in cloak and hood, plugs at the neck, trouser top, boot tops, armholes.
