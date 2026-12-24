# mm7_m218: elven warrior with painted vines (Elf Spearman A/B/C), hand-made rebuild

Contract: `../opus_wave/BRIEF.md`, `../opus_wave/ASTRA_TIPS.md`, `../opus_wave/BATCH2_NOTES.md`, `../opus_wave/lead_messages/mm7_m218.md`,
`../astra_prompts/mm7/B13_mm7_m218.md`. The lead reviewed STOP A on 2026-12-24 ("Review 1" in his message file): body, hands, spear, grip and clips accepted; hair, face, twigs, band, gear and
loincloth were to change. That was STOP A2, accepted the same day ("Review 2": freeze after two small hair fixes, then bake, paint, tiers and far levels).

## State (2026-12-24): INSTALLED after the lead's word ("Review 3"); accepted by the user and committed the same day

| Step | State |
|---|---|
| Native sprites, `before` shots (`review/ingame/before*/`, `old_corpse/`) | done |
| Shape, rig, clips (STOP A, A2) | done and accepted; hair edge now uneven pointed locks that curve in, no bare forehead above the band |
| Unwrap | FROZEN: `work/uv/`, geometry `work/frozen/`. Never run `uv.sh`, `uv_sew.py` or `freeze.py` again: packing is random and every map hangs on it |
| Bake, paint, tiers, leaves, eyes | done: `work/maps/`, Codex pictures in `references_repaint/` (9 sessions), no Meshy |
| LOD0 to LOD3, shadow meshes | done: **`export/mm7_m218.glb`** |
| Spear with its levels | done: **`export/mm7_m218_spear_opus.glb`** (node `Spear`) |
| Gates, game shots, sheets | done, see "Gates"; pictures `review/stop_b/` |
| Install of body and new spear, three rows of `actors.yml` | done: `scripts/install_all.sh`; old beside new in `review/installed/` |

Meshy credits 0 of 60. Nothing outside this folder was changed. States kept: STOP A `work/tmp/a1/`, STOP A2 `work/tmp/a2/`, the state before the last vine change `work/tmp/b1/`.

## From the frozen mesh to the finished model

1. `$V scripts/bake.py`: detailed mesh -> normal, shadow and cavity maps of both sets (`bvh.c` rays, no Blender).
2. `scripts/repaint_views.py` draws the views, `scripts/codex_repaint.sh` has them painted (`references_repaint/`); both are finished, run them only for a new painting.
3. `bash scripts/paint.sh [project <sets> | merge | compose]`: aligned views -> texels -> maps. `project.py` keeps leaf paint and brows of the side views off the face (they never lie exactly on the front view's).
   `merge.py` heals the ring where head and body pictures were cut and combs the crown, which no view sees. `compose.py` evens the skin, lays the vines, paints the eyes; colours and contrast in `scripts/tune.json`.
4. `$V scripts/plants.py`: where the vines grow (`work/plants.npz`). They are laid on the skin in space, so no view and no UV seam cuts them; each branch starts on its stem. Then `paint.sh compose`.
5. `$V scripts/spear_glb.py`: the spear, own 1024x512 maps.
6. **`bash scripts/stop_b.sh`**: levels and tiers (`lods.sh`), cooked candidate (`candidate.sh`, mounted beside the game with `--extra-mount`), gates, game shots, sheets. About 12 minutes, logs `work/logs/b_*.log`.
   Single steps: `final_gates.sh`, `gates.sh`, `seam_paint.py`, `stop_b_game.sh sb`, `clips_game.sh sb`, `stop_b_sheets.py sb`, `gv.py <turnaround|head|body|attack|hands|far>`.

Tiers: one texture set, region mask on the loincloth and the close cloth, ramps for A green, B blue-violet, C crimson (`m218_a/b/c`); belt, vines, skin and leaves are the same in all.
LOD1 keeps LOD0's maps. LOD2 and LOD3 have own atlases, the face as one flat chart. Leaves get fewer and larger: 338, 220, 116 and 64 (two triangles each).

## Commands up to STOP A2

`V=../claude_shared/gltf_venv/bin/python` (absolute paths, `OMP_NUM_THREADS=2`). All clay work runs without Blender.

1. Shape: `$V scripts/low.py`, `$V scripts/rig.py`. Looking: `$V scripts/skin_sheet.py`, `$V scripts/headgear.py`, `$V scripts/preview.py`.
2. Clips: `bash scripts/clips.sh` (weights, donors, legs, arms and spear, death, loincloth; about 40 s). `grip.py` only when hand or shaft change.
3. Attack path: `scripts/attack_keys.json`, tuned by `$V scripts/tune_attack.py <seed> <sign> <seconds>` from the present keys. Run several seeds on a copy of `scripts/` and `work/*.npz`
   (`work/tmp/tune2.sh`), because it reads the clips while others write them; copy the best result over `attack_keys.json`.
4. Gates: `bash scripts/gates.sh` (`gate.py`, every clip at once), `$V scripts/look.py` (head turn at the live look limits), `$V scripts/export_clay.py` -> `work/clay.glb`, then
   `claude_shared/gait_gate.py`, `claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m218.glb --candidate work/clay.glb --set walking=Walking --set run=Running --set sprint=Sprint`,
   `opus_wave/check_glb.py`, `opus_wave/see_through.py` (Blender, through `heavy3.sh`; give it `export_clay.py <out> --no-spear`), `claude_shared/look_check.py` (Blender).
5. Pictures: `$V scripts/stop_a2.py [head2,figure,gear2,fall]`, all clips `$V scripts/stop_a.py [turn,head,hands,attack,path,gaits,other,death,size]`; close-ups `$V scripts/close.py clips.npz <clip> <joint without B_> <frames> <azimuths> [size] [elevation]`.

6. Unwrap: `$V scripts/vines.py` (the painted vines as lines on the skin, `work/vines.npz`, `review/a2_vines.png`), `bash scripts/uv.sh [folder] [options as JSON]` (about 6 minutes), `$V scripts/seams.py
   [folder]` (`review/a2_seams.png`). Run `vines.py` again after `low.py`.

**All of step 4 and 5 on one state: `bash scripts/final.sh`** (about 3.5 minutes; logs in `work/logs/`).

## Gates of the finished GLB (`scripts/stop_b.sh`, 2026-12-24)

| Check | Result |
|---|---|
| Triangles | LOD0 11,730, LOD1 5,439, LOD2 2,261, LOD3 1,257; shadows 1,620 / 1,620 / 879 / 511; spear 344 / 114 / 66 / 24 |
| `check_glb.py` | no FAIL |
| `verify_glb.py` (GLB against the accepted clips) | 0.000 mm on every frame of all nine clips, body and spear; seconds exact |
| Both gait gates | pass |
| `gate.py` | the same five FAIL lines as at STOP A2, see below |
| `see_through.py` | apart from leaves seen from behind (two-sided): 31 stray rays of 3.83 million at LOD0, about 63, 107 and 360 at LOD1 to LOD3 |
| `reduction_uv_audit.py` | 0 escaping, except all leaves of LOD2 and LOD3: false alarm, the tool knows only the first primitive's charts of a shared picture. Read at every leaf's middle: green or yellow leaf colour |
| `texture_quality.py`, `wax_probe` | atlas 63.8 % body, 67.1 % head (few large charts, accepted); skin luma sd 28 to 29, detail about 7: not flat |
| `seam_paint.py`, colours on both sides of every skin seam | plain skin: median 4.5 of 255. On vines 167 points, 68 over 60: at the lids, under the hair, behind the stick and at the left thigh; close-ups of thigh and back show no break |

Known flaws: a hard-edged dark patch on the outer side of the little fingers (seen only at 9 cm picture height); faint scratches on temple and cheek; LOD3 vines blurred when seen close (256 px limit of
the cook); LOD3 loincloth and belt with a few stray gaps.

## Gates of shape and motion, full run at STOP A2 (`scripts/final.sh`, 2026-12-24)

| Check | Result |
|---|---|
| `gait_gate.py` (motion) and the gait gate at game scale, all tiers, Standard and MAW | pass |
| `check_glb.py` | no FAIL (two triangles without area on the preview spear: filter them when the spear is exported) |
| `see_through.py`, body without spear | 31 stray rays of 3.83 million, no hole; 14,735 more are leaves seen from behind, which are single sheets with a two-sided material |
| `look.py`, yaw 45 and pitch 25 at all corners: stand, walk, run, attack, fidget | no contact; closest is the right arm in the attack, 18 mm (frame 13); stick, hair and strap free |
| Spear and both hands against body, head, arms, gear, every frame of every clip but the deaths | 0 contacts |
| Wrists sideways | carry clips 20 degrees at most; attack left 32, right 24 (limit 25, 40 at the blow) |
| Stretch | 2.47 at most (limit 2.5) |
| Thrust | blade tip fastest one frame before full reach: 8.8 m/s against 6.6 elsewhere; blow at .77 s, .88 of the native action (.875 s) |

`gate.py` still prints five FAIL lines (four were accepted at STOP A, the last one is new). Each looked at in close-up:

- Attack, loincloth 25 mm under the skin, 10 vertices, frame 12 (was 21 mm, 8): the corner of the front piece in the fold of the raised thigh, not visible.
- Attack, sheath 1.6 mm, one vertex, frame 16 (was 3.0); death, belt 4.5 mm, four vertices, frame 20 (was 3.3, two). My limit is 1.5 mm.
- Death, loincloth 8 mm, four vertices, frame 20: the price of the front flap lying on the thighs instead of flying up to the belly. The close cloth below has the same colour.
- Sprint, left calf: change of turn 23.8 degrees a frame (my own limit 22; more smoothing made it worse).

What `gate.py` does not test, on purpose: death and dead have no spear and hand test; stick and strap may press 8 mm deeper into the ground when he lies; the back cloth is not tested against
the skin once he sits or lies on it (death from frame 21, dead); stretch leaves out the crotch behind the loincloth and edges under 8 mm. It tests the loincloth's vertices, not its faces: a wedge of
skin beside the belt went unnoticed until a close-up (fixed by sinking the hip's corner under the belt, `low.py`; `work/tmp/wedge.py` counts crossings).

## What the native sprite shows (it wins over the masters)

- Size: 184 px with the twigs. Keep scale 101.49: twig tops 1.813 m, top of the hair 1.687 m. Slim, long legs, lightly muscular. Head 1/7.3 of
  the height (sprite about 1/6.4, masters 1/7.8).
- Spear in the LEFT hand in stand, walk and hit: point down and back, butt forward and up. Crooked olive-brown branch about 1.6 m long, lashing
  with pale metal rings, single-edged knife-like steel blade. Right hand free, both arms swing.
- Hair dark brown, combed back, short to the nape, short sideburns (masters: long). Thin gold headband across the forehead (missing on the
  masters). Tall pointed ears. Leafy green twigs from both temples, each forked.
- Green paint round the eyes and vines on the skin: paint only, no geometry. Yellow leaf on his right shin and left belly, yellow spots on the
  thighs and right shoulder blade.
- Pale stick (.5 m) on the back from the LEFT shoulder to the RIGHT hip on a thin dark strap (master back view is mirrored: wrong); second thin
  cord loop on the chest. Brown belt, GREEN gem in a red mount (master: red gem). Knife sheath at the right hip (master: pouch).
- Loincloth: one pleated piece in front, one behind, to the upper thigh, ragged edge, hips bare. Plaited bracers on both forearms. Bare feet.
- Attack: spear swung forward, upright, both hands, shaft level at the chest, right knee pulled high, long right step with the thrust, recovery
  with the spear upright on the left. Fidget: spear raised upright at the left while the right arm crosses to it. Hit: thrown far back, right
  arm flung out. Death: falls on his back, legs up, the spear drops from the left hand and lies beside him.

## Decisions

- Attack applies at the end of the native action, .875 s: blow at .80 to .88 s, never later than 1.1 s. Physical melee only, so no sparkles.
- User's complaints of 2026-10-20 stay binding: spear arm tucked in while walking, thrust drove the right arm into the chest, feet on their
  outer edges.
- `mm7_m218_spear.glb` is also used by `rob_druid` (Rise of Baa): never change it. The new spear becomes `mm7_m218_spear_opus.glb`.
- **Close violet cloth** (`shapes.brief`): a region of the skin mesh round hips and crotch, no extra triangles; height above its hem in metres. The paint and the region mask must use this function for the hem.
- **Hair** (`headgear.Hair`): one closed height field round the head, skull plus volume joined with a hanging mass to the base of the neck, lower edge at 1.461 m. Its lower end follows the neck by .55
  (`rig.py`), otherwise it cut into the nape when he looks up.
- **Leaves** (`headgear.leaf`): 338, each one folded kite of two triangles, single sheet. The material must be two-sided and the normals come from `headgear.bush_normals` (soft, outwards from the bush). No alpha.
- **Eyes**: the detailed mesh has its own white balls (`headgear.eyeballs`), use them for the bake. The green iris in the pictures is only drawn on; it comes with the paint.
- **Stick** straight, 22 mm thick, upper end free above the left shoulder at mouth height. Strap from the left shoulder to the right ribs carries stick and knife. No neck cord, no pouch.
- One continuous skin from the MakeHuman topology; eyelid and lip loops locked in the reduction.
- Face fit: outline vertices are chosen again on each pass. The first fit took neck vertices for the jaw and gave an egg-shaped head. The
  egg-shape and cheek-volume targets are excluded, the brow is capped.

- Tiers, read from the native palettes (`tiers.py`, `work/clay/tiers.png`): A green, B blue-violet, C crimson; only palette entries 188 to 246 differ, that is the loincloth. The belt gem is
  green in a red mount and the headband gold in all three, vines and leaves are the same.
- Shaft 15 mm thick in radius at the grip (17 at most), so that the palm is filled and the fingers close; the hands are 20 mm deep on it, oblique by .05.
- In the attack he keeps his eyes on the target (`motion.gaze`): the donor looked at the ground, which also put the chin on the right shoulder.
- Loincloth in the attack: the strip over the raised thigh slips to the inner side and hangs beside it (`cloth.slide`). Pushing it clear made a tent above the belt; leaving it made
  the thigh stick through it.
- Look limits stay at the live values, 45 and 25 degrees.

## Triangles at LOD0 (limit 12,000)

Skin 8,448 (with 114 for the eyes), hair 808, leaves 676, stalks 120, headband 84, belt 240, gem, two stones and mount 72, loincloth 724, bracers 200, strap with ties 236, stick 28, sheath and knife 94.
Together 11,730. The spear is a separate model: 346.

## Unwrap (frozen in `work/uv/`; pictures of the trial `review/a2_seams.png`, `review/a2_vines.png`)

- Two sets: Head 1024 (head skin above 1.434 m, eyes, hair, band, stalks, leaves), Body 2048 (all else). PartUV and sparrow, no fallback. Atlas use .68 and .64 (big charts instead of many small ones).
- `uv.py` counts faces on a planned vine as eight times as visible and the front of the face as six times, so charts are joined there. Result: seams on the skin run inside the legs and arms, up his right
  shoulder and beside the spine; 41 mm of 9.8 m touch a vine. None on the face but the lid rims (eyes are islands of their own) and his left ear.
- For the unwrap only, the slit of the mouth and the lid openings are closed with 60 helper triangles; without them a seam ran over the chin. `uv_sew.py` closes hairline cuts under two texels.
- Density: body 1,140 px a metre (median), face 1,790. Stretch p90 1.28 on the body, 1.39 on the face, 1.77 on the whole head set (with hair and leaves).
- Sixteen painted leaves; the other 322 use them again, so leaves get no baked shadow of their own.
- `charts='bones'` hangs on this mesh.

## Paint list from the sprite (review 1, point 7)

- Dark band round each thigh below the loincloth, green bands under the knees. Vines as in `vines.py` / `review/a2_vines.png` (lines and widths only, the leaf shapes come with the paint).
- Reddish spots on forearms, belly and shoulder. Yellow on the left waist, right shoulder blade, knee and shin.
- Belt brown, green gem in a red ring, one small green stone on each side of it (modelled). Sheath black with pale lacing. Stalks brown.
- Green leaf paint round both eyes. Loincloth and the close cloth in the tier colour.

## Rows of `actors.yml` (Elf Spearman A, B, C; written on 2026-12-24 by `scripts/bind.py` through `bind_now.sh`)

`walking: Walking`, `run: Running`, `sprint: Sprint`, `stride_length: 1.6995`, `run_stride_length: 3.1027`, `sprint_stride_length: 3.7969`, attack `impact: .767`, attachment
`mm7_m218_spear_opus.glb` on node `Spear`; scale, yaw offset, skins, upper body root and look limits as they are.

## Donor clips (names only in `work/donor_clips.json`, git-ignored; a star there mirrors the clip)

- Stand, walk, run, hit, death, fidget: a guard with a pole weapon in one hand, on the left hand here. Hit arches back and death falls on the back, as on the sprite.
- Sprint: a free running clip, mirrored, stride set to 3.80 m.
- Attack: a giant's two-handed blow, mirrored. He lifts the right knee high and then steps deep into the blow, the middle part of the native attack. The spear's path and both arms are own work after the native frames.

## For the lead: regression case

`game/outdoor/HeadlessOutdoorDiagnostics.cpp` names neither this model nor its monsters today (searched for `m218` and `Elf Spearman`). A case worth adding after the install: `mm7_m218` has the clips
`Walking`, `Running`, `Sprint` and the attachment on `Spear`.

## Install (2026-12-24)

- `scripts/install_all.sh LEAD_SAID_INSTALL`: backup (`backup.py`), both models, `bind_now.sh` (fresh read, only the three rows, eight lines each), old spear's checksums, `validate.sh`.
  Result: source = export, cooked = candidate, 1382 descriptors, 0 refused before and after.
- **Way back: `python3 scripts/backup.py restore`** puts source, cooked model, its textures and the three rows back; other rows stay as they are then. The new spear's files then lie unused.
- `mm7_m218_spear.glb` is unchanged (`backup.py spear`); `rob_druid` seen with it in the game.
- `scripts/installed_files.py`: checksums, git state, old textures no model names any more (12, still in `assets_dev`). Pictures again: `installed_game.sh`, `installed_sheets.py`.

## Reduced levels (2026-12-24, `../opus_wave/REDUCTION_BATCH2.md`): INSTALLED and committed

Installed: `work/reduce/cand/g/mm7_m218.glb` (source sha256 3178b1f455d43664..., cooked c387ec0a3b8d9831...). **`export/mm7_m218.glb` and `lods.sh` alone are the heavier body of the first install: running them and
installing brings the heavier mesh back.** The reduced file is rebuilt byte for byte by `scripts/reduce/final.sh` (needs `work/lod/`). The spear and `actors.yml` were not touched.

| | LOD1 | LOD2 | LOD3 | shadows LOD0/1, 2, 3 | spear |
|---|---|---|---|---|---|
| first install | 5,439 | 2,261 | 1,257 | 1,620, 879, 511 | 114 / 66 / 24 |
| reduced | 4,965 | 1,871 | 987 | 1,139, 684, 414 | the same |

- LOD0, clips, skeleton, tiers: the same bytes. LOD1: head and leaves of the first install; vine faces weigh three times as much, else the paint slides on the skin.
- LOD2: the collapse runs to the 2,030 faces of the first install, then head, hair, band, hands and the ring of faces round them are locked and only the rest goes on (`stay` in `qem.py`, `LODSTAY` in `lods.py`).
  So head, leaves and their pictures are the same bytes and the neck seam is the old one (`scripts/reduce/seam.py`: 0 mm, weights and normals the same in every clip). LOD3: smaller budgets.
- Dropped: a (4,780 / 1,885: vines slid, thinner bush, hair over the band, spear 82 / 48 with a pale lashing), b and c (LOD2 1,637, LOD3 841: step to the level above 14 to 15 % larger), c's LOD1 (4,980: smudge under
  the lip), e's LOD2 (1,872 with weights instead of a lock: the ear's rim broke into dark specks, `work/reduce/sheets/ear_first.png`; now `ear_new.png`).
- The first shadow film (08:00, haze) showed no shadow on the ground and proves nothing; the one that counts is of 11:00.
- **Way back** to the heavier body: `python3 -B scripts/reduce/backup.py restore` (files in `work/before_reduce/`). To the model before the rebuild: `scripts/backup.py restore` (`work/before_install/`).
- Tools in `scripts/reduce/`: `build.sh`, `final.sh`, `f.sh` (film), `cmp.py`, `heat.py`, `zones.py`, `zoom.py`, `moving_sheet.py` (sheets), `gates.sh`, `geomgate.py`, `verify.py`, `seam.py`, `hairskin.py` (scalp through hair),
  `shcmp.py` (shadows), `switch_film.py`, `backup.py`, `install.sh`. Sheets: `work/reduce/sheets/`. Films, test mounts and the frames of the moving run are deleted; the builds of the dropped candidates (`work/reduce/build_*`, `cand/`) are still there.

## New attack: overarm lunge (2026-12-24, `../opus_wave/attack_review/FIX_TASK.md`): INSTALLED 2026-12-24, way back `work/before_attack_install/`

The user: "it should be more of a lunge or stab or something with the spear, pointed to the victim." Candidate `work/attack_fix/mm7_m218.glb` is the installed (reduced) GLB with only the clip `Attack` replaced; proposed
`impact: .867` in `attack_melee` and `attack_ranged` of the three rows (now .767). Sheets, installed above and new below: `review/attack_fix/before_after_{front,side,quarter}.png`; every frame `all_*`, close-ups `close_*`.

- Motion (1.533 s, 46 steps): the spear rises in the left hand beside the ear until the point looks at the victim (.47 s), a short draw back along the shaft, right foot forward (lands .77 s), thrust on the same line with trunk and hips
  (blow .867 s, held to .97 s), back on the same line, down into the stand. The grip never changes, the right hand stays free, no arm crosses the chest.
- Made by `scripts/lunge.py` with the numbers of `scripts/lunge.json` (spear path and direction, hips, trunk, step, shoulder, right arm), then `cloth.py attack`; `clips.sh` runs it after `solve.py`, whose two-handed attack
  (`attack_keys.json`) is only the old version. `tune_lunge.py <seed> <seconds>` climbs from the present numbers, seeds side by side on a copy of the project; keep its limits on the shoulder girdle, without them it drops the shoulder 50 degrees to save the wrist.
- `scripts/attack_glb.py --compact`: puts the clip of `work/frozen/clips.npz` into the installed GLB and compares everything else byte for byte. `scripts/attack_sheets.py <glb> [front,side,quarter | all=<view> | close=<joint>]`: the sheets.
- Do not rebuild the model for this: `export.py` and `lods.sh` would bring the heavier levels back.
- Way back: `work/before_attack_fix/` (clips, frozen clips, scripts, README).

| | installed | new | limit |
|---|---|---|---|
| Shaft off the victim, aim and load / blow | 78 to 83 / 25 degrees | 9 to 11 / 21 | 15 / 22 |
| Sideways part, aim to end of hold | up to 78 | 11 | 12 |
| Tip speed at most, share forward | 8.8 m/s, 69 % | 8.9 m/s, 90 % | 6.5, 85 % |
| Reach, height, off the middle at the blow | 1.44, 1.02, .05 m | 1.81, 1.17, .08 | 1.65, .9 to 1.2, .15 |
| Lowest tip | .06 m | .13 m | .03 |
| Foot lands before the blow | 5 frames | 3 to 4 | 2 to 4 |
| Tip still after the blow | none | 3 frames (4 cm) | 3 |
| Wrists sideways, L / R | 32 / 24 degrees | 25 / 0 | 25, 40 at the blow |

Loincloth of this clip (lead's point, same day): the back piece stood out level behind him from .77 to .93 s. `cloth.py` now simulates it for the attack alone in air that moves along with him, with more damping (`LUNGE`),
and `hang` holds its links at 40 degrees off straight down (they stood at 68 to 89). The front piece and all other clips are the same numbers as before. State before: `work/before_cloth_fix/`.

`gate.py attack`: one line over, loincloth 2.4 mm under the skin, 3 vertices, frame 24 (installed 24.8 mm, 10). `look.py` 45/25 free at all corners.
While he walks the legs and hips come from the gait: the shaft is then 14 to 20 degrees off at the blow (installed 36 to 44) and up to 28 in the aim.

## Left to do

The lead: `cooked_check.py`, `build_ledger.py`, "State" and `HANDOFF.md`. The user: look at him in the game. Leave `work/` as it is until he is accepted, then thin it out by the rules in `../opus_wave/HANDOFF.md`.
