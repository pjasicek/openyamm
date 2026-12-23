# Handoff: MM7 goblin soldier `mm7_m246`, installed 2026-12-23

The work is finished up to the user's verdict. `README.md` describes the project, its steps, gates and lessons. Nothing is running.

## Far levels and shadows reduced, 2026-12-23 (installed, accepted by the lead)

- Colour LOD0 11,960 (byte-identical), LOD1 6,043 -> 4,773, LOD2 4,171 -> 2,988, LOD3 1,841 -> 1,509. Shadow meshes 11,175 / 5,586 / 3,148 / 1,325 -> 4,400 / 2,303 / 1,095 / 511. Sword 506 / 250 / 110 / 94 -> 506 / 180 / 77 / 53.
- Installed: `export/mm7_m246.glb` (sha256 2832f5ec...) and `export/mm7_m246_sword.glb` (d636834b...); no `actors.yml` change. **Way back:** `scripts/reduce/install_reduced.sh back` installs the two sources of `work/reduce/before/` (`SHA256SUMS`; cooked files and textures are in its `assets_dev/`).
- **Body installed again the same day with joined shadow vertices** (sha256 53b72723...; 9,063 -> 6,145 in the four shadow meshes, no triangle changed, colour meshes byte for byte; `opus_wave/merge_shadow_doubles.py`). `scripts/reduce/install_joined.sh back` goes one step back (`work/reduce/before_join/`); `install_reduced.sh back` goes back to the state before the reduction.
- **Rebuilding with `build.sh`, `lods.sh` or `stance.sh` brings the heavier mesh back.** After any of them run `scripts/reduce/final.sh p <name>` (far plan `work/reduce/p/plan.json`, LOD1 `work/reduce/near3.npz`), then the gates and films.
- LOD0 stays: with at most 1 mm and 10 degrees of change 1 % of its triangles can go, with 2 mm and 15 degrees 2 % (`scripts/reduce/limit_test.sh`). A version with 9,562 triangles lost the knob's shape and smeared the plate rims close up; a 500 px sheet did not show it.
- `render lod N` forces the colour level only; shadow levels go by shadow-map texels. `scripts/reduce/one_shadow.py` makes a test copy with one shadow level in all four slots.
- Known, seen only enlarged: at LOD3 the edge of the scabbard is darker from behind (a line one pixel wide at the shown size).

## Stance, walk, thigh and head movement (user, 23 December): accepted and installed 10:35

- Installed: `export/mm7_m246.glb` (= `work/cand3/mm7_m246.glb`, md5 7035de59...), model only; sword, `actors.yml` and strides unchanged. `scripts/install_model_only.sh <glb>` did it.
- Version before it: `work/before_install_3/` (25 files; `backup_3.py restore` puts it back, never run); its scripts, clips and rig: `work/before_stance/`.
- Causes: the hip joints sat at the belt's lower edge, the donor's pelvis tips up to 31 degrees forward, and donor and clips put the feet 44 cm and more apart. Repaired in `hips.py` (joint place, groin,
  waist and strap weights) and `clips.py` (`ST`, `trunk()`, `gait()`, `legs(pole=)`), for all clips at once. The rest pose is not the cause of the wide stance.
- Rebuild: `scripts/stance.sh` grafts joints, clips and weights into `work/before_stance/export/`. Pictures: `review/stance_*.png`. Numbers: `work/logs/bob_cand.txt`, `thigh_before.txt`, `thigh_now.txt`.
- Accepted as they are: Hit2 hair jumps up to 91 degrees per frame, a dark notch at the right armpit on LOD3 in Sprint, head 22.7 cm sideways in Attack.
- `scripts/install.sh` also binds the `actors.yml` rows: do not use it for a model-only install, the lead changes event rows there.

## What was done after the pause

1. The candidate of 21:00 still had faults in the game, all repaired and seen again at full size:
   - LOD3: the toe of both boots stood off the sole (black open mouth). New `scripts/feet_far.py`.
   - LOD2 and LOD3: black patches on the shoulder plate and a slit in the greave, brought in by the plume repair. The plates' inner shell is now left out of the far
     LODs (`openness.py`, `inner()`); the blue fringe over the greaves of the red and green tier went with it.
   - LOD3: the plume was open inside. It has a lining now (`line.py`); the closed feet lost theirs in exchange.
2. Backup verified (20 files), GLBs installed with `tools/install_model.py`, the three goblin blocks bound, diff against the backup: only these.
3. Validation: 1,382 descriptors on 420 models, 0 refused. Shots from the installed files, all tiers: close, near, dark, grass, head turns, fight, dead, LOD2, LOD3.
4. Both copies of the MM9 file deleted. Lessons in `../opus_wave/ASTRA_TIPS.md`, rows in `../astra_prompts/README.md` and `../REDUCTION_LEDGER.md`.

5. Bend check asked for by the lead (23 December, morning): LOD0 and LOD1 clean; at LOD2 and LOD3 the back of the belt was torn, the baldric cut by the vest and the trousers
   showed through the boot shaft. The fault was there at rest too. LOD2 and LOD3 rebuilt (`straps_far.py`, `tuck.py`, `feet_far.py`), installed again; LOD0, LOD1, clips and
   their textures are the same bytes (`same_glb.py`), `actors.yml` untouched. The version before it is in `work/before_install_2/` (`backup_2.py restore`).

6. The first of these two installs was undone at 07:31 by a full cook of another session's build: it had read the old source and wrote its result three minutes later. Installed again at
   07:33. If the far belt is ever torn again, compare the cooked GLB (md5 1ee59559) and run `tools/install_model.py export/mm7_m246.glb --world mm7` again.

## Open

- The user's verdict on `review/installed_old_new.png`.
- Regression case: values in `README.md`, "For the lead: regression case".
- LOD2 has 4,171 and LOD3 1,841 triangles: fewer than installed before (4,194 / 1,884), above the 3,500 / 1,800 the lead named for a rebuild.
- 14 cooked textures of the old goblin show as deleted in git: a full desktop cook of another session's build pruned them at 00:25, because no model uses them any
  more. That is right; commit the deletion with the model. They are in the backup, and `restore.sh` brings them back.
- `see_through.py` at LOD2 is .039 % (.034 % before the bend repair, .023 % at STOP B): thin crevices at sole, boot top, hip and chest, no hole seen in the game; LOD3 .080 %.
- LOD3 has a thin dark crease on the side of the toe, visible only enlarged.
- `assets_source` is a submodule: the two GLBs are changed there and not committed.

## Back to the old goblin

`bash scripts/restore.sh` puts back sources, cooked models, textures and the three blocks from `work/before_install/`. It has not been run yet; read its output.
