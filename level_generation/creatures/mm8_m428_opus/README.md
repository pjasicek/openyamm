# MM8 dark elf woman, rebuilt by Claude (`mm8_m428_opus`)

Contract: `../opus_wave/BRIEF.md`; prompt `../astra_prompts/mm8/A02_mm8_m428.md`. Ids 22/23/24 (skins `m428_a/b/c`: green, blue, red dress).
**State (2026-12-23): installed in MM8 on Dark Elf Pesant Female A, B and C; waiting for the user's look.**
Meshy credits used: 0. Resume from `HANDOFF.md`.

## Shape

- Metres, feet at 0, facing -Y, her left +x, standing height 1.81 m (game: 201 units, so scale about 111 instead of 118.7).
- Every garment and the hair are lofted grids from scripts (`trunk.py`, `sleeve.py`, `dress.py`, `skirt.py`, `hair.py`); the detailed grid is the bake
  source, `low.py` keeps chosen rows and columns of the same grid. Body and face: MakeHuman body, reshaped (`body.py`, `face_targets.json`).
- Openings are closed for the game, which draws front faces only: linings at hem and split, a cloth floor and a shelf inside the skirt, turned-in
  edges on bodice, chemise, arm bands and flounces, sleeve ends drawn in. Test: `see.py` (after `mm8_m412_opus/scripts/see_through.py`).
- The skin above the ear wears the hair material: paint it as hair.

## Motion

| Clip | Donor | Why |
| --- | --- | --- |
| Standing 3.0 s | LoMM PRINCESS stand, first pose + breathing | calm, feet together |
| Walk2 1.0 s | LoMM PRINCESS walk | skirted woman |
| Running 0.733 s | MM9 PEASANTFEMALE run | a real run in a skirt; PRINCESS has none |
| Attack 1.4 s, blow at frame 17 (0.57 s; tip fastest at 14.5, furthest at 20) | LoMM BANDIT, a low thrust | the sprite's own attack: low thrust at waist height, trunk bent |
| Hit 0.9 s | LoMM PRINCESS | thrown back, left hand to the face |
| Fidget 2.4 s | MM9 PEASANTFEMALE | the sprite looks at its dagger; a PRINCESS gesture strokes the hair with the hand that holds it |
| Death 1.3 s, Dead 1.0 s | MM9 PEASANTFEMALE | falls on her back, arms out, like the sprite; PRINCESS's fall curls sideways |

- The donor's wrist is never copied: `wield`/`wield_to` in `clips.py` solve the dagger hand from the forearm and a chosen blade direction (`carry`).
- The skirt is one cloth grid; `wrap` keeps every point further out than both legs, so a leg cannot get outside. 12 chains of 4 joints read from it.
- Wimp: she rarely or never attacks; the lead decided that both attack slots play the new Attack clip.

## Paint, maps and LODs

- Ten Codex paintings over clay views (`references_repaint/`), projected (`project.py`), merged (`merge_paint.py`), graded with occlusion and relief (`compose.py`). No Meshy credits.
- Only the wool (bodice, welts, straps, arm bands, overskirt) is a dye region; blouse, sleeves, underskirt, hair, skin, leather and brass keep their colour in every tier.
- After the UV freeze three repairs changed the mesh: `close_slit.py` (her left skirt edge laps 4 mm over the right one from the belt to the opening), `cuff_normals.py` (rims of the cuffs) and `close_waist.py` (the bodice's lining runs to the lacing, 136 triangles with the UVs of the old lining).
- LOD1: `lod1.py` (shared builder for hair, skin, bodice, sleeves; open edges and the middle of the face are held) and `lod1_lining.py`: bodice lining as a turned-round twin; all skirt layers and the belt
  unchanged from LOD0 (`skirt_parts.py`), in the shadow mesh as well.
- LOD2 and LOD3: `build_far.py` (budget per garment; both skirts from chosen rings and columns of LOD0, `cloth()`, with LOD0's shelf between them; bands, cuffs, belt and sleeves from their own rings; twins; **normals of the coarse surface**), `transfer_far.py` (textures read from
  visible faces of the same part, the face from its front), `far_chin.py` (neck texels of LOD3 to
  the neck's tone; rims of bands and ruffles evened out), `far_sink.py` (covered layers 16 mm inwards, LOD3 bands 10 mm out). `far_ears.py` (last step, 2026-12-23: a closed
  three-sided spike per ear with LOD1's tip, skin texels from round the ear's root, no texture changed). `layers.sh`: both levels beside LOD0 in bent poses.
- `scripts/to_game.sh <name>`: LODs, candidate, all pictures from the game (about 10 min). `scripts/gates_glb.sh <glb> LOD0 LOD1 LOD2 LOD3`: all gates on the final file.
- `scripts/clips_only.sh`: new clips into `work/lod0.glb` without the paint; then `scripts/final_b.sh <name>`; `scripts/game_sheet.py <name>` makes the STOP B sheets.
- `scripts/tview.py` (work files) and `scripts/glbview.py` (finished GLB, any LOD, any clip): textured pictures in seconds, without Blender or the game. `scripts/far_view.sh <out>`: both far LODs enlarged.

## Commands (from any folder, absolute paths)

- `scripts/full.sh`: everything from the body on. `scripts/final2.sh [clip ...]`: clips, all gates, both hole tests, STOP A pictures.
- `scripts/all.sh` (HAIR=1 / DRESS=1 rebuild those first): mesh, rig, clips, real-mesh gates, strips, holes. `scripts/anim.sh [clip ...]`: clips and gates only.
- `scripts/rebuild.sh [body] [skirt] [sleeve] [dress] [hair]`: named parts, game mesh, rig. `scripts/second_look.sh`: sheets against the master.
- `scripts/loops.py` (run by `low.py`): lid and lip loops; `scripts/face_sculpt.py`: the detailed face, lids and tint; `scripts/facelab.py`: face trials.
- `scripts/bl.sh strip.py <out.png> <clip> <n> rows=bf,bs,rf,rs,...` film strips (back faces hidden, like the game); `scripts/traj.py` paths of tip and hands.
- `scripts/stretch.py` (gltf_venv): edge stretch and foot movement per clip. `scripts/silhouette.sh`: the figure at 96 and 200 px.
- `scripts/export.py work/clay.glb` (gltf_venv): GLB for `gait_gate.py`, `look_check.py`, `see_through.py`.
- All tuning in `scripts/tune.json`.

## For the lead: regression case

`mm8_dark_elf_female_peasant_actor_models_keep_native_roles`: clips Standing 3.0, Walk2 1.0, Running 0.733, Attack 1.4, Hit 0.9, Fidget 2.4, Death 1.3, Dead 1.0.
Run role changes from `Walking` to `Running`; the clip `Walking` no longer exists. Strides 0.9753 (Walk2) and
1.5465 (Running). `attack_melee` and `attack_ranged` change from `Walking` to `Attack`: blow at frame 17, 0.57 s (native 0.50 s, ratio 1.13). The comment in the
three rows ("Wimp AI never attacks ...") is gone, and the attachment is her own copy of the new dagger. The case also asserts that no `Attack` clip exists: that block goes. Mesh node
stays `M428`, joint `Dagger` stays; the attachment is `mm8_m428_dagger_opus.glb`. Scale 110.754 keeps the 201 units.

## Lessons

- Look at the pictures, not only the numbers: the gates were green while the bust poked through the bodice and the fringe's inner sheet closed the
  gaps between its locks (the inner side needs a column at every lock border).
- A smoothstep in the skirt weights makes the crease over a knee sharper, not softer. Linear weights plus `ease` (the bend shared with the joints
  above and below, averaged with the neighbour chains) give a curve.
- Decimate: hidden vertices get full weight first (`collapse(..., covers=)`), and the face is thinned symmetrically.
- Temporary files: `work/tmp/` (scripts set TMPDIR), never /tmp; the shared scratchpad has files of other agents under the same names.

- `recalc_face_normals` turns open sheets either way: check the winding against a known outside, and make every strip with back faces hidden.
- One sliver triangle in the nape turned over when she moved and made the clearing step push the hair into the bodice: merge short edges after decimating.
- Skin under stiff cloth takes the cloth's own weights, not the body's.
- A chain weight that is clamped at half a segment gives half of everything above the first joint to that joint (the crown moved with the locks).

- **Dark triangles on a far LOD are usually normals, not texture:** the collapse keeps LOD0's vertex normals, and those of a lid, the side of a lock or a turned-in rim point far off. New normals from
  the coarse surface itself cured face, fringe, bands and cuffs at once (`own_normals` in `build_far.py`), after three texture fixes had not.
- The shared LOD1 builder welds a lining to its outer cloth at the hem and tears both. Leave linings out, add twins afterwards; the outline error fell from 10.1 to 1.1.
- An outer face and its turned-round twin must not share a vertex: the normals cancel out (`apart` in `build_far.py`).
- Look at LOD1 forced as well: it had a gap beside the lacing and a dark nose that no gate saw.
- Console tours (`--look`, `--fight`): the minimised game runs at about 5 frames a second on a loaded PC; wait 1.2 s after every Return or the tour stops at the next text.
- A painted grey on a grey ground: never decide by colour alone what is background (blotches in linen and white hair).
- Never write `geo_*.npz` while a projection or build reads it.

- Two layers of cloth that are reduced apart cut through each other when they bend. Pushing the inner one in trades one fault for another; the same rings and columns in both cure it.
- A strip that closes the gap between two skirts must start behind the inner one: drawn to its outer ring it showed as dark teeth in the opening.

## Lead's decisions (2026-12-22)

- Dagger: this project builds none. The dark elf man's project makes the shared `mm8_m424_dagger_opus.glb` (same `Dagger` frame and grip place
  as the installed `mm8_m424_dagger.glb`, a little longer, gold guard and pommel). Path:
  `../mm8_m424_opus/export/mm8_m424_dagger_opus.glb`; `gate.py` and `strip.py` use it. Bind it before STOP B and run the see-through test with it. At the install the lead asked not to touch the shared file:
  she uses a byte copy of his new dagger under her own name, `mm8_m428_dagger_opus.glb`; `mm8_m424_dagger.glb` is unchanged.
- Tones follow her own sprite: skin a little lighter and warmer than the man's, hair a warm white (his is a cool silver grey).

## Numbers as installed (2026-12-23)

- Triangles: LOD0 11,965, LOD1 6,535, LOD2 3,007, LOD3 1,685 (lead's budgets 6,600, 3,060, 1,800). 98 joints, at most 4 influences. Strides 0.9753 (Walk2) and 1.5465 (Running); gait gate passed; `check_glb.py`: no FAIL.
- See-through holes: LOD0 854 of 3.39 M rays, LOD1 929 of 3.39 M, LOD2 2,913 of 3.35 M, LOD3 4,376 of 3.28 M (LOD2 and LOD3 a little more than at STOP B, 1,440 and 3,547: the skirts are lined only
  at the hem and beside the opening).
- Dagger and both hands touch nothing in any clip. Hair in body or sleeves: up to 26 mm (Fidget), Walk2 and Running 18, Standing 16, Hit 15, Death 14; Attack 50 (tip of the left side lock, hidden in the raised shoulder puff, on purpose:
  pushed out it stood like a hook at her chin; `clips.py` holds a side lock within 32 degrees of its own hang).
- Paint: head luma 94, detail 3.9 (the dark elf man 92.6 / 4.48); atlas use 73 % (body), 73.6 % (head).
- Meshy credits: 0.

## Install (2026-12-23)

- `scripts/backup.py`, then `scripts/install.sh` through `../opus_wave/shared.sh`: `tools/install_model.py` for the model and her dagger, `bind.py` for the three rows. Checks: `alias_check.py` (parsed rows: only her
  three changed), `validate.sh after` (all worlds).
- Backup: `work/before_install/` (old source and cooked model with textures, dagger, `actors.yml`, `sha256.json`). Undo: `scripts/restore.py`.
- `../opus_wave/cooked_check.py` clean at 07:51, 07:52 and 07:54; the cooked model is unchanged since the install at 07:34, so the pictures of 07:38 to 07:45 show it too. `scripts/inst_lods.sh` takes the four LODs with the check around it.
- Second install the same day for the ears on LOD2 and LOD3: backup of the first one in `work/before_install_2/` (`backup.py verify --to=before_install_2`), pictures with `scripts/ear_shots.sh` and `ear_sheet.py` -> `review/lod_ears_before_after.png`.
- Pictures from the installed files: `scripts/inst_shots.sh inst`, `scripts/old_new_sheet.py` -> `review/installed_old_new.png`.

## Reduced levels (installed 2026-12-23 at 18:58, lead's order)

- Triangles now: colour 11,965 / 5,299 / 2,342 / 1,370 (were 11,965 / 6,535 / 3,007 / 1,685), shadow 1,911 / 1,911 / 1,105 / 798; dagger 286 / 87 / 50 / 50 (the dark elf man's file). LOD0, clips, skeleton and colour variants are the same bytes; `actors.yml` was not touched.
- **`to_game.sh`, `lod1.py` and `build_far.py` still build the heavier levels.** After any rebuild copy the new export to `work/reduce/before/source_mm8_m428.glb`, then `scripts/reduce/final.sh` (writes `work/reduce/cand/final/`, installs nothing), then `scripts/reduce/install_reduced.sh mm8_m428 mm8 mm8_m428 mm8_m428_dagger_opus` (`BK=<new backup folder> FROM=<live file>` for a second install).
- LOD1: texture-aware collapse of LOD0, eyes and lids exact. LOD2 and LOD3: smaller budgets, baked and fitted again, turned copies of open back faces at LOD3. Shadows: outer cloth of LOD2 and LOD3.
- **Dress under the hair:** the lighter hair let dark spots of the dress through when she runs; no gate saw it. `hairdots.py` counts them from behind over all clips (LOD1 to 3: installed before 11,350 / 659 / 1,284, now 641 / 240 / 658). The repair is stored in `scripts/reduce/cfg/hair_moves.npz` (`hairput.py`); it fits only these exact meshes. For other meshes run `hairvert.py` (single hair corners outward) first. `hairfix.py` also pushes the dress in, which let skin through beside the straps at LOD1.
- What stopped it: LOD1 at 5,000: the shirt came through the bodice and the skirt had a dark notch, though all numbers passed.
- Gates against the levels before: see-through LOD1 1,232 (1,118), LOD2 3,060 (3,718), LOD3 2,578 (5,489) of 4.0 M rays; steps LOD1 4.4 / 59.0 / 98.8 (4.8 / 60.1 / 99.2), LOD2 9.2 / 87.9 / 97.2 (8.5 / 81.9 / 97.4), LOD3 10.2 / 113.7 / 96.8 (9.9 / 116.0 / 96.5) as mean, p99, outline overlap.
- Backup: `work/reduce/before_install/`. Sheets: `work/reduce/sheets/` (`mm8_m428_hair_behind.png`: run and walk from behind). In the game: `review/ingame/reduced_mm8/`.
