# mm8_m460, the MM8 cleric with staff: hand-over

State (25 Dec 2026): **finished and reduced, approved by the lead, ready for the install.** `export/`, `INSTALL.md` and `proposed_rows.yml` belong together. Mesh and UVs frozen (`work/frozen/`, `work/geo_*.npz`) but for the left half of the face (below). No git writes by the worker; heavy jobs through `heavy3.sh`.

User, 25 Dec: may be installed after the reduction; the lead installs. The worker writes nothing into `assets_dev` or `assets_source`.

Order of work: `opus_wave/BRIEF.md`, `ASTRA_TIPS.md`, `BATCH2_NOTES.md`, `BATCH3_NOTES.md`, `lead_messages/mm8_m460.md` (wins), then this project's `README.md`.

## Round of 25 Dec 2026: staff arm and face
- **Arm:** `clips.py`: Strike and Cast come at the player's chest (hand near the middle line, staff straight ahead), the bent elbow stays outside the shoulder, head level, left arm calm in the wind-up; the clavicle trick is gone. The staff may lie slanted in the hand (up to 20 degrees): `hold()` stores hand to staff in `s.rel` and the joint `Staff` is set from it after `rolls()`; before, `carry()` squared the grip up again.
- **Armhole:** `armhole.py`, called by `warp.py` and `compose.py`: evens the border between bare arm and lining at the right arm (18 points, up to 30 mm), smooths the vest's weights at the edge, shades the skin into the lining (`shade()`), fades the normal map to flat there and trims pale strips the paint projection left on the shoulders. Only the right side: on the hanging left arm the same step folds the skin. `soften.py`: skin under the vest takes the vest's weights. `warp.py` caps every point at four joints, else the GLB differs from the clips by up to 17 mm.
- **Face:** `face.py`: `shape` (slit eyes, lower round hairline), `paint` (one tone, level brows, straight mouth), `fronthair` (strands from the parting across the front bands), `chest`, `mirror_uv` (left half of the face reads the right half's chart: 2.19 instead of 0.96 texels per mm).
- Build before this round, for comparisons: `work/tmp/p11/keep/`. Whole chain: `work/tmp/p11/final.sh`, then `gates.sh`.

## Second round of 25 Dec 2026: the robe trembles (clips only)
- **Where it came from** (stage by stage: `STAGE=1 scripts/clips.py <Clip>`): most of it was there right after the simulation was turned into bone angles, not from the later corrections. 1. In `fit()` a hem bone longer than its height over the floor was pushed along its own short level part, which flipped from side to side: the single points that jumped 90 to 160 mm. 2. The start: the clip was blended from the standing pose, and the mesh corrections were switched on, within 0.10 s. 3. Every knock of a leg against the cloth went through almost unsmoothed (0.8 frames).
- **Now** (`cloth.py`, constants `LOOP`, `ONCE`): the hem slides outwards near the floor; the cloth is smoothed against its own body and delayed by two frames; what the simulation differs from the standing pose at the first frame runs out over 0.36 s; corrections reach over neighbouring frames; feet are also kept behind the last row of the cloth (`HEM`), which no gate measured. Death and Standing came out of that round unchanged.
- **The mesh stays byte for byte:** `scripts/reclip.py <old.glb> work/clips.npz <out.glb>` writes only the turns of `Skirt*`, `Front*`, `Lock*` into the finished GLB and stops if any other joint differs. No compose, no `lods.py` needed for a change of cloth.
- `cl.sh` now takes the frozen rig: `rig_mesh.py` alone gives other weights than `warp.py` and `compose.py` left in it.
- Measure: `wob.py` (same measure as the lead's `robe_wobble.py`, straight from the clips). Film old beside new: `movie_ab.py`. The build before: `work/tmp/p12/old/`.

## Third round of 25 Dec 2026: Jog is no bell, Death does not tremble (clips only)
- `scripts/robe_last.py <out.npz>` is the last step after `clips.py`, for Jog, Death and `Dead` only. It reads `work/robe_in/first.npz` (clips before the calm robe) and `work/robe_in/calm.npz` (output of `clips.py` today). After any new `clips.py` run copy its `work/clips.npz` to `robe_in/calm.npz` and run it again, else Jog is the bell and Death trembles.
- Jog: the first robe's own swing, cut to its two slowest waves over the loop, hung half way between the first and the calm robe's mean shape; feet and floor corrections, each followed by the same cut. Death: the finished angles smoothed in time (locks all the way, robe to frame 14, front cloth in the fall and on landing); after frame 14 the robe keeps its own angles, a smoothed one sank into the floor and left the feet outside.
- `reclip.py ... Jog Death` writes these clips only. Three versions side by side: `movie_n.py`. The build before: `work/tmp/p13/calm/`.
- Correction: the figures "71 mm fore and aft, before 260; knee 57, before 98" of the second round were side to side. Fore and aft it was 64 (first robe 239), knee 63 (88).

## Reduction of 25 Dec 2026
- Levels 10,800 / 3,399 / 1,443 / 873, shadows 1,193 / 992 / 593 / 343, staff 962 / 338 / 191 / 155. They are the defaults of `lods.py` and `build.sh`; how they are made: `README.md`, "Lighter levels".
- Inputs: `work/lod0.glb` (whole LOD0, now with the calm clips), `work/lod/*.npz` (the chosen light triangles), `work/lod_heavy/*.npz` (the heavier ones; eyes, collar and hair of the far levels are taken from them), `work/reduce/seen.npz` and `seen0.npz` (`reduce/seen.py`). The model, scripts and LOD0 before the change: `work/before_reduce/`.
- Proved on 25 Dec 2026: the old `final.sh` gave the approved files byte for byte; the plain `lods.py` resolves to the same settings, inputs, triangle lists and hidden parts as that run (`work/tmp/same_set.py`), and `staff_far.py` gives the approved staff byte for byte. The plain build itself was not run in full after the switch (no heavy jobs then): `heavy3.sh 10 bash scripts/reduce/final.sh` does that and compares with `export/`.
- `scripts/gait_rows.py` runs the gait gate on the rows `bind.py` writes: `gait_gate.py --set scale=` changes nothing, so the older gait results were judged at the old scale 110.6.
- After a change of the mesh, in this order: `LOD_NEW=0 LOD_DIR=work/lod_heavy LOD_OUT=work/tmp/heavy.glb lods.py` with all level names; `seen.py` on that file, once as `seen.npz` and once as `seen0.npz` with `px=.003 el=-35,-12,8,35,65,88`; then `lods.py` with all level names. A change of colours or clips needs none of this.
- Known flaw, accepted: light dots on a fold, Cast at LOD2 from the front.

## Next
The lead installs after `INSTALL.md`. After any new build run `scripts/install_list.py` again, it writes the checksums.

Change colours only: `tune.json`, then `heavy3.sh 10 bash scripts/build.sh compose` (6 min; it does not copy new clips: copy `work/clips.npz` to `work/frozen/clips.npz` first), `heavy3.sh 12 ... lods.py` (without arguments it keeps the collapsed triangles and only bakes the textures again), `verify_glb.py`, `checks.sh export/mm8_m460.glb`, `candidate.sh`, `stop_b.sh`, `stop_b_game.sh <run>`. About 15 minutes in all.
Change a painting: `codex_repaint.sh <set>`, `project.py <set>`, then `build.sh merge`. Paintings do not depend on the UVs.
Change proportions: `warp.py` `SET`, then clips (`cl.sh`), compose, `lods.py` with a new collapse, all gates.
Never run `uv.py` again: the packers give another layout each time.

## Rebuild from nothing
Results go to `work/` (git-ignored). Blender steps run in a heavy slot on this PC (see the note on the second machine under Open).

    bash scripts/s_body.sh ; bash scripts/s_skin.sh                      # body, face, hands
    bash scripts/run.sh "top.py" "skirt.py" "hair.py" "staff.py"         # robe, collar, front cloth, hair, staff
    bash scripts/s_low.sh                                                # game mesh and its pictures, 1 min
    bash scripts/cl.sh [Clip ...]                                        # weights, clips and cloth -> work/clips.npz, 3 min for all
    ../claude_shared/gltf_venv/bin/python scripts/gate.py                # mesh tests on every frame
    bash scripts/stop_a2.sh ; bash scripts/checks.sh                     # review pictures and film; plain GLB and shared checks

After an edit wait 15 to 20 s before a run on the second machine, it may read the old file.

## Open
- `gate.py` does not see an arm that cuts through the armhole (it only watches skin that is covered at rest). Found by eye in Cast and Strike, repaired in `rig_mesh.py`; look at it again after every change of weights or arm paths.
- Walking and running the staff's lower end passes close to the skirt; it does not touch it.
- For the lead: the new name of the staff file in the regression case.
- Paint: a faint step in tone at the right upper arm. LOD3 forced close up: ragged V edge, notched armhole.
- A corpse is not tilted to the ground by the game: on a slope the head can lie in the earth (Ravenshore beach, the old model's staff too). On a flat floor it lies right (`review/B_ingame_corpse_near.png`).
- `beside.py <run>` makes `review/B_tiers_beside_sprites.png` and `review/B_cast_compare.png` after `stop_b.sh` and `stop_b_game.sh <run>`.
- **Second machine** (its disk filled on 24 Dec 2026, 14:05; works again since 15:35): allowed for renders and checks only. **The model is always built on this PC**: the two machines gave different meshes in 5 parts (hair up to 8.2 mm, right hand 4.4 mm, the rest under 0.5 mm), cause not found. Files written through it on 24 Dec between 13:00 and 15:35 are suspect; none is in use here, everything was built again on this PC. `scripts/any.sh` stays local unless `SERVER=1`.
- Cast is again the gesture the user accepted earlier. Films from the same camera: `review/B_ingame_cast.png`, `review/B_ingame_cast_old.png`; side by side `review/B_cast_compare.png`.
- Sprite, first and second round at equal height: `cmpall.py` -> `review/B_compare.png`.

## Installed 25 Dec 2026 by the lead (11:11)

- Body `e9d66a88...`, staff `mm8_m460_staff_opus.glb` `ec677327...`, three rows (`Cleric (human male) A` to `C`, scale 104.9) in `assets_dev/worlds/mm8/models/actors.yml`.
- Way back: `tools/install_model.py` on the saved source GLBs in `work/before_install/assets_source/`, plus the three old rows from the saved `actors.yml`. Do not copy the saved runtime GLB back: a game build deletes the old cooked textures.
- Checked: every cooked texture present, both walk gates passed on the live rows. Game run and regression case `mm8_cleric_actor_models_keep_tiers_roles_and_staff_cast`: see `opus_wave/REDUCTION_BATCH3.md`.
- Scale 103.8 raised to 104.9 after the install: the regression case measures the coarsest level, whose hem ends 1 unit above the floor (184.6 at 103.8, limit 185); the sprite is 188.
