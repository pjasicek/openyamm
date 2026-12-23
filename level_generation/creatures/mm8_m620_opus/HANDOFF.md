# Handoff: MM8 ragged human `mm8_m620` (Opus wave), 2026-12-23, INSTALLED

P = `/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus/`. Read first: `../opus_wave/BRIEF.md`, `../opus_wave/ASTRA_TIPS.md` (binding), `README.md`,
and the last entry of `../opus_wave/lead_messages/mm8_m620.md`.

## State

- REDUCED 2026-12-23 after the lead's word (model only, `actors.yml` untouched, `cooked_check.py` ok). The installed file is `work/reduce/final/mm8_m620.glb`, NOT the export: after a rebuild or `install.sh` run
  `scripts/reduce/final_m620.sh` and install its output. Way back: `../opus_wave/shared.sh python3 tools/install_model.py P/work/reduce/before/source/mm8_m620.glb --world mm8`. Details: README, "Reduction".
- INSTALLED 2026-12-23 02:39 (`shared.sh`, `install.sh`), diffs of both `actors.yml` only in our five rows (`work/before_install/bind_*.diff`). Validation of all worlds: 1,382 descriptors, 0 refused.
- Shots of the installed files `review/ingame/inst_*`, the old model from the same places `review/ingame/old_*`, side by side `review/installed_old_new.png`.
- Meshy 0 of 60 credits, 34 Codex pictures. Left: the user's look, and the lead's regression case (README, "For the lead").
- The 14 LOD2-3 textures of the model before the strap repair are also still in `assets_dev/worlds/mm8/models/textures`; no MM8 model uses them. Not deleted.
- The 21 textures of the old cooked model are still in `assets_dev/worlds/mm8/models/textures` and no MM8 model uses them (list: `work/before_install/cooked/textures`). Not deleted.
- LOD bend check after the install (lead message 2026-12-23T05:32): no repair, nothing installed again. Six frozen frames (Running 2, Attack 1, Death 3), forced LOD0 to LOD3:
  `review/lod_bend_check.png`; scaled down to the size at which LOD2 and LOD3 start: `review/lod_bend_far.png`. LOD1 is like LOD0. In Running from the side, LOD2 and LOD3 show sky between
  vest strap and neck, 1 to 3 pixels at their distance.
- HEAD MOVEMENT (user, 2026-12-23, `../opus_wave/HEAD_BOB.md`): INSTALLED 2026-12-23 after the lead's word (model only, `install_model_only.sh`; `cooked_check.py`: ok). Only Walking and Running differ from the file before it
  (`QUIET` and `calm()` in `clips.py`: swing of chest, neck and head scaled about its mean; pelvis, legs and stride unchanged). Tilt 14 -> 4 (run), nod 9 -> 4, tilt 7 -> 3 (walk).
  Numbers `review/bob.txt`, strips `review/bob_walking.png`, `bob_running.png`, in the game `bob_ingame.png`. Backup of the state before it: `work/before_install_2/`.
- STRAP GAP on LOD2 and LOD3 (lead, 2026-12-23): INSTALLED 2026-12-23 after the lead's word, flaws accepted, LOD2 stays at 3,300 (model only; `cooked_check.py`: ok 3402, stale 0, missing 0). LOD0, LOD1, all clips and materials are byte for byte those of the file before it; only the meshes
  and maps of LOD2 (3,300 triangles, before 3,499) and LOD3 (2,000) are new. Pictures `review/strap_before_after.png`, `strap_other_clips.png`, `strap_zoom.png`. How it works: README, "LODs".
  Copy: `work/strap_candidate.glb` (sha 33e4df73...), the file that was photographed and measured. A new run of `far_round.sh` gives the same shape and gap numbers but another vertex order, so `work/lod/` is not byte for byte this file.
  Backup of the state before it: `work/before_install_3/` (source, cooked). To go back: `../opus_wave/shared.sh python3 tools/install_model.py P/work/before_install_3/source/mm8_m620.glb --world mm8`.
  Accepted flaws: a hairline of sky at the shoulder in one Walking frame (LOD2), the folded edge is lighter than LOD0's shaded inside, a little more skin at the lower front opening (LOD3).
  Nothing is open for this model except the user's look and the lead's regression case.

## Files (source of truth)

| What | File | Note |
| --- | --- | --- |
| Detailed model | `work/high.blend` | done |
| Game mesh, rig | `work/rig.npz`, `work/rig_split.npz` | topology and UVs FROZEN; weights of the armholes from `armpit.py` (reads `*_before_armpit.npz`) |
| UVs | `work/geo_Body.npz`, `work/geo_Head.npz` | FROZEN; body 109 charts 72 %, head 113 charts 68 % |
| Clips | `work/clips.npz` from `scripts/clips.py` | installed, 8 clips; before the calmer gaits: `work/before_install_2/build/clips.npz` |
| Paint | `references_repaint/*.png`, `work/repaint/paint_{Body,Head}.npz` | current, nape good |
| Grading | `scripts/tune.json`, `scripts/compose.py` | current |
| Export and candidate | `export/mm8_m620.glb` | the installed model (strap gap closed); the one before: `work/before_install_3/`, its LODs `work/lod_installed/` |

## How to run (absolute paths work from anywhere; times on a busy PC)

1. After new pictures: `TMPDIR=P/work/tmp python3 -B P/scripts/project_paint.py`, 5 min.
2. After `tune.json` or `compose.py`: `KEEP=1 bash P/scripts/final.sh`, 1 min. After `clips.py` or weights: `bash P/scripts/final.sh nomaps`, 5 min.
   After `lods.py`, `far_maps.py` or `cover.py`, when LOD0, LOD1 and clips stay: `bash P/scripts/far_round.sh` instead, 7 min; then `froz.py P/export/mm8_m620.glb <tag> 2,3` and `strap_sheet.py b+a <tag> <out.png> <frame:view:crop> ...`.
3. `bash P/scripts/holes.sh` (3 min), `bash P/scripts/check.sh` (motion gate, films, trajectory), `python3 -B P/scripts/stretch.py`, `mask_check.py`, `wax.py`,
   `../claude_shared/gltf_venv/bin/python -B P/scripts/verify_glb.py P/export/mm8_m620.glb`.
4. `python3 -B P/../claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m620.glb --candidate P/export/mm8_m620.glb --set walking=Walking --set run=Running --set scale=121.6 --set stride_length=1.41 --set run_stride_length=2.5`
5. `bash P/scripts/candidate.sh`, `bash P/scripts/shoot.sh <name> day look near near0 near2 near3 fight attack`, 2 min.
6. `bash P/scripts/views.sh P/work/lod0.glb <tag> [a|b|c]`; `view.py ... lod=2` shows a reduced mesh.

## Undo

Through `../opus_wave/shared.sh`: `python3 tools/install_model.py P/work/before_install/source/mm8_m620.glb --world mm8`, then for mm8 and xeen `restore.py <actors.yml now> <backup copy> <new file>` and rename
the new file over the live one. Never put a whole `actors.yml` back: other agents change these files too. Tried on copies: the result equals the backup byte for byte.

## Last numbers

- Triangles 11,844 / 6,203 / 3,499 / 1,794, of these reversed twins (`cover.py`) 157 / 363 / 740 / 425. `check_glb.py` no FAIL, 13 loose fragments of 1-3 triangles.
- `verify_glb.py` 0.0 mm in all 8 clips. `gait_gate.py` PASSED (x0.93 walk, x0.91 run).
- See-through, holes per million rays (Attack / Death): LOD0 122 / 189, LOD1 174 / 170, LOD2 80 / 87, LOD3 119 / 125. The twin limits in `cover.py` decide this: with 635 / 360 it was 163-328.
- Installed since the strap repair: LOD2 161 / 219, LOD3 78 / 94. LOD2 is higher than before because its budget is 200 triangles smaller and the folded rim takes 110.
- The engine draws LOD2 from between 1,170 and 1,470 units on (1600 x 900, figure 115 px high), LOD3 below 72 px of the bounds' diagonal.
- Fist: peak 10.0 m/s at frame 26, furthest 1.04 m at frame 27 (0.90 s), 7.9 m/s at the blow. Wrists at most 14 degrees (10 in Attack).
- Vest stretch at most 2.2 (Death). Skin detail: chest sd 24.3, arms 17.4, hands 27.6, face 27.7. Dye mask: the whole vest, nothing else.

## Open or weak

- Two tears of the LOD0 vest (his right ribs, his left waist) are half black inside, clearest in the dark cells of `xeen_dd09`. Left alone: a skin patch behind them would change LOD0's mesh.
- LOD2-3 seen close up only: LOD3's right eye has a light sliver at the outer corner and the chin a lighter half; the thumb and mitten overlap at the wrist; LOD2's cord is darker than LOD0's.
- `review/compare_ingame.png`, `final_body.png`, `final_close.png`, `final_attack.png` are from STOP B, before the lift of the face. `ingame/r_near*`, `heads_lods_ingame.png`, `hands_lod2_ingame.png`, `mid_lod2_ingame.png` are current.
- Weak texels: boots 56 % (inner sides, under the cuff), cord 85 %, hair 40 %, trousers 25 % (inner thighs, now with weave): filled, no patch seen.
- In Attack the left ankle leaves its spot by 11 mm. The crotch seam of the trousers stretches up to 11 times in Attack and Running, hidden between the legs.

## Traps

- Input tours of the game: use the `console` step, not key and `text` (fails with "requires active SDL text input" when another game window takes the focus). Screenshot tours stop the time: no clips there.
- Blender shows false holes in the vest of the export: the reversed twins lie on the same place as the originals. Render `work/lod/baked.glb` (before the twins) or judge in the game.
- `uv_gate.py` says nothing about LOD2-3 any more: they have their own UVs (materials `*_LOD2`, `*_LOD3`).
- `split.py` and `uv.py` undo the closed lips; after them `mouth.py`, then `armpit.py` must run. Better: do not run them.
- `gate.py` "trousers through vest" (1 to 4 points in single frames) is a false alarm: the hem hangs free in front of the waistband, whose rim turns the sign (`--where` prints the points).
- `see_through.py` and `cover.py` read four influences. A LOD with eight is reported full of holes.
- Do not render with `view.py` while `final.sh` rewrites the tier textures: magenta figures.
- He is a wimp: in `--fight` he flees and never strikes; use `shoot.sh <name> attack`. A summoned peasant's body fades within a second, the old model's too.
- The native dye ramps are black below and flat above; `compose.py` builds its own. Tier A is green, B blue, C greyish pink.
- Black tears in Blender are only shadow; judge with `flat=1` or in the game. MPFB (`body.py`) works only on this PC. Gait IK needs `ahead=3.`.
