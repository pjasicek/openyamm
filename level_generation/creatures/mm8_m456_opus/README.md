# MM8 dragon hunter (`mm8_m456`), hand-modelled rebuild

Ids 43 `dragon_hunter_a` (green), 44 `dragon_hunter_b` (blue), 45 `dragon_hunter_c` (crimson); sprites `m457`, `m458`,
`m459`. State: shape, rig, clips and UVs frozen 2026-12-24; reshaped (proportions, stance, steel) after the STOP B review, attack rebuilt and lighter levels made on 2026-12-25, installed by the lead the same day. The steel was then painted anew as polished silver and accepted by the lead the same day. Body `9cbb8dd9...`, sword `41238b7b...`; full checksums in `INSTALL.md`. Where to go on: `HANDOFF.md`.

The workshop figure (numpy cages, `work/`) is right-handed and faces -y in metres. `clay_glb.py` mirrors it on export
(x to -x, `B_L_` and `B_R_` swapped, faces turned round), so **in the GLB and in the game the sword is in his left
hand**. In the workshop's scripts and numbers `R` is the sword side. `posed.py` and `glbpics.py` show the game's side.

## Build

| Step | Command |
|---|---|
| Parts and rig | `scripts/build.sh "body head headlow torso limbs helmet beard props rig"` (this order; one build at a time) |
| Clips, GLB, short numbers | `scripts/quick.sh [clip ...]` |
| Closed fists | `scripts/grip.py` (sword hand, `grip.json`), `scripts/fist_free.py` (free hand, `fist_free.json`), then the thumb of each: `scripts/thumb.py R scripts/grip.json scripts/grip.json grip=1`, `scripts/thumb.py L scripts/fist_free.json scripts/fist_free.json`; pictures `scripts/fists.py` |
| All of it, body to pictures | `../opus_wave/heavy3.sh 24 bash scripts/full.sh` |
| Detail mesh in the stand | `scripts/detail.py` (after every rebuild of a part or the rig) |
| Sword as its own file | `scripts/sword_glb.py`; the figure without it `scripts/clay_glb.py out.glb nosword` |
| Proportions, after the freeze | `scripts/reshape.py` (always from `work/rig_b1.npz`), `scripts/quick.sh`, then `scripts/rebuild.sh` (into `work/frozen/`, LODs, GLB; `export.py` places the fist's fill with `fistuv.py`) |
| Freeze, UVs, bake (once) | `scripts/freeze.py go`, `scripts/uvs.sh`, `scripts/bakes.sh`; rehearsal with `WORKDIR=work/trial` |
| Paint | `scripts/codex_all.sh <sets>`, then `scripts/final.sh <run> project` (maps, sword, LODs, candidate, gates, pictures); colours and tiers in `scripts/tune.json`; the steel in `scripts/silver.py`, quick look at the paint alone `scripts/flat.py` |
| LODs, shadows, sword levels | made by `scripts/lods.py` and `scripts/props_glb.py` as part of `rebuild.sh` and `final.sh`, see "Lighter levels"; a candidate beside `export/`: `scripts/reduce/final.sh <tag>` |
| Every check and every STOP A2 picture | `CULL=1 scripts/check.sh` (5 to 15 minutes; logs in `work/logs/`, pictures in `review/stopa2/`) |

Checks: `fall.py` (Death: what carries him on every frame), `gates.py` (sword, arms, helmet, knee plates, floor, stretch, wrist, jumps), `headhits.py [clip ...] [turn]`
(helmet, crest and beard against plate and collar, with depth; `turn` = corners of the look limits), `see.py` (holes by
part), `neck.py` (skin against the mail collar), `luma.py` (steel against the raw sprite), `cmp456.py` (sprite and model at equal height), `knees.py`, `motion_numbers.py`, `where.py` (worst stretched edges). Pictures: `glbpics.py` skins the exported GLB
itself; `lookpics.py` and `film.py` use the workshop data.

`scripts/*.json` is git-ignored: `shape.json`, `face_targets.json`, `face_ids.json`, `grip.json`, `fist_free.json`
and `tune.json` must be force-added, also `scripts/rays.c` and `scripts/reduce/first/*.npz`.

## The steel (2026-12-25)

Polished silver as in the sprite, measured with `scripts/steel_measure.py` on the raw bitmaps. `scripts/silver.py` lays it out in space on the frozen stand, settings in `tune.json` `silver`:

- **Light:** round a limb the brightness follows one curve (`profile`): dark edge, soft flank, narrow bright core, middle tone for the sheen, dark zone, thin second reflection. Breastplate and dome have a core of their own. `level` holds the four tones per part.
- **Shallow dents** only bend the borders of the lights by a few millimetres (`bend`, `wander`). No random brightness: the first try with random pieces read as camouflage.
- **Sheen:** a mask region of its own (the fourth), so the mail keeps its own. Its colour is the sprite's, per tier and brightness (`sheen`); it lies on his left side from the front, on his right from behind, and fades out on dark steel (`tint_from`).
- **Breastplate:** the fade is wide (`fade`) and its middle wanders to both sides of the lacing (`wander`), so no line shows down the middle.
- **Hollow of the knee:** the baked folds are taken out of the normal map and the fine marks stop there; both showed as ripples.

**Route:** `work/repaint/paint_*.npz` (merged paint) and `tune.json` -> `compose.py` (calls `silver.py`; maps and `ramps.json`) -> `export.py`, `region_variants.py`, `tier_textures.py` (LOD0 with tiers) -> `lods.py` (levels, `export/`). In commands: `scripts/paint.sh compose`, then `../opus_wave/heavy3.sh 8 <python> scripts/lods.py`; `scripts/final.sh <run>` does both with gates and pictures. `lods.py` alone takes the maps and LOD0 lying in `work/`, so compose first.

Final settings (`tune.json` `silver`, the file counts):

| Setting | Value | Meaning |
|---|---|---|
| `level` edge, flank, core, second light | legs 30, 110, 248, 146; breastplate 34, 116, 248, 142; forearm 30, 106, 236, 140; dome 34, 106, 236, 132; boot 28, 82, 185, 112 | brightness 0 to 255 |
| `light_at`, `sheen_at`, `sheen_wide` | -28, 48, 34 degrees | light and sheen round a limb |
| `thigh_right`, `thigh_left` | -24, .45, -38, 1.0 and -14, 1.05, -28, .7 | angle and strength of the light above and below the seam |
| `chest` `fade`, `wander`, `trace`, `through` | .18 m, .034 m, .17, .5 | whole fade (10 to 90 % within 11 cm), its way to each side, sheen on his right half, grey in the light on his left |
| `strength`, `behind`, `share` | 1.25, .88, boot .6, dome .35 | how strong the sheen is |
| `tint_from` | 30, 70 | no tint below, full above this brightness |
| `thin_at`, `thin_wide` | 78, 7 degrees | second reflection |
| `wander`, `bend` | 8, 5 degrees | how far the borders of the lights move |
| spec, rough (`mats` `plate1`, `legsteel`) | .38, .52 | unchanged from the old steel |

`MAPS`, `LOD0`, `LOD_DIR` and `LOD_OUT` let `compose.py`, `lods.py` and `tv.sh` work on a candidate beside `work/maps` and `export/`.

## Lighter levels (2026-12-25)

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| body | 10,073 | 3,699 | 1,380 | 799 |
| shadow | 1,200 | 1,000 | 600 | 349 |
| sword | 624 | 180 | 84 | 62 |

A plain build gives these; the settings stand in `LIGHT` at the top of `scripts/lods.py` (the environment can override each).

- **Two passes:** face, beard, moustache, cheek pieces, prongs, helmet dome and a few more parts keep the triangles of a first, heavier
  reduction (`scripts/reduce/first/`, a source file: it was made before the last reshape, made anew it comes out slightly different). The rest is collapsed anew.
- **Fit:** LOD1 to LOD3 then move their vertices back onto LOD0's surface, so round limbs do not get thin; open rims of LOD2 and LOD3 stay. Shadows are not fitted.
- **Sword:** LOD1 to LOD3 are laid by hand (`scripts/sword_far.py`), a collapse loses the saw edge.
- **After a new freeze:** delete `work/lod/*.npz` and `scripts/reduce/first`, the lists name faces of the frozen LOD0.

## Clips

| Clip | Seconds | Donor key (names in `work/donors.txt`) |
|---|---|---|
| Standing | 3.0 | o_stand, own hips, chest and hands |
| Walking | 0.967, stride 1.5985 | o_walk, calmed |
| Running | 0.667, stride 3.2053 | o_run |
| Jog | the same keys as Running | second name for published mods that bind the old clip name; `lods.py` adds it last |
| Sprint | 0.533, stride 4.0271 | o_run |
| Attack | 1.6, blow at 0.60 | legs from o_w1; sword arm from b_w1 up to the hit, b_w2 after it; own keys for hips, chest, step and free arm |
| Hit | 0.9 | o_hit2, own blade |
| Fidget | 3.0 | own keys on the stand |
| Death | 2.1, hips land at 0.57, at rest from about 1.3 | b_die2 for trunk and arms; own path of the hips, one foot planted until they land; end pose solved on the floor (`corpse.py`) |
| Dead | 1.0 | last frame of Death |

## For the lead: regression case

`mm8_dragon_hunter_actor_models_keep_native_roles`:

- Root node `DragonHunter` (mesh, 1 skin, 60 joints); sword joint `Sword`, child of `B_L_Hand` (left hand, as in
  the installed model). Upper-body root `B_Spine`, look nodes `B_Neck`, `B_Head`, yaw 25, pitch 12 (installed
  model: 45 / 25; the head now sits lower in the collar).
- Run clip: `Running` instead of `Jog` (the file also answers to `Jog`, ten clips in all); sprint `Sprint`. Strides 1.5985 / 3.2053 / 4.0271.
- Attack blow at 0.60 s against the native contact at 0.50 s (frame 4): wind-up plays at 1.2 times its speed.
- Clip seconds as in the table. The installed files stay under the old names until install; the new sword file is
  `export/mm8_m456_sword_opus.glb` (origin in the grip, blade along +y, on node `Sword`).
- Scale 111.76 (was 116.6105): after the change of proportions he stood 205.5 units tall, the native sprite 196.9 (found by the regression case at the install, 25 Dec). Z offset 0, yaw offset -pi/2: unchanged.
