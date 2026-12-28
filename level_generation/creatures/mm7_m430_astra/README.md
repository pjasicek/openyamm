# mm7_m430_astra: MM7 wight (Wight A, B, C), rebuilt by hand in Blender

Lead F with one Astra worker (Codex `gpt-6.3-astra`, xhigh), started 2026-12-26. Rules: `../opus_wave/BATCH6_NOTES.md`. Task and reviews: `../opus_wave/lead_messages/mm7_m430.md`. Installed 27 December 2026 and committed 28 December on the user's word.

**A Claude worker reworks the model since 26 December 2026** (`CLAUDE_FIXES.md`, `HANDOFF.md`); the package below is the state before that. **STOP B3 accepted by lead F on 26 December 2026**; `ready/` waits for the user, not installed. See `review/stopB3/REPORT.md`. The verified S5 package and original head colour map are in `work/s6/`.

| Step | State | Files |
|---|---|---|
| Set-up, task | done 26 Dec | `lead_briefs/S1.md`, `review/lead_native/` |
| STOP A (shape, rig, clips) | Claude round: STOP A2 (grey) reviewed 26 Dec: robe, pose, clips accepted with corrections, body goes to UVs and paint; head and hair once more, picture stop A3 (lead_messages/mm7_m430.md, last section); then STOP B; not installed | `review/stopA/REPORT.md` |
| STOP A2 (lead review) | 16 points addressed. Stopped for lead review. | `lead_briefs/S2.md`, `review/stopA2/` |
| S3 | Eleven revisions and gates run. Stopped before UV freeze at point 3. | `lead_briefs/S3.md`, `review/stopB/` |
| STOP B (textures, LODs, game pictures) | Reviewed 26 Dec. S5 follows ten paint and strand notes. | `review/stopB/REPORT4.md` |
| STOP B2 | Ten revisions accepted. Three local head paint notes followed. | `review/stopB2/REPORT.md` |
| STOP B3 | Three head corrections complete. Candidate and verified hashes in `ready/`. | `review/stopB3/REPORT.md` |
| Claude round, STOP A (shape and four clips, grey) | Done 26 Dec, waits for lead F. New hem, sleeve ends, rope, hair, limb widths; new Attack, Hit, Death. Not painted. | `CLAUDE_FIXES.md`, `review/claude/stopA/`, `claude/` |
| Claude round, STOP A2 (head, hair, upper robe, skirt, posture, all clips, grey) | Done 26 Dec. Skull instead of a face, hair that lies on the back, draped robe, uneven folds, upright stance, knee push in the gaits, new follow-through in Attack. Near model 11,982 triangles. Not painted. Reviewed. | `CLAUDE_FIXES.md` F19 to F41, `review/claude/stopA2/`, `claude/` |
| Claude round, STOP A3 (mummified head, thin hair, collar, sleeve tails, after the hit, grey) | Done 26 Dec, waits for lead F (head and hair only; the body points 5 to 9 are done as well). Near model 11,517 triangles. Not painted. | `CLAUDE_FIXES.md` F41 to F54, `review/claude/stopA3/`, `claude/` |
| Claude round, A4 state (head once more, collar, sleeves, corpse on the floor, grey) | Done 27 Dec, no stop: released by gates (user wants it faster). 11,948 triangles. | `CLAUDE_FIXES.md` F55 to F82, `review/claude/stopA4/` |
| Claude round, STOP B (UVs, paint, near model) | Done 27 Dec, waits for lead F. Near model 11,948 triangles in `ready/`, no far levels, not installed. | `CLAUDE_FIXES.md` F83 to F88, `review/claude/stopB/` |
| Claude round, STOP E (final review repaired, far levels, shadows) | Done 27 Dec, waits for lead F. 11,993 / 3,924 / 1,571 / 888, shadows 1,204 / 954 / 590 / 323. Complete `ready/`, not installed. | `CLAUDE_FIXES.md` F89 to F98, `review/claude/stopE/` |
| Shown to the user | open | |

Session id: `01a2b070-882b-7172-8c7f-3b1e2305df8d` (also in `work/session_id`). Rounds: `../opus_wave/leadf_run.sh mm7_m430 <round> <brief>`; log `astra_run_s<round>.log`, PID `astra_s<round>.pid`, last answer `astra_last_message_s<round>.md`.

The prior walking repair rules out lifting the hem with the skirt bones. Keep the 45°/25° look envelope and the live 1.82/2.399/3.795 m stride targets. The shared dagger stays untouched.

## Known (small, not worked on)

- Sleeve openings are still wider than on the sprite; the shape was left. The lining is dark cloth in the colour of each look (F99). With the knife arm raised a small sliver of the outer sleeve pokes through it. LOD1 has a dark mark on the crown from behind.
- A narrow light fold of the outer sleeve comes through the lining of the dagger sleeve (Attack frames 15 to 17); in Attack frame 20 the sleeve touches the blade.
- Death frame 17: one sleeve end passes up to 55 mm through the robe while both fly; one or two frames.
- Short dark edge at the hair line at the back of the skull while he falls.
- Shoulders from the side about 20 % less deep than on the sprite; little rise and sway in the walk.
- By day the skull is brighter than the sprite, in the dungeon the robes are darker (red the darkest). One grade cannot meet both lights (`claude/gamelum.py`).
- LOD3 has no separate claws, only dark finger ends (under 80 pixels a claw is less than one pixel). Enlarged, LOD2 and LOD3 show coarse fists and a dark slit at the V of the collar.

## Rebuild of the painted model

Near model: `python3 -B claude/paint.py compose` (grade from `claude/tune.json`), `python3 -B claude/export.py`. Far levels after a change of shape or paint: `bash claude/far.sh` (3 minutes, packs the atlases anew); after a change of paint only: `claude/far.py`, `claude/export.py`. Shadows: `claude/mesh.py 6 7`; the two larger ones (`work/claude/mesh4.npz`, `mesh5.npz`) are kept as they are, a rebuild today gives the same counts but hem points that fit the near model worse (7 instead of 4 mm on average).
Clips: `claude/clipset.py <clip...>` (other clips stay as in `work/claude/frozen1/anim.glb`), `claude/write.py`, then `claude/allgates.sh <folder>`; afterwards copy `work/claude/anim.glb` to `work/claude/frozen/`.
Into the game: copy `work/claude/paint.glb` to `ready/mm7_m430.glb`, renew `ready/sha256.txt`, `bash claude/cand.sh day dungeon "day_fight --fight" "lod1 --lod=1"`, `claude/final_gates.sh`, `claude/gameboard.py`, `claude/pointboards.py`; at the end `scripts/clean_game.py`.
Never run `mesh.py 0`, `hidden.py` or `uv.py`: they change the order of the triangles and break the UVs of the near model. `work/claude/frozen1/` is the state of STOP B; `final1_mesh.py` makes today's near model from it.

## Check for folded cloth (also for other projects)

`python3 -B claude/turned.py` prints for every clip how much of a cuff or of a hanging sleeve end is turned inside out or folded onto itself, as a share of its area, with the worst frame and the number of frames over 10 %. A triangle counts as folded when its real normal in the frame looks against the normal the game lights it with (the rest normal, moved by the weights); the game draws it dark. It found the sleeve tail that folded at the hit (41 %, now 2 %) and shows in a minute what a film shows only at full size. For another creature copy the file and `claude/posed.py` into its project and change the part names in the list `('LCuff','RCuff','LTails','RTails')` and the loose joint `CuffR` that is only used to count the frames. Aim: at most 5 %, no frame over 10 %.

## What reads at ten metres

1. A narrow, tall column leans out over a trailing skirt.
2. The outer hem spreads about half his height and breaks into fingers of cloth.
3. Dark irregular gaps puncture those folds above floor level.
4. No shoes interrupt the line even at the fastest glide.
5. The large bald forehead sits above a paired black scowl and tiny nasal opening.
6. Silver hair tapers between the shoulder blades, barely visible beside the neck.
7. Pale collarbones stand out in the deep V of the tier-coloured robe.
8. A thin knotted cord pinches the waist between two heavy drooping cuffs.
9. A loose claw reaches ahead on his left while the other fist grips a black hilt.
10. The straight blade hangs red point down, then sweeps overhead before the dive.

## Motion study

Run `scripts/donors.py` with the lead F wrapper. The key map stays in `work/keys.json`. Front and side auditions are in `review/stopA2/audition[0-2].jpg`. Red is the proxy reverse grip, before its wrist solve.

| Roles | Rig | Decision |
|---|---|---|
| Standing, Fidget, Hit | MM9 Ghost S, I, H | Breathing and slow drift, a listening tilt and knife inspection, broad recoil. |
| Walking, Running, Jog, Sprint | MM9 Ghost F with LoMM Lich L | The floating donor leans through a whole cycle. Keep the walker's alternating shoulders. Banshee G sits upright and the old walk leaves the hands down. |
| Attack | LoMM Lich A | Highest wrist and 67 cm of head travel. Wight B reaches high but stays upright. Monk C/D slash across, Ghost E lacks lift and O keeps its wrist below the crown. Fit the free arm and reverse grip separately. |
| Death, Dead | Installed fall Z | The back landing fits better than the sideways Lich K or unfinished Banshee J. Smooth the dive, spread the arms and collapse the skirt. |

## S6 candidate · 26 December

Only the head base colour changed. The soft shadow at the jaw samples the neck edge, the cheeks carry fine detail from the S4 portrait and the short strands behind the ears are grey. The side mean remains 140/144/132. `review/stopB3/` contains the six-angle head board, daylight picture, GLB check, byte comparison, colour measurement and checksums. The candidate is in `ready/`. No installation.

Keep `work/s6/` as the S5 baseline. With the existing frozen inputs, textures and private S5 cook in `work/cand/`, the S6 rebuild command is

```sh
env LOCAL=1 /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/leadf_heavy.sh mm7_m430 6 env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/work/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONPATH=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts/s6.sh
```

`head6.py` reads the backed-up colour PNG and packs just the Wight. `proof6.py` compares the result with S5. `head6_views.py` and `side6.py` use the ready pair. The single daylight run uses the private mirror. Remove that mirror after verifying the capture with `scripts/clean_game.py` through the same wrapper. The S5 build below is historical and would replace the S6 head texture.

## S5 candidate · 26 December (historical)

Start with `review/stopB2/REPORT.md` for the colour table, details of the ten revisions, the limits of the comparison and the delivery files. All pictures in that directory use the revised pair except the labelled native and installed references. The `ready/` source pair, nine-line actor proposal and hashes are local to this project. The installed model, actor rows, approved S4 evidence and lead film remain untouched.

S5 reuses the Codex sheets, projected samples, sculpt normal bake and nine frozen UV maps. The grade in `scripts/finish_paint.py` removes the old temple and wrist shadows, corrects the bone, robe, cords, nails, sockets and blood, and gives the outside of the hair core a silver finish. `far_paint.py` carries the inner and outer hair colours through reduction and filters the last sockets. `retouch.py` applies the two allowed position changes at packing time so the original projection geometry and UVs stay intact. All 10 clips, 85 joints, index buffers, weights, shared tier masks and texture dimensions are unchanged. Body 11944 / 3908 / 1578 / 898 triangles, shadows 1189 / 986 / 579 / 329 and dagger 354 / 176 / 88 / 42. The position checks compare against both the welded source and the actual S4 candidate in `work/s5/`.

### Reproduce S5 from the frozen inputs

Use the local wrapper and environment in the example below, changing the cap and final script for each step. Pass each script by absolute path. Keep the prior S4 pair and receipt in `work/s5/`. Leave the original meshes in `export/` and the images in `work/s4/` as they are.

```sh
env LOCAL=1 /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/leadf_heavy.sh mm7_m430 12 env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/work/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONPATH=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts/s5paint.sh
```

1. `s5paint.sh` (12 GB) rebuilds the near and far maps and GLBs, then verifies each triangle against the frozen UV and bind data.
2. `compare4.sh` (8 GB) renders the native, installed and candidate panels. `s4gates.sh` (12 GB) reruns the geometry, motion, colour and visibility checks, including the direct S4 comparison.
3. `s4films.sh` (10 GB) and `supplement.sh` (8 GB) produce close views, every clip, the hair and wrist strips and the Blender inspection file `work/wight_s5.blend`. The reused review scripts now target `review/stopB2/`.
4. `final_game.sh` (6 GB) cooks the pair into `work/cand/`, applies the actor proposal there, builds the private mirror and captures the comparisons. Run `python3 -B` with `scripts/receipt.py` through the same wrapper for verification and checksums, then `scripts/clean_game.py` to remove that mirror.

The remaining sections describe earlier rounds.

## S4 candidate · 26 December (historical)

**Stopped at STOP B.** Read `review/stopB/REPORT4.md` for the gates, absolute paths and residuals. The visible exception is the opening between neck and hair during Death 32–35. The adjacent-level mean error exceeds the 10% warning in 24 of 24 comparisons. A few isolated culling samples remain. The Blender visibility test has zero holes in 20,865,808 rays. The private game produced 106 frames and its temporary mirror has been removed. The frozen UVs, three Codex sheets, proof of geometry identity and 13 capture logs are preserved. No Meshy spend.

| Package file | SHA-256 |
|---|---|
| mm7_m430.glb | `e8e56a85c811b7476cb24002ea0e4ef7ed37cebcc8310de328f471b429c8b85b` |
| mm7_m430_dagger_astra.glb | `7301c07855bdd05f358dcc1023f078cb789f9ad5b619a5978a568e341f183aff` |
| actors_rows.patch | `c326053105c571353066d5dbcc4e9ef74271636ec9e9d707600510f58c54bee2` |

Work here only. The actor is `ready/mm7_m430.glb` with a separate reverse-grip `ready/mm7_m430_dagger_astra.glb`. The two files in `export/` retain the untextured, material-labelled surfaces used by the bake. The old dagger remains bound to three Rise of Baa actors. The proposed `ready/actors_rows.patch` changes the dagger and the melee and ranged impact times on Wight A, B and C only. The ten actions, their timing and the proposed 0.600 s event are listed below. No build, install or Git write.

| Surface | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Body | 11944 | 3908 | 1578 | 898 |
| Shadow | 1189 | 986 | 579 | 329 |
| Knife | 354 | 176 | 88 | 42 |

`crown.py` replaces the temporary decimation guides in `shape.py` after the distance meshes are fitted. It rounds both socket rims, tucks the lip and nasal edge in, and builds a single closed 124-triangle underlayer, nine swept locks with 14 rings each and four thin dark temple strands. `motion.py` distributes the turn through the hair. The maximum adjacent bend at rest is 19.40° and in motion 28.72°. The new locks have five sides, preserving the accepted throat and skirt lining. The 85-joint animation has up to four influences. `far.py` recuts the distant sockets and builds closed simplified forms for the hanging details. `export.py` keeps four local skirt rails in the coarse skins. The shadows are independent reduced surfaces. The distant colour maps sample the corresponding painted part with a prefilter. At levels 2 and 3, the back of the inner volume also carries the colour of the lost locks.

### S4 rebuild

Use the model wrapper in front of each job, one job at a time. For example, a local game check from the existing package uses the following command.

```sh
env LOCAL=1 /home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/leadf_heavy.sh mm7_m430 6 env PYTHONDONTWRITEBYTECODE=1 TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/work/tmp OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 PYTHONPATH=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/scripts/final_game.sh
```

All names in this list are under `scripts/`. Use the same wrapper with the indicated memory cap and `python3 -B` for Python files or `bash` for shell files.

1. For a full geometry rebuild, keep the S3 Blender inputs described below. `a4.sh` (6 GB) reads the saved meshes, writes the clay exports, checks hair and attachments and renders the high comparison. The input for the freeze is this clay pair, with the separate knife in socket space.
2. Keep the existing nine maps in `work/frozen/`. The original sequence was `unwrap.sh` (6), `guides.sh` (6), `bake.sh` (12). PartUV and Sparrow packed head, body and dagger. xatlas packed the independent lower levels in millimetres. The frozen manifest includes bind geometry and camera inputs. Repacking requires new paint verification.
3. Three Codex imagegen sheets and their prompts are preserved under `work/s4/`. `project.sh` (12) asserts the frozen inputs and reprojects those sheets. `paint.sh` (12) reads palettes 111 to 113 and applies occlusion, the sculpt normal bake, matte cloth and specular maps, then resamples the lower levels. `pack.py` (6) writes the two source GLBs into `ready/`. The approved animation and bind data are copied directly from the clay GLB. The receipt is in `review/stopB/final/identity.txt`. Imagegen succeeded. No Meshy use.
4. `s4gates.sh` (12), `s4films.sh` (10), `supplement.sh` (8) and `compare4.sh` (8) use the ready pair. `work/wight_s4.blend` is the action inspection scene. `work/sculpt.blend` is the detailed comparison scene. `final_game.sh` (6, local) cooks only this pair and mounts it with the proposed actor rows in the private game. `receipt.py` checks the frozen inputs, actor patch, game source, gates and boards before writing `ready/sha256.txt`. Use `index4.py` to refresh the paths and `clean_game.py` to remove only this project's temporary private mirror after checking the captures. Keep the separate lead film directory untouched.

The next sections record earlier decisions. Their stop points and file roles are historical.

## S3 stopped before UV freeze

The wrap now runs over each elbow and returns down the inside of the cuff. Five joints carry the bend and roll on each side. The lower edge slides farther toward the elbow as the arm rises. An early version turned the lining inside out, especially on the lowest reduction. The later one shears along the forearm, with separate closed rings on the coarse return. The MPFB skin continues under the moving lip. Both wrists stay seated through 414 poses, with zero open sleeve seams. The four-level visibility probe found 0 holes in 20,885,262 rays. A second raster check found five isolated differences outside the sleeves.

The two distant faces now have eye rims cut into the same cheek surface. The nape and collar carry separate hair controls. The earlier Death skirt squeezed too soon and the cord cut through it. The skirt now settles over six frames near landing. The point on the stab remains 21 mm off centre and the hand reaches 7.8 head heights/s. The GLBs and both Blender scenes now reflect S3.

The stop decision and full evidence are in `review/stopB/REPORT.md`. Start with `nape.jpg` and `a3_head.png`. On Standing 57 the closest part of a cross-section between two rings of lock 8 still sits at least 30.685 mm off the body. The limit is 20 mm. Looking only at the rings misses this bridge. In Sprint the free ends turn by 36.21° from their resting direction in profile, including torso lean. There is no UV release or ready package.

### Reproduce S3

Use `../opus_wave/leadf_heavy.sh mm7_m430 6` for each job, with absolute paths and `TMPDIR` set to this project's `work/tmp`. Use the local lane for the live workspace. Run Blender headlessly on `scripts/shape.py` as in `scripts/build.sh`, then run `bash` on `scripts/review3.sh`. This refreshes the motion sources, export, probes, film strips and comparisons, and both Blender scenes. The latter script works from the saved geometry and does not invoke shape generation. The final run was interrupted in the spare stride check. I reran that check and both Blender stages against the same exports. `scripts/audit.py` checks output integrity and reports the nape hold separately.

The S3 body has 11,980 / 3,898 / 1,506 / 890 triangles and 85 joints. Shadows have 1,193 / 988 / 581 / 309. The separate knife retains 354 / 176 / 88 / 42. The earlier sections below describe prior rounds.

## S2 review

Open `review/stopA2/REPORT.md` for the newly rendered clay pair, gate tables and remaining issues. Start with `comparison.jpg` for the native actor, live Wight and new shape at equal height. The live column samples the existing diffuse map per triangle. `head_before_after.jpg` and `shoulders_before_after.jpg` use the S1 views alongside the new ones. The head and chest now have a longer lower face and a lower, forward head pivot inside the cowl. The shoulder wrap and both upper sleeves share a single closed surface. Each cuff carries a broad hanging point and three narrower shreds.

The glides use a travelling bend between belt and floor. For the fall, the front and back skirt joints draw the two sides together and keep the lower edge closed. The cord ends each have their own pivot. The stab leads with the hips, folds at the waist, then drives the hand down beyond the head. The fast hand reaches 7.8 head heights/s. The movie and measurements use the attachment on the exported GLB.

The A2 body had 11,994 / 3,966 / 1,584 / 854 triangles and 69 joints. The shadow counts are 1,183 / 981 / 573 / 305 and the knife has 354 / 176 / 88 / 42. The first reductions opened folds when the skirt collapsed. Recomputing each reduced vertex from its four enclosing guides and closing the coarse cord and shreds brought the four visibility checks to zero holes. The arm probe now reports zero overlaps. The remaining review concerns are the arm reach and loose hair in profile, the cuff volume on landing, the nine small material patches and the faster skirt pull in Attack. No UV freeze, actor edits, installation or game run.

## S1 review

Open `review/stopA/REPORT.md` for the indexed pictures, motion and contact tables, early passes and remaining issues. The biggest differences from the native views are the arm reach in profile, shoulders and cuffs in front, and the fairly straight fall. The cord ends stand up slightly on the corpse. The right upper sleeve overlaps the wrap at its seam. The S1 pictures remain in place. The exports and both Blender scenes now reflect S2.

## S1 build notes

The lead added the continuous skin and detailed sculpt requirement while the first export was being checked. The updated shape uses the CC0 MPFB rig and skin dump under mm7_m422_opus/work as an anatomy source. Its exposed regions are refitted to the Wight's measurements and weapon. The first export and gate numbers below are development history.

The first bound mesh had 11,668 triangles and 67 joints. `review/stopA/early_*.txt` preserves the first walk and attack test. Sprint measured 3.022 m and the attack had 15.3 mm p95 robe residual. Revised hidden stride and cloth lag brought those to 3.776 m and 9.6 mm. The turned-in lining now closes each tear and the floor. That first finished robe brought the body to 11,868 triangles. The subsequent MPFB revision has 11,916. A wider left arm and small neck lift cleared initial chin overlap of 4.4 mm during Attack and 2.8 mm in Fidget. The right palm spans all four finger roots. The hanging strips swing from inside the cuffs, keeping their roots seated through the wrist roll.

## Reproduce S2

Use these absolute commands with the lead F wrapper. Wait for one step to finish before starting the next. The scripts only write here. `work/keys.json` contains the exact local clip picks. The scratch Blender scene is imported from the clay files, with the separate weapon attached and the Attack timeline marked. The generating sources are `anatomy.py`, `shape.py`, `motion.py`, `far.py` and `export.py`. The unpainted sculpt uses `sculpt.py` and `detail_scene.py`. Their CC0 inputs are the MPFB body dump, body joints and guard loop IDs from the local mm7_m422_opus project. The Wight uses its own skull, grip, robe and motion. The anatomical pass replaces all former skin pieces. The current head and chest have 145,918 points and the right and left hands have 46,792 and 57,722. The reduced skin has one closed part per region, tested by `roots.py`. Lowering the ends of the cord and compressing the fall to 44 frames bring it closer to the native pace.

```bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra
export LOCAL=1
${P%/*}/opus_wave/leadf_heavy.sh mm7_m430 6 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 python3 -B "$P/scripts/donors.py"
${P%/*}/opus_wave/leadf_heavy.sh mm7_m430 6 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 bash "$P/scripts/build.sh"
${P%/*}/opus_wave/leadf_heavy.sh mm7_m430 6 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 bash "$P/scripts/finish.sh"
${P%/*}/opus_wave/leadf_heavy.sh mm7_m430 6 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 bash "$P/scripts/blender_checks.sh"
${P%/*}/opus_wave/leadf_heavy.sh mm7_m430 6 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 bash "$P/scripts/detailed.sh"
${P%/*}/opus_wave/leadf_heavy.sh mm7_m430 6 env TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 bash "$P/scripts/review.sh"
python3 -B "$P/scripts/audit.py"
```

For a motion-only change use `recheck.sh` in place of `build.sh`. Keep the initial measurements for comparison. Probes in `work/probes/` are private copies staged by `tools.py`. The rendering and FK helpers are local copies of the wave tools with the paths, pose sampling, grip orientation and material response adapted here. `review/stopA2/REPORT.md` is the index to the pictures and gate logs.

## For the lead: regression case

The S4 review pair is in `ready/`, mesh `Wight`, attachment `Dagger` on `B_R_Hand`, `Knife` in `mm7_m430_dagger_astra.glb`. Keep Wight A / B / C (421–423), 111.3 scale, z offset 0. Eye tracking on `B_Neck` and `B_Head`, yaw ±45°, pitch ±25°. No rows edited. Test full body for the dive, since a mask starting at `B_Spine` would discard hip travel and skirt lag. Preserve the old knife for the three Rise of Baa bindings.

| Role | Clip | Seconds | Donor and decision |
|---|---|---:|---|
| Idle | Standing | 3.000 | MM9 ghost S, quiet suspended breathing |
| Wander | Walking | 1.000 | MM9 ghost F plus LoMM lich L, slight alternate shoulder drop, 1.820 m |
| Chase | Jog | 0.700 | F plus L, deeper lean at 2.399 m |
| Fast chase | Sprint | 0.560 | F plus L, strongest streaming hem at 3.795 m |
| Spare | Running | 0.733 | F plus L, retained at 2.399 m, unbound |
| Melee, ranged, cast | Attack | 1.500 | LoMM lich A, reach overhead with own reverse grip and diving stab, **0.600 s** impact (frame 18), both hands solved |
| Recoil | Hit | 0.500 | MM9 ghost H, open arms, hips retreat |
| Gesture | Fidget | 3.000 | MM9 ghost I, listening tilt followed by lifting and turning the knife |
| Fall | Death | 1.467 | Live Wight fall Z, chest first, air leaving skirt, head turning onto the floor |
| Remains | Dead | 1.000 | Last pose of Z held on the floor |

The native four action frames give 0.500 s. The proposed impact replaces 0.862 s if approved. Render the first 0.600 s at 1.20× and recovery at 1×. The front-view movie uses that schedule. Watch the hilt pass behind the head in profile and the point aim down the middle. At the end of Death check the dark floor under the tips, and the arm on the knife side at the instant the shreds swing past. The old regression coverage is `mm6_mm7_mm8_actor_models_build_every_binding`. No scenario run on the clay pair.
