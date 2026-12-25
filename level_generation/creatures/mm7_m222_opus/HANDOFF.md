# Hand-off mm7_m222

**User, 25 Dec: may be installed after the reduction; the lead installs** (`INSTALL.md`). A worker still puts nothing into `assets_dev` or `assets_source`.
Game pictures only with the candidate from `work/cand` (`candidate.sh`, `ingame.py --cand`); both only read `assets_dev`. `work/logs/live_files.txt` holds the checksums of the live files.

**Fewer triangles (2026-12-25): done, in `export/`.** Counts and how the levels are built: `README.md`, "Levels". The files before it are in `work/before_reduce/`. Sheets: `work/reduce/sheets/`.
`work/cand`, `review/stop_b/` and the viewer's copies made before 25 Dec, 11:00 still show the heavy levels: run `candidate.sh` first.

**Attack rejected by the user (2026-12-25, no energy) and made anew the same day; the user accepted looks and clips on 25 Dec.** Only the clip changed: mesh, UVs, paint and the other eight clips are the same (checked array by array). Keys `scripts/attack_keys.json`, code `scripts/attack.py` and `hang.plate_over`; the frozen clips in `work/frozen` and `work/frozen_before_hem` hold the new attack. The rejected clip: `work/clips_attack1.npz`; tables `work/logs/energy_before.txt`, `energy_after.txt`; pictures `review/attack2_side.png`, `attack2_player.png`, `attack2_film.gif`. The checksums below and in `INSTALL.md` are those of the new build.

**STOP B accepted, last paint-only round built (2026-12-24, 18:45).** Final files, all built here: `export/mm7_m222.glb`, `export/mm7_m222_sword_opus.glb` (sums in `INSTALL.md` and `work/logs/export_sums.txt`; those of STOP B in `export_sums_stop_b.txt`), cooked in `work/cand`. Gates in `work/logs/gates.log`, pictures in `review/stop_b`. Film frames were deleted after the sheets; `scripts/stop_b_game.sh sb` makes them again.
That round changed: hip plates as cast gold by rule (`rules.tasset`, `rules.relief`, entry `tasset` in `tune.json`; the baked fine ribs are no longer used there), four gold studs on the helmet front (`studs`, `stud` in entry `helmet`), hair of tier A (`tiers`). Mesh, UVs, clips and far levels are those of STOP B. One colour correction was made after the first game run: in the game the pale gold turned ivory with too dark grooves, so mid tone and grooves were made warmer and lighter.
Colour only: `PAINT_ONLY=1 bash scripts/after_pause.sh`. Whole rebuild from the accepted mesh to the sheets: `bash scripts/after_pause.sh` (about 13 min), then `beside_sprite.py`.
Known, left as they are: at LOD3 single sky pixels still show at the collar and in the death, as in the old level (fewer over all frames).

`scripts/hem.py` moves corners of the arm band in `work/frozen` (hem onto one plane, at most 6.6 mm; five corners raised at most 2 mm, because the arm stood 1.9 mm over the band behind). UVs, triangles and weights stay. `after_pause.sh` keeps the accepted files in `work/frozen_before_hem` and always starts from them.

Read `README.md` first, then the lead's answer in `../opus_wave/lead_messages/mm7_m222.md`.

## Next

1. Changes the lead or the user asks for. Colour only: README steps 9 to 12. Mesh: from step 1, with new UVs and new paintings.
2. Install (the lead): `tools/install_model.py` for both GLBs, `scripts/bind.py` shows the rows of `actors.yml` (tried on a copy only). The old `mm7_m222_sword.glb` stays.
3. Before that compare the live files: `sha256sum -c work/logs/live_files.txt` (not `live_before.txt`: its `-` line makes sha256sum wait for input).

## Traps found here

- The bench server sees files over sshfs with a cache: a script changed here a few seconds ago may still run there in its old form. Wait 20 s after an edit and check that the printed numbers moved.
- `clips.sh` runs `rig.py` but not `low.py`: run `low.py` first when clothes changed.
- After `attack.py` alone the plate, tassets, hair and scabbard of the attack are stale: `hang.py attack` twice.
- Arms over the helmet: count the elbow's swing from the path of the arm (`motion.carried`), not from "down", or it flips by 150 degrees. Lead the free hand as if it held a bar of its own, or it flips when it joins the hilt.
- The gates say nothing about energy. Look at `energy.py` and at old against new side by side.
- `solve.py` alone leaves Death and the hanging parts stale; run the whole `clips.sh`.
- Death: hips and legs must go over into the resting pose before the trunk (`SEAT`, `UPPER` in `death.py`), and the right arm may not carry the body, or the legs swing up in the air.
- The scabbard's low end has to stay behind the left elbow (y at least .14), or the cuff goes through it in every clip.
- Check openings against a magenta background with culling (`work/tmp/holes.py`): the see-through count alone did not show where they were.
- The mean of the lids' rim is not the eyeball: `headgear.ball` fits it, or the balls sink in or poke through the lids.
- Plate against sleeve: signed distances fail beside open hems. Real cuts in the cost (`hang.cutn`) solved it.
- The game's light is cooler than the preview: gold and skin need warmer targets than they seem to need in `gv.py`. Judge colours in the game.
- `compose.py` must not run while `lods.py` runs: both use `work/maps`.
- Rings painted in two views must not be blended (`project.py`: one picture wins on mail and trunks); where no picture sees the mail squarely, `rules.py` lays a swatch cut from the front picture.
- Green paint on the bare arm hid that the arm came through the band. After cleaning colours look at the clay picture again.
- To try colour rules without touching the build: `M222_PAINT`, `M222_MAPS` (results), `M222_MESH` (mesh for `tv.py`), `BVH_SO` (library for the server).
- The colour ramps of the tiers are centred on the median of the region: dark lining in the region makes every tier too bright. Measure the outer hair only (`compose.py`).
- Highlights on the mail need lights that also reach upright surfaces (`rules.mail`, z .5); lamps from above left the chest an even grey in the game.

## Installed 25 Dec 2026 by the lead

- Body `236b6e06...`, sword `mm7_m222_sword_opus.glb` `2d3fe999...`, three rows (`Fighter Chain A` to `C`) in `assets_dev/worlds/mm7/models/actors.yml`. Back: `work/before_install/` (the old sword file is still installed too).
- Checked: every cooked texture present, foot-slip and speed gate passed for all tiers in both rulesets, head and sway gate ok, standing height 160.9 (old model 163.8), standing and fighting in the game without load errors (`review/ingame/inst`, `inst_fight`).
- No regression case names her; co-op uses `Fighter Chain A` by its name for women warriors and gets the new body.
