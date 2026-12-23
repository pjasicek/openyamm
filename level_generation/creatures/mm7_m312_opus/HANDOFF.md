# Handoff: MM7 dwarf woman `mm7_m312` (INSTALLED 2026-12-23)

Contract: `../opus_wave/BRIEF.md`, `../opus_wave/ASTRA_TIPS.md`. Background and lessons: `README.md`. `$D` = this folder. Meshy credits 0 of 60, Codex sheets 40.

## Far levels and shadows reduced, 2026-12-23 (installed, accepted by the lead)
- Triangles: LOD0 11,843 kept byte for byte; LOD1 6,484 -> **4,999**, LOD2 2,998 -> **2,533**, LOD3 1,791 -> **1,505**; shadows 11,843 / 6,484 / 2,998 / 1,791 -> **3,700 / 2,516 / 1,481 / 866** (18,173 -> 5,492 vertices, doubles joined). Older numbers further down are from before.
- Installed: `export/mm7_m312.glb` (sha256 5b352b74...); no `actors.yml` change. **Way back:** `bash ../mm7_m246_opus/scripts/reduce/install_any.sh mm7_m312_opus back mm7_m312` installs the source of `work/reduce/before/` (`SHA256SUMS`; cooked file and textures in its `assets_dev/`).
- **Rebuilding with the project's own scripts (`build.sh`, `lods.sh`) brings the heavier levels back.** The recipe is `work/reduce/r3.sh` to `r8.sh` and, run together with the goblin woman, `../mm7_m442_opus/work/reduce/r9.sh` to `r12.sh`: LOD1 from LOD0's own vertices over all poses (`work/reduce/near2.npz`, 5,000), LOD2 and LOD3 by `scripts/reduce/far.sh` with `work/reduce/h/plan.json` and `i/plan.json`, lining twins where light came through (`leaks.py 2:.35 3:.45`), then `last.sh`. Tools: `../mm7_m246_opus/scripts/reduce/` with `REDUCE_PROJECT` set to this folder.
- Measured on the game's pictures against the level above (new, and the limit of 10 % over the old): LOD1 4.01 (4.03), LOD2 12.29 (12.98), LOD3 11.01 (11.66). LOD1 with 4,800, LOD2 with 2,250 and LOD3 with 1,182 went over.
- LOD0 stays: 1.5 % of its triangles can go within 1 mm, 4.2 % within 2 mm.
- Sheets old | new: `work/reduce/film/p_f/LOD1.png` to `LOD3.png`, `p_c/overview.png`; the installed file on the Rise of Baa women, running up and striking: `work/reduce/film/after_install.png`.

## State
Installed three times by `tools/install_model.py`; the last time (eyes, walk, LOD2 mouth, below) only the model. The second time: new LOD1-3 (`review/lod_fix_before_after.png`, gates in `review/lod_fix/`). `export/mm7_m312.glb` and the file in `assets_source` are the same (sha256 245f8218...). LODs 11,843 / 6,484 / 2,998 / 1,791 triangles, 102 joints.
**Back to the first install:** `work/before_install_2/` (28 files, `scripts/backup.py verify --to before_install_2`): install its source GLB with `tools/install_model.py`; no `actors.yml` change.
Validation of all worlds: 1382 descriptors on 420 models, 0 refused (`work/logs/validate.txt`). Game runs on the installed files: `review/ingame/inst_old*`; the backup's model: `before_old*`, `inst_before*`; sheet `review/installed_old_new.png`.
Waiting for the user's verdict. Nothing is committed.

**Undo:** `work/before_install/` holds the old source and cooked GLB, its 12 textures, both `actors.yml` and the 18 rows (`sha256.json`, check with `scripts/backup.py verify`). Install the old source GLB with `tools/install_model.py`, then `../opus_wave/shared.sh python3 scripts/bind_live.py restore`. Never copy the old `actors.yml` files back whole: other agents have changed their rows since.

| Gate on the final GLB | Result (`review/stop_b/*.txt`) |
|---|---|
| check_glb | no FAIL |
| skinning against `work/clips.npz` | at most 0.53 mm |
| gait gate | PASSED, walk 1.023 (bound 1.0), run 1.418 (bound 1.40) |
| see_through, holes per rays by clip group | LOD0 at most 0.008 %, LOD1 0.017 %, LOD2 0.11 %, LOD3 0.25 % |
| scissors, hand, cuff against cuff, dress, bun, hair in the attack | no contact on any frame (pocket reach: sleeve 44.7 mm in the dress, accepted) |
| weak texels | head 11.5 %, body 34.7 % (`weak_texels.png`) |

LOD2 and LOD3 leak more than the first build (0.05 and 0.09 %) because hidden cloth and scalp are left out and the cloth layers are moved apart. Fading the move out towards the waist brought LOD3 only from 2,654 to 2,495 holes in one group, so it was not taken (`work/tmp/t8.py`).

## Third install: eyes, walk and LOD2 mouth (2026-12-23)
Approved by the lead, model only, no `actors.yml` change. `cooked_check.py`: 0 stale. **Back to the second install (31acf1ad...):** `work/before_install_3/` (28 files, `scripts/backup.py verify --to before_install_3`); scripts and GLB of that state in `work/keep/lod_c2/`, clips in `work/keep/walk0/`.
- LOD2 and LOD3: iris and pupil (`scripts/unwrap_far.py`). LOD2 mouth without red streak and dark spot (`scripts/mouth_far.py`, now the last step of `lods.sh`). Clip Walking: weight shift instead of the head wobble (`sway()` in `clips.py`). LOD0, its textures, the ten other clips and all triangle counts are those of the second install.
- Pictures `review/installed_lod2_head.png`, `review/eye_fix.png`, `review/walk_strip.png`; gates `review/eye_fix/*.txt`.

## Known flaws
- LOD3 close up (`review/lod_fix_front.png`: LOD2 before, after, LOD3 before, after): dark line at one side of the neckline, dark patch under the lower lip at one side (the plate behind the lips comes through, as it did at LOD2; `mouth_far.py` does only LOD2), sleeve stripes more blurred than before, thin bow ends, faint chevrons on the skirt's side. A one-pixel dark dashed line at the apron's side edge at LOD2 and LOD3.
- A curl dips up to 16 mm into frill or sleeve on attack frames 14, 21, 22; seen from five sides it reads as hair lying on cloth, left.
- Death: shoes 25 mm in the skirt by number, not visible from six sides.
- Crown of the hair and top of the bun have few texels.
- `see_through` and the look check do not test cloth contact; only `gate.py` does, on LOD0.

## Files
- **FROZEN: `work/frozen/`** (mesh, rig, UVs; `SHA256`). Never rerun `body/fit/parts/extras/low/uv.py`.
- Paint: `work/repaint/`, projection `project.py`, `merge.py`, `compose.py` (settings `tune.json`), normals `fix_normal.py`; plug under the arms `plug.py` -> `work/geo_plug.npz`; lacing lift `work/lace_lift.npy`.
- Far LODs: `build_far.py` (budgets per part), `transfer_far.py` (texels), `tuck_far.py` (cloth layers apart, last step).

## How to run (`TMPDIR=$D/work/tmp`; heavy jobs through `../opus_wave/heavy3.sh <GB>`)
1. `scripts/build.sh [merge|compose]`: paint, maps, tiers. 2. `scripts/lods.sh`: LODs -> `export/mm7_m312.glb`. 3. `scripts/gates_glb.sh $D/export/mm7_m312.glb`.
4. `scripts/candidate.sh`, then `scripts/shoot.sh cand near b c back grass dark look face baa lod1 lod2 lod3`, `scripts/shots.py cand $D/review/stop_b`. 5. `scripts/stopb.sh <hand specs>`; `scripts/weak.py`. `python3 scripts/gate.py Attack` with the pilot's python: contacts.

## Next steps
1. The user's verdict.
2. For a commit: `scripts/tune.json`, `scripts/sculpt.json` and other `*.json` / `*.c` files here are git-ignored and need a forced add; `work/sources.json` and `work/donor_names.txt` must stay out.

## Traps
- Blender's Vulkan backend crashes on this PC since 2026-12-23: use `--gpu-backend opengl` (`scripts/shim/blender` does it for the LOD audit).
- Dropping hidden skin or frill faces at the far LODs tears visible holes at neckline and temples; only the inside of mouth, nose and lids may go.
- `tuck_far.py` must run after the texture transfer, which finds its texels by position.
- Peasants flee: the attack is only seen in the game on the Rise of Baa women (`shoot.sh cand baa`).
- `min_pitch_degrees` is the downward limit and defaults to minus `max_pitch_degrees`.
- Do not rewrite a `.sh` that is running.

## Binding (written to the live files)
Nine rows `Peasant Dwarf FemaleA/B/C A/B/C` in `assets_dev/worlds/mm7/models/actors.yml` and nine rows `BaaInfected01/02/03 A/B/C` in `assets_dev/engine/layers/rise_of_baa/actors.yml`. In all 18, only these were changed:
```yaml
    stride_length: 1.0
    run_stride_length: 1.40
    look:
      max_pitch_degrees: 25
      min_pitch_degrees: -20
      max_yaw_degrees: 45
    events:
      attack_melee:
        impact: 0.80
      attack_ranged:
        impact: 0.80
  clips:
    attack_melee: Attack
    attack_ranged: Attack
```
Kept: scale 73.21, yaw_offset -1.570796327, skins `m312_a1` to `m312_c3`, `run: Jog`, `cast: Standing`, `upper_body_root: B_Spine`, look nodes, other clips, `infected: true`. Comment of the mm7 block: "takes scissors from the apron pocket to attack" instead of "no weapon, no attack". Xeen not checked for rows of this model.

## The lead's approval message, in full (the only copy)
> Second look at the dwarf woman: approved. The face is warm now, armholes and sleeves are clean, the scissors sit in the hand. Do the short list, then freeze the UVs and go on to bake and paint without another round. Next stop is STOP B.
>
> Before the freeze:
> 1. Eyes: about 10-15 % larger opening; next to the master they are small and a little beady. Keep the lids and the smile.
> 2. Neck frill on the game mesh: give it a few real waves at the upper edge, as you did well on the cuffs, and take out the small step at each shoulder strap. Triangles: from bow or lacing (the lacing on the back can go into the bake).
> 3. Neck: there is a hard angle where the neck meets the chest in profile, soften it.
>
> Clips, in parallel with the paint, on the frozen mesh:
> 4. Scissors up to 16 mm in her own cuff on 11 attack frames, right cuff 14 mm in the dress on 4: turn the wrist or lift the elbow a little until neither is visible. This one must be gone at STOP B; the user looks at exactly that.
> 5. Run 26 mm below the floor, and the apron speck through the bodice point: fix. Shoes 25 mm through the skirt in the death: fix what can be seen.
> 6. Pocket reach, sleeve 41 mm into the bodice: accepted, it looks like squeezed cloth.
>
> Your questions:
> - Rise of Baa rows: give them the new Attack too, impact 0.80 and your strides. Jog as a melee clip was only a stopgap for a model without an attack. Keep the clip name Jog for the run.
> - Downward look: yes, 20 degrees, if the binding has such a limit; otherwise lower the bodice edge at the chin by a few millimetres.
> - Do not write the rows yet; put both sets ready to paste under "For the lead".
>
> Paint: what people remember is violet dress, striped sleeves, white flowered apron, golden bun, rosy cheeks and red lips. Dress as woven wool with worn edges, no satin sheen; apron with stains, stitching and flowers in the dress colour; hair with strands and darker roots; skin rosy, passes the waxy-skin check; brows light and softly arched. Nine palettes: render all nine at STOP B, skin and apron unchanged in each.
>
> At STOP B show also: in-game shots beside the installed model, on grass and in a dark place; head and scissors hand close up; attack strip from the final GLB at game speed; opus_wave/see_through.py and check_glb.py on every LOD; gait_gate.py.

